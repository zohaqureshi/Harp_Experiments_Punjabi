"""TTS Text Processor for HARP Punjabi Agent.

Sanitizes and prepares LLM conversational responses before feeding them
to the Speech Synthesis (TTS) engine.
Removes markdown, code blocks, URLs, and emojis while preserving Shahmukhi,
Urdu, English technical terms, and prosody punctuation.
"""

import re
from typing import Optional


class TTSTextProcessor:
    """Sanitizes text for speech synthesis."""

    # Markdown elements
    _CODE_BLOCK_PATTERN = re.compile(r"```[\s\S]*?```")
    _INLINE_CODE_PATTERN = re.compile(r"`([^`]+)`")
    _URL_PATTERN = re.compile(r"https?://\S+|www\.\S+")
    _MARKDOWN_LINK_PATTERN = re.compile(r"\[([^\]]+)\]\([^)]+\)")
    _MARKDOWN_HEADER_PATTERN = re.compile(r"^#+\s*", re.MULTILINE)
    _MARKDOWN_LIST_PATTERN = re.compile(r"^\s*[-*+•]\s+", re.MULTILINE)
    _MARKDOWN_NUMBERED_LIST = re.compile(r"^\s*\d+\.\s+", re.MULTILINE)
    _MARKDOWN_FORMATTING = re.compile(r"[*_~]{1,3}")

    # Emojis regex (Unicode emoji ranges)
    _EMOJI_PATTERN = re.compile(
        r"[\U00010000-\U0010ffff]|[\u2600-\u27bf]|[\u2300-\u23ff]",
        flags=re.UNICODE,
    )

    # Prosody: Standardize trailing punctuation for natural pause
    _MULTIPLE_PUNCTUATION = re.compile(r"([۔،؛؟\.\?!]){2,}")

    # Diacritics and phonetic respelling for authentic Pakistani Majhi pronunciation
    _PUNJABI_PHONETIC_MAP = {
        # Pronouns and Possessives
        r"\bتہاڈا\b": "تَواڈا",
        r"\bتہاڈی\b": "تَواڈی",
        r"\bتہاڈے\b": "تَواڈے",
        r"\bتواڈا\b": "تَواڈا",
        r"\bتواڈی\b": "تَواڈی",
        r"\bتواڈے\b": "تَواڈے",
        r"\bمینوں\b": "مَینوں",
        r"\bتہانوں\b": "تَوانوں",
        r"\bساڈا\b": "ساڈا",
        r"\bساڈی\b": "ساڈی",
        r"\bساڈے\b": "ساڈے",
        r"\bتسی\b": "تُسی",
        r"\bتسیں\b": "تُسیں",
        r"\bاسیں\b": "اَسیں",

        # Interrogatives & Relatives
        r"\bکیہڑا\b": "کَیڑا",
        r"\bکیہڑی\b": "کَیڑی",
        r"\bکیہڑے\b": "کَیڑے",
        r"\bکیوں\b": "کِیوں",
        r"\bکدوں\b": "کَدوں",
        r"\bجدوں\b": "جَدوں",
        r"\bکداں\b": "کِدّاں",
        r"\bجداں\b": "جِدّاں",
        r"\bکدی\b": "کَدی",
        r"\bجدی\b": "جَدی",

        # Auxiliaries, Modals & Common Verbs
        r"\bہوندا\b": "ہُندا",
        r"\bہوندی\b": "ہُندی",
        r"\bہوندے\b": "ہُندے",
        r"\bہوندیاں\b": "ہُندِیاں",
        r"\bہوئے\b": "ہوئے",
        r"\bکردے\b": "کَردے",
        r"\bکردی\b": "کَردی",
        r"\bکردا\b": "کَردا",
        r"\bکردیاں\b": "کَردِیاں",
        r"\bکریے\b": "کرِیئے",
        r"\bکریئے\b": "کرِیئے",
        r"\bچلیے\b": "چلِیئے",
        r"\bچلئیے\b": "چلِیئے",
        r"\bدسو\b": "دَسّو",
        r"\bکھلو\b": "کھَلو",
        r"\bپھڑ\b": "پَھڑ",
        r"\bپھڑو\b": "پَھڑو",
        r"\bدیندا\b": "دِیندا",
        r"\bدیندی\b": "دِیندی",
        r"\bدیندے\b": "دِیندے",
        r"\bکیتا\b": "کِیتا",
        r"\bکیتی\b": "کِیتی",
        r"\bکیتے\b": "کِیتے",

        # Postpositions, Conjunctions & Adverbs
        r"\bلئی\b": "لَئی",
        r"\bوچ\b": "وِچّ",
        r"\bنال\b": "نال",
        r"\bاک\b": "اِکّ",
        r"\bاج\b": "اَجّ",
        r"\bکجھ\b": "کُجھ",
        r"\bچنگا\b": "چَنگا",
        r"\bچنگی\b": "چَنگی",
        r"\bچنگے\b": "چَنگے",
        r"\bہن\b": "ہُن",
        r"\bپر\b": "پَر",
        r"\bگل\b": "گَل",
        r"\bسست\b": "سُست",
        r"\bسارا\b": "سارا",
        r"\bسارے\b": "سارے",
        r"\bساری\b": "ساری",
        r"\bہلا گلا\b": "ہَلّا گُلّا",
        r"\bرولا\b": "رَولا",
    }

    def __init__(self, add_final_pause: bool = True, apply_phonetic_respelling: bool = True):
        self.add_final_pause = add_final_pause
        self.apply_phonetic_respelling = apply_phonetic_respelling

    def phonetically_respell(self, text: str) -> str:
        """Apply phonetic respelling and vocalic diacritics for natural Punjabi pronunciation."""
        if not text:
            return ""
        
        result = text
        for pattern, replacement in self._PUNJABI_PHONETIC_MAP.items():
            result = re.sub(pattern, replacement, result)
        return result

    def sanitize(self, text: str) -> str:
        """Sanitize text for clean spoken TTS output."""
        if not text:
            return ""

        # 1. Remove code blocks and inline code
        text = self._CODE_BLOCK_PATTERN.sub("", text)
        text = self._INLINE_CODE_PATTERN.sub(r"\1", text)

        # 2. Convert markdown links [text](url) -> text, then strip remaining URLs
        text = self._MARKDOWN_LINK_PATTERN.sub(r"\1", text)
        text = self._URL_PATTERN.sub("", text)

        # 3. Strip headers, bullet points, and numbered lists
        text = self._MARKDOWN_HEADER_PATTERN.sub("", text)
        text = self._MARKDOWN_LIST_PATTERN.sub("", text)
        text = self._MARKDOWN_NUMBERED_LIST.sub("", text)

        # 4. Strip asterisks and bold/italic markers
        text = self._MARKDOWN_FORMATTING.sub("", text)

        # 5. Remove emojis
        text = self._EMOJI_PATTERN.sub("", text)

        # 6. Normalize multiple punctuation (e.g. "???" -> "؟")
        text = self._MULTIPLE_PUNCTUATION.sub(r"\1", text)

        # 7. Collapse whitespace and strip
        text = re.sub(r"\s+", " ", text).strip()

        # 8. Phonetic respelling for natural Majhi speech synthesis
        if self.apply_phonetic_respelling:
            text = self.phonetically_respell(text)

        # 9. Ensure proper sentence ending for TTS prosody if missing
        if self.add_final_pause and text:
            if not text[-1] in "۔،؛؟\.\?!":
                # If predominantly Arabic/Urdu script, use Urdu full stop '۔'
                if any("\u0600" <= c <= "\u06ff" for c in text):
                    text += "۔"
                else:
                    text += "."

        return text


_default_processor = TTSTextProcessor()


def sanitize_for_tts(text: str) -> str:
    """Convenience helper for TTS text sanitization."""
    return _default_processor.sanitize(text)

