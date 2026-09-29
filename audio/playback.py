"""Audio Playback Module for HARP.

Handles playing synthesized TTS audio, monitoring playback state,
and stopping playback for conversational interruption (barge-in).
"""

import os
from pathlib import Path
import subprocess
import threading
import time
from typing import Callable, Optional


class AudioPlayer:
    """Manages audio playback through system speakers."""

    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate
        self._is_playing = False
        self._stop_requested = False
        self._playback_thread: Optional[threading.Thread] = None
        self._current_process: Optional[subprocess.Popen] = None
        self._on_finish_callback: Optional[Callable[[], None]] = None

    @property
    def is_playing(self) -> bool:
        """Check if audio is currently playing."""
        return self._is_playing

    def play_wav(
        self,
        wav_path: str,
        on_finish: Optional[Callable[[], None]] = None,
        blocking: bool = False,
    ) -> bool:
        """Play a WAV file either asynchronously or blocking."""
        if not os.path.exists(wav_path):
            print(f"[AudioPlayer] File not found: {wav_path}")
            return False

        self.stop()
        self._is_playing = True
        self._stop_requested = False
        self._on_finish_callback = on_finish

        if blocking:
            self._play_file_worker(wav_path)
            return True
        else:
            self._playback_thread = threading.Thread(
                target=self._play_file_worker, args=(wav_path,), daemon=True
            )
            self._playback_thread.start()
            return True

    def _play_file_worker(self, wav_path: str) -> None:
        """Background worker that attempts playback using sounddevice, aplay, or ffplay."""
        try:
            # 1. Try PulseAudio paplay or PipeWire pw-play
            player_bin = None
            import shutil
            if shutil.which("paplay"):
                player_bin = "paplay"
            elif shutil.which("pw-play"):
                player_bin = "pw-play"

            if player_bin:
                cmd = [player_bin, wav_path]
                self._current_process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                while self._current_process.poll() is None and not self._stop_requested:
                    time.sleep(0.05)
                if self._stop_requested and self._current_process:
                    self._current_process.terminate()
            else:
                # 2. Try ALSA aplay command
                cmd = ["aplay", "-q", wav_path]
                self._current_process = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                while self._current_process.poll() is None and not self._stop_requested:
                    time.sleep(0.05)
                if self._stop_requested and self._current_process:
                    self._current_process.terminate()
        except Exception as e:
            print(f"[AudioPlayer] Playback error: {e}")
        finally:
            self._is_playing = False
            self._current_process = None
            if self._on_finish_callback and not self._stop_requested:
                try:
                    self._on_finish_callback()
                except Exception:
                    pass

    def stop(self) -> None:
        """Immediately stop any current playback (barge-in)."""
        self._stop_requested = True
        self._is_playing = False

        if self._current_process:
            try:
                self._current_process.terminate()
            except Exception:
                pass
            self._current_process = None

        try:
            import sounddevice as sd
            sd.stop()
        except Exception:
            pass

        if self._playback_thread and self._playback_thread.is_alive():
            self._playback_thread.join(timeout=0.2)
        self._playback_thread = None
