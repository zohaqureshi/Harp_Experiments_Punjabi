#!/usr/bin/env python3
"""Local HTTP API Server for Architecture 2 Live Audio Testing.

Exposes REST endpoints for live microphone recording and audio transcription from Web UI:
- POST /api/transcribe : Accepts WAV audio and returns Gurmukhi & Shahmukhi transcriptions
- GET /api/health : Server health status
"""

import base64
import cgi
import http.server
import json
import os
import socketserver
import sys
import tempfile
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))
sys.path.insert(0, str(ROOT_DIR / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from architecture2.indicconformer_engine import IndicConformerSTTEngine

PORT = 8088
engine = None


class Arch2RequestHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP request handler for Architecture 2 API."""

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps({"status": "healthy", "model": "IndicConformer-Hybrid"}).encode())
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path.startswith("/api/transcribe"):
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length)

            decoder_type = "rnnt"
            if "decoder=ctc" in self.path:
                decoder_type = "ctc"

            engine.set_decoder(decoder_type)

            audio_bytes = None
            sample_path = None
            try:
                # Check if JSON payload with base64 or sample_path
                if self.headers.get("Content-Type", "").startswith("application/json"):
                    data = json.loads(body.decode("utf-8"))
                    sample_path = data.get("sample_path")
                    audio_b64 = data.get("audio_base64", "")
                    if audio_b64:
                        if "," in audio_b64:
                            audio_b64 = audio_b64.split(",", 1)[1]
                        audio_bytes = base64.b64decode(audio_b64)
                else:
                    audio_bytes = body
            except Exception as e:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Invalid audio payload: {e}"}).encode())
                return

            if sample_path and os.path.exists(sample_path):
                target_audio = sample_path
            elif audio_bytes and len(audio_bytes) > 100:
                # Convert browser audio (WebM/OGG/WAV) to standard 16kHz mono PCM WAV via PyAV
                import av, io
                try:
                    inp_container = av.open(io.BytesIO(audio_bytes))
                    temp_wav = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                    temp_wav_path = temp_wav.name
                    temp_wav.close()

                    out_container = av.open(temp_wav_path, "w", format="wav")
                    out_stream = out_container.add_stream("pcm_s16le", rate=16000)
                    out_stream.channels = 1

                    resampler = av.AudioResampler(format="s16", layout="mono", rate=16000)

                    for frame in inp_container.decode(audio=0):
                        resampled_frames = resampler.resample(frame)
                        for r_frame in resampled_frames:
                            for packet in out_stream.encode(r_frame):
                                out_container.mux(packet)

                    for packet in out_stream.encode(None):
                        out_container.mux(packet)

                    out_container.close()
                    inp_container.close()
                    target_audio = temp_wav_path
                except Exception as e:
                    # Fallback to direct raw bytes
                    target_audio = audio_bytes
            else:
                self.send_response(400)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": "Empty or corrupted audio stream"}).encode())
                return

            try:
                # Transcribe with IndicConformer + ScriptAdapter
                res = engine.transcribe(target_audio)

                if isinstance(target_audio, str) and target_audio.startswith("/tmp"):
                    try:
                        os.remove(target_audio)
                    except OSError:
                        pass

                response_data = {
                    "status": "success",
                    "raw_gurmukhi": res.raw_text,
                    "shahmukhi": res.normalized_text,
                    "decoder": decoder_type,
                    "latency_ms": res.latency_ms,
                    "audio_duration_s": res.audio_duration_s,
                    "rtf": res.metadata.get("rtf", 0.0),
                }

                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps(response_data, ensure_ascii=False).encode("utf-8"))

            except Exception as e:
                self.send_response(500)
                self.send_header("Content-Type", "application/json")
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(json.dumps({"error": f"Transcription failed: {e}"}).encode())
        else:
            self.send_response(404)
            self.end_headers()


def main():
    global engine
    print("=" * 70)
    print("🚀 HARP Architecture 2 — Live Audio Verification Server")
    print("=" * 70)

    # Initialize Engine once
    engine = IndicConformerSTTEngine(decoder_type="rnnt")

    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), Arch2RequestHandler) as httpd:
        print(f"\n[Server] Live testing API server active at: http://localhost:{PORT}")
        print(f"[Server] Ready to accept live microphone audio streams.\n")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nShutting down server.")


if __name__ == "__main__":
    main()
