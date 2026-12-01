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

    def test_tts_gurmukhi_pronunciation_fixes(self):
        """Ensure vowel hiatus, respelled words, and Majhi Gurmukhi overrides work cleanly."""
        from language.transliterator import enforce_majhi_gurmukhi_phonetics

        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("پایا"), "ਪਾਇਆ")
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("ہُندی"), "ਹੁੰਦੀ")
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("تاکہ"), "ਤਾਂਕਿ")
        self.assertEqual(
            enforce_majhi_gurmukhi_phonetics("ਤੁਹਾਡੇ ਲਈ।"),
            "ਤੁਆਡੇ ਲਈ.",
        )

    def test_glide_and_stacked_matra_prevention(self):
        """Ensure initial ی->ਯ, post-vowel ے->ਏ, glide و->ਵ, and conversational forms work."""
        sentence = "اچھا جی، جے بور ہو رہے او تے دَسّو کوئی گیم کھیلیے یا فیر تَواڈی کوئی فیورٹ گانا چلا دیواں؟"
        gurmukhi = transliterate_shahmukhi_to_gurmukhi(sentence)
        self.assertIn("ਅੱਛਾ", gurmukhi)
        self.assertIn("ਗੇਮ", gurmukhi)
        self.assertIn("ਖੇਲੀਏ", gurmukhi)
        self.assertIn("ਯਾ", gurmukhi)
        self.assertIn("ਫ਼ੇਵਰਿਟ", gurmukhi)
        self.assertIn("ਗਾਣਾ", gurmukhi)
        self.assertIn("ਦੇਵਾਂ", gurmukhi)
        self.assertNotIn("ੀੇ", gurmukhi)
        self.assertNotIn("ੀਆ", gurmukhi)
        self.assertNotIn("ਦੀਓਆਂ", gurmukhi)
        # Verify unmapped fallback rules for /y/, /v/, and hiatus
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("جاواں"), "ਜਾਵਾਂ")
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("یاد"), "ਯਾਦ")
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("چاہیے"), "ਚਾਹੀਏ")

    def test_nasalization_vowel_carrier_and_oonch_neech_idiom(self):
        """Ensure زندگی, ویلے, آؤندے, رہندے/ریندے, نیں, and اُونچ نیچ map accurately."""
        bad = "کوئی نئیں یار، زندگی وِچّ اپݨے ویلے آؤندے ریندے نیں، تُسی دَسّو میں تَواڈا کَیڑا project آسان کر دیواں؟"
        g_bad = transliterate_shahmukhi_to_gurmukhi(bad)
        self.assertIn("ਜ਼ਿੰਦਗੀ", g_bad)
        self.assertIn("ਵੇਲੇ", g_bad)
        self.assertIn("ਆਉਂਦੇ", g_bad)
        self.assertIn("ਰਹਿੰਦੇ", g_bad)
        self.assertIn("ਨੇ،", g_bad)
        self.assertNotIn("ਜ਼ਨਦਗੀ", g_bad)
        self.assertNotIn("ਆਓਨਦੇ", g_bad)
        self.assertNotIn("ਰੀਨਦੇ", g_bad)

        idiom = "زندگی وچ اُونچ نیچ آؤندی رہندی اے۔"
        g_idiom = transliterate_shahmukhi_to_gurmukhi(idiom)
        self.assertIn("ਊਂਚ", g_idiom)
        self.assertIn("ਨੀਚ", g_idiom)
        # Unmapped fallback checks for medial ؤ, initial اُ/اُو, and homorganic ن->ੰ/ਂ
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("جاؤندے"), "ਜਾਉਂਦੇ")
        self.assertEqual(transliterate_shahmukhi_to_gurmukhi("اُتار"), "ਉਤਾਰ")


if __name__ == "__main__":
    unittest.main()
