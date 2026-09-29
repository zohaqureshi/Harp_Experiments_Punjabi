"""ASR Decoding and N-best Candidate Extraction.

Handles extracting and structuring multiple hypotheses from Whisper/ASR beams
for downstream KenLM scoring.
"""

from typing import Any, Dict, List, Optional
from stt.base import STTHypothesis


class ASRDecoder:
    """Extracts and standardizes candidate hypotheses from ASR decoder outputs."""

    @staticmethod
    def extract_candidates_from_segments(segments: List[Any]) -> List[STTHypothesis]:
        """Convert engine-specific segments/beams into a clean list of STTHypothesis."""
        candidates: List[STTHypothesis] = []
        if not segments:
            return candidates

        for seg in segments:
            # Handle faster-whisper segment objects or dictionaries
            text = getattr(seg, "text", "") if hasattr(seg, "text") else seg.get("text", "")
            text = text.strip()
            if not text:
                continue

            # In faster-whisper, avg_logprob represents the token log probability
            avg_logprob = getattr(seg, "avg_logprob", -1.0) if hasattr(seg, "avg_logprob") else seg.get("avg_logprob", -1.0)

            candidates.append(
                STTHypothesis(
                    text=text,
                    asr_score=float(avg_logprob),
                    confidence=max(0.0, min(1.0, 1.0 + (avg_logprob / 5.0))),
                )
            )

        return candidates
