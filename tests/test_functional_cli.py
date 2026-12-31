import json
import os
import subprocess
import sys
import tempfile
import unittest


class TestFunctionalCli(unittest.TestCase):
    def test_cli_ingest_and_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            infile = os.path.join(tmp, "events.jsonl")
            rows = [
                {"event_id": "e1", "pen_id": "pen-1", "metric": "feed_kg", "value": 4.2, "timestamp_utc": "2026-12-31T01:00:00Z"},
                {"event_id": "e1", "pen_id": "pen-1", "metric": "feed_kg", "value": 4.2, "timestamp_utc": "2026-12-31T01:00:00Z"},
            ]
            with open(infile, "w", encoding="utf-8") as f:
                for r in rows:
                    f.write(json.dumps(r) + "\n")

            env = os.environ.copy()
            env["PYTHONPATH"] = os.path.abspath("src")
            proc = subprocess.run(
                [sys.executable, "scripts/ingest_jsonl.py", infile],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            payload = json.loads(proc.stdout.strip())
            self.assertEqual(payload["accepted"], 1)
            self.assertEqual(payload["duplicates"], 1)


if __name__ == "__main__":
    unittest.main()

