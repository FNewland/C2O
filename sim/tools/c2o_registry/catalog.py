"""The fixed vocabularies the registry uses, and what the simulator offers.

* the seven operations positions (``sim/configs/eosat1/mcs/positions.yaml``, French names from
  ``configs/eosat1/i18n/fr/db.yaml``);
* the SpaceCDF design roles and room sizes (``design/configs/seats.yaml``; the design image is
  separate from this one, so the list is copied here and a test keeps the copy in step);
* the card breakpoints (``sim/tools/card_breakpoints.py``: the entry state of every LEOP and
  commissioning card, in flight order, plus ``card-END``);
* the simulator configurations (``sim/configs/<name>/mission.yaml``) and their scenarios.

Breakpoints saved by instructors live in the simulator's workspace on the simulator VM, which
is off outside slots. The registry keeps the last list it read through the space link
(``sim_breakpoints.json`` in the registry folder) and offers those too.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

SIM = Path(__file__).resolve().parents[2]

#: Position id -> (English, French). Order: the MCS seat board's.
POSITIONS: dict[str, tuple[str, str]] = {
    "flight_director": ("Flight Director", "Direction de vol"),
    "eps_tcs": ("Power & Thermal", "Puissance et thermique"),
    "aocs": ("Flight Dynamics (FDYN)", "Dynamique du vol (FDYN)"),
    "ttc": ("TT&C", "TT&C"),
    "payload_ops": ("Payload Operations", "Opérations charge utile"),
    "fdir_systems": ("FDIR / Systems", "FDIR / Systèmes"),
    "propulsion": ("Propulsion", "Propulsion"),
}

#: The two operations teams (uOttawa's colours).
TEAMS: dict[str, tuple[str, str]] = {
    "garnet": ("Garnet", "Grenat"),
    "grey": ("Grey", "Gris"),
}

#: SpaceCDF seats that take people (design/configs/seats.yaml; "instructor" is not assigned here).
DESIGN_ROLES: dict[str, tuple[str, str]] = {
    "team_leader": ("Team leader", "Chef d’équipe"),
    "systems_engineer": ("Systems", "Ingénierie système"),
    "mission_analyst": ("Mission analysis & ops", "Analyse de mission et opérations"),
    "payload_lead": ("Payload", "Charge utile"),
    "power_engineer": ("Power", "Puissance"),
    "aocs_engineer": ("AOCS", "SCAO"),
    "comms_engineer": ("Comms & OBDH", "Communications et OBDH"),
    "thermal_engineer": ("Thermal", "Thermique"),
    "structures_engineer": ("Structures & config", "Structures et configuration"),
    "propulsion_engineer": ("Propulsion", "Propulsion"),
    "cost_engineer": ("Cost & risk", "Coûts et risques"),
    "customer": ("Customer", "Client"),
    "observer": ("Observer", "Observateur"),
}
#: Room sizes SpaceCDF offers ("solo" = one person, no seats).
DESIGN_PRESETS = ("solo", "4", "6", "9")
OPTIONAL_ROLES = ("propulsion_engineer", "cost_engineer")
#: The preset's seat groups (design/configs/seats.yaml). A ROLE in the room is one group; its
#: key is the group's seat ids joined with "+" (WP6, spacecdf_server/seats/roles.py role_key),
#: so in the 7-9 preset a role key is simply the seat id.
PRESET_GROUPS: dict[str, tuple[tuple[str, ...], ...]] = {
    "solo": (),
    "4": (("team_leader", "systems_engineer"), ("mission_analyst", "payload_lead"),
          ("power_engineer", "thermal_engineer"), ("aocs_engineer", "comms_engineer", "structures_engineer")),
    "6": (("team_leader", "systems_engineer"), ("mission_analyst",), ("payload_lead",),
          ("power_engineer", "thermal_engineer"), ("aocs_engineer", "structures_engineer"), ("comms_engineer",)),
    "9": (("team_leader",), ("systems_engineer",), ("mission_analyst",), ("payload_lead",), ("power_engineer",),
          ("aocs_engineer",), ("comms_engineer",), ("thermal_engineer",), ("structures_engineer",)),
}
#: Optional seats join their fallback's group in the 4 and 6 presets, a group of their own in 9.
OPTIONAL_FALLBACK = {"propulsion_engineer": "aocs_engineer", "cost_engineer": "systems_engineer"}
ALWAYS_ROLES = ("customer", "observer")

#: Card breakpoints in flight order (card_breakpoints.py saves ``card-<ID>`` before each card).
CARD_BREAKPOINTS: tuple[str, ...] = (
    "card-LEOP-001", "card-LEOP-002", "card-LEOP-004", "card-LEOP-007", "card-LEOP-005",
    "card-LEOP-006", "card-LEOP-003",
    "card-COM-001", "card-COM-002", "card-COM-004", "card-COM-003", "card-COM-005",
    "card-COM-006", "card-COM-007", "card-COM-008", "card-COM-009", "card-COM-010",
    "card-COM-012", "card-COM-011", "card-COM-013", "card-END",
)
#: Start points that need no saved file.
COLD = "cold"


def groups_for(preset: str, optional: list[str] | tuple[str, ...] = ()) -> list[list[str]]:
    groups = [list(g) for g in PRESET_GROUPS.get(str(preset), ())]
    for sid in optional:
        if sid not in OPTIONAL_ROLES or any(sid in g for g in groups) or not groups:
            continue
        if str(preset) == "9":
            groups.append([sid])
        else:
            fb = OPTIONAL_FALLBACK[sid]
            (next((g for g in groups if fb in g), groups[-1])).append(sid)
    return groups


def role_key(group: list[str] | tuple[str, ...]) -> str:
    return "+".join(group)


def roles_for(preset: str, optional: list[str] | tuple[str, ...] = ()) -> list[str]:
    """Role keys in the room: the preset's groups (optional seats added), then Customer and
    Observer, which every room has."""
    return [role_key(g) for g in groups_for(preset, optional)] + list(ALWAYS_ROLES)


def role_label(key: str, lang: str = "en") -> str:
    i = 1 if lang == "fr" else 0
    return " + ".join(DESIGN_ROLES.get(s, (s, s))[i] for s in key.split("+"))


def configs_dir() -> Path:
    return Path(os.environ.get("SMO_REGISTRY_CONFIGS", SIM / "configs"))


def sim_configs() -> list[dict]:
    """Simulator configurations: every ``configs/<name>/mission.yaml``."""
    out = []
    root = configs_dir()
    if not root.is_dir():
        return out
    for d in sorted(p for p in root.iterdir() if (p / "mission.yaml").is_file()):
        scen = sorted(s.stem for s in (d / "scenarios").glob("*.yaml")) if (d / "scenarios").is_dir() else []
        out.append({"id": d.name, "scenarios": scen})
    return out


def course_breakpoints(config: str = "eosat1") -> list[dict]:
    """The course start points of ``configs/<config>/course_breakpoints.yaml`` (prefix ``crs-``,
    built on the simulator VM by ``c2o breakpoints build``): id, EN/FR title and the weeks that use
    them. Read from the manifest, so the admin page lists them before the simulator has ever been
    linked with them built."""
    f = configs_dir() / config / "course_breakpoints.yaml"
    try:
        import yaml
        doc = yaml.safe_load(f.read_text(encoding="utf-8")) or {}
    except Exception:  # noqa: BLE001 -- missing or malformed manifest: the admin page still works
        return []
    out = []
    for b in doc.get("breakpoints") or []:
        if not isinstance(b, dict) or not str(b.get("id") or "").startswith(str(doc.get("prefix") or "crs-")):
            continue
        t = b.get("title") or {}
        out.append({"name": str(b["id"])[:120], "kind": "course",
                    "title": {"en": str(t.get("en") or b["id"]), "fr": str(t.get("fr") or t.get("en") or b["id"])},
                    "weeks": [int(w) for w in b.get("weeks") or [] if isinstance(w, int)]})
    return out


def known_breakpoints(registry_dir: Path | None) -> list[dict]:
    """Start points an instructor may choose: cold boot, the course breakpoints (``crs-``, from
    the manifest), the card breakpoints, then any breakpoint the simulator listed the last time it
    was reachable. A course breakpoint the simulator has not listed yet is marked ``built: false``
    (``c2o breakpoints build`` makes it)."""
    listed = None
    if registry_dir is not None:
        try:
            listed = {str((b or {}).get("name")) for b in json.loads(
                (registry_dir / "sim_breakpoints.json").read_text(encoding="utf-8")).get("breakpoints") or []}
        except (OSError, ValueError):
            listed = None
    course = course_breakpoints()
    for b in course:
        b["built"] = None if listed is None else b["name"] in listed
    out = [{"name": COLD, "kind": "cold"}] + course + [{"name": n, "kind": "card"} for n in CARD_BREAKPOINTS]
    seen = {b["name"] for b in out}
    if registry_dir is not None:
        try:
            doc = json.loads((registry_dir / "sim_breakpoints.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            doc = {}
        for b in doc.get("breakpoints") or []:
            n = str((b or {}).get("name") or "")
            if n and n not in seen and len(n) <= 120:
                out.append({"name": n, "kind": "auto" if b.get("auto") else "saved",
                            "seen": doc.get("read_at")})
                seen.add(n)
    return out
