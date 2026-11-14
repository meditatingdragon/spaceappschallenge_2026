# Backend Sub-Repository Guidelines

## Overview
This sub-repository contains the FastAPI backend web application for the **Crew Mission Health Monitoring AI Assistant** (NASA Space Apps Challenge 2026).

---

## Tech Stack & Architecture
- **Framework:** Python 3.11+, FastAPI, Pydantic v2, Uvicorn
- **ORM & Migrations:** SQLAlchemy, Alembic (`backend/alembic/versions/`)
- **Database:** PostgreSQL (production on Render) / SQLite (local dev & testing)
- **Containerization:** Docker containerized (`docker compose up`)
- **Hosting & Deployment:** Render (Web Service)

---

## Database & Migration Guidelines
- **Alembic:** All schema definitions and table alterations must use Alembic migration scripts. Never create tables directly in application code without migrations.
- **Migration Scripts:** Store in `backend/alembic/versions/` with explicit naming (e.g. `001_create_missions_crews_and_members.py`). Every migration must provide both `upgrade()` and `downgrade()` functions.
- **Runtime Upgrades:** Migrations are executed automatically via `alembic upgrade head` upon container startup before Uvicorn starts.

---

## Documentation & Specification Structure
- **Tickets:** `backend/.docs/tickets/` — Sub-repo implementation tasks (e.g., `BE-001-*.md`) linked to root epics.
- **Technical Designs:** `backend/.docs/designs/{epic-id}/` — Technical design specifications for backend deliverables.
- **Relative Links:** All markdown links across tickets, designs, and specifications must strictly use relative paths (e.g., `../../../.docs/epics/EPIC-001.md`). Absolute paths or `file://` URLs are prohibited.

---

## Security & Privacy Policy
**Secrets Boundary:** Never read, inspect, print, or modify `.env` or any credentials file.
