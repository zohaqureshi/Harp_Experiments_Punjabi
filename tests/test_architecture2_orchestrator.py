"""Unit tests for Architecture 2 (IndicConformer + Script Adapter) in Orchestrator."""

import os
from pathlib import Path
import tempfile
import unittest
import wave

from config_loader import AppConfig
from conversation.orchestrator import ConversationalOrchestrator
from conversation.state_machine import ConversationState
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.mock_provider import MockLLMEngine
from stt.base import STTEngine, STTHypothesis, STTResult
from tts.providers.mock_provider import MockTTSEngine


class MockIndicConformerEngine(STTEngine):
    """Simulates AI4Bharat IndicConformer with Gurmukhi raw output and Shahmukhi adaptation."""

    def __init__(self, raw_gurmukhi: str, adapted_shahmukhi: str):
        self.raw_gurmukhi = raw_gurmukhi
        self.adapted_shahmukhi = adapted_shahmukhi

    def transcribe(self, audio) -> STTResult:
        return STTResult(
            raw_text=self.raw_gurmukhi,
            normalized_text=self.adapted_shahmukhi,
            confidence=0.98,
            alternatives=[STTHypothesis(text=self.adapted_shahmukhi, asr_score=-0.1)],
            latency_ms=450.0,
            language="pa",
            audio_duration_s=5.0,
        )


class TestArchitecture2Orchestrator(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.config = AppConfig()
        self.config.logging.log_dir = self.temp_dir.name
        self.config.tts.output_dir = self.temp_dir.name

        # Create dummy WAV file
        self.dummy_wav = Path(self.temp_dir.name) / "dummy.wav"
        with wave.open(str(self.dummy_wav), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(b"\x00" * 32000)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_architecture2_end_to_end_turn(self):
        """Test full turn processing with Architecture 2 STT."""
        mock_stt = MockIndicConformerEngine(
            raw_gurmukhi="ਮੇਰੀ ਨਵੀਂ ਨਵੀਂ ਨੌਕਰੀ ਲੱਗੀ ਹੈ ਤੇ ਮੈਂ ਹੋਸਟਲ ਲੱਭਦੀ ਪਈ ਹਾਂ",
            adapted_shahmukhi="میری نویں نویں نوکری لگی اے تے میں ہوسٹل لبھدی پئی ہاں",
        )
        llm = MockLLMEngine()
        tts = MockTTSEngine(output_dir=self.temp_dir.name)
        kenlm = KenLMRanker()
        normalizer = ShahmukhiNormalizer()
        processor = TTSTextProcessor()

        orchestrator = ConversationalOrchestrator(
            config=self.config,
            stt_engine=mock_stt,
            llm_engine=llm,
            tts_engine=tts,
            kenlm_ranker=kenlm,
            normalizer=normalizer,
            tts_processor=processor,
        )

        turn = orchestrator.process_utterance(str(self.dummy_wav))

        self.assertIsNotNone(turn)
        self.assertEqual(turn["raw_stt"], "ਮੇਰੀ ਨਵੀਂ ਨਵੀਂ ਨੌਕਰੀ ਲੱਗੀ ਹੈ ਤੇ ਮੈਂ ਹੋਸਟਲ ਲੱਭਦੀ ਪਈ ਹਾਂ")
        self.assertIn("نوکری", turn["normalized_stt"])
        self.assertIn("ہوسٹل", turn["normalized_stt"])
        self.assertIn("مبارکاں", turn["llm_response"])
        self.assertTrue(turn["tts_audio_path"].endswith(".wav"))
        self.assertTrue(os.path.exists(turn["tts_audio_path"]))

    def test_state_machine_transitions_with_arch2(self):
        """Verify state machine progression with Architecture 2."""
        mock_stt = MockIndicConformerEngine(
            raw_gurmukhi="ਅੱਜ ਮੌਸਮ ਦਾ ਕੀ ਹਾਲ ਹੈ",
            adapted_shahmukhi="اج موسم دا کی حال اے",
        )
        llm = MockLLMEngine()
        tts = MockTTSEngine(output_dir=self.temp_dir.name)

        orchestrator = ConversationalOrchestrator(
            config=self.config,
            stt_engine=mock_stt,
            llm_engine=llm,
            tts_engine=tts,
        )

        history = []
        orchestrator.state_machine.add_state_listener(lambda o, n: history.append(n))

        turn = orchestrator.process_utterance(str(self.dummy_wav))
        self.assertIsNotNone(turn)

        expected_sequence = [
            ConversationState.LISTENING,
            ConversationState.TRANSCRIBING,
            ConversationState.THINKING,
            ConversationState.SPEAKING,
        ]
        self.assertEqual(history, expected_sequence)


if __name__ == "__main__":
    unittest.main()
