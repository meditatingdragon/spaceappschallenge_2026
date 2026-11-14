# Frontend Sub-Repository Guidelines

## Overview
This sub-repository contains the frontend web application for the **Crew Mission Health Monitoring AI Assistant** (NASA Space Apps Challenge 2026).

---

## Tech Stack & Architecture
- **Framework:** Nuxt.js (Vue 3, TypeScript)
- **State Management & Logic:** Vue 3 Composition API (`<script setup lang="ts">`), custom composables (`composables/`), and Pinia or `useState`
- **Voice / Audio Interface:** Web Speech API (SpeechRecognition & SpeechSynthesis) with graceful text chat fallback
- **Containerization:** Docker containerized
- **Hosting & Deployment:** Render (Web Service)

---

## Documentation & Specification Structure
- **Tickets:** `frontend/.docs/tickets/` — Sub-repo implementation tasks (e.g., `FE-001-*.md`) linked to root epics.
- **Technical Designs:** `frontend/.docs/designs/{epic-id}/` — Technical design specifications for frontend deliverables.
- **Relative Links:** All markdown links across tickets, designs, and specifications must strictly use relative paths (e.g., `../../../.docs/epics/EPIC-001.md`). Absolute paths or `file://` URLs are prohibited.

---

## Engineering Guidelines & Conventions

### 1. Vue & Nuxt Best Practices
- Use `<script setup lang="ts">` exclusively.
- Favor small, focused single-file components (`components/`) organized by domain (e.g., `assessment/`, `dashboard/`, `voice/`, `crew/`).
- Isolate business logic, audio processing, and network calls into reusable composables (`composables/`).
- Use Nuxt's built-in data fetching primitives (`useFetch`, `useAsyncData`, `$fetch`) with typed responses.

### 2. Typing & API Contracts
- Maintain strict TypeScript types in `types/` mirroring backend FastAPI Pydantic schemas.
- Standardize ISO 8601 formatting for timestamps and dates.
- Handle all HTTP status codes gracefully (e.g. 200, 201, 400, 404, 422, 500) with clear user-facing feedback.

### 3. Voice & Accessibility
- Ensure voice interactions are non-blocking and have instant visual feedback (listening, processing, speaking).
- Provide accessible manual inputs and fallbacks for all voice-driven assessment workflows.

### 4. Testing
- Implement unit and component tests with Vitest and Vue Test Utils.
- Mock network calls and audio APIs during testing.

---

## Security & Privacy Policy
**Secrets Boundary:** Never read, inspect, print, or modify `.env` or any credentials file.
