#!/usr/bin/env python3
"""Interactive HTTP server for HARP Punjabi Voice Agent Dashboard + Live Audio Intake."""

import argparse
import base64
import http.server
import json
import os
from pathlib import Path
import shutil
import socketserver
import subprocess
import sys
import threading
import time
import urllib.parse

PORT = 8080
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from audio.playback import AudioPlayer
from config_loader import load_config
from conversation.grounded_agent import GroundedMajhiAgent
from conversation.orchestrator import ConversationalOrchestrator
from llm.providers.gemini_provider import GeminiLLMEngine
from tts.providers.gtts_punjabi_provider import GTTSNativePunjabiEngine


def _load_dotenv(env_path: Path) -> None:
    """Load key=value pairs from .env into os.environ without overwriting existing vars."""
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = val


class _SilentWebAudioPlayer(AudioPlayer):
    """No-op server-side player because the browser plays the returned WAV directly."""

    def play_wav(self, wav_path: str, on_finish=None, blocking: bool = False) -> bool:
        if on_finish is not None:
            on_finish()
        return True


_PIPELINE_LOCK = threading.Lock()
_PIPELINE_STATE = {}


def _get_pipeline():
    """Lazy-load Arch 3 STT, Gemini LLM, Method 1 gTTS (lang='pa'), and GroundedMajhiAgent."""
    if "orchestrator" in _PIPELINE_STATE:
        return _PIPELINE_STATE

    from architecture3.rescored_engine import RescoredIndicConformerEngine

    _load_dotenv(ROOT_DIR / ".env")
    config = load_config(str(ROOT_DIR / "config.yaml"))

    stt = RescoredIndicConformerEngine(
        checkpoint_path=config.stt.checkpoint_path,
        device=config.stt.device,
    )
    llm = GeminiLLMEngine(
        model_name=config.llm.model_name,
        temperature=config.llm.temperature,
        max_output_tokens=config.llm.max_tokens,
    )
    tts = GTTSNativePunjabiEngine(
        output_dir=str(ROOT_DIR / config.tts.output_dir),
    )
    orchestrator = ConversationalOrchestrator(
        config=config,
        stt_engine=stt,
        llm_engine=llm,
        tts_engine=tts,
    )
    orchestrator.tts_manager.player = _SilentWebAudioPlayer()
    grounded_agent = GroundedMajhiAgent()

    _PIPELINE_STATE["config"] = config
    _PIPELINE_STATE["orchestrator"] = orchestrator
    _PIPELINE_STATE["tts_engine"] = tts
    _PIPELINE_STATE["grounded_agent"] = grounded_agent
    return _PIPELINE_STATE


def _warmup_pipeline_background() -> None:
    """Pre-load Arch 3 STT in the background right after HTTP port binds."""
    try:
        with _PIPELINE_LOCK:
            _get_pipeline()
        print("[Warmup] Architecture 3 + Gemini + Method 1 TTS ready for <5s live turns.")
    except Exception as exc:
        print(f"[Warmup] Deferred pipeline initialization: {exc}")


def _transcode_to_16k_wav(raw_path: Path, wav_path: Path) -> None:
    """Transcode uploaded browser/file audio into 16kHz mono S16LE WAV via GStreamer (skip if already 16k mono PCM)."""
    if raw_path.suffix.lower() == ".wav":
        try:
            import wave

            with wave.open(str(raw_path), "rb") as wf:
                if (
                    wf.getnchannels() == 1
                    and wf.getframerate() == 16000
                    and wf.getsampwidth() == 2
                    and wf.getnframes() > 0
                ):
                    if raw_path != wav_path:
                        shutil.copyfile(raw_path, wav_path)
                    return
        except Exception:
            pass

    gst_bin = shutil.which("gst-launch-1.0")
    if not gst_bin:
        raise RuntimeError("gst-launch-1.0 is not installed on this system.")

    if wav_path.exists():
        wav_path.unlink()

    pipeline_args = [
        gst_bin,
        "-q",
        "filesrc",
        f"location={raw_path}",
        "!",
        "decodebin",
        "!",
        "audioconvert",
        "!",
        "audioresample",
        "!",
        "audio/x-raw,format=S16LE,rate=16000,channels=1",
        "!",
        "wavenc",
        "!",
        "filesink",
        f"location={wav_path}",
    ]
    proc = subprocess.run(pipeline_args, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0 or not wav_path.exists() or wav_path.stat().st_size <= 44:
        err = (proc.stderr or proc.stdout or "Unknown GStreamer transcode error").strip()
        raise RuntimeError(f"Audio transcoding failed: {err}")


class ThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    daemon_threads = True
    allow_reuse_address = True


class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def _write_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Filename")

    def _send_json(self, status_code: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self._write_cors_headers()
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._write_cors_headers()
        self.send_header("Content-Length", "0")
        self.end_headers()

    def translate_path(self, path):
        clean_path = urllib.parse.urlsplit(path).path
        if clean_path in ["/", "/index.html"]:
            return str(ROOT_DIR / "punjabi_interactive_dashboard.html")
        return super().translate_path(path)

    def do_GET(self):
        clean_path = urllib.parse.urlsplit(self.path).path
        if clean_path == "/api/health":
            cfg = _PIPELINE_STATE.get("config")
            llm_label = f"Google Gemini ({cfg.llm.model_name})" if cfg else "Google Gemini (gemini-3.5-flash-lite)"
            self._send_json(
                200,
                {
                    "status": "ok",
                    "api_version": 2,
                    "pipeline_loaded": "orchestrator" in _PIPELINE_STATE,
                    "stt": "Architecture 3 (RescoredIndicConformerEngine)",
                    "llm": llm_label,
                    "tts": "Method 1 (GTTSNativePunjabiEngine, lang='pa', tld='com')",
                    "gst_available": bool(shutil.which("gst-launch-1.0")),
                },
            )
            return

        if clean_path == "/api/latest_response_audio":
            wav_path = ROOT_DIR / "logs" / "tts" / "live_dashboard_response.wav"
            if not wav_path.exists():
                self._send_json(404, {"error": "No live response audio generated yet."})
                return
            data = wav_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self._write_cors_headers()
            self.end_headers()
            self.wfile.write(data)
            return

        return super().do_GET()

    def do_POST(self):
        try:
            clean_path = urllib.parse.urlsplit(self.path).path
            if clean_path != "/api/process_audio":
                self._send_json(404, {"error": f"Unknown endpoint: {clean_path}"})
                return

            try:
                content_length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._send_json(400, {"error": "Invalid Content-Length header."})
                return

            if content_length <= 0 or content_length > 50 * 1024 * 1024:
                self._send_json(400, {"error": "Audio payload must be between 1 byte and 50 MB."})
                return

            raw_bytes = self.rfile.read(content_length)
            raw_header_name = urllib.parse.unquote(self.headers.get("X-Filename", "recording.webm"))
            orig_name = Path(raw_header_name).name
            suffix = Path(orig_name).suffix.lower() or ".webm"
            if suffix not in {".wav", ".webm", ".ogg", ".mp3", ".m4a", ".flac", ".aac", ".mp4"}:
                suffix = ".webm"

            recordings_dir = ROOT_DIR / "logs" / "recordings"
            tts_dir = ROOT_DIR / "logs" / "tts"
            recordings_dir.mkdir(parents=True, exist_ok=True)
            tts_dir.mkdir(parents=True, exist_ok=True)

            raw_path = recordings_dir / f"live_intake_raw{suffix}"
            wav_path = recordings_dir / "live_intake_16k.wav"
            live_tts_copy = tts_dir / "live_dashboard_response.wav"

            raw_path.write_bytes(raw_bytes)
            _transcode_to_16k_wav(raw_path, wav_path)

            with _PIPELINE_LOCK:
                state = _get_pipeline()
                orchestrator = state["orchestrator"]
                tts_engine = state["tts_engine"]
                grounded_agent = state["grounded_agent"]

                result = orchestrator.process_utterance(str(wav_path))
                text_for_grounding = (
                    result.get("normalized_stt") or result.get("raw_stt") or ""
                )
                grounded = grounded_agent.ground(text_for_grounding)

                tts_audio_path = result.get("tts_audio_path")
                audio_b64 = ""
                audio_url = ""
                if tts_audio_path and Path(tts_audio_path).exists():
                    audio_bytes = Path(tts_audio_path).read_bytes()
                    live_tts_copy.write_bytes(audio_bytes)
                    audio_b64 = base64.b64encode(audio_bytes).decode("ascii")
                    audio_url = f"/api/latest_response_audio?t={int(time.time() * 1000)}"

                self._send_json(
                    200,
                    {
                        "status": "ok",
                        "raw_stt": result.get("raw_stt", ""),
                        "normalized_stt": result.get("normalized_stt", ""),
                        "selected_candidate": result.get("selected_candidate", ""),
                        "llm_response": result.get("sanitized_response")
                        or result.get("llm_response", ""),
                        "gurmukhi_tts": getattr(tts_engine, "last_gurmukhi_used", ""),
                        "robot_action": grounded.robot_action,
                        "intent": grounded.primary_intent,
                        "affective_state": grounded.affective_state,
                        "stt_latency_ms": round(float(result.get("stt_latency_ms", 0.0)), 1),
                        "llm_latency_ms": round(float(result.get("llm_latency_ms", 0.0)), 1),
                        "tts_latency_ms": round(float(result.get("tts_latency_ms", 0.0)), 1),
                        "total_latency_ms": round(float(result.get("total_latency_ms", 0.0)), 1),
                        "audio_url": audio_url,
                        "audio_b64": audio_b64,
                    },
                )
        except Exception as exc:
            self._send_json(500, {"status": "error", "error": str(exc)})


def serve(port: int = PORT, warmup: bool = True):
    os.chdir(str(ROOT_DIR))
    handler = DashboardHandler
    candidate_ports = [port]
    for p in (8085, 8090, 8091, 8092, 8095, 8888, 0):
        if p not in candidate_ports:
            candidate_ports.append(p)

    skipped = []
    for candidate in candidate_ports:
        try:
            with ThreadingTCPServer(("", candidate), handler) as httpd:
                bound_port = httpd.server_address[1]
                print("=" * 70)
                print("  HARP Punjabi Conversational Agent: Live Interactive Dashboard")
                if skipped:
                    print(f"  Note: Ports {skipped} were already in use.")
                print(f"  Access locally at: http://localhost:{bound_port}/#live")
                print(f"  Serving file: {ROOT_DIR / 'punjabi_interactive_dashboard.html'}")
                print("  Live endpoints: GET /api/health, POST /api/process_audio")
                print("=" * 70)
                if warmup:
                    threading.Thread(target=_warmup_pipeline_background, daemon=True).start()
                httpd.serve_forever()
                return
        except OSError:
            skipped.append(candidate)
    raise RuntimeError(f"Could not bind to any port from {candidate_ports}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Serve HARP Punjabi Interactive Dashboard.")
    parser.add_argument("--port", type=int, default=PORT, help="HTTP port (default: 8080)")
    parser.add_argument("--no-warmup", action="store_true", help="Skip background Arch 3 model warmup on startup")
    args = parser.parse_args()
    serve(port=args.port, warmup=not args.no_warmup)

