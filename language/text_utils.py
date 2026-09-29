"""Language and Text Utilities for HARP Punjabi Agent.

Provides script classification (Shahmukhi vs Latin vs Gurmukhi), code-switching
boundary detection, and character statistics.
"""

import re
from typing import Dict, List, Tuple


class TextUtils:
    """Helper utilities for script analysis and code-switching detection."""

    # Unicode ranges
    ARABIC_URDU_RANGE = (0x0600, 0x06FF)
    ARABIC_EXT_A_RANGE = (0x08A0, 0x08FF)
    ARABIC_PRESENTATION_A = (0xFB50, 0xFDFF)
    ARABIC_PRESENTATION_B = (0xFE70, 0xFEFF)
    GURMUKHI_RANGE = (0x0A00, 0x0A7F)

    LATIN_PATTERN = re.compile(r"[a-zA-Z]")
    NUMBER_PATTERN = re.compile(r"[0-9\u0660-\u0669\u06F0-\u06F9]")

    @classmethod
    def is_shahmukhi_char(cls, char: str) -> bool:
        """Check if a character falls in the Arabic/Urdu/Shahmukhi Unicode blocks."""
        code = ord(char)
        return (
            cls.ARABIC_URDU_RANGE[0] <= code <= cls.ARABIC_URDU_RANGE[1]
            or cls.ARABIC_EXT_A_RANGE[0] <= code <= cls.ARABIC_EXT_A_RANGE[1]
            or cls.ARABIC_PRESENTATION_A[0] <= code <= cls.ARABIC_PRESENTATION_A[1]
            or cls.ARABIC_PRESENTATION_B[0] <= code <= cls.ARABIC_PRESENTATION_B[1]
        )

    @classmethod
    def is_gurmukhi_char(cls, char: str) -> bool:
        """Check if a character falls in the Gurmukhi Unicode block."""
        code = ord(char)
        return cls.GURMUKHI_RANGE[0] <= code <= cls.GURMUKHI_RANGE[1]

    @classmethod
    def detect_script_distribution(cls, text: str) -> Dict[str, float]:
        """Compute proportion of Shahmukhi, Latin, Gurmukhi, and Numeric characters."""
        if not text:
            return {"shahmukhi": 0.0, "latin": 0.0, "gurmukhi": 0.0, "numeric": 0.0, "other": 0.0}

        counts = {"shahmukhi": 0, "latin": 0, "gurmukhi": 0, "numeric": 0, "other": 0}
        total = 0

        for ch in text:
            if ch.isspace():
                continue
            total += 1
            if cls.is_shahmukhi_char(ch):
                counts["shahmukhi"] += 1
            elif cls.is_gurmukhi_char(ch):
                counts["gurmukhi"] += 1
            elif cls.LATIN_PATTERN.match(ch):
                counts["latin"] += 1
            elif cls.NUMBER_PATTERN.match(ch):
                counts["numeric"] += 1
            else:
                counts["other"] += 1

        if total == 0:
            return {k: 0.0 for k in counts}

        return {k: round(v / total, 4) for k, v in counts.items()}

    @classmethod
    def classify_code_switching(cls, text: str) -> str:
        """Categorize an utterance into one of the research categories:
        - Pure Punjabi (Shahmukhi only)
        - Punjabi + Urdu (in Shahmukhi, standard loanwords)
        - Punjabi + English
        - Punjabi + Urdu + English
        """
        dist = cls.detect_script_distribution(text)
        has_shahmukhi = dist["shahmukhi"] > 0.1
        has_latin = dist["latin"] > 0.05

        if has_shahmukhi and has_latin:
            return "Punjabi + English"
        elif has_shahmukhi:
            return "Punjabi"
        elif has_latin:
            return "English"
        return "Mixed/Other"
