"""HARP Punjabi Conversational Orchestrator.

Wires all decoupled subsystems:
Audio Input -> VAD -> STT -> Normalizer -> KenLM -> LLM -> TTS Sanitizer -> TTS -> Playback
Enforces state machine progression, error recovery, and structured turn logging.
"""

from datetime import datetime
import json
import os
from pathlib import Path
import time
from typing import Any, Callable, Dict, Optional, Union

from audio.echo_control import EchoController
from audio.microphone import MicrophoneStream
from audio.playback import AudioPlayer
from audio.vad import VADDetector
from config_loader import AppConfig
from conversation.state_machine import ConversationState, ConversationStateMachine
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.base import LLMEngine
from llm.conversation import ConversationHistory
from stt.base import STTEngine, STTResult
from tts.base import TTSEngine
from tts.playback_manager import TTSPlaybackManager


class ConversationalOrchestrator:
    """Central coordinator for HARP Punjabi spoken dialogue."""

    def __init__(
        self,
        config: AppConfig,
        stt_engine: STTEngine,
        llm_engine: LLMEngine,
        tts_engine: TTSEngine,
        kenlm_ranker: Optional[KenLMRanker] = None,
        normalizer: Optional[ShahmukhiNormalizer] = None,
        tts_processor: Optional[TTSTextProcessor] = None,
    ):
        self.config = config
        self.stt_engine = stt_engine
        self.llm_engine = llm_engine
        self.tts_engine = tts_engine
        self.kenlm_ranker = kenlm_ranker or KenLMRanker(
            model_path=config.kenlm.model_path,
            arpa_path=config.kenlm.arpa_path,
            asr_weight=config.kenlm.asr_weight,
            lm_weight=config.kenlm.lm_weight,
            character_level=config.kenlm.character_level,
        )
        self.normalizer = normalizer or ShahmukhiNormalizer(
            strip_diacritics=config.language.strip_diacritics,
            normalize_unicode=config.language.normalize_unicode,
            standardize_characters=config.language.standardize_punjabi_characters,
            normalize_digits=config.language.normalize_digits,
        )
        self.tts_processor = tts_processor or TTSTextProcessor()

        # State machine
        self.state_machine = ConversationStateMachine(initial_state=ConversationState.IDLE)

        # History manager
        self.history = ConversationHistory(max_history_turns=config.llm.max_history_turns)

        # Audio and Echo
        self.echo_controller = EchoController(
            mute_while_speaking=config.conversation.mute_input_while_speaking
        )
        self.audio_player = AudioPlayer(sample_rate=config.audio.sample_rate)
        self.tts_manager = TTSPlaybackManager(
            tts_engine=self.tts_engine,
            audio_player=self.audio_player,
            echo_controller=self.echo_controller,
        )

        self.mic_stream = MicrophoneStream(
            sample_rate=config.audio.sample_rate,
            channels=config.audio.channels,
            chunk_duration_ms=config.audio.chunk_duration_ms,
            device_index=config.audio.device_index,
            save_recordings=config.audio.save_recordings,
            recordings_dir=config.audio.recordings_dir,
        )
        self.vad = VADDetector(
            sample_rate=config.audio.sample_rate,
            chunk_duration_ms=config.audio.chunk_duration_ms,
            pre_roll_ms=config.vad.pre_roll_ms,
            silence_timeout_ms=config.vad.silence_timeout_ms,
            energy_threshold=config.vad.energy_threshold,
            mode=config.vad.mode,
        )

        # Logging setup
        self.log_dir = Path(config.logging.log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = self.log_dir / f"session_{session_id}.jsonl"

        self._running = False
        self._on_turn_completed: Optional[Callable[[Dict[str, Any]], None]] = None

    def set_turn_callback(self, callback: Callable[[Dict[str, Any]], None]) -> None:
        """Register a callback invoked at completion of each conversational turn."""
        self._on_turn_completed = callback

    def process_utterance(self, audio_data: Union[str, bytes]) -> Optional[Dict[str, Any]]:
        """Execute a full conversational turn for an incoming utterance."""
        total_start = time.time()
        audio_file_path = ""

        # 1. Save debug audio if incoming data is raw PCM
        if isinstance(audio_data, bytes):
            if self.config.audio.save_recordings:
                audio_file_path = self.mic_stream.save_wav(audio_data)
        else:
            audio_file_path = audio_data

        # Ensure we are in LISTENING before moving to TRANSCRIBING
        if self.state_machine.current_state == ConversationState.IDLE:
            self.state_machine.transition_to(ConversationState.LISTENING)

        # Transition: LISTENING -> TRANSCRIBING
        self.state_machine.transition_to(ConversationState.TRANSCRIBING)

        # 2. STT Inference
        stt_result: STTResult = self.stt_engine.transcribe(audio_data)
        raw_stt = stt_result.raw_text.strip()
        stt_latency_ms = stt_result.latency_ms

        if not raw_stt:
            print("[Orchestrator] Empty transcription. Returning to LISTENING.")
            self.state_machine.transition_to(ConversationState.LISTENING)
            return None

        # 3. Shahmukhi Normalization
        norm_start = time.time()
        base_shahmukhi = stt_result.normalized_text.strip() if stt_result.normalized_text else raw_stt
        normalized_stt = self.normalizer.normalize(base_shahmukhi)
        norm_latency_ms = (time.time() - norm_start) * 1000.0

        # 4. KenLM Scoring & Reranking
        lm_start = time.time()
        selected_candidate = normalized_stt
        candidates_log = []

        if self.config.kenlm.enabled and stt_result.alternatives:
            # Build candidates list including normalized hypothesis
            cand_list = [
                {"text": self.normalizer.normalize(h.text), "asr_score": h.asr_score}
                for h in stt_result.alternatives
            ]
            ranked = self.kenlm_ranker.rank(cand_list)
            candidates_log = ranked
            best = self.kenlm_ranker.select_best(cand_list)
            if best:
                selected_candidate = best["text"]

        lm_latency_ms = (time.time() - lm_start) * 1000.0

        # Transition: TRANSCRIBING -> THINKING
        self.state_machine.transition_to(ConversationState.THINKING)

        # 5. Conversational LLM
        llm_start = time.time()
        self.history.add_user_message(selected_candidate)
        llm_response = self.llm_engine.generate(
            selected_candidate, history=self.history.get_messages()
        )
        self.history.add_assistant_message(llm_response)
        llm_latency_ms = (time.time() - llm_start) * 1000.0

        # 6. Response Sanitization for TTS
        sanitized_speech = self.tts_processor.sanitize(llm_response)
        gurmukhi_hint = getattr(self.llm_engine, "last_gurmukhi_tts", None)
        if gurmukhi_hint and hasattr(self.tts_engine, "pending_gurmukhi"):
            self.tts_engine.pending_gurmukhi = gurmukhi_hint

        # Transition: THINKING -> SPEAKING
        self.state_machine.transition_to(ConversationState.SPEAKING)

        # 7. TTS Synthesis & Playback
        tts_start = time.time()
        speech_audio_path = self.tts_manager.speak(
            sanitized_speech,
            on_finish=lambda: self.state_machine.transition_to(ConversationState.LISTENING),
            blocking=False,
        )
        tts_latency_ms = (time.time() - tts_start) * 1000.0

        total_latency_ms = (time.time() - total_start) * 1000.0

        # 8. Turn Log Entry (Section 26 compliance)
        turn_data = {
            "timestamp": datetime.now().isoformat(),
            "audio_file": str(audio_file_path),
            "audio_duration_s": stt_result.audio_duration_s,
            "raw_stt": raw_stt,
            "normalized_stt": normalized_stt,
            "stt_confidence": stt_result.confidence,
            "stt_candidates": candidates_log,
            "selected_candidate": selected_candidate,
            "llm_response": llm_response,
            "sanitized_response": sanitized_speech,
            "tts_audio_path": str(speech_audio_path or ""),
            "stt_latency_ms": round(stt_latency_ms, 2),
            "normalization_latency_ms": round(norm_latency_ms, 2),
            "lm_latency_ms": round(lm_latency_ms, 2),
            "llm_latency_ms": round(llm_latency_ms, 2),
            "tts_latency_ms": round(tts_latency_ms, 2),
            "total_latency_ms": round(total_latency_ms, 2),
        }

        self._log_turn(turn_data)

        if self._on_turn_completed:
            self._on_turn_completed(turn_data)

        return turn_data

    def _log_turn(self, turn_data: Dict[str, Any]) -> None:
        """Write structured turn JSON to disk."""
        if not self.config.logging.enabled:
            return
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(json.dumps(turn_data, ensure_ascii=False) + "\n")
        except Exception as e:
            print(f"[Orchestrator] Logging failed: {e}")

    def start_listening_loop(self) -> None:
        """Start microphone and VAD listening loop."""
        self._running = True
        self.state_machine.transition_to(ConversationState.LISTENING)

        def audio_chunk_handler(chunk: bytes):
            if not self._running:
                return

            # Echo control: discard input if robot is speaking
            if self.echo_controller.should_ignore_input():
                return

            # Only accept speech if state is LISTENING
            if self.state_machine.current_state != ConversationState.LISTENING:
                return

            utterance = self.vad.process_chunk(chunk)
            if utterance:
                # Spoken utterance endpoint reached
                print(f"\n[Orchestrator] Captured utterance ({len(utterance)} bytes). Processing...")
                self.process_utterance(utterance)

        success = self.mic_stream.start(callback=audio_chunk_handler)
        if not success:
            self.state_machine.transition_to(ConversationState.ERROR)
            print("[Orchestrator] Could not open microphone device.")

    def stop(self) -> None:
        """Stop listening and conversation."""
        self._running = False
        self.mic_stream.stop()
        self.tts_manager.stop()
        self.state_machine.transition_to(ConversationState.IDLE)
