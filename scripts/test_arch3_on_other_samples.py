#!/usr/bin/env python3
"""Run full end-to-end Architecture 3 test on Sample 1 and Sample 2, synthesizing audio."""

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

from architecture3.rescored_engine import RescoredIndicConformerEngine
from evaluation.cer import compute_cer
from evaluation.wer import compute_wer
from gtts import gTTS
from language.transliterator import transliterate_shahmukhi_to_gurmukhi
from llm.conversation import ConversationHistory
from llm.providers.mock_provider import MockLLMEngine
import miniaudio

OUT_DIR = ROOT_DIR / "exported_audios" / "responses"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SAMPLES = [
    {
        "id": "sample_01",
        "name": "Sample 1: Wasted Day Statement",
        "file": str(ROOT_DIR / "exported_audios/test_audio_01_saara_din_zaya.wav"),
        "ground_truth": "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں۔",
        "expected_keywords": ["اج", "کچھ", "سارے دن", "ضائع", "کر دتا"],
        "out_wav": OUT_DIR / "arch3_test_sample1_response.wav",
    },
    {
        "id": "sample_02",
        "name": "Sample 2: Outing / Noise Command",
        "file": str(ROOT_DIR / "exported_audios/test_audio_02_raula_paan_chalo.wav"),
        "ground_truth": "رولا پاون چلو، باہر چلیے رولا پائیے",
        "expected_keywords": ["رولا", "پاون", "چلو", "باہر", "چلیے", "پائیے"],
        "out_wav": OUT_DIR / "arch3_test_sample2_response.wav",
    },
]


def run_tests():
    print("=" * 65)
    print(" Testing Architecture 3 End-to-End on Sample 1 and Sample 2")
    print("=" * 65)

    print("\n[1/3] Loading Architecture 3 (Rescored IndicConformer + KenLM + Disambiguator)...")
    engine = RescoredIndicConformerEngine(device="cpu")
    llm = MockLLMEngine()

    results = []

    for idx, s in enumerate(SAMPLES, 1):
        print(f"\n[{idx}/2] Processing: {s['name']}")
        print(f"  Audio File  : {s['file']}")
        print(f"  Ground Truth: {s['ground_truth']}")

        # 1. Transcribe with Arch 3
        t0 = time.perf_counter()
        res = engine.transcribe(s["file"])
        stt_latency = (time.perf_counter() - t0) * 1000.0

        stt_text = res.normalized_text
        wer = compute_wer(s["ground_truth"], stt_text, normalize=True)
        cer = compute_cer(s["ground_truth"], stt_text, normalize=True)
        matched_kw = [kw for kw in s["expected_keywords"] if kw in stt_text]
        kw_acc = (len(matched_kw) / len(s["expected_keywords"])) * 100.0

        print(f"  STT Output  : {stt_text}")
        print(f"  Candidates  : {res.metadata['num_candidates_evaluated']} candidates scored by KenLM shallow fusion")
        print(f"  Top Source  : {res.metadata.get('best_source')}")
        print(f"  WER: {wer*100:.2f}% | CER: {cer*100:.2f}% | Keyword Acc: {kw_acc:.1f}% | Latency: {stt_latency:.1f}ms")

        # 2. Conversational LLM Turn
        conv = ConversationHistory(max_history_turns=4)
        conv.add_user_message(stt_text)
        t0_llm = time.perf_counter()
        llm_reply = llm.generate(stt_text, conv.get_messages())
        llm_latency = (time.perf_counter() - t0_llm) * 1000.0

        print(f"  LLM Response: {llm_reply}")
        print(f"  Turn Latency: {stt_latency + llm_latency:.1f}ms")

        # 3. Synthesize Speech with Native Punjabi phonetics
        mp3_tmp = str(s["out_wav"]).replace(".wav", ".mp3")
        phonetic_pa = transliterate_shahmukhi_to_gurmukhi(llm_reply)
        tts = gTTS(text=phonetic_pa, lang="pa", slow=False)
        tts.save(mp3_tmp)

        sound = miniaudio.decode_file(mp3_tmp, nchannels=1, sample_rate=16000)
        with wave.open(str(s["out_wav"]), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(sound.samples)

        if os.path.exists(mp3_tmp):
            os.remove(mp3_tmp)

        dur_s = round(len(sound.samples) / 16000.0, 2)
        print(f"  Audio Spoken: Saved to {s['out_wav']} ({dur_s}s)")

        results.append({
            "sample": s["name"],
            "ground_truth": s["ground_truth"],
            "stt_output": stt_text,
            "wer": wer,
            "cer": cer,
            "kw_acc": kw_acc,
            "stt_latency": stt_latency,
            "llm_reply": llm_reply,
            "wav_path": str(s["out_wav"]),
            "duration_s": dur_s,
        })

    print("\n" + "=" * 65)
    print(" Testing Completed Successfully!")
    print("=" * 65)
    return results


if __name__ == "__main__":
    run_tests()
