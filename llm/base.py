"""Base Abstract Interface for Conversational LLM Engines."""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional


class LLMEngine(ABC):
    """Abstract interface for LLM backends."""

    @abstractmethod
    def generate(self, message: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        """Generate response given user message and prior message history.

        Args:
            message: The current user message in Shahmukhi.
            history: Optional list of prior messages: [{"role": "user"|"assistant"|"system", "content": "..."}]

        Returns:
            str: Generated conversational response in Shahmukhi.
        """
        pass
