"""TTS Playback Manager.

Coordinates speech synthesis and audio playback with echo cancellation
and state machine notifications.
"""

from typing import Callable, Optional
from audio.echo_control import EchoController
from audio.playback import AudioPlayer
from tts.base import TTSEngine


class TTSPlaybackManager:
    """Coordinates TTS engine and audio player."""

    def __init__(
        self,
        tts_engine: TTSEngine,
        audio_player: AudioPlayer,
        echo_controller: Optional[EchoController] = None,
    ):
        self.tts_engine = tts_engine
        self.player = audio_player
        self.echo_controller = echo_controller

    def speak(
        self,
        text: str,
        on_finish: Optional[Callable[[], None]] = None,
        blocking: bool = False,
    ) -> Optional[str]:
        """Synthesize text and play audio."""
        if not text or not text.strip():
            if on_finish:
                on_finish()
            return None

        # Synthesize audio file
        audio_file = self.tts_engine.synthesize(text)
        if not audio_file:
            if on_finish:
                on_finish()
            return None

        # Notify echo controller before playback begins
        if self.echo_controller:
            self.echo_controller.notify_speech_started()

        def _internal_finish():
            if self.echo_controller:
                self.echo_controller.notify_speech_stopped()
            if on_finish:
                on_finish()

        self.player.play_wav(audio_file, on_finish=_internal_finish, blocking=blocking)
        return audio_file

    def stop(self) -> None:
        """Stop current speech immediately."""
        self.player.stop()
        if self.echo_controller:
            self.echo_controller.notify_speech_stopped()
