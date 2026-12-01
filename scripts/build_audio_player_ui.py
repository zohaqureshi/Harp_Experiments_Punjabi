#!/usr/bin/env python3
"""Build an interactive Generative UI Audio Player focusing exclusively on Architecture 3 + Google Gemini."""

import base64
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
RESPONSES_DIR = ROOT_DIR / "exported_audios" / "responses"
INPUTS_DIR = ROOT_DIR / "exported_audios"
WORKSPACE_HTML = ROOT_DIR / "punjabi_interactive_dashboard.html"


def to_b64(path: Path) -> str:
    if not path.exists():
        return ""
    data = path.read_bytes()
    return f"data:audio/wav;base64,{base64.b64encode(data).decode('ascii')}"


def generate_html():
    samples_data = [
        {
            "id": "sample1",
            "title": "Sample 1: Wasted Day Statement (سارا دن ضائع کر دتا)",
            "duration": "5.2 s",
            "ground_truth": "میں اج کچھ نہیں کیتا سارے دن وچ، سارا دن ضائع کر دتا میں۔",
            "input_audio": to_b64(INPUTS_DIR / "test_audio_01_saara_din_zaya.wav"),
            "input_file": str(INPUTS_DIR / "test_audio_01_saara_din_zaya.wav"),
            "name": "Architecture 3 + Google Gemini 3.5 Flash",
            "badge": "Rescored IndicConformer STT | Google Gemini 3.5 Flash | Native Majhi TTS",
            "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
            "metrics": "WER: 14.3% | CER: 4.5% | Keywords: 100% ⭐",
            "stt_text": "میں اج کچھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں",
            "stt_audio": to_b64(RESPONSES_DIR / "stt_sample1_arch3_rescored.wav"),
            "stt_file": str(RESPONSES_DIR / "stt_sample1_arch3_rescored.wav"),
            "response_title": "Google Gemini Spoken Majhi Response",
            "response_text": "کوئی گل نہیں جی، کدی کدی بندے نوں ریسٹ دی لوڑ وی ہوندی اے۔ زیادہ فکر نہ کرو، ہن تسیں سکون کرو تے کل توں نویں شروعات کر لینا۔",
            "response_audio": to_b64(RESPONSES_DIR / "gemini_live_wasted_day_response.wav"),
            "response_file": str(RESPONSES_DIR / "gemini_live_wasted_day_response.wav"),
            "response_note": "⭐ Rescored hypothesis corrected 'دنے وچ' to 'دن وچ' with 100% keyword match. Gemini delivered culturally authentic empathetic advice.",
            "robot_action": "HARP_EMPATHETIC_NOD_AND_LEAN",
            "intent": "COMFORT_EMPATHY",
            "affective_state": "EXHAUSTED_DEMORALIZED",
        },
        {
            "id": "sample2",
            "title": "Sample 2: Subjunctive Imperative Outing (رولا پاون چلو)",
            "duration": "3.9 s",
            "ground_truth": "رولا پاون چلو، باہر چلیے رولا پائیے",
            "input_audio": to_b64(INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav"),
            "input_file": str(INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav"),
            "name": "Architecture 3 + Google Gemini 3.5 Flash",
            "badge": "Rescored IndicConformer STT | Google Gemini 3.5 Flash | Native Majhi TTS",
            "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
            "metrics": "Majhi Disambiguation | Recovered 'پاون' | Subjunctive Imperative",
            "stt_text": "چل او یار رولا پاون چلدے آ باہر",
            "stt_audio": to_b64(RESPONSES_DIR / "stt_sample2_arch3_rescored.wav"),
            "stt_file": str(RESPONSES_DIR / "stt_sample2_arch3_rescored.wav"),
            "response_title": "Google Gemini Spoken Majhi Response",
            "response_text": "ہاہا، یار میں تے روبوٹ آں، باہر جا کے رولا پایا تے میری بیٹری مک جانی اے۔ تُسیں جاؤ، میں ایتھے ای تہاڈا انتظار کرنا واں۔",
            "response_audio": to_b64(RESPONSES_DIR / "gemini_live_sample2_outing_response.wav"),
            "response_file": str(RESPONSES_DIR / "gemini_live_sample2_outing_response.wav"),
            "response_note": "⭐ Disambiguator successfully recovered authentic Majhi verb 'پاون'. Gemini responded with humorous, grounded persona acknowledging robot embodiment and battery limits!",
            "robot_action": "HARP_OUTDOOR_ESCORT_PREPARATION",
            "intent": "RECREATION_OUTING",
            "affective_state": "PLAYFUL_SOCIAL",
        },
        {
            "id": "sample3",
            "title": "Sample 3: New Job & Hostel Search (نوکری تے ہوسٹل)",
            "duration": "6.1 s",
            "ground_truth": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
            "input_audio": to_b64(INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav"),
            "input_file": str(INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav"),
            "name": "Architecture 3 + Google Gemini 3.5 Flash",
            "badge": "Rescored IndicConformer STT | Google Gemini 3.5 Flash | Native Majhi TTS",
            "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
            "metrics": "WER: 0.00% | CER: 0.00% | Keywords: 100% ⭐ Flawless",
            "stt_text": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
            "stt_audio": to_b64(RESPONSES_DIR / "stt_sample3_arch3_rescored.wav"),
            "stt_file": str(RESPONSES_DIR / "stt_sample3_arch3_rescored.wav"),
            "response_title": "Google Gemini Spoken Majhi Response",
            "response_text": "مبارکاں جی نوکری ملن تے۔ تسیں کس علاقے وچ ہوسٹل لبھ رہے او تاکہ میں تہاڈی مدد کر سکاں؟",
            "response_audio": to_b64(RESPONSES_DIR / "gemini_live_sample3_hostel_response.wav"),
            "response_file": str(RESPONSES_DIR / "gemini_live_sample3_hostel_response.wav"),
            "response_note": "⭐ FLAWLESS 0% WER: Perfect acoustic capture and feminine continuous verb agreement ('پئی ہاں'). Gemini congratulated user and proactively offered targeted location assistance.",
            "robot_action": "HARP_DISPLAY_INFO_AND_GESTURE",
            "intent": "ASSIST_ACCOMMODATION",
            "affective_state": "HOPEFUL_EXCITED",
        },
    ]

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HARP Punjabi Agent — Architecture 3 + Google Gemini Integration</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;700&family=Inter:wght@400;500;600;700&display=swap');
    :root {{
      --background: #0f172a;
      --foreground: #f8fafc;
      --card: #1e293b;
      --border: #334155;
      --primary: #3b82f6;
      --primary-foreground: #ffffff;
      --muted-foreground: #94a3b8;
    }}
    .nastaliq {{
      font-family: 'Noto Nastaliq Urdu', 'Jameel Noori Nastaleeq', 'Urdu Typesetting', serif;
      direction: rtl;
      line-height: 2.2;
    }}
  </style>
</head>
<body class="bg-[var(--background)] text-[var(--foreground)] p-4 md:p-6 font-sans">
  <div class="max-w-5xl mx-auto space-y-6">

    <!-- Header -->
    <div class="border-b border-[var(--border)] pb-4 flex flex-col md:flex-row md:items-center justify-between gap-4">
      <div>
        <div class="flex items-center gap-2">
          <span class="inline-block w-3 h-3 rounded-full bg-emerald-500 animate-pulse"></span>
          <h1 class="text-xl font-bold tracking-tight">HARP Punjabi Voice Agent — Architecture 3 + Google Gemini Integration</h1>
        </div>
        <p class="text-sm text-[var(--muted-foreground)] mt-1">
          Authentic Human Speech Input → Rescored Conformer STT (Arch 3) → Google Gemini 3.5 Flash Reasoning → Native Majhi Punjabi TTS.
        </p>
      </div>
      <div class="flex items-center gap-2 text-xs text-[var(--muted-foreground)] bg-[var(--card)] px-3 py-1.5 rounded-lg border border-[var(--border)]">
        <span>ASR: Conformer + KenLM</span>
        <span>•</span>
        <span>LLM: Google Gemini 3.5 Flash</span>
        <span>•</span>
        <span>TTS: Native Majhi</span>
      </div>
    </div>

    <!-- Master Audio Controller -->
    <div id="player-banner" class="hidden sticky top-2 z-50 bg-[var(--card)] border border-[var(--primary)]/40 rounded-xl p-3 shadow-xl backdrop-blur-md flex items-center justify-between gap-4">
      <div class="flex items-center gap-3">
        <button id="master-toggle-btn" onclick="togglePlayPause()" class="w-10 h-10 rounded-full bg-[var(--primary)] text-[var(--primary-foreground)] flex items-center justify-center font-bold text-lg hover:opacity-90 transition">
          ▶
        </button>
        <div>
          <div id="current-track-title" class="text-xs font-semibold text-[var(--primary)]">No track playing</div>
          <div id="current-track-subtitle" class="text-xs text-[var(--muted-foreground)] truncate max-w-md">Click any play button below</div>
        </div>
      </div>
      <audio id="global-audio" onended="onAudioEnded()" ontimeupdate="onTimeUpdate()"></audio>
      <div class="flex items-center gap-3">
        <span id="current-time" class="text-xs font-mono text-[var(--muted-foreground)]">0:00</span>
        <button onclick="stopAudio()" class="text-xs px-2.5 py-1 rounded border border-[var(--border)] hover:bg-[var(--background)] text-[var(--muted-foreground)]">
          Stop
        </button>
      </div>
    </div>

    <!-- Tabs -->
    <div class="flex gap-2 border-b border-[var(--border)] pb-2 overflow-x-auto">
      <button onclick="switchTab('sample1')" id="tab-btn-sample1" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] transition whitespace-nowrap cursor-pointer">
        Sample 1: Wasted Day (سارا دن ضائع)
      </button>
      <button onclick="switchTab('sample2')" id="tab-btn-sample2" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] border border-[var(--border)] transition whitespace-nowrap cursor-pointer">
        Sample 2: Outing Command (رولا پاون چلو)
      </button>
      <button onclick="switchTab('sample3')" id="tab-btn-sample3" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] border border-[var(--border)] transition whitespace-nowrap cursor-pointer">
        Sample 3: Job & Hostel Search (نوکری تے ہوسٹل)
      </button>
      <button onclick="switchTab('live')" id="tab-btn-live" class="tab-btn px-4 py-2 text-xs font-semibold rounded-lg bg-[var(--card)] text-emerald-400 hover:text-[var(--foreground)] border border-emerald-500/40 transition whitespace-nowrap inline-flex items-center gap-1.5 cursor-pointer">
        <span class="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
        Live Audio Intake (مائیک / اپلوڈ)
      </button>
    </div>
"""

    for s_idx, sample in enumerate(samples_data):
        hidden_class = "" if s_idx == 0 else "hidden"
        html_content += f"""
    <!-- Sample Container: {sample['id']} -->
    <div id="tab-content-{sample['id']}" class="sample-content space-y-6 {hidden_class}">

      <!-- Input Audio Card -->
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-5 shadow-sm space-y-3">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div>
            <span class="text-xs font-semibold uppercase tracking-wider text-[var(--primary)]">Authentic Human Recording ({sample['duration']})</span>
            <h2 class="text-base font-bold mt-0.5">{sample['title']}</h2>
          </div>
          <button onclick="playTrack('{sample['input_audio']}', 'Human Speaker Input', '{sample['ground_truth']}')" class="inline-flex items-center gap-2 bg-[var(--primary)]/10 text-[var(--primary)] hover:bg-[var(--primary)]/20 border border-[var(--primary)]/30 text-xs font-semibold px-4 py-2 rounded-lg transition self-start sm:self-auto cursor-pointer">
            <span>▶</span> Listen to User's Spoken Input
          </button>
        </div>
        <div class="bg-[var(--background)] p-3 rounded-lg border border-[var(--border)]/60">
          <div class="text-xs text-[var(--muted-foreground)] mb-1">Ground Truth Transcription:</div>
          <div class="nastaliq text-lg text-[var(--foreground)]">{sample['ground_truth']}</div>
        </div>
      </div>

      <!-- Architecture 3 + Google Gemini Integrated Showcase Card -->
      <div class="bg-[var(--card)] border-2 border-emerald-500/40 rounded-2xl p-6 shadow-md space-y-5">
        
        <!-- Pipeline Header -->
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[var(--border)] pb-3">
          <div>
            <div class="flex items-center gap-2">
              <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/20 text-emerald-400 border border-emerald-500/30">
                ACTIVE PIPELINE
              </span>
              <h3 class="text-sm font-bold text-[var(--foreground)]">{sample['name']}</h3>
            </div>
            <div class="text-xs text-[var(--muted-foreground)] mt-1">{sample['badge']}</div>
          </div>
          <div class="inline-block text-xs px-3 py-1 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 font-semibold self-start sm:self-auto">
            {sample['metrics']}
          </div>
        </div>

        <!-- 2-Column Core: STT vs Gemini Response -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-5">

          <!-- Column 1: What the Robot Heard (Architecture 3 STT) -->
          <div class="space-y-2 flex flex-col justify-between bg-[var(--background)] p-4 rounded-xl border border-[var(--border)]">
            <div>
              <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-bold uppercase tracking-wider text-[var(--muted-foreground)] flex items-center gap-1.5">
                  <span>🎧</span> Architecture 3 Acoustic STT
                </span>
                <button onclick="playTrack('{sample['stt_audio']}', 'Architecture 3 STT (Acoustic)', '{sample['stt_text']}')" class="text-xs text-[var(--primary)] hover:underline flex items-center gap-1 font-semibold cursor-pointer">
                  ▶ Hear STT
                </button>
              </div>
              <div class="nastaliq text-lg text-[var(--foreground)] p-2 bg-[var(--card)]/60 rounded border border-[var(--border)]/50 min-h-[80px]">
                {sample['stt_text']}
              </div>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]/60">
              ✓ Conformer CTC/RNN-T + Deterministic ScriptAdapter + KenLM Rescoring.
            </div>
          </div>

          <!-- Column 2: Google Gemini Spoken Majhi Reasoning -->
          <div class="space-y-2 flex flex-col justify-between bg-[var(--background)] p-4 rounded-xl border border-emerald-500/30">
            <div>
              <div class="flex items-center justify-between mb-2">
                <span class="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
                  <span>✨</span> Google Gemini 3.5 Flash Reasoning
                </span>
                <button onclick="playTrack('{sample['response_audio']}', 'Google Gemini Majhi Response', '{sample['response_text']}')" class="text-xs bg-emerald-600 hover:bg-emerald-500 text-white px-3 py-1 rounded-lg flex items-center gap-1.5 font-bold shadow transition cursor-pointer">
                  ▶ Hear Spoken Response
                </button>
              </div>
              <div class="nastaliq text-lg text-emerald-300 font-semibold p-2 bg-[var(--card)]/60 rounded border border-emerald-500/20 min-h-[80px]">
                {sample['response_text']}
              </div>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]/60 flex items-center justify-between">
              <span>Voice: Native Punjabi Neural TTS</span>
              <span class="text-emerald-400 font-mono">lang='pa'</span>
            </div>
          </div>

        </div>

        <!-- Embodied Robotic Grounding Strip -->
        <div class="bg-[var(--background)]/80 rounded-xl p-3.5 border border-[var(--border)] flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
          <div class="flex items-center gap-2">
            <span class="font-bold text-[var(--foreground)]">🤖 Embodied Robotic Grounding:</span>
            <code class="px-2 py-0.5 rounded bg-[var(--card)] text-sky-400 border border-sky-500/30 font-mono">{sample['robot_action']}</code>
          </div>
          <div class="flex items-center gap-3 text-[var(--muted-foreground)]">
            <span>Intent: <strong class="text-[var(--foreground)]">{sample['intent']}</strong></span>
            <span>•</span>
            <span>Affect: <strong class="text-[var(--foreground)]">{sample['affective_state']}</strong></span>
          </div>
        </div>

        <!-- Scientific Analysis Note -->
        <div class="text-xs text-[var(--muted-foreground)] bg-emerald-500/5 p-3 rounded-xl border border-emerald-500/15">
          {sample['response_note']}
        </div>

      </div>

    </div>
"""

    html_content += """
    <!-- Live Audio Intake Container -->
    <div id="tab-content-live" class="sample-content space-y-6 hidden">

      <!-- Backend Status Banner -->
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="space-y-1">
          <div class="flex items-center gap-2">
            <span id="live-status-dot" class="w-2.5 h-2.5 rounded-full bg-amber-400"></span>
            <h2 class="text-sm font-bold text-[var(--foreground)]">Live Punjabi Voice Intake — Arch 3 + Gemini 3.5 Flash + Method 1 TTS</h2>
          </div>
          <p id="live-status-text" class="text-xs text-[var(--muted-foreground)]">
            Checking local HARP backend connection (<code class="font-mono">/api/health</code>)...
          </p>
        </div>
        <button onclick="checkLiveHealth()" class="text-xs px-3 py-1.5 rounded-lg border border-[var(--border)] bg-[var(--background)] hover:border-[var(--primary)] text-[var(--foreground)] transition cursor-pointer self-start sm:self-auto">
          Re-check Server
        </button>
      </div>

      <!-- Offline Static Instructions (hidden when connected) -->
      <div id="live-offline-help" class="hidden bg-amber-500/10 border border-amber-500/30 rounded-xl p-4 text-xs space-y-2">
        <div class="font-bold text-amber-300">Live Backend Server Not Detected</div>
        <p class="text-[var(--muted-foreground)]">
          To record microphone audio or upload audio files for live inference, start the dashboard HTTP server and open <code class="text-amber-300 font-mono">http://localhost:8080/#live</code>:
        </p>
        <div class="bg-[var(--background)] p-2.5 rounded font-mono text-emerald-400 border border-[var(--border)]">
          python3 scripts/serve_dashboard.py
        </div>
      </div>

      <!-- Intake Mode Card -->
      <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-5 shadow-sm space-y-5">
        <div class="flex flex-wrap items-center justify-between gap-3 border-b border-[var(--border)] pb-3">
          <div>
            <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Real-Time Speech Input</span>
            <h3 class="text-base font-bold mt-0.5">Speak into Microphone or Upload Any Punjabi Audio</h3>
          </div>
          <div class="inline-flex rounded-lg border border-[var(--border)] bg-[var(--background)] p-1 text-xs">
            <button id="mode-btn-mic" onclick="switchIntakeMode('mic')" class="px-3 py-1.5 rounded-md font-semibold bg-[var(--primary)] text-[var(--primary-foreground)] transition cursor-pointer">
              🎙️ Microphone
            </button>
            <button id="mode-btn-upload" onclick="switchIntakeMode('upload')" class="px-3 py-1.5 rounded-md font-medium text-[var(--muted-foreground)] hover:text-[var(--foreground)] transition cursor-pointer">
              📁 Upload Audio
            </button>
          </div>
        </div>

        <!-- Mode 1: Live Microphone -->
        <div id="intake-panel-mic" class="space-y-4">
          <div class="bg-[var(--background)] border border-[var(--border)] rounded-xl p-6 flex flex-col items-center justify-center text-center space-y-4">
            <div class="flex items-center gap-3">
              <span id="mic-pulse-ring" class="hidden w-3.5 h-3.5 rounded-full bg-rose-500 animate-ping"></span>
              <span id="mic-timer" class="text-2xl font-mono font-bold tracking-wider text-[var(--foreground)]">00:00</span>
            </div>
            <p id="mic-helper-text" class="text-xs text-[var(--muted-foreground)] max-w-md">
              Click <strong>Start Recording</strong>, speak naturally in Punjabi (Majhi), then click <strong>Stop Recording</strong> to preview and send to HARP.
            </p>
            <div class="flex flex-wrap items-center justify-center gap-3">
              <button id="btn-start-rec" onclick="startLiveRecording()" class="px-5 py-2.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold shadow transition cursor-pointer flex items-center gap-2">
                <span>●</span> Start Recording
              </button>
              <button id="btn-stop-rec" onclick="stopLiveRecording()" disabled class="px-5 py-2.5 rounded-lg bg-slate-700 text-slate-300 text-xs font-bold transition disabled:opacity-40 cursor-not-allowed flex items-center gap-2">
                <span>■</span> Stop Recording
              </button>
            </div>
          </div>

          <div id="mic-preview-box" class="hidden bg-[var(--background)]/70 border border-[var(--border)] rounded-xl p-4 space-y-3">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
              <span class="font-semibold text-emerald-400">Recorded Input Ready (<span id="mic-blob-meta"></span>)</span>
              <button onclick="submitLiveBlob(recordedBlob, 'mic_recording.webm')" class="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold shadow transition cursor-pointer">
                ⚡ Send to HARP (Arch 3 → Gemini → Method 1 TTS)
              </button>
            </div>
            <audio id="mic-preview-audio" controls class="w-full h-9"></audio>
          </div>
        </div>

        <!-- Mode 2: File Upload / Drag & Drop -->
        <div id="intake-panel-upload" class="hidden space-y-4">
          <label id="drop-zone" for="live-file-input" class="block bg-[var(--background)] border-2 border-dashed border-[var(--border)] hover:border-[var(--primary)] rounded-xl p-8 text-center transition cursor-pointer space-y-2">
            <div class="text-2xl">📂</div>
            <div class="text-sm font-semibold text-[var(--foreground)]">Drop a Punjabi audio file here, or click to browse</div>
            <div class="text-xs text-[var(--muted-foreground)]">Supports WAV, MP3, M4A, OGG, WebM, FLAC (automatically transcoded to 16 kHz mono PCM)</div>
            <input id="live-file-input" type="file" accept=".wav,.mp3,.m4a,.ogg,.webm,.flac,.aac,audio/*" class="hidden" onchange="handleLiveFileSelect(event)" />
          </label>

          <div id="upload-preview-box" class="hidden bg-[var(--background)]/70 border border-[var(--border)] rounded-xl p-4 space-y-3">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs">
              <span class="font-semibold text-sky-400">Selected File: <span id="upload-file-meta"></span></span>
              <button onclick="submitLiveBlob(selectedUploadFile, selectedUploadFile ? selectedUploadFile.name : 'upload.wav')" class="px-4 py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold shadow transition cursor-pointer">
                ⚡ Transcribe &amp; Talk to HARP
              </button>
            </div>
            <audio id="upload-preview-audio" controls class="w-full h-9"></audio>
          </div>
        </div>

        <!-- Processing Banner -->
        <div id="live-processing-banner" class="hidden bg-sky-500/10 border border-sky-500/30 rounded-xl p-4 flex items-center gap-3 text-xs text-sky-300">
          <span class="inline-block w-4 h-4 border-2 border-sky-400 border-t-transparent rounded-full animate-spin"></span>
          <span>Running Architecture 3 Conformer STT → Google Gemini 3.5 Flash → Method 1 Punjabi TTS (<code class="font-mono">lang='pa'</code>)...</span>
        </div>

        <!-- Error Banner -->
        <div id="live-error-banner" class="hidden bg-rose-500/10 border border-rose-500/30 rounded-xl p-4 text-xs text-rose-300 font-medium"></div>
      </div>

      <!-- Live Pipeline Result Card -->
      <div id="live-result-card" class="hidden bg-[var(--card)] border border-emerald-500/40 rounded-xl p-5 shadow-md space-y-4">
        <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[var(--border)] pb-3">
          <div>
            <span class="text-xs font-semibold uppercase tracking-wider text-emerald-400">Live End-to-End Pipeline Output</span>
            <h3 class="text-base font-bold mt-0.5">HARP Active Response</h3>
          </div>
          <div class="flex items-center gap-2 text-[11px] font-mono text-[var(--muted-foreground)]">
            <span id="live-total-latency" class="px-2.5 py-1 rounded bg-[var(--background)] border border-[var(--border)] text-emerald-400"></span>
          </div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <!-- Stage 1: Arch 3 STT -->
          <div class="bg-[var(--background)] rounded-xl p-4 border border-[var(--border)] space-y-2.5 flex flex-col justify-between">
            <div class="space-y-2">
              <div class="flex items-center justify-between">
                <span class="text-xs font-bold text-amber-400 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-amber-400"></span>
                  Stage 1: Architecture 3 Conformer STT
                </span>
                <span id="live-stt-latency" class="text-[11px] font-mono text-[var(--muted-foreground)]"></span>
              </div>
              <div id="live-stt-normalized" class="nastaliq text-lg text-[var(--foreground)] p-2.5 bg-[var(--card)]/60 rounded border border-[var(--border)]/50 min-h-[80px]"></div>
              <div class="text-[11px] text-[var(--muted-foreground)]">
                Raw Conformer: <span id="live-stt-raw" class="nastaliq text-xs text-[var(--foreground)]"></span>
              </div>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]/60 flex items-center justify-between">
              <span>Acoustic: IndicConformer CTC</span>
              <span class="text-amber-400 font-mono">KenLM Rescored</span>
            </div>
          </div>

          <!-- Stage 2 & 3: Gemini + Method 1 TTS -->
          <div class="bg-[var(--background)] rounded-xl p-4 border border-emerald-500/40 space-y-2.5 flex flex-col justify-between">
            <div class="space-y-2">
              <div class="flex items-center justify-between gap-2">
                <span class="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
                  <span class="w-2 h-2 rounded-full bg-emerald-400"></span>
                  Stage 2 &amp; 3: Gemini + Method 1 TTS
                </span>
                <button id="live-play-response-btn" onclick="playLiveResponse()" class="text-xs bg-emerald-600 hover:bg-emerald-500 text-white px-3 py-1 rounded-lg flex items-center gap-1.5 font-bold shadow transition cursor-pointer">
                  ▶ Hear Spoken Response
                </button>
              </div>
              <div id="live-llm-response" class="nastaliq text-lg text-emerald-300 font-semibold p-2.5 bg-[var(--card)]/60 rounded border border-emerald-500/20 min-h-[80px]"></div>
              <div class="text-[11px] text-[var(--muted-foreground)]">
                Gurmukhi (Method 1 TTS): <span id="live-gurmukhi-text" class="text-emerald-200 font-medium"></span>
              </div>
              <audio id="live-response-audio" controls class="w-full h-9 pt-1"></audio>
            </div>
            <div class="text-[11px] text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]/60 flex items-center justify-between gap-2">
              <span id="live-tts-latency">TTS: GTTSNativePunjabiEngine</span>
              <div class="flex items-center gap-2">
                <a id="live-download-link" href="#" download="harp_punjabi_response.wav" class="text-sky-400 hover:underline font-mono">Download WAV</a>
                <span class="text-emerald-400 font-mono">lang='pa'</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Live Embodied Robotic Grounding Strip -->
        <div class="bg-[var(--background)]/80 rounded-xl p-3.5 border border-[var(--border)] flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
          <div class="flex items-center gap-2">
            <span class="font-bold text-[var(--foreground)]">🤖 Embodied Robotic Grounding:</span>
            <code id="live-robot-action" class="px-2 py-0.5 rounded bg-[var(--card)] text-sky-400 border border-sky-500/30 font-mono"></code>
          </div>
          <div class="flex items-center gap-3 text-[var(--muted-foreground)]">
            <span>Intent: <strong id="live-intent" class="text-[var(--foreground)]"></strong></span>
            <span>•</span>
            <span>Affect: <strong id="live-affect" class="text-[var(--foreground)]"></strong></span>
          </div>
        </div>
      </div>

    </div>

    <!-- Direct Terminal Audio Playback Section -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 text-xs space-y-2">
      <div class="font-bold text-[var(--foreground)] flex items-center gap-2">
        <span>🔊</span> Direct Hardware Speaker Playback &amp; Live Server
      </div>
      <p class="text-[var(--muted-foreground)]">
        Synthesized WAV responses live in <code class="bg-[var(--background)] px-1 py-0.5 rounded border border-[var(--border)] text-[var(--primary)]">exported_audios/responses/</code> and <code class="bg-[var(--background)] px-1 py-0.5 rounded border border-[var(--border)] text-[var(--primary)]">logs/tts/</code>. Launch the live server for browser microphone &amp; upload intake:
      </p>
      <div class="bg-[var(--background)] p-3 rounded font-mono text-[11px] text-[var(--foreground)] overflow-x-auto space-y-1">
        <div># Launch Live Interactive Dashboard (http://localhost:8080):</div>
        <div class="text-sky-400">python3 scripts/serve_dashboard.py</div>
        <div class="mt-2"># Sample 1 (Wasted Day): Live Gemini Response:</div>
        <div class="text-emerald-400">aplay exported_audios/responses/gemini_live_wasted_day_response.wav</div>
        <div class="mt-2"># Sample 2 (Outing): Live Gemini Response:</div>
        <div class="text-emerald-400">aplay exported_audios/responses/gemini_live_sample2_outing_response.wav</div>
        <div class="mt-2"># Sample 3 (Hostel Search): Live Gemini Response:</div>
        <div class="text-emerald-400">aplay exported_audios/responses/gemini_live_sample3_hostel_response.wav</div>
      </div>
    </div>

  </div>

  <script>
    const audio = document.getElementById('global-audio');
    const banner = document.getElementById('player-banner');
    const trackTitle = document.getElementById('current-track-title');
    const trackSubtitle = document.getElementById('current-track-subtitle');
    const toggleBtn = document.getElementById('master-toggle-btn');
    const currentTimeEl = document.getElementById('current-time');

    function playTrack(audioSrc, title, subtitle) {
      if (!audioSrc) {
        alert("Audio data is missing for this selection.");
        return;
      }
      audio.src = audioSrc;
      trackTitle.textContent = title;
      trackSubtitle.textContent = subtitle;
      banner.classList.remove('hidden');
      audio.play().then(() => {
        toggleBtn.textContent = '⏸';
      }).catch(err => {
        console.warn("Audio autoplay blocked:", err);
      });
    }

    function togglePlayPause() {
      if (audio.paused) {
        audio.play();
        toggleBtn.textContent = '⏸';
      } else {
        audio.pause();
        toggleBtn.textContent = '▶';
      }
    }

    function stopAudio() {
      audio.pause();
      audio.currentTime = 0;
      toggleBtn.textContent = '▶';
      banner.classList.add('hidden');
    }

    function onAudioEnded() {
      toggleBtn.textContent = '▶';
    }

    function onTimeUpdate() {
      if (!audio.duration) return;
      const cur = Math.floor(audio.currentTime);
      const min = Math.floor(cur / 60);
      const sec = cur % 60;
      currentTimeEl.textContent = `${min}:${sec < 10 ? '0' : ''}${sec}`;
    }

    function switchTab(sampleId) {
      document.querySelectorAll('.sample-content').forEach(el => el.classList.add('hidden'));
      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        btn.classList.add('bg-[var(--card)]', 'text-[var(--muted-foreground)]');
      });

      const target = document.getElementById('tab-content-' + sampleId);
      if (target) target.classList.remove('hidden');

      const activeBtn = document.getElementById('tab-btn-' + sampleId);
      if (activeBtn) {
        activeBtn.classList.add('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        activeBtn.classList.remove('bg-[var(--card)]', 'text-[var(--muted-foreground)]');
      }

      if (sampleId === 'live') {
        checkLiveHealth();
      }
    }

    // ---- Live Audio Intake Controller ----
    let mediaRecorder = null;
    let recordedChunks = [];
    let recordedBlob = null;
    let selectedUploadFile = null;
    let micTimerInterval = null;
    let micSeconds = 0;
    let latestLiveAudioSrc = "";
    let latestLiveSubtitle = "";
    let resolvedApiBase = "";

    function _parseJsonSafe(rawText) {
      try {
        return JSON.parse(rawText);
      } catch (e) {
        return null;
      }
    }

    async function resolveApiBase() {
      const origin = window.location.protocol === 'file:' ? '' : window.location.origin;
      const candidates = [];
      if (origin) candidates.push('');
      [8080, 8085, 8090, 8091, 8092, 8095, 8888].forEach(port => {
        ['localhost', '127.0.0.1'].forEach(host => {
          const u = `http://${host}:${port}`;
          if (u !== origin && !candidates.includes(u)) candidates.push(u);
        });
      });

      for (const base of candidates) {
        try {
          const resp = await fetch(`${base}/api/health`, { cache: 'no-store' });
          const rawText = await resp.text();
          const data = _parseJsonSafe(rawText);
          if (resp.ok && data && data.status === 'ok') {
            resolvedApiBase = base;
            return { base, data };
          }
        } catch (err) {
          // Try next candidate port
        }
      }
      resolvedApiBase = "";
      return null;
    }

    function switchIntakeMode(mode) {
      const micPanel = document.getElementById('intake-panel-mic');
      const uploadPanel = document.getElementById('intake-panel-upload');
      const micBtn = document.getElementById('mode-btn-mic');
      const uploadBtn = document.getElementById('mode-btn-upload');

      if (mode === 'mic') {
        micPanel.classList.remove('hidden');
        uploadPanel.classList.add('hidden');
        micBtn.classList.add('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        micBtn.classList.remove('text-[var(--muted-foreground)]');
        uploadBtn.classList.remove('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        uploadBtn.classList.add('text-[var(--muted-foreground)]');
      } else {
        uploadPanel.classList.remove('hidden');
        micPanel.classList.add('hidden');
        uploadBtn.classList.add('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        uploadBtn.classList.remove('text-[var(--muted-foreground)]');
        micBtn.classList.remove('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        micBtn.classList.add('text-[var(--muted-foreground)]');
      }
    }

    async function checkLiveHealth() {
      const dot = document.getElementById('live-status-dot');
      const text = document.getElementById('live-status-text');
      const offlineHelp = document.getElementById('live-offline-help');

      const found = await resolveApiBase();
      if (found) {
        const data = found.data;
        const targetLabel = found.base ? ` via ${found.base}` : '';
        dot.className = 'w-2.5 h-2.5 rounded-full bg-emerald-400 animate-pulse';
        text.textContent = `Connected${targetLabel}: ${data.stt} • ${data.llm} • ${data.tts}${data.pipeline_loaded ? ' (Model warm)' : ' (Lazy-loads on first audio)'}`;
        offlineHelp.classList.add('hidden');
        return found;
      }

      dot.className = 'w-2.5 h-2.5 rounded-full bg-amber-400';
      if (window.location.protocol === 'file:') {
        text.textContent = 'Opened via file:// and no local server found on :8080/:8085. Start serve_dashboard.py first.';
      } else {
        text.textContent = `No /api/health JSON backend detected on ${window.location.origin} (old or static server?). Restart python3 scripts/serve_dashboard.py.`;
      }
      offlineHelp.classList.remove('hidden');
      return null;
    }

    function showLiveError(msg) {
      const el = document.getElementById('live-error-banner');
      if (!msg) {
        el.classList.add('hidden');
        el.textContent = '';
      } else {
        el.textContent = msg;
        el.classList.remove('hidden');
      }
    }

    async function startLiveRecording() {
      showLiveError('');
      if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
        showLiveError('Microphone API is unavailable in this browser context. Open http://localhost:8080 in Chrome/Firefox or use Upload Audio.');
        return;
      }
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        recordedChunks = [];
        recordedBlob = null;

        const mimeType = MediaRecorder.isTypeSupported('audio/webm;codecs=opus')
          ? 'audio/webm;codecs=opus'
          : (MediaRecorder.isTypeSupported('audio/webm') ? 'audio/webm' : '');
        mediaRecorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);

        mediaRecorder.ondataavailable = (ev) => {
          if (ev.data && ev.data.size > 0) recordedChunks.push(ev.data);
        };

        mediaRecorder.onstop = () => {
          stream.getTracks().forEach(t => t.stop());
          clearInterval(micTimerInterval);
          document.getElementById('mic-pulse-ring').classList.add('hidden');
          document.getElementById('btn-start-rec').disabled = false;
          const stopBtn = document.getElementById('btn-stop-rec');
          stopBtn.disabled = true;
          stopBtn.className = 'px-5 py-2.5 rounded-lg bg-slate-700 text-slate-300 text-xs font-bold transition disabled:opacity-40 cursor-not-allowed flex items-center gap-2';

          recordedBlob = new Blob(recordedChunks, { type: mediaRecorder.mimeType || 'audio/webm' });
          const previewUrl = URL.createObjectURL(recordedBlob);
          document.getElementById('mic-preview-audio').src = previewUrl;
          document.getElementById('mic-blob-meta').textContent = `${(recordedBlob.size / 1024).toFixed(1)} KB • ${micSeconds}s`;
          document.getElementById('mic-preview-box').classList.remove('hidden');
        };

        mediaRecorder.start(200);
        micSeconds = 0;
        document.getElementById('mic-timer').textContent = '00:00';
        micTimerInterval = setInterval(() => {
          micSeconds += 1;
          const m = String(Math.floor(micSeconds / 60)).padStart(2, '0');
          const s = String(micSeconds % 60).padStart(2, '0');
          document.getElementById('mic-timer').textContent = `${m}:${s}`;
        }, 1000);

        document.getElementById('mic-pulse-ring').classList.remove('hidden');
        document.getElementById('btn-start-rec').disabled = true;
        const stopBtn = document.getElementById('btn-stop-rec');
        stopBtn.disabled = false;
        stopBtn.className = 'px-5 py-2.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 text-xs font-bold shadow transition cursor-pointer flex items-center gap-2';
      } catch (err) {
        showLiveError('Microphone access denied or unavailable: ' + err.message);
      }
    }

    function stopLiveRecording() {
      if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
      }
    }

    function setUploadedFile(file) {
      if (!file) return;
      selectedUploadFile = file;
      const previewUrl = URL.createObjectURL(file);
      document.getElementById('upload-preview-audio').src = previewUrl;
      document.getElementById('upload-file-meta').textContent = `${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
      document.getElementById('upload-preview-box').classList.remove('hidden');
      showLiveError('');
    }

    function handleLiveFileSelect(event) {
      const file = event.target.files && event.target.files[0];
      setUploadedFile(file);
    }

    async function submitLiveBlob(blob, filename) {
      if (!blob) {
        showLiveError('Please record microphone audio or select an audio file first.');
        return;
      }

      showLiveError('');
      const procBanner = document.getElementById('live-processing-banner');
      procBanner.classList.remove('hidden');

      try {
        const healthCheck = await checkLiveHealth();
        if (!healthCheck) {
          throw new Error('No updated HARP backend is reachable. Stop any old server on port 8080 and run: python3 /home/faiza/Punjabi_HARP/scripts/serve_dashboard.py');
        }

        const resp = await fetch(`${resolvedApiBase}/api/process_audio`, {
          method: 'POST',
          headers: { 'X-Filename': encodeURIComponent(filename || 'live_audio.webm') },
          body: blob,
        });
        const rawText = await resp.text();
        const data = _parseJsonSafe(rawText);
        if (!data) {
          const preview = rawText.trim().slice(0, 140).replace(/\s+/g, ' ');
          throw new Error(`HTTP ${resp.status} non-JSON response (${preview || 'empty'}). Make sure the latest serve_dashboard.py is running.`);
        }
        if (!resp.ok || data.status === 'error') {
          throw new Error(data.error || `Server returned HTTP ${resp.status}`);
        }

        document.getElementById('live-stt-normalized').textContent = data.normalized_stt || data.raw_stt || '(No speech detected)';
        document.getElementById('live-stt-raw').textContent = data.raw_stt || '—';
        document.getElementById('live-stt-latency').textContent = `STT: ${data.stt_latency_ms} ms`;

        document.getElementById('live-llm-response').textContent = data.llm_response || '—';
        document.getElementById('live-gurmukhi-text').textContent = data.gurmukhi_tts || '—';
        document.getElementById('live-tts-latency').textContent = `LLM: ${data.llm_latency_ms} ms • TTS: ${data.tts_latency_ms} ms`;
        document.getElementById('live-total-latency').textContent = `Total: ${data.total_latency_ms} ms`;

        document.getElementById('live-robot-action').textContent = data.robot_action || 'respond_verbally';
        document.getElementById('live-intent').textContent = data.intent || 'general_conversation';
        document.getElementById('live-affect').textContent = data.affective_state || 'neutral';

        const absAudioUrl = data.audio_url ? `${resolvedApiBase}${data.audio_url}` : '';
        latestLiveAudioSrc = data.audio_b64
          ? `data:audio/wav;base64,${data.audio_b64}`
          : absAudioUrl;
        latestLiveSubtitle = data.llm_response || 'HARP Spoken Response';

        const respAudio = document.getElementById('live-response-audio');
        const dlLink = document.getElementById('live-download-link');
        if (latestLiveAudioSrc) {
          respAudio.src = latestLiveAudioSrc;
          dlLink.href = latestLiveAudioSrc;
          dlLink.classList.remove('hidden');
        } else {
          dlLink.classList.add('hidden');
        }

        document.getElementById('live-result-card').classList.remove('hidden');
        if (latestLiveAudioSrc) {
          playTrack(latestLiveAudioSrc, 'HARP Live Punjabi Response (Method 1 TTS)', latestLiveSubtitle);
        }
      } catch (err) {
        showLiveError('Processing failed: ' + err.message);
      } finally {
        procBanner.classList.add('hidden');
      }
    }

    function playLiveResponse() {
      playTrack(latestLiveAudioSrc, 'HARP Live Punjabi Response (Method 1 TTS)', latestLiveSubtitle);
    }

    document.addEventListener('DOMContentLoaded', () => {
      const dropZone = document.getElementById('drop-zone');
      if (dropZone) {
        dropZone.addEventListener('dragover', (e) => {
          e.preventDefault();
          dropZone.classList.add('border-[var(--primary)]');
        });
        dropZone.addEventListener('dragleave', () => {
          dropZone.classList.remove('border-[var(--primary)]');
        });
        dropZone.addEventListener('drop', (e) => {
          e.preventDefault();
          dropZone.classList.remove('border-[var(--primary)]');
          if (e.dataTransfer.files && e.dataTransfer.files[0]) {
            setUploadedFile(e.dataTransfer.files[0]);
          }
        });
      }
      if (window.location.hash === '#live') {
        switchTab('live');
      }
    });
  </script>
</body>
</html>
"""

    WORKSPACE_HTML.write_text(html_content, encoding="utf-8")
    print(f"Successfully generated Workspace Dashboard at: {WORKSPACE_HTML}")
    print(f"File size: {WORKSPACE_HTML.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    generate_html()
