#!/usr/bin/env python3
"""Comprehensive A/B Benchmark Suite: Architecture 1 (Whisper) vs Architecture 2 (AI4Bharat IndicConformer).

Evaluates STT accuracy, script adaptation accuracy, WER, CER, inference latency,
and Real-Time Factor (RTF) across genuine Pakistani Punjabi audio recordings.
"""

import json
import os
from pathlib import Path
import sys
import time

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from architecture2.indicconformer_engine import IndicConformerSTTEngine
from architecture2.script_adapter import ScriptAdapter
from evaluation.cer import compute_cer
from evaluation.wer import compute_wer
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import normalize_shahmukhi
from stt.whisper_engine import WhisperSTTEngine


DATASET = [
    {
        "id": "sample_01",
        "name": "Wasted Day Statement (Past Continuous)",
        "file": "exported_audios/test_audio_01_saara_din_zaya.wav",
        "duration_s": 5.2,
        "ground_truth": "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں۔",
        "expected_keywords": ["اج", "کچھ", "سارے دن", "ضائع", "کر دتا"],
    },
    {
        "id": "sample_02",
        "name": "Noise / Outing Command (Subjunctive Imperative)",
        "file": "exported_audios/test_audio_02_raula_paan_chalo.wav",
        "duration_s": 3.9,
        "ground_truth": "رولا پاون چلو، باہر چلیے رولا پائیے",
        "expected_keywords": ["رولا", "پاون", "چلو", "باہر", "چلیے", "پائیے"],
    },
    {
        "id": "sample_03",
        "name": "New Job & Hostel Search (Present Continuous Feminine)",
        "file": "exported_audios/test_audio_03_navi_naukri_hostel.wav",
        "duration_s": 6.101,
        "ground_truth": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
        "expected_keywords": ["نویں نویں", "نوکری", "لگی اے", "اوہدے واسطے", "رہن واسطے", "ہوسٹل", "لبھدی پئی ہاں"],
    },
]


def run_benchmark():
    print("=" * 80)
    print("HARP PUNJABI ASR: A/B BENCHMARK (Whisper vs AI4Bharat IndicConformer)")
    print("=" * 80)

    # Initialize engines
    print("\n[1/4] Initializing Architecture 1 Engines (Faster-Whisper int8 + Normalizer + KenLM)...")
    whisper_tiny = WhisperSTTEngine(model_size="tiny", device="cpu", compute_type="int8")
    whisper_base = WhisperSTTEngine(model_size="base", device="cpu", compute_type="int8")
    kenlm_ranker = KenLMRanker()
    adapter = ScriptAdapter()

    print("\n[2/4] Initializing Architecture 2 Engine (AI4Bharat IndicConformer RNNT + CTC)...")
    indic_engine = IndicConformerSTTEngine()

    results = {
        "metadata": {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "hardware": "CPU (Standard Benchmark Sandbox)",
            "indicconformer_model": "ai4bharat/indicconformer_stt_pa_hybrid_ctc_rnnt_large",
            "whisper_backend": "faster-whisper (CTranslate2 int8)",
        },
        "samples": [],
        "summary": {},
    }

    configurations = [
        {"arch": "Arch 1A", "name": "Faster-Whisper (tiny, int8)", "type": "whisper", "engine": whisper_tiny},
        {"arch": "Arch 1B", "name": "Faster-Whisper (base, int8)", "type": "whisper", "engine": whisper_base},
        {"arch": "Arch 2A", "name": "IndicConformer (CTC) + ScriptAdapter", "type": "indic_ctc", "engine": indic_engine},
        {"arch": "Arch 2B", "name": "IndicConformer (RNNT) + ScriptAdapter", "type": "indic_rnnt", "engine": indic_engine},
    ]

    print("\n[3/4] Running Inference & Metric Evaluations...")

    for sample in DATASET:
        sample_res = {
            "id": sample["id"],
            "name": sample["name"],
            "file": sample["file"],
            "duration_s": sample["duration_s"],
            "ground_truth": sample["ground_truth"],
            "runs": {},
        }
        print(f"\n--- Testing Sample: {sample['id']} ({sample['name']}) [{sample['duration_s']}s] ---")
        print(f"Ground Truth: {sample['ground_truth']}")

        for cfg in configurations:
            cfg_key = cfg["arch"]
            print(f"  -> Running {cfg_key} ({cfg['name']})...")

            audio_path = str(ROOT_DIR / sample["file"])
            t0 = time.perf_counter()

            if cfg["type"] == "whisper":
                stt_res = cfg["engine"].transcribe(audio_path)
                raw_text = stt_res.raw_text
                # Pipeline post-processing: normalize + KenLM ranker
                norm_text = normalize_shahmukhi(raw_text)
                cand_list = [{"text": norm_text, "asr_score": 0.0}]
                for h in stt_res.alternatives:
                    cand_list.append({"text": normalize_shahmukhi(h.text), "asr_score": h.asr_score})
                ranked_candidates = kenlm_ranker.rank(cand_list)
                final_text = ranked_candidates[0]["text"] if ranked_candidates else norm_text
                intermediate_script = "N/A (Direct Shahmukhi/Urdu)"

            elif cfg["type"] == "indic_ctc":
                cfg["engine"].set_decoder("ctc")
                ind_res = cfg["engine"].transcribe(audio_path)
                raw_text = ind_res.raw_text
                final_text = ind_res.normalized_text
                intermediate_script = f"Gurmukhi: {raw_text}"

            elif cfg["type"] == "indic_rnnt":
                cfg["engine"].set_decoder("rnnt")
                ind_res = cfg["engine"].transcribe(audio_path)
                raw_text = ind_res.raw_text
                final_text = ind_res.normalized_text
                intermediate_script = f"Gurmukhi: {raw_text}"

            latency_ms = (time.perf_counter() - t0) * 1000.0
            rtf = (latency_ms / 1000.0) / sample["duration_s"]

            # Compute error rates against ground truth
            raw_wer = compute_wer(sample["ground_truth"], final_text, normalize=False)
            norm_wer = compute_wer(sample["ground_truth"], final_text, normalize=True)
            raw_cer = compute_cer(sample["ground_truth"], final_text, normalize=False)
            norm_cer = compute_cer(sample["ground_truth"], final_text, normalize=True)

            # Check keyword retention
            matched_kws = [kw for kw in sample["expected_keywords"] if kw in final_text]
            kw_match_rate = len(matched_kws) / len(sample["expected_keywords"])

            sample_res["runs"][cfg_key] = {
                "config_name": cfg["name"],
                "raw_output": raw_text,
                "intermediate_script": intermediate_script,
                "final_shahmukhi": final_text,
                "latency_ms": round(latency_ms, 2),
                "rtf": round(rtf, 4),
                "raw_wer": raw_wer,
                "normalized_wer": norm_wer,
                "raw_cer": raw_cer,
                "normalized_cer": norm_cer,
                "keyword_accuracy": round(kw_match_rate * 100, 1),
                "matched_keywords": matched_kws,
            }

            print(f"     Output: {final_text}")
            print(f"     WER: {norm_wer:.2%} | CER: {norm_cer:.2%} | RTF: {rtf:.3f}x | Latency: {latency_ms:.1f}ms")

        results["samples"].append(sample_res)

    # Compute overall summary metrics per configuration
    print("\n[4/4] Computing Aggregate Summary...")
    for cfg in configurations:
        cfg_key = cfg["arch"]
        wers = [s["runs"][cfg_key]["normalized_wer"] for s in results["samples"]]
        cers = [s["runs"][cfg_key]["normalized_cer"] for s in results["samples"]]
        rtfs = [s["runs"][cfg_key]["rtf"] for s in results["samples"]]
        latencies = [s["runs"][cfg_key]["latency_ms"] for s in results["samples"]]
        kw_accs = [s["runs"][cfg_key]["keyword_accuracy"] for s in results["samples"]]

        results["summary"][cfg_key] = {
            "name": cfg["name"],
            "avg_normalized_wer": round(sum(wers) / len(wers), 4),
            "avg_normalized_cer": round(sum(cers) / len(cers), 4),
            "avg_rtf": round(sum(rtfs) / len(rtfs), 4),
            "avg_latency_ms": round(sum(latencies) / len(latencies), 2),
            "avg_keyword_accuracy": round(sum(kw_accs) / len(kw_accs), 1),
        }

    # Save JSON report
    report_json_path = ROOT_DIR / "benchmark_results_ab.json"
    with open(report_json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\nSaved raw benchmark results to: {report_json_path}")
    return results


if __name__ == "__main__":
    run_benchmark()
