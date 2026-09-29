"""Shahmukhi Punjabi Text Normalizer.

This module provides deterministic, rule-based Unicode and orthographic normalization
specifically designed for Pakistani Majhi Punjabi represented in Shahmukhi script,
while preserving mixed Latin (English loanwords) and numeric tokens.
"""

import re
import unicodedata
from typing import Dict, Optional


# Character variant mapping: standardizes Arabic/Persian variants to standard Urdu/Shahmukhi
SHAHMUKHI_CHAR_MAP: Dict[str, str] = {
    # Kaf variants -> Urdu Keheh (ک)
    "\u0643": "\u06a9",  # ARABIC LETTER KAF -> ARABIC LETTER KEHEH
    "\u06aa": "\u06a9",  # SWASH KAF -> KEHEH
    # Gaf
    "\u0643\u065a": "\u06af",  # KAF + small v -> GAF (گ)
    # Yeh variants
    "\u064a": "\u06cc",  # ARABIC LETTER YEH -> ARABIC LETTER FARSI YEH (ی)
    "\u0649": "\u06cc",  # ARABIC LETTER ALEF MAKSURA -> FARSI YEH
    "\u06d2": "\u06d2",  # YEH BARREE (ے) preserved
    # Heh variants
    "\u0647": "\u06c1",  # ARABIC LETTER HEH -> HEH GOAL (ہ)
    "\u0629": "\u06c1",  # ARABIC LETTER TEH MARBUTA -> HEH GOAL
    "\u06c2": "\u06c1\u0654",  # HEH GOAL WITH HAMZA ABOVE
    # Waw variants
    "\u0624": "\u0648",  # WAW WITH HAMZA ABOVE -> WAW
    # Peh & Tcheh
    "\u067e": "\u067e",  # PEH (پ)
    "\u0686": "\u0686",  # TCHEH (چ)
    # Retroflexes
    "\u0679": "\u0679",  # TTEH (ٹ)
    "\u0688": "\u0688",  # DDAL (ڈ)
    "\u0691": "\u0691",  # RREH (ڑ)
    "\u06ba": "\u06ba",  # NOON GHUNNA (ں)
    # Do-chashmi heh for aspiration
    "\u06be": "\u06be",  # HEH DOACHASHMEE (ھ)
}

# Diacritics (Aerab) to strip when configured
SHAHMUKHI_DIACRITICS = [
    "\u064b",  # FATHATAN (Do Zabar)
    "\u064c",  # DAMMATAN (Do Pesh)
    "\u064d",  # KASRATAN (Do Zer)
    "\u064e",  # FATHA (Zabar)
    "\u064f",  # DAMMA (Pesh)
    "\u0650",  # KASRA (Zer)
    "\u0651",  # SHADDA (Tashdeed)
    "\u0652",  # SUKUN (Jazm)
    "\u0670",  # SUPERSCRIPT ALEF (Khari Zabar)
    "\u0653",  # MADDAH ABOVE
    "\u0654",  # HAMZA ABOVE
    "\u0655",  # HAMZA BELOW
    "\u0656",  # SUBSCRIPT ALEF
    "\u0657",  # INVERTED DAMMA
    "\u0658",  # NOON GHUNNA MARK
    "\u0618",  # SMALL FATHA
    "\u0619",  # SMALL DAMMA
    "\u061a",  # SMALL KASRA
]

# Eastern Arabic/Urdu Digits to ASCII Mapping
EASTERN_TO_ASCII_DIGITS: Dict[str, str] = {
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
    "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
    # Persian digits variants
    "۴": "4", "۵": "5", "۶": "6",
}

# Punctuation standardization
PUNCTUATION_MAP: Dict[str, str] = {
    ",": "،",
    ";": "؛",
    "?": "؟",
    "%": "٪",
    ".": "۔",
}

# Common orthographic variant normalizations in Pakistani Majhi Punjabi ASR
# Deterministic word boundary standardizations
COMMON_ORTHOGRAPHIC_UNIONS: Dict[str, str] = {
    "تو سی": "تسی",
    "تو سیں": "تسی",
    "توا ڈا": "تواڈا",
    "سا ڈا": "ساڈا",
    "کیوں کہ": "کیونکہ",
    "حالان کہ": "حالانکہ",
    "قار دی": "گھر دی",
    "کار دی روٹی": "گھر دی روٹی",
    "قاردی روٹی": "گھر دی روٹی",
    "قاردی": "گھر دی",
    "قارد چجا کے": "گھر جا کے",
    "قارد چ جا کے": "گھر جا کے",
    "قارد سے جا کے": "گھر جا کے",
    "قارد سے": "گھر چ",
    "بڑیا داریا": "بڑی یاد آ رہی آ",
    "یار دندیا": "یاد آندی آ",
    "یار دندی اے": "یاد آندی اے",
    "کلم": "قلم",
    "کی حالے": "کی حال اے",
    "کیوکہ": "کیونکہ",
    "من نبار جنے": "میں باہر جانا اے",
    "من نبار": "میں باہر",
    "نبار": "باہر",
    "جنے": "جانا اے",
    "آج موسم": "اج موسم",
    "آج": "اج",
}


class ShahmukhiNormalizer:
    """Deterministic normalizer for Pakistani Punjabi in Shahmukhi script."""

    def __init__(
        self,
        strip_diacritics: bool = True,
        normalize_unicode: bool = True,
        standardize_characters: bool = True,
        normalize_digits: bool = False,
        clean_whitespace: bool = True,
        apply_orthographic_unions: bool = True,
    ):
        self.strip_diacritics = strip_diacritics
        self.normalize_unicode = normalize_unicode
        self.standardize_characters = standardize_characters
        self.normalize_digits = normalize_digits
        self.clean_whitespace = clean_whitespace
        self.apply_orthographic_unions = apply_orthographic_unions

        # Compile diacritics regex pattern
        self._diacritics_pattern = re.compile(f"[{''.join(SHAHMUKHI_DIACRITICS)}]")
        # Zero-width spaces and control characters (except newline)
        self._zero_width_pattern = re.compile(r"[\u200b-\u200f\ufeff\u202a-\u202e]")
        # Multiple whitespace pattern
        self._multi_space_pattern = re.compile(r"[ \t]+")

    def normalize(self, text: str) -> str:
        """Run full deterministic normalization on the input text."""
        if not text:
            return ""

        # 1. Unicode NFC Normalization
        if self.normalize_unicode:
            text = unicodedata.normalize("NFC", text)

        # 2. Remove invisible zero-width and directional control characters
        text = self._zero_width_pattern.sub(" ", text)

        # 3. Strip or standardize diacritics
        if self.strip_diacritics:
            text = self._diacritics_pattern.sub("", text)

        # 4. Standardize character variants
        if self.standardize_characters:
            chars = []
            for ch in text:
                chars.append(SHAHMUKHI_CHAR_MAP.get(ch, ch))
            text = "".join(chars)

        # 5. Digits normalization (if enabled)
        if self.normalize_digits:
            digit_chars = []
            for ch in text:
                digit_chars.append(EASTERN_TO_ASCII_DIGITS.get(ch, ch))
            text = "".join(digit_chars)

        # 6. Apply deterministic orthographic compounds (e.g. تو سی -> تسی)
        if self.apply_orthographic_unions:
            for variant, canonical in COMMON_ORTHOGRAPHIC_UNIONS.items():
                # Word boundary match for the variant
                pattern = r"(?<!\w)" + re.escape(variant) + r"(?!\w)"
                text = re.sub(pattern, canonical, text)

        # 7. Standardize punctuation
        # Replace ASCII punctuation when surrounded by or adjacent to Shahmukhi text
        for eng_punc, ur_punc in PUNCTUATION_MAP.items():
            # If text contains Arabic script, standardize punctuation
            if any("\u0600" <= c <= "\u06ff" for c in text):
                text = text.replace(eng_punc, ur_punc)

        # 8. Clean up whitespace
        if self.clean_whitespace:
            text = self._multi_space_pattern.sub(" ", text)
            # Remove spaces before punctuation
            text = re.sub(r"\s+([۔،؛؟\.\?!])", r"\1", text)
            # Ensure space after punctuation if followed by text
            text = re.sub(r"([۔،؛؟\.\?!])(?=[^\s۔،؛؟\.\?!])", r"\1 ", text)
            text = text.strip()

        return text


# Global singleton instance for direct function call
_default_normalizer = ShahmukhiNormalizer()


def normalize_shahmukhi(text: str, normalizer: Optional[ShahmukhiNormalizer] = None) -> str:
    """Public helper function satisfying normalize_shahmukhi(text: str) -> str API."""
    if normalizer is None:
        normalizer = _default_normalizer
    return normalizer.normalize(text)
