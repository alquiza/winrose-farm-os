import json
import sys
from winrose_os import TelemetryEvent, TelemetryLedger


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: ingest_jsonl.py <path.jsonl>", file=sys.stderr)
        return 2
    ledger = TelemetryLedger()
    events = []
    with open(sys.argv[1], "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            events.append(
                TelemetryEvent(
                    event_id=obj["event_id"],
                    pen_id=obj["pen_id"],
                    metric=obj["metric"],
                    value=float(obj["value"]),
                    timestamp_utc=obj["timestamp_utc"],
                )
            )
    summary = ledger.ingest_batch(events)
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

