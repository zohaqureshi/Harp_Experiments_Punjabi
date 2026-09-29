#!/usr/bin/env python3
"""Dedicated Start/Stop Microphone Recording Panel for HARP.

Provides explicit manual Start and Stop buttons, live volume level monitoring,
and an instant playback button to verify audio capture.
"""

import math
from pathlib import Path
import re
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
import wave

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RECORDINGS_DIR = PROJECT_ROOT / "logs/recordings"
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_WAV = str(RECORDINGS_DIR / "my_custom_recording.wav")


def detect_alsa_dmic():
    """Detect DMIC device."""
    try:
        res = subprocess.run(["arecord", "-l"], capture_output=True, text=True)
        if "DMIC" in res.stdout:
            m = re.search(r"card (\d+):.*device (\d+): DMIC", res.stdout)
            if m:
                return f"plughw:{m.group(1)},{m.group(2)}"
    except Exception:
        pass
    return "default"


class ManualRecorderGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("HARP — Microphone Audio Recorder")
        self.root.geometry("520x460")
        self.root.minsize(480, 420)
        self.root.configure(bg="#0f172a")

        self.device = detect_alsa_dmic()
        self.is_recording = False
        self.record_process = None
        self.recorded_bytes = bytearray()
        self.start_time = 0.0

        self._build_ui()

    def _build_ui(self):
        # Header
        header = tk.Frame(self.root, bg="#0f172a", pady=15)
        header.pack(fill=tk.X, padx=20)

        title = tk.Label(
            header,
            text="🎙️ Microphone Voice Recorder",
            font=("Helvetica", 16, "bold"),
            fg="#38bdf8",
            bg="#0f172a",
        )
        title.pack()

        subtitle = tk.Label(
            header,
            text=f"Hardware Input: {self.device}",
            font=("Helvetica", 10),
            fg="#94a3b8",
            bg="#0f172a",
        )
        subtitle.pack(pady=2)

        # Center Card
        card = tk.Frame(self.root, bg="#1e293b", bd=1, relief=tk.SOLID, padx=20, pady=20)
        card.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        # Timer & Status
        self.status_lbl = tk.Label(
            card,
            text="Click 'Start Recording' whenever you are ready.",
            font=("Helvetica", 11),
            fg="#cbd5e1",
            bg="#1e293b",
        )
        self.status_lbl.pack(pady=5)

        self.timer_lbl = tk.Label(
            card,
            text="00:00.0",
            font=("Courier", 24, "bold"),
            fg="#64748b",
            bg="#1e293b",
        )
        self.timer_lbl.pack(pady=5)

        # Level Bar
        self.level_bar = ttk.Progressbar(card, orient="horizontal", length=350, mode="determinate")
        self.level_bar.pack(pady=8)

        # Button Row
        btn_frame = tk.Frame(card, bg="#1e293b")
        btn_frame.pack(pady=15)

        self.start_btn = tk.Button(
            btn_frame,
            text="▶  Start Recording",
            font=("Helvetica", 12, "bold"),
            bg="#10b981",  # Emerald Green
            fg="white",
            activebackground="#059669",
            activeforeground="white",
            relief=tk.FLAT,
            padx=18,
            pady=10,
            cursor="hand2",
            command=self.start_recording,
        )
        self.start_btn.pack(side=tk.LEFT, padx=8)

        self.stop_btn = tk.Button(
            btn_frame,
            text="⏹  Stop Recording",
            font=("Helvetica", 12, "bold"),
            bg="#64748b",
            fg="white",
            activebackground="#dc2626",
            activeforeground="white",
            relief=tk.FLAT,
            padx=18,
            pady=10,
            state=tk.DISABLED,
            cursor="hand2",
            command=self.stop_recording,
        )
        self.stop_btn.pack(side=tk.LEFT, padx=8)

        # Playback Button
        self.play_btn = tk.Button(
            card,
            text="🔊  Play Back My Recording",
            font=("Helvetica", 11, "bold"),
            bg="#3b82f6",
            fg="white",
            activebackground="#2563eb",
            activeforeground="white",
            relief=tk.FLAT,
            padx=15,
            pady=8,
            state=tk.DISABLED,
            cursor="hand2",
            command=self.play_recording,
        )
        self.play_btn.pack(pady=8)

        # File info footer
        self.info_lbl = tk.Label(
            card,
            text="No audio recorded yet.",
            font=("Helvetica", 9),
            fg="#94a3b8",
            bg="#1e293b",
        )
        self.info_lbl.pack(pady=5)

    def start_recording(self):
        self.is_recording = True
        self.recorded_bytes.clear()
        self.start_time = time.time()

        # Update button states
        self.start_btn.configure(state=tk.DISABLED, bg="#64748b")
        self.stop_btn.configure(state=tk.NORMAL, bg="#ef4444")
        self.play_btn.configure(state=tk.DISABLED)

        self.status_lbl.configure(text="🔴 Recording... Speak into your microphone!", fg="#f87171")
        self.timer_lbl.configure(fg="#f87171")

        cmd = [
            "arecord", "-q",
            "-D", self.device,
            "-r", "16000",
            "-f", "S16_LE",
            "-c", "1",
            "-t", "raw",
        ]
        try:
            self.record_process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
        except Exception as e:
            messagebox.showerror("Error", f"Could not start arecord: {e}")
            self.stop_recording()
            return

        threading.Thread(target=self._reader_worker, daemon=True).start()
        self._update_timer()

    def _reader_worker(self):
        chunk_size = 960  # 30ms @ 16kHz
        while self.is_recording and self.record_process and self.record_process.stdout:
            try:
                data = self.record_process.stdout.read(chunk_size)
                if not data:
                    break
                self.recorded_bytes.extend(data)

                # Compute RMS
                num_samples = len(data) // 2
                if num_samples > 0:
                    shorts = struct.unpack(f"<{num_samples}h", data)
                    sum_sq = sum(s * s for s in shorts)
                    rms = math.sqrt(sum_sq / num_samples) / 32767.0
                    meter_pct = min(100.0, rms * 400.0)
                    self.root.after(0, lambda p=meter_pct: self.level_bar.configure(value=p))
            except Exception:
                break

    def _update_timer(self):
        if self.is_recording:
            elapsed = time.time() - self.start_time
            mins = int(elapsed // 60)
            secs = elapsed % 60
            self.timer_lbl.configure(text=f"{mins:02d}:{secs:04.1f}")
            self.root.after(100, self._update_timer)

    def stop_recording(self):
        self.is_recording = False
        if self.record_process:
            try:
                self.record_process.terminate()
                self.record_process.wait(timeout=0.5)
            except Exception:
                pass
            self.record_process = None

        self.start_btn.configure(state=tk.NORMAL, bg="#10b981")
        self.stop_btn.configure(state=tk.DISABLED, bg="#64748b")
        self.timer_lbl.configure(fg="#64748b")
        self.level_bar.configure(value=0)

        if len(self.recorded_bytes) < 3200:
            self.status_lbl.configure(text="Recording too short (under 100ms). Try again.", fg="#f59e0b")
            return

        # Save to WAV file
        with wave.open(OUTPUT_WAV, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(bytes(self.recorded_bytes))

        duration = len(self.recorded_bytes) / 32000.0
        self.status_lbl.configure(text=f"✔ Saved {duration:.1f}s audio! Click 'Play Back' to listen.", fg="#10b981")
        self.info_lbl.configure(text=f"Saved: {OUTPUT_WAV} ({duration:.1f}s, 16kHz mono)")
        self.play_btn.configure(state=tk.NORMAL)

    def play_recording(self):
        """Play using paplay or aplay."""
        try:
            subprocess.Popen(["paplay", OUTPUT_WAV], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            subprocess.Popen(["aplay", "-q", OUTPUT_WAV], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    root = tk.Tk()
    app = ManualRecorderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
