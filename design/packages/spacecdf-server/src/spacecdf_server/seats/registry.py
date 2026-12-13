"""Class registry client (docs/plan_2027-01/ARCHITECTURE.md §3; WP4 owns the registry).

SpaceCDF reads the design-role assignments of a class from the registry and copies them into a
study's team document. Nothing is written back. Settings:

``SPACECDF_REGISTRY_URL``      base URL of the registry (``http://registry:8080`` on the ground VM;
                               the paths below are appended). The caller's IAP header is forwarded.
``SPACECDF_REGISTRY_FIXTURE``  a local JSON file of the same shape (``shared/registry_fixture.json``,
                               written by WP4), for tests and for a laptop rehearsal.

With neither set the tool is stand-alone: the session owner assigns people to roles on
SpaceCDF's own Roles screen (``roles_router``).

Shapes used (ARCHITECTURE §3):

    GET /api/registry/classes/{class}               -> {class, roster: [person], missions, teams}
    GET /api/registry/classes/{class}/design-roles  -> {role_key: [person_id, …]}

A person is ``{id, given_name, family_name, preferred_language, level, account, status}``; the
account (``name@c2o.live``) is the IAP identity, so the SpaceCDF person id is ``iap:<account>``.
Role keys are seat ids (``customer``, ``power_engineer``), a preset group joined with ``+``, or
the label of a role in English or French; ``map_role_key`` resolves them.
"""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

URL_VAR = "SPACECDF_REGISTRY_URL"
FIXTURE_VAR = "SPACECDF_REGISTRY_FIXTURE"


class RegistryError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status


def registry_url() -> str:
    return (os.environ.get(URL_VAR) or "").strip().rstrip("/")


def fixture_path() -> Path | None:
    p = (os.environ.get(FIXTURE_VAR) or "").strip()
    return Path(p) if p else None


def registry_configured() -> bool:
    return bool(registry_url() or fixture_path())


def describe() -> dict[str, Any]:
    return {"configured": registry_configured(), "url": registry_url() or None,
            "fixture": str(fixture_path()) if fixture_path() else None}


def _fixture() -> dict[str, Any]:
    p = fixture_path()
    if p is None or not p.is_file():
        raise RegistryError(503, f"registry fixture not found: {p}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise RegistryError(503, f"registry fixture unreadable: {exc}") from exc


def _fixture_class(data: dict[str, Any], class_id: str) -> dict[str, Any]:
    """The fixture may hold ``classes`` as a list or a dict; accept both."""
    classes = data.get("classes")
    if isinstance(classes, dict):
        c = classes.get(class_id)
    else:
        c = next((c for c in classes or [] if str(c.get("id") or c.get("class") or "") == class_id), None)
    if c is None:
        raise RegistryError(404, f"class {class_id} not in the registry")
    return c


async def _get(path: str, headers: dict[str, str] | None) -> Any:
    import httpx
    url = registry_url() + path
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(url, headers=headers or {})
    except httpx.HTTPError as exc:
        raise RegistryError(503, f"registry unreachable: {exc}") from exc
    if r.status_code >= 400:
        raise RegistryError(r.status_code, f"registry answered {r.status_code} for {path}")
    return r.json()


async def class_roster(class_id: str, headers: dict[str, str] | None = None) -> list[dict[str, Any]]:
    if registry_url():
        data = await _get(f"/api/registry/classes/{class_id}", headers)
    else:
        data = _fixture_class(_fixture(), class_id)
    roster = data.get("roster") if isinstance(data, dict) else None
    if roster is None and isinstance(data, dict):
        roster = data.get("people") or []
    if roster and isinstance(roster[0], str) and not registry_url():
        people = {p["id"]: p for p in _fixture().get("people") or [] if isinstance(p, dict) and p.get("id")}
        roster = [people.get(pid, {"id": pid}) for pid in roster]
    return [p for p in roster or [] if isinstance(p, dict) and p.get("status", "active") != "withdrawn"]


async def design_roles(class_id: str, headers: dict[str, str] | None = None) -> dict[str, list[str]]:
    if registry_url():
        data = await _get(f"/api/registry/classes/{class_id}/design-roles", headers)
    else:
        c = _fixture_class(_fixture(), class_id)
        data = (c.get("design") or {}).get("roles") or c.get("design_roles") or c.get("design-roles") or {}
    if isinstance(data, dict) and isinstance(data.get("design_roles"), dict):
        data = data["design_roles"]
    return {str(k): [str(x) for x in (v or [])] for k, v in (data or {}).items() if isinstance(v, list)}


def person_from_registry(p: dict[str, Any]) -> dict[str, Any]:
    """A registry person → a roster entry (no student numbers are read or kept)."""
    from .roles import person_entry
    account = str(p.get("account") or p.get("email") or "").strip().lower()
    given = str(p.get("given") or p.get("given_name") or "").strip()
    family = str(p.get("family") or p.get("family_name") or "").strip()
    name = " ".join(x for x in (given, family) if x)
    name = name or str(p.get("name") or "") or account.split("@")[0] or str(p.get("id"))
    pid = f"iap:{account}" if account else f"registry:{p.get('id')}"
    e = person_entry(pid, name, verified=bool(account), email=account, source="registry",
                     registry_id=str(p.get("id") or ""))
    if given:
        e["given_name"] = given[:80]
    if family:
        e["family_name"] = family[:80]
    for k in ("lang", "preferred_language", "level"):
        if p.get(k):
            e[k] = str(p[k])[:16]
    return e


async def class_design(class_id: str, headers: dict[str, str] | None = None) -> dict[str, Any]:
    """``{mission, preset, optional}`` of the class (CLASS_REGISTRY.md §3.1), {} if unknown."""
    try:
        data = await _get(f"/api/registry/classes/{class_id}", headers) if registry_url() \
            else _fixture_class(_fixture(), class_id)
    except RegistryError:
        return {}
    d = (data or {}).get("design") if isinstance(data, dict) else None
    return {k: d.get(k) for k in ("mission", "preset", "optional") if k in d} if isinstance(d, dict) else {}


def map_role_key(state: dict[str, Any], key: str) -> dict[str, Any] | None:
    from . import config as cfg
    from .roles import find_role, roles
    hit = find_role(state, key)
    if hit:
        return hit
    low = key.strip().lower().replace("-", "_").replace(" ", "_")
    hit = find_role(state, low)
    if hit:
        return hit
    for r in roles(state):
        for s in r["seats"]:
            lab = cfg.label(s)
            if key.strip().lower() in (lab.get("en", "").lower(), lab.get("fr", "").lower()):
                return r
    return None
