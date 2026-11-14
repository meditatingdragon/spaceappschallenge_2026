# 2026 NASA Space Apps Challenge — Crew Mission Health Monitoring AI Assistant

[![NASA Space Apps Challenge 2026](https://img.shields.io/badge/NASA%20Space%20Apps-2026-blue.svg)](https://www.spaceappschallenge.org/2026/challenges/health-monitoring-software/)
[![Target Stack](https://img.shields.io/badge/Stack-Nuxt%203%20%7C%20FastAPI%20%7C%20Docker-brightgreen.svg)](#system-architecture--tech-stack)
[![Cloud Deployment](https://img.shields.io/badge/Deployed%20on-Render-46E3B7.svg)](render.yaml)

> **Challenge:** [Create Health Monitoring Software for Astronauts on Space Missions](https://www.spaceappschallenge.org/2026/challenges/health-monitoring-software/)  
> **The Solution:** An autonomous, environment-aware health monitoring, clinical readiness, and conversational voice AI assistant platform for astronauts on deep space missions.

---

## Overview

During long-duration spaceflight—such as lunar exploration under the Artemis program or deep-space transit to Mars—crews face the **5 Hazards of Human Spaceflight** (NASA's **RIDGE** framework: Space Radiation, Isolation and Confinement, Distance from Earth, Altered Gravity, and Hostile Closed Environments). In deep space, real-time consultation with Earth-based flight surgeons is restricted by communication delays (up to 20–40 minutes round-trip), necessitating autonomous clinical decision-support systems.

The **Crew Mission Health Monitoring AI Assistant** provides astronauts and flight surgeons with an intelligent operational platform combining:

- **Hierarchical Mission & Crew Administration** (`Mission -> Crew -> CrewMember`)
- **Environmental Physics & ECLSS Life Support Profiling** (Thermal ranges, micrometeoroids, dust hazard, radiation, gravity, atmospheric composition)
- **Schedule Timelines with Automated Pre-Screening Triggers** (Pre-EVA clearances, critical burn screening lead-times)
- **Clinical Readiness & Scoring Engines** (EVA Clearance, Daily Vitals & SANS Detection, Fatigue & Psychomotor Vigilance)
- **Automated Anomaly Alerting & Targeted Notifications** (Evaluating metrics against personalized baselines)
- **Siri-Like Conversational Voice AI Assistant** (Hands-free voice I/O, NASA HRP grounding, proactive health screening prompts)
- **Interactive General Health Dashboard** (Time-series vital trends, readiness status badges, multi-crew monitoring)

---

## Current Application State & Key Features

### 1. Hierarchical Roster Management

- **Mission Management:** Define mission phases (LEO Station, Lunar Surface, Mars Transit), operational status, comm delay, and duration.
- **Crew Units:** Group crew members into operational units assigned to a specific mission (`Crew belongs to Mission`).
- **Crew Members (Astronauts):** Individual astronaut profiles with roles (Commander, Flight Engineer, Science Specialist, Medical Officer), callsigns, and personalized baseline vitals (`Many CrewMembers belong to a Crew`).
- **Context Inheritance:** Astronauts automatically inherit mission and ECLSS environmental parameters through their crew assignment.

### 2. Multi-Tab Mission Creation & Environmental Profiling

A guided 5-tab mission initialization wizard:

- **Tab 1: Space Environment:** Capture coordinates, ambient temperature ranges ($-180^\circ\text{C}$ to $+120^\circ\text{C}$), thermal gradients, micrometeoroid flux, regolith dust hazard index, radiation baseline ($mSv/\text{day}$), and fractional gravity ($0.0g$, $0.166g$, $0.376g$).
- **Tab 2: Mission Duration Normalizer:** Stores duration as total integer hours in the database while providing reactive bidirectional conversion to human-friendly `days` and `hours`.
- **Tab 3: Mission Tasks (Objectives):** Ordered operational milestones with role assignment, priority, duration, and execution status.
- **Tab 4: Mission Schedule & Pre-Screening Triggers:** Chronological timeline tracking Mission Elapsed Time (MET). Automatically hooks into health assessment engines to trigger mandatory pre-activity screenings (e.g., pre-EVA vitals check 12 hours prior to airlock depressurization).
- **Tab 5: ECLSS Configuration:** Cabin pressure ($kPa$), oxygen fraction ($O_2\%$), $CO_2$ partial pressure ($ppCO_2$), temperature, humidity, and closed-loop life-support descriptions.

### 3. Clinical Assessment & Scoring Engines

- **Extravehicular Activity (EVA) Readiness:** Assesses pre-breathe blood pressure, heart rate, acute sleep debt, radiation dosimeter readings, joint pain, and **sinus block / ear fullness** (preventing tympanic barotrauma during suit depressurization). Outputs `READY`, `CAUTION`, or `NOT_READY`.
- **Daily Health Assessment & SANS Detection:** Tracks daily vitals against personalized baselines. Specifically detects **Spaceflight Associated Neuro-ocular Syndrome (SANS)** symptom clustering (visual blurring combined with cephalic fluid shift / head fullness).
- **Fatigue Readiness & Psychomotor Vigilance:** Calculates sleep debt, restfulness, and subjective fatigue, integrated with an in-browser **Reaction Time Tester** benchmarked against a 250 ms psychomotor vigilance standard.

### 4. Risk Alerting & Targeted Notifications

- Real-time evaluation of submitted vitals against NASA Human Research Program (HRP) hazard categories.
- Severity classification: `NOMINAL`, `ADVISORY`, `ELEVATED`, `CRITICAL`.
- Generates unread astronaut notifications, dashboard alert banners, and triggers spoken voice warnings.

### 5. Siri-Like Conversational Voice AI Assistant

- **Hands-Free Voice I/O:** In-browser Speech-to-Text (STT) and Text-to-Speech (TTS) via the HTML5 Web Speech API, with full text fallback.
- **NASA HRP Clinical Grounding:** Answers questions on spaceflight radiation, microgravity fluid shifts, isolation, and habitat toxins.
- **Intent Routing & Navigation:** Responds conversationally to status checks (_"Am I cleared for EVA?"_, _"Check my vitals"_) and dispatches UI navigation tool actions.
- **Proactive Screening Prompts:** Automatically prompts astronauts when daily health checks are overdue or when upcoming mission timeline events require clinical clearance.

### 6. General Health Dashboard

- Centralized mission, crew, and astronaut telemetry summary.
- Dynamic multi-day trend charts for heart rate, blood pressure, glucose, temperature, and sleep.
- Visual readiness status badges, active alert feeds, and timeline pre-screening alert banners.

---

## System Architecture & Tech Stack

```text
┌─────────────────────────────────────────────────────────────┐
│                    Nuxt 3 Frontend (Port 3000)              │
│   Vue 3 · TypeScript · Pinia · Tailwind CSS · Web Speech    │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / REST (Problem Details)
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                   FastAPI Backend (Port 8000)               │
│   Python 3.11+ · Pydantic v2 · SQLAlchemy Async · Alembic   │
└──────────────────────────────┬──────────────────────────────┘
                               │ Async SQL Session
                               ▼
┌─────────────────────────────────────────────────────────────┐
│            PostgreSQL (Render) / SQLite (Local)             │
│   Missions · Profiles · Environment · Assessments · Alerts  │
└─────────────────────────────────────────────────────────────┘
```

- **Frontend:** Nuxt 3, Vue 3 Composition API, TypeScript, Pinia State Management, Tailwind CSS.
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2.0 (async), Alembic database migrations.
- **Containerization:** Multi-container Docker & Docker Compose setup with live hot-reloading.
- **Cloud Infrastructure:** Render Blueprint (`render.yaml`) hosting backend web service, frontend web service, and managed PostgreSQL.

---

## Quickstart & Running Locally

### Option 1: One-Command Startup with Docker Compose (Recommended)

Ensure [Docker](https://www.docker.com/) and Docker Compose are installed and running:

```bash
# Clone the repository
git clone https://github.com/your-org/spaceappschallenge_2026.git
cd spaceappschallenge_2026

# Build and start all services
docker compose up --build
```

- **Frontend Web UI:** [http://localhost:3000](http://localhost:3000)
- **Backend API Docs (Swagger):** [http://localhost:8000/docs](http://localhost:8000/docs)
- **Backend Health Probe:** [http://localhost:8000/healthz](http://localhost:8000/healthz)

---

### Option 2: Running Standalone Locally

#### 1. Backend Setup (FastAPI)

```bash
cd backend

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Start FastAPI development server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

#### 2. Frontend Setup (Nuxt 3)

```bash
cd frontend

# Install dependencies
npm install

# Start Nuxt development server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Project Structure

```text
.
├── Application Overview.md         # Full system overview for Google Notebooks / NotebookLM
├── docker-compose.yml              # Local multi-container Docker configuration
├── render.yaml                     # Render cloud deployment blueprint
├── backend/
│   ├── app/
│   │   ├── api/                    # FastAPI route controllers (missions, crews, assessments, etc.)
│   │   ├── assistant/              # AI dialogue engine, knowledge base, proactive prompt engine
│   │   ├── core/                   # Config, database session, lifespan management
│   │   ├── models/                 # SQLAlchemy relational ORM models
│   │   ├── schemas/                # Pydantic v2 request/response schemas
│   │   ├── scoring/                # Deterministic scoring engines (EVA, Daily, Fatigue)
│   │   └── services/               # Business logic, roster service, screening scheduler
│   ├── alembic/                    # Database migrations (001 through 005)
│   ├── tests/                      # Pytest suite
│   ├── Dockerfile                  # Python container specification
│   └── requirements.txt            # Python dependencies
└── frontend/
    ├── components/
    │   ├── assessment/             # Assessment inputs, score cards, reaction time tester
    │   ├── assistant/              # Voice assistant widget, waveform visualizer, prompt toasts
    │   ├── dashboard/              # Vital trend charts, metric summaries, roster grids
    │   ├── layout/                 # Telemetry header, navigation sidebar, badges
    │   └── mission/                # Multi-tab wizard, duration input, profile overview
    ├── composables/                # useVoiceAssistant, useMissionProfile, useApiClient, etc.
    ├── pages/                      # Nuxt 3 routes (/dashboard, /missions, /crews, /assessments)
    ├── stores/                     # Pinia reactive stores (missionCreation, rosterStore, dashboardStore)
    ├── tests/                      # Vitest component & store test suite
    ├── Dockerfile                  # Node.js container specification
    └── package.json                # Frontend dependencies & scripts
```

---

## API Summary

| Method | Endpoint                                                 | Description                                                |
| :----- | :------------------------------------------------------- | :--------------------------------------------------------- |
| `GET`  | `/healthz`                                               | System liveness probe                                      |
| `GET`  | `/readyz`                                                | Database connectivity readiness probe                      |
| `POST` | `/api/missions`                                          | Create a mission (supports standard or full 5-tab profile) |
| `GET`  | `/api/missions`                                          | List all missions                                          |
| `GET`  | `/api/missions/{id}/profile`                             | Get full environmental, ECLSS, task & schedule profile     |
| `PUT`  | `/api/missions/{id}/profile`                             | Update mission profile parameters                          |
| `GET`  | `/api/missions/{id}/tasks`                               | Get ordered mission tasks                                  |
| `GET`  | `/api/missions/{id}/schedule-events`                     | Get timeline schedule events                               |
| `POST` | `/api/missions/{id}/schedule-events/evaluate-screenings` | Trigger health screening checks against MET                |
| `POST` | `/api/crews`                                             | Create an operational crew belonging to a mission          |
| `POST` | `/api/crew-members`                                      | Create an astronaut profile belonging to a crew            |
| `GET`  | `/api/missions/{id}/roster-telemetry`                    | Aggregated crew telemetry and alert summary                |
| `POST` | `/api/assessments`                                       | Submit EVA, Daily, or Fatigue assessment; computes score   |
| `GET`  | `/api/alerts`                                            | Query active health alerts                                 |
| `POST` | `/api/assistant/chat`                                    | Conversational voice/text dialogue endpoint                |
| `GET`  | `/api/assistant/prompts`                                 | Retrieve active proactive screening reminders              |

---

## Documentation & Specifications

- [Application Overview.md](Application Overview.md) — Comprehensive technical and clinical specification formatted for upload to **Google Notebooks / NotebookLM** to ideate scenarios, generate pitch dialogues, and evaluate scientific edge cases.
- [.docs/srs/health-monitoring.md](.docs/srs/health-monitoring.md) — Software Requirements Specification for Clinical Health Monitoring and Roster Administration.
- [.docs/srs/mission-details.md](.docs/srs/mission-details.md) — Software Requirements Specification for Mission Profile and Environmental Management.
- [.docs/srs/seed-profiles-and-scenarios.md](.docs/srs/seed-profiles-and-scenarios.md) — Specification for Spaceflight Simulation Seed Profiles & Database Seeding.
- [.docs/srs/health-assessment-improvements.md](.docs/srs/health-assessment-improvements.md) — Specification for Health Assessment Improvements & Guided Vitals Collection.
- [.docs/epics/EPIC-001-health-monitoring.md](.docs/epics/EPIC-001-health-monitoring.md) — Epic specification and ticket tracking for Health Monitoring.
- [.docs/epics/EPIC-002-mission-profile-and-environment.md](.docs/epics/EPIC-002-mission-profile-and-environment.md) — Epic specification for Mission Profiles & Operational Environment.
- [.docs/epics/EPIC-003-seed-profiles-and-scenarios.md](.docs/epics/EPIC-003-seed-profiles-and-scenarios.md) — Epic specification for Spaceflight Simulation Seed Profiles & Operational Scenarios.
- [.docs/epics/EPIC-004-health-assessment-improvements.md](.docs/epics/EPIC-004-health-assessment-improvements.md) — Epic specification for Health Assessment Improvements & Guided Vitals Collection.

---

## Compliance & Disclaimer

- Grounded in NASA Human Research Program (HRP) literature, Human Research Roadmap (HRR), and Canadian Space Agency (CSA) operational medicine frameworks.
- **Hackathon Prototype Notice:** _This software is an operational prototype built for the 2026 NASA Space Apps Challenge. It provides clinical decision-support simulations and does not serve as a certified medical diagnostic device._
