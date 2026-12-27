# WinRose Farm OS

> Local-first distributed operations, closed-loop livestock genetics, and off-grid SCADA telemetry platform for **WinRose Farm** (Don Salvador Benedicto, Negros Occidental, Philippines).

📄 **Full Project Brief:** [Executive Summary](docs/EXECUTIVE_SUMMARY.md)

**Origin:** Conceived ahead of May 21, 2020; early farm operations beginning in 2022.  
**Stack:** Go · Python · Apache Kafka · PostgreSQL · TypeScript · Flutter/Dart · GCP IaC · FreeBSD/Linux Edge

---

## Repository Tree

```text
winrose-farm-os/
├── README.md
├── docs/
│   ├── EXECUTIVE_SUMMARY.md       # Full architecture, domain & milestone brief
│   ├── TECHNICAL_PAMPHLET.md      # Planned: engineering mini-book
│   ├── FEASIBILITY_STUDY.md       # Planned: technical & unit-economics feasibility
│   └── PROJECT_PLAN.md            # Planned: workflow, schedule & actuals
├── services/                      # Go telemetry ingestion & edge sync workers
├── analytics/                     # Python FCR modeling, simulations & ML modules
├── db/                            # PostgreSQL migrations & pedigree schemas
├── clients/                       # TypeScript web & Flutter/Dart offline-first UIs
└── infra/                         # GCP IaC, FreeBSD/Linux edge deployment configs

```

---

## Workflow Guardrails

1. **Zero Secrets in Git:** Never commit `.env` files, API keys, credentials, or private tokens. Keep environment templates strictly as `.env.example`.
2. **Database Integrity First:** All schema changes go through versioned PostgreSQL migrations — no ad-hoc table edits that risk losing historical livestock or telemetry records.
3. **Local-First Resilience:** Edge services and client UIs must tolerate intermittent backhaul (Starlink/hotspot dropouts) with idempotent sync retries and conflict-safe writes.
4. **Scope Separation (`v1` vs. `v2`):** Clearly tag implemented production modules separately from roadmap/blueprint specs (multi-species & 200–500 sow expansion).
5. **Small, Reviewable Commits:** Use conventional commit prefixes (`feat:`, `fix:`, `docs:`, `chore:`) and run local checks/tests before pushing to `main`.
6. **AI-Assisted Code Review:** Any AI-generated patch must be verified for correctness, edge-case handling, security boundaries, and alignment with physical farm constraints before merge.


