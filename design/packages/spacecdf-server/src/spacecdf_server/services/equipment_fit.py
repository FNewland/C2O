"""SpaceCDF — does a catalogue part fit the design as it stands? (equipment picker, Dec 2026)

``fit_candidates`` tries every candidate part of a picker list against the parts the study
already holds, and says what would change **before** the part is chosen. It makes no rule of
its own. Each candidate is put into a copy of the study's elements and the copy goes through
the checks the design already runs:

* the stack builder (``services/stack_builder.evaluate``): envelope, stack height, collisions,
  keep-outs, protrusions, centre of gravity, star-tracker view, and the PC/104 header pin check
  through the GenCube core (``services/stack_gencube.pin_check``);
* the interface check (``spacecdf_common.models.cubesat_standards.check_interface_compatibility``)
  between the candidate and the on-board computer (a data bus in common: a caution when there is
  none) and the power system (a supply voltage in common: a conflict when there is none), or, when
  the candidate is itself the computer or the power system, between it and every chosen unit.

The status of a candidate is the difference between the trial and the design now:

``conflict``  a check that was not failing now fails
``caution``   a check that passed now warns
``unknown``   a check could not be made (data missing), or the candidate's mechanical data are
              class defaults; a check with no data is never shown as a fit
``fits``      no check got worse

A candidate with a conflict can still be selected: the conflict then shows in the stack
builder and the compliance matrix until something else changes. Nothing is written here.
"""
from __future__ import annotations

import copy
from typing import Any

from . import stack_builder as sb

CANDIDATE_ID = "__candidate__"
RANK = {"pass": 0, "info": 0, "not_applicable": 0, "warn": 1, "not_evaluated": 2, "not_checked": 2, "fail": 3}
STATUS_OF = {1: "caution", 2: "unknown", 3: "conflict"}
ORDER = {"fits": 0, "caution": 1, "unknown": 2, "conflict": 3}
OBC_ROLES = {"obc"}
EPS_ROLES = {"eps"}
#: Categories with no data link to the computer: the bus check says nothing about them.
NO_BUS = {"antenna", "solar_panel", "solar_cell", "battery", "cubesat_structure", "deployer", "mechanical_hardware",
          "thermal_hardware", "harnesses", "payload_optic", "deorbit_device"}
#: Categories that are sources or passive: the "supply voltage in common with the power system" check is for loads.
#: A battery's voltage is the power system's input, not one of its output rails, so comparing the two would mislead.
NO_RAIL = NO_BUS | {"eps_board"}
SOURCE_ROLES = {"battery", "solar"}


def _txt(v: Any) -> dict[str, str]:
    if isinstance(v, dict):
        return {"en": str(v.get("en") or ""), "fr": str(v.get("fr") or v.get("en") or "")}
    if isinstance(v, (list, tuple)) and len(v) == 2:
        return {"en": str(v[0]), "fr": str(v[1])}
    return {"en": str(v or ""), "fr": str(v or "")}


def _checks(real: dict | None) -> dict[str, dict]:
    return {str(c.get("id")): c for c in (real or {}).get("checks") or []}


def _reason(check: dict, status: str) -> dict[str, Any]:
    label, detail = _txt(check.get("label")), _txt(check.get("detail"))
    return {"check": check.get("id"), "status": status,
            "en": f"{label['en']}: {detail['en']}".strip(": "), "fr": f"{label['fr']} : {detail['fr']}".strip(": ")}


def compare(base: dict | None, trial: dict | None) -> tuple[list[dict], list[dict]]:
    """(worse, better): checks of the trial that rank worse than in the base, and those that rank better."""
    b, t = _checks(base), _checks(trial)
    worse, better = [], []
    for cid, c in t.items():
        new, old = RANK.get(c.get("status"), 2), RANK.get((b.get(cid) or {}).get("status"), 0)
        if new > old:
            worse.append(_reason(c, STATUS_OF[new]))
        elif new < old:
            better.append(_reason(c, "fits"))
    return worse, better


def in_categories(comp: dict, files: list[str]) -> bool:
    """True when a KB record belongs to one of the picker's category files (``obcs`` holds category ``obc``)."""
    cat = str(comp.get("category") or "")
    return bool(cat) and any(f in (cat, cat + "s", cat + "es", (cat[:-1] + "ies") if cat.endswith("y") else None) for f in files)


def pin_reasons(base: dict | None, trial: dict | None) -> list[dict]:
    """What the PC/104 pin check says about the candidate itself. The stack check keeps one status for the whole
    stack, so a candidate that adds a pin finding to a stack already failing, or that has no pin table in a stack
    already "not checked", would otherwise read as no change."""
    b, t = _checks(base).get("STACK-PC104") or {}, _checks(trial).get("STACK-PC104") or {}
    out: list[dict] = []
    for up in t.get("uploads") or []:
        if up.get("element_id") == CANDIDATE_ID:
            msg = _txt(up.get("message"))
            out.append({"check": "STACK-PC104", "status": "unknown", "en": "Header pins not checked. " + msg["en"],
                        "fr": "Broches du connecteur non vérifiées. " + msg["fr"]})
    def key(f: dict) -> str:
        return _txt(f.get("message") or f.get("text") or f).get("en") or str(f)
    had = {key(f) for f in b.get("pin_findings") or []}
    for f in t.get("pin_findings") or []:
        if key(f) not in had and RANK.get(t.get("status"), 0) >= 1:
            sev = str(f.get("severity") or f.get("status") or "")
            msg = _txt(f.get("message") or f.get("text") or key(f))
            out.append({"check": "STACK-PC104", "status": "conflict" if sev in ("error", "fail") else "caution",
                        "en": "Header pins: " + msg["en"], "fr": "Broches du connecteur : " + msg["fr"]})
    return out


def candidate_element(comp: dict, domain: str | None, parent_id: str | None) -> dict[str, Any]:
    """An element as the product tree would hold it if this KB part were added."""
    return {"id": CANDIDATE_ID, "name": str(comp.get("name") or comp.get("id") or "candidate"), "element_type": "component",
            "parent_id": parent_id, "kb_component_id": comp.get("id"), "subsystem_domain": domain, "segment": "space",
            "mass_kg": comp.get("mass_kg"), "quantity": 1, "manufacturer": comp.get("manufacturer"),
            "kb_spec": {"gencube_ref": comp.get("gencube_ref")} if comp.get("gencube_ref") else None}


def _kb_of(elements: list[dict]) -> dict[str, dict]:
    from .rule_inputs import kb_component
    return {e["id"]: (kb_component(e) or {}) for e in elements if e.get("kb_component_id")}


def _same_category(comp: dict, elements: list[dict], kb: dict[str, dict]) -> list[dict]:
    cat = comp.get("category")
    return [e for e in elements if cat and (kb.get(e["id"]) or {}).get("category") == cat and e.get("element_type") == "component"]


def _pair(candidate: dict, other_name: str, other: dict, kind: str) -> dict | None:
    """One interface check between the candidate and a chosen part, as a reason, or None when nothing to report.

    ``kind`` "bus": no data protocol in common with the on-board computer. This is a caution, not a conflict: the
    unit may be hosted by another unit (a sensor on the attitude computer, a camera on the payload controller) or
    need an interface board. ``kind`` "rail": no supply voltage in common with the power system, a conflict.
    Data missing on the candidate's side is "unknown"; data missing on the chosen part is that part's finding.
    """
    from spacecdf_common.models.cubesat_standards import check_interface_compatibility, component_protocols
    r = check_interface_compatibility(candidate, dict(other, name=other_name))
    if kind == "bus":
        hit = next((m for m in r.incompatibilities if m.startswith("No shared bus protocol")), None)
        if hit:
            return {"check": "INTERFACE-BUS", "status": "caution",
                    "en": f"No data bus in common with {other_name}; it needs another host unit or an interface board. {hit}",
                    "fr": f"Aucun bus de données commun avec {other_name} ; il faut une autre unité hôte ou une carte d'interface. {hit}"}
        if not component_protocols(candidate):
            return {"check": "INTERFACE-BUS", "status": "unknown",
                    "en": f"Data bus with {other_name} not checked: this part lists no interfaces",
                    "fr": f"Bus de données avec {other_name} non vérifié : cette pièce ne déclare aucune interface"}
        return None
    hit = next((m for m in r.incompatibilities if m.startswith("Voltage mismatch")), None)
    if hit:
        return {"check": "INTERFACE-RAIL", "status": "conflict", "en": f"No supply voltage in common with {other_name}. {hit}",
                "fr": f"Aucune tension d'alimentation commune avec {other_name}. {hit}"}
    return None


def interface_reasons(comp: dict, units: list[dict], kb: dict[str, dict], skip: set[str]) -> list[dict]:
    """Data bus against the computer and supply rail against the power system; the reverse when the candidate is one of them."""
    out: list[dict] = []
    role_of = {u["id"]: u.get("role") for u in units}
    name_of = {u["id"]: u.get("name") for u in units}
    cat = str(comp.get("category") or "")
    is_obc, is_eps = cat == "obc", cat == "eps_board"
    for uid, other in kb.items():
        if uid in skip or uid not in role_of or not other:
            continue
        role = role_of[uid]
        ocat = str(other.get("category") or "")
        if is_obc:
            r = None if role in OBC_ROLES or ocat in NO_BUS else _pair(comp, name_of[uid], other, "bus")
        elif is_eps:
            r = None if role in EPS_ROLES | SOURCE_ROLES or ocat in NO_RAIL else _pair(comp, name_of[uid], other, "rail")
        elif role in OBC_ROLES:
            r = None if cat in NO_BUS else _pair(comp, name_of[uid], other, "bus")
        elif role in EPS_ROLES:
            r = None if cat in NO_RAIL else _pair(comp, name_of[uid], other, "rail")
        else:
            continue
        if r:
            out.append(r)
    return out


def fit_candidates(elements: list[dict], interfaces: list[dict], components: list[dict], *, domain: str | None,
                   form_factor: str | None, layout_spec: dict | None = None, alt_km: float | None = None,
                   mode: str = "auto") -> dict[str, Any]:
    """Try each KB component against the study. ``mode``: ``add``, ``replace`` (the one chosen part of the same
    category) or ``auto`` (replace when exactly one part of that category is chosen, else add).

    Returns ``{applicable, reason?, against: [unit names], items: {component id: fit}}``; a fit is
    ``{status, mode, replaces?, reasons: [...], clears: [...], assumed: [...]}``.
    """
    from .product_tree import primary_spacecraft

    stackable = sb.applicable(form_factor)
    env = sb.envelope(form_factor) if stackable else None
    kb = _kb_of(elements)
    base_units = sb.collect_units(elements) if stackable else []
    base = None
    spec = None
    if stackable:
        spec, _ = sb.normalise_spec(layout_spec or {}, base_units, env)
        base = sb.evaluate(spec, base_units, env, interfaces=interfaces, orbit_alt_km=alt_km)
    sc = primary_spacecraft(elements)
    items: dict[str, Any] = {}
    for comp in components:
        cid = str(comp.get("id") or "")
        if not cid:
            continue
        same = _same_category(comp, elements, kb)
        already = [e for e in same if e.get("kb_component_id") == cid]
        if already:
            items[cid] = {"status": "current", "mode": "current", "reasons": [], "clears": [], "assumed": []}
            continue
        replace = same[0] if (mode == "replace" and same) or (mode == "auto" and len(same) == 1) else None
        trial_elements = [copy.copy(e) for e in elements if replace is None or e["id"] != replace["id"]]
        cand = candidate_element(comp, domain, (replace or {}).get("parent_id") or (sc or {}).get("id"))
        trial_elements.append(cand)
        reasons: list[dict] = []
        clears: list[dict] = []
        assumed: list[str] = []
        try:
            if stackable:
                units = sb.collect_units(trial_elements)
                mine = next((u for u in units if u["id"] == CANDIDATE_ID), None)
                if mine is not None:
                    tspec, _ = sb.normalise_spec(spec or {}, units, env)
                    trial = sb.evaluate(tspec, units, env, interfaces=interfaces, orbit_alt_km=alt_km)
                    reasons, clears = compare(base, trial)
                    extra = pin_reasons(base, trial)
                    if any(r["status"] != "unknown" for r in extra):
                        reasons = [r for r in reasons if r["check"] != "STACK-PC104"]   # the per-pin lines say it better
                    reasons += extra
                    assumed = [str(a) for a in (mine.get("mech") or {}).get("assumptions") or []]
            else:
                units = []
            skip = {replace["id"]} if replace else set()
            reasons += interface_reasons(comp, sb.collect_units(trial_elements) if not stackable else units, kb, skip)
        except Exception as exc:  # noqa: BLE001 — a candidate that cannot be tried is "unknown", never a fit
            reasons = [{"check": "TRIAL", "status": "unknown", "en": f"Could not be tried: {type(exc).__name__}: {exc}"[:300],
                        "fr": f"Essai impossible : {type(exc).__name__} : {exc}"[:300]}]
        status = max((r["status"] for r in reasons), key=lambda s: ORDER[s], default="fits")
        if status == "fits" and assumed:
            status = "unknown"
            reasons = [{"check": "MECH-DATA", "status": "unknown",
                        "en": "No check got worse, but the mechanical data of this part are class defaults: " + "; ".join(assumed[:3]),
                        "fr": "Aucune vérification ne se dégrade, mais les données mécaniques de cette pièce sont des valeurs par défaut de sa classe : " + "; ".join(assumed[:3])}]
        items[cid] = {"status": status, "mode": "replace" if replace else "add",
                      "replaces": {"id": replace["id"], "name": replace.get("name")} if replace else None,
                      "reasons": sorted(reasons, key=lambda r: -ORDER[r["status"]]), "clears": clears, "assumed": assumed}
    return {"applicable": True, "stack_checked": stackable,
            "reason": None if stackable else {"en": "Not a CubeSat form factor: only the interface checks were made.",
                                              "fr": "Pas un facteur de forme CubeSat : seules les vérifications d'interface ont été faites."},
            "against": [u["name"] for u in base_units] or [str(e.get("name")) for e in elements if e.get("kb_component_id")],
            "items": items}
