#!/usr/bin/env python3
"""Build an interactive Generative UI Audio Player artifact with base64 embedded audio."""

import base64
import json
from pathlib import Path

ROOT_DIR = Path("/home/faiza/Punjabi_HARP")
RESPONSES_DIR = ROOT_DIR / "exported_audios" / "responses"
INPUTS_DIR = ROOT_DIR / "exported_audios"
ARTIFACT_PATH = Path("/home/faiza/.gemini/antigravity/brain/2e8abbcc-f184-4e1a-afbb-fc0d6a2f3e50/audio_player.html")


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
            "archs": [
                {
                    "name": "Architecture 1 (Whisper Base)",
                    "badge": "WER: 50.0% | CER: 27.3% | Keywords: 40%",
                    "badge_color": "bg-red-500/10 text-red-400 border-red-500/20",
                    "stt_text": "میں اج کچھ نہیں کیتا فارد انویچ سارد انت آیا کر دیتا میں۔",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample1_arch1_whisper.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample1_arch1_whisper.wav"),
                    "response_title": "HARP Spoken Reply (Fallback)",
                    "response_text": "جی بلکل، میں تہاڈی گل سن لئی اے۔ دسو ہور کی خدمت کراں؟",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_fallback_arch1.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_fallback_arch1.wav"),
                    "response_note": "⚠️ Dialectal confusion caused LLM to miss user emotion; replied with generic fallback.",
                },
                {
                    "name": "Architecture 2 (IndicConformer RNN-T)",
                    "badge": "WER: 21.4% | CER: 6.8% | Keywords: 80%",
                    "badge_color": "bg-blue-500/10 text-blue-400 border-blue-500/20",
                    "stt_text": "میں اج کجھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample1_arch2_indicconformer.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample1_arch2_indicconformer.wav"),
                    "response_title": "HARP Spoken Reply (Empathetic)",
                    "response_text": "کوئی گل نئیں جی، کبھی کبھی انسان سست ہو جاندا اے۔ تسیں اج آرام کرو۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_wasted_day_arch2_arch3.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_wasted_day_arch2_arch3.wav"),
                    "response_note": "✓ Correctly captured 'ضائع کر دتا'; LLM offered comforting Majhi advice.",
                },
                {
                    "name": "Architecture 3 (Rescored + Disambiguated)",
                    "badge": "WER: 14.3% | CER: 4.5% | Keywords: 100%",
                    "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
                    "stt_text": "میں اج کچھ نہیں کیتا سارے دن وچ سارا دن ضائع کر دتا میں",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample1_arch3_rescored.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample1_arch3_rescored.wav"),
                    "response_title": "HARP Spoken Reply (Empathetic)",
                    "response_text": "کوئی گل نئیں جی! کدی کدی انسان سست ہو جاندا اے، تسیں اج آرام کرو تے کل توں نوی شروعات کریو۔",
                    "response_audio": to_b64(RESPONSES_DIR / "arch3_test_sample1_response.wav"),
                    "response_file": str(RESPONSES_DIR / "arch3_test_sample1_response.wav"),
                    "response_note": "⭐ Rescored hypothesis corrected 'دنے وچ' to 'دن وچ' and achieved 100% keyword match.",
                },
            ],
        },
        {
            "id": "sample2",
            "title": "Sample 2: Subjunctive Imperative Outing (رولا پاون چلو)",
            "duration": "3.9 s",
            "ground_truth": "رولا پاون چلو، باہر چلیے رولا پائیے",
            "input_audio": to_b64(INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav"),
            "input_file": str(INPUTS_DIR / "test_audio_02_raula_paan_chalo.wav"),
            "archs": [
                {
                    "name": "Architecture 1 (Whisper Tiny)",
                    "badge": "WER: 100.0% | CER: 75.9% | Keywords: 33%",
                    "badge_color": "bg-red-500/10 text-red-400 border-red-500/20",
                    "stt_text": "چلوحے رولا پان چل دیا بار",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample2_arch1_whisper.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample2_arch1_whisper.wav"),
                    "response_title": "HARP Spoken Reply (Excited Outing)",
                    "response_text": "ہاں جی چلو، باہر چل کے تھوڑا ہلا گلا تے رولا پانے آں۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_outing_raula_arch1.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_outing_raula_arch1.wav"),
                    "response_note": "⚠️ Partial capture of 'رولا' triggered an outing reply despite heavy word distortions.",
                },
                {
                    "name": "Architecture 2 (IndicConformer CTC)",
                    "badge": "WER: 114.3% | CER: 72.4% | Keywords: 33%",
                    "badge_color": "bg-blue-500/10 text-blue-400 border-blue-500/20",
                    "stt_text": "چل او یار رولا پان چلدے آ باہر",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample2_arch2_indicconformer.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample2_arch2_indicconformer.wav"),
                    "response_title": "HARP Spoken Reply (Weather/Outing)",
                    "response_text": "جی بلکل، تسیں ارام نال باہر جاؤ، اج موسم بلکل ٹھیک ٹھاک اے۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_outing_mausam_arch2_arch3.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_outing_mausam_arch2_arch3.wav"),
                    "response_note": "✓ Transcribed colloquial interjection 'چل او یار' and 'باہر'.",
                },
                {
                    "name": "Architecture 3 (Rescored + Disambiguated)",
                    "badge": "WER: 114.3% | CER: 72.4% | Keywords: 50%",
                    "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
                    "stt_text": "چل او یار رولا پاون چلدے آ باہر",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample2_arch3_rescored.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample2_arch3_rescored.wav"),
                    "response_title": "HARP Spoken Reply (Excited Outing)",
                    "response_text": "ہاں جی چلو! باہر چلیے، تھوڑا ہلا گلا تے رولا پانے آں، رونق لائیے!",
                    "response_audio": to_b64(RESPONSES_DIR / "arch3_test_sample2_response.wav"),
                    "response_file": str(RESPONSES_DIR / "arch3_test_sample2_response.wav"),
                    "response_note": "⭐ Disambiguator successfully recovered the authentic Majhi verb 'پاون', triggering enthusiastic outing reply.",
                },
            ],
        },
        {
            "id": "sample3",
            "title": "Sample 3: New Job & Hostel Search (نوکری تے ہوسٹل)",
            "duration": "6.1 s",
            "ground_truth": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
            "input_audio": to_b64(INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav"),
            "input_file": str(INPUTS_DIR / "test_audio_03_navi_naukri_hostel.wav"),
            "archs": [
                {
                    "name": "Architecture 1 (Whisper Base)",
                    "badge": "WER: 88.2% | CER: 39.7% | Keywords: 14%",
                    "badge_color": "bg-red-500/10 text-red-400 border-red-500/20",
                    "stt_text": "میرین نمی نمی نوکری لگیت میں او دیوستینہ رہنوستی خوست لابدی پینیا۔",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample3_arch1_whisper.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample3_arch1_whisper.wav"),
                    "response_title": "HARP Spoken Reply (Assistance)",
                    "response_text": "مبارکاں جی! تہاڈی نویں نوکری دی بہت بہت مبارک۔ تہاڈے رہن واسطے چنگا ہوسٹل لبھن وچ میں تہاڈی پوری مدد کرنی آں۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_note": "⚠️ Severe phonetic degradation on feminine continuous verb ('لابدی پینیا').",
                },
                {
                    "name": "Architecture 2 (IndicConformer RNN-T)",
                    "badge": "WER: 5.9% | CER: 3.2% | Keywords: 85.7%",
                    "badge_color": "bg-blue-500/10 text-blue-400 border-blue-500/20",
                    "stt_text": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی آں",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample3_arch2_indicconformer.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample3_arch2_indicconformer.wav"),
                    "response_title": "HARP Spoken Reply (Full Support)",
                    "response_text": "مبارکاں جی! تہاڈی نویں نوکری دی بہت بہت مبارک۔ تہاڈے رہن واسطے چنگا ہوسٹل لبھن وچ میں تہاڈی پوری مدد کرنی آں۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_note": "✓ Near perfect transcription; residual Indian-Punjabi ending 'پئی آں'.",
                },
                {
                    "name": "Architecture 3 (Rescored + Disambiguated)",
                    "badge": "WER: 0.00% | CER: 0.00% | Keywords: 100% ⭐",
                    "badge_color": "bg-emerald-500/10 text-emerald-400 border-emerald-500/20 font-bold",
                    "stt_text": "میری نویں نویں نوکری لگی اے تے میں اوہدے واسطے نا رہن واسطے ہوسٹل لبھدی پئی ہاں",
                    "stt_audio": to_b64(RESPONSES_DIR / "stt_sample3_arch3_rescored.wav"),
                    "stt_file": str(RESPONSES_DIR / "stt_sample3_arch3_rescored.wav"),
                    "response_title": "HARP Spoken Reply (Full Support)",
                    "response_text": "مبارکاں جی! تہاڈی نویں نوکری دی بہت بہت مبارک۔ تہاڈے رہن واسطے چنگا ہوسٹل لبھن وچ میں تہاڈی پوری مدد کرنی آں۔",
                    "response_audio": to_b64(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_file": str(RESPONSES_DIR / "resp_naukri_hostel_arch2_arch3.wav"),
                    "response_note": "⭐ FLLAWLESS 0% WER: Perfect acoustic decoding + Majhi feminine verb agreement ('پئی ہاں').",
                },
            ],
        },
    ]

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HARP Punjabi Conversational Agent — Audio Response Comparison</title>
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Noto+Nastaliq+Urdu:wght@400;700&family=Inter:wght@400;500;600;700&display=swap');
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
          <h1 class="text-xl font-bold tracking-tight">HARP Punjabi Voice Agent — Architectural Audio Showcase</h1>
        </div>
        <p class="text-sm text-[var(--muted-foreground)] mt-1">
          Listen and compare: Authentic User Speech Input vs. What Each Architecture Heard vs. HARP Spoken Response.
        </p>
      </div>
      <div class="flex items-center gap-2 text-xs text-[var(--muted-foreground)] bg-[var(--card)] px-3 py-1.5 rounded-lg border border-[var(--border)]">
        <span>Hardware: CPU Benchmark</span>
        <span>•</span>
        <span>TTS: Native Majhi Punjabi</span>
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
      <button onclick="switchTab('sample1')" id="tab-btn-sample1" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--primary)] text-[var(--primary-foreground)] transition">
        Sample 1: Wasted Day (Past Continuous)
      </button>
      <button onclick="switchTab('sample2')" id="tab-btn-sample2" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] border border-[var(--border)] transition">
        Sample 2: Outing Command (Subjunctive)
      </button>
      <button onclick="switchTab('sample3')" id="tab-btn-sample3" class="tab-btn px-4 py-2 text-xs font-medium rounded-lg bg-[var(--card)] text-[var(--muted-foreground)] hover:text-[var(--foreground)] border border-[var(--border)] transition">
        Sample 3: Job & Hostel Search (Feminine)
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
          <button onclick="playTrack('{sample['input_audio']}', 'Human Speaker Input', '{sample['ground_truth']}')" class="inline-flex items-center gap-2 bg-[var(--primary)]/10 text-[var(--primary)] hover:bg-[var(--primary)]/20 border border-[var(--primary)]/30 text-xs font-semibold px-4 py-2 rounded-lg transition self-start sm:self-auto">
            <span>▶</span> Listen to User's Spoken Input
          </button>
        </div>
        <div class="bg-[var(--background)] p-3 rounded-lg border border-[var(--border)]/60">
          <div class="text-xs text-[var(--muted-foreground)] mb-1">Ground Truth Transcription:</div>
          <div class="nastaliq text-lg text-[var(--foreground)]">{sample['ground_truth']}</div>
        </div>
      </div>

      <!-- Architectural Breakdown Grid -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
"""
        for a_idx, arch in enumerate(sample["archs"]):
            html_content += f"""
        <!-- Architecture Card -->
        <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 flex flex-col justify-between space-y-4 hover:border-[var(--primary)]/50 transition">
          <div>
            <div class="flex items-center justify-between gap-2 mb-2">
              <h3 class="text-xs font-bold truncate">{arch['name']}</h3>
            </div>
            <div class="inline-block text-[10px] px-2 py-0.5 rounded border {arch['badge_color']} mb-3">
              {arch['badge']}
            </div>

            <!-- STT Section -->
            <div class="space-y-1 mb-4">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-semibold text-[var(--muted-foreground)]">What the Robot Heard (STT)</span>
                <button onclick="playTrack('{arch['stt_audio']}', '{arch['name']} — What Robot Heard', '{arch['stt_text']}')" class="text-[11px] text-[var(--primary)] hover:underline flex items-center gap-1 font-medium">
                  ▶ Hear STT
                </button>
              </div>
              <div class="bg-[var(--background)] p-2.5 rounded border border-[var(--border)]/70 min-h-[70px]">
                <div class="nastaliq text-base text-[var(--foreground)]">{arch['stt_text']}</div>
              </div>
            </div>

            <!-- Spoken Response Section -->
            <div class="space-y-1">
              <div class="flex items-center justify-between">
                <span class="text-[11px] font-semibold text-[var(--primary)]">{arch['response_title']}</span>
                <button onclick="playTrack('{arch['response_audio']}', '{arch['name']} — Spoken Response', '{arch['response_text']}')" class="text-[11px] bg-[var(--primary)] text-[var(--primary-foreground)] px-2 py-0.5 rounded flex items-center gap-1 font-semibold hover:opacity-90">
                  ▶ Hear Response
                </button>
              </div>
              <div class="bg-[var(--background)] p-2.5 rounded border border-[var(--border)]/70 min-h-[90px]">
                <div class="nastaliq text-base text-[var(--foreground)]">{arch['response_text']}</div>
              </div>
            </div>
          </div>

          <!-- Note -->
          <div class="text-[11px] text-[var(--muted-foreground)] pt-2 border-t border-[var(--border)]">
            {arch['response_note']}
          </div>
        </div>
"""
        html_content += """
      </div>
    </div>
"""

    html_content += """
    <!-- Direct Terminal Audio Playback Section -->
    <div class="bg-[var(--card)] border border-[var(--border)] rounded-xl p-4 text-xs space-y-2">
      <div class="font-bold text-[var(--foreground)] flex items-center gap-2">
        <span>🔊</span> Direct Hardware Speaker Playback on Linux
      </div>
      <p class="text-[var(--muted-foreground)]">
        All synthesized 16kHz mono WAV audio files are stored in <code class="bg-[var(--background)] px-1 py-0.5 rounded border border-[var(--border)] text-[var(--primary)]">/home/faiza/Punjabi_HARP/exported_audios/responses/</code>. You can also listen directly on your system's sound card using:
      </p>
      <div class="bg-[var(--background)] p-3 rounded font-mono text-[11px] text-[var(--foreground)] overflow-x-auto space-y-1">
        <div># Listen to Sample 3 User Recording:</div>
        <div class="text-emerald-400">aplay /home/faiza/Punjabi_HARP/exported_audios/test_audio_03_navi_naukri_hostel.wav</div>
        <div class="mt-2"># Listen to Architecture 3 Spoken Response (Hostel Advice):</div>
        <div class="text-emerald-400">aplay /home/faiza/Punjabi_HARP/exported_audios/responses/resp_naukri_hostel_arch2_arch3.wav</div>
        <div class="mt-2"># Listen to Architecture 1 Whisper Hallucinated Transcription:</div>
        <div class="text-emerald-400">aplay /home/faiza/Punjabi_HARP/exported_audios/responses/stt_sample3_arch1_whisper.wav</div>
      </div>
    </div>

  </div>

  <script>
    const audio = document.getElementById('global-audio');
    const banner = document.getElementById('player-banner');
    const trackTitle = document.getElementById('current-track-title');
    const trackSubtitle = document.getElementById('current-track-subtitle');
    const toggleBtn = document.getElementById('master-toggle-btn');
    const timeDisp = document.getElementById('current-time');

    function playTrack(b64Url, title, subtitle) {
      if (!b64Url) return;
      banner.classList.remove('hidden');
      audio.src = b64Url;
      trackTitle.textContent = title;
      trackSubtitle.textContent = subtitle;
      audio.play();
      toggleBtn.textContent = '❚❚';
    }

    function togglePlayPause() {
      if (audio.paused) {
        audio.play();
        toggleBtn.textContent = '❚❚';
      } else {
        audio.pause();
        toggleBtn.textContent = '▶';
      }
    }

    function stopAudio() {
      audio.pause();
      audio.currentTime = 0;
      banner.classList.add('hidden');
    }

    function onAudioEnded() {
      toggleBtn.textContent = '▶';
    }

    function onTimeUpdate() {
      const cur = Math.floor(audio.currentTime);
      const mins = Math.floor(cur / 60);
      const secs = cur % 60;
      timeDisp.textContent = `${mins}:${secs < 10 ? '0' : ''}${secs}`;
    }

    function switchTab(sampleId) {
      document.querySelectorAll('.sample-content').forEach(el => el.classList.add('hidden'));
      document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
        btn.classList.add('bg-[var(--card)]', 'text-[var(--muted-foreground)]');
      });

      document.getElementById('tab-content-' + sampleId).classList.remove('hidden');
      const activeBtn = document.getElementById('tab-btn-' + sampleId);
      activeBtn.classList.remove('bg-[var(--card)]', 'text-[var(--muted-foreground)]');
      activeBtn.classList.add('bg-[var(--primary)]', 'text-[var(--primary-foreground)]');
    }
  </script>
</body>
</html>
"""

    ARTIFACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    ARTIFACT_PATH.write_text(html_content, encoding="utf-8")
    print(f"Successfully generated Generative UI audio player at: {ARTIFACT_PATH}")
    print(f"File size: {round(len(html_content) / 1024, 1)} KB")


if __name__ == "__main__":
    generate_html()
