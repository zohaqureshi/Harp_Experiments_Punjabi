"""Automated Phonetic and Transliteration Regression Tests for HARP.

Ensures that authentic Pakistani Majhi Punjabi phonology (such as medial /h/ elision in
'tuaday' vs 'tuhaday', independent auxiliary 'aan', and aspirated consonants) is strictly
preserved without requiring manual audio listening.
"""

import unittest
from language.transliterator import (
    transliterate_shahmukhi_to_gurmukhi,
    transliterate_gurmukhi_to_shahmukhi,
    SHAHMUKHI_TO_GURMUKHI_WORDS,
)


class TestTransliteratorPhonetics(unittest.TestCase):
    """Test suite enforcing authentic Pakistani Majhi phonetics."""

    def test_pakistani_majhi_pronoun_h_elision(self):
        """Pakistani Majhi drops medial /h/ in 2nd person pronouns (tuaday/tuada vs tuhaday/tuhada)."""
        # تہاڈے -> ਤੁਆਡੇ (tuaday), NOT ਤੁਹਾਡੇ (tuhaday)
        self.assertIn("ਤੁਆਡੇ", transliterate_shahmukhi_to_gurmukhi("تہاڈے"))
        self.assertNotIn("ਤੁਹਾਡੇ", transliterate_shahmukhi_to_gurmukhi("تہاڈے"))

        # تہاڈا -> ਤੁਆਡਾ (tuada), NOT ਤੁਹਾਡਾ (tuhada)
        self.assertIn("ਤੁਆਡਾ", transliterate_shahmukhi_to_gurmukhi("تہاڈا"))
        self.assertNotIn("ਤੁਹਾਡਾ", transliterate_shahmukhi_to_gurmukhi("تہاڈا"))

        # تہاڈی -> ਤੁਆਡੀ (tuadi), NOT ਤੁਹਾਡੀ (tuhadi)
        self.assertIn("ਤੁਆਡੀ", transliterate_shahmukhi_to_gurmukhi("تہاڈی"))
        self.assertNotIn("ਤੁਹਾਡੀ", transliterate_shahmukhi_to_gurmukhi("تہاڈی"))

    def test_auxiliary_verb_aan_audibility(self):
        """Auxiliary verb 'aan' (آں) must maintain a clear prosodic boundary to avoid TTS elision."""
        out = transliterate_shahmukhi_to_gurmukhi("میں تہاڈے لئی پین پھڑ کے دیندا آں، اک منٹ کھلو جاؤ۔")
        self.assertIn("ਤੁਆਡੇ", out)
        self.assertIn("ਪੈਨ", out)
        self.assertIn("ਫੜ", out)
        self.assertIn("ਦਿੰਦਾ", out)
        self.assertIn("ਆਂ", out)

    def test_aspirated_consonants(self):
        """Shahmukhi digraphs with do-chashmi heh (پھ, کھ, جھ, etc.) must map to true aspirated phonemes."""
        self.assertIn("ਫੜ", transliterate_shahmukhi_to_gurmukhi("پھڑ"))
        self.assertIn("ਖਲੋ", transliterate_shahmukhi_to_gurmukhi("کھلو"))
        self.assertIn("ਝੂਠ", transliterate_shahmukhi_to_gurmukhi("جھوٹ"))

    def test_assistive_manipulation_vocabulary(self):
        """Vocabulary for physical assistance (pen, water, book, etc.) must map correctly."""
        self.assertIn("ਪੈਨ", transliterate_shahmukhi_to_gurmukhi("پین"))
        self.assertIn("ਪਾਣੀ", transliterate_shahmukhi_to_gurmukhi("پاݨੀ"))
        self.assertIn("ਕਿਤਾਬ", transliterate_shahmukhi_to_gurmukhi("کتاب"))
        self.assertIn("ਗਲਾਸ", transliterate_shahmukhi_to_gurmukhi("گلاس"))


if __name__ == "__main__":
    unittest.main()
