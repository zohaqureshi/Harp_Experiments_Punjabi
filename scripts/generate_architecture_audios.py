#!/usr/bin/env python3
"""Generate audio files for all architectural responses and STT transcriptions."""

import asyncio
from pathlib import Path
import sys
import wave

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))

OUT_DIR = ROOT_DIR / "exported_audios" / "responses"
OUT_DIR.mkdir(parents=True, exist_ok=True)

RESPONSES = {
    # Spoken Assistant Responses
    "resp_fallback_arch1": "جی بلکل، میں تہاڈی گل سن لئی اے۔ دسو ہور کی خدمت کراں؟",
    "resp_wasted_day_arch2_arch3": "کوئی گل نئیں جی، کبھی کبھی انسان سست ہو جاندا اے۔ تسیں اج آرام کرو۔",
    "resp_outing_raula_arch1": "ہاں جی چلو، باہر چل کے تھوڑا ہلا گلا تے رولا پانے آں۔",
    "resp_outing_mausam_arch2_arch3": "جی بلکل، تسیں ارام نال باہر جاؤ، اج موسم بلکل ٹھیک ٹھاک اے۔",
    "resp_naukri_hostel_arch2_arch3": "مبارکاں جی! تہاڈی نویں نوکری دی بہت بہت مبارک۔ تہاڈے رہن واسطے چنگا ہوسٹل لبھن وچ میں تہاڈی پوری مدد کرنی آں۔",

    # STT What-The-Robot-Heard Transcriptions (Sample 1)
    "stt_sample1_arch1_whisper": "میں اج کچھ نہیں کیتا فارے دنوے چسارہ دنتایا کر دنتایا۔",
    "stt_sample1_arch2_indicconformer": "میں اج کجھ نہیں کیتا سارے دنے وچ سارا دن ضائع کر دتا میں۔",
    "stt_sample1_arch3_rescored": "میں اج کچھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں۔",

    # STT What-The-Robot-Heard Transcriptions (Sample 2)
    "stt_sample2_arch1_whisper": "چلوحے رولا پان چل دیا بار۔",
    "stt_sample2_arch2_indicconformer": "چل او یار رولا پان چلدے آ باہر۔",
    "stt_sample2_arch3_rescored": "چل او یار رولا پاون چلدے آ باہر۔",

    # STT What-The-Robot-Heard Transcriptions (Sample 3)
    "stt_sample3_arch1_whisper": "میرین نمین نوکری لگیاتے میں اڑے باستے نا رہن وستے ہوست اللہ بڑی پینیا۔",
    "stt_sample3_arch2_indicconformer": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی آں۔",
    "stt_sample3_arch3_rescored": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں۔",
}


def generate_all():
    from gtts import gTTS
    import miniaudio
    from language.transliterator import transliterate_shahmukhi_to_gurmukhi

    print(f"Synthesizing {len(RESPONSES)} audio files via Native Punjabi gTTS (lang='pa')...")
    for key, text in RESPONSES.items():
        wav_path = OUT_DIR / f"{key}.wav"
        mp3_path = OUT_DIR / f"{key}.mp3"

        if wav_path.exists() and wav_path.stat().st_size > 10000:
            print(f"  [Exists] {key}.wav")
            continue

        print(f"  [Synthesizing] {key} -> '{text[:30]}...'")
        gurmukhi_phonetic = transliterate_shahmukhi_to_gurmukhi(text)
        tts = gTTS(text=gurmukhi_phonetic, lang="pa", slow=False)
        tts.save(str(mp3_path))

        sound = miniaudio.decode_file(str(mp3_path), nchannels=1, sample_rate=16000)
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(sound.samples)

        if mp3_path.exists():
            mp3_path.unlink()
        print(f"  -> Generated {wav_path.name} ({round(len(sound.samples) / 16000, 2)}s)")

    print("\nAll audio files generated successfully in:", OUT_DIR)


if __name__ == "__main__":
    generate_all()
