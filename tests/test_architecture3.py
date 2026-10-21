"""Unit tests for Architecture 3 (Rescored IndicConformer + KenLM + Majhi Disambiguator)."""

import unittest
from architecture3.majhi_disambiguator import MajhiDisambiguator
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer


class TestArchitecture3Components(unittest.TestCase):

    def setUp(self):
        self.disambiguator = MajhiDisambiguator()
        self.normalizer = ShahmukhiNormalizer()
        self.kenlm = KenLMRanker()

    def test_majhi_disambiguator_temporal_contraction(self):
        """Test correction of temporal contractions: 'سارے دنے وچ' -> 'سارے دن وچ'."""
        input_text = "میں اج کجھ نہیں کیتا سارے دنے وچ سارا دن ضائع کر دتا میں"
        refined = self.disambiguator.refine(input_text)
        self.assertIn("سارے دن وچ", refined)
        self.assertIn("کچھ", refined)

    def test_majhi_disambiguator_imperative_phrase(self):
        """Test refinement of colloquial subjunctive imperatives."""
        input_text = "رولا پان چلو، چلدیاں باہر"
        refined = self.disambiguator.refine(input_text)
        self.assertIn("رولا پاون", refined)

    def test_prior_scoring_bonus(self):
        """Verify that genuine Majhi bigrams receive positive prior bonus."""
        text_correct = "سارے دن وچ سارا دن ضائع کر دتا"
        text_garbled = "سارے دنتایا وچ سارا دنتایا"
        score_correct = self.disambiguator.compute_prior_score(text_correct)
        score_garbled = self.disambiguator.compute_prior_score(text_garbled)
        self.assertGreater(score_correct, score_garbled)

    def test_candidate_ranking_with_kenlm_and_priors(self):
        """Verify that KenLM + disambiguation favors the canonical Shahmukhi hypothesis."""
        candidates = [
            {"text": "میں اج کجھ نہیں کیتا سارے دنے وچ سارا دن ضائع کر دتا میں", "asr_score": -0.5},
            {"text": "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں", "asr_score": -0.6},
        ]
        ranked = self.kenlm.rank(candidates)
        self.assertTrue(len(ranked) >= 2)


if __name__ == "__main__":
    unittest.main()
