"""Acoustic Feedback and Echo Control for HARP.

Prevents the robot from transcribing its own speech synthesis output,
avoiding infinite conversational loops.
"""

import time
from typing import Optional


class EchoController:
    """Manages input muting and echo suppression during speech output."""

    def __init__(self, mute_while_speaking: bool = True, post_speech_cooldown_ms: int = 400):
        self.mute_while_speaking = mute_while_speaking
        self.post_speech_cooldown_ms = post_speech_cooldown_ms
        self._is_robot_speaking = False
        self._last_speech_stop_time: float = 0.0

    def notify_speech_started(self) -> None:
        """Called when TTS playback begins."""
        self._is_robot_speaking = True

    def notify_speech_stopped(self) -> None:
        """Called when TTS playback concludes or is interrupted."""
        self._is_robot_speaking = False
        self._last_speech_stop_time = time.time()

    def should_ignore_input(self) -> bool:
        """Check if incoming microphone audio should be discarded."""
        if not self.mute_while_speaking:
            return False

        if self._is_robot_speaking:
            return True

        # Acoustic cooldown window immediately after robot stops speaking
        elapsed_ms = (time.time() - self._last_speech_stop_time) * 1000.0
        if elapsed_ms < self.post_speech_cooldown_ms:
            return True

        return False
