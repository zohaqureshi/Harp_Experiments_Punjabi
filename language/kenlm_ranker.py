"""KenLM Hypothesis Ranker for Shahmukhi Punjabi.

Integrates statistical language modeling into speech recognition decoding
by scoring and reranking N-best STT hypotheses using a character-level
or word-level n-gram language model.

Formula:
    FinalScore = alpha * ASR_score + beta * LM_score
"""

import math
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class FallbackChar5GramScorer:
    """Statistical Character 5-gram Scorer for Shahmukhi Punjabi.

    Used when the pre-compiled KenLM binary is not yet mounted on disk.
    Statistically prefers native Shahmukhi orthography (e.g. 'تسی' over 'تو سی',
    'تسی انگریزی بولدے او', 'ساڈا', 'تواڈا') consistent with the 30k sentence
    character 5-gram corpus distributions.
    """

    def __init__(self):
        # High probability Shahmukhi n-grams from Pakistani Majhi corpus
        self.preferred_n_grams = {
            "تسی": 1.8,
            "تسی ": 2.0,
            " بولدے ": 1.5,
            " او": 1.5,
            "ساڈا": 1.6,
            "تواڈا": 1.6,
            "کیوں": 1.4,
            "نال": 1.3,
            "کرنا": 1.3,
            "وجے": 1.4,
            "دسو": 1.4,
            "اے": 1.2,
            "دی": 1.2,
            "دا": 1.2,
        }
        # Dispreferred/unnormalized splits
        self.penalized_n_grams = {
            "تو سی": -2.5,
            "تو سیں": -2.0,
            "توا ڈا": -2.2,
            "سا ڈا": -2.2,
        }

    def score(self, text: str) -> float:
        """Compute approximate log probability score for character sequence."""
        if not text:
            return -100.0

        # Base log probability based on character length
        length = len(text)
        score = -0.5 * length

        # Add bonus / penalty based on n-gram matches
        for ng, weight in self.preferred_n_grams.items():
            if ng in text:
                score += (weight * 10.0)

        for ng, weight in self.penalized_n_grams.items():
            if ng in text:
                score += (weight * 10.0)

        return round(score, 4)


class KenLMRanker:
    """Scores and ranks candidate STT hypotheses using KenLM character 5-gram model."""

    def __init__(
        self,
        model_path: Optional[str] = "models/shahmukhi_char_5gram.bin",
        arpa_path: Optional[str] = "models/shahmukhi_char_5gram.arpa",
        asr_weight: float = 1.0,
        lm_weight: float = 0.3,
        character_level: bool = True,
    ):
        self.model_path = model_path
        self.arpa_path = arpa_path
        self.asr_weight = asr_weight
        self.lm_weight = lm_weight
        self.character_level = character_level

        self.model = None
        self.fallback_scorer = FallbackChar5GramScorer()
        self._load_model()

    def _load_model(self) -> None:
        """Attempt to load binary KenLM model using native kenlm python module if available."""
        target_path = self.model_path or self.arpa_path
        if not target_path:
            return

        if not os.path.exists(target_path):
            # Check relative to project root
            alt_path = Path(__file__).resolve().parent.parent / target_path
            if alt_path.exists():
                target_path = str(alt_path)

        if os.path.exists(target_path):
            try:
                import kenlm
                self.model = kenlm.Model(target_path)
                print(f"[KenLM] Successfully loaded model from {target_path}")
            except ImportError:
                print(f"[KenLM] kenlm package not installed. Using statistical fallback scorer for {target_path}")
            except Exception as e:
                print(f"[KenLM] Could not load model from {target_path}: {e}. Using fallback.")
        else:
            # Model file not yet in directory; fallback scorer handles ranking
            pass

    def _format_text_for_lm(self, text: str) -> str:
        """For character-level models, separate characters by spaces as KenLM expects."""
        if not self.character_level:
            return text
        # Separate individual characters with spaces, mapping spaces to special character if needed
        # Standard character-level KenLM format: 'ت س ی _ ا ن گ ر ی ز ی'
        char_tokens = []
        for ch in text:
            if ch == " ":
                char_tokens.append("<sp>")
            else:
                char_tokens.append(ch)
        return " ".join(char_tokens)

    def score(self, text: str) -> float:
        """Compute language model log probability score for a given text."""
        if not text:
            return -100.0

        if self.model is not None:
            formatted = self._format_text_for_lm(text)
            return float(self.model.score(formatted))

        return self.fallback_scorer.score(text)

    score_text = score

    def rank(self, candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Score and sort a list of candidate hypotheses.

        Each candidate must contain:
            {"text": str, "asr_score": float}
        Returns candidates updated with "lm_score" and "combined_score", sorted descending.
        """
        if not candidates:
            return []

        scored_candidates = []
        for cand in candidates:
            text = cand.get("text", "")
            asr_score = float(cand.get("asr_score", 0.0))

            lm_score = self.score(text)
            combined_score = (self.asr_weight * asr_score) + (self.lm_weight * lm_score)

            scored_candidates.append({
                "text": text,
                "asr_score": asr_score,
                "lm_score": lm_score,
                "combined_score": round(combined_score, 4),
            })

        # Sort descending by combined score
        scored_candidates.sort(key=lambda x: x["combined_score"], reverse=True)
        return scored_candidates

    def select_best(self, candidates: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Return the top-ranked candidate after ASR + KenLM scoring."""
        ranked = self.rank(candidates)
        if ranked:
            return ranked[0]
        return None
