import json
import os
import subprocess
import sys
import tempfile
import unittest
from winrose_os import (
    CameraAlert,
    DroneMission,
    VehicleOverrideCommand,
    evaluate_drone_dispatch,
    prioritize_camera_alerts,
    resolve_vehicle_state,
    score_scada_anomaly,
)


class TestSubsystemsAndGcp(unittest.TestCase):
    def test_vehicle_override_and_link_loss_failsafe(self):
        lost = resolve_vehicle_state(
            VehicleOverrideCommand("atv-4seat-raphael", False, "NORMAL", 35.0, False)
        )
        self.assertEqual(lost["state"], "SOFT_STOP")
        self.assertEqual(lost["speed_cap_kph"], 0.0)

        governed = resolve_vehicle_state(
            VehicleOverrideCommand("atv-4seat-raphael", True, "GOVERNED", 35.0, True)
        )
        self.assertEqual(governed["speed_cap_kph"], 10.0)

    def test_camera_ring_priority_and_drone_gate(self):
        alerts = [
            CameraAlert("cam-100m-n", 100, "motion", 0.95, "/nvr/100n.mp4"),
            CameraAlert("cam-10m-porch", 10, "line_cross", 0.80, "/nvr/10p.mp4"),
        ]
        ordered = prioritize_camera_alerts(alerts)
        self.assertEqual(ordered[0].camera_id, "cam-10m-porch")

        blocked = evaluate_drone_dispatch(
            DroneMission("m-1", "scada_alert", "sector-3", 18.0, True, False)
        )
        self.assertFalse(blocked["allow"])

    def test_scada_ml_zscore_and_gcp_dry_run(self):
        anom = score_scada_anomaly([12.0, 12.1, 11.9, 12.0, 12.1], 16.5)
        self.assertEqual(anom["risk"], "HIGH")

        with tempfile.TemporaryDirectory() as tmp:
            spool = os.path.join(tmp, "spool.jsonl")
            out = os.path.join(tmp, "batch.jsonl")
            with open(spool, "w", encoding="utf-8") as f:
                f.write(json.dumps({"event_id": "s1", "rtsp_url": "rtsp://secret", "val": 1}) + "\n")

            env = os.environ.copy()
            env["PYTHONPATH"] = os.path.abspath("src")
            proc = subprocess.run(
                [sys.executable, "scripts/gcp_sync.py", "--spool", spool, "--out", out],
                capture_output=True,
                text=True,
                env=env,
                check=True,
            )
            report = json.loads(proc.stdout.strip())
            self.assertEqual(report["mode"], "dry_run")
            self.assertNotIn("rtsp://secret", open(out, encoding="utf-8").read())


if __name__ == "__main__":
    unittest.main()
