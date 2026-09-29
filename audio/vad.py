"""Voice Activity Detection (VAD) and Endpointing for HARP.

Detects utterance boundaries (speech start -> speech continuation -> speech completion)
using pre-roll circular buffering and trailing silence timeout detection.
"""

import collections
import math
import struct
from typing import Callable, Deque, List, Optional


class VADDetector:
    """Detects speech activity and extracts complete conversational utterances."""

    def __init__(
        self,
        sample_rate: int = 16000,
        chunk_duration_ms: int = 30,
        pre_roll_ms: int = 300,
        silence_timeout_ms: int = 650,
        speech_pad_ms: int = 200,
        energy_threshold: float = 0.015,
        mode: str = "energy_fallback",
    ):
        self.sample_rate = sample_rate
        self.chunk_duration_ms = chunk_duration_ms
        self.pre_roll_ms = pre_roll_ms
        self.silence_timeout_ms = silence_timeout_ms
        self.speech_pad_ms = speech_pad_ms
        self.energy_threshold = energy_threshold
        self.mode = mode

        # Buffer calculations
        self.chunk_size = int(self.sample_rate * (self.chunk_duration_ms / 1000.0))
        self.pre_roll_chunks = max(1, int(self.pre_roll_ms / self.chunk_duration_ms))
        self.silence_timeout_chunks = max(1, int(self.silence_timeout_ms / self.chunk_duration_ms))
        self.speech_pad_chunks = max(1, int(self.speech_pad_ms / self.chunk_duration_ms))

        # Circular buffer for pre-roll (contains audio immediately before speech start)
        self.pre_roll_buffer: Deque[bytes] = collections.deque(maxlen=self.pre_roll_chunks)

        # State tracking
        self.is_speaking = False
        self.silence_chunk_count = 0
        self.speech_frames: List[bytes] = []

        # Optional webrtcvad engine
        self._webrtc_vad = None
        if self.mode == "webrtc":
            try:
                import webrtcvad
                self._webrtc_vad = webrtcvad.Vad(2)  # Aggressiveness mode 2
            except ImportError:
                print("[VAD] webrtcvad package not found, defaulting to energy VAD.")
                self.mode = "energy_fallback"

    def _compute_rms(self, pcm_chunk: bytes) -> float:
        """Compute Root Mean Square (RMS) energy normalized to [0.0, 1.0]."""
        num_samples = len(pcm_chunk) // 2
        if num_samples == 0:
            return 0.0

        shorts = struct.unpack(f"<{num_samples}h", pcm_chunk)
        sum_sq = sum(s * s for s in shorts)
        mean_sq = sum_sq / num_samples
        rms = math.sqrt(mean_sq)
        # Normalize to 0.0 - 1.0 relative to 32767
        return rms / 32767.0

    def is_speech_frame(self, pcm_chunk: bytes) -> bool:
        """Evaluate whether a 30ms PCM chunk contains speech."""
        if self._webrtc_vad is not None:
            try:
                return self._webrtc_vad.is_speech(pcm_chunk, self.sample_rate)
            except Exception:
                pass

        # Energy-based speech detector
        rms = self._compute_rms(pcm_chunk)
        return rms >= self.energy_threshold

    def process_chunk(self, pcm_chunk: bytes) -> Optional[bytes]:
        """Process a stream of PCM chunks.

        Returns:
            bytes: Full utterance (pre-roll + speech + speech_pad) when speech end is detected.
            None: While listening or still speaking.
        """
        has_speech = self.is_speech_frame(pcm_chunk)

        if not self.is_speaking:
            if has_speech:
                # Speech onset detected!
                self.is_speaking = True
                self.silence_chunk_count = 0
                self.speech_frames = list(self.pre_roll_buffer)
                self.speech_frames.append(pcm_chunk)
            else:
                # Maintain pre-roll circular buffer
                self.pre_roll_buffer.append(pcm_chunk)
            return None
        else:
            # Currently in an active speech segment
            self.speech_frames.append(pcm_chunk)

            if has_speech:
                # Reset silence counter if speech continues
                self.silence_chunk_count = 0
            else:
                self.silence_chunk_count += 1

                # Endpoint reached if silence duration exceeds timeout threshold
                if self.silence_chunk_count >= self.silence_timeout_chunks:
                    self.is_speaking = False
                    self.silence_chunk_count = 0
                    utterance = b"".join(self.speech_frames)
                    self.speech_frames = []
                    self.pre_roll_buffer.clear()
                    return utterance

            return None

    def reset(self) -> None:
        """Reset VAD internal state."""
        self.is_speaking = False
        self.silence_chunk_count = 0
        self.speech_frames.clear()
        self.pre_roll_buffer.clear()
