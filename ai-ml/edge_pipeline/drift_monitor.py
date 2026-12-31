"""Edge drift & heat-stress scoring scaffold for WinRose Farm OS."""
from dataclasses import dataclass
from typing import List


@dataclass
class TelemetryPoint:
    device_id: str
    zone: str
    seq_no: int
    temp_c: float
    humidity: float


def compute_thi(temp_c: float, rh: float) -> float:
    return round((1.8 * temp_c + 32.0) - ((0.55 - 0.0055 * rh) * (1.8 * temp_c - 26.0)), 2)


def detect_drift(values: List[float], threshold: float = 3.5) -> List[int]:
    if len(values) < 3:
        return []
    mean = sum(values) / len(values)
    return [i for i, v in enumerate(values) if abs(v - mean) >= threshold]
