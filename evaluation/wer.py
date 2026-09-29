"""Word Error Rate (WER) Evaluation for Shahmukhi Punjabi.

Computes both Raw WER and Normalized WER to measure the explicit contribution
of orthographic and Unicode normalization on ASR recognition accuracy.
"""

from typing import List, Tuple
from language.shahmukhi_normalizer import normalize_shahmukhi


def _levenshtein_distance(ref_words: List[str], hyp_words: List[str]) -> Tuple[int, int, int, int]:
    """Compute (substitutions, deletions, insertions, total_distance) via dynamic programming."""
    n = len(ref_words)
    m = len(hyp_words)

    # dp[i][j] stores (cost, subs, dels, ins)
    dp = [[(0, 0, 0, 0) for _ in range(m + 1)] for _ in range(n + 1)]

    for i in range(1, n + 1):
        dp[i][0] = (i, 0, i, 0)  # i deletions
    for j in range(1, m + 1):
        dp[0][j] = (j, 0, 0, j)  # j insertions

    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if ref_words[i - 1] == hyp_words[j - 1]:
                dp[i][j] = dp[i - 1][j - 1]
            else:
                sub_cost = dp[i - 1][j - 1][0] + 1
                del_cost = dp[i - 1][j][0] + 1
                ins_cost = dp[i][j - 1][0] + 1

                min_cost = min(sub_cost, del_cost, ins_cost)
                if min_cost == sub_cost:
                    prev = dp[i - 1][j - 1]
                    dp[i][j] = (min_cost, prev[1] + 1, prev[2], prev[3])
                elif min_cost == del_cost:
                    prev = dp[i - 1][j]
                    dp[i][j] = (min_cost, prev[1], prev[2] + 1, prev[3])
                else:
                    prev = dp[i][j - 1]
                    dp[i][j] = (min_cost, prev[1], prev[2], prev[3] + 1)

    return dp[n][m]


def compute_wer(reference: str, hypothesis: str, normalize: bool = False) -> float:
    """Compute Word Error Rate (WER) as float between 0.0 and 1.0 (or >1.0 on high insertions)."""
    if normalize:
        reference = normalize_shahmukhi(reference)
        hypothesis = normalize_shahmukhi(hypothesis)

    ref_words = reference.strip().split()
    hyp_words = hypothesis.strip().split()

    if not ref_words:
        return 0.0 if not hyp_words else 1.0

    cost, s, d, i = _levenshtein_distance(ref_words, hyp_words)
    return round(cost / len(ref_words), 4)


def evaluate_wer_pair(reference: str, hypothesis: str) -> dict:
    """Evaluate both Raw WER and Normalized WER for research reporting."""
    return {
        "raw_wer": compute_wer(reference, hypothesis, normalize=False),
        "normalized_wer": compute_wer(reference, hypothesis, normalize=True),
        "reference_words": len(reference.strip().split()),
        "hypothesis_words": len(hypothesis.strip().split()),
    }
