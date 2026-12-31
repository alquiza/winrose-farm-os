import unittest
from winrose_os import TelemetryEvent, TelemetryLedger, validate_event


class TestTelemetryUnit(unittest.TestCase):
    def test_idempotent_replay_deduplicates(self):
        ledger = TelemetryLedger()
        ev = TelemetryEvent("evt-1", "pen-01", "feed_kg", 12.5, "2026-12-31T00:00:00Z")
        self.assertTrue(ledger.ingest(ev))
        self.assertFalse(ledger.ingest(ev))
        self.assertEqual(len(ledger.records), 1)

    def test_negative_feed_rejected(self):
        ev = TelemetryEvent("evt-2", "pen-01", "feed_kg", -1.0, "2026-12-31T00:00:00Z")
        with self.assertRaises(ValueError):
            validate_event(ev)

    def test_voltage_bounds(self):
        ev = TelemetryEvent("evt-3", "solar-1", "battery_voltage", 13.4, "2026-12-31T00:00:00Z")
        ledger = TelemetryLedger()
        self.assertTrue(ledger.ingest(ev))


if __name__ == "__main__":
    unittest.main()

