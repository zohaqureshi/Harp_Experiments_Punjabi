"""Generates synthetic 16kHz mono WAV fixtures for testing HARP pipeline."""

import math
from pathlib import Path
import struct
import wave


def generate_sample_wav(
    filepath: str,
    duration_s: float = 2.0,
    sample_rate: int = 16000,
    tone_freq: float = 300.0,
) -> str:
    """Generate a valid 16kHz mono 16-bit PCM WAV file with speech-like bursts."""
    num_samples = int(duration_s * sample_rate)
    samples = []

    # 300ms leading silence (pre-roll), 1.2s tone burst (speech), 500ms trailing silence (endpoint)
    silence_leading = int(0.3 * sample_rate)
    burst_duration = int(1.2 * sample_rate)

    for i in range(num_samples):
        if i < silence_leading:
            samples.append(0)
        elif i < (silence_leading + burst_duration):
            t = float(i - silence_leading) / sample_rate
            # Modulated speech-like tone
            val = int(8000 * math.sin(2 * math.pi * tone_freq * t) * math.sin(2 * math.pi * 5.0 * t))
            samples.append(val)
        else:
            samples.append(0)

    pcm_data = struct.pack(f"<{num_samples}h", *samples)

    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(filepath, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(pcm_data)

    print(f"Sample WAV generated: {filepath}")
    return filepath


if __name__ == "__main__":
    generate_sample_wav("samples/test_greeting.wav")
