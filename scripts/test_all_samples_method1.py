#!/usr/bin/env python3
"""Synthesize and compare all 3 HARP sample voices (replies + STT readbacks) using Method 1.

Method 1:
  Shahmukhi -> TTSTextProcessor.sanitize()
            -> Fixed Rule Transliterator v2 (transliterate_shahmukhi_to_gurmukhi)
            -> enforce_majhi_gurmukhi_phonetics()
            -> GTTSNativePunjabiEngine(lang="pa", tld="com")
"""

import base64
import hashlib
import json
from pathlib import Path
import shutil
import sys
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
pylib_dir = PROJECT_ROOT / "pylib"
if pylib_dir.exists() and str(pylib_dir) not in sys.path:
    sys.path.insert(0, str(pylib_dir))

from language.tts_text_processor import TTSTextProcessor
from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine

RESPONSES_DIR = PROJECT_ROOT / "exported_audios" / "responses"
INPUTS_DIR = PROJECT_ROOT / "exported_audios"
COMP_DIR = RESPONSES_DIR / "tts_comparison"
BEFORE_DIR = COMP_DIR / "before_method1"
BEFORE_DIR.mkdir(parents=True, exist_ok=True)

ITEMS = [
    {
        "id": "sample1_reply",
        "title": "Sample 1 — Gemini Majhi Reply (Wasted Day)",
        "text": "کوئی گل نہیں جی، کدی کدی بندے نوں ریسٹ دی لوڑ وی ہوندی اے۔ زیادہ فکر نہ کرو، ہن تسیں سکون کرو تے کل توں نویں شروعات کر لینا۔",
        "target_wav": RESPONSES_DIR / "gemini_live_wasted_day_response.wav",
        "input_wav": INPUTS_DIR / "test_audio_01_saara_din_zaya.wav",
    },
    {
        "id": "sample2_reply",
        "title": "Sample 2 — Gemini Majhi Reply (Outing Command)",
        "text": "ہاہا، یار میں تے روبوٹ آں، باہر جا کے رولا پایا تے میری بیٹری مک جانی اے۔ تُسیں جاؤ، میں ایتھے ای تہاڈا انتظار کرنا واں۔",
        "target_wav": RESPONSES_DIR / "gemini_live_sample2_outing_response.wav",
        "input_wav": INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav",
    },
    {
        "id": "sample3_reply",
        "title": "Sample 3 — Gemini Majhi Reply (New Job & Hostel)",
        "text": "مبارکاں جی نوکری ملن تے۔ تسیں کس علاقے وچ ہوسٹل لبھ رہے او تاکہ میں تہاڈی مدد کر سکاں؟",
        "target_wav": RESPONSES_DIR / "gemini_live_sample3_hostel_response.wav",
        "input_wav": INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav",
    },
    {
        "id": "sample1_stt",
        "title": "Sample 1 — Arch 3 STT Readback",
        "text": "میں اج کچھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں",
        "target_wav": RESPONSES_DIR / "stt_sample1_arch3_rescored.wav",
        "input_wav": INPUTS_DIR / "test_audio_01_saara_din_zaya.wav",
    },
    {
        "id": "sample2_stt",
        "title": "Sample 2 — Arch 3 STT Readback",
        "text": "چل او یار رولا پاون چلدے آ باہر",
        "target_wav": RESPONSES_DIR / "stt_sample2_arch3_rescored.wav",
        "input_wav": INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav",
    },
    {
        "id": "sample3_stt",
        "title": "Sample 3 — Arch 3 STT Readback",
        "text": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
        "target_wav": RESPONSES_DIR / "stt_sample3_arch3_rescored.wav",
        "input_wav": INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav",
    },
]


def sha256_short(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12] if path.exists() else "missing"


def to_b64(path: Path) -> str:
    if not path.exists():
        return ""
    return f"data:audio/wav;base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def main():
    processor = TTSTextProcessor()
    tts = GTTSNativePunjabiEngine(output_dir=str(COMP_DIR), tld="com", slow=False)
    report = []

    for item in ITEMS:
        target_wav: Path = item["target_wav"]
        before_wav = BEFORE_DIR / target_wav.name
        if target_wav.exists() and not before_wav.exists():
            shutil.copyfile(target_wav, before_wav)

        sanitized = processor.sanitize(item["text"])
        t0 = time.time()
        method1_wav = COMP_DIR / f"method1_{item['id']}.wav"
        tts.synthesize(sanitized, output_path=str(method1_wav))
        latency_ms = round((time.time() - t0) * 1000, 1)

        # Refresh dashboard target WAV with Method 1 output
        shutil.copyfile(method1_wav, target_wav)

        report.append({
            "id": item["id"],
            "title": item["title"],
            "shahmukhi": item["text"],
            "gurmukhi_method1": tts.last_gurmukhi_used,
            "before_wav": str(before_wav),
            "before_bytes": before_wav.stat().st_size if before_wav.exists() else 0,
            "before_sha256": sha256_short(before_wav),
            "method1_wav": str(method1_wav),
            "method1_bytes": method1_wav.stat().st_size if method1_wav.exists() else 0,
            "method1_sha256": sha256_short(method1_wav),
            "latency_ms": latency_ms,
        })

    (COMP_DIR / "all_samples_method1_summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    cards_html = ""
    for r in report:
        before_b64 = to_b64(Path(r["before_wav"]))
        after_b64 = to_b64(Path(r["method1_wav"]))
        cards_html += f"""
      <div class="bg-slate-800 border border-slate-700 rounded-2xl p-5 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2 class="text-sm font-bold text-emerald-400">{r['title']}</h2>
          <span class="text-xs font-mono text-slate-400">Before: {r['before_bytes']} B ({r['before_sha256']}) → Method 1: {r['method1_bytes']} B ({r['method1_sha256']}) | {r['latency_ms']} ms</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-sm">
          <div class="bg-slate-900/80 p-3 rounded-xl border border-slate-700/70">
            <div class="text-[11px] uppercase text-slate-400 mb-1">Shahmukhi</div>
            <div dir="rtl" class="text-slate-100 leading-relaxed">{r['shahmukhi']}</div>
          </div>
          <div class="bg-slate-900/80 p-3 rounded-xl border border-slate-700/70">
            <div class="text-[11px] uppercase text-slate-400 mb-1">Method 1 Gurmukhi (lang='pa')</div>
            <div class="text-sky-300 leading-relaxed">{r['gurmukhi_method1']}</div>
          </div>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <div>
            <div class="text-[11px] text-amber-300 mb-1 font-semibold">Before (Legacy Transliterator)</div>
            <audio controls class="w-full" src="{before_b64}"></audio>
          </div>
          <div>
            <div class="text-[11px] text-emerald-300 mb-1 font-semibold">After (Method 1 — Fixed Rules v2 + lang='pa')</div>
            <audio controls class="w-full" src="{after_b64}"></audio>
          </div>
        </div>
      </div>
"""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>HARP All Sample Voices — Method 1 Evaluation</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-slate-900 text-slate-100 p-6 font-sans">
  <div class="max-w-5xl mx-auto space-y-5">
    <div class="border-b border-slate-700 pb-4">
      <h1 class="text-xl font-bold text-white">HARP All Sample Voices — Method 1 (Fixed Rules v2 + gTTS lang='pa')</h1>
      <p class="text-xs text-slate-400 mt-1">Side-by-side Before vs Method 1 across all 3 Gemini replies and all 3 Arch 3 STT readbacks.</p>
    </div>
    {cards_html}
  </div>
</body>
</html>
"""
    out_html = PROJECT_ROOT / "tts_pronunciation_comparison.html"
    out_html.write_text(html, encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nUpdated comparison HTML: {out_html}")


if __name__ == "__main__":
    main()
