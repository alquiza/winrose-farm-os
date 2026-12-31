from dataclasses import dataclass
from typing import Dict, Iterable, List, Set


@dataclass(frozen=True)
class TelemetryEvent:
    event_id: str
    pen_id: str
    metric: str
    value: float
    timestamp_utc: str


def validate_event(event: TelemetryEvent) -> None:
    if not event.event_id.strip():
        raise ValueError("event_id is required")
    if not event.pen_id.strip():
        raise ValueError("pen_id is required")
    if event.metric == "battery_voltage" and not (0.0 <= event.value <= 60.0):
        raise ValueError(f"battery_voltage out of range: {event.value}")
    if event.metric == "feed_kg" and event.value < 0:
        raise ValueError(f"feed_kg cannot be negative: {event.value}")


class TelemetryLedger:
    def __init__(self) -> None:
        self._seen_ids: Set[str] = set()
        self.records: List[TelemetryEvent] = []

    def ingest(self, event: TelemetryEvent) -> bool:
        validate_event(event)
        if event.event_id in self._seen_ids:
            return False
        self._seen_ids.add(event.event_id)
        self.records.append(event)
        return True

    def ingest_batch(self, events: Iterable[TelemetryEvent]) -> Dict[str, int]:
        accepted = 0
        duplicates = 0
        for ev in events:
            if self.ingest(ev):
                accepted += 1
            else:
                duplicates += 1
        return {"accepted": accepted, "duplicates": duplicates, "total": len(self.records)}

