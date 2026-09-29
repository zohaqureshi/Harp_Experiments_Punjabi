#!/usr/bin/env python3
"""Step 2: Microphone Capture & Echo Loopback Test for HARP."""

import base64
import math
from pathlib import Path
import struct
import subprocess
import sys
import time
import wave

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RECORDINGS_DIR = PROJECT_ROOT / "logs/recordings"
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
WAV_PATH = str(RECORDINGS_DIR / "step2_mic_loopback.wav")
HTML_WIDGET_PATH = "/home/faiza/.gemini/antigravity/brain/f6d22731-bb8e-424d-af4d-504b76713d32/step2_mic_player.html"


def detect_dmic():
    try:
        res = subprocess.run(["arecord", "-l"], capture_output=True, text=True)
        if "DMIC" in res.stdout:
            import re
            m = re.search(r"card (\d+):.*device (\d+): DMIC", res.stdout)
            if m:
                return f"plughw:{m.group(1)},{m.group(2)}"
    except Exception:
        pass
    return "default"


def main():
    device = detect_dmic()
    print("=" * 55)
    print("   STEP 2: MICROPHONE CAPTURE & LOOPBACK TEST")
    print(f"   Target Device: {device}")
    print("=" * 55)

    print("\nPreparing to record a 5-second voice sample...")
    for i in range(3, 0, -1):
        print(f"Starting in {i}...", flush=True)
        time.sleep(1)

    print("\n🔴 RECORDING NOW... (Speak in Punjabi or English for 5 seconds!)", flush=True)

    cmd = [
        "arecord",
        "-D", device,
        "-d", "5",
        "-f", "S16_LE",
        "-r", "16000",
        "-c", "1",
        WAV_PATH,
    ]
    subprocess.run(cmd)
    print("✔ Recording complete!\n", flush=True)

    # Analyze audio file
    wf = wave.open(WAV_PATH, "rb")
    frames = wf.readframes(wf.getnframes())
    duration = wf.getnframes() / wf.getframerate()
    shorts = struct.unpack(f"<{len(frames)//2}h", frames)
    max_amp = max(abs(s) for s in shorts)
    rms = math.sqrt(sum(s * s for s in shorts) / len(shorts)) / 32767.0
    wf.close()

    print(f"Recorded Duration: {duration:.2f}s")
    print(f"Peak Amplitude:    {max_amp} / 32767")
    print(f"Mean RMS Energy:   {rms:.4f}")

    # Generate interactive HTML audio widget with recorded voice
    with open(WAV_PATH, "rb") as f:
        b64_audio = base64.b64encode(f.read()).decode("utf-8")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-3 font-sans">
  <div class="bg-[var(--card)] text-[var(--foreground)] border border-[var(--border)] rounded-2xl p-5 shadow-lg max-w-lg mx-auto">
    <div class="flex items-center justify-between border-b border-[var(--border)] pb-3 mb-4">
      <div>
        <h2 class="text-[var(--foreground)] font-bold text-base flex items-center gap-2">
          <span class="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse"></span>
          Step 2: Your Recorded Microphone Audio
        </h2>
        <p class="text-[var(--muted-foreground)] text-xs font-medium">Verify your microphone capture clarity</p>
      </div>
      <span class="text-xs px-2 py-1 rounded bg-emerald-500/20 text-emerald-400 font-mono">5.0s Sample</span>
    </div>

    <div class="bg-[var(--background)] border border-[var(--border)] rounded-xl p-4 my-3">
      <div class="flex items-center justify-between text-xs text-[var(--muted-foreground)] mb-2 font-mono">
        <span>Peak: <strong class="text-[var(--foreground)]">{max_amp} / 32767</strong></span>
        <span>RMS: <strong class="text-[var(--foreground)]">{rms:.4f}</strong></span>
        <span>Format: <strong class="text-[var(--foreground)]">16kHz Mono</strong></span>
      </div>
      <audio controls class="w-full rounded-lg mt-2">
        <source src="data:audio/wav;base64,{b64_audio}" type="audio/wav">
        Your browser does not support audio playback.
      </audio>
    </div>

    <p class="text-xs text-[var(--muted-foreground)] text-center mt-2">
      Click <strong>Play (▶)</strong> above to listen to your recorded voice.
    </p>
  </div>
</body>
</html>"""

    with open(HTML_WIDGET_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    # Also play through paplay on host
    try:
        subprocess.run(["paplay", WAV_PATH], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


if __name__ == "__main__":
    main()
