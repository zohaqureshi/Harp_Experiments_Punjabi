"""Architecture 3: Rescored IndicConformer STT Engine with KenLM Shallow Fusion.

Fuses:
1. Multi-decoder acoustic hypothesis generation (RNN-T + CTC)
2. Gurmukhi-to-Shahmukhi ScriptAdapter conversion
3. Statistical n-gram language model rescoring (KenLM)
4. Context-aware Majhi dialectal disambiguation
"""

import os
import sys
import tempfile
import time
import wave
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Ensure root and pylib on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "pylib"))
os.environ["MPLCONFIGDIR"] = "/tmp/matplotlib_cache"
os.environ["NUMBA_CACHE_DIR"] = "/tmp/numba_cache"

from architecture2.indicconformer_engine import IndicConformerSTTEngine
from architecture2.script_adapter import ScriptAdapter
from architecture3.majhi_disambiguator import MajhiDisambiguator
from language.kenlm_ranker import KenLMRanker
from language.shahmukhi_normalizer import ShahmukhiNormalizer, normalize_shahmukhi
from stt.base import STTEngine, STTHypothesis, STTResult


class RescoredIndicConformerEngine(STTEngine):
    """Architecture 3: Language-Model Rescored & Context-Aware IndicConformer Engine."""

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        base_indic_engine: Optional[IndicConformerSTTEngine] = None,
        kenlm_ranker: Optional[KenLMRanker] = None,
        script_adapter: Optional[ScriptAdapter] = None,
        disambiguator: Optional[MajhiDisambiguator] = None,
        normalizer: Optional[ShahmukhiNormalizer] = None,
        alpha: float = 1.0,     # ASR acoustic weight
        beta: float = 0.35,     # LM score weight
        gamma: float = 0.25,    # Dialectal prior weight
        device: Optional[str] = None,
    ):
        self.device = device or "cpu"
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma

        # 1. Base IndicConformer ASR Engine
        if base_indic_engine is not None:
            self.indic_engine = base_indic_engine
        else:
            self.indic_engine = IndicConformerSTTEngine(
                checkpoint_path=checkpoint_path,
                decoder_type="rnnt",
                device=self.device,
            )

        # 2. Script Adapter
        self.script_adapter = script_adapter or ScriptAdapter()

        # 3. KenLM Ranker
        self.kenlm_ranker = kenlm_ranker or KenLMRanker(
            asr_weight=self.alpha,
            lm_weight=self.beta,
            character_level=True,
        )

        # 4. Majhi Dialectal Disambiguator
        self.disambiguator = disambiguator or MajhiDisambiguator()

        # 5. Normalizer
        self.normalizer = normalizer or ShahmukhiNormalizer()

    def transcribe(self, audio: Union[str, bytes]) -> STTResult:
        """Execute full Architecture 3 rescoring pipeline on audio input."""
        t_start = time.perf_counter()

        temp_wav = None
        if isinstance(audio, bytes):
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

        try:
            # Step 1: Acoustic Decoding (RNN-T Primary)
            t0_rnnt = time.perf_counter()
            self.indic_engine.set_decoder("rnnt")
            rnnt_res = self.indic_engine.model.transcribe(
                audio=[wav_path], language_id="pa", return_hypotheses=True, verbose=False
            )
            t1_rnnt = time.perf_counter()

            rnnt_raw_gurmukhi = rnnt_res[0][0].text if (rnnt_res and rnnt_res[0]) else ""
            rnnt_score = float(rnnt_res[0][0].score) if (rnnt_res and rnnt_res[0] and hasattr(rnnt_res[0][0], "score")) else -1.0

            # Step 2: Acoustic Decoding (CTC Auxiliary for fast alignment verification)
            t0_ctc = time.perf_counter()
            self.indic_engine.set_decoder("ctc")
            ctc_res = self.indic_engine.model.transcribe(
                audio=[wav_path], language_id="pa", return_hypotheses=True, verbose=False
            )
            t1_ctc = time.perf_counter()

            ctc_raw_gurmukhi = ctc_res[0][0].text if (ctc_res and ctc_res[0]) else ""
            ctc_score = float(ctc_res[0][0].score) if (ctc_res and ctc_res[0] and hasattr(ctc_res[0][0], "score")) else -1.5

            # Step 3: Script Adaptation (Gurmukhi -> Shahmukhi)
            t0_adapt = time.perf_counter()
            rnnt_shahmukhi = self.script_adapter.convert(rnnt_raw_gurmukhi)
            ctc_shahmukhi = self.script_adapter.convert(ctc_raw_gurmukhi)
            t1_adapt = time.perf_counter()

            # Step 4: Candidate Lattice Construction
            candidates_pool: List[Dict[str, Any]] = [
                {
                    "source": "rnnt_raw",
                    "text": rnnt_shahmukhi,
                    "asr_score": rnnt_score,
                },
                {
                    "source": "ctc_raw",
                    "text": ctc_shahmukhi,
                    "asr_score": ctc_score,
                },
            ]

            # Generate disambiguated and normalized candidates
            rnnt_refined = self.disambiguator.refine(rnnt_shahmukhi)
            ctc_refined = self.disambiguator.refine(ctc_shahmukhi)

            if rnnt_refined != rnnt_shahmukhi:
                candidates_pool.append({
                    "source": "rnnt_refined",
                    "text": rnnt_refined,
                    "asr_score": rnnt_score + 0.1,  # minor confidence bonus
                })

            if ctc_refined != ctc_shahmukhi:
                candidates_pool.append({
                    "source": "ctc_refined",
                    "text": ctc_refined,
                    "asr_score": ctc_score + 0.1,
                })

            # Step 5: Statistical Language Model Rescoring (KenLM Shallow Fusion)
            t0_lm = time.perf_counter()
            scored_candidates = []
            for cand in candidates_pool:
                text = cand["text"]
                asr_s = cand["asr_score"]

                # Statistical LM score
                lm_s = self.kenlm_ranker.score(text)
                
                # Context-aware Majhi dialect bigram prior
                prior_s = self.disambiguator.compute_prior_score(text)
                
                # Length normalization bonus
                length_bonus = len(text.split()) * 0.1

                # Shallow fusion formula:
                # S = alpha * ASR + beta * LM + gamma * Prior + LengthBonus
                final_score = (self.alpha * asr_s) + (self.beta * lm_s) + (self.gamma * prior_s) + length_bonus

                scored_candidates.append({
                    "source": cand["source"],
                    "text": text,
                    "asr_score": asr_s,
                    "lm_score": lm_s,
                    "prior_score": prior_s,
                    "final_score": round(final_score, 4),
                })

            # Sort descending by final score
            scored_candidates.sort(key=lambda x: x["final_score"], reverse=True)
            t1_lm = time.perf_counter()

            # Best candidate selection
            best_cand = scored_candidates[0]
            final_shahmukhi = self.normalizer.normalize(best_cand["text"])

            t_end = time.perf_counter()
            total_latency_ms = (t_end - t_start) * 1000.0

            # Build alternatives for orchestrator
            stt_alternatives = [
                STTHypothesis(
                    text=c["text"],
                    asr_score=c["final_score"],
                    confidence=max(0.0, min(1.0, 1.0 + (c["final_score"] / 20.0))),
                )
                for c in scored_candidates
            ]

            return STTResult(
                raw_text=rnnt_raw_gurmukhi,
                normalized_text=final_shahmukhi,
                confidence=0.98,
                alternatives=stt_alternatives,
                latency_ms=round(total_latency_ms, 2),
                language="pa",
                audio_duration_s=round(duration_s, 3),
                metadata={
                    "architecture": "Architecture 3 (Rescored IndicConformer + KenLM)",
                    "best_source": best_cand["source"],
                    "rnnt_latency_ms": round((t1_rnnt - t0_rnnt) * 1000.0, 2),
                    "ctc_latency_ms": round((t1_ctc - t0_ctc) * 1000.0, 2),
                    "adapt_latency_ms": round((t1_adapt - t0_adapt) * 1000.0, 2),
                    "rescore_latency_ms": round((t1_lm - t0_lm) * 1000.0, 2),
                    "rtf": round((t_end - t_start) / duration_s, 4) if duration_s > 0 else 0.0,
                    "num_candidates_evaluated": len(scored_candidates),
                    "top_candidates": scored_candidates[:3],
                },
            )

        finally:
            if temp_wav and os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except OSError:
                    pass
