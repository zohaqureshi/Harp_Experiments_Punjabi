"""End-to-End Test for Phase 4: IndicConformer ASR + Script Adaptation (Gurmukhi -> Shahmukhi).

Processes test audio files through:
1. Official AI4Bharat IndicConformer ASR (CTC & RNNT)
2. Architecture 2 ScriptAdapter (Gurmukhi -> Shahmukhi)
3. Architecture 2 Shahmukhi Normalizer
"""

import os
import sys
import time
import json
import psutil
from pathlib import Path

# Add project root and pylib
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

import nemo.collections.asr as nemo_asr
from architecture2.script_adapter import ScriptAdapter

def get_process_memory_mb():
    process = psutil.Process(os.getpid())
    return process.memory_info().rss / (1024 * 1024)

def main():
    print("=" * 80)
    print("PHASE 4: END-TO-END ASR + SCRIPT ADAPTATION BENCHMARK")
    print("=" * 80)

    device = "cpu"
    model_path = Path(__file__).resolve().parent.parent / "models" / "indicconformer_pa" / "indicconformer_stt_pa_hybrid_rnnt_large.nemo"
    
    print(f"Loading Model: {model_path.name}")
    t0_load = time.perf_counter()
    model = nemo_asr.models.ASRModel.restore_from(str(model_path), map_location=device)
    model.eval()
    t_load = time.perf_counter() - t0_load
    print(f"Model Loaded in {t_load:.2f} s")

    adapter = ScriptAdapter()

    test_audios = [
        {
            "id": "audio_01",
            "name": "test_audio_01_saara_din_zaya.wav",
            "path": str(Path(__file__).resolve().parent.parent / "exported_audios" / "test_audio_01_saara_din_zaya.wav"),
            "expected_spoken_roman": "Main aj kujh nahi kita saare din vich, saara din zaya kar ditta main",
            "expected_target_shahmukhi": "میں اج کجھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں"
        },
        {
            "id": "audio_02",
            "name": "test_audio_02_raula_paan_chalo.wav",
            "path": str(Path(__file__).resolve().parent.parent / "exported_audios" / "test_audio_02_raula_paan_chalo.wav"),
            "expected_spoken_roman": "Chalo yaar raula paan chalde aan baahr",
            "expected_target_shahmukhi": "چلو ٹھہر رولا پان چلدیاں باہر"
        }
    ]

    results = []

    for decoder in ["rnnt", "ctc"]:
        print(f"\n{'-'*30} DECODER: {decoder.upper()} {'-'*30}")
        model.change_decoding_strategy(decoder_type=decoder)

        for item in test_audios:
            wav_path = item["path"]
            
            # 1. ASR Transcription
            t0_asr = time.perf_counter()
            asr_res = model.transcribe(audio=[wav_path], language_id="pa", verbose=False)
            t1_asr = time.perf_counter()
            
            raw_gurmukhi = asr_res[0] if isinstance(asr_res[0], str) else asr_res[0][0]

            # 2. Script Adaptation (Gurmukhi -> Shahmukhi)
            t0_adapt = time.perf_counter()
            shahmukhi_text = adapter.convert(raw_gurmukhi)
            t1_adapt = time.perf_counter()

            asr_latency = t1_asr - t0_asr
            adapt_latency = (t1_adapt - t0_adapt) * 1000.0  # ms
            total_latency = t1_adapt - t0_asr

            entry = {
                "decoder": decoder,
                "audio_id": item["id"],
                "audio_name": item["name"],
                "expected_roman": item["expected_spoken_roman"],
                "raw_gurmukhi": raw_gurmukhi,
                "adapted_shahmukhi": shahmukhi_text,
                "target_shahmukhi": item["expected_target_shahmukhi"],
                "asr_latency_s": round(asr_latency, 4),
                "script_adapt_latency_ms": round(adapt_latency, 3),
                "total_pipeline_latency_s": round(total_latency, 4)
            }
            results.append(entry)

            print(f"\n[Audio: {item['name']}]")
            print(f"  Raw Gurmukhi ASR  : \"{raw_gurmukhi}\" (Latency: {asr_latency:.3f} s)")
            print(f"  Adapted Shahmukhi : \"{shahmukhi_text}\" (Adaptation overhead: {adapt_latency:.3f} ms)")
            print(f"  Target Reference  : \"{item['expected_target_shahmukhi']}\"")
            print(f"  Total Pipeline Latency: {total_latency:.3f} s")

    out_file = Path(__file__).resolve().parent.parent / "logs" / "phase4_end_to_end_report.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({"experiments": results}, f, ensure_ascii=False, indent=2)

    print("\n" + "=" * 80)
    print(f"Phase 4 Benchmark successfully finished. Report saved to:\n  {out_file}")
    print("=" * 80)

if __name__ == "__main__":
    main()
