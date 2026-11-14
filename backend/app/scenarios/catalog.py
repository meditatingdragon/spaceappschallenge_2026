from __future__ import annotations
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional
from app.scenarios.schemas import ScenarioManifest

logger = logging.getLogger(__name__)

_CATALOG_DIR = Path(__file__).resolve().parent / "data"
_SCENARIO_CACHE: Dict[str, ScenarioManifest] = {}


def _load_catalog() -> Dict[str, ScenarioManifest]:
    global _SCENARIO_CACHE
    if _SCENARIO_CACHE:
        return _SCENARIO_CACHE

    loaded: Dict[str, ScenarioManifest] = {}
    if _CATALOG_DIR.exists():
        for json_file in sorted(_CATALOG_DIR.glob("*.json")):
            try:
                with open(json_file, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)
                manifest = ScenarioManifest.model_validate(raw_data)
                loaded[manifest.metadata.scenario_id] = manifest
            except Exception as e:
                logger.error("Failed to load scenario fixture %s: %s", json_file.name, e)
                raise e

    _SCENARIO_CACHE = loaded
    return _SCENARIO_CACHE


def get_scenario_catalog() -> Dict[str, ScenarioManifest]:
    """Returns the full in-memory dictionary of registered scenario manifests."""
    return _load_catalog()


def get_scenario_by_id(scenario_id: str) -> Optional[ScenarioManifest]:
    """Retrieve a single scenario manifest by its unique scenario ID."""
    catalog = _load_catalog()
    return catalog.get(scenario_id)


def list_all_scenarios() -> List[ScenarioManifest]:
    """Returns an ordered list of all registered scenario manifests."""
    catalog = _load_catalog()
    return list(catalog.values())
