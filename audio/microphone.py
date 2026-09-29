"""Audio Capture and Microphone Management for HARP.

Handles real-time audio input capture, microphone enumeration, buffering,
and debug recording to WAV files at 16kHz Mono PCM.
"""

import collections
import os
from pathlib import Path
import time
from typing import Any, Callable, Dict, List, Optional
import wave


class MicrophoneStream:
    """Manages microphone input capture with thread-safe ring buffering."""

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        chunk_duration_ms: int = 30,
        device_index: Optional[int] = None,
        save_recordings: bool = True,
        recordings_dir: str = "logs/recordings",
    ):
        self.sample_rate = sample_rate
        self.channels = channels
        self.chunk_duration_ms = chunk_duration_ms
        self.device_index = device_index
        self.save_recordings = save_recordings
        self.recordings_dir = Path(recordings_dir)

        # 16-bit PCM = 2 bytes per sample
        self.chunk_size = int(self.sample_rate * (self.chunk_duration_ms / 1000.0))
        self.bytes_per_chunk = self.chunk_size * self.channels * 2

        self.is_recording = False
        self._stream = None
        self._audio_queue: collections.deque = collections.deque(maxlen=1000)

        if self.save_recordings:
            self.recordings_dir.mkdir(parents=True, exist_ok=True)

    @classmethod
    def list_devices(cls) -> List[Dict[str, Any]]:
        """List all available audio capture devices."""
        devices = []
        try:
            import sounddevice as sd
            for i, dev in enumerate(sd.query_devices()):
                if dev.get("max_input_channels", 0) > 0:
                    devices.append({
                        "index": i,
                        "name": dev.get("name"),
                        "channels": dev.get("max_input_channels"),
                        "default_samplerate": dev.get("default_samplerate"),
                    })
        except ImportError:
            # Fallback to ALSA command parsing or return dummy if in test environment
            devices.append({"index": 0, "name": "Default ALSA Device (Simulated)", "channels": 1, "default_samplerate": 16000})
        except Exception as e:
            print(f"[Microphone] Error querying devices: {e}")

        return devices

    def start(self, callback: Optional[Callable[[bytes], None]] = None) -> bool:
        """Start capturing audio from microphone."""
        if self.is_recording:
            return True

        self.is_recording = True
        try:
            import sounddevice as sd
            import numpy as np

            def audio_callback(indata, frames, time_info, status):
                if not self.is_recording:
                    return
                # Convert float32 or int16 numpy array to 16-bit raw PCM bytes
                if indata.dtype == np.float32:
                    audio_data = (indata * 32767).clip(-32768, 32767).astype(np.int16).tobytes()
                else:
                    audio_data = indata.tobytes()

                self._audio_queue.append(audio_data)
                if callback:
                    callback(audio_data)

            self._stream = sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="int16",
                blocksize=self.chunk_size,
                device=self.device_index,
                callback=audio_callback,
            )
            self._stream.start()
            print(f"[Microphone] Audio capture started on device index {self.device_index}")
            return True
        except (ImportError, Exception) as err:
            # Fall back to native ALSA arecord pipe capture
            try:
                import subprocess
                device_str = "default"
                if self.device_index is not None:
                    device_str = str(self.device_index) if "hw:" in str(self.device_index) else f"hw:{self.device_index}"
                else:
                    # Auto-detect DMIC if present on Intel SOF DSP
                    try:
                        chk = subprocess.run(["arecord", "-l"], capture_output=True, text=True)
                        if "DMIC" in chk.stdout:
                            import re
                            m = re.search(r"card (\d+):.*device (\d+): DMIC", chk.stdout)
                            if m:
                                device_str = f"plughw:{m.group(1)},{m.group(2)}"
                    except Exception:
                        pass

                cmd = ["arecord", "-q", "-r", str(self.sample_rate), "-f", "S16_LE", "-c", str(self.channels), "-t", "raw"]
                if device_str != "default":
                    cmd.extend(["-D", device_str])
                
                self._alsa_process = subprocess.Popen(
                    cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
                )
                
                import threading
                def _alsa_reader():
                    chunk_bytes = self.bytes_per_chunk
                    while self.is_recording and self._alsa_process and self._alsa_process.stdout:
                        try:
                            data = self._alsa_process.stdout.read(chunk_bytes)
                            if not data:
                                break
                            self._audio_queue.append(data)
                            if callback:
                                callback(data)
                        except Exception:
                            break

                self._alsa_thread = threading.Thread(target=_alsa_reader, daemon=True)
                self._alsa_thread.start()
                print(f"[Microphone] Audio capture started via ALSA arecord on device {self.device_index or 'default'}")
                return True
            except Exception as e:
                print(f"[Microphone] Error starting ALSA capture: {e}")
                self.is_recording = False
                return False

    def stop(self) -> None:
        """Stop capturing audio."""
        self.is_recording = False
        if self._stream:
            try:
                self._stream.stop()
                self._stream.close()
            except Exception:
                pass
            self._stream = None

        if hasattr(self, "_alsa_process") and self._alsa_process:
            try:
                self._alsa_process.terminate()
            except Exception:
                pass
            self._alsa_process = None
        print("[Microphone] Audio capture stopped.")

    def read_chunk(self) -> Optional[bytes]:
        """Read the next PCM chunk from buffer."""
        if self._audio_queue:
            return self._audio_queue.popleft()
        return None

    def save_wav(self, pcm_bytes: bytes, filename: Optional[str] = None) -> str:
        """Save raw PCM bytes to a 16-bit 16kHz mono WAV file for debugging/logging."""
        if not filename:
            filename = f"utterance_{int(time.time() * 1000)}.wav"

        filepath = self.recordings_dir / filename
        self.recordings_dir.mkdir(parents=True, exist_ok=True)

        with wave.open(str(filepath), "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)  # 16-bit PCM = 2 bytes
            wf.setframerate(self.sample_rate)
            wf.writeframes(pcm_bytes)

        return str(filepath)
