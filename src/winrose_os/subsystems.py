from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class DroneMission:
    mission_id: str
    trigger_source: str  # "scada_alert" | "camera_zone" | "scheduled"
    hectare_sector: str  # "sector-1" .. "sector-5"
    battery_pct: float
    geofence_ok: bool
    abort_requested: bool = False


@dataclass(frozen=True)
class CameraAlert:
    camera_id: str
    ring_meters: int  # 10 (house-farm) or 100 (perimeter)
    event_type: str   # "motion" | "line_cross" | "offline"
    confidence: float
    local_clip_path: str


@dataclass(frozen=True)
class VehicleOverrideCommand:
    vehicle_id: str       # "atv-4seat-raphael"
    override_active: bool
    mode: str             # "NORMAL" | "GOVERNED" | "SOFT_STOP" | "LOCKOUT"
    max_speed_kph: float
    link_healthy: bool


def evaluate_drone_dispatch(mission: DroneMission) -> Dict[str, object]:
    if mission.abort_requested:
        return {"allow": False, "action": "RETURN_TO_HOME", "reason": "operator_abort"}
    if not mission.geofence_ok:
        return {"allow": False, "action": "HOLD_GROUND", "reason": "geofence_violation"}
    if mission.battery_pct < 25.0:
        return {"allow": False, "action": "DENY_LAUNCH", "reason": "low_battery"}
    return {"allow": True, "action": "DISPATCH_WAYPOINT", "reason": "nominal"}


def prioritize_camera_alerts(alerts: List[CameraAlert]) -> List[CameraAlert]:
    return sorted(
        alerts,
        key=lambda a: (a.ring_meters, -a.confidence, a.camera_id),
    )


def resolve_vehicle_state(cmd: VehicleOverrideCommand) -> Dict[str, object]:
    if not cmd.link_healthy:
        return {"state": "SOFT_STOP", "speed_cap_kph": 0.0, "enforced_by": "failsafe_link_loss"}
    if cmd.override_active:
        cap = 0.0 if cmd.mode in ("SOFT_STOP", "LOCKOUT") else min(cmd.max_speed_kph, 10.0)
        return {"state": cmd.mode, "speed_cap_kph": cap, "enforced_by": "remote_override"}
    return {"state": "NORMAL", "speed_cap_kph": cmd.max_speed_kph, "enforced_by": "local_driver"}


def score_scada_anomaly(values: List[float], latest: float) -> Dict[str, object]:
    if not values:
        return {"risk": "UNKNOWN", "z_score": 0.0, "ai_route": "queue_for_review"}
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    std = variance ** 0.5
    z = 0.0 if std == 0 else (latest - mean) / std
    if abs(z) >= 2.5:
        return {"risk": "HIGH", "z_score": round(z, 3), "ai_route": "dispatch_drone_and_alert"}
    if abs(z) >= 1.5:
        return {"risk": "MEDIUM", "z_score": round(z, 3), "ai_route": "verify_camera_ring"}
    return {"risk": "LOW", "z_score": round(z, 3), "ai_route": "log_only"}
