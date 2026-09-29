"""Latency Analytics and Percentile Calculation for HARP Conversational Agent.

Calculates median (P50), P90, P95, mean, min, and max latency statistics
from structured conversational turn logs.
"""

from typing import Any, Dict, List, Union


def compute_percentiles(values: List[float]) -> Dict[str, float]:
    """Compute summary statistics and percentiles (P50, P90, P95) for a list of values."""
    if not values:
        return {"count": 0, "mean": 0.0, "p50": 0.0, "p90": 0.0, "p95": 0.0, "min": 0.0, "max": 0.0}

    sorted_vals = sorted(values)
    n = len(sorted_vals)

    def _get_percentile(p: float) -> float:
        k = (n - 1) * p
        f = int(k)
        c = min(f + 1, n - 1)
        d = k - f
        return sorted_vals[f] + d * (sorted_vals[c] - sorted_vals[f])

    return {
        "count": n,
        "mean": round(sum(sorted_vals) / n, 2),
        "p50": round(_get_percentile(0.50), 2),
        "p90": round(_get_percentile(0.90), 2),
        "p95": round(_get_percentile(0.95), 2),
        "min": round(sorted_vals[0], 2),
        "max": round(sorted_vals[-1], 2),
    }


class LatencyTracker:
    """Tracks latency metrics across conversational turns."""

    def __init__(self):
        self.stt_latencies: List[float] = []
        self.norm_latencies: List[float] = []
        self.lm_latencies: List[float] = []
        self.llm_latencies: List[float] = []
        self.tts_latencies: List[float] = []
        self.total_latencies: List[float] = []

    def record_turn(self, turn_data: Dict[str, Any]) -> None:
        """Record latency data from an individual turn dictionary."""
        if "stt_latency_ms" in turn_data:
            self.stt_latencies.append(float(turn_data["stt_latency_ms"]))
        if "normalization_latency_ms" in turn_data:
            self.norm_latencies.append(float(turn_data["normalization_latency_ms"]))
        if "lm_latency_ms" in turn_data:
            self.lm_latencies.append(float(turn_data["lm_latency_ms"]))
        if "llm_latency_ms" in turn_data:
            self.llm_latencies.append(float(turn_data["llm_latency_ms"]))
        if "tts_latency_ms" in turn_data:
            self.tts_latencies.append(float(turn_data["tts_latency_ms"]))
        if "total_latency_ms" in turn_data:
            self.total_latencies.append(float(turn_data["total_latency_ms"]))

    def summary(self) -> Dict[str, Dict[str, float]]:
        """Return comprehensive latency statistics."""
        return {
            "stt_latency_ms": compute_percentiles(self.stt_latencies),
            "normalization_latency_ms": compute_percentiles(self.norm_latencies),
            "lm_latency_ms": compute_percentiles(self.lm_latencies),
            "llm_latency_ms": compute_percentiles(self.llm_latencies),
            "tts_latency_ms": compute_percentiles(self.tts_latencies),
            "total_turnaround_ms": compute_percentiles(self.total_latencies),
        }
