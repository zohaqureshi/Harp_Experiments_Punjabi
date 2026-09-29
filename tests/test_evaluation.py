"""Unit tests for Evaluation Metrics (WER, CER, Latency, Pipeline Ablation)."""

import unittest
from evaluation.wer import compute_wer, evaluate_wer_pair
from evaluation.cer import compute_cer, evaluate_cer_pair
from evaluation.latency import compute_percentiles, LatencyTracker
from evaluation.evaluate_pipeline import PipelineAblationRunner


class TestEvaluationMetrics(unittest.TestCase):

    def test_wer_exact_match(self):
        ref = "تسی کی کر رہے او"
        hyp = "تسی کی کر رہے او"
        self.assertEqual(compute_wer(ref, hyp), 0.0)

    def test_wer_substitution(self):
        ref = "تسی کی کر رہے او"
        hyp = "تسی کیوں کر رہے او"
        # 1 substitution in 5 words = 0.2
        self.assertEqual(compute_wer(ref, hyp), 0.2)

    def test_wer_normalized_vs_raw(self):
        ref = "تسی کی کر رہے او"
        hyp = "تو سی کی کر رہے او"  # 'تو سی' counts as 2 words, causing deletion/insertion
        raw_wer = compute_wer(ref, hyp, normalize=False)
        norm_wer = compute_wer(ref, hyp, normalize=True)
        # Normalized WER should be 0.0 because 'تو سی' is normalized to 'تسی'
        self.assertGreater(raw_wer, 0.0)
        self.assertEqual(norm_wer, 0.0)

    def test_cer_calculation(self):
        ref = "تسی"
        hyp = "تسی"
        self.assertEqual(compute_cer(ref, hyp), 0.0)

        hyp2 = "تسا"
        self.assertGreater(compute_cer(ref, hyp2), 0.0)

    def test_latency_percentiles(self):
        values = [100.0, 200.0, 300.0, 400.0, 500.0]
        stats = compute_percentiles(values)
        self.assertEqual(stats["count"], 5)
        self.assertEqual(stats["p50"], 300.0)
        self.assertEqual(stats["min"], 100.0)
        self.assertEqual(stats["max"], 500.0)

    def test_pipeline_ablation(self):
        runner = PipelineAblationRunner(asr_weight=1.0, lm_weight=0.5)
        dataset = [
            {
                "reference": "تسی کی کر رہے او؟",
                "candidates": [
                    {"text": "تو سی کی کر رہے او؟", "asr_score": -0.5},
                    {"text": "تسی کی کر رہے او؟", "asr_score": -0.6},
                ],
            }
        ]
        res = runner.run_benchmark(dataset)
        self.assertEqual(res["num_samples"], 1)
        # Full pipeline should select the canonical normalized version
        self.assertEqual(res["full_pipeline_wer"], 0.0)


if __name__ == "__main__":
    unittest.main()
