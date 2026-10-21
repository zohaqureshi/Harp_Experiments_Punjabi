import os
import sys
import time
import json
import psutil
import unicodedata
from pathlib import Path

# Ensure pylib is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

import torch
import nemo.collections.asr as nemo_asr

def get_process_memory_mb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def analyze_script(text):
    scripts = {}
    char_details = []
    for ch in text:
        if ch.isspace():
            continue
        code = ord(ch)
        name = unicodedata.name(ch, "UNKNOWN")
        script = "UNKNOWN"
        if 0x0A00 <= code <= 0x0A7F:
            script = "Gurmukhi"
        elif 0x0600 <= code <= 0x06FF or 0x0750 <= code <= 0x077F or 0xFB50 <= code <= 0xFDFF or 0xFE70 <= code <= 0xFEFF:
            script = "Arabic/Shahmukhi"
        elif 0x0041 <= code <= 0x005A or 0x0061 <= code <= 0x007A:
            script = "Latin"
        elif 0x0900 <= code <= 0x097F:
            script = "Devanagari"
        
        scripts[script] = scripts.get(script, 0) + 1
        char_details.append({"char": ch, "unicode": f"U+{code:04X}", "name": name, "script": script})
    return {"script_counts": scripts, "characters": char_details}

def main():
    print("=" * 80)
    print("PHASE 3: MINIMAL REAL INDICCONFORMER INFERENCE EXPERIMENT")
    print("=" * 80)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Hardware execution device: {device.upper()}")
    if device == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}")
        print(f"Initial VRAM Allocated: {torch.cuda.memory_allocated() / (1024**2):.2f} MB")
        print(f"Initial VRAM Reserved: {torch.cuda.memory_reserved() / (1024**2):.2f} MB")

    initial_ram = get_process_memory_mb()
    print(f"Initial Process Host RAM: {initial_ram:.2f} MB")

    model_path = Path(__file__).resolve().parent.parent / "models" / "indicconformer_pa" / "indicconformer_stt_pa_hybrid_rnnt_large.nemo"
    print(f"\nLoading official model checkpoint:\n  {model_path}")
    print(f"Model file size on disk: {model_path.stat().st_size / (1024**2):.2f} MB")

    t_load_start = time.perf_counter()
    # Load model
    model = nemo_asr.models.ASRModel.restore_from(str(model_path), map_location=device)
    model.eval()
    t_load_end = time.perf_counter()
    load_time = t_load_end - t_load_start

    loaded_ram = get_process_memory_mb()
    print(f"\nModel loaded successfully in {load_time:.2f} s")
    print(f"Model Class: {model.__class__.__name__}")
    print(f"RAM after model load: {loaded_ram:.2f} MB (Delta: +{loaded_ram - initial_ram:.2f} MB)")
    if device == "cuda":
        print(f"VRAM Allocated after load: {torch.cuda.memory_allocated() / (1024**2):.2f} MB")
        print(f"VRAM Reserved after load: {torch.cuda.memory_reserved() / (1024**2):.2f} MB")

    is_hybrid = "Hybrid" in model.__class__.__name__
    print(f"\nModel Architecture Analysis:")
    print(f"  Hybrid RNNT+CTC: {is_hybrid}")
    decoders_to_test = ["ctc", "rnnt"] if is_hybrid else ["default"]
    print(f"  Testing Decoders: {decoders_to_test}")

    test_audios = [
        {
            "id": "audio_01",
            "name": "test_audio_01_saara_din_zaya.wav",
            "path": Path(__file__).resolve().parent.parent / "exported_audios" / "test_audio_01_saara_din_zaya.wav",
            "expected_spoken": "Main aj kujh nahi kita saare din vich, saara din zaya kar ditta main"
        },
        {
            "id": "audio_02",
            "name": "test_audio_02_raula_paan_chalo.wav",
            "path": Path(__file__).resolve().parent.parent / "exported_audios" / "test_audio_02_raula_paan_chalo.wav",
            "expected_spoken": "Chalo yaar raula paan chalde aan baahr"
        }
    ]

    import wave
    for item in test_audios:
        with wave.open(str(item["path"]), "rb") as wf:
            frames = wf.getnframes()
            rate = wf.getframerate()
            duration = frames / float(rate)
            channels = wf.getnchannels()
            item["duration"] = duration
            item["sample_rate"] = rate
            item["channels"] = channels

    results = []

    for decoder in decoders_to_test:
        print(f"\n{'='*30} TESTING DECODER: {decoder.upper()} {'='*30}")
        if is_hybrid:
            model.change_decoding_strategy(decoder_type=decoder)

        for audio_info in test_audios:
            wav_path = str(audio_info["path"])
            print(f"\nProcessing: {audio_info['name']}")
            print(f"  Audio Duration: {audio_info['duration']:.3f} s ({audio_info['sample_rate']} Hz, {audio_info['channels']} channel)")
            print(f"  Expected Spoken: \"{audio_info['expected_spoken']}\"")

            ram_before_inf = get_process_memory_mb()
            t0 = time.perf_counter()
            
            # Transcribe with language_id="pa"
            transcription = model.transcribe(audio=[wav_path], language_id="pa", verbose=False)

            t1 = time.perf_counter()
            ram_after_inf = get_process_memory_mb()
            
            latency = t1 - t0
            rtf = latency / audio_info["duration"]

            # Handle transcription format
            if isinstance(transcription, tuple) or isinstance(transcription, list):
                first_item = transcription[0]
                if isinstance(first_item, list):
                    raw_text = first_item[0]
                else:
                    raw_text = str(first_item)
            else:
                raw_text = str(transcription)

            script_analysis = analyze_script(raw_text)

            result_entry = {
                "decoder": decoder,
                "audio_id": audio_info["id"],
                "audio_name": audio_info["name"],
                "duration_s": round(audio_info["duration"], 4),
                "latency_s": round(latency, 4),
                "rtf": round(rtf, 4),
                "raw_transcript": raw_text,
                "expected_spoken": audio_info["expected_spoken"],
                "script_counts": script_analysis["script_counts"],
                "characters": script_analysis["characters"][:20],
                "ram_before_inf_mb": round(ram_before_inf, 2),
                "ram_after_inf_mb": round(ram_after_inf, 2),
            }
            results.append(result_entry)

            print(f"  >>> RAW MODEL OUTPUT ({decoder.upper()}): \"{raw_text}\"")
            print(f"  Inference Latency: {latency:.4f} s")
            print(f"  RTF (Real-Time Factor): {rtf:.4f}")
            print(f"  Script Breakdown: {script_analysis['script_counts']}")
            print(f"  RAM Peak/Current: {ram_after_inf:.2f} MB")

    # Output JSON summary
    report = {
        "device": device,
        "model_class": model.__class__.__name__,
        "model_file_size_mb": round(model_path.stat().st_size / (1024**2), 2),
        "model_load_time_s": round(load_time, 2),
        "initial_ram_mb": round(initial_ram, 2),
        "model_loaded_ram_mb": round(loaded_ram, 2),
        "ram_increase_mb": round(loaded_ram - initial_ram, 2),
        "experiments": results
    }

    out_file = Path(__file__).resolve().parent.parent / "logs" / "phase3_real_indicconformer_inference_report.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print(f"Phase 3 Inference Experiment completed successfully!")
    print(f"Detailed JSON report saved to:\n  {out_file}")
    print("=" * 80)

if __name__ == "__main__":
    main()
