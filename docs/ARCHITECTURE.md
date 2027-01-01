# WinRose Farm OS Architecture

## Control & Safety Envelope
- **ATV / Dune Buggy (4-seater, Raphael):** Enforced by a **physical kill-switch and hardware governor** (no RF override). Nominal tether/control envelope: **15–20 m** from the operator station.
- **RC / Telemetry Station:** **Futaba FF-7 (or better)** shared across drone and custom farm hardware with deterministic fail-safe defaults.
- **Camera Rings:** 10 m house-farm priority ring + 100 m perimeter ring; raw video stays local on LAN/NVR.

## Comparative AI/ML Observability
- Continuously compare AI/ML baseline/predicted series against real-time SCADA and telemetry streams.
- Emit comparative analytics (`delta`, `z_score`, `drift_flag`) for visual dashboards, alert routing, and audit trails.

## Deferred Scope (NEXT AND DONT DO NOW)
- **Automation, Response, Resiliency, Maintenance & Repair (Robotic Arms, Actuators, Steppers):** Spec-only placeholder. No live actuation, closed-loop repair, or motor-drive execution is enabled in this build.

## Hybrid Cloud, Routing, Backup & BSD Security
- **BGP / Failover:** FRRouting `bgpd` / multi-WAN edge policy templates with deterministic failover and local spooling.
- **Backup & Recovery:** SHA-256 verified spools, point-in-time SQLite/snapshot exports, and restore verification gates.
- **Network & Host Security:** `pf` rulesets, Wireshark/tshark capture hygiene, GCP IAM least privilege, SIEM event schema, FreeBSD `pkg audit` / `freebsd-update` or `pkgbase`, and OpenBSD `syspatch` / `signify` / `pkg_add`.
