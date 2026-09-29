"""Unit tests for KenLM Hypothesis Ranker."""

import unittest
from language.kenlm_ranker import KenLMRanker


class TestKenLMRanker(unittest.TestCase):

    def setUp(self):
        self.ranker = KenLMRanker(asr_weight=1.0, lm_weight=0.5)

    def test_known_preference_pairs(self):
        # Section 12 explicitly demands verifying: 'تسی' over 'تو سی'
        score_preferred = self.ranker.score("تسی کی کر رہے او")
        score_dispreferred = self.ranker.score("تو سی کی کر رہے او")
        self.assertGreater(score_preferred, score_dispreferred)

    def test_phrase_preference(self):
        # Section 12: 'تسی انگریزی بولدے او'
        score_canonical = self.ranker.score("تسی انگریزی بولدے او")
        score_split = self.ranker.score("تو سی انگریزی بولدے او")
        self.assertGreater(score_canonical, score_split)

    def test_candidate_ranking(self):
        # Even if ASR gives equal scores, LM reranking selects the native Shahmukhi form
        candidates = [
            {"text": "تو سی کی کر رہے او", "asr_score": -1.0},
            {"text": "تسی کی کر رہے او", "asr_score": -1.0},
        ]
        best = self.ranker.select_best(candidates)
        self.assertIsNotNone(best)
        self.assertEqual(best["text"], "تسی کی کر رہے او")
        self.assertIn("combined_score", best)
        self.assertIn("lm_score", best)


if __name__ == "__main__":
    unittest.main()
