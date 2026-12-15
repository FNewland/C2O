"""SpaceCDF — Knowledge Base API."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter

from spacecdf_common.config.loader import load_yaml_dir

router = APIRouter()

# KB data directory
KB_DATA_DIR = Path(__file__).resolve().parents[4] / "spacecdf-kb" / "src" / "spacecdf_kb" / "data"


@router.get("/components/{category}")
async def list_components(category: str, include_hidden: bool = False, source: str = "all") -> list[dict]:
    """List components in a category (e.g. 'reaction_wheels', 'batteries').

    Each record carries ``verified`` and ``verification`` (a record with no source is unverified)
    and, where an entry applies, an ``export`` block. Records whose part name could not be
    confirmed are left out unless ``include_hidden`` is true (owner ruling 7, 15 December 2026).
    ``source`` is ``all`` (default), ``yaml`` (the SpaceCDF files) or ``gencube`` (part records of
    the GenCube core, when it is installed).
    """
    from spacecdf_kb.sources import list_components as _list
    return _list(category, include_hidden=include_hidden or None, source=source,
                 data_dir=KB_DATA_DIR)


@router.get("/gencube-status")
async def gencube_status() -> dict:
    """Whether the GenCube core is installed, and which tiers the part source reads."""
    from spacecdf_kb.sources import core_status
    return core_status()


@router.get("/launch-vehicles")
async def list_launch_vehicles() -> list[dict]:
    """List all launch vehicles in the knowledge base."""
    path = KB_DATA_DIR / "launch_vehicles" / "vehicles.yaml"
    if not path.exists():
        return []
    from spacecdf_common.config.loader import load_yaml
    data = load_yaml(path)
    return data.get("vehicles", data.get("items", []))


@router.get("/ground-stations")
async def list_ground_stations() -> list[dict]:
    """List all ground stations in the knowledge base."""
    path = KB_DATA_DIR / "ground_stations" / "networks.yaml"
    if not path.exists():
        return []
    from spacecdf_common.config.loader import load_yaml
    data = load_yaml(path)
    return data.get("stations", data.get("items", []))


@router.get("/categories")
async def list_categories() -> list[str]:
    """List available KB categories."""
    components_dir = KB_DATA_DIR / "components"
    if not components_dir.is_dir():
        return []
    return sorted(p.stem for p in components_dir.glob("*.yaml"))
