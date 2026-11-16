# Space Apps Challenge 2026 — Project Rules & Guidelines

**Challenge**: Create Health Monitoring Software for Astronauts on Space Missions  
**The Solution**: A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)  

---

## 1. System Architecture & Tech Stack

This repository is engineered as a decoupled full-stack monorepo containerized with Docker and prepared for Render cloud deployment:

- **Frontend:** Nuxt 3 (Vue 3 Composition API, TypeScript, Tailwind CSS, Pinia, Web Speech API & Web Audio API)
- **Backend:** Python 3.11+, FastAPI (asynchronous ASGI), Pydantic v2, SQLAlchemy 2.0 (async), Alembic migrations, Uvicorn
- **Persistence:** PostgreSQL (managed production) / SQLite (fast local development)
- **Containerization & Orchestration:** Multi-container `docker-compose.yml` (`http://localhost:3000` frontend, `http://localhost:8000` backend)
- **Deployment Platform:** Render (Web Services with dynamic `$PORT`, health probes `/healthz` and `/readyz`)

---

## 2. Current Features & Capabilities

### 2.1 Hierarchical Mission, Crew & Roster Management
- Strict relational hierarchy: `Mission (1) ───< (0..*) Crew (1) ───< (0..*) CrewMember`.
- **Guided 5-Tab Mission Creation & Profiling Wizard:**
  - *Tab 1: Space Environment Physics* (planetary coordinates, thermal ranges, micrometeoroid flux, regolith dust hazard index, radiation baseline, fractional gravity).
  - *Tab 2: Duration Normalizer* (stores total integer hours in database with reactive bidirectional days/hours converter).
  - *Tab 3: Mission Tasks (Objectives)* (ordered milestones with roles, estimated durations, priorities, and statuses).
  - *Tab 4: Mission Schedule Timeline & Pre-Screening Triggers* (Mission Elapsed Time timeline with automated health screening hooks prior to critical events like EVAs).
  - *Tab 5: ECLSS Configuration* (cabin nominal pressure, $O_2\%$, $ppCO_2$, temperature, humidity, and life support technologies).
- **Roster Administration:** Astronaut profiles with tactical callsigns, operational roles, mission context inheritance, and personalized physiological baseline metrics (resting heart rate, blood pressure, target sleep).

### 2.2 Clinical Health Assessments & Deterministic Scoring Engines
- **Extravehicular Activity (EVA) Readiness Clearance:**
  - Evaluates pre-breathe blood pressure, resting heart rate, cumulative 24h & 48h sleep, personal dosimeter radiation ($mSv$), middle ear pressure equalization (preventing tympanic barotrauma during suit depressurization to 4.3 psi), and joint/musculoskeletal mobility.
  - Outputs `READY`, `CAUTION`, or `NOT_READY`.
- **Daily Health Assessment & Spaceflight Pathology Screening:**
  - Evaluates daily vitals against personalized baselines (cardiovascular drift, febrile temperature, glucose tolerance, sleep debt, mood/stress).
  - Detects **Spaceflight Associated Neuro-ocular Syndrome (SANS)** symptom clustering (visual blurring paired with cephalic fluid shift / head fullness), triggering specialized clinical penalties and countermeasure alerts.
- **Fatigue Readiness & Cognitive Performance:**
  - Analyzes rest duration against baseline targets, calculates estimated sleep debt, evaluates sleep restfulness (1–10) and subjective fatigue (1–10).
  - Integrates an interactive in-browser **Psychomotor Vigilance Reaction Time Tester** benchmarked against a 250 ms spaceflight standard, penalizing latencies above 400 ms.

### 2.3 Hands-Free Conversational Voice AI Assistant
- **In-Page Voice Dictation Controllers:**
  - Embedded `[ 🎙 Voice Dictation ]` toggle buttons directly in the Section 1 header bars across `daily.vue`, `eva.vue`, and `fatigue.vue`.
  - Animated red pulsing listening indicator (`animate-pulse`) when active.
  - Reactive field auto-fill with 2-second glowing emerald/purple pulse rings.
- **Web Speech & Web Audio APIs:**
  - Speech-to-Text (STT) transcription and natural SpeechSynthesis (TTS) verbal readouts.
  - Dual-tone synthesized Web Audio confirmation chimes (C5 $\rightarrow$ E5).
- **Compound NLP Slot Extraction Engine:**
  - Extracts multi-vital sentences simultaneously for daily vitals, EVA pre-breathe metrics, and fatigue parameters.
- **Conversational Multi-Turn Checkup Wizards:**
  - Guided interactive interview state machines for Daily Health, EVA Pre-Breathe, and Fatigue Alertness.
- **Hands-Free Voice Submission:**
  - Automatically evaluates and submits assessments upon voice commands (*"Submit daily assessment"*, *"Evaluate EVA clearance"*, *"Calculate fatigue index"*).
- **NASA HRP Clinical Grounding & Proactive Prompts:**
  - Responds to spaceflight hazard inquiries and surfaces proactive visual toasts and audio alerts when assessments are overdue or pre-screening hooks trigger.

### 2.4 Dynamic Secondary Clinical Protocols
- **SANS Ocular Pressure Protocol:** Bilateral rebound tonometry IOP ($mmHg$), near visual acuity (LogMAR), and Amsler grid scotoma screening.
- **Respiratory Irritation Protocol:** Arterial oxygen saturation ($SpO_2\%$), respiratory rate ($bpm$), and perfusion index.
- **Orthostatic Intolerance Protocol:** Supine vs standing tilt table cardiovascular test ($\Delta HR$ and $\Delta BP$ evaluation).
- **Musculoskeletal Joint Protocol:** Range of motion percentage ($ROM\%$), joint circumference swelling ($\Delta cm$), and POCUS effusion detection.
- **Interactive Anatomical Human Body Mapper:** Interactive SVG body model for intuitive pinpointing of symptoms alongside quick checklist toggles.
- **Procedural Step-by-Step Measurement Guide Modal:** Illustrated guidance with microgravity technique tips and equipment checklists.

### 2.5 NASA ARCHeR Wearable Actigraphy & Real-Time Telemetry Ecosystem
- **Continuous Actigraphy & PPG Telemetry Ingestion:** Ingests actigraphy activity counts, heart rate time-series, $SpO_2$, and body temperature packets.
- **Sleep Epoch Analytics:** Calculates cumulative sleep debt, sleep efficiency percentage, micro-arousal counts, and sleep stage distributions (deep, REM, light).
- **Interactive Visualizations:** Circular Sleep Epoch Gauge and multi-day Vital Trend Charts with actigraphy overlays.
- **Real-Time Telemetry Stream Simulator:** In-browser modal to simulate live nominal, fatigue, and distress telemetry streams.

### 2.6 Spaceflight Simulation Scenarios & Seeding
- **Scenario Catalog & Showcase:** Pre-configured clinical operational scenarios (Artemis Lunar Base EVA, Mars Transit Solar Particle Event, Deep Space SANS Incursion, Trajectory Burn Fatigue, ECLSS Scrubber Failure).
- **Automated Seeding CLI:** Automated PostgreSQL/SQLite seeding with nominal baselines and realistic scenario astronaut profiles.

### 2.7 Automated Alerting & Notification Dispatcher
- Real-time evaluation against absolute physiological thresholds and personalized astronaut baselines.
- Categorized by severity: `NOMINAL`, `ADVISORY`, `ELEVATED`, `CRITICAL`.
- Tagged with NASA Human Research Program (HRP) hazard categories.
- Multi-channel delivery: interactive notification drawer, dashboard banners, and spoken audio warnings.

---

## 3. Engineering Guidelines & Constraints

### 3.1 Relative Link Standard (CRITICAL)
All markdown links between documentation files, specifications, and architecture overviews MUST strictly use relative paths (e.g., `README.md`, `frontend/AGENTS.md`, `backend/AGENTS.md`). Absolute file system paths and `file://` URLs are strictly prohibited.

### 3.2 Security & Privacy Policy (CRITICAL)
**Secrets Boundary:** Never read, inspect, print, or modify `.env` or any credentials file.
