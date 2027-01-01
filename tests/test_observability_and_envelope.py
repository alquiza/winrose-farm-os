import unittest
from winrose_os import (
    ComparativePoint,
    compare_realtime_vs_ml,
    summarize_security_posture,
    validate_control_envelope,
)


class TestObservabilityAndEnvelope(unittest.TestCase):
    def test_comparative_analytics_detects_drift(self):
        res = compare_realtime_vs_ml(
            ComparativePoint("battery_voltage", 10.5, 13.4, 13.3, 0.2)
        )
        self.assertEqual(res["severity"], "CRITICAL")
        self.assertIn("real_time", res["visual_series"])

    def test_no_rf_override_and_range_envelope(self):
        ok = validate_control_envelope(18.0, False, True, True, "Futaba FF-7")
        self.assertTrue(ok["compliant"])
        self.assertFalse(ok["deferred_robotics_enabled"])

        bad = validate_control_envelope(18.0, True, True, True, "Futaba FF-7")
        self.assertFalse(bad["compliant"])

    def test_security_posture_completeness(self):
        posture = summarize_security_posture([
            "bgpd_failover",
            "backup_recovery",
            "pf_firewall",
            "wireshark_audit",
            "gcp_iam",
            "siem_forwarding",
            "freebsd_pkg_audit",
            "openbsd_signify_syspatch",
        ])
        self.assertTrue(posture["ready"])


if __name__ == "__main__":
    unittest.main()
