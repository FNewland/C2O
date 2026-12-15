"""SpaceCDF — stack pin check through the GenCube core (finding B-01, December 2026 review).

``pin_check(boards, profile_id)`` replaces the old vendor-count advisory of the stack builder.
Each stack board of the layout is mapped to a GenCube part record through the ``gencube_ref``
field of its KB record (or of the element's ``kb_spec``; a part selected from the GenCube source
has the id ``gencube:<core id>``). The boards are then checked with
``gencube.core.check_boards`` against a backbone profile.

The result never says "pass" when the check could not be made:

* ``not_checked``: the GenCube core is not installed, the profile is not found, or the pin table
  of at least one board is missing. The detail reads "Not checked: pin data missing" and lists,
  per board, what to define or upload.
* ``fail``: the core found a pin, bus or grounding error among the boards.
* ``warn``: only warnings, or the pins are clean while another data group the check uses
  (electrical limits, grounding) is still missing.
* ``pass``: every board has its data and the core reports no error and no warning.

``gencube.core`` is imported lazily; SpaceCDF runs without it.
"""
from __future__ import annotations

from typing import Any

DEFAULT_PROFILE = "GC-A"
NOT_CHECKED = ("Not checked: pin data missing", "Non vérifié : données de brochage manquantes")


def _kb(board: dict) -> dict:
    try:
        from .rule_inputs import kb_component
        return kb_component({"kb_component_id": board.get("kb_id")}) or {}
    except Exception:  # noqa: BLE001 — the KB is optional here
        return {}


def gencube_ref_of(board: dict) -> tuple[str | None, dict[str, str]]:
    """``(core id, option choices)`` of a stack board, or ``(None, {})``.

    Read from the board's own ``gencube_ref`` (a string or ``{id, options}``), its ``kb_spec``,
    a ``gencube:`` KB id, then the KB record's ``gencube_ref``.
    """
    kb_id = str(board.get("kb_id") or "")
    for ref in (board.get("gencube_ref"), (board.get("kb_spec") or {}).get("gencube_ref"),
                kb_id[len("gencube:"):] if kb_id.startswith("gencube:") else None,
                _kb(board).get("gencube_ref") if kb_id else None):
        if isinstance(ref, dict) and ref.get("id"):
            return str(ref["id"]), dict(ref.get("options") or {})
        if isinstance(ref, str) and ref:
            return ref, {}
    return None, {}


def _need(name: str, en: str, fr: str, **extra: Any) -> dict:
    return {"board": name, "message": {"en": f"{name}: {en}", "fr": f"{name} : {fr}"}, **extra}


def _result(state: str, status: str, en: str, fr: str, **extra: Any) -> dict:
    return {"state": state, "status": status, "detail": (en, fr), "findings": [], "uploads": [],
            "adapters": [], "profile": None, "checked": [], **extra}


def pin_check(boards: list[dict], profile_id: str | None = None) -> dict[str, Any]:
    """Pin, bus and grounding check of the stack boards. See the module docstring for the states.

    ``boards``: placements or units with ``name``, ``element_id``, ``kb_id`` (and optionally
    ``gencube_ref``), in stack order.
    """
    profile_id = profile_id or DEFAULT_PROFILE
    if not boards:
        return _result("no_boards", "not_evaluated", "No PC/104 unit.", "Aucune unité PC/104.")
    names = [str(b.get("name") or b.get("element_id") or "?") for b in boards]

    def all_missing(reason_en: str, reason_fr: str, state: str = "not_checked") -> dict:
        ups = [_need(n, "define the stack pin table or upload the vendor interface document",
                     "définir le brochage d’empilement ou téléverser le document d’interface du fournisseur")
               for n in names]
        return _result(state, "warn",
                       f"{NOT_CHECKED[0]} ({reason_en}). Define or upload: {', '.join(names)}.",
                       f"{NOT_CHECKED[1]} ({reason_fr}). À définir ou à téléverser : {', '.join(names)}.",
                       uploads=ups, profile=profile_id)

    try:
        import gencube.core as core  # noqa: PLC0415 — optional dependency, imported on use
        from spacecdf_kb.sources import core_source
    except Exception:  # noqa: BLE001
        return all_missing("GenCube core not installed", "noyau GenCube non installé")
    src = core_source()
    cat = src.catalogue
    if cat is None:
        return all_missing("GenCube catalogue not found", "catalogue GenCube introuvable")
    try:
        profile = cat.profile(profile_id)
    except Exception:  # noqa: BLE001
        return all_missing(f"backbone profile {profile_id} not found", f"profil d’épine dorsale {profile_id} introuvable")

    resolved: list[tuple[str, Any]] = []
    core_ids: list[str] = []
    uploads: list[dict] = []
    seen: dict[str, int] = {}
    for b, n in zip(boards, names):
        ref, options = gencube_ref_of(b)
        if not ref:
            uploads.append(_need(n, "no GenCube part record linked: define the stack pin table or upload the vendor "
                                    "interface document",
                                 "aucune fiche GenCube liée : définir le brochage d’empilement ou téléverser le "
                                 "document d’interface du fournisseur", element_id=b.get("element_id")))
            continue
        try:
            part = core.apply_options(cat.part(ref), options)
            st = core.part_status(cat, ref)
        except Exception as exc:  # noqa: BLE001 — unknown id, bad option
            uploads.append(_need(n, f"GenCube record {ref} not readable ({exc})",
                                 f"fiche GenCube {ref} illisible ({exc})", element_id=b.get("element_id"), part=ref))
            continue
        pins_state = next((str(getattr(g.status, "value", g.status)) for g in st.groups
                           if str(getattr(g.group, "value", g.group)) == "pins"), "missing")
        if pins_state != "complete" and not part.stack.pins:
            docs = [u.vendor_document for g in st.groups if str(getattr(g.group, "value", g.group)) == "pins"
                    for u in g.needs_upload if u.vendor_document]
            doc = docs[0] if docs else None
            uploads.append(_need(
                n, f"pin table missing in GenCube record {ref}: define it or upload "
                   + (f"\"{doc}\"" if doc else "the vendor interface document"),
                f"brochage absent de la fiche GenCube {ref} : le définir ou téléverser "
                + (f"« {doc} »" if doc else "le document d’interface du fournisseur"),
                element_id=b.get("element_id"), part=ref, vendor_document=doc))
            continue
        seen[n] = seen.get(n, 0) + 1
        label = n if seen[n] == 1 else f"{n}#{seen[n]}"
        resolved.append((label, part))
        core_ids.append(ref)

    findings: list[dict] = []
    adapters: list[dict] = []
    incomplete_other: list[dict] = []
    if len(resolved) >= 1:
        comp = core.design_completeness(cat, core_ids)
        try:
            from gencube.core.completeness import STACK_CHECK_GROUPS  # noqa: PLC0415
            comp = core.design_completeness(cat, core_ids, STACK_CHECK_GROUPS)
        except Exception:  # noqa: BLE001 — older core: all groups
            pass
        res = core.check_boards(profile, resolved, comp)
        for f in res.findings:
            findings.append({"code": f.code, "severity": f.severity, "pin": f.pin, "boards": list(f.parts),
                             "message": {"en": f.message("en"), "fr": f.message("fr")}})
        for label, prop in (res.adapters or {}).items():
            adapters.append({"board": label, "part": prop.part, "blank": str(getattr(prop.blank, "value", prop.blank)),
                             "blocked_pins": list(prop.blocked_pins), "hazard_pins": list(prop.hazard_pins)})
        for u in comp.uploads:
            g = str(getattr(u.group, "value", u.group))
            if g != "pins":
                incomplete_other.append({"part": u.part, "group": g, "item": u.item,
                                         "vendor_document": u.vendor_document})

    errors = [f for f in findings if f["severity"] == "error"]
    warnings = [f for f in findings if f["severity"] == "warning"]
    checked = [label for label, _ in resolved]
    base = {"findings": findings, "uploads": uploads, "adapters": adapters, "profile": profile_id,
            "checked": checked, "incomplete_groups": incomplete_other}

    def lead(fs: list[dict], lang: str, n: int = 4) -> str:
        return " ".join(f["message"][lang] for f in fs[:n]) + (f" (+{len(fs) - n})" if len(fs) > n else "")

    if uploads:
        en = (f"{NOT_CHECKED[0]} for {len(uploads)} of {len(boards)} stack board(s): "
              + "; ".join(u["message"]["en"] for u in uploads) + ".")
        fr = (f"{NOT_CHECKED[1]} pour {len(uploads)} carte(s) d’empilement sur {len(boards)} : "
              + "; ".join(u["message"]["fr"] for u in uploads) + ".")
        if checked:
            en += (f" Boards compared against {profile_id}: {', '.join(checked)}; "
                   f"{len(errors)} error(s), {len(warnings)} warning(s). " + lead(errors or warnings, "en"))
            fr += (f" Cartes comparées au profil {profile_id} : {', '.join(checked)} ; "
                   f"{len(errors)} erreur(s), {len(warnings)} avertissement(s). " + lead(errors or warnings, "fr"))
        return _result("not_checked", "fail" if errors else "warn", en.strip(), fr.strip(), **base)
    if errors:
        return _result("checked", "fail",
                       f"Pin check against {profile_id}: {len(errors)} error(s), {len(warnings)} warning(s). " + lead(errors, "en"),
                       f"Vérification du brochage avec {profile_id} : {len(errors)} erreur(s), {len(warnings)} avertissement(s). "
                       + lead(errors, "fr"), **base)
    if warnings or incomplete_other:
        gaps = sorted({f"{u['part']}: {u['group']}" for u in incomplete_other})
        en = f"Pin check against {profile_id}: no pin error on {len(checked)} board(s), {len(warnings)} warning(s). " + lead(warnings, "en")
        fr = (f"Vérification du brochage avec {profile_id} : aucune erreur de broche sur {len(checked)} carte(s), "
              f"{len(warnings)} avertissement(s). " + lead(warnings, "fr"))
        if gaps:
            en += f" Data still missing (define or upload): {'; '.join(gaps)}."
            fr += f" Données encore manquantes (à définir ou à téléverser) : {' ; '.join(gaps)}."
        return _result("checked_incomplete" if incomplete_other else "checked", "warn", en.strip(), fr.strip(), **base)
    return _result("checked", "pass",
                   f"Pin check against {profile_id}: {len(checked)} board(s), no conflict.",
                   f"Vérification du brochage avec {profile_id} : {len(checked)} carte(s), aucun conflit.", **base)
