"""Mock STT Provider for Testing and Continuous Integration."""

import time
from typing import List, Optional, Union
from stt.base import STTEngine, STTResult, STTHypothesis


class MockSTTEngine(STTEngine):
    """Deterministic mock STT engine for unit testing and offline development."""

    def __init__(self, predefined_text: str = "تسی کی کر رہے او؟", alternatives: Optional[List[str]] = None):
        self.predefined_text = predefined_text
        self.alternatives = alternatives or ["تو سی کی کر رہے او؟", "تسی کی کر رہے او؟"]

    def transcribe(self, audio: Union[str, bytes]) -> STTResult:
        start_time = time.time()
        time.sleep(0.01)  # Simulate 10ms processing

        hypotheses = [
            STTHypothesis(text=self.predefined_text, asr_score=-0.2, confidence=0.95)
        ]
        for alt in self.alternatives:
            if alt != self.predefined_text:
                hypotheses.append(STTHypothesis(text=alt, asr_score=-0.5, confidence=0.80))

        latency_ms = (time.time() - start_time) * 1000.0

        return STTResult(
            raw_text=self.predefined_text,
            confidence=0.95,
            alternatives=hypotheses,
            latency_ms=round(latency_ms, 2),
            language="ur",
            audio_duration_s=2.5,
        )
