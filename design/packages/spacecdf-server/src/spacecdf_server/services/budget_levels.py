"""Where each budget kind applies in the product tree (logic audit, 2026-12-14).

A budget is a resource that one authority shares out among the parts below it. Mass, power,
volume and delta-v are resources of a spacecraft, so they exist in the space segment and below.
The mission level holds no mass: the launch vehicle's capacity is a constraint on the space
segment (the limit the spacecraft mass is compared with), not a quantity to share out between
segments. Cost is spent in every segment. Data flows from the spacecraft to the ground and on to
the users, so the data budget is read end to end; the launch segment carries none.

=============  =======  ===============================  ========  ======  ====  ==========
budget kind    mission  space segment, spacecraft,       ground    launch  user  operations
                        subsystem, equipment
=============  =======  ===============================  ========  ======  ====  ==========
mass           no       yes                              no        no      no    no
power (avg)    no       yes                              no        no      no    no
power_peak     no       yes                              no        no      no    no
volume         no       yes                              no        no      no    no
delta_v        no       yes                              no        no      no    no
data           yes      yes                              yes       no      yes   yes
cost           yes      yes                              yes       yes     yes   yes
=============  =======  ===============================  ========  ======  ====  ==========

At mission level the data total is the data produced on board (the space segment lines); the
other segments carry the same data onward, so their lines are shown and not added
(:func:`counts_in_total`).

Allocations stored before this rule at a level where the kind does not apply are kept: they stay
in the database and in the project file, are listed with ``applicable: false`` and are returned by
the budget view as ``set_aside`` (value, unit, rationale). Nothing checks against them. The team
moves a set-aside value to the element it belongs to, or removes it, by an explicit action
(``routers/elements.py``).

Pure functions over the element cache's dicts; no I/O.
"""
from __future__ import annotations

from typing import Any

from .rule_inputs import effective_segment

#: budget kinds the allocation and budget routes accept, with the unit shown
BUDGET_UNITS: dict[str, str] = {
    "mass": "kg", "power": "W", "power_peak": "W", "volume": "cm3", "delta_v": "m/s",
    "data": "Mbps", "cost": "kEUR",
}
#: kinds that are resources of a spacecraft: the space segment and below
SPACE_ONLY: frozenset[str] = frozenset({"mass", "power", "power_peak", "volume", "delta_v"})
#: spacecraft resources the launch capacity bounds (the launcher limits mass and volume, not power)
LAUNCH_LIMITED: frozenset[str] = frozenset({"mass", "volume"})
#: segments whose elements carry no data budget
NO_DATA_SEGMENTS: frozenset[str] = frozenset({"launch"})
#: element types that are not products of the tree and never a budget line
NON_PRODUCT_TYPES: frozenset[str] = frozenset({"mode", "logical", "software"})

_KIND_LABEL = {
    "mass": ("mass", "masse"), "power": ("power", "puissance"), "power_peak": ("peak power", "puissance de crête"),
    "volume": ("volume", "volume"), "delta_v": ("delta-v", "delta-v"), "data": ("data", "données"),
    "cost": ("cost", "coût"),
}


def known(budget_type: str) -> bool:
    return budget_type in BUDGET_UNITS


def is_mission_level(el: dict, index: dict[str, dict]) -> bool:
    """A mission root, or a parentless element that holds segments (older studies)."""
    if el.get("element_type") == "mission":
        return True
    if el.get("parent_id"):
        return False
    return any(c.get("parent_id") == el.get("id") and c.get("element_type") == "segment"
               and not c.get("deleted_at") for c in index.values())


def applies(budget_type: str, el: dict, index: dict[str, dict]) -> bool:
    """True when ``budget_type`` has an engineering meaning on ``el`` (table in the module text)."""
    if budget_type == "cost":
        return True
    mission = is_mission_level(el, index)
    seg = effective_segment(el, index)
    if budget_type in SPACE_ONLY:
        return (not mission) and seg == "space"
    if budget_type == "data":
        return mission or seg not in NO_DATA_SEGMENTS
    return True


def counts_in_total(budget_type: str, parent: dict, child: dict, index: dict[str, dict]) -> bool:
    """Whether a child line is added into the parent's total.

    At mission level the data total is the data produced on board: the ground, user and
    operations segments carry that same data onward and are not added to it."""
    if not applies(budget_type, child, index):
        return False
    if budget_type == "data" and is_mission_level(parent, index):
        return effective_segment(child, index) == "space"
    return True


def space_segments(index: dict[str, dict], study_id: str | None) -> list[dict]:
    """Where the spacecraft budgets of a study start: the top-most live elements on which a mass
    budget applies. In a tree with segments these are the space segments; in an older tree whose
    spacecraft hang straight off the mission, the spacecraft themselves. A set-aside mass or
    power value belongs on one of them."""
    out = []
    for e in index.values():
        if e.get("study_id") != study_id or e.get("deleted_at") or e.get("element_type") in NON_PRODUCT_TYPES:
            continue
        if not applies("mass", e, index):
            continue
        parent = index.get(e.get("parent_id") or "")
        if parent is None or not applies("mass", parent, index):
            out.append(e)
    return sorted(out, key=lambda e: str(e.get("created_at") or ""))


def reason(budget_type: str, el: dict, index: dict[str, dict]) -> dict[str, str]:
    """Why ``budget_type`` does not apply on ``el`` (EN and FR), for the panel and the 422."""
    en_kind, fr_kind = _KIND_LABEL.get(budget_type, (budget_type, budget_type))
    if budget_type in SPACE_ONLY and is_mission_level(el, index):
        if budget_type in LAUNCH_LIMITED:
            return {
                "en": f"A {en_kind} budget belongs to the space segment and the levels below it. The mission level "
                      f"holds none: the launch capacity is a limit on the space segment, and the ground, launch and "
                      f"user segments take no share of the spacecraft's {en_kind}.",
                "fr": f"Un bilan de {fr_kind} appartient au segment spatial et aux niveaux inférieurs. Le niveau "
                      f"mission n’en porte pas\u00a0: la capacité de lancement est une limite imposée au segment spatial, "
                      f"et les segments sol, lancement et utilisateur ne reçoivent aucune part de cette ressource du satellite.",
            }
        # Power and delta-v are not bounded by the launch capacity, which limits mass and volume
        # (UI audit L7, owner ruling 2026-12-14): they are produced and spent on board.
        return {
            "en": f"A {en_kind} budget belongs to the space segment and the levels below it. The mission level "
                  f"holds none: this resource is produced and used on board the spacecraft, and the ground, launch "
                  f"and user segments take no share of it.",
            "fr": f"Un bilan de {fr_kind} appartient au segment spatial et aux niveaux inférieurs. Le niveau "
                  f"mission n’en porte pas\u00a0: cette ressource est produite et consommée à bord du satellite, et les "
                  f"segments sol, lancement et utilisateur n’en reçoivent aucune part.",
        }
    if budget_type in SPACE_ONLY:
        return {
            "en": f"A {en_kind} budget belongs to the space segment and the levels below it. This element is in "
                  f"the {effective_segment(el, index)} segment, where {en_kind} is a property of a facility and "
                  f"takes no share of a spacecraft resource.",
            "fr": f"Un bilan de {fr_kind} appartient au segment spatial et aux niveaux inférieurs. Cet élément "
                  f"relève du segment {_SEG_FR.get(effective_segment(el, index), effective_segment(el, index))}, "
                  f"où cette grandeur est une propriété de l’installation et ne prend aucune part d’une ressource du satellite.",
        }
    return {
        "en": "The launch segment carries no mission data, so it has no data budget.",
        "fr": "Le segment lancement ne transporte aucune donnée de mission : il n’a pas de bilan de données.",
    }


_SEG_FR = {"ground": "sol", "launch": "lancement", "user": "utilisateur", "operations": "opérations", "space": "spatial"}


def applicable_kinds(el: dict, index: dict[str, dict]) -> list[str]:
    return [k for k in BUDGET_UNITS if applies(k, el, index)]


def set_aside(alloc: dict | None, budget_type: str, el: dict, index: dict[str, dict]) -> dict[str, Any] | None:
    """The stored allocation of a kind that does not apply here, kept on record (never deleted
    by the server on its own). ``move_to`` names the space segment when the study has exactly one
    and the kind is a spacecraft resource."""
    if not alloc or applies(budget_type, el, index):
        return None
    targets = space_segments(index, el.get("study_id")) if budget_type in SPACE_ONLY else []
    return {
        "value": alloc.get("allocation_value"), "unit": alloc.get("unit") or BUDGET_UNITS.get(budget_type, ""),
        "source": alloc.get("source") or "", "rationale": alloc.get("rationale") or "",
        "move_to": ({"element_id": targets[0]["id"], "name": targets[0].get("name", "")}
                    if len(targets) == 1 else None),
    }


__all__ = ["BUDGET_UNITS", "NON_PRODUCT_TYPES", "SPACE_ONLY", "applicable_kinds", "applies", "counts_in_total",
           "is_mission_level", "known", "reason", "set_aside", "space_segments"]
