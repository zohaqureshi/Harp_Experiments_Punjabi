"""Character Error Rate (CER) Evaluation for Shahmukhi Punjabi.

Computes both Raw CER and Normalized CER at character level.
"""

from typing import List, Tuple
from language.shahmukhi_normalizer import normalize_shahmukhi
from evaluation.wer import _levenshtein_distance


def compute_cer(reference: str, hypothesis: str, normalize: bool = False) -> float:
    """Compute Character Error Rate (CER)."""
    if normalize:
        reference = normalize_shahmukhi(reference)
        hypothesis = normalize_shahmukhi(hypothesis)

    # Convert to characters (excluding whitespace or including whitespace depending on mode)
    ref_chars = list(reference.replace(" ", ""))
    hyp_chars = list(hypothesis.replace(" ", ""))

    if not ref_chars:
        return 0.0 if not hyp_chars else 1.0

    cost, s, d, i = _levenshtein_distance(ref_chars, hyp_chars)
    return round(cost / len(ref_chars), 4)


def evaluate_cer_pair(reference: str, hypothesis: str) -> dict:
    """Evaluate both Raw CER and Normalized CER for research reporting."""
    return {
        "raw_cer": compute_cer(reference, hypothesis, normalize=False),
        "normalized_cer": compute_cer(reference, hypothesis, normalize=True),
        "reference_chars": len(reference.replace(" ", "")),
        "hypothesis_chars": len(hypothesis.replace(" ", "")),
    }
