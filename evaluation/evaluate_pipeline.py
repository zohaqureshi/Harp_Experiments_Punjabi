"""Research Ablation and Pipeline Evaluation Harness.

Runs reproducible comparisons across:
- Experiment A: Baseline STT 1-best
- Experiment B: STT N-best + KenLM Shahmukhi Reranking
- Normalization impact (Raw vs Normalized WER/CER)
- Code-switching performance categories
"""

import json
from pathlib import Path
import time
from typing import Any, Dict, List, Optional

from evaluation.cer import compute_cer
from evaluation.latency import compute_percentiles
from evaluation.wer import compute_wer
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import normalize_shahmukhi
from language.text_utils import TextUtils
from stt.base import STTHypothesis


class PipelineAblationRunner:
    """Runs ablation experiments across ASR, Normalization, and KenLM."""

    def __init__(
        self,
        kenlm_ranker: Optional[KenLMRanker] = None,
        asr_weight: float = 1.0,
        lm_weight: float = 0.3,
    ):
        self.kenlm_ranker = kenlm_ranker or KenLMRanker(
            asr_weight=asr_weight, lm_weight=lm_weight
        )

    def evaluate_item(
        self,
        reference: str,
        candidates: List[Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Evaluate a single test item under multiple conditions.

        Args:
            reference: Ground truth Shahmukhi text.
            candidates: List of ASR hypotheses [{"text": "...", "asr_score": ...}].
        """
        if not candidates:
            return {}

        # 1. Condition: Raw STT 1-best
        baseline_text = candidates[0].get("text", "")

        # 2. Condition: STT 1-best + Shahmukhi Normalization
        baseline_norm_text = normalize_shahmukhi(baseline_text)

        # 3. Condition: STT N-best + KenLM Reranking (without normalizer)
        ranked_raw = self.kenlm_ranker.rank(candidates)
        kenlm_best_raw_text = ranked_raw[0]["text"] if ranked_raw else baseline_text

        # 4. Condition: STT N-best + Normalization + KenLM Reranking
        norm_candidates = [
            {"text": normalize_shahmukhi(c["text"]), "asr_score": c["asr_score"]}
            for c in candidates
        ]
        ranked_norm = self.kenlm_ranker.rank(norm_candidates)
        full_pipeline_text = ranked_norm[0]["text"] if ranked_norm else baseline_norm_text

        # Code-switching classification
        cs_type = TextUtils.classify_code_switching(reference)

        return {
            "reference": reference,
            "code_switching_category": cs_type,
            "exp_a_baseline": {
                "text": baseline_text,
                "raw_wer": compute_wer(reference, baseline_text, normalize=False),
                "raw_cer": compute_cer(reference, baseline_text, normalize=False),
            },
            "exp_norm_only": {
                "text": baseline_norm_text,
                "wer": compute_wer(reference, baseline_norm_text, normalize=False),
                "cer": compute_cer(reference, baseline_norm_text, normalize=False),
            },
            "exp_b_kenlm_only": {
                "text": kenlm_best_raw_text,
                "wer": compute_wer(reference, kenlm_best_raw_text, normalize=False),
                "cer": compute_cer(reference, kenlm_best_raw_text, normalize=False),
            },
            "exp_full_pipeline": {
                "text": full_pipeline_text,
                "wer": compute_wer(reference, full_pipeline_text, normalize=False),
                "cer": compute_cer(reference, full_pipeline_text, normalize=False),
            },
        }

    def run_benchmark(self, dataset: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run complete ablation benchmark over a list of items."""
        results = [self.evaluate_item(item["reference"], item["candidates"]) for item in dataset]

        def _mean_metric(exp_key: str, metric: str) -> float:
            vals = [r[exp_key][metric] for r in results if exp_key in r and metric in r[exp_key]]
            return round(sum(vals) / len(vals), 4) if vals else 0.0

        summary = {
            "num_samples": len(results),
            "baseline_raw_wer": _mean_metric("exp_a_baseline", "raw_wer"),
            "baseline_raw_cer": _mean_metric("exp_a_baseline", "raw_cer"),
            "norm_only_wer": _mean_metric("exp_norm_only", "wer"),
            "kenlm_only_wer": _mean_metric("exp_b_kenlm_only", "wer"),
            "full_pipeline_wer": _mean_metric("exp_full_pipeline", "wer"),
            "full_pipeline_cer": _mean_metric("exp_full_pipeline", "cer"),
            "detailed_results": results,
        }
        return summary
