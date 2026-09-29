"""Unit tests for Shahmukhi Normalizer."""

import unittest
from language.shahmukhi_normalizer import ShahmukhiNormalizer, normalize_shahmukhi


class TestShahmukhiNormalizer(unittest.TestCase):

    def setUp(self):
        self.normalizer = ShahmukhiNormalizer()

    def test_unicode_and_whitespace(self):
        # Multiple spaces and zero-width spaces
        raw = "تسی   کی    کر   رہے   او؟"
        expected = "تسی کی کر رہے او؟"
        self.assertEqual(normalize_shahmukhi(raw), expected)

    def test_diacritic_stripping(self):
        # Arabic aerab: Zabar, Zer, Pesh, Tashdeed
        raw = "تَسِی کِی کَر رَہے اَو؟"
        res = normalize_shahmukhi(raw)
        self.assertNotIn("\u064e", res)
        self.assertNotIn("\u0650", res)
        self.assertNotIn("\u064f", res)

    def test_arabic_kaf_standardization(self):
        # Arabic Kaf (ك \u0643) -> Urdu Keheh (ک \u06a9)
        arabic_kaf_text = "\u0643\u06cc \u062d\u0627\u0644 \u0627\u06d2"  # كی حال اے
        normalized = normalize_shahmukhi(arabic_kaf_text)
        self.assertNotIn("\u0643", normalized)
        self.assertIn("\u06a9", normalized)

    def test_arabic_yeh_standardization(self):
        # Arabic Yeh (\u064a) -> Farsi Yeh (\u06cc)
        arabic_yeh_text = "\u062a\u0633\u064a"  # تسي with Arabic Yeh
        normalized = normalize_shahmukhi(arabic_yeh_text)
        self.assertNotIn("\u064a", normalized)
        self.assertIn("\u06cc", normalized)

    def test_orthographic_unions(self):
        # "تو سی" -> "تسی"
        raw = "تو سی کی کر رہے او؟"
        normalized = normalize_shahmukhi(raw)
        self.assertIn("تسی", normalized)
        self.assertNotIn("تو سی", normalized)

    def test_mixed_english_code_switching(self):
        # Ensure English words like "robotics lab", "schedule" are preserved
        raw = "مینوں  robotics lab  دا   schedule   دسو۔"
        normalized = normalize_shahmukhi(raw)
        self.assertEqual(normalized, "مینوں robotics lab دا schedule دسو۔")

    def test_punctuation_standardization(self):
        # Standardize ASCII ? to Urdu ؟ and comma , to Urdu ،
        raw = "تسی کی کر رہے او? meeting کنے وجے اے, دسو."
        normalized = normalize_shahmukhi(raw)
        self.assertIn("؟", normalized)
        self.assertIn("،", normalized)
        self.assertIn("۔", normalized)


if __name__ == "__main__":
    unittest.main()
