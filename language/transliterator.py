"""Gurmukhi to Shahmukhi Transliterator.

Provides character and matra mapping for the experimental Indian Punjabi ASR -> Gurmukhi
-> Shahmukhi conversion pipeline.
"""

from typing import Dict


# Deterministic mapping of Gurmukhi consonants, vowels, and diacritics to Shahmukhi
GURMUKHI_TO_SHAHMUKHI_MAP: Dict[str, str] = {
    # Independent Vowels
    "\u0a05": "\u0627",      # ਅ -> ا
    "\u0a06": "\u0622",      # ਆ -> آ
    "\u0a07": "\u0627\u0650",# ਇ -> اِ
    "\u0a08": "\u0627\u06cc",# ਈ -> ای
    "\u0a09": "\u0627\u064f",# ਉ -> اُ
    "\u0a0a": "\u0627\u0648",# ਊ -> او
    "\u0a0f": "\u0627\u06d2",# ਏ -> اے
    "\u0a10": "\u0627\u06d2",# ਐ -> اے
    "\u0a13": "\u0627\u0648",# ਓ -> او
    "\u0a14": "\u0627\u0648",# ਔ -> او

    # Consonants
    "\u0a15": "\u06a9",      # ਕ -> ک
    "\u0a16": "\u06a9\u06be",# ਖ -> کھ
    "\u0a17": "\u06af",      # ਗ -> گ
    "\u0a18": "\u06af\u06be",# ਘ -> گھ
    "\u0a19": "\u0646\u0652",# ਙ -> ن
    "\u0a1a": "\u0686",      # ਚ -> چ
    "\u0a1b": "\u0686\u06be",# ਛ -> چھ
    "\u0a1c": "\u062c",      # ਜ -> ج
    "\u0a1d": "\u062c\u06be",# ਝ -> جھ
    "\u0a1e": "\u0646",      # ਞ -> ن
    "\u0a1f": "\u0679",      # ਟ -> ٹ
    "\u0a20": "\u0679\u06be",# ਠ -> ٹھ
    "\u0a21": "\u0688",      # ਡ -> ڈ
    "\u0a22": "\u0688\u06be",# ਢ -> ڈھ
    "\u0a23": "\u0646",      # ਣ -> ن
    "\u0a24": "\u062a",      # ਤ -> ت
    "\u0a25": "\u062a\u06be",# ਥ -> تھ
    "\u0a26": "\u062f",      # ਦ -> د
    "\u0a27": "\u062f\u06be",# ਧ -> دھ
    "\u0a28": "\u0646",      # ਨ -> ن
    "\u0a2a": "\u067e",      # ਪ -> پ
    "\u0a2b": "\u067e\u06be",# ਫ -> پھ
    "\u0a2c": "\u0628",      # ਬ -> ب
    "\u0a2d": "\u0628\u06be",# ਭ -> بھ
    "\u0a2e": "\u0645",      # ਮ -> م
    "\u0a2f": "\u06cc",      # ਯ -> ی
    "\u0a30": "\u0631",      # ਰ -> ر
    "\u0a32": "\u0644",      # ਲ -> ل
    "\u0a35": "\u0648",      # ਵ -> و
    "\u0a5c": "\u0691",      # ੜ -> ڑ
    "\u0a38": "\u0633",      # ਸ -> س
    "\u0a39": "\u06c1",      # ਹ -> ہ

    # Nuqta variants
    "\u0a36": "\u0634",      # ਸ਼ -> ش
    "\u0a59": "\u062e",      # ਖ਼ -> خ
    "\u0a5a": "\u063a",      # ਗ਼ -> غ
    "\u0a5b": "\u0632",      # ਜ਼ -> ز
    "\u0a5e": "\u0641",      # ਫ਼ -> ف

    # Dependent Vowel Signs (Matras)
    "\u0a3e": "\u0627",      # ਾ (kanna) -> ا
    "\u0a3f": "\u0650",      # ਿ (sihari) -> ِ
    "\u0a40": "\u06cc",      # ੀ (bihari) -> ی
    "\u0a41": "\u064f",      # ੁ (aunkar) -> ُ
    "\u0a42": "\u0648",      # ੂ (dulankar) -> و
    "\u0a47": "\u06d2",      # ੇ (laavan) -> ے
    "\u0a48": "\u06d2",      # ੈ (dulaavan) -> ے
    "\u0a4b": "\u0648",      # ੋ (hora) -> و
    "\u0a4c": "\u0648",      # ੌ (kanauro) -> و

    # Nasalization & Gemination
    "\u0a02": "\u06ba",      # ਂ (bindi) -> ں
    "\u0a70": "\u06ba",      # ੰ (tippi) -> ں
    "\u0a71": "\u0651",      # ੱ (adhak) -> Tashdeed

    # Halant / Virama
    "\u0a4d": "\u0652",      # ੍ -> Sukun
}


def transliterate_gurmukhi_to_shahmukhi(text: str) -> str:
    """Convert Gurmukhi text into initial Shahmukhi representation for experimental pipelines."""
    if not text:
        return ""

    result = []
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]
        # Check for two-character pairs (e.g. consonant + nuqta)
        if i + 1 < n and text[i : i + 2] in GURMUKHI_TO_SHAHMUKHI_MAP:
            result.append(GURMUKHI_TO_SHAHMUKHI_MAP[text[i : i + 2]])
            i += 2
        elif ch in GURMUKHI_TO_SHAHMUKHI_MAP:
            result.append(GURMUKHI_TO_SHAHMUKHI_MAP[ch])
            i += 1
        else:
            result.append(ch)
            i += 1

    return "".join(result)


# Common phonetic word mappings from Shahmukhi to Gurmukhi for native Punjabi speech synthesis
SHAHMUKHI_TO_GURMUKHI_WORDS: Dict[str, str] = {
    "سلام": "ਸਲਾਮ",
    "میں": "ਮੈਂ",
    "ہارپ": "ਹਾਰਪ",
    "روبوٹ": "ਰੋਬੋਟ",
    "آں": "ਆਂ",
    "کی": "ਕੀ",
    "تسیں": "ਤੁਸੀਂ",
    "تسی": "ਤੁਸੀਂ",
    "جی": "ਜੀ",
    "بالکل": "ਬਿਲਕੁਲ",
    "تہاڈے": "ਤੁਆਡੇ",
    "تہاڈا": "ਤੁਆਡਾ",
    "تہاڈی": "ਤੁਆਡੀ",
    "تواڈے": "ਤੁਆਡੇ",
    "تواڈا": "ਤੁਆਡਾ",
    "تواڈی": "ਤੁਆਡੀ",
    "ساڈا": "ਸਾਡਾ",
    "ساڈی": "ਸਾਡੀ",
    "ساڈے": "ਸਾਡੇ",
    "لئی": "ਲਈ",
    "پین": "ਪੈਨ",
    "pen": "ਪੈਨ",
    "قلم": "ਕਲਮ",
    "پھڑ": "ਫੜ",
    "پھڑاؤ": "ਫੜਾਓ",
    "پھڑنا": "ਫੜਨਾ",
    "کے": "ਕੇ",
    "دیندا": "ਦਿੰਦਾ",
    "دیندی": "ਦਿੰਦੀ",
    "دیندے": "ਦਿੰਦੇ",
    "اک": "ਇੱਕ",
    "منٹ": "ਮਿੰਟ",
    "پاݨی": "ਪਾਣੀ",
    "پانی": "ਪਾਣੀ",
    "جھوٹ": "ਝੂਠ",
    "سواد": "ਸਵਾਦ",
    "وکھرا": "ਵੱਖਰਾ",
    "ہوندا": "ਹੁੰਦਾ",
    "رج": "ਰੱਜ",
    "ارام": "ਅਰਾਮ",
    "صحیح": "ਸਹੀ",
    "روٹی": "ਰੋਟੀ",
    "گھر": "ਘਰ",
    "کھاؤ": "ਖਾਓ",
    "گلاس": "ਗਲਾਸ",
    "کتاب": "ਕਿਤਾਬ",
    "چک": "ਚੁੱਕ",
    "لے": "ਲੈ",
    "آؤندا": "ਆਉਂਦਾ",
    "آؤندی": "ਆਉਂਦੀ",
    "کول": "ਕੋਲ",
    "ای": "ਹੀ",
    "میری": "ਮੇਰੀ",
    "میرا": "ਮੇਰਾ",
    "میرے": "ਮੇਰੇ",
    "آواز": "ਆਵਾਜ਼",
    "سن": "ਸੁਣ",
    "سنن": "ਸੁਣਨ",
    "سکدے": "ਸਕਦੇ",
    "سکدی": "ਸਕਦੀ",
    "سکدا": "ਸਕਦਾ",
    "او": "ਓ",
    "اے": "ਏ",
    "کیویں": "ਕਿਵੇਂ",
    "حال": "ਹਾਲ",
    "چال": "ਚਾਲ",
    "ٹھیک": "ਠੀਕ",
    "ٹھاک": "ਠਾਕ",
    "شکر": "ਸ਼ੁਕਰ",
    "اللہ": "ਅੱਲ੍ਹਾ",
    "دا": "ਦਾ",
    "دی": "ਦੀ",
    "دے": "ਦੇ",
    "سناؤ": "ਸੁਣਾਓ",
    "گل": "ਗੱਲ",
    "بات": "ਬਾਤ",
    "دسو": "ਦੱਸੋ",
    "کر": "ਕਰ",
    "کراں": "ਕਰਾਂ",
    "رہے": "ਰਹੇ",
    "رہیا": "ਰਿਹਾ",
    "رہی": "ਰਹੀ",
    "نال": "ਨਾਲ",
    "چلو": "ਚਲੋ",
    "چلیے": "ਚੱਲੀਏ",
    "رک": "ਰੁਕ",
    "جاؤ": "ਜਾਓ",
    "ایتھے": "ਇੱਥੇ",
    "کھلوتا": "ਖਲੋਤਾ",
    "کھلو": "ਖਲੋ",
    "شکریہ": "ਸ਼ੁਕਰੀਆ",
    "خدمت": "ਖਿਦਮਤ",
    "طیار": "ਤਿਆਰ",
    "تیار": "ਤਿਆਰ",
    "حاضر": "ਹਾਜ਼ਰ",
    "میٹنگ": "ਮੀਟਿੰਗ",
    "کنے": "ਕਿੰਨੇ",
    "وجے": "ਵਜੇ",
    "تن": "ਤਿੰਨ",
    "پراجیکٹ": "ਪ੍ਰੋਜੈਕਟ",
    "جمع": "ਜਮ੍ਹਾ",
    "کروان": "ਕਰਵਾਉਣ",
    "یار": "ਯਾਰ",
    "کوئی": "ਕੋਈ",
    "سست": "ਸੁਸਤ",
    "ہونا": "ਹੋਣਾ",
    "ہوندی": "ਹੁੰਦੀ",
    "ہوندے": "ਹੁੰਦੇ",
    "ہن": "ਹੁਣ",
    "اج": "ਅੱਜ",
    "کدی": "ਕਦੀ",
    "کیہڑا": "ਕਿਹੜਾ",
    "کیہڑی": "ਕਿਹੜੀ",
    "کیہڑے": "ਕਿਹੜੇ",
    "کیوں": "ਕਿਉਂ",
    "نواں": "ਨਵਾਂ",
    "نوی": "ਨਵੀਂ",
    "نویں": "ਨਵੇਂ",
    "کم": "ਕੰਮ",
    "شروع": "ਸ਼ੁਰੂ",
    "کریے": "ਕਰੀਏ",
    "کریئے": "ਕਰੀਏ",
    "چلیے": "ਚੱਲੀਏ",
    "چلئیے": "ਚੱਲੀਏ",
    "فیر": "ਫੇਰ",
    "پھر": "ਫਿਰ",
    "پر": "ਪਰ",
    "ذرا": "ਜ਼ਰਾ",
    "دھیان": "ਧਿਆਨ",
    "باہر": "ਬਾਹਰ",
    "ہلا": "ਹੱਲਾ",
    "گلا": "ਗੁੱਲਾ",
    "رولا": "ਰੌਲਾ",
    "پان": "ਪਾਉਣ",
    "پانا": "ਪਾਉਣਾ",
    "سارا": "ਸਾਰਾ",
    "سارے": "ਸਾਰੇ",
    "ساری": "ਸਾਰੀ",
    "دن": "ਦਿਨ",
    "وچ": "ਵਿੱਚ",
    "ضائع": "ਜ਼ਾਇਆ",
    "دتا": "ਦਿੱਤਾ",
    "کیتا": "ਕੀਤਾ",
    "کجھ": "ਕੁਝ",
    "کچھ": "ਕੁਝ",
}

# Aspirated Shahmukhi compound characters (consonant + do-chashmi heh)
SHAHMUKHI_ASPIRATED_MAP: Dict[str, str] = {
    "پھ": "ਫ", "بھ": "ਭ", "تھ": "ਥ", "ٹھ": "ਠ", "جھ": "ਝ",
    "چھ": "ਛ", "دھ": "ਧ", "ڈھ": "ਢ", "کھ": "ਖ", "گھ": "ਘ",
}

# Character-level Shahmukhi to Gurmukhi fallback mapping
SHAHMUKHI_TO_GURMUKHI_CHARS: Dict[str, str] = {
    "ا": "ਅ", "آ": "ਆ", "ب": "ਬ", "پ": "ਪ", "ت": "ਤ", "ٹ": "ਟ",
    "ث": "ਸ", "ج": "ਜ", "چ": "ਚ", "ح": "ਹ", "خ": "ਖ਼", "د": "ਦ",
    "ڈ": "ਡ", "ذ": "ਜ਼", "ر": "ਰ", "ڑ": "ੜ", "ز": "ਜ਼", "ژ": "ਜ਼",
    "س": "ਸ", "ش": "ਸ਼", "ص": "ਸ", "ض": "ਜ਼", "ط": "ਤ", "ظ": "ਜ਼",
    "ع": "ਅ", "غ": "ਗ਼", "ف": "ਫ", "ق": "ਕ", "ک": "ਕ", "گ": "ਗ",
    "ل": "ਲ", "م": "ਮ", "ن": "ਨ", "ں": "ਂ", "و": "ਵ", "ہ": "ਹ",
    "ھ": "ਹ", "ء": "", "ی": "ੀ", "ے": "ੇ", "ئ": "ਇ",
}


def transliterate_shahmukhi_to_gurmukhi(text: str) -> str:
    """Convert Shahmukhi text to Gurmukhi phonetics for native Punjabi TTS engines."""
    if not text:
        return ""

    tokens = text.split()
    converted_tokens = []

    import re
    _DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")

    for token in tokens:
        # Strip punctuation for lookup
        clean_token = token.strip("۔،؛؟!.?\"'")
        lookup_token = _DIACRITICS.sub("", clean_token)
        punc_end = token[len(clean_token):] if len(clean_token) < len(token) else ""
        punc_start = token[:len(token) - len(clean_token) - len(punc_end)]

        if lookup_token in SHAHMUKHI_TO_GURMUKHI_WORDS:
            converted_tokens.append(punc_start + SHAHMUKHI_TO_GURMUKHI_WORDS[lookup_token] + punc_end)
        elif clean_token in SHAHMUKHI_TO_GURMUKHI_WORDS:
            converted_tokens.append(punc_start + SHAHMUKHI_TO_GURMUKHI_WORDS[clean_token] + punc_end)
        else:
            # Fallback character transliteration with 2-char aspirated digraphs & vowels
            char_res = []
            i = 0
            n = len(clean_token)
            while i < n:
                if i + 1 < n and clean_token[i : i + 2] in SHAHMUKHI_ASPIRATED_MAP:
                    char_res.append(SHAHMUKHI_ASPIRATED_MAP[clean_token[i : i + 2]])
                    i += 2
                else:
                    ch = clean_token[i]
                    if ch == "ا" and i > 0:
                        char_res.append("ਾ")  # Medial/final alef -> Kanna
                    elif ch == "ݨ":
                        char_res.append("ਣ")
                    elif ch == "و" and i > 0:
                        char_res.append("ੋ")  # Medial waw -> Hora
                    else:
                        char_res.append(SHAHMUKHI_TO_GURMUKHI_CHARS.get(ch, ch))
                    i += 1
            converted_tokens.append(punc_start + "".join(char_res) + punc_end)

    return " ".join(converted_tokens)


