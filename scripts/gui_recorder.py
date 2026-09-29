#!/usr/bin/env python3
"""HARP Punjabi Voice Assistant — Desktop Microphone Recorder GUI.

Provides an interactive popup window with a push-to-talk / toggle microphone button,
live recording timer, and conversation display.
"""

import math
import os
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

# Ensure project root is in sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from audio.playback import AudioPlayer
from config_loader import load_config
from conversation.orchestrator import ConversationalOrchestrator
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer
from language.tts_text_processor import TTSTextProcessor
from llm.providers.mock_provider import MockLLMEngine
from stt.providers.mock_provider import MockSTTEngine
from tts.providers.mock_provider import MockTTSEngine


def detect_alsa_dmic():
    """Auto-detect DMIC hardware endpoint on Intel SOF systems."""
    try:
        res = subprocess.run(["arecord", "-l"], capture_output=True, text=True)
        if "DMIC" in res.stdout:
            m = re.search(r"card (\d+):.*device (\d+): DMIC", res.stdout)
            if m:
                return f"plughw:{m.group(1)},{m.group(2)}"
    except Exception:
        pass
    return "default"


class HARPVoiceRecorderGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("HARP — Pakistani Punjabi Voice Assistant")
        self.root.geometry("640x700")
        self.root.minsize(580, 620)
        self.root.configure(bg="#0f172a")  # Dark slate background

        self.config = load_config()
        self.dmic_device = detect_alsa_dmic()

        # Initialize core conversation orchestrator
        self.stt_engine = MockSTTEngine(predefined_text="تسی کی کر رہے او؟")
        self.llm_engine = MockLLMEngine()
        from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine
        self.tts_engine = GTTSNativePunjabiEngine(output_dir=self.config.tts.output_dir)
        self.kenlm_ranker = KenLMRanker()
        self.normalizer = ShahmukhiNormalizer()
        self.tts_processor = TTSTextProcessor()
        self.audio_player = AudioPlayer()

        self.orchestrator = ConversationalOrchestrator(
            config=self.config,
            stt_engine=self.stt_engine,
            llm_engine=self.llm_engine,
            tts_engine=self.tts_engine,
            kenlm_ranker=self.kenlm_ranker,
            normalizer=self.normalizer,
            tts_processor=self.tts_processor,
        )

        # Recording state
        self.is_recording = False
        self.record_process = None
        self.recorded_bytes = bytearray()
        self.record_start_time = 0.0
        self.last_tts_audio = None
        self._reader_thread = None

        self._build_ui()

    def _build_ui(self):
        # Header
        header_frame = tk.Frame(self.root, bg="#0f172a", pady=15)
        header_frame.pack(fill=tk.X, padx=20)

        title_lbl = tk.Label(
            header_frame,
            text="HARP Voice Assistant",
            font=("Helvetica", 18, "bold"),
            fg="#38bdf8",
            bg="#0f172a",
        )
        title_lbl.pack()

        subtitle_lbl = tk.Label(
            header_frame,
            text="Pakistani Majhi Punjabi (Shahmukhi) • Interactive Voice Testing",
            font=("Helvetica", 10),
            fg="#94a3b8",
            bg="#0f172a",
        )
        subtitle_lbl.pack()

        # Center Microphone Control Card
        ctrl_card = tk.Frame(self.root, bg="#1e293b", bd=1, relief=tk.SOLID, padx=20, pady=20)
        ctrl_card.pack(fill=tk.X, padx=25, pady=10)

        # Status & Timer Indicator
        self.status_lbl = tk.Label(
            ctrl_card,
            text="Ready — Click the microphone to record your voice",
            font=("Helvetica", 11),
            fg="#cbd5e1",
            bg="#1e293b",
        )
        self.status_lbl.pack(pady=5)

        self.timer_lbl = tk.Label(
            ctrl_card,
            text="00:00.0",
            font=("Courier", 22, "bold"),
            fg="#64748b",
            bg="#1e293b",
        )
        self.timer_lbl.pack(pady=5)

        # Big Microphone Action Button
        self.mic_btn = tk.Button(
            ctrl_card,
            text="🎙️  Start Recording",
            font=("Helvetica", 14, "bold"),
            bg="#0284c7",
            fg="white",
            activebackground="#0369a1",
            activeforeground="white",
            relief=tk.FLAT,
            padx=25,
            pady=12,
            cursor="hand2",
            command=self.toggle_recording,
        )
        self.mic_btn.pack(pady=10)

        # Volume / Energy level bar
        self.level_bar = ttk.Progressbar(ctrl_card, orient="horizontal", length=350, mode="determinate")
        self.level_bar.pack(pady=5)

        # Device info label
        dev_lbl = tk.Label(
            ctrl_card,
            text=f"Active Input Device: {self.dmic_device}",
            font=("Helvetica", 9),
            fg="#64748b",
            bg="#1e293b",
        )
        dev_lbl.pack(pady=2)

        # Conversation Output Display Frame
        conv_frame = tk.Frame(self.root, bg="#0f172a")
        conv_frame.pack(fill=tk.BOTH, expand=True, padx=25, pady=10)

        # User Speech Box
        u_box = tk.LabelFrame(
            conv_frame,
            text=" You Spoke (Raw STT & Shahmukhi Normalization) ",
            font=("Helvetica", 10, "bold"),
            fg="#38bdf8",
            bg="#1e293b",
            padx=10,
            pady=8,
        )
        u_box.pack(fill=tk.X, pady=5)

        self.user_transcript_lbl = tk.Label(
            u_box,
            text="[Awaiting your voice input...]",
            font=("Arial", 13),
            fg="#94a3b8",
            bg="#1e293b",
            wraplength=550,
            justify=tk.RIGHT,
        )
        self.user_transcript_lbl.pack(fill=tk.X)

        # Robot Response Box
        r_box = tk.LabelFrame(
            conv_frame,
            text=" HARP Spoken Response (Shahmukhi Majhi Punjabi) ",
            font=("Helvetica", 10, "bold"),
            fg="#4ade80",
            bg="#1e293b",
            padx=10,
            pady=8,
        )
        r_box.pack(fill=tk.X, pady=5)

        self.robot_response_lbl = tk.Label(
            r_box,
            text="[HARP response will appear here...]",
            font=("Arial", 13),
            fg="#94a3b8",
            bg="#1e293b",
            wraplength=550,
            justify=tk.RIGHT,
        )
        self.robot_response_lbl.pack(fill=tk.X)

        # Action bar at bottom: Replay Button & Latency stats
        btn_bar = tk.Frame(conv_frame, bg="#0f172a")
        btn_bar.pack(fill=tk.X, pady=8)

        self.replay_btn = tk.Button(
            btn_bar,
            text="🔊 Replay Response Audio",
            font=("Helvetica", 10),
            bg="#334155",
            fg="#e2e8f0",
            relief=tk.FLAT,
            padx=12,
            pady=6,
            state=tk.DISABLED,
            command=self.replay_audio,
        )
        self.replay_btn.pack(side=tk.LEFT)

        self.latency_lbl = tk.Label(
            btn_bar,
            text="",
            font=("Helvetica", 9),
            fg="#94a3b8",
            bg="#0f172a",
        )
        self.latency_lbl.pack(side=tk.RIGHT)

    def toggle_recording(self):
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_and_process()

    def start_recording(self):
        self.is_recording = True
        self.recorded_bytes.clear()
        self.record_start_time = time.time()

        # Update UI
        self.mic_btn.configure(
            text="⏹️  Stop & Talk to HARP",
            bg="#ef4444",
            activebackground="#dc2626",
        )
        self.status_lbl.configure(text="● Recording... Speak in Pakistani Punjabi now!", fg="#f87171")
        self.timer_lbl.configure(fg="#f87171")

        # Launch arecord subprocess capturing 16kHz mono raw PCM
        cmd = [
            "arecord", "-q",
            "-r", "16000",
            "-f", "S16_LE",
            "-c", "1",
            "-t", "raw",
        ]
        if self.dmic_device != "default":
            cmd.extend(["-D", self.dmic_device])

        try:
            self.record_process = subprocess.Popen(
                cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL
            )
        except Exception as e:
            messagebox.showerror("Audio Error", f"Could not start arecord: {e}")
            self.stop_and_process()
            return

        # Start background reader
        self._reader_thread = threading.Thread(target=self._read_audio_worker, daemon=True)
        self._reader_thread.start()

        # Start timer updater
        self._update_timer_loop()

    def _read_audio_worker(self):
        chunk_size = 960  # 30ms @ 16kHz (480 samples * 2 bytes)
        while self.is_recording and self.record_process and self.record_process.stdout:
            try:
                data = self.record_process.stdout.read(chunk_size)
                if not data:
                    break
                self.recorded_bytes.extend(data)

                # Compute RMS for live meter
                num_samples = len(data) // 2
                if num_samples > 0:
                    shorts = struct.unpack(f"<{num_samples}h", data)
                    sum_sq = sum(s * s for s in shorts)
                    rms = math.sqrt(sum_sq / num_samples) / 32767.0
                    meter_pct = min(100.0, rms * 400.0)
                    self.root.after(0, lambda p=meter_pct: self.level_bar.configure(value=p))
            except Exception:
                break

    def _update_timer_loop(self):
        if self.is_recording:
            elapsed = time.time() - self.record_start_time
            mins = int(elapsed // 60)
            secs = elapsed % 60
            self.timer_lbl.configure(text=f"{mins:02d}:{secs:04.1f}")
            self.root.after(100, self._update_timer_loop)

    def stop_and_process(self):
        self.is_recording = False
        if self.record_process:
            try:
                self.record_process.terminate()
                self.record_process.wait(timeout=0.5)
            except Exception:
                pass
            self.record_process = None

        # Reset button & meter
        self.mic_btn.configure(
            text="⏳  Processing...",
            bg="#64748b",
            state=tk.DISABLED,
        )
        self.status_lbl.configure(
            text="Processing speech: STT → Normalizer → KenLM → LLM → TTS...",
            fg="#38bdf8",
        )
        self.level_bar.configure(value=0)

        # Run speech processing in background thread
        threading.Thread(target=self._process_recorded_audio, daemon=True).start()

    def _process_recorded_audio(self):
        if len(self.recorded_bytes) < 3200:  # Less than 100ms
            self.root.after(0, self._handle_empty_recording)
            return

        # Save to WAV file in logs/recordings/
        timestamp = int(time.time() * 1000)
        rec_dir = PROJECT_ROOT / "logs/recordings"
        rec_dir.mkdir(parents=True, exist_ok=True)
        wav_path = str(rec_dir / f"gui_utterance_{timestamp}.wav")

        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(16000)
            wf.writeframes(bytes(self.recorded_bytes))

        # Run pipeline turn
        turn = self.orchestrator.process_utterance(wav_path)
        self.root.after(0, lambda: self._display_turn_result(turn))

    def _handle_empty_recording(self):
        self.status_lbl.configure(text="Recording too short. Click to try again.", fg="#f59e0b")
        self.mic_btn.configure(
            text="🎙️  Start Recording",
            bg="#0284c7",
            state=tk.NORMAL,
        )

    def _display_turn_result(self, turn):
        self.mic_btn.configure(
            text="🎙️  Record Another Turn",
            bg="#0284c7",
            state=tk.NORMAL,
        )
        self.status_lbl.configure(text="Turn complete! Click to speak again.", fg="#4ade80")

        if turn:
            user_text = f"Raw: {turn['raw_stt']}\nNormalized: {turn['normalized_stt']}"
            self.user_transcript_lbl.configure(text=user_text, fg="#f8fafc")

            self.robot_response_lbl.configure(text=turn["llm_response"], fg="#4ade80")

            self.last_tts_audio = turn.get("tts_audio_path")
            if self.last_tts_audio and os.path.exists(self.last_tts_audio):
                self.replay_btn.configure(state=tk.NORMAL)

            lat_text = f"Latency: {turn['total_latency_ms']} ms | STT: {turn['stt_latency_ms']} ms | TTS: {turn['tts_latency_ms']} ms"
            self.latency_lbl.configure(text=lat_text)

    def replay_audio(self):
        if self.last_tts_audio and os.path.exists(self.last_tts_audio):
            self.audio_player.play_wav(self.last_tts_audio, blocking=False)


def main():
    root = tk.Tk()
    app = HARPVoiceRecorderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
