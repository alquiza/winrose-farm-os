from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class ComparativePoint:
    metric: str
    real_time_value: float
    ml_predicted_value: float
    baseline_mean: float
    baseline_std: float


def compare_realtime_vs_ml(point: ComparativePoint) -> Dict[str, object]:
    delta = point.real_time_value - point.ml_predicted_value
    denom = point.baseline_std if point.baseline_std > 0 else 1.0
    z_drift = (point.real_time_value - point.baseline_mean) / denom
    abs_delta = abs(delta)
    if abs(z_drift) >= 2.5 or abs_delta >= max(1.0, 0.25 * max(abs(point.ml_predicted_value), 1.0)):
        severity = "CRITICAL"
    elif abs(z_drift) >= 1.5:
        severity = "WARN"
    else:
        severity = "OK"
    return {
        "metric": point.metric,
        "real_time": point.real_time_value,
        "ml_predicted": point.ml_predicted_value,
        "delta": round(delta, 4),
        "z_drift": round(z_drift, 4),
        "severity": severity,
        "visual_series": ["real_time", "ml_predicted", "baseline_mean"],
    }


def validate_control_envelope(
    distance_m: float,
    has_rf_override: bool,
    has_physical_kill_switch: bool,
    has_hardware_governor: bool,
    controller_model: str,
) -> Dict[str, object]:
    compliant = (
        0.0 <= distance_m <= 20.0
        and (not has_rf_override)
        and has_physical_kill_switch
        and has_hardware_governor
        and bool(controller_model.strip())
    )
    return {
        "compliant": compliant,
        "max_range_m": 20.0,
        "controller": controller_model,
        "deferred_robotics_enabled": False,
    }


def summarize_security_posture(controls: List[str]) -> Dict[str, object]:
    required = {
        "bgpd_failover",
        "backup_recovery",
        "pf_firewall",
        "wireshark_audit",
        "gcp_iam",
        "siem_forwarding",
        "freebsd_pkg_audit",
        "openbsd_signify_syspatch",
    }
    present = set(controls)
    missing = sorted(required - present)
    return {"ready": len(missing) == 0, "missing": missing, "count": len(present)}
