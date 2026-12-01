#!/usr/bin/env python3
"""Local Web Recording Panel for HARP.

Provides a clean browser-based Start/Stop recording interface using standard
HTML5 Web Audio / MediaRecorder. Allows explicit user control over recording start,
stop, playback, and pipeline submission.
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
from pathlib import Path
import sys
import threading
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RECORDINGS_DIR = PROJECT_ROOT / "logs/recordings"
RECORDINGS_DIR.mkdir(parents=True, exist_ok=True)
SAVED_WAV = RECORDINGS_DIR / "web_panel_recording.wav"

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>HARP — Voice Recording Panel</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <style>
    @keyframes pulse-ring {
      0% { transform: scale(0.95); opacity: 0.8; }
      50% { transform: scale(1.15); opacity: 0.3; }
      100% { transform: scale(0.95); opacity: 0.8; }
    }
    .pulsing { animation: pulse-ring 1.5s infinite ease-in-out; }
  </style>
</head>
<body class="bg-slate-900 text-slate-100 min-h-screen flex items-center justify-center p-4">
  <div class="bg-slate-800 border border-slate-700 rounded-3xl p-8 max-w-xl w-full shadow-2xl text-center">
    
    <!-- Title -->
    <div class="mb-5">
      <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-sky-500/10 text-sky-400 text-xs font-semibold uppercase tracking-wider mb-2 border border-sky-500/20">
        <span class="w-2 h-2 rounded-full bg-sky-400 animate-pulse"></span>
        HARP Conversational Console
      </div>
      <h1 class="text-2xl font-bold text-white">HARP Voice & Audio Ingest</h1>
      <p class="text-slate-400 text-xs mt-1">Speak into your microphone or upload any audio file (.wav, .mp3, .m4a)</p>
    </div>

    <!-- Mode Tabs -->
    <div class="flex bg-slate-900/90 p-1.5 rounded-2xl mb-6 border border-slate-700/80">
      <button id="tabMic" onclick="switchMode('mic')" class="flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 bg-slate-700 text-white shadow">
        <span>🎙️</span> Live Microphone
      </button>
      <button id="tabFile" onclick="switchMode('file')" class="flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 text-slate-400 hover:text-slate-200">
        <span>📁</span> Upload Audio File
      </button>
    </div>

    <!-- Section A: Live Microphone -->
    <div id="micSection">
      <!-- Live Timer & Visual Ring -->
      <div class="relative flex items-center justify-center my-6">
        <div id="ring" class="absolute w-32 h-32 rounded-full border-4 border-red-500/30 hidden pulsing"></div>
        <div class="w-28 h-28 rounded-full bg-slate-700 border-2 border-slate-600 flex flex-col items-center justify-center shadow-inner z-10">
          <span id="micIcon" class="text-3xl">🎙️</span>
          <span id="timer" class="font-mono text-xs text-slate-300 font-bold mt-1">00:00.0</span>
        </div>
      </div>

      <!-- Status -->
      <p id="micStatus" class="text-sm font-medium text-slate-300 mb-6">
        Click <strong class="text-emerald-400">Start Recording</strong> when you are ready to speak.
      </p>

      <!-- Buttons -->
      <div class="flex gap-3 justify-center mb-6">
        <button id="startBtn" onclick="startRecording()" class="flex-1 bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-pointer">
          <span>▶</span> Start Recording
        </button>
        <button id="stopBtn" onclick="stopRecording()" disabled class="flex-1 bg-slate-700 text-slate-400 font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-not-allowed">
          <span>⏹</span> Stop Recording
        </button>
      </div>

      <!-- Playback Container (hidden initially) -->
      <div id="playerBox" class="hidden bg-slate-900/80 border border-slate-700/80 rounded-2xl p-4 text-left mb-4">
        <p class="text-xs font-semibold text-slate-400 mb-2 uppercase tracking-wider flex items-center justify-between">
          <span>✔ Your Recorded Audio</span>
          <span id="durationBadge" class="text-emerald-400 font-mono">0.0s</span>
        </p>
        <audio id="audioPlayer" controls class="w-full mb-2"></audio>
      </div>
    </div>

    <!-- Section B: Upload Audio File -->
    <div id="fileSection" class="hidden text-left mb-6">
      <input type="file" id="audioFileInput" accept=".wav,.mp3,.m4a,.aac,.ogg,.webm,.flac,audio/*" class="hidden" onchange="handleFileSelect(event)">
      
      <!-- Drag & Drop Area -->
      <div id="dropZone" onclick="document.getElementById('audioFileInput').click()" ondragover="handleDragOver(event)" ondragleave="handleDragLeave(event)" ondrop="handleDrop(event)" class="border-2 border-dashed border-slate-600 hover:border-sky-400 hover:bg-slate-700/30 rounded-2xl p-6 text-center cursor-pointer transition">
        <div class="text-4xl mb-2">📥</div>
        <p class="text-sm font-semibold text-white">Click to browse or drag & drop an audio file</p>
        <p class="text-xs text-slate-400 mt-1">Supports WAV, MP3, M4A, OGG, WEBM, FLAC (any sample rate)</p>
      </div>

      <!-- Selected File Preview -->
      <div id="selectedFileInfo" class="hidden mt-4 bg-slate-900/90 border border-slate-700 rounded-2xl p-4 space-y-3">
        <div class="flex items-center justify-between text-xs text-slate-300">
          <span class="font-semibold truncate max-w-[280px]" id="selectedFileName">filename.wav</span>
          <span class="font-mono text-emerald-400" id="selectedFileSize">0.0 KB</span>
        </div>
        <audio id="filePreviewPlayer" controls class="w-full"></audio>
        <button id="processFileBtn" onclick="processSelectedFile()" class="w-full bg-sky-600 hover:bg-sky-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-pointer">
          <span>⚡</span> Transcribe & Talk to HARP
        </button>
      </div>

      <p id="fileStatus" class="text-xs text-slate-400 text-center mt-3">Select or drop any audio file to begin.</p>
    </div>

    <!-- Response Container (Hidden initially until user submits audio) -->
    <div id="responseBox" class="hidden bg-slate-900 border border-emerald-500/40 rounded-2xl p-4 text-left mt-2 shadow-lg">
      <div class="flex items-center justify-between text-xs text-emerald-400 font-semibold mb-2 uppercase tracking-wider">
        <span>🤖 HARP Spoken Response</span>
        <span class="text-[10px] text-slate-400 font-mono">Pakistani Majhi</span>
      </div>
      
      <!-- STT Breakdown -->
      <div class="bg-slate-950/60 rounded-xl p-3 border border-slate-800 mb-3 space-y-1">
        <div class="text-[11px] text-slate-400 font-semibold uppercase">1. Raw Whisper Transcription:</div>
        <p id="userRawTranscript" class="text-xs text-amber-300 font-mono italic" dir="rtl"></p>
        
        <div class="text-[11px] text-slate-400 font-semibold uppercase pt-1">2. Normalized Shahmukhi:</div>
        <p id="userNormalizedTranscript" class="text-xs text-sky-300 font-serif font-bold" dir="rtl"></p>
      </div>

      <!-- LLM Response -->
      <div class="text-[11px] text-slate-400 font-semibold uppercase mb-1">3. HARP Spoken Reply:</div>
      <div class="bg-slate-800/80 rounded-xl p-3 border border-slate-700 mb-3 text-right" dir="rtl">
        <p id="harpResponseText" class="text-lg font-serif text-white font-medium leading-relaxed"></p>
      </div>
      
      <div class="flex items-center gap-3 mb-2">
        <button id="playReplyBtn" onclick="playResponseAudio()" class="flex-1 bg-sky-600 hover:bg-sky-500 active:scale-95 text-white font-bold py-2.5 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 text-sm cursor-pointer">
          <span>🔊</span> Listen to HARP's Voice
        </button>
      </div>
      <audio id="responseAudioPlayer" controls class="w-full"></audio>
    </div>

  </div>

  <script>
    let activeMode = 'mic';
    let selectedFileBlob = null;
    let mediaRecorder;
    let audioChunks = [];
    let startTime;
    let timerInterval;

    const micSection = document.getElementById('micSection');
    const fileSection = document.getElementById('fileSection');
    const tabMic = document.getElementById('tabMic');
    const tabFile = document.getElementById('tabFile');
    const micStatus = document.getElementById('micStatus');
    const fileStatus = document.getElementById('fileStatus');
    const dropZone = document.getElementById('dropZone');
    const selectedFileInfo = document.getElementById('selectedFileInfo');
    const selectedFileName = document.getElementById('selectedFileName');
    const selectedFileSize = document.getElementById('selectedFileSize');
    const filePreviewPlayer = document.getElementById('filePreviewPlayer');

    const startBtn = document.getElementById('startBtn');
    const stopBtn = document.getElementById('stopBtn');
    const timer = document.getElementById('timer');
    const ring = document.getElementById('ring');
    const playerBox = document.getElementById('playerBox');
    const audioPlayer = document.getElementById('audioPlayer');
    const durationBadge = document.getElementById('durationBadge');
    const responseBox = document.getElementById('responseBox');
    const userRawTranscript = document.getElementById('userRawTranscript');
    const userNormalizedTranscript = document.getElementById('userNormalizedTranscript');
    const harpResponseText = document.getElementById('harpResponseText');
    const responseAudioPlayer = document.getElementById('responseAudioPlayer');

    function switchMode(mode) {
      activeMode = mode;
      if (mode === 'mic') {
        micSection.classList.remove('hidden');
        fileSection.classList.add('hidden');
        tabMic.className = "flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 bg-slate-700 text-white shadow";
        tabFile.className = "flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 text-slate-400 hover:text-slate-200";
      } else {
        micSection.classList.add('hidden');
        fileSection.classList.remove('hidden');
        tabFile.className = "flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 bg-slate-700 text-white shadow";
        tabMic.className = "flex-1 py-2 rounded-xl text-xs font-bold transition flex items-center justify-center gap-2 text-slate-400 hover:text-slate-200";
      }
    }

    function handleDragOver(e) {
      e.preventDefault();
      dropZone.classList.add('border-sky-400', 'bg-slate-700/50');
    }

    function handleDragLeave(e) {
      e.preventDefault();
      dropZone.classList.remove('border-sky-400', 'bg-slate-700/50');
    }

    function handleDrop(e) {
      e.preventDefault();
      dropZone.classList.remove('border-sky-400', 'bg-slate-700/50');
      if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
        setChosenFile(e.dataTransfer.files[0]);
      }
    }

    function handleFileSelect(e) {
      if (e.target.files && e.target.files.length > 0) {
        setChosenFile(e.target.files[0]);
      }
    }

    function setChosenFile(file) {
      selectedFileBlob = file;
      selectedFileName.textContent = file.name;
      selectedFileSize.textContent = `${(file.size / 1024).toFixed(1)} KB`;
      filePreviewPlayer.src = URL.createObjectURL(file);
      selectedFileInfo.classList.remove('hidden');
      fileStatus.innerHTML = `<span class="text-sky-300">File selected: <strong>${file.name}</strong>. Ready to process.</span>`;
    }

    async function processSelectedFile() {
      if (!selectedFileBlob) return;
      fileStatus.innerHTML = `<span class="text-amber-400 font-semibold animate-pulse">⏳ Processing audio file: Whisper STT → Normalizer → LLM → Punjabi TTS...</span>`;
      await submitAudioBlob(selectedFileBlob, fileStatus);
    }

    function playResponseAudio() {
      if (responseAudioPlayer) {
        responseAudioPlayer.currentTime = 0;
        responseAudioPlayer.play().catch(e => console.log('Playback error:', e));
      }
    }

    async function submitAudioBlob(blob, statusElem) {
      try {
        const resp = await fetch('/api/upload', {
          method: 'POST',
          headers: { 'Content-Type': 'application/octet-stream' },
          body: blob
        });
        const data = await resp.json();

        if (data.status === 'ok') {
          statusElem.innerHTML = `<span class="text-emerald-400 font-semibold">✔ Turn Completed Successfully!</span>`;
          userRawTranscript.textContent = `"${data.transcription}"`;
          userNormalizedTranscript.textContent = `"${data.normalized}"`;
          harpResponseText.textContent = data.response;
          responseBox.classList.remove('hidden');

          // Play HARP response audio
          responseAudioPlayer.src = '/api/response_audio?t=' + Date.now();
          responseAudioPlayer.play().catch(e => console.log('Autoplay deferred:', e));
        } else {
          statusElem.innerHTML = `<span class="text-red-400 font-semibold">Processing error: ${data.error || 'Unknown'}</span>`;
        }
      } catch(err) {
        console.error(err);
        statusElem.innerHTML = `<span class="text-red-400">Network error processing turn.</span>`;
      }
    }

    async function startRecording() {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = e => {
          if (e.data.size > 0) audioChunks.push(e.data);
        };

        mediaRecorder.onstop = async () => {
          const audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
          const audioUrl = URL.createObjectURL(audioBlob);
          audioPlayer.src = audioUrl;

          const durationSec = ((Date.now() - startTime) / 1000).toFixed(1);
          durationBadge.textContent = `${durationSec}s`;
          playerBox.classList.remove('hidden');

          micStatus.innerHTML = `<span class="text-amber-400 font-semibold animate-pulse">⏳ Processing: Whisper STT → Normalizer → LLM → Punjabi TTS...</span>`;
          await submitAudioBlob(audioBlob, micStatus);
        };

        mediaRecorder.start();

        // UI State: Recording
        startBtn.disabled = true;
        startBtn.className = "flex-1 bg-slate-700 text-slate-400 font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-not-allowed";
        
        stopBtn.disabled = false;
        stopBtn.className = "flex-1 bg-red-600 hover:bg-red-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-pointer";

        ring.classList.remove('hidden');
        micStatus.innerHTML = `<span class="text-red-400 font-bold animate-pulse">● Recording in progress... Speak your Punjabi query!</span>`;

        startTime = Date.now();
        timerInterval = setInterval(() => {
          const diff = Date.now() - startTime;
          const s = Math.floor(diff / 1000);
          const ms = Math.floor((diff % 1000) / 100);
          timer.textContent = `00:${s.toString().padStart(2, '0')}.${ms}`;
        }, 100);

      } catch (err) {
        alert('Microphone access error: ' + err.message);
      }
    }

    function stopRecording() {
      if (mediaRecorder && mediaRecorder.state !== 'inactive') {
        mediaRecorder.stop();
        mediaRecorder.stream.getTracks().forEach(track => track.stop());
      }
      clearInterval(timerInterval);

      // UI State: Stopped
      startBtn.disabled = false;
      startBtn.className = "flex-1 bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-pointer";

      stopBtn.disabled = true;
      stopBtn.className = "flex-1 bg-slate-700 text-slate-400 font-bold py-3 px-4 rounded-xl shadow-lg transition flex items-center justify-center gap-2 cursor-not-allowed";

      ring.classList.add('hidden');
    }
  </script>
</body>
</html>
"""

import subprocess
import shutil

# Lazy-loaded orchestrator instance
_orchestrator = None

def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        if str(PROJECT_ROOT) not in sys.path:
            sys.path.insert(0, str(PROJECT_ROOT))
        pylib_dir = PROJECT_ROOT / "pylib"
        if pylib_dir.exists() and str(pylib_dir) not in sys.path:
            sys.path.insert(0, str(pylib_dir))

        from config_loader import load_config
        from conversation.orchestrator import ConversationalOrchestrator
        from stt.whisper_engine import WhisperSTTEngine
        from llm.providers.mock_provider import MockLLMEngine
        from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine

        config = load_config(str(PROJECT_ROOT / "config.yaml"))
        stt = WhisperSTTEngine(
            model_size=config.stt.model_size,
            language=config.stt.language,
            device="cpu",
            compute_type="int8",
            beam_size=config.stt.beam_size,
            initial_prompt=config.stt.initial_prompt,
            condition_on_previous_text=config.stt.condition_on_previous_text,
        )
        if config.llm.backend == "gemini":
            from llm.providers.gemini_provider import GeminiLLMEngine
            print("[Web Panel] Initializing Google Gemini LLM for Majhi Punjabi reasoning...")
            llm = GeminiLLMEngine(
                model_name=config.llm.model_name,
                temperature=config.llm.temperature,
            )
        elif config.llm.backend == "openai":
            from llm.providers.api_provider import OpenAILLMEngine
            llm = OpenAILLMEngine(
                model_name=config.llm.model_name,
                api_base_url=config.llm.api_base_url,
                api_key_env=config.llm.api_key_env,
                temperature=config.llm.temperature,
            )
        else:
            from llm.providers.mock_provider import MockLLMEngine
            llm = MockLLMEngine()

        tts = GTTSNativePunjabiEngine()

        _orchestrator = ConversationalOrchestrator(
            config=config,
            stt_engine=stt,
            llm_engine=llm,
            tts_engine=tts,
        )
    return _orchestrator


class WebPanelHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/audio"):
            if SAVED_WAV.exists():
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(SAVED_WAV.stat().st_size))
                self.end_headers()
                with open(SAVED_WAV, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return

        if self.path.startswith("/api/response_audio"):
            resp_wav = PROJECT_ROOT / "logs/tts/latest_turn_response.wav"
            if resp_wav.exists():
                self.send_response(200)
                self.send_header("Content-Type", "audio/wav")
                self.send_header("Content-Length", str(resp_wav.stat().st_size))
                self.end_headers()
                with open(resp_wav, "rb") as f:
                    self.wfile.write(f.read())
            else:
                self.send_response(404)
                self.end_headers()
            return

        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(HTML_PAGE.encode("utf-8"))

    def do_POST(self):
        if self.path == "/api/upload":
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)

            raw_temp = RECORDINGS_DIR / "temp_raw_upload.bin"
            with open(raw_temp, "wb") as f:
                f.write(body)

            # 1. Transcode via GStreamer decodebin to 16kHz mono WAV
            cmd = [
                "gst-launch-1.0",
                "filesrc", f"location={raw_temp}",
                "!", "decodebin",
                "!", "audioconvert",
                "!", "audioresample",
                "!", "audio/x-raw,rate=16000,channels=1",
                "!", "wavenc",
                "!", "filesink", f"location={SAVED_WAV}"
            ]
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0:
                print(f"[Web Panel] Transcode warning: {res.stderr}")

            # 2. Run Top-to-Bottom Orchestrator Turn
            try:
                orch = get_orchestrator()
                result = orch.process_utterance(str(SAVED_WAV))

                if result:
                    raw_stt = result.get("raw_stt", "")
                    normalized_stt = result.get("normalized_stt", "")
                    response_text = result.get("llm_response", "")
                    tts_path = result.get("tts_audio_path", "")

                    if tts_path and os.path.exists(tts_path):
                        dest_path = PROJECT_ROOT / "logs/tts/latest_turn_response.wav"
                        shutil.copyfile(tts_path, dest_path)

                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    payload = {
                        "status": "ok",
                        "transcription": raw_stt,
                        "normalized": normalized_stt,
                        "response": response_text,
                        "audio_url": "/api/response_audio"
                    }
                    self.wfile.write(json.dumps(payload).encode("utf-8"))
                    return
                else:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"status": "error", "error": "Empty transcription"}).encode("utf-8"))
                    return
            except Exception as e:
                print(f"[Web Panel] Pipeline processing error: {e}")
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(json.dumps({"status": "error", "error": str(e)}).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        # Silence console log spam
        pass


def run_server(port=8080):
    server = HTTPServer(("0.0.0.0", port), WebPanelHandler)
    print(f"\n[Web Panel] Server running at http://localhost:{port}/")
    print("Open this URL in your web browser to use the Start/Stop recording panel.\n")
    server.serve_forever()


if __name__ == "__main__":
    port = 8080
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    run_server(port)
