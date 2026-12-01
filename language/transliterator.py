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
    "نہیں": "ਨਹੀਂ",
    "نئیں": "ਨਹੀਂ",
    "وی": "ਵੀ",
    "ریسٹ": "ਰੈਸਟ",
    "لوڑ": "ਲੋੜ",
    "زیادہ": "ਜ਼ਿਆਦਾ",
    "فکر": "ਫ਼ਿਕਰ",
    "نہ": "ਨਾ",
    "کرو": "ਕਰੋ",
    "سکون": "ਸਕੂਨ",
    "کل": "ਕੱਲ੍ਹ",
    "توں": "ਤੋਂ",
    "شروعات": "ਸ਼ੁਰੂਆਤ",
    "لینا": "ਲੈਣਾ",
    "لین": "ਲੈਣ",
    "ویلا": "ਵੇਲਾ",
    "ہجے": "ਹਜੇ",
    "تھوڑا": "ਥੋੜ੍ਹਾ",
    "بندے": "ਬੰਦੇ",
    "بندہ": "ਬੰਦਾ",
    "نوں": "ਨੂੰ",
    "تے": "ਤੇ",
    "جاندا": "ਜਾਂਦਾ",
    "جاندی": "ਜਾਂਦੀ",
    "جاندے": "ਜਾਂਦੇ",
    "جانی": "ਜਾਣੀ",
    "اینج": "ਐਂਜ",
    "مدد": "ਮਦਦ",
    "مبارکاں": "ਮੁਬਾਰਕਾਂ",
    "ملن": "ਮਿਲਣ",
    "نوکری": "ਨੌਕਰੀ",
    "کس": "ਕਿਸ",
    "علاقے": "ਇਲਾਕੇ",
    "ہوسٹل": "ਹੋਸਟਲ",
    "لبھ": "ਲੱਭ",
    "لبھدی": "ਲੱਭਦੀ",
    "تاکہ": "ਤਾਂਕਿ",
    "بیٹری": "ਬੈਟਰੀ",
    "مک": "ਮੁੱਕ",
    "انتظار": "ਇੰਤਜ਼ਾਰ",
    "پایا": "ਪਾਇਆ",
    "واسطے": "ਵਾਸਤੇ",
    "پئی": "ਪਈ",
    "ہاں": "ਹਾਂ",
    "ہے": "ਹੈ",
    "ہیگا": "ਹੈਗਾ",
    "پاون": "ਪਾਉਣ",
    "پائیے": "ਪਾਈਏ",
    "اوہدے": "ਓਹਦੇ",
    "اوہ": "ਓਹ",
    "ایہہ": "ਇਹ",
    "ہندا": "ਹੁੰਦਾ",
    "ہندی": "ਹੁੰਦੀ",
    "ہندے": "ਹੁੰਦੇ",
    "ہندیاں": "ਹੁੰਦੀਆਂ",
    "بلکل": "ਬਿਲਕੁਲ",
    "کیڑا": "ਕਿਹੜਾ",
    "کیڑی": "ਕਿਹੜੀ",
    "کیڑے": "ਕਿਹੜੇ",
    "لگی": "ਲੱਗੀ",
    "رہن": "ਰਹਿਣ",
    "چل": "ਚੱਲ",
    "چلدے": "ਚੱਲਦੇ",
    "آ": "ਆ",
    "اچھا": "ਅੱਛਾ",
    "یا": "ਯਾ",
    "گیم": "ਗੇਮ",
    "کھیڈ": "ਖੇਡ",
    "کھیڈیے": "ਖੇਡੀਏ",
    "کھیلیے": "ਖੇਲੀਏ",
    "کھیلئے": "ਖੇਲੀਏ",
    "کھیل": "ਖੇਲ",
    "پسند": "ਪਸੰਦ",
    "پسندیدہ": "ਪਸੰਦੀਦਾ",
    "فیورٹ": "ਫ਼ੇਵਰਿਟ",
    "گانا": "ਗਾਣਾ",
    "گانے": "ਗਾਣੇ",
    "دیواں": "ਦੇਵਾਂ",
    "دیوے": "ਦੇਵੇ",
    "لواں": "ਲਵਾਂ",
    "لیواں": "ਲੇਵਾਂ",
    "لاواں": "ਲਾਵਾਂ",
    "سناواں": "ਸੁਣਾਵਾਂ",
    "چلاواں": "ਚਲਾਵਾਂ",
    "بور": "ਬੋਰ",
    "پنجابی": "ਪੰਜਾਬੀ",
    "تینوں": "ਤੈਨੂੰ",
    "تیرا": "ਤੇਰਾ",
    "تیری": "ਤੇਰੀ",
    "تیرے": "ਤੇਰੇ",
    "جیہڑا": "ਜਿਹੜਾ",
    "جیہڑی": "ਜਿਹੜੀ",
    "جیہڑے": "ਜਿਹੜੇ",
    "کیہ": "ਕੀ",
    "سننا": "ਸੁਣਨਾ",
    "سوہنا": "ਸੋਹਣਾ",
    "سوہݨا": "ਸੋਹਣਾ",
    "سوہݨی": "ਸੋਹਣੀ",
    "چنگا": "ਚੰਗਾ",
    "چنگی": "ਚੰਗੀ",
    "چنگے": "ਚੰਗੇ",
    "رنگ": "ਰੰਗ",
    "اندر": "ਅੰਦਰ",
    "ٹپا": "ਟੱਪਾ",
    "مزے": "ਮਜ਼ੇ",
    "کرویں": "ਕਰਵੇਂ",
    "زندگی": "ਜ਼ਿੰਦਗੀ",
    "ویلے": "ਵੇਲੇ",
    "نیں": "ਨੇ",
    "رہندے": "ਰਹਿੰਦੇ",
    "ریندے": "ਰਹਿੰਦੇ",
    "رہندی": "ਰਹਿੰਦੀ",
    "رہندا": "ਰਹਿੰਦਾ",
    "رہندیاں": "ਰਹਿੰਦੀਆਂ",
    "آؤندے": "ਆਉਂਦੇ",
    "آوندے": "ਆਉਂਦੇ",
    "اونچ": "ਊਂਚ",
    "نیچ": "ਨੀਚ",
    "اوکھے": "ਔਖੇ",
    "اوکھا": "ਔਖਾ",
    "اوکھی": "ਔਖੀ",
    "اپنے": "ਆਪਣੇ",
    "اپݨے": "ਆਪਣੇ",
    "ماڑے": "ਮਾੜੇ",
    "اتار": "ਉਤਾਰ",
    "چڑھاؤ": "ਚੜ੍ਹਾਅ",
    "کہندے": "ਕਹਿੰਦੇ",
    "کہندا": "ਕਹਿੰਦਾ",
    "کہندی": "ਕਹਿੰਦੀ",
    "جائے": "ਜਾਏ",
    "آئے": "ਆਏ",
    "ہوئے": "ਹੋਏ",
    "لو": "ਲਓ",
    "ٹینشن": "ਟੈਂਸ਼ਨ",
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
    "ھ": "ਹ", "ء": "", "ی": "ੀ", "ے": "ੇ", "ئ": "ਇ", "ؤ": "ਓ",
}

_GURMUKHI_VOWEL_MATRAS = set("ਾਿੀੁੂੇੈੋੌ")
_GURMUKHI_INDEP_VOWELS = set("ਅਆਇਈਉਊਏਐਓਔ")
_GURMUKHI_CONSONANTS = set("ਕਖਗਘਙਚਛਜਝਞਟਠਡਢਣਤਥਦਧਨਪਫਬਭਮਯਰਲਵਸ਼ਸਹਖ਼ਗ਼ਜ਼ੜਫ਼")

# Enforce authentic Pakistani Majhi /h/-elision even on externally generated Gurmukhi
_MAJHI_GURMUKHI_OVERRIDES: Dict[str, str] = {
    "ਤੁਹਾਡਾ": "ਤੁਆਡਾ",
    "ਤੁਹਾਡੀ": "ਤੁਆਡੀ",
    "ਤੁਹਾਡੇ": "ਤੁਆਡੇ",
    "ਤੁਹਾਨੂੰ": "ਤੁਆਨੂੰ",
}


def enforce_majhi_gurmukhi_phonetics(gurmukhi_text: str) -> str:
    """Apply Pakistani Majhi phonetic overrides and clean punctuation for Punjabi TTS."""
    if not gurmukhi_text:
        return ""
    out = gurmukhi_text
    for src, dst in _MAJHI_GURMUKHI_OVERRIDES.items():
        out = out.replace(src, dst)
    # Normalize Shahmukhi / Devanagari punctuation to clean ASCII pauses for gTTS
    out = (
        out.replace("۔", ".")
        .replace("।", ".")
        .replace("،", ",")
        .replace("؛", ",")
        .replace("؟", "?")
    )
    return " ".join(out.split())


def transliterate_shahmukhi_to_gurmukhi(text: str) -> str:
    """Convert Shahmukhi text to Gurmukhi phonetics for native Punjabi TTS engines."""
    if not text:
        return ""

    import re
    _DIACRITICS = re.compile(r"[\u064B-\u065F\u0670]")
    tokens = text.split()
    converted_tokens = []

    for token in tokens:
        # Preserve leading/trailing punctuation accurately
        m = re.match(r"^([۔،؛؟!.,\"']*?)(.*?)([۔،؛؟!.,\"']*)$", token)
        punc_start, clean_token, punc_end = m.groups() if m else ("", token, "")
        lookup_token = _DIACRITICS.sub("", clean_token)

        if lookup_token in SHAHMUKHI_TO_GURMUKHI_WORDS:
            converted_tokens.append(punc_start + SHAHMUKHI_TO_GURMUKHI_WORDS[lookup_token] + punc_end)
            continue
        if clean_token in SHAHMUKHI_TO_GURMUKHI_WORDS:
            converted_tokens.append(punc_start + SHAHMUKHI_TO_GURMUKHI_WORDS[clean_token] + punc_end)
            continue

        # Fallback character transliteration preserving short vowels, tashdeed->adhak, and hiatus
        char_res = []
        i = 0
        n = len(clean_token)
        while i < n:
            ch = clean_token[i]

            # Short-vowel & gemination diacritics in Shahmukhi
            if ch in ("\u064E", "\u0652", "\u0651"):  # zabar / sukun / tashdeed (handled ahead)
                i += 1
                continue
            if ch == "\u0650":  # zer -> sihari
                char_res.append("ਿ")
                i += 1
                continue
            if ch == "\u064F":  # pesh -> aunkar
                char_res.append("ੁ")
                i += 1
                continue

            # If next char is tashdeed (\u0651), Gurmukhi adhak (ੱ) precedes the geminated consonant
            has_tashdeed = (i + 1 < n and clean_token[i + 1] == "\u0651")
            if has_tashdeed and char_res:
                char_res.append("ੱ")

            # Initial vowel carriers with zer/pesh: اِ -> ਇ, اِی -> ਈ, اُ -> ਉ, اُو -> ਊ
            if i == 0 and ch in ("ا", "ع") and i + 1 < n:
                nxt = clean_token[i + 1]
                if nxt == "\u0650":
                    if i + 2 < n and clean_token[i + 2] == "ی":
                        char_res.append("ਈ")
                        i += 3
                    else:
                        char_res.append("ਇ")
                        i += 2
                    continue
                if nxt == "\u064F":
                    if i + 2 < n and clean_token[i + 2] == "و":
                        char_res.append("ਊ")
                        i += 3
                    else:
                        char_res.append("ਉ")
                        i += 2
                    continue
                if nxt == "ی":
                    char_res.append("ਏ")
                    i += 2
                    continue
                if nxt == "و":
                    char_res.append("ਓ")
                    i += 2
                    continue

            # Aspirated digraphs (e.g., پھ -> ਫ)
            if i + 1 < n and clean_token[i : i + 2] in SHAHMUKHI_ASPIRATED_MAP:
                char_res.append(SHAHMUKHI_ASPIRATED_MAP[clean_token[i : i + 2]])
                i += 2
                continue

            prev_out = char_res[-1] if char_res else ""
            nxt_ch = clean_token[i + 1] if i + 1 < n else ""

            if ch == "ا" and i > 0:
                if prev_out in _GURMUKHI_VOWEL_MATRAS or prev_out in _GURMUKHI_INDEP_VOWELS:
                    char_res.append("ਆ")
                else:
                    char_res.append("ਾ")
            elif ch == "ݨ":
                char_res.append("ਣ")
            elif ch == "ؤ":
                # Medial 'ؤ' before consonant (e.g., جاؤندے -> ਜਾਉਂਦੇ) is 'ਉ'; word-final 'ؤ' is 'ਓ'
                char_res.append("ਉ" if i + 1 < n else "ਓ")
            elif ch == "ن" and 0 < i < n - 1 and nxt_ch in {"ب", "پ", "ت", "ٹ", "ج", "چ", "د", "ڈ", "ک", "گ"}:
                # Homorganic nasalization before stops: 'ਂ' after long vowels or 'ਉ', 'ੰ' after short vowels/consonants
                if prev_out in set("ਾੀੂੇੈੋੌਆਈਊਏਐਓਔਉ"):
                    char_res.append("ਂ")
                else:
                    char_res.append("ੰ")
            elif ch == "و" and i > 0:
                prev_is_vowel = (
                    prev_out in _GURMUKHI_VOWEL_MATRAS
                    or prev_out in _GURMUKHI_INDEP_VOWELS
                )
                # Before a vowel letter or medially after a vowel, 'و' is consonant glide 'ਵ' (/v/)
                if nxt_ch in ("ا", "آ", "ے", "ی") or (prev_is_vowel and i + 1 < n):
                    char_res.append("ਵ")
                elif prev_is_vowel:
                    char_res.append("ਓ")
                else:
                    char_res.append("ੋ")
            elif ch == "ی":
                if i == 0:
                    # Word-initial 'ی' (e.g., یا, یاد) is consonant 'ਯ', never matra 'ੀ'
                    char_res.append("ਯ")
                elif prev_out in _GURMUKHI_VOWEL_MATRAS or prev_out in _GURMUKHI_INDEP_VOWELS:
                    # Prevent invalid stacked matras (e.g., پایا -> ਪਾਇਆ, not ਪਾੀਾ)
                    if nxt_ch == "ا":
                        char_res.append("ਇ")
                    else:
                        char_res.append("ਈ")
                else:
                    char_res.append("ੀ")
            elif ch == "ے":
                if (
                    i == 0
                    or not prev_out
                    or prev_out in _GURMUKHI_VOWEL_MATRAS
                    or prev_out in _GURMUKHI_INDEP_VOWELS
                ):
                    char_res.append("ਏ")
                else:
                    char_res.append("ੇ")
            elif ch == "ہ" and i == n - 1 and i > 1 and prev_out in _GURMUKHI_CONSONANTS:
                # Word-final silent heh (e.g., تاکہ, مسلہ) maps to soft vowel rather than literal 'ਹ'
                char_res.append("ਾ")
            else:
                char_res.append(SHAHMUKHI_TO_GURMUKHI_CHARS.get(ch, ch))
            i += 1

        converted_tokens.append(punc_start + "".join(char_res) + punc_end)

    return " ".join(converted_tokens)
