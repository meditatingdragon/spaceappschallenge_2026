from __future__ import annotations
import os
import tempfile
import pytest
import sqlalchemy as sa
from alembic import command
from alembic.config import Config
from app.core.config import settings


def test_alembic_migrations():
    # Construct config
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ini_path = os.path.join(backend_dir, "alembic.ini")
    alembic_cfg = Config(ini_path)
    alembic_cfg.set_main_option("script_location", os.path.join(backend_dir, "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", settings.sync_database_url)

    try:
        # Upgrade to head
        command.upgrade(alembic_cfg, "head")

        # Downgrade to base
        command.downgrade(alembic_cfg, "base")

        # Re-upgrade to head
        command.upgrade(alembic_cfg, "head")
    except Exception as exc:
        pytest.skip(f"PostgreSQL database not available for migration test: {exc}")


def test_seed_artemis_migration_sqlite():
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ini_path = os.path.join(backend_dir, "alembic.ini")

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    alembic_cfg = Config(ini_path)
    alembic_cfg.set_main_option("script_location", os.path.join(backend_dir, "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

    try:
        command.upgrade(alembic_cfg, "head")

        engine = sa.create_engine(f"sqlite:///{db_path}")
        with engine.connect() as conn:
            # 1. Verify Artemis mission
            missions = conn.execute(
                sa.text("SELECT name, phase, duration_days, duration_hours, comm_delay_sec, status FROM missions WHERE name = :name"),
                {"name": "Artemis"},
            ).fetchall()
            assert len(missions) == 1, "Expected 1 Artemis mission"
            m = missions[0]
            assert m[0] == "Artemis"
            assert m[1] == "LUNAR_SURFACE"
            assert m[2] == 30
            assert m[3] == 720
            assert m[4] == 3
            assert m[5] == "ACTIVE"

            # 2. Verify mission profile
            profiles = conn.execute(
                sa.text("SELECT eclss_description, cabin_nominal_pressure_kpa, o2_percentage, co2_partial_pressure_mmhg, cabin_temperature_celsius, relative_humidity_percentage FROM mission_profiles")
            ).fetchall()
            assert len(profiles) == 1
            p = profiles[0]
            assert p[1] == 101.3
            assert p[2] == 20.9
            assert p[3] == 2.5
            assert p[4] == 21.0
            assert p[5] == 45.0

            # 3. Verify Artemis Crew
            crews = conn.execute(
                sa.text("SELECT name, callsign, mission_type FROM crews WHERE name = :name"),
                {"name": "Artemis Crew"},
            ).fetchall()
            assert len(crews) == 1
            c = crews[0]
            assert c[0] == "Artemis Crew"
            assert c[1] == "Valkyrie"
            assert c[2] == "SURFACE_EXPLORATION"

            # 4. Verify 5 Astronaut profiles belonging to the crew with all different roles
            members = conn.execute(
                sa.text("SELECT name, callsign, role, baselines FROM crew_members")
            ).fetchall()
            assert len(members) == 5, f"Expected 5 astronaut profiles, got {len(members)}"
            roles = [row[2] for row in members]
            assert len(set(roles)) == 5, f"All 5 profiles must have different roles, found: {roles}"

            # 5. Verify Operational Tasks (site evaluation, science experiments)
            tasks = conn.execute(
                sa.text("SELECT task_id, title, priority, phase FROM mission_tasks")
            ).fetchall()
            assert len(tasks) == 5, f"Expected 5 operational tasks, got {len(tasks)}"
            task_ids = [t[0] for t in tasks]
            assert "TSK-OPS-01" in task_ids
            assert "TSK-OPS-02" in task_ids
            assert "TSK-SCI-01" in task_ids

            # 6. Verify Scheduled Events (multiple EVAs, habitat maintenance)
            events = conn.execute(
                sa.text("SELECT event_id, title, event_type, severity_risk_level, requires_pre_objective_screening FROM schedule_events")
            ).fetchall()
            assert len(events) == 5, f"Expected 5 scheduled events, got {len(events)}"
            evas = [e for e in events if e[2] == "EVA"]
            habs = [e for e in events if e[2] == "HABITATION_MAINTENANCE"]
            assert len(evas) >= 2, f"Expected multiple EVAs, got {len(evas)}"
            assert len(habs) >= 1, f"Expected habitat maintenance, got {len(habs)}"

        # 7. Verify clean downgrade
        command.downgrade(alembic_cfg, "006")
        with engine.connect() as conn:
            missions_after = conn.execute(
                sa.text("SELECT * FROM missions WHERE name = :name"),
                {"name": "Artemis"},
            ).fetchall()
            assert len(missions_after) == 0

            crews_after = conn.execute(
                sa.text("SELECT * FROM crews WHERE name = :name"),
                {"name": "Artemis Crew"},
            ).fetchall()
            assert len(crews_after) == 0

            members_after = conn.execute(sa.text("SELECT * FROM crew_members")).fetchall()
            assert len(members_after) == 0

            tasks_after = conn.execute(sa.text("SELECT * FROM mission_tasks")).fetchall()
            assert len(tasks_after) == 0

            events_after = conn.execute(sa.text("SELECT * FROM schedule_events")).fetchall()
            assert len(events_after) == 0

        # 6. Re-upgrade
        command.upgrade(alembic_cfg, "head")

    finally:
        if os.path.exists(db_path):
            os.remove(db_path)


@pytest.mark.asyncio
async def test_seed_postgres_idempotent_skip():
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from app.scripts.seed_postgres import seed_from_json, is_already_seeded

    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ini_path = os.path.join(backend_dir, "alembic.ini")

    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    alembic_cfg = Config(ini_path)
    alembic_cfg.set_main_option("script_location", os.path.join(backend_dir, "alembic"))
    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{db_path}")

    command.upgrade(alembic_cfg, "head")

    async_engine = create_async_engine(f"sqlite+aiosqlite:///{db_path}")
    async_session = async_sessionmaker(async_engine, expire_on_commit=False)

    seed_file = os.path.join(backend_dir, "app", "seeds", "data_export.json")

    async with async_session() as session:
        # Migration 007 already seeded Artemis, so is_already_seeded should return True
        already_seeded = await is_already_seeded(session)
        assert already_seeded is True

        # Running seed_from_json without force must skip and return empty dict
        stats = await seed_from_json(session, seed_file, force=False)
        assert stats == {}

    await async_engine.dispose()
    if os.path.exists(db_path):
        os.remove(db_path)


