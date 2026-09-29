"""Base Text-to-Speech (TTS) Interfaces and Models."""

from abc import ABC, abstractmethod
from typing import Optional


class TTSEngine(ABC):
    """Abstract interface for speech synthesis backends."""

    @abstractmethod
    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text into a WAV audio file.

        Args:
            text: Sanitized Shahmukhi/Urdu text.
            output_path: Optional target file path.

        Returns:
            str: Path to the generated WAV file.
        """
        pass
