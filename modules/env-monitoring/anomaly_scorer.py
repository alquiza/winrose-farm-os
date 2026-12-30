from dataclasses import dataclass
from typing import Iterable, List, Tuple
import math


@dataclass(frozen=True)
class Reading:
    device_id: str
    zone: str  # "indoor" | "outdoor"
    seq_no: int
    temp_c: float
    humidity: float


def heat_stress_index(temp_c: float, humidity: float) -> float:
    """Simple bounded comfort/heat-stress proxy for edge triage."""
    return round(temp_c + 0.1 * max(0.0, humidity - 60.0), 2)


def deduplicate_readings(readings: Iterable[Reading]) -> List[Reading]:
    """Idempotent dedup keyed by (device_id, seq_no) for offline replay."""
    seen = set()
    out: List[Reading] = []
    for r in readings:
        key = (r.device_id, r.seq_no)
        if key not in seen:
            seen.add(key)
            out.append(r)
    return out


def flag_temperature_anomalies(
    baseline: List[float],
    current: List[Reading],
    z_threshold: float = 2.5,
) -> List[Tuple[Reading, float]]:
    """Baseline statistical anomaly check (fallback when cloud ML is offline)."""
    if len(baseline) < 2:
        return []
    mean = sum(baseline) / len(baseline)
    variance = sum((x - mean) ** 2 for x in baseline) / len(baseline)
    std = math.sqrt(variance)
    if std == 0:
        return []
    flagged: List[Tuple[Reading, float]] = []
    for r in current:
        z = abs(r.temp_c - mean) / std
        if z >= z_threshold:
            flagged.append((r, round(z, 2)))
    return flagged
