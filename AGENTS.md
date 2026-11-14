## ARCHITECTURE

This is a mono-repo codebase, with a frontend and backend stood up on docker containers.

Frontend: Nuxtjs
Backend: Python, FastAPI

# Space Apps Challenge 2026

**Challenge**: Create Health Monitoring Software for Astronauts on Space Missions

**The Idea**: Crew Mission Health Monitoring AI Assistant

## Key Features:

- Create a crew member
- Create a crew
- Create a Mission
  - Assign Crew to Mission

## Mission Health Monitoring Features

- EVA Readiness assessment
- Daily Health Assessment
  - Fatigue Readiness and Performance
- General Health Dashboard
- Alerting and Monitoring
  - Notifications for crew members that may exhibit abnormal indicators indicating health risks
- AI Assistant
  - Conversational, converses with crew members and prompts them to complete assessments

## Tech Stack

- Frontend: Nuxtjs
- Backend: Python, FAST API
- Infrastructure: Render

## Deployment

This application will be deployed on Render.

## Documentation & Link Guidelines

All links between documentation, specifications, epics, designs, and tickets MUST strictly use relative links (e.g. `../srs/health-monitoring.md`, `../../../.docs/epics/EPIC-001.md`, `../../../backend/.docs/tickets/BE-001.md`). Absolute file system paths and `file://` URLs are strictly prohibited in all documentation and ticket files.

## Security & Privacy Policy

Secrets Boundary: Never read, inspect, print, or modify .env or any credentials file.
