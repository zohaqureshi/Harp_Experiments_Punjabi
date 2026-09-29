#!/usr/bin/env python3
"""HARP Spoken Audio Processor CLI.

Processes any audio file (.wav, .mp3, .m4a, .ogg, .flac, .webm) through the full
HARP pipeline: Audio Ingest -> Transcode (16kHz mono) -> Whisper STT ->
Shahmukhi Normalizer -> LLM Reasoning -> Native Punjabi TTS Synthesis.

Usage:
    python3 scripts/process_audio.py <path_to_audio_file>
    python3 scripts/process_audio.py exported_audios/01_user_mic_weather_query.wav
"""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

pylib_dir = PROJECT_ROOT / "pylib"
if pylib_dir.exists() and str(pylib_dir) not in sys.path:
    sys.path.insert(0, str(pylib_dir))

from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from stt.whisper_engine import WhisperSTTEngine
from llm.providers.mock_provider import MockLLMEngine
from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine


def transcode_to_16k_mono(input_path: Path, output_path: Path) -> bool:
    """Transcode any audio file format to 16kHz mono 16-bit WAV via GStreamer."""
    cmd = [
        "gst-launch-1.0",
        "filesrc", f"location={input_path.resolve()}",
        "!", "decodebin",
        "!", "audioconvert",
        "!", "audioresample",
        "!", "audio/x-raw,rate=16000,channels=1",
        "!", "wavenc",
        "!", "filesink", f"location={output_path.resolve()}"
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    return res.returncode == 0 and output_path.exists() and output_path.stat().st_size > 0


def main():
    parser = argparse.ArgumentParser(description="Process an audio file through the HARP Punjabi conversational pipeline.")
    parser.add_argument("audio_file", help="Path to input audio file (.wav, .mp3, .m4a, .ogg, etc.)")
    parser.add_argument("--config", default="config.yaml", help="Path to configuration file")
    args = parser.parse_args()

    input_file = Path(args.audio_file).resolve()
    if not input_file.exists():
        print(f"Error: Audio file not found: {input_file}")
        sys.exit(1)

    print(f"\n==================================================")
    print(f"  HARP Punjabi Spoken Audio Processor")
    print(f"==================================================")
    print(f"Input file: {input_file} ({input_file.stat().st_size / 1024:.1f} KB)")

    # 1. Transcode input audio to standardized 16kHz mono WAV
    transcode_dir = PROJECT_ROOT / "logs/recordings"
    transcode_dir.mkdir(parents=True, exist_ok=True)
    target_wav = transcode_dir / f"cli_processed_{int(time.time())}.wav"

    print(f"Transcoding to 16kHz mono WAV...")
    success = transcode_to_16k_mono(input_file, target_wav)
    if not success:
        print("Warning: GStreamer transcode failed or not available. Using source directly.")
        target_wav = input_file
    else:
        print(f"Standardized WAV ready: {target_wav.name}")

    # 2. Initialize Pipeline Subsystems
    config = load_config(str(PROJECT_ROOT / args.config))
    print(f"Loading Whisper STT (model: {config.stt.model_size})...")
    stt = WhisperSTTEngine(
        model_size=config.stt.model_size,
        language=config.stt.language,
        device="cpu",
        compute_type="int8",
        beam_size=config.stt.beam_size,
        initial_prompt=config.stt.initial_prompt,
        condition_on_previous_text=config.stt.condition_on_previous_text,
    )
    llm = MockLLMEngine()
    tts = GTTSNativePunjabiEngine()

    orchestrator = ConversationalOrchestrator(
        config=config,
        stt_engine=stt,
        llm_engine=llm,
        tts_engine=tts,
    )

    # 3. Process Utterance
    print(f"Processing audio turn through pipeline...")
    result = orchestrator.process_utterance(str(target_wav))

    if not result:
        print("No speech detected or empty transcription.")
        sys.exit(0)

    print(f"\n--------------------------------------------------")
    print(f"  Turn Results")
    print(f"--------------------------------------------------")
    print(f"1. Raw Whisper Transcription:\n   «{result['raw_stt']}»")
    print(f"\n2. Normalized Shahmukhi:\n   «{result['normalized_stt']}»")
    print(f"\n3. HARP Spoken Reply (Majhi Punjabi):\n   «{result['llm_response']}»")
    print(f"\n4. Synthesized Speech Audio:\n   {result['tts_audio_path']}")
    print(f"--------------------------------------------------")
    print(f"Latencies: STT={result['stt_latency_ms']}ms | Norm={result['normalization_latency_ms']}ms | LLM={result['llm_latency_ms']}ms | TTS={result['tts_latency_ms']}ms | Total={result['total_latency_ms']}ms")
    print(f"==================================================\n")


if __name__ == "__main__":
    main()
