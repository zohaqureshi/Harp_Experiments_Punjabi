"""Unit tests for GeminiLLMEngine."""

import os
import unittest
from llm.providers.gemini_provider import GeminiLLMEngine


class TestGeminiProvider(unittest.TestCase):

    def test_initialization(self):
        engine = GeminiLLMEngine(api_key="test_key", model_name="gemini-3.5-flash")
        self.assertEqual(engine.model_name, "gemini-3.5-flash")
        self.assertEqual(engine.api_key, "test_key")

    def test_fallback_when_empty_key(self):
        engine = GeminiLLMEngine(api_key="")
        # Force empty key even if .env exists
        engine.api_key = ""
        reply = engine.generate("سلام")
        self.assertIn("انٹرنیٹ یا کنکشن بند", reply)

    def test_parse_dual_script_and_fallback(self):
        raw = "SHAHMUKHI: کوئی گل نہیں جی۔\nGURMUKHI_TTS: ਕੋਈ ਗੱਲ ਨਹੀਂ ਜੀ."
        shah, gur = GeminiLLMEngine._parse_dual_script(raw)
        self.assertEqual(shah, "کوئی گل نہیں جی۔")
        self.assertEqual(gur, "ਕੋਈ ਗੱਲ ਨਹੀਂ ਜੀ.")

        shah_only, gur_none = GeminiLLMEngine._parse_dual_script("صرف شاہ مکھی جواب۔")
        self.assertEqual(shah_only, "صرف شاہ مکھی جواب۔")
        self.assertIsNone(gur_none)


if __name__ == "__main__":
    unittest.main()
