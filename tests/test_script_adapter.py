"""Unit tests for Architecture 2 ScriptAdapter (Gurmukhi to Shahmukhi)."""

import unittest
from architecture2.script_adapter import ScriptAdapter, gurmukhi_to_shahmukhi


class TestScriptAdapter(unittest.TestCase):
    """Test suite for Gurmukhi to Shahmukhi script adaptation."""

    def setUp(self):
        self.adapter = ScriptAdapter()

    def test_empty_and_whitespace(self):
        """Test edge cases with empty strings and whitespace."""
        self.assertEqual(self.adapter.convert(""), "")
        self.assertEqual(self.adapter.convert("   "), "")
        self.assertEqual(gurmukhi_to_shahmukhi(""), "")

    def test_basic_pronouns_and_particles(self):
        """Test high frequency pronouns, interrogatives, and particles."""
        self.assertEqual(self.adapter.convert("ਮੈਂ"), "میں")
        self.assertEqual(self.adapter.convert("ਤੁਸੀਂ"), "تسیں")
        self.assertEqual(self.adapter.convert("ਅਸੀਂ"), "اسیں")
        self.assertEqual(self.adapter.convert("ਕੀ"), "کی")
        self.assertEqual(self.adapter.convert("ਕਿਵੇਂ"), "کیویں")
        self.assertEqual(self.adapter.convert("ਕਿਉਂ"), "کیوں")
        self.assertEqual(self.adapter.convert("ਨਹੀਂ"), "نہیں")
        self.assertEqual(self.adapter.convert("ਕੁਝ"), "کجھ")
        self.assertEqual(self.adapter.convert("ਕੁੱਝ"), "کجھ")

    def test_core_verbs_and_tenses(self):
        """Test core Punjabi verb conjugations."""
        self.assertEqual(self.adapter.convert("ਕੀਤਾ"), "کیتا")
        self.assertEqual(self.adapter.convert("ਦਿੱਤਾ"), "دتا")
        self.assertEqual(self.adapter.convert("ਕਰ"), "کر")
        self.assertEqual(self.adapter.convert("ਚਲੋ"), "چلو")
        self.assertEqual(self.adapter.convert("ਚਲਦੇ"), "چلدے")
        self.assertEqual(self.adapter.convert("ਚਲਦਿਆਂ"), "چلدیاں")
        self.assertEqual(self.adapter.convert("ਗਿਆ"), "گیا")
        self.assertEqual(self.adapter.convert("ਲਿਆ"), "لیا")

    def test_temporal_and_adverbs(self):
        """Test temporal adverbs, locatives, and quantifiers."""
        self.assertEqual(self.adapter.convert("ਅੱਜ"), "اج")
        self.assertEqual(self.adapter.convert("ਹੁਣ"), "ہن")
        self.assertEqual(self.adapter.convert("ਸਾਰਾ"), "سارا")
        self.assertEqual(self.adapter.convert("ਸਾਰੇ"), "سارے")
        self.assertEqual(self.adapter.convert("ਦਿਨ"), "دن")
        self.assertEqual(self.adapter.convert("ਵਿੱਚ"), "وچ")
        self.assertEqual(self.adapter.convert("ਬਾਹਰ"), "باہر")
        self.assertEqual(self.adapter.convert("ਰੌਲਾ"), "رولا")

    def test_nuqta_and_aspirate_consonants(self):
        """Test aspirated consonants and Persian-Arabic loan sounds."""
        self.assertEqual(self.adapter.convert("ਸ਼ੁਕਰੀਆ"), "شکریہ")
        self.assertEqual(self.adapter.convert("ਜ਼ਾਇਆ"), "ضائع")
        self.assertEqual(self.adapter.convert("ਠਹਿਰ"), "ٹھہر")
        self.assertEqual(self.adapter.convert("ਧਿਆਨ"), "دھیان")

    def test_phase3_real_audio_01_transcription(self):
        """Test conversion of real Phase 3 Audio 01 transcripts."""
        # RNNT model transcript
        rnnt_input = "ਮੈਂ ਅੱਜ ਕੁੱਝ ਨਹੀਂ ਕੀਤਾ ਸਾਰੇ ਦਿਨ ਵਿੱਚ ਸਾਰਾ ਦਿਨ ਜ਼ਾਇਆ ਕਰ ਦਿੱਤਾ ਮੈਂ"
        rnnt_expected = "میں اج کجھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں"
        self.assertEqual(self.adapter.convert(rnnt_input), rnnt_expected)

        # CTC model transcript
        ctc_input = "ਮੈਂ ਅੱਜ ਕਝ ਨਹੀਂ ਕੀਤਾ ਸਾਰੇ ਦਿਨੇ ਵਿੱਚ ਸਾਰਾ ਦਿਨ ਜ਼ਆ ਕਰ ਦਿੱਤਾ ਮੈਂ"
        ctc_expected = "میں اج کجھ نہیں کیتا سارے دنے وچ سارا دن ضائع کر دتا میں"
        self.assertEqual(self.adapter.convert(ctc_input), ctc_expected)

    def test_phase3_real_audio_02_transcription(self):
        """Test conversion of real Phase 3 Audio 02 transcripts."""
        # RNNT model transcript
        rnnt_input = "ਚਲੋ ਠਹਿਰ ਰੋਲਾ ਪਾਨ ਚਲਦਿਆਂ ਬਾਹਰ"
        rnnt_expected = "چلو ٹھہر رولا پان چلدیاں باہر"
        self.assertEqual(self.adapter.convert(rnnt_input), rnnt_expected)

        # CTC model transcript
        ctc_input = "ਚਲ ਉਠਿਆਰ ਰੌਲਾ ਪਾਨ ਚਲਦੇ ਆ ਬਾਹਰ"
        ctc_expected = "چل او یار رولا پان چلدے آ باہر"
        self.assertEqual(self.adapter.convert(ctc_input), ctc_expected)

    def test_mixed_text_and_punctuation(self):
        """Test that English tokens, digits, and punctuation marks are preserved intact."""
        text = "ਮੈਂ 100 ਰੁਪਏ ਦਿੱਤੇ! (HARP Robot)"
        converted = self.adapter.convert(text)
        self.assertIn("میں", converted)
        self.assertIn("100", converted)
        self.assertIn("!", converted)
        self.assertIn("(HARP Robot)", converted)

    def test_subword_rule_transliteration_fallback(self):
        """Test rule-based transliteration on out-of-vocabulary Gurmukhi tokens."""
        # 'ਕਿਤਾਬ' (kitaab) -> 'کتاب'
        res = self.adapter.convert("ਕਿਤਾਬ")
        self.assertIn("کتاب", res)


if __name__ == "__main__":
    unittest.main()
