"""Rolling Conversation History Manager for HARP.

Maintains a bounded window of conversational turns (default 6-10 turns)
to provide contextual memory without unbounded token growth.
"""

from typing import Dict, List, Optional
from llm.prompts import HARP_SYSTEM_PROMPT


class ConversationHistory:
    """Manages rolling conversation turns bounded by max_history_turns."""

    def __init__(self, max_history_turns: int = 8, system_prompt: Optional[str] = None):
        self.max_history_turns = max_history_turns
        self.system_prompt = system_prompt or HARP_SYSTEM_PROMPT
        self._history: List[Dict[str, str]] = []

    def add_user_message(self, message: str) -> None:
        """Append user utterance to conversation history."""
        if message and message.strip():
            self._history.append({"role": "user", "content": message.strip()})
            self._truncate_if_needed()

    def add_assistant_message(self, message: str) -> None:
        """Append assistant response to conversation history."""
        if message and message.strip():
            self._history.append({"role": "assistant", "content": message.strip()})
            self._truncate_if_needed()

    def _truncate_if_needed(self) -> None:
        """Enforce maximum history turns limit (each turn = 1 user + 1 assistant)."""
        max_messages = self.max_history_turns * 2
        if len(self._history) > max_messages:
            # Keep the most recent messages
            self._history = self._history[-max_messages:]

    def get_messages(self) -> List[Dict[str, str]]:
        """Return the complete message payload including system prompt."""
        messages = [{"role": "system", "content": self.system_prompt}]
        messages.extend(self._history)
        return messages

    def clear(self) -> None:
        """Clear all conversation history while preserving system prompt."""
        self._history.clear()

    @property
    def turn_count(self) -> int:
        """Return number of user turns recorded."""
        return sum(1 for m in self._history if m["role"] == "user")
