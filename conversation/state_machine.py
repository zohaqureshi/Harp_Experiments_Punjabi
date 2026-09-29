"""Conversation State Machine for HARP.

Enforces strict lifecycle states:
IDLE -> LISTENING -> TRANSCRIBING -> THINKING -> SPEAKING -> LISTENING
Provides state observation callbacks and error recovery.
"""

from enum import Enum
import threading
from typing import Callable, List, Optional


class ConversationState(str, Enum):
    """Observable states of the conversational voice agent."""
    IDLE = "IDLE"
    LISTENING = "LISTENING"
    TRANSCRIBING = "TRANSCRIBING"
    THINKING = "THINKING"
    SPEAKING = "SPEAKING"
    ERROR = "ERROR"


class ConversationStateMachine:
    """State Machine governing HARP conversational turn transitions."""

    # Valid state transition graph
    VALID_TRANSITIONS = {
        ConversationState.IDLE: [ConversationState.LISTENING, ConversationState.ERROR],
        ConversationState.LISTENING: [ConversationState.TRANSCRIBING, ConversationState.IDLE, ConversationState.ERROR],
        ConversationState.TRANSCRIBING: [ConversationState.THINKING, ConversationState.LISTENING, ConversationState.ERROR],
        ConversationState.THINKING: [ConversationState.SPEAKING, ConversationState.LISTENING, ConversationState.ERROR],
        ConversationState.SPEAKING: [ConversationState.LISTENING, ConversationState.IDLE, ConversationState.ERROR],
        ConversationState.ERROR: [ConversationState.IDLE, ConversationState.LISTENING],
    }

    def __init__(self, initial_state: ConversationState = ConversationState.IDLE):
        self._state = initial_state
        self._lock = threading.RLock()
        self._listeners: List[Callable[[ConversationState, ConversationState], None]] = []

    @property
    def current_state(self) -> ConversationState:
        with self._lock:
            return self._state

    def add_state_listener(self, listener: Callable[[ConversationState, ConversationState], None]) -> None:
        """Register a callback for state changes: func(old_state, new_state)."""
        with self._lock:
            if listener not in self._listeners:
                self._listeners.append(listener)

    def transition_to(self, new_state: ConversationState) -> bool:
        """Attempt to transition to new_state."""
        with self._lock:
            old_state = self._state
            if new_state == old_state:
                return True

            valid_targets = self.VALID_TRANSITIONS.get(old_state, [])
            if new_state not in valid_targets:
                print(f"[StateMachine] Illegal transition: {old_state.value} -> {new_state.value}")
                return False

            self._state = new_state
            # Notify listeners
            for callback in self._listeners:
                try:
                    callback(old_state, new_state)
                except Exception as e:
                    print(f"[StateMachine] Listener error: {e}")

            return True

    def reset_to_listening(self) -> None:
        """Safety recovery method returning machine to LISTENING state."""
        with self._lock:
            if self._state == ConversationState.ERROR:
                self.transition_to(ConversationState.LISTENING)
            else:
                self._state = ConversationState.LISTENING
