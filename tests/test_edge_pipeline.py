import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "modules" / "env-monitoring"))
sys.path.insert(0, str(ROOT / "ai-ml" / "edge_pipeline"))

import anomaly_scorer as scorer
import drift_monitor as drift


class EdgePipelineTests(unittest.TestCase):
    def test_dedup_and_anomaly(self):
        readings = [
            scorer.Reading("node-1", "indoor", 1, 29.0, 75.0),
            scorer.Reading("node-1", "indoor", 1, 29.0, 75.0),
            scorer.Reading("node-1", "indoor", 2, 41.0, 80.0),
        ]
        deduped = scorer.deduplicate_readings(readings)
        self.assertEqual(len(deduped), 2)
        flagged = scorer.flag_temperature_anomalies([28.0, 29.0, 28.5, 29.5], deduped, z_threshold=2.0)
        self.assertEqual(len(flagged), 1)
        self.assertEqual(flagged[0][0].seq_no, 2)

    def test_thi_and_schema(self):
        thi = drift.compute_thi(30.0, 75.0)
        self.assertGreater(thi, 75.0)
        schema = json.loads((ROOT / "iot" / "edge_gateway" / "device_contract.schema.json").read_text())
        self.assertIn("device_id", schema["required"])


if __name__ == "__main__":
    unittest.main()
