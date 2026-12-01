"""Unit tests for TTS Text Processor."""

import unittest
from language.tts_text_processor import TTSTextProcessor, sanitize_for_tts


class TestTTSTextProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = TTSTextProcessor(add_final_pause=True)

    def test_markdown_and_bullets_removal(self):
        raw = "ایہہ **اہم** گل اے۔\n* پوائنٹ نمبر 1\n* پوائنٹ نمبر 2"
        sanitized = sanitize_for_tts(raw)
        self.assertNotIn("**", sanitized)
        self.assertNotIn("*", sanitized)
        self.assertIn("ایہہ اہم گَل اے۔", sanitized)

    def test_phonetic_respelling(self):
        raw = "تہاڈا کیہڑا کم ہوندا اے؟"
        respelled = self.processor.phonetically_respell(raw)
        self.assertIn("تَواڈا", respelled)
        self.assertIn("کَیڑا", respelled)
        self.assertIn("ہُندا", respelled)

    def test_url_removal(self):
        raw = "تسیں ساڈی ویب سائٹ https://harp-robotics.org ویکھ سکدے او۔"
        sanitized = sanitize_for_tts(raw)
        self.assertNotIn("https://", sanitized)
        self.assertNotIn("harp-robotics", sanitized)

    def test_code_block_removal(self):
        raw = "کوڈ ویکھو: ```python\nprint('hello')\n``` گل ختم۔"
        sanitized = sanitize_for_tts(raw)
        self.assertNotIn("```", sanitized)
        self.assertNotIn("print('hello')", sanitized)

    def test_emoji_removal(self):
        raw = "خوش آمدید! 😊🤖 تسی کیویں او؟"
        sanitized = sanitize_for_tts(raw)
        self.assertNotIn("😊", sanitized)
        self.assertNotIn("🤖", sanitized)
        self.assertIn("خوش آمدید", sanitized)

    def test_final_pause_added(self):
        raw = "مینوں پتہ چل گیا"
        sanitized = sanitize_for_tts(raw)
        self.assertTrue(sanitized.endswith("۔") or sanitized.endswith("."))

    def test_punjabi_tts_defaults_and_forced_lang_pa(self):
        import os
        import tempfile
        from unittest.mock import MagicMock, patch
        from config_loader import TTSConfig
        from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine

        defaults = TTSConfig()
        self.assertEqual(defaults.backend, "gtts_punjabi")
        self.assertEqual(defaults.voice, "pa")

        with tempfile.TemporaryDirectory() as tmpdir:
            engine = GTTSNativePunjabiEngine(output_dir=tmpdir, lang="ur")
            self.assertEqual(engine.lang, "pa")

            fake_gtts_instance = MagicMock()
            fake_sound = MagicMock()
            fake_sound.samples = b"\x00\x00" * 160
            out_wav = os.path.join(tmpdir, "test_forced_pa.wav")
            with patch("gtts.gTTS", return_value=fake_gtts_instance) as mock_gtts, \
                 patch("miniaudio.decode_file", return_value=fake_sound):
                out = engine.synthesize("کوئی گل نہیں جی", output_path=out_wav)
                self.assertEqual(out, out_wav)
                mock_gtts.assert_called_once()
                _, kwargs = mock_gtts.call_args
                self.assertEqual(kwargs["lang"], "pa")


if __name__ == "__main__":
    unittest.main()
