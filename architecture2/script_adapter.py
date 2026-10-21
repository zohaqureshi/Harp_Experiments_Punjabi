"""Gurmukhi to Shahmukhi Script Adapter for Architecture 2.

Converts Gurmukhi transcripts (generated natively by AI4Bharat IndicConformer)
into standardized Shahmukhi Punjabi text for downstream consumption by
conversational LLMs, text normalizers, KenLM rescoring, and TTS synthesis.
"""

import re
import unicodedata
from typing import Dict, Optional, List

from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.transliterator import SHAHMUKHI_TO_GURMUKHI_WORDS


# Build high-frequency Gurmukhi -> Shahmukhi lookup table
# Invert SHAHMUKHI_TO_GURMUKHI_WORDS and supplement with common ASR transcription variants
GURMUKHI_TO_SHAHMUKHI_LEXICON: Dict[str, str] = {
    g_word: s_word for s_word, g_word in SHAHMUKHI_TO_GURMUKHI_WORDS.items()
}

# Supplementary ASR phonetic variants and Majhi vocabulary
SUPPLEMENTARY_LEXICON: Dict[str, str] = {
    # Core pronouns & particles
    "ਮੈਂ": "میں",
    "ਮੈ": "میں",
    "ਤੁਸੀਂ": "تسیں",
    "ਤੁਸੀ": "تسیں",
    "ਅਸੀਂ": "اسیں",
    "ਅਸੀ": "اسیں",
    "ਤੁਆਡੇ": "تہاڈے",
    "ਤੁਆਡਾ": "تہاڈا",
    "ਤੁਆਡੀ": "تہاڈی",
    "ਓਹ": "اوہ",
    "ਉਹ": "اوہ",
    "ਉਹਦੇ": "اوہدے",
    "ਉਹਦਾ": "اوہدا",
    "ਉਹਦੀ": "اوہدی",
    "ਉਹਨਾਂ": "اوہناں",
    "ਓਹਦੇ": "اوہدے",
    "ਓਹਦਾ": "اوہدا",
    "ਓਹਦੀ": "اوہدی",
    "ਇਹਦੇ": "ایہہدے",
    "ਇਹਦਾ": "ایہہدا",
    "ਇਹਦੀ": "ایہہدی",
    "ਇਹਨਾਂ": "ایہہناں",
    "ਵਾਸਤੇ": "واسطے",
    "ਵਾਸਤ": "واسطے",
    "ਰਹਿਣ": "رہن",
    "ਰਹਿਣਾ": "رہنا",
    "ਲੱਭਦੀ": "لبھدی",
    "ਲੱਭਦਾ": "لبھدا",
    "ਲੱਭਦੇ": "لبھدے",
    "ਲੱਭਣਾ": "لبھنا",
    "ਲੱਗੀ": "لگی",
    "ਲੱਗਾ": "لگا",
    "ਲੱਗੇ": "لگے",
    "ਪਈ": "پئی",
    "ਪਿਆ": "پیا",
    "ਪਏ": "پئے",
    "ਨਵੀਂ": "نویں",
    "ਨੌਕਰੀ": "نوکری",
    "ਹੋਸਟਲ": "ہوسٹل",
    "ਇਹ": "ایہہ",
    "ਏਹ": "ایہہ",
    "ਕੀ": "کی",
    "ਕਿਵੇਂ": "کیویں",
    "ਕਿਵੇ": "کیویں",
    "ਕਿਉਂ": "کیوں",
    "ਕਿਓਂ": "کیوں",
    "ਕਿਉ": "کیوں",
    "ਹਾਂ": "ہاں",
    "ਨਹੀਂ": "نہیں",
    "ਨਹੀ": "نہیں",
    "ਨਾ": "نا",
    "ਵੀ": "وی",
    "ਹੀ": "ای",
    "ਹੋਰ": "ہور",
    "ਕੁਝ": "کجھ",
    "ਕੁੱਝ": "کجھ",
    "ਕਝ": "کجھ",
    "ਕੁਜ": "کجھ",
    "ਕੁਛ": "کجھ",
    "ਅੱਜ": "اج",
    "ਅਜ": "اج",
    "ਕੱਲ": "کل",
    "ਕਲ": "کل",
    "ਹੁਣ": "ہن",
    "ਹਣ": "ہن",
    "ਇੱਥੇ": "ایتھے",
    "ਇਥੇ": "ایتھے",
    "ਓਥੇ": "اوਥੇ",
    "ਉਥੇ": "اوਥੇ",
    "ਜਿੱਥੇ": "جتھے",
    "ਕਿੱਥੇ": "کتھے",

    # Temporal & Quantity
    "ਸਾਰਾ": "سارا",
    "ਸਾਰੇ": "سارے",
    "ਸਾਰੀ": "ساری",
    "ਸਾਰਿਆਂ": "ساریاں",
    "ਦਿਨ": "دن",
    "ਦਿਨੇ": "دنے",
    "ਸਾਲ": "سال",
    "ਮਹੀਨਾ": "مہینہ",
    "ਰਾਤ": "رات",
    "ਵੇਲੇ": "ویلے",
    "ਵੇਲਾ": "ویلا",
    "ਟਾਈਮ": "ٹائم",
    "ਵਕਤ": "وقت",
    "ਬਹੁਤ": "بہت",
    "ਥੋੜ੍ਹਾ": "تھوڑا",
    "ਥੋੜਾ": "تھوڑا",
    "ਜ਼ਿਆਦਾ": "زیادہ",
    "ਜ਼ਆਦਾ": "زیادہ",

    # Verbs & Participles
    "ਕੀਤਾ": "کیتا",
    "ਕੀਤੀ": "کیتی",
    "ਕੀਤੇ": "کیتے",
    "ਕਰਨਾ": "کرنا",
    "ਕਰ": "کر",
    "ਕਰਦੇ": "کردے",
    "ਕਰਦੀ": "کردی",
    "ਕਰਦਾ": "کردا",
    "ਕਰਾਂ": "کراں",
    "ਕਰੋ": "کرو",
    "ਕਰੀਏ": "کریئے",
    "ਦਿੱਤਾ": "دتا",
    "ਦਿਤਾ": "دتا",
    "ਦਿੱਤੀ": "دتی",
    "ਦਿਤੀ": "دتی",
    "ਦਿੱਤੇ": "دتے",
    "ਦਿਤੇ": "دتے",
    "ਲਿਆ": "لیا",
    "ਲੀਤਾ": "لیتا",
    "ਦਿੱਤਾ-ਲਿਆ": "دتا لیا",
    "ਗਿਆ": "گیا",
    "ਗਈ": "گئی",
    "ਗਏ": "گئے",
    "ਆਇਆ": "آیا",
    "ਆਈ": "آئی",
    "ਆਏ": "آئے",
    "ਆਉਂਦਾ": "آؤندا",
    "ਆਉਂਦੀ": "آؤندی",
    "ਆਉਂਦੇ": "آؤندے",
    "ਜਾਂਦਾ": "جاندا",
    "ਜਾਂਦੀ": "جاندی",
    "ਜਾਂਦੇ": "جاندے",
    "ਚਲੋ": "چلو",
    "ਚਲ": "چل",
    "ਚਲਦੇ": "چلدے",
    "ਚਲਦੀ": "چلدی",
    "ਚਲਦਾ": "چلدا",
    "ਚਲਦਿਆਂ": "چلدیاں",
    "ਚੱਲੀਏ": "چلیئے",
    "ਚਲੀਏ": "چلیئے",
    "ਰੌਲਾ": "رولا",
    "ਰੋਲਾ": "رولا",
    "ਪਾਣ": "پاؤݨ",
    "ਪਾਨ": "پان",
    "ਪਾਉਣਾ": "پاؤݨا",
    "ਬਾਹਰ": "باہر",
    "ਬਾahr": "باہر",
    "ਠਹਿਰ": "ٹھہر",
    "ਉਠਿਆਰ": "او یار",
    "ਯਾਰ": "یار",
    "ਜ਼ਾਇਆ": "ضائع",
    "ਜ਼ਆ": "ضائع",
    "ਵਿੱਚ": "وچ",
    "ਵਿਚ": "وچ",
    "ਨਾਲ": "نال",
    "ਤੋਂ": "توں",
    "ਤੇ": "تے",
    "ਉੱਤੇ": "اتے",
    "ਉਤੇ": "اتے",
    "ਹੈ": "اے",
    "ਹਨ": "ہن",
    "ਸੀ": "سی",
    "ਸਨ": "سن",
    "ਗੇ": "گے",
    "ਗਾ": "گا",
    "ਗੀ": "گی",

    # Salutations & Politeness
    "ਸਤਿ": "ست",
    "ਸ੍ਰੀ": "سری",
    "ਅਕਾਲ": "اکال",
    "ਸਲਾਮ": "سلام",
    "ਨਮਸਤੇ": "نمستے",
    "ਧੰਨਵਾਦ": "دھنواد",
    "ਸ਼ੁਕਰੀਆ": "شکریہ",
    "ਮਿਹਰਬਾਨੀ": "مہربانی",
    "ਜੀ": "جی",
    "ਹਾਂਜੀ": "ہاں جی",
    "ਚੰਗਾ": "چنگا",
    "ਚੰਗੀ": "چنگی",
    "ਚੰਗੇ": "چنگے",
    "ਠੀਕ": "ٹھیک",
}

GURMUKHI_TO_SHAHMUKHI_LEXICON.update(SUPPLEMENTARY_LEXICON)


# Core Character & Digraph Mappings
GURMUKHI_CONSONANTS: Dict[str, str] = {
    "ਕ": "ک", "ਖ": "کھ", "ਗ": "گ", "ਘ": "گھ", "ਙ": "ن",
    "ਚ": "چ", "ਛ": "چھ", "ਜ": "ج", "ਝ": "جھ", "ਞ": "ن",
    "ਟ": "ٹ", "ਠ": "ٹھ", "ਡ": "ڈ", "ਢ": "ڈھ", "ਣ": "ݨ",
    "ਤ": "ت", "ਥ": "تھ", "ਦ": "د", "ਧ": "دھ", "ਨ": "ن",
    "ਪ": "پ", "ਫ": "پھ", "ਬ": "ب", "ਭ": "بھ", "ਮ": "م",
    "ਯ": "ی", "ਰ": "ر", "ਲ": "ل", "ਵ": "و", "ੜ": "ڑ",
    "ਸ": "س", "ਹ": "ہ",
    # Nuqta consonants
    "ਸ਼": "ش", "ਖ਼": "خ", "ਗ਼": "غ", "ਜ਼": "ز", "ਫ਼": "ف", "ਲ਼": "ل",
}

GURMUKHI_INDEPENDENT_VOWELS: Dict[str, str] = {
    "ਅ": "ا",
    "ਆ": "آ",
    "ਇ": "اِ",
    "ਈ": "ای",
    "ਉ": "اُ",
    "ਊ": "او",
    "ਏ": "اے",
    "ਐ": "اے",
    "ਓ": "او",
    "ਔ": "او",
}


class ScriptAdapter:
    """Translates Gurmukhi text to Shahmukhi script with contextual phonetic rules."""

    def __init__(self, normalizer: Optional[ShahmukhiNormalizer] = None):
        self.normalizer = normalizer or ShahmukhiNormalizer()
        self.lexicon = GURMUKHI_TO_SHAHMUKHI_LEXICON

    def convert(self, text: str) -> str:
        """Convert Gurmukhi text into normalized Shahmukhi text."""
        if not text or not text.strip():
            return ""

        # Normalize Unicode NFC
        text = unicodedata.normalize("NFC", text.strip())

        # Tokenize preserving punctuation and spaces
        tokens = re.findall(r"[\u0A00-\u0A7F]+|[^\u0A00-\u0A7F\s]+|\s+", text)
        converted_tokens = []

        for token in tokens:
            if re.match(r"^\s+$", token):
                converted_tokens.append(token)
            elif re.match(r"^[\u0A00-\u0A7F]+$", token):
                converted_tokens.append(self._convert_gurmukhi_word(token))
            else:
                # Non-Gurmukhi (numbers, English, punctuation) -> pass through
                converted_tokens.append(token)

        raw_shahmukhi = "".join(converted_tokens)
        return self.normalizer.normalize(raw_shahmukhi)

    def _convert_gurmukhi_word(self, word: str) -> str:
        """Convert a single Gurmukhi word token using lexicon lookup or subword rules."""
        # Clean leading/trailing Gurmukhi diacritics for dictionary lookup
        clean_word = word.strip()

        # 1. Exact Lexicon Lookup
        if clean_word in self.lexicon:
            return self.lexicon[clean_word]

        # 2. Rule-based Subword & Character Transformation
        return self._rule_based_transliteration(clean_word)

    def _rule_based_transliteration(self, word: str) -> str:
        """Subword and character-level deterministic transliteration for unknown Gurmukhi words."""
        out: List[str] = []
        i = 0
        n = len(word)

        while i < n:
            ch = word[i]
            next_ch = word[i + 1] if i + 1 < n else None
            next2_ch = word[i + 2] if i + 2 < n else None

            # Handle 2-char Nuqta combinations (Consonant + Nuqta U+0A3C)
            if next_ch == "\u0A3C":
                combined = ch + next_ch
                if combined in GURMUKHI_CONSONANTS:
                    out.append(GURMUKHI_CONSONANTS[combined])
                    i += 2
                    continue

            # Handle Pairin Haaha (Subjoined H: Halant + Haaha -> Aspirate)
            if next_ch == "੍" and next2_ch == "ਹ":
                # Consonant + ੍ + ਹ -> Aspirated form
                base = GURMUKHI_CONSONANTS.get(ch, ch)
                out.append(base + "ھ")
                i += 3
                continue

            # Handle Pairin Rara (Subjoined R: Halant + Rara -> Consonant + R)
            if next_ch == "੍" and next2_ch == "ਰ":
                base = GURMUKHI_CONSONANTS.get(ch, ch)
                out.append(base + "ر")
                i += 3
                continue

            # Handle Pairin Vava (Subjoined V: Halant + Vava -> Consonant + V/W)
            if next_ch == "੍" and next2_ch == "ਵ":
                base = GURMUKHI_CONSONANTS.get(ch, ch)
                out.append(base + "و")
                i += 3
                continue

            # Handle Sihari + Independent/Dependent Vowel dipthongs (e.g. ਿਆ -> یا, ੀਆਂ -> یاں)
            if ch == "ਿ" and next_ch == "ਆ":
                # ਿਆ -> یا
                out.append("یا")
                i += 2
                continue

            if ch == "ਿ" and next_ch == "ਅ":
                # ਿਅ -> یہ / یا
                out.append("ی")
                i += 2
                continue

            if ch == "ਿ" and next_ch == "ਉ":
                # ਿਉ -> یو
                out.append("یو")
                i += 2
                continue

            if ch == "ਿ" and next_ch == "ਏ":
                # ਿਏ -> یئے
                out.append("یئے")
                i += 2
                continue

            # Handle Dependent Vowels (Matras)
            if ch == "ਾ":  # Kanna (AA)
                out.append("ا")
                i += 1
                continue

            if ch == "ਿ":  # Sihari (I) - short vowel
                # When standalone before a consonant in Gurmukhi spelling, Sihari precedes the consonant visually
                # We skip inserting explicit kasra to maintain clean Shahmukhi orthography
                i += 1
                continue

            if ch == "ੀ":  # Bihari (II / EE)
                out.append("ی")
                i += 1
                continue

            if ch == "ੁ":  # Aunkar (U) - short vowel
                # Often silent in Shahmukhi, unless followed by a vowel
                i += 1
                continue

            if ch == "ੂ":  # Dulankar (UU / OO)
                out.append("و")
                i += 1
                continue

            if ch == "ੇ":  # Laavan (E / EY)
                # Word-final -> ے, Medial -> ی
                if i == n - 1 or (i == n - 2 and word[i + 1] in ("ਂ", "ੰ")):
                    out.append("ے")
                else:
                    out.append("ی")
                i += 1
                continue

            if ch == "ੈ":  # Dulaavan (AI / AE)
                # Word-final -> ے, Medial -> ی
                if i == n - 1 or (i == n - 2 and word[i + 1] in ("ਂ", "ੰ")):
                    out.append("ے")
                else:
                    out.append("ی")
                i += 1
                continue

            if ch == "ੋ":  # Hora (O)
                out.append("و")
                i += 1
                continue

            if ch == "ੌ":  # Kanauro (AU / OW)
                out.append("و")
                i += 1
                continue

            # Handle Nasalization (Bindi / Tippi)
            if ch in ("ਂ", "ੰ"):
                # Word-final -> Noon Ghunna ں, Medial -> Noon ن
                if i == n - 1:
                    out.append("ں")
                else:
                    out.append("ن")
                i += 1
                continue

            # Handle Gemination (Addak ੱ)
            if ch == "ੱ":
                # In Shahmukhi, addak can be represented by tashdeed or dropped for cleaner text
                # We skip inserting diacritic for cleaner downstream LLM processing
                i += 1
                continue

            # Handle Halant (Virama ੍)
            if ch == "੍":
                i += 1
                continue

            # Handle Independent Vowels
            if ch in GURMUKHI_INDEPENDENT_VOWELS:
                out.append(GURMUKHI_INDEPENDENT_VOWELS[ch])
                i += 1
                continue

            # Handle Consonants
            if ch in GURMUKHI_CONSONANTS:
                out.append(GURMUKHI_CONSONANTS[ch])
                i += 1
                continue

            # Fallback
            out.append(ch)
            i += 1

        raw = "".join(out)
        return raw


# Module-level convenience function
_default_adapter = ScriptAdapter()

def gurmukhi_to_shahmukhi(text: str) -> str:
    """Convenience wrapper to convert Gurmukhi to Shahmukhi."""
    return _default_adapter.convert(text)
