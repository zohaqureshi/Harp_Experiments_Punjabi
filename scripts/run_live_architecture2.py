#!/usr/bin/env python3
"""Interactive Live Testing Utility for Architecture 2 (IndicConformer + Script Adapter).

Supports:
1. Live Microphone Input with Voice Activity Detection (VAD)
2. Interactive Single WAV File Transcription
3. Pre-recorded Benchmark Audio Suite
"""

import argparse
import os
import sys
import time
from pathlib import Path

# Add project root and pylib
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from architecture2.indicconformer_engine import IndicConformerSTTEngine


def run_file(engine: IndicConformerSTTEngine, file_path: str):
    """Transcribe a single audio file."""
    if not os.path.exists(file_path):
        print(f"[Error] File not found: {file_path}")
        return

    print(f"\nProcessing Audio: {file_path}")
    res = engine.transcribe(file_path)
    
    print("=" * 60)
    print(f"🎵 Audio Duration   : {res.audio_duration_s:.3f} s")
    print(f"⚡ Inference Latency: {res.latency_ms:.2f} ms (RTF: {res.metadata.get('rtf', 0.0):.4f})")
    print(f"🔤 Raw Gurmukhi ASR : \"{res.raw_text}\"")
    print(f"🇵🇰 Adapted Shahmukhi: \"{res.normalized_text}\"")
    print(f"⚙️  Decoder Used    : {res.metadata.get('decoder', 'rnnt').upper()}")
    print("=" * 60)


def run_live_microphone(engine: IndicConformerSTTEngine):
    """Capture live microphone audio and transcribe upon speech pause."""
    try:
        from audio.microphone import MicrophoneStream
        from audio.vad import VoiceActivityDetector
    except ImportError as e:
        print(f"[Error] Microphone dependencies not available: {e}")
        return

    print("\n" + "=" * 60)
    print("🎤 LIVE MICROPHONE MODE (Architecture 2: IndicConformer)")
    print("Speak Punjabi (Majhi) into your microphone.")
    print("Press Ctrl+C to exit.")
    print("=" * 60 + "\n")

    vad = VoiceActivityDetector(mode=2)
    mic = MicrophoneStream(sample_rate=16000, chunk_size=1024)

    try:
        mic.start()
        print("Listening... (Speak now)")
        
        while True:
            # Capture speech chunk until pause
            speech_frames = []
            speaking = False
            silence_count = 0
            
            while True:
                chunk = mic.read_chunk()
                if not chunk:
                    time.sleep(0.01)
                    continue

                is_speech = vad.is_speech(chunk, 16000)
                
                if is_speech:
                    speaking = True
                    silence_count = 0
                    speech_frames.append(chunk)
                elif speaking:
                    silence_count += 1
                    speech_frames.append(chunk)
                    if silence_count > 25:  # ~0.8s of silence
                        break

            if speech_frames and len(speech_frames) > 15:
                audio_bytes = b"".join(speech_frames)
                print("\n[Transcribing live utterance...]")
                t0 = time.perf_counter()
                res = engine.transcribe(audio_bytes)
                t_total = time.perf_counter() - t0
                
                print(f"  >>> Raw Gurmukhi : {res.raw_text}")
                print(f"  >>> Shahmukhi    : {res.normalized_text}")
                print(f"  >>> Latency      : {res.latency_ms:.1f} ms | Audio: {res.audio_duration_s:.2f} s\n")
                print("Listening... (Speak next sentence)")

    except KeyboardInterrupt:
        print("\nExiting live microphone mode.")
    finally:
        mic.stop()


def main():
    parser = argparse.ArgumentParser(description="Live Tester for Architecture 2")
    parser.add_argument("--file", type=str, default=None, help="Transcribe specific WAV audio file")
    parser.add_argument("--mic", action="store_true", help="Start live microphone listening session")
    parser.add_argument("--decoder", type=str, default="rnnt", choices=["rnnt", "ctc"], help="Decoder strategy")
    parser.add_argument("--samples", action="store_true", help="Run on exported sample audios")
    args = parser.parse_args()

    engine = IndicConformerSTTEngine(decoder_type=args.decoder)

    if args.file:
        run_file(engine, args.file)
    elif args.samples:
        for p in [
            "exported_audios/test_audio_01_saara_din_zaya.wav",
            "exported_audios/test_audio_02_raula_paan_chalo.wav",
        ]:
            run_file(engine, str(ROOT_DIR / p))
    elif args.mic:
        run_live_microphone(engine)
    else:
        # Default: run sample test files and offer interactive prompt
        print("\nRunning default benchmark sample audio:")
        run_file(engine, str(ROOT_DIR / "exported_audios/test_audio_01_saara_din_zaya.wav"))
        run_file(engine, str(ROOT_DIR / "exported_audios/test_audio_02_raula_paan_chalo.wav"))


if __name__ == "__main__":
    main()
