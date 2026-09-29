"""Base Speech-to-Text (STT) Interfaces and Data Models.

Defines the contract for pluggable STT providers ensuring strict decoupling
from language modeling and LLM layers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Union


@dataclass
class STTHypothesis:
    """Individual hypothesis candidate produced during ASR decoding."""
    text: str
    asr_score: float
    confidence: float = 1.0
    lm_score: Optional[float] = None
    combined_score: Optional[float] = None


@dataclass
class STTResult:
    """Structured output returned by any STTEngine implementation."""
    raw_text: str
    normalized_text: str = ""
    confidence: float = 1.0
    alternatives: List[STTHypothesis] = field(default_factory=list)
    latency_ms: float = 0.0
    language: str = "ur"
    audio_duration_s: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "raw_text": self.raw_text,
            "normalized_text": self.normalized_text,
            "confidence": self.confidence,
            "alternatives": [
                {
                    "text": h.text,
                    "asr_score": h.asr_score,
                    "lm_score": h.lm_score,
                    "combined_score": h.combined_score,
                }
                for h in self.alternatives
            ],
            "latency_ms": self.latency_ms,
            "language": self.language,
            "audio_duration_s": self.audio_duration_s,
        }


class STTEngine(ABC):
    """Abstract Base Class for Speech-to-Text engines."""

    @abstractmethod
    def transcribe(self, audio: Union[str, bytes]) -> STTResult:
        """Transcribe audio file path or raw 16-bit 16kHz PCM bytes.

        Returns:
            STTResult: The structured transcription with raw text, alternatives,
                       and latency metrics.
        """
        pass
