"""Unit tests for Audio VAD and Echo Control."""

import struct
import unittest
from audio.vad import VADDetector
from audio.echo_control import EchoController


class TestAudioVAD(unittest.TestCase):

    def setUp(self):
        self.vad = VADDetector(
            sample_rate=16000,
            chunk_duration_ms=30,
            pre_roll_ms=90,          # 3 chunks
            silence_timeout_ms=90,   # 3 chunks
            energy_threshold=0.01,
            mode="energy_fallback",
        )

    def _generate_pcm_chunk(self, amplitude: int, samples: int = 480) -> bytes:
        """Generate 30ms of constant amplitude 16-bit PCM."""
        return struct.pack(f"<{samples}h", *([amplitude] * samples))

    def test_silence_detection(self):
        silence_chunk = self._generate_pcm_chunk(0)
        self.assertFalse(self.vad.is_speech_frame(silence_chunk))

    def test_speech_energy_detection(self):
        speech_chunk = self._generate_pcm_chunk(10000)
        self.assertTrue(self.vad.is_speech_frame(speech_chunk))

    def test_utterance_extraction_lifecycle(self):
        silence_chunk = self._generate_pcm_chunk(0)
        speech_chunk = self._generate_pcm_chunk(10000)

        # 1. Background silence -> returns None
        for _ in range(5):
            res = self.vad.process_chunk(silence_chunk)
            self.assertIsNone(res)

        # 2. Speech onset and continuation -> returns None
        for _ in range(5):
            res = self.vad.process_chunk(speech_chunk)
            self.assertIsNone(res)

        # 3. Trailing silence up to timeout -> utterance emitted!
        utterance = None
        for _ in range(3):
            res = self.vad.process_chunk(silence_chunk)
            if res is not None:
                utterance = res

        self.assertIsNotNone(utterance)
        # Utterance should contain pre-roll + 5 speech frames + 3 silence frames
        self.assertGreater(len(utterance), 0)


class TestEchoController(unittest.TestCase):

    def test_echo_suppression(self):
        controller = EchoController(mute_while_speaking=True, post_speech_cooldown_ms=100)
        self.assertFalse(controller.should_ignore_input())

        controller.notify_speech_started()
        self.assertTrue(controller.should_ignore_input())

        controller.notify_speech_stopped()
        # Immediately after, within cooldown window, should still ignore
        self.assertTrue(controller.should_ignore_input())


if __name__ == "__main__":
    unittest.main()
