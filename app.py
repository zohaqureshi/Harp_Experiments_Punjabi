#!/usr/bin/env python3
"""HARP — Pakistani Punjabi Conversational Voice Agent.

Main CLI and execution entrypoint.
Supports live conversational loop, test WAV file processing, and device management.
"""

import argparse
import os
from pathlib import Path
import sys
import time

from audio.microphone import MicrophoneStream
from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from conversation.state_machine import ConversationState
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.api_provider import OpenAILLMEngine
from llm.providers.gemini_provider import GeminiLLMEngine
from llm.providers.mock_provider import MockLLMEngine
from stt.providers.mock_provider import MockSTTEngine
from stt.whisper_engine import WhisperSTTEngine
from tts.providers.edge_tts_provider import EdgeTTSEngine
from tts.providers.mock_provider import MockTTSEngine


def parse_args():
    parser = argparse.ArgumentParser(
        description="HARP — Pakistani Punjabi Conversational Voice Agent"
    )
    parser.add_argument(
        "--config", type=str, default="config.yaml", help="Path to config.yaml"
    )
    parser.add_argument(
        "--test-file", type=str, default=None, help="Process a single WAV audio file and exit"
    )
    parser.add_argument(
        "--list-devices", action="store_true", help="List audio capture devices and exit"
    )
    parser.add_argument(
        "--architecture",
        type=str,
        default=None,
        choices=["whisper", "indicconformer", "arch3", "rescored"],
        help="Select ASR architecture ('whisper' for Arch 1, 'indicconformer' for Arch 2, 'arch3' for Arch 3 Rescored)",
    )
    parser.add_argument(
        "--decoder",
        type=str,
        default=None,
        choices=["rnnt", "ctc"],
        help="Decoder type for IndicConformer ('rnnt' or 'ctc')",
    )
    parser.add_argument(
        "--gemini", action="store_true", help="Use Google Gemini LLM for conversational responses"
    )
    parser.add_argument(
        "--mock-stt", action="store_true", help="Force mock STT engine"
    )
    parser.add_argument(
        "--mock-llm", action="store_true", help="Force mock LLM engine"
    )
    parser.add_argument(
        "--mock-tts", action="store_true", help="Force mock TTS engine"
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.list_devices:
        print("\n--- Available Audio Input Devices ---")
        devices = MicrophoneStream.list_devices()
        for d in devices:
            print(f"[{d['index']}] {d['name']} ({d['channels']} ch, {d['default_samplerate']} Hz)")
        return

    # Load configuration
    config = load_config(args.config)
    print("=" * 60)
    print(" HARP — Pakistani Punjabi Conversational Voice Agent")
    print(" Script: Shahmukhi | Dialect: Majhi Punjabi")
    print("=" * 60)

    # Determine STT Architecture
    stt_engine_type = args.architecture or config.stt.engine

    # 1. Initialize STT Engine
    if args.mock_stt or stt_engine_type == "mock":
        print("[Engine] Initializing Mock STT Engine...")
        stt_engine = MockSTTEngine()
    elif stt_engine_type in ["arch3", "rescored", "indicconformer_rescored"]:
        print("[Engine] Initializing Architecture 3: Rescored IndicConformer STT (Multi-Candidate + KenLM + Majhi Disambiguation)...")
        from architecture3.rescored_engine import RescoredIndicConformerEngine
        stt_engine = RescoredIndicConformerEngine(
            checkpoint_path=config.stt.checkpoint_path,
            device=config.stt.device,
        )
    elif stt_engine_type in ["indicconformer", "indicconformer_adapted"]:
        decoder_type = args.decoder or config.stt.decoder_type or "rnnt"
        print(f"[Engine] Initializing Architecture 2: AI4Bharat IndicConformer STT ({decoder_type.upper()} decoder)...")
        from architecture2.indicconformer_engine import IndicConformerSTTEngine
        stt_engine = IndicConformerSTTEngine(
            checkpoint_path=config.stt.checkpoint_path,
            decoder_type=decoder_type,
            device=config.stt.device,
            language_id="pa",
        )
    else:
        print(f"[Engine] Initializing Architecture 1: Whisper STT ({config.stt.model_size})...")
        stt_engine = WhisperSTTEngine(
            model_size=config.stt.model_size,
            language=config.stt.language,
            device=config.stt.device,
            compute_type=config.stt.compute_type,
            beam_size=config.stt.beam_size,
            temperature=config.stt.temperature,
            initial_prompt=config.stt.initial_prompt,
        )

    # 2. Initialize Language & KenLM
    kenlm_ranker = KenLMRanker(
        model_path=config.kenlm.model_path,
        arpa_path=config.kenlm.arpa_path,
        asr_weight=config.kenlm.asr_weight,
        lm_weight=config.kenlm.lm_weight,
        character_level=config.kenlm.character_level,
    )
    normalizer = ShahmukhiNormalizer(
        strip_diacritics=config.language.strip_diacritics,
        normalize_unicode=config.language.normalize_unicode,
        standardize_characters=config.language.standardize_punjabi_characters,
        normalize_digits=config.language.normalize_digits,
    )
    tts_processor = TTSTextProcessor()

    # 3. Initialize LLM Engine
    if args.mock_llm or (config.llm.backend == "mock" and not args.gemini):
        print("[Engine] Initializing Mock Conversational LLM...")
        llm_engine = MockLLMEngine()
    elif args.gemini or config.llm.backend == "gemini":
        print("[Engine] Initializing Google Gemini LLM (gemini-3.5-flash) for Pakistani Majhi reasoning...")
        llm_engine = GeminiLLMEngine(
            model_name=config.llm.model_name if config.llm.backend == "gemini" else "gemini-3.5-flash",
            temperature=config.llm.temperature,
        )
    else:
        print(f"[Engine] Initializing API LLM ({config.llm.model_name})...")
        llm_engine = OpenAILLMEngine(
            model_name=config.llm.model_name,
            api_base_url=config.llm.api_base_url,
            api_key_env=config.llm.api_key_env,
            temperature=config.llm.temperature,
            max_tokens=config.llm.max_tokens,
        )

    # 4. Initialize TTS Engine
    if args.mock_tts or config.tts.backend == "mock":
        print("[Engine] Initializing Mock TTS Engine...")
        tts_engine = MockTTSEngine(output_dir=config.tts.output_dir)
    elif config.tts.backend == "gtts_punjabi":
        print("[Engine] Initializing Native Punjabi TTS Engine (lang='pa')...")
        from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine
        tts_engine = GTTSNativePunjabiEngine(output_dir=config.tts.output_dir)
    else:
        print(f"[Engine] Initializing Edge-TTS ({config.tts.voice})...")
        tts_engine = EdgeTTSEngine(
            voice=config.tts.voice,
            rate=config.tts.rate,
            volume=config.tts.volume,
            pitch=config.tts.pitch,
            output_dir=config.tts.output_dir,
        )

    # 5. Create Orchestrator
    orchestrator = ConversationalOrchestrator(
        config=config,
        stt_engine=stt_engine,
        llm_engine=llm_engine,
        tts_engine=tts_engine,
        kenlm_ranker=kenlm_ranker,
        normalizer=normalizer,
        tts_processor=tts_processor,
    )

    # State machine observer for terminal UI
    def on_state_change(old_s, new_s):
        print(f"[{time.strftime('%H:%M:%S')}] STATE: {old_s.value} -> {new_s.value}")

    orchestrator.state_machine.add_state_listener(on_state_change)

    # If running in single-file test mode
    if args.test_file:
        if not os.path.exists(args.test_file):
            print(f"[Error] Test file not found: {args.test_file}")
            sys.exit(1)

        print(f"\nProcessing test audio: {args.test_file}")
        turn = orchestrator.process_utterance(args.test_file)
        if turn:
            print("\n--- Conversational Turn Summary ---")
            print(f"Raw STT:            {turn['raw_stt']}")
            print(f"Normalized STT:     {turn['normalized_stt']}")
            print(f"Selected Candidate: {turn['selected_candidate']}")
            print(f"LLM Response:       {turn['llm_response']}")
            print(f"Sanitized for TTS:  {turn['sanitized_response']}")
            print(f"TTS Audio File:     {turn['tts_audio_path']}")
            print(f"Total Latency:      {turn['total_latency_ms']} ms")
            print(f"Logged to:          {orchestrator.log_file}")
            print("-" * 35)
        return

    # Live conversation loop
    print("\nStarting live microphone listener. Press Ctrl+C to terminate.")
    try:
        orchestrator.start_listening_loop()
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping HARP agent...")
        orchestrator.stop()
        print("Shutdown complete.")


if __name__ == "__main__":
    main()
