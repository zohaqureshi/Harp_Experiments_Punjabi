"""Mock TTS Provider for Offline Testing and CI."""

import math
from pathlib import Path
import struct
import time
from typing import Optional
import wave
from tts.base import TTSEngine


class MockTTSEngine(TTSEngine):
    """Generates synthetic test WAV audio files without external network calls."""

    def __init__(self, output_dir: str = "logs/tts", sample_rate: int = 16000):
        self.output_dir = Path(output_dir)
        self.sample_rate = sample_rate
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        if not output_path:
            output_path = str(self.output_dir / f"tts_mock_{int(time.time() * 1000)}.wav")

        # Estimate duration: ~0.15s per word, minimum 0.5s
        words = len(text.split())
        duration_s = max(0.5, words * 0.15)
        num_samples = int(self.sample_rate * duration_s)

        # Generate a gentle 440 Hz tone fading out to silence
        samples = []
        freq = 440.0
        for i in range(num_samples):
            t = float(i) / self.sample_rate
            # Sine wave with exponential decay
            val = int(3000 * math.sin(2.0 * math.pi * freq * t) * math.exp(-2.0 * t / duration_s))
            samples.append(val)

        pcm_data = struct.pack(f"<{num_samples}h", *samples)

        with wave.open(output_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(pcm_data)

        return output_path
