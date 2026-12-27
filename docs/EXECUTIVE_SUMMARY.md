# Executive Summary: `winrose-farm-os`

**Repository:** [github.com/alquiza/winrose-farm-os](https://github.com/alquiza/winrose-farm-os)  
**Owner & Architect:** Erwin L. Alquiza  
**Origin:** Conceived ahead of May 21, 2020; early farm operations beginning in 2022  
**Domain:** Edge-Resilient AgTech, Closed-Loop Livestock Genetics & Off-Grid SCADA Telemetry

---

## 1. Mission & Real-World Problem

**WinRose Farm OS** is a production-oriented, local-first distributed operations platform built to govern **WinRose Farm** — an off-grid, solar-powered closed-loop swine breeding and diversified crop farm in Brgy. Bago (Lalung), Don Salvador Benedicto, Negros Occidental, Philippines.

Unlike generic CRUD farm apps that assume constant cloud connectivity and grid power, `winrose-farm-os` is engineered from first principles around real operational constraints: intermittent satellite/hotspot backhaul, high-altitude mountain weather, strict power budgets, and biological/financial precision. Every software module maps directly to physical farm assets, measurable KPIs, and day-to-day workflows.

---

## 2. Core System Domains

* **Closed-Loop Swine Genetics & Production Engine:**  
  End-to-end lineage tracking for the farm's nucleus breeding herd — managing the F1 Landrace × Large White sow (`Jaltas-1550`), purebred KEC Duroc boar, and F2 terminal crosses (50% Duroc / 25% Landrace / 25% Large White). Tracks estrus, mating, parity histories (P1: 10 piglets; P2: 13 piglets), individual weaning weights, mortality, and real-time **Feed Conversion Ratio (FCR)** against commercial feed (Pilmico) and forage supplements (banana trunk, rice bran, corn bran, kangkong, madre de agua).

* **Diversified Crop & Propagation Ledger:**  
  Plot-level tracking for natural, chemical-free cultivation — including the 25m × 20m (surrounding the swine house-farm part of a four-hectare mountainous farm) sloped pineapple plot, citrus/coffee germination near existing root networks, grafting/marcotting milestones, and vegetable yields.

* **Off-Grid Energy & Edge SCADA Telemetry:**  
  Monitors the farm's solar power envelope (monocrystalline array, 60A MPPT charge controller, 12V/13.8V 100Ah LiFePO4 battery bank, and inverter load) with planned hardware telemetry ingestion via Orange Pi single-board computers and BeagleBone microcontrollers.

* **Financial & Unit-Economics Engine:**  
  Captures feed costs, veterinary inputs, labor, and per-kilogram production margins using rigorous input-process-output accounting governed by **Theory of Constraints (ToC)** and **Six Sigma DMAIC** principles.

---

## 3. Technical Architecture & Engineering Stack

* **Backend Services:**  
  **Go** (high-concurrency telemetry ingestion and edge sync) and **Python** (analytics, FCR modeling, and forecasting).

* **Event Streaming & Data Backbone:**  
  **Apache Kafka** for decoupled event/sensor streaming and **PostgreSQL** as the authoritative relational system of record — selected over embedded SQLite for ACID concurrency, strict foreign-key integrity across multi-generation pedigrees, and safe schema evolution.

* **Client Interfaces:**  
  **TypeScript** web dashboard and **Flutter/Dart** mobile interfaces designed for offline-first field entry in low-connectivity conditions.

* **Infrastructure & Governance:**  
  **GCP** Infrastructure as Code, **Git/GitHub** terminal-driven workflows, and containerized local-first deployment compatible with self-hosted **FreeBSD (ZFS/Jails/Bhyve)** and Linux edge nodes.

---

## 4. Engineering Philosophy & AI-Assisted Development Fit

`winrose-farm-os` is not a tutorial, template, or toy project — it is an actively evolving, domain-rich distributed system built iteratively in the terminal. That makes it an ideal testbed for evaluating AI coding assistants across realistic engineering challenges:

* Multi-service API contracts and schema migrations without losing historical livestock or telemetry records.
* Offline-first synchronization, conflict resolution, and fault-tolerant retry logic.
* Translating physical engineering constraints (power budgets, FCR math, genetic ratios) into clean, testable code.
* Strict code-quality evaluation — comparing competing AI-generated patches on correctness, maintainability, security boundaries, and architectural trade-offs.

---

## 5. Immediate Next Milestones

1. Harden telemetry ingestion schemas and local-to-cloud sync workers for intermittent Starlink connectivity.
2. Expand automated unit and integration test suites across FCR, breeding-cycle, and power-budget calculations.
3. Implement CI/CD checks, clean environment separation (zero secrets in Git), and role-based access boundaries for farm operators.
4. Integrate real-time anomaly alerts for solar battery drawdown, feed stock thresholds, and farrowing/weaning schedules.

