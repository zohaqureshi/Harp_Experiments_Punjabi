import asyncio
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Optional

pylib_dir = Path(__file__).resolve().parent.parent.parent / "pylib"
if pylib_dir.exists() and str(pylib_dir) not in sys.path:
    sys.path.insert(0, str(pylib_dir))

from tts.base import TTSEngine
from tts.providers.mock_provider import MockTTSEngine


class EdgeTTSEngine(TTSEngine):
    """Synthesizes speech using Microsoft Edge neural TTS."""

    def __init__(
        self,
        voice: str = "ur-PK-UzmaNeural",
        rate: str = "+0%",
        volume: str = "+0%",
        pitch: str = "+0Hz",
        output_dir: str = "logs/tts",
    ):
        self.voice = voice
        self.rate = rate
        self.volume = volume
        self.pitch = pitch
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.mock_fallback = MockTTSEngine(output_dir=output_dir)

    def _synthesize_async(self, text: str, output_path: str) -> None:
        """Run edge_tts Communicate and decode to 16kHz mono WAV."""
        import edge_tts

        async def _run():
            communicate = edge_tts.Communicate(
                text=text,
                voice=self.voice,
                rate=self.rate,
                volume=self.volume,
                pitch=self.pitch,
            )
            mp3_path = output_path.replace(".wav", ".mp3")
            await communicate.save(mp3_path)

            # Convert to 16kHz mono WAV via miniaudio or ffmpeg
            converted = False
            try:
                import miniaudio
                import wave
                sound = miniaudio.decode_file(mp3_path, nchannels=1, sample_rate=16000)
                with wave.open(output_path, "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)
                    wf.setframerate(16000)
                    wf.writeframes(sound.samples)
                converted = True
            except Exception as e:
                pass

            if not converted:
                try:
                    subprocess.run(
                        ["ffmpeg", "-y", "-i", mp3_path, "-ac", "1", "-ar", "16000", output_path],
                        stdout=subprocess.DEVNULL,
                        stderr=subprocess.DEVNULL,
                        check=True,
                    )
                    converted = True
                except Exception:
                    pass

            if converted and os.path.exists(mp3_path) and mp3_path != output_path:
                os.remove(mp3_path)
            elif not converted and mp3_path != output_path:
                os.replace(mp3_path, output_path)

        asyncio.run(_run())

    def synthesize(self, text: str, output_path: Optional[str] = None) -> str:
        """Synthesize text to speech."""
        if not output_path:
            output_path = str(self.output_dir / f"tts_{int(time.time() * 1000)}.wav")

        try:
            import edge_tts
            self._synthesize_async(text, output_path)
            if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                return output_path
        except ImportError:
            print("[EdgeTTS] edge-tts package not installed. Falling back to synthetic mock TTS.")
        except Exception as e:
            print(f"[EdgeTTS] Synthesis failed ({e}). Falling back to synthetic mock TTS.")

        return self.mock_fallback.synthesize(text, output_path)
