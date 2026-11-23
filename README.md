# A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)

### NASA Space Apps Challenge 2026

[![NASA Space Apps Challenge 2026](https://img.shields.io/badge/NASA%20Space%20Apps-2026-blue.svg)](https://www.spaceappschallenge.org/2026/challenges/health-monitoring-software/)
[![Target Stack](https://img.shields.io/badge/Stack-Nuxt%203%20%7C%20FastAPI%20%7C%20Docker-brightgreen.svg)](#system-architecture--tech-stack)
[![Cloud Deployment](https://img.shields.io/badge/Deployed%20on-Render-46E3B7.svg)](render.yaml)

> **Challenge:** [Create Health Monitoring Software for Astronauts on Space Missions](https://www.spaceappschallenge.org/2026/challenges/health-monitoring-software/)  
> **The Solution:** **A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)** — An autonomous, environment-aware health monitoring, clinical readiness, and conversational voice AI assistant platform for astronauts on deep space exploration missions.

---

## Overview

During long-duration spaceflight—such as lunar exploration under the Artemis campaign or deep-space transit to Mars—crews face the **5 Hazards of Human Spaceflight** (NASA's **RIDGE** framework: Space Radiation, Isolation and Confinement, Distance from Earth, Altered Gravity, and Hostile Closed Environments). In deep space, real-time consultation with Earth-based flight surgeons is restricted by communication delays (up to 20–40 minutes round-trip), necessitating autonomous clinical decision-support systems.

**A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)** provides astronauts and flight surgeons with an intelligent operational platform combining:

- **Hierarchical Mission & Crew Administration** (`Mission -> Crew -> CrewMember`)
- **Environmental Physics & ECLSS Life Support Profiling** (Thermal ranges, micrometeoroids, dust hazard, radiation, gravity, atmospheric composition)
- **Schedule Timelines with Automated Pre-Screening Triggers** (Pre-EVA clearances, critical burn screening lead-times)
- **Clinical Readiness & Scoring Engines** (EVA Clearance, Daily Vitals & SANS Detection, Fatigue & Psychomotor Vigilance)
- **NASA ARCHeR Wearable Actigraphy & Real-Time Telemetry Ecosystem** (Continuous PPG streams, sleep fragmentation, sleep epoch gauges, and vital trend overlays)
- **Hands-Free Conversational Voice AI Assistant** (In-page dictation across all assessments, compound vital NLP extraction, multi-turn checkups, voice-triggered submissions)
- **Dynamic Secondary Clinical Protocols** (SANS Ocular Pressure, Respiratory Irritation, Orthostatic Intolerance, Musculoskeletal Joint ROM & Ultrasound)
- **Interactive Anatomical Body Mapping & Reaction Time Testing** (SVG body mapper, in-browser reaction time tester benchmarked against 250 ms)
- **Spaceflight Scenario Simulation & Seeding** (Operational crises showcase, telemetry stream simulator, automated database seeding)
- **Automated Anomaly Alerting & Targeted Notifications** (Evaluating metrics against personalized baselines)

---

## Current Application State & Key Features

### 1. Hierarchical Roster Management

- **Mission Management:** Define mission phases (LEO Station, Lunar Orbit, Lunar Surface, Mars Transit, Mars Surface), operational status, comm delay, and duration.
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

- **Extravehicular Activity (EVA) Readiness:** Assesses pre-breathe blood pressure, heart rate, acute 24h/48h sleep debt, radiation dosimeter readings, joint pain, and **sinus block / ear fullness** (preventing tympanic barotrauma during suit depressurization to 4.3 psi). Outputs `READY`, `CAUTION`, or `NOT_READY`.
- **Daily Health Assessment & SANS Detection:** Tracks daily vitals against personalized baselines. Specifically detects **Spaceflight Associated Neuro-ocular Syndrome (SANS)** symptom clustering (visual blurring combined with cephalic fluid shift / head fullness).
- **Fatigue Readiness & Psychomotor Vigilance:** Calculates sleep debt, restfulness, and subjective fatigue, integrated with an in-browser **Reaction Time Tester** benchmarked against a 250 ms psychomotor vigilance standard.

### 4. Hands-Free Conversational Voice AI Assistant

- **In-Page Voice Dictation Controllers:** Embedded `[ 🎙 Voice Dictation ]` toggle buttons in the Section 1 headers across `daily.vue`, `eva.vue`, and `fatigue.vue`, featuring animated red pulsing listening indicators and 2-second emerald/purple field highlight rings.
- **Compound Speech Extraction Engine:** Parses unconstrained natural language speech into structured biometrics (HR, BP, sleep hours, dosimeter readings, barotrauma, joint pain, and reaction latency).
- **Multi-Turn Checkup Protocols:** Guided conversational wizards walking astronauts through Daily Health, EVA Pre-Breathe, and Fatigue Alertness screenings.
- **Hands-Free Voice Submission:** Voice-activated command execution to evaluate and submit assessments without touching keyboard or mouse.
- **Auditory Verification:** Synthesized dual-tone Web Audio chimes (C5 $\rightarrow$ E5) and SpeechSynthesis verbal readouts.
- **NASA HRP Clinical Grounding:** Answers questions on spaceflight radiation, microgravity fluid shifts, isolation, and habitat toxins with proactive health reminders.

### 5. Dynamic Secondary Clinical Protocols & Interactive Mapping

- **SANS Ocular Protocol:** Bilateral rebound tonometry IOP ($mmHg$), near visual acuity, and Amsler grid scotoma screening.
- **Respiratory Protocol:** Arterial oxygen saturation ($SpO_2\%$), respiratory rate, and perfusion index.
- **Orthostatic Protocol:** Supine vs standing tilt table cardiovascular test ($\Delta HR$ and $\Delta BP$).
- **Musculoskeletal Joint Protocol:** Range of motion ($ROM\%$), circumference swelling ($\Delta cm$), and POCUS effusion ultrasound.
- **Human Body Mapper:** Interactive SVG anatomical body model for selecting localized symptoms.
- **Measurement Guide Modal:** Procedural step-by-step clinical guidance with microgravity technique tips and equipment checklists.

### 6. NASA ARCHeR Wearable Actigraphy & Real-Time Telemetry Ecosystem

- **Continuous Actigraphy & PPG Telemetry Ingestion:** Ingests actigraphy activity counts, heart rate time-series, $SpO_2$, and body temperature packets.
- **Sleep Epoch Analytics:** Calculates cumulative sleep debt, sleep efficiency percentage, micro-arousals, and sleep stage distributions.
- **Interactive Visualizations:** Circular Sleep Epoch Gauge and multi-day Vital Trend Charts with actigraphy overlays.
- **Telemetry Stream Simulator:** In-browser modal to inject live nominal, fatigue, and distress telemetry streams for testing.

### 7. Simulation Scenarios & Database Seeding

- **Scenario Showcase Catalog:** Pre-configured clinical operational crisis scenarios (Artemis Lunar Base EVA, Mars Transit Solar Flare, SANS Cascade, Trajectory Burn Fatigue, ECLSS Scrubber Failure).
- **One-Click Baseline Auto-Fill:** Instantly populates nominal telemetry baselines for rapid testing.

### 8. General Health Dashboard & Risk Alerting

- Centralized mission, crew, and astronaut telemetry summary.
- Real-time evaluation of vitals against NASA HRP hazard categories (`RADIATION`, `ALTERED_GRAVITY`, `SANS_NEURO_OCULAR`, `ISOLATION_CONFINEMENT`, `HOSTILE_CLOSED_ENVIRONMENT`, `CARDIOVASCULAR`, `COGNITIVE_PERFORMANCE`).
- Multi-severity classifications: `NOMINAL`, `ADVISORY`, `ELEVATED`, `CRITICAL`.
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
│   Actigraphy · Sleep Epochs · Telemetry Packets             │
└─────────────────────────────────────────────────────────────┘
```

- **Frontend:** Nuxt 3, Vue 3 Composition API, TypeScript, Pinia State Management, Tailwind CSS, Lucide icons, Web Speech API, Web Audio API.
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
├── AGENTS.md                       # Root architecture rules & guidelines
├── docker-compose.yml              # Local multi-container Docker configuration
├── render.yaml                     # Render cloud deployment blueprint
├── backend/
│   ├── app/
│   │   ├── api/                    # FastAPI controllers (missions, crews, assessments, telemetry, scenarios)
│   │   ├── assistant/              # Voice dialogue engine, vital NLP extractors, knowledge base
│   │   ├── core/                   # Config, database engine, lifecycle management
│   │   ├── models/                 # SQLAlchemy models (roster, mission profile, telemetry, alerts)
│   │   ├── schemas/                # Pydantic v2 validation models
│   │   ├── scoring/                # Deterministic scoring engines (EVA, Daily/SANS, Fatigue)
│   │   └── services/               # Business logic, telemetry ingestion, alert dispatch, scenario seeding
│   ├── alembic/                    # Database migrations (001 through 008)
│   ├── tests/                      # Pytest suite
│   ├── Dockerfile                  # Python container specification
│   └── requirements.txt            # Python dependencies
└── frontend/
    ├── components/
    │   ├── assessment/             # Assessment inputs, paired BP fields, score cards, reaction time tester
    │   │   └── protocols/          # Secondary clinical panels (Ocular, Respiratory, Orthostatic, Joint)
    │   ├── assistant/              # Voice assistant widget, waveform visualizer, prompt toasts
    │   ├── dashboard/              # Vital trend charts, sleep epoch gauge, roster status grids
    │   ├── layout/                 # Telemetry header, navigation sidebar, badges
    │   ├── mission/                # Multi-tab wizard, duration input, profile overview
    │   └── simulation/             # Telemetry stream simulator modal, scenario showcase modal
    ├── composables/                # useVoiceAssistant, useAssessments, useTelemetry, useApiClient, etc.
    ├── pages/                      # Nuxt 3 routes (/dashboard, /missions, /crews, /assessments)
    ├── stores/                     # Pinia reactive stores (rosterStore, dashboardStore, telemetryStore)
    ├── tests/                      # Vitest component & store test suite
    ├── Dockerfile                  # Node.js container specification
    └── package.json                # Frontend dependencies & scripts
```

---

## API Summary

| Method | Endpoint                                                 | Description                                                   |
| :----- | :------------------------------------------------------- | :------------------------------------------------------------ |
| `GET`  | `/healthz`                                               | System liveness probe                                         |
| `GET`  | `/readyz`                                                | Database connectivity readiness probe                         |
| `POST` | `/api/missions`                                          | Create a mission (supports standard or full 5-tab profile)    |
| `GET`  | `/api/missions`                                          | List all missions                                             |
| `GET`  | `/api/missions/{id}/profile`                             | Get full environmental, ECLSS, task & schedule profile        |
| `PUT`  | `/api/missions/{id}/profile`                             | Update mission profile parameters                             |
| `GET`  | `/api/missions/{id}/tasks`                               | Get ordered mission tasks                                     |
| `GET`  | `/api/missions/{id}/schedule-events`                     | Get timeline schedule events                                  |
| `POST` | `/api/missions/{id}/schedule-events/evaluate-screenings` | Trigger health screening checks against MET                   |
| `POST` | `/api/crews`                                             | Create an operational crew belonging to a mission             |
| `POST` | `/api/crew-members`                                      | Create an astronaut profile belonging to a crew               |
| `GET`  | `/api/missions/{id}/roster-telemetry`                    | Aggregated crew telemetry and alert summary                   |
| `POST` | `/api/assessments/daily`                                 | Submit Daily Health assessment with secondary protocols       |
| `POST` | `/api/assessments/eva`                                   | Submit EVA Readiness clearance assessment                     |
| `POST` | `/api/assessments/fatigue`                               | Submit Fatigue Readiness assessment                           |
| `POST` | `/api/telemetry/stream`                                  | Ingest real-time actigraphy/PPG telemetry packet              |
| `GET`  | `/api/telemetry/actigraphy/summary`                      | Query latest sleep epoch summary and metrics                  |
| `GET`  | `/api/telemetry/trends`                                  | Time-series telemetry trends for charts                       |
| `GET`  | `/api/telemetry/preset/{crew_member_id}`                 | Retrieve nominal baseline telemetry preset                    |
| `GET`  | `/api/scenarios/catalog`                                 | List pre-configured operational spaceflight scenarios         |
| `POST` | `/api/scenarios/trigger/{scenario_id}`                   | Trigger a simulation scenario and inject state                |
| `GET`  | `/api/alerts`                                            | Query active health alerts                                    |
| `POST` | `/api/assistant/chat`                                    | Conversational voice/text dialogue endpoint with tool actions |
| `GET`  | `/api/assistant/prompts`                                 | Retrieve active proactive screening reminders                 |

---

## Documentation & References, SI Use

- Google Notebooks was used to sift through NASA sources related to health diagnosis and screening.
- [AGENTS.md](AGENTS.md) — Root repository architecture, features, and engineering guidelines.
- [backend/AGENTS.md](backend/AGENTS.md) — Backend sub-repository architecture, database migrations, and scoring engines.
- [frontend/AGENTS.md](frontend/AGENTS.md) — Frontend sub-repository architecture, composables, stores, and UI conventions.
- [Google Antigravity](https://antigravity.google/) was used to develop this codebase.

---

## Compliance & Disclaimer

- Grounded in NASA Human Research Program (HRP) literature, Human Research Roadmap (HRR), and Canadian Space Agency (CSA) operational medicine frameworks.
- **Hackathon Prototype Notice:** _This software is an operational prototype built for the 2026 NASA Space Apps Challenge. It provides clinical decision-support simulations and does not serve as a certified medical diagnostic device._

## Screenshots

### 1. Operational Telemetry & Health Monitoring Dashboard
Overview of crew health status, Mission Elapsed Time (MET), active clinical alerts, baseline metrics, and quick action triage.

![Operational Telemetry & Health Monitoring Dashboard](screenshots/dashboard.png)

---

### 2. NASA ARCHeR Wearable Telemetry & Vital Trends
Continuous photoplethysmography (PPG) vitals tracking, actigraphy sleep epoch analysis (deep/light/REM sleep debt), and multi-day telemetry trend overlays.

![NASA ARCHeR Wearable Telemetry & Vital Trends](screenshots/vitals_archer_data.png)

---

### 3. Mission Environmental Physics & Conversational Voice AI Assistant
Multi-tab mission creation and environmental physics configuration (radiation baseline, microgravity, ECLSS atmospheric balance) alongside the hands-free conversational voice AI assistant.

![Mission Environmental Physics & Conversational Voice AI Assistant](screenshots/mission_parameters_astra_ai.png)

---

### 4. Daily Clinical Health Assessment & SANS Screening
Daily health assessment protocol evaluating vital signs against personalized baselines, Spaceflight Associated Neuro-ocular Syndrome (SANS) symptom cluster detection, and interactive anatomical body mapping.

![Daily Clinical Health Assessment & SANS Screening](screenshots/daily_assessment.png)

---

### 5. Extravehicular Activity (EVA) Readiness Clearance
Deterministic EVA clearance scoring engine assessing pre-breathe vitals, tympanic middle-ear pressure equalization, cumulative radiation dosimeter readings, and musculoskeletal joint mobility.

![Extravehicular Activity (EVA) Readiness Clearance](screenshots/eva_clearance.png)

---

### 6. Fatigue & Cognitive Alertness Readiness
Sleep debt evaluation, subjective fatigue indexing, and interactive in-browser Psychomotor Vigilance Reaction Time testing benchmarked against a 250 ms spaceflight standard.

![Fatigue & Cognitive Alertness Readiness](screenshots/fatigue_readiness.png)

---

### 7. Spaceflight Operational Simulation Scenarios
Pre-configured clinical spaceflight simulation catalog featuring Artemis Lunar EVA, Mars Solar Particle Event, Deep Space SANS Incursion, and ECLSS Scrubber Failure scenarios.

![Spaceflight Operational Simulation Scenarios](screenshots/simulations.png)

---

### 8. Real-Time ARCHeR Wearable Actigraphy & Telemetry Stream Simulator
Interactive in-browser simulator for generating and streaming real-time nominal, fatigue, and critical distress telemetry packets directly into the scoring engines.

![Real-Time ARCHeR Actigraphy & Telemetry Stream Simulator](screenshots/archer_simulator.png)

