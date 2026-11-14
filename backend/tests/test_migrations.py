from __future__ import annotations
import os
import pytest
from alembic import command
from alembic.config import Config


def test_alembic_migrations():
    # Construct config
    backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    ini_path = os.path.join(backend_dir, "alembic.ini")
    alembic_cfg = Config(ini_path)
    alembic_cfg.set_main_option("script_location", os.path.join(backend_dir, "alembic"))

    test_db_path = os.path.join(backend_dir, "test_migration_run.db")
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

    alembic_cfg.set_main_option("sqlalchemy.url", f"sqlite:///{test_db_path}")

    try:
        # Upgrade to head
        command.upgrade(alembic_cfg, "head")

        # Downgrade to base
        command.downgrade(alembic_cfg, "base")

        # Re-upgrade to head
        command.upgrade(alembic_cfg, "head")
    finally:
        if os.path.exists(test_db_path):
            os.remove(test_db_path)

