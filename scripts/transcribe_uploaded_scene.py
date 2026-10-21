#!/usr/bin/env python3
"""Feed uploaded scene audio to HARP STT engines and analyze the scene."""

import os
from pathlib import Path
import sys
import time

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from stt.whisper_engine import WhisperSTTEngine

AUDIO_PATH = str(ROOT_DIR / "exported_audios/uploaded_scene_16k_mono.wav")

def main():
    print("=" * 60)
    print(" HARP Processing: Uploaded Scene Audio (43.05 s)")
    print("=" * 60)
    
    # 1. Transcribe with Whisper (Architecture 1)
    print("\n[1/2] Running HARP Whisper STT Engine...")
    whisper_engine = WhisperSTTEngine(
        model_size="base",
        language="ur",
        device="cpu",
        compute_type="int8"
    )
    t0 = time.perf_counter()
    whisper_res = whisper_engine.transcribe(AUDIO_PATH)
    t_whisper = time.perf_counter() - t0
    
    print(f"Whisper STT ({t_whisper:.2f}s):")
    print(whisper_res.normalized_text)
    
    # Save transcription
    out_txt = ROOT_DIR / "logs" / "uploaded_scene_transcription.txt"
    out_txt.parent.mkdir(parents=True, exist_ok=True)
    out_txt.write_text(whisper_res.normalized_text, encoding="utf-8")
    print(f"\nSaved transcription to: {out_txt}")

if __name__ == "__main__":
    main()
