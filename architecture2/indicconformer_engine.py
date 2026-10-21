"""AI4Bharat IndicConformer STT Engine for Architecture 2.

Implements the STTEngine interface for pluggable integration into the HARP pipeline.
"""

import os
import sys
import tempfile
import time
import wave
from pathlib import Path
from typing import Dict, Optional, Union

# Ensure pylib is on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

import nemo.collections.asr as nemo_asr
from stt.base import STTEngine, STTHypothesis, STTResult
from architecture2.script_adapter import ScriptAdapter


class IndicConformerSTTEngine(STTEngine):
    """Production wrapper for AI4Bharat IndicConformer with integrated Gurmukhi->Shahmukhi adapter."""

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        decoder_type: str = "rnnt",
        device: Optional[str] = None,
        language_id: str = "pa",
    ):
        if checkpoint_path is None:
            checkpoint_path = str(
                Path(__file__).resolve().parent.parent
                / "models"
                / "indicconformer_pa"
                / "indicconformer_stt_pa_hybrid_rnnt_large.nemo"
            )

        self.checkpoint_path = checkpoint_path
        self.decoder_type = decoder_type.lower()
        self.device = device or "cpu"
        self.language_id = language_id

        # Initialize Script Adapter
        self.script_adapter = ScriptAdapter()

        print(f"[IndicConformer] Loading model from: {Path(self.checkpoint_path).name} on {self.device.upper()}...")
        t0 = time.perf_counter()
        self.model = nemo_asr.models.ASRModel.restore_from(
            restore_path=self.checkpoint_path, map_location=self.device
        )
        self.model.eval()

        if hasattr(self.model, "change_decoding_strategy"):
            self.model.change_decoding_strategy(decoder_type=self.decoder_type)

        t1 = time.perf_counter()
        print(f"[IndicConformer] Model loaded in {t1 - t0:.2f} s. Ready for inference (Decoder: {self.decoder_type.upper()}).")

    def set_decoder(self, decoder_type: str):
        """Switch between 'rnnt' and 'ctc' decoders dynamically."""
        if decoder_type not in ("rnnt", "ctc"):
            raise ValueError(f"Unsupported decoder: {decoder_type}. Must be 'rnnt' or 'ctc'.")
        self.decoder_type = decoder_type
        if hasattr(self.model, "change_decoding_strategy"):
            self.model.change_decoding_strategy(decoder_type=self.decoder_type)

    def transcribe(self, audio: Union[str, bytes]) -> STTResult:
        """Transcribe audio file or raw PCM bytes into Shahmukhi Punjabi."""
        temp_wav = None
        if isinstance(audio, bytes):
            # Write raw PCM bytes (16kHz 16-bit mono) to a temporary WAV file
            temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            temp_wav = temp_file.name
            temp_file.close()

            with wave.open(temp_wav, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(16000)
                wf.writeframes(audio)
            wav_path = temp_wav
        else:
            wav_path = str(audio)

        # Measure audio duration
        duration_s = 0.0
        try:
            with wave.open(wav_path, "rb") as wf:
                frames = wf.getnframes()
                rate = wf.getframerate()
                duration_s = frames / float(rate)
        except Exception:
            duration_s = 0.0

        t0 = time.perf_counter()
        try:
            asr_res = self.model.transcribe(
                audio=[wav_path], language_id=self.language_id, verbose=False
            )
            raw_gurmukhi = asr_res[0] if isinstance(asr_res[0], str) else asr_res[0][0]
        finally:
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except OSError:
                    pass

        # Perform Script Adaptation (Gurmukhi -> Shahmukhi)
        adapted_shahmukhi = self.script_adapter.convert(raw_gurmukhi)
        t1 = time.perf_counter()
        latency_ms = (t1 - t0) * 1000.0

        return STTResult(
            raw_text=raw_gurmukhi,
            normalized_text=adapted_shahmukhi,
            confidence=0.95,
            alternatives=[STTHypothesis(text=adapted_shahmukhi, asr_score=-1.0)],
            latency_ms=round(latency_ms, 2),
            language="pa",
            audio_duration_s=round(duration_s, 3),
            metadata={
                "decoder": self.decoder_type,
                "gurmukhi_raw": raw_gurmukhi,
                "rtf": round((t1 - t0) / duration_s, 4) if duration_s > 0 else 0.0,
            },
        )
