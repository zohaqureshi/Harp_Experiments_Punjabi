"""STT Benchmark and Evaluation Script.

Evaluates an STTEngine across a dataset of audio files and reference transcripts.
Computes:
- Raw WER and Normalized WER
- Raw CER and Normalized CER
- Latency percentiles (P50, P90, P95)
- Code-switching breakdown
- Complete reproducible experiment metadata
"""

from datetime import datetime
import json
import os
from pathlib import Path
import time
from typing import Any, Dict, List, Optional

from evaluation.cer import compute_cer
from evaluation.latency import compute_percentiles
from evaluation.wer import compute_wer
from language.shahmukhi_normalizer import normalize_shahmukhi
from language.text_utils import TextUtils
from stt.base import STTEngine


def evaluate_stt_dataset(
    stt_engine: STTEngine,
    test_samples: List[Dict[str, str]],
    model_name: str = "whisper",
    dataset_name: str = "test_set",
    output_report_path: Optional[str] = None,
) -> Dict[str, Any]:
    """Benchmark STTEngine over test samples: [{"audio_path": "...", "reference": "..."}]."""
    results = []
    latencies = []

    for item in test_samples:
        audio_path = item["audio_path"]
        reference = item["reference"]

        start_t = time.time()
        stt_result = stt_engine.transcribe(audio_path)
        infer_latency_ms = (time.time() - start_t) * 1000.0
        latencies.append(infer_latency_ms)

        raw_hypothesis = stt_result.raw_text.strip()
        norm_hypothesis = normalize_shahmukhi(raw_hypothesis)

        raw_wer = compute_wer(reference, raw_hypothesis, normalize=False)
        norm_wer = compute_wer(reference, norm_hypothesis, normalize=True)
        raw_cer = compute_cer(reference, raw_hypothesis, normalize=False)
        norm_cer = compute_cer(reference, norm_hypothesis, normalize=True)

        cs_category = TextUtils.classify_code_switching(reference)

        results.append({
            "audio_path": audio_path,
            "reference": reference,
            "raw_hypothesis": raw_hypothesis,
            "normalized_hypothesis": norm_hypothesis,
            "code_switching_category": cs_category,
            "raw_wer": raw_wer,
            "normalized_wer": norm_wer,
            "raw_cer": raw_cer,
            "normalized_cer": norm_cer,
            "latency_ms": round(infer_latency_ms, 2),
        })

    def _mean(key: str) -> float:
        vals = [r[key] for r in results]
        return round(sum(vals) / len(vals), 4) if vals else 0.0

    report = {
        "experiment_metadata": {
            "date": datetime.now().isoformat(),
            "model_name": model_name,
            "dataset_name": dataset_name,
            "sample_count": len(results),
        },
        "summary_metrics": {
            "mean_raw_wer": _mean("raw_wer"),
            "mean_normalized_wer": _mean("normalized_wer"),
            "mean_raw_cer": _mean("raw_cer"),
            "mean_normalized_cer": _mean("normalized_cer"),
            "latency": compute_percentiles(latencies),
        },
        "samples": results,
    }

    if output_report_path:
        Path(output_report_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
        print(f"[Evaluation] Report saved to {output_report_path}")

    return report
