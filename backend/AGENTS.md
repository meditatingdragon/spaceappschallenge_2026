# Backend Sub-Repository Guidelines

## 1. Overview
This sub-repository contains the FastAPI backend web application for **A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)** (NASA Space Apps Challenge 2026). It powers clinical health scoring, environmental profiling, real-time actigraphy/PPG telemetry ingestion, conversational voice AI dialogue, automated risk alerting, and database seeding.

---

## 2. Tech Stack & Architecture
- **Framework:** Python 3.11+, FastAPI (asynchronous ASGI), Pydantic v2, Uvicorn
- **ORM & Database:** SQLAlchemy 2.0 (async engine), PostgreSQL (production) / SQLite (local fast dev)
- **Migrations:** Alembic (`backend/alembic/versions/` migrations 001 through 008)
- **Containerization:** Docker containerized (`docker compose up`)
- **Deployment Platform:** Render (Web Service with dynamic `$PORT`, health probes `/healthz` and `/readyz`)

---

## 3. Database & Migration Guidelines
- **Alembic Exclusivity:** All schema definitions and table alterations must use Alembic migration scripts. Never create or mutate tables directly in application code without an accompanying migration.
- **Migration Storage:** Store in `backend/alembic/versions/` with explicit numbering and descriptive names (e.g., `006_create_telemetry_and_actigraphy_tables.py`, `008_add_mission_met_fields.py`). Every migration must provide robust `upgrade()` and `downgrade()` functions.
- **Container Lifecycle:** Migrations are applied automatically upon container startup via `alembic upgrade head` before Uvicorn starts (`docker-entrypoint.sh`).

---

## 4. Backend Subsystems & Architecture

### 4.1 Relational Domain Models (`app/models/`)
- **Roster & Hierarchy:** `Mission`, `Crew`, `CrewMember` adhering strictly to `Mission (1) ───< (0..*) Crew (1) ───< (0..*) CrewMember`.
- **Mission Profiling:** `MissionProfile`, `SpaceEnvironment`, `MissionTask`, `ScheduleEvent` supporting the atomic 5-tab profiling engine and Mission Elapsed Time (MET) schedule hooks.
- **Clinical Telemetry & Assessments:** `HealthAssessment`, `HealthAlert`, `Notification`.
- **Actigraphy & Time-Series:** `SleepEpochSummary`, `TelemetryStreamPacket` supporting NASA ARCHeR actigraphy, sleep fragmentation, and PPG telemetry.
- **Conversational Assistant State:** `AssistantTurn` tracking user queries, assistant replies, and executed tool actions.

### 4.2 Deterministic Clinical Scoring Engines (`app/scoring/`)
- **`eva_engine.py`:** Pre-breathe cardiovascular evaluation (BP, HR), cumulative 24h/48h sleep, dosimeter radiation limits, middle ear sinus barotrauma screening, musculoskeletal joint pain, and secondary joint ROM / respiratory protocols.
- **`daily_engine.py`:** Longitudinal vitals monitoring against personalized baselines, febrile/infection checks, and Spaceflight Associated Neuro-ocular Syndrome (SANS) symptom clustering (visual blur + cephalic fullness).
- **`fatigue_engine.py`:** Objective sleep debt calculation, actigraphy micro-arousals, sleep efficiency penalties, subjective fatigue strain, and psychomotor vigilance reaction latency (>400 ms penalty).

### 4.3 Conversational Voice AI Subsystem (`app/assistant/`)
- **`vital_extractor.py`:** Multi-entity compound natural language slot extraction for:
  - Daily Vitals (HR, BP, temp, glucose, sleep, mood, symptoms).
  - EVA Vitals (pre-EVA HR, BP, 24h/48h sleep, dosimeter mSv, affirmative/negative sinus equalization and joint pain).
  - Fatigue Vitals (sleep logged, sleep quality 1–10, subjective fatigue 1–10, reaction latency ms).
- **`dialogue_engine.py`:**
  - Conversational state machines orchestrating multi-turn guided checkups for Daily Health, EVA Pre-Breathe, and Fatigue Alertness.
  - Hands-free submission intent routing (`SUBMIT_ASSESSMENT`, `SUBMIT_EVA_ASSESSMENT`, `SUBMIT_FATIGUE_ASSESSMENT`).
  - NASA HRP hazard knowledge retrieval and clinical guidance integration.
- **`schemas/assistant.py`:** Pydantic v2 schemas for chat requests, tool action payloads, and proactive prompt definitions.

### 4.4 Real-Time Telemetry & Seeding Services (`app/services/`)
- **`telemetry_service.py`:** Ingests actigraphy packets, calculates sleep epoch aggregates, and returns multi-day time-series telemetry trends.
- **`alert_service.py`:** Evaluates biometrics against HRP hazard thresholds and dispatches multi-channel alerts.
- **`scenario_seed_service.py`:** Manages realistic spaceflight simulation scenarios (Artemis Base Camp, Mars Transit, SPE Solar Flare, SANS Cascade, ECLSS Failure) and handles database seeding.

---

## 5. Engineering Guidelines & Conventions

### 5.1 API Design & Standards
- Mount modular routers in `backend/app/api/` with clear URL prefixes (`/api/missions`, `/api/crews`, `/api/crew-members`, `/api/assessments`, `/api/telemetry`, `/api/assistant`, `/api/scenarios`, `/api/alerts`).
- Enforce strict Pydantic v2 request and response models with explicit validation bounds (`ge`, `le`).
- Standardize error handling adhering to RFC 7807 problem details payloads.
- Always provide `/healthz` (liveness) and `/readyz` (database connectivity readiness) endpoints for Render probes.

### 5.2 Testing Strategy
- Unit and integration tests reside in `backend/tests/`.
- Use `pytest` with `pytest-asyncio` and `httpx.AsyncClient` for asynchronous endpoint testing.
- Maintain test coverage across scoring algorithms, slot extractors, dialogue state machines, and Alembic migrations.

---

## 6. Security & Privacy Policy
**Secrets Boundary:** Never read, inspect, print, or modify `.env` or any credentials file.
