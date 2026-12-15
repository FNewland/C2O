"""Where each activity tab of the workbench is offered in the product tree (owner ruling
2026-12-14, logic audit P7). One table, held here and read by the frontend, as
``services/budget_levels.py`` does for the budget kinds.

A tab is offered at a place when its content has an engineering meaning there. FDIR, the AOCS
modes, the electrical architecture, the data buses, TM/TC, the mode set and the 3-D view describe
one spacecraft: they are offered from the space segment down and nowhere else, so a ground
station no longer shows the spacecraft's FDIR table under its own name.

==========================  =====================================================================
element in view             tabs offered
==========================  =====================================================================
mission                     blocks, budget (cost, data), requirements, functions, interfaces,
                            ops, trace, decide, analyses, licensing, diagrams
space segment, spacecraft,  every tab
subsystem, equipment
ground segment and below    blocks, budget (cost, data), requirements, interfaces, icd, ops,
                            decide, analyses, licensing, diagrams
launch segment and below    blocks, budget (cost), requirements, interfaces, icd, decide, licensing
user segment, operations    blocks, budget (cost, data), requirements, interfaces, ops, trace
==========================  =====================================================================

Nothing is deleted or locked away by this rule. A tab that is not offered at a place is listed
there with the reason (English and French) and with the element where it is offered; the
workbench can still open it at the place on request, so whatever a team recorded there before the
rule stays reachable. The server refuses nothing on this table: it describes what the workbench
offers.

Guided tasks (``frontend/src/guide/tasks.ts``), the seats' opening views (``configs/seats.yaml``),
the readiness items (``services/readiness.py``) and the Fix targets of the gate criteria
(``configs/gate_exit_criteria.yaml``) agree with the table; ``tests/test_api/test_tab_levels.py``
checks each of them against it.

Pure functions over the element cache's dicts; no I/O.
"""
from __future__ import annotations

from typing import Any

from . import budget_levels as bl
from .rule_inputs import effective_segment

#: every activity tab, in the order of the workbench
TABS: tuple[str, ...] = (
    "blocks", "spacecraft", "modes", "budget", "requirements", "functions", "interfaces", "electrical",
    "data", "icd", "tmtc", "fdir", "aocs", "ops", "trace", "decide", "analyses", "licensing", "diagrams",
)

#: tab labels as the workbench shows them
LABELS: dict[str, dict[str, str]] = {
    "blocks": {"en": "Blocks", "fr": "Blocs"},
    "spacecraft": {"en": "Spacecraft", "fr": "Satellite"},
    "modes": {"en": "Modes", "fr": "Modes"},
    "budget": {"en": "Budget", "fr": "Bilans"},
    "requirements": {"en": "Requirements", "fr": "Exigences"},
    "functions": {"en": "Functions", "fr": "Fonctions"},
    "interfaces": {"en": "Interfaces", "fr": "Interfaces"},
    "electrical": {"en": "Electrical", "fr": "Électrique"},
    "data": {"en": "Data", "fr": "Données"},
    "icd": {"en": "ICD", "fr": "ICD"},
    "tmtc": {"en": "TM/TC", "fr": "TM/TC"},
    "fdir": {"en": "FDIR", "fr": "FDIR"},
    "aocs": {"en": "AOCS modes", "fr": "Modes SCAO"},
    "ops": {"en": "Operations", "fr": "Opérations"},
    "trace": {"en": "Traceability", "fr": "Traçabilité"},
    "decide": {"en": "Decide", "fr": "Décider"},
    "analyses": {"en": "Analyses", "fr": "Analyses"},
    "licensing": {"en": "Licensing", "fr": "Licences"},
    "diagrams": {"en": "Diagrams", "fr": "Schémas"},
}

#: the places of the table
PLACES: tuple[str, ...] = ("mission", "space", "ground", "launch", "user", "operations")

PLACE_LABELS: dict[str, dict[str, str]] = {
    "mission": {"en": "Mission", "fr": "Mission"},
    "space": {"en": "Space segment, spacecraft, subsystem, equipment",
              "fr": "Segment spatial, satellite, sous-système, équipement"},
    "ground": {"en": "Ground segment and below", "fr": "Segment sol et niveaux inférieurs"},
    "launch": {"en": "Launch segment and below", "fr": "Segment lancement et niveaux inférieurs"},
    "user": {"en": "User segment", "fr": "Segment utilisateur"},
    "operations": {"en": "Operations", "fr": "Opérations"},
}

_COMMON = ("blocks", "budget", "requirements", "interfaces")

#: THE table: place → tabs offered there
TABLE: dict[str, frozenset[str]] = {
    "mission": frozenset((*_COMMON, "functions", "ops", "trace", "decide", "analyses", "licensing", "diagrams")),
    "space": frozenset(TABS),
    "ground": frozenset((*_COMMON, "icd", "ops", "decide", "analyses", "licensing", "diagrams")),
    "launch": frozenset((*_COMMON, "icd", "decide", "licensing")),
    "user": frozenset((*_COMMON, "ops", "trace")),
    "operations": frozenset((*_COMMON, "ops", "trace")),
}

#: tabs whose content is one spacecraft's
SPACECRAFT_TABS: frozenset[str] = frozenset({"spacecraft", "modes", "electrical", "data", "tmtc", "fdir", "aocs"})

_SEG = {
    "ground": ("ground segment", "segment sol"), "launch": ("launch segment", "segment lancement"),
    "user": ("user segment", "segment utilisateur"), "operations": ("operations segment", "segment des opérations"),
}

#: (tab, place) → reason; "*" stands for every place the tab is not offered at
_REASONS: dict[tuple[str, str], tuple[str, str]] = {
    ("icd", "mission"): (
        "An interface control document is written for a link between two products below the mission. "
        "At mission level the Interfaces tab lists the links between segments.",
        "Un document de contrôle d’interface se rédige pour une liaison entre deux produits sous la mission. "
        "Au niveau mission, l’onglet Interfaces liste les liaisons entre segments."),
    ("icd", "*"): (
        "No interface control document is kept for this segment; its links are in the Interfaces tab.",
        "Aucun document de contrôle d’interface n’est tenu pour ce segment ; ses liaisons figurent dans l’onglet Interfaces."),
    ("functions", "*"): (
        "The function tree is built at mission level and allocated to the elements of the spacecraft. "
        "Open it at mission level or on the spacecraft.",
        "L’arborescence fonctionnelle se construit au niveau mission et s’alloue aux éléments du satellite. "
        "Ouvrez-la au niveau mission ou sur le satellite."),
    ("trace", "*"): (
        "Traceability runs from the mission need down to the requirements; it is read at mission level or on "
        "the spacecraft. The requirements of this segment are in its Requirements tab.",
        "La traçabilité part du besoin de mission et descend jusqu’aux exigences ; elle se lit au niveau mission "
        "ou sur le satellite. Les exigences de ce segment figurent dans son onglet Exigences."),
    ("ops", "*"): (
        "Operations are planned for the spacecraft, the ground segment and the users. The launch segment has "
        "no operations plan here.",
        "Les opérations se planifient pour le satellite, le segment sol et les utilisateurs. Le segment "
        "lancement n’a pas de plan d’opérations ici."),
    ("decide", "*"): (
        "Trades are recorded at mission level, on the spacecraft and on the ground and launch segments.",
        "Les compromis s’enregistrent au niveau mission, sur le satellite et sur les segments sol et lancement."),
    ("analyses", "*"): (
        "The analyses run on the mission, the spacecraft and the ground segment.",
        "Les analyses portent sur la mission, le satellite et le segment sol."),
    ("licensing", "*"): (
        "Licensing is recorded for the mission, the spacecraft, the ground stations and the launch.",
        "Les licences s’enregistrent pour la mission, le satellite, les stations sol et le lancement."),
    ("diagrams", "*"): (
        "The diagrams are drawn for the mission, the spacecraft and the ground segment.",
        "Les schémas sont tracés pour la mission, le satellite et le segment sol."),
}


def _fr(text: str) -> str:
    """French spacing: a no-break space before a colon, a narrow one before a semicolon."""
    return text.replace(" :", "\u00a0:").replace(" ;", "\u202f;")


def known(tab: str) -> bool:
    return tab in LABELS


def place_of(el: dict | None, index: dict[str, dict]) -> str:
    """The row of the table an element falls in. No element (the top of the study) is the mission.

    A parentless spacecraft of an older tree without a mission element is in ``space``, as it is
    for the budget rule; an unknown segment value is read as ``space`` too, so a study never
    loses a tab because of a label this table does not know."""
    if el is None or bl.is_mission_level(el, index):
        return "mission"
    seg = str(effective_segment(el, index) or "space").lower()
    return seg if seg in TABLE else "space"


def applies(tab: str, el: dict | None, index: dict[str, dict]) -> bool:
    """True when ``tab`` is offered on ``el`` (table in the module text)."""
    return tab in TABLE[place_of(el, index)]


def applicable_tabs(el: dict | None, index: dict[str, dict]) -> list[str]:
    offered = TABLE[place_of(el, index)]
    return [t for t in TABS if t in offered]


def reason(tab: str, el: dict | None, index: dict[str, dict]) -> dict[str, str]:
    """Why ``tab`` is not offered on ``el`` (English and French)."""
    place = place_of(el, index)
    lab = LABELS.get(tab, {"en": tab, "fr": tab})
    if tab in SPACECRAFT_TABS:
        if place == "mission":
            return {
                "en": f"{lab['en']} describes one spacecraft, so it is offered from the space segment down. "
                      f"Open it on the spacecraft.",
                "fr": _fr(f"L’onglet {lab['fr']} décrit un satellite : il est proposé à partir du segment spatial. "
                          f"Ouvrez-le sur le satellite."),
            }
        en_seg, fr_seg = _SEG.get(place, (place, place))
        return {
            "en": f"{lab['en']} describes a spacecraft. The {en_seg} has none, so the tab is offered from the "
                  f"space segment down.",
            "fr": _fr(f"L’onglet {lab['fr']} décrit un satellite. Le {fr_seg} n’en contient pas : l’onglet est "
                      f"proposé à partir du segment spatial."),
        }
    en, fr = _REASONS.get((tab, place)) or _REASONS.get((tab, "*")) or (
        f"{lab['en']} is not offered at this place.", f"L’onglet {lab['fr']} n’est pas proposé à cet endroit.")
    return {"en": en, "fr": _fr(fr)}


def _path(el: dict, index: dict[str, dict]) -> list[dict[str, Any]]:
    """Root → element, as the workbench's breadcrumb wants it."""
    out: list[dict[str, Any]] = []
    cur: dict | None = el
    seen = 0
    while cur is not None and seen < 50:
        out.append({"id": cur["id"], "name": cur.get("name", ""), "type": cur.get("element_type")})
        cur = index.get(cur.get("parent_id") or "")
        seen += 1
    return list(reversed(out))


def open_at(tab: str, index: dict[str, dict], study_id: str | None) -> dict[str, Any] | None:
    """Where a tab can be opened in this study: the mission for a tab offered there, else the
    first spacecraft (or the space segment while it has none). ``{element_id, name, path}`` with
    ``element_id`` None for the top of the study; None when the study has no such place yet."""
    if tab in TABLE["mission"]:
        return {"element_id": None, "name": "", "place": "mission", "path": []}
    live = [e for e in index.values() if e.get("study_id") == study_id and not e.get("deleted_at")]
    live.sort(key=lambda e: str(e.get("created_at") or ""))
    space = [e for e in live if e.get("element_type") not in bl.NON_PRODUCT_TYPES and place_of(e, index) == "space"]
    for etype in ("system", "segment"):
        hit = next((e for e in space if e.get("element_type") == etype), None)
        if hit is not None:
            return {"element_id": hit["id"], "name": hit.get("name", ""), "place": "space", "path": _path(hit, index)}
    if space:
        return {"element_id": space[0]["id"], "name": space[0].get("name", ""), "place": "space",
                "path": _path(space[0], index)}
    return None


def view(el: dict | None, index: dict[str, dict], study_id: str | None) -> dict[str, Any]:
    """The answer of ``GET /studies/{id}/tab-levels``: the place of the element in view and every
    tab with ``applicable``; a tab that is not offered carries its ``reason`` and ``open_at``."""
    place = place_of(el, index)
    tabs = []
    for t in TABS:
        ok = t in TABLE[place]
        row: dict[str, Any] = {"id": t, "label": LABELS[t], "applicable": ok}
        if not ok:
            row["reason"] = reason(t, el, index)
            row["open_at"] = open_at(t, index, study_id)
        tabs.append(row)
    return {"element_id": el.get("id") if el else None, "place": place, "place_label": PLACE_LABELS[place],
            "applicable_tabs": [t["id"] for t in tabs if t["applicable"]], "tabs": tabs}


def table() -> dict[str, Any]:
    """The whole table, for the documentation and for a client that wants it in one call."""
    return {"tabs": [{"id": t, "label": LABELS[t]} for t in TABS],
            "places": [{"id": p, "label": PLACE_LABELS[p], "tabs": [t for t in TABS if t in TABLE[p]]} for p in PLACES]}


def markdown_table(lang: str = "en") -> str:
    """The table as Markdown (one row per tab, one column per place), for reports."""
    head = ["Tab" if lang != "fr" else "Onglet", "Mission", "Space" if lang != "fr" else "Spatial",
            "Ground" if lang != "fr" else "Sol", "Launch" if lang != "fr" else "Lancement",
            "User" if lang != "fr" else "Utilisateur", "Operations" if lang != "fr" else "Opérations"]
    yes, no = ("yes", "no") if lang != "fr" else ("oui", "non")
    rows = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for t in TABS:
        rows.append("| " + " | ".join([LABELS[t][lang if lang in ("en", "fr") else "en"],
                                      *[yes if t in TABLE[p] else no for p in PLACES]]) + " |")
    return "\n".join(rows)


__all__ = ["LABELS", "PLACES", "PLACE_LABELS", "SPACECRAFT_TABS", "TABLE", "TABS", "applicable_tabs", "applies",
           "known", "markdown_table", "open_at", "place_of", "reason", "table", "view"]
