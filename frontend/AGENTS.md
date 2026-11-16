# Frontend Sub-Repository Guidelines

## 1. Overview
This sub-repository contains the frontend web application for **A.S.T.R.A. (Autonomous Spaceflight Telehealth & Readiness Assistant)** (NASA Space Apps Challenge 2026). It delivers an intuitive, responsive, and accessible telemetry dashboard, guided multi-tab mission profiling, interactive clinical assessment workflows with hands-free voice dictation, wearable actigraphy visualizations, and spaceflight simulation tools.

---

## 2. Tech Stack & Architecture
- **Framework:** Nuxt 3 (Vue 3, TypeScript, SSR/SPA modes)
- **Styling:** Tailwind CSS, custom spaceflight color palette (`space-bg`, `space-surface`, `space-border`), Lucide Vue Next icons
- **State Management:** Pinia stores (`rosterStore`, `dashboardStore`, `missionCreationStore`, `telemetryStore`) and Vue 3 `useState` composables
- **Voice / Audio Subsystem:**
  - HTML5 Web Speech API (`webkitSpeechRecognition` & `SpeechSynthesis`)
  - Web Audio API synthesized dual-tone confirmation chimes (C5 $\rightarrow$ E5)
  - In-page dictation controllers with dynamic pulsing feedback and 2-second glowing emerald/purple pulse rings
- **Containerization:** Docker containerized
- **Deployment Platform:** Render (Web Service)

---

## 3. Frontend Architecture & Subsystems

### 3.1 State Stores (`stores/`)
- **`rosterStore.ts`:** Manages missions, operational crews, astronaut members, active selections, and context propagation.
- **`dashboardStore.ts`:** Manages telemetry summaries, trend data, active alert feeds, and astronaut status cards.
- **`missionCreationStore.ts`:** Powers the guided 5-tab mission initialization wizard (physics, duration normalizer, tasks, schedule timeline, ECLSS).
- **`telemetryStore.ts`:** Handles real-time wearable actigraphy streams, PPG time-series packets, sleep epoch summaries, and stream simulation controls.

### 3.2 Composables (`composables/`)
- **`useVoiceAssistant.ts`:** Centralized voice engine managing speech recognition, synthesis, tool action execution, dual-tone chimes, and context synchronization (`activeCrewMemberId`, `activeMissionId`).
- **`useAssessments.ts`:** Manages clinical assessment submissions (Daily, EVA, Fatigue), nominal baseline presets, score evaluation, and error handling.
- **`useTelemetry.ts`:** Dispatches actigraphy stream packets, queries multi-day trend metrics, and controls simulation presets.
- **`useApiClient.ts`:** Reusable wrapper around `$fetch` with typed responses, credentials handling, and standardized error parsing.

### 3.3 Pages & Routing (`pages/`)
- **`/dashboard`:** Central mission health telemetry command center with vital trend charts, circular readiness gauges, active alert drawer, and crew roster grid.
- **`/missions`:** Mission creation wizard and mission profile overview.
- **`/crews`:** Crew and astronaut roster management with tactical callsigns and baseline metrics.
- **`/assessments/daily`:** Longitudinal daily vitals logging, SANS symptom cluster screening, in-page voice dictation, paired blood pressure inputs, and interactive anatomical body mapping.
- **`/assessments/eva`:** Pre-breathe cardiovascular verification, cumulative 24h/48h sleep, dosimeter radiation audit, sinus barotrauma screening, in-page voice dictation, and hands-free clearance evaluation.
- **`/assessments/fatigue`:** Rest duration tracking, sleep quality & fatigue sliders, dynamic sleep debt calculation, in-page voice dictation, and interactive psychomotor reaction latency testing.

### 3.4 Key Interactive Components (`components/`)
- **Assessment Components:**
  - `PairedBloodPressureField.vue`: Coupled systolic and diastolic fields with baseline delta indicators.
  - `VitalInputField.vue`: Standardized numeric input with min/max bounds, units, and procedural guidance triggers.
  - `HumanBodyMapper.vue`: Interactive SVG anatomical body model for selecting localized spaceflight symptoms.
  - `ReactionTimeTester.vue`: In-browser psychomotor reaction latency tester benchmarked against 250 ms.
  - `ReadinessScoreCard.vue`: Comprehensive result banner displaying composite scores, readiness tags, and limiting factors.
  - `MeasurementGuideModal.vue`: Step-by-step clinical guidance modal with microgravity technique tips and equipment checklists.
- **Secondary Protocol Panels (`components/assessment/protocols/`):**
  - `OcularProtocolPanel.vue`: Bilateral tonometry IOP, near visual acuity, and Amsler grid scotoma.
  - `RespiratoryProtocolPanel.vue`: Pulse oximetry $SpO_2$, respiratory rate, and perfusion index.
  - `OrthostaticProtocolPanel.vue`: Supine vs standing tilt table cardiovascular evaluation.
  - `JointProtocolPanel.vue`: Range of motion percentage, circumference delta, and POCUS effusion ultrasound.
- **Telemetry & Visualization Components:**
  - `VitalTrendChart.vue`: Multi-day time-series line charts with actigraphy sleep stage overlays.
  - `SleepEpochGauge.vue`: Circular visual gauge displaying sleep duration, efficiency %, and micro-arousals.
  - `TelemetryHeader.vue` & `TelemetryBadge.vue`: Global header displaying mission elapsed time (MET) and telemetry status.
- **Simulation Modals:**
  - `TelemetryStreamSimulatorModal.vue`: Real-time simulator injecting nominal, fatigue, or acute distress telemetry packets.
  - `ScenarioSelectorModal.vue` & `ScenarioTelemetryBanner.vue`: Interactive showcase displaying spaceflight crisis scenarios.

---

## 4. Engineering Guidelines & Conventions

### 4.1 Vue & Nuxt Best Practices
- Use `<script setup lang="ts">` exclusively across all components and pages.
- Organize components by domain within `components/`.
- Isolate network communication and audio processing into reusable composables.
- Use Nuxt data fetching primitives (`useFetch`, `$fetch`) with typed responses.

### 4.2 Typing & API Contracts
- Maintain strict TypeScript interfaces in `types/` mirroring backend FastAPI Pydantic schemas.
- Ensure all dates and timestamps are formatted as ISO 8601 strings.
- Gracefully handle all HTTP status codes (200, 201, 400, 404, 422, 500) with user-friendly alerts.

### 4.3 Voice & Accessibility
- Ensure voice interactions are completely non-blocking with clear visual indicators (listening, processing, speaking).
- All voice-driven workflows must provide accessible manual inputs as fallbacks.
- Field updates via speech dictation must trigger clear visual pulse rings for 2 seconds.

### 4.4 Testing
- Implement unit and component tests with Vitest and Vue Test Utils (`frontend/tests/`).
- Mock network calls and Web Audio/Speech APIs during testing.
- Maintain 100% test pass rate across the Vitest test suite.

---

## 5. Security & Privacy Policy
**Secrets Boundary:** Never read, inspect, print, or modify `.env` or any credentials file.
