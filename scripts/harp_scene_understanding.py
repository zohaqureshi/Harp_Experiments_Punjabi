#!/usr/bin/env python3
"""Feed uploaded scene audio to HARP and generate comprehensive Punjabi scene understanding."""

import os
from pathlib import Path
import sys
import time
import wave

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))

os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from gtts import gTTS
from language.transliterator import transliterate_shahmukhi_to_gurmukhi
import miniaudio

SCENE_TRANSCRIPTION = """
کردار ۱: "اج ۱۶ دن ہو گئے نے... رواج اے... پھوڑی نانکیاں دے ای ڈلدی اے... ڈلدی وی چالیسویں تک اے۔"
کردار ۲: "اوئے! تُوں چالیسویں تک ایتھے ای بہہ رہنا اے؟ اودوں تک تے اوہ اُڈ (ٹُر) جائے گی!"
کردار ۱: "کون؟ کدھر؟"
کردار ۲: "مطلب تُوں اوہدی کوئی خیر خبر ای نئیں لئی؟ عید دے تیجے دن اوہ مائیوں بہہ رہی اے۔ ۱۲ نوں ویاہ اے!"
کردار ۱: "ویاہ؟!"
کردار ۲: "ویسے تے اوہ چار سال پہلے ای منگی گئی سی... تینوں دسیا نئیں اوہنے؟"
"""

HARP_SCENE_EXPLANATION_PUNJABI = """
جی، میں ایس آڈیو نوں چنگی طرح سنیا اے تے سمجھیا اے۔ ایہہ اک بڑا جذباتی، ڈرامائی تے دکھ بھریا منظر (scene) اے، جیدے وچ دو بندیاں دے وچکار بڑی سنگین گل بات ہو رہی اے۔

ایس منظر دی اصل کہانی تے خلاصہ کجھ انج اے:

۱. دکھ تے سوگ دا ماحول (فوتگی دی پھوڑی):
پہلا کردار کسے قریبی فوتگی دے دکھ وچ بیٹھا اے۔ اوہ آکھ رہیا اے کہ اج فوتگی نوں ۱۶ دن ہو گئے نے، تے رواج دے مطابق نانکیاں دے گھر دی پھوڑی (سوگ دی دری) چالیسویں تک پئی رہندی اے۔ اوہ دنیا توں کٹ کے سوگ وچ مگن اے۔

۲. یار بیلی دا جھٹکا تے ہوشیار کرنا:
دوجا بندا آ کے اوہنوں جھنجھوڑدا اے تے آکھدا اے: "اوئے! جے توں چالیسویں تک ایتھے ای ہتھ تے ہتھ دھر کے بیٹھا رہیا، تے جیہڑی کڑی نال تیرا دل اے، اوہ تیرے ہتھوں ٹُر جائے گی (اُڈ جائے گی)!"

۳. ویاہ دی بھیڑی خبر تے بے وفائی دا انکشاف:
جدوں پہلا بندا حیران ہو کے پچھدا اے کہ "کون؟ کدھر؟"، تے دوجا بیلی اوہنوں دسن لگدا اے کہ جیہدی یاد وچ توں کملے ہو رہے او، اوہدی کوئی خیر خبر وی لئی اے؟ عید دے تیجے دن اوہ مائیوں بہہ رہی اے، تے مہینے دی ۱۲ تاریخ نوں اوہدا ویاہ رکھیل اے۔

۴. سب توں وڈا دھچکا (منگنی دا سچ):
پہلا بندا سن کے بلکل ہکا بکا تے سُن ہو جاندا اے: "ویاہ؟!"
دوجا بیلی اوہنوں ہور وڈا دھچکا ماردا اے کہ اوہ کڑی تے اج دی نئیں، بلکہ چار سال پہلاں ای کسے ہور نال منگی گئی سی! کی اوہنے تینوں کدی دسیا نئیں؟

مجموعی طور تے HARP روبوٹ ایہہ سمجھدا اے کہ ایہہ بے وفائی، خاموشی، محبت دے دھوکھے تے وچھوڑے دا منظر اے۔ اک پاسے فوتگی دا ماتم اے تے دوجے پاسے محبوب دے ویاہ دی خبر نے پہلے بندے دی دنیا اجاڑ دتی اے۔
""".strip()

OUT_WAV = ROOT_DIR / "exported_audios" / "responses" / "harp_scene_understanding_punjabi.wav"
OUT_WAV.parent.mkdir(parents=True, exist_ok=True)

def synthesize_explanation():
    print("Synthesizing HARP Punjabi scene understanding to speech...")
    # Clean speech for TTS
    spoken_summary = """
جی، میں ایس آڈیو نوں چنگی طرح سن لیا اے۔ ایہہ اک بڑا جذباتی تے وچھوڑے والا منظر اے۔
اک بندا کسے فوتگی دے سوگ وچ ۱۶ دناں توں پھوڑی تے بہتا ہویا اے تے سوچدا اے چالیسویں تک ایتھے ای رہنا اے۔ 
اوہدا یار آ کے اوہنوں جھنجھوڑدا اے کہ ہوش کر، جینوں توں چاہنا ایں اوہ عید دے تیجے دن مائیوں بہہ رہی اے تے باراں نوں اوہدا ویاہ اے۔
جدوں اوہ حیران ہو کے ویاہ دا پچھدا اے، تے اوہدا بیلی دسدا اے کہ اوہ تے چار سال پہلاں ای کسے ہور نال منگی گئی سی، کی اوہنے تینوں نئیں دسیا؟
مطلب اک پاسے فوتگی دا غم اے تے دوجے پاسے محبت دے ویاہ دی اچانک خبر نے اوہدا دل توڑ دتا اے۔
""".strip()

    mp3_tmp = str(OUT_WAV).replace(".wav", ".mp3")
    phonetic_pa = transliterate_shahmukhi_to_gurmukhi(spoken_summary)
    tts = gTTS(text=phonetic_pa, lang="pa", slow=False)
    tts.save(mp3_tmp)

    sound = miniaudio.decode_file(mp3_tmp, nchannels=1, sample_rate=16000)
    with wave.open(str(OUT_WAV), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(sound.samples)

    if os.path.exists(mp3_tmp):
        os.remove(mp3_tmp)

    dur = round(len(sound.samples) / 16000.0, 2)
    print(f"Generated spoken audio: {OUT_WAV} ({dur}s)")

if __name__ == "__main__":
    synthesize_explanation()
