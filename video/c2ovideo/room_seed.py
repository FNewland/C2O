"""Setup helper for the videos filmed from inside one role of a class room (V-SEAT-*, V-SCDF-25..27).

The Northern Fire and Ice study is seeded as for the walkthrough (``nfi_seed.seed``) with the
9-role room and its two optional roles, but nobody is placed in a role by the seed. Then the room
is filled with the invented people of the WP6 walk-through (``design/tests/e2e_wp6/walkthrough.py``,
"Ana Testperson" and so on, laptop identities, no e-mail): the person filmed holds one role with a
classmate, and every other role has one or two people. The instructor's week is set (WP7 task
list). Storyboards call it before the capture::

    - python: {call: "video/c2ovideo/room_seed.py:room", app: spacecdf, save: study,
               kwargs: {role: power_engineer, stage: S1, week: 3}}
    - goto: {app: spacecdf, path: "/?lang={lang}", settle: 0.5}
    - storage: {key: scdf.client_id, value: vidana}
    - storage: {key: spacecdf-username, value: Ana Testperson}
    - goto: {app: spacecdf, path: "/?study=${study}&lang={lang}", settle: 2}

Kept out of ``helpers.py`` so that adding it does not change the fingerprint of every other video.
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

#: the person filmed (the browser's ``scdf.client_id`` and typed name)
ME = ("vidana", "Ana Testperson")
#: invented classmates, as in design/tests/e2e_wp6/walkthrough.py (no address: laptop identities)
CLASSMATES = [("vidbram", "Bram Testperson"), ("vidchloe", "Chloe Testperson"), ("viddev", "Dev Testperson"),
              ("videitan", "Eitan Testperson"), ("vidfatou", "Fatou Testperson"), ("vidgus", "Gus Testperson"),
              ("vidhana", "Hana Testperson"), ("vidines", "Ines Testperson"), ("vidjules", "Jules Testperson"),
              ("vidkofi", "Kofi Testperson"), ("vidlea", "Lea Testperson"), ("vidmilo", "Milo Testperson"),
              ("vidnadia", "Nadia Testperson"), ("vidomar", "Omar Testperson"), ("vidpriya", "Priya Testperson"),
              ("vidquinn", "Quinn Testperson"), ("vidrosa", "Rosa Testperson"), ("vidsami", "Sami Testperson")]
#: the roles of the 9-role room with its two optional roles (nfi recording seed), in seats.yaml order
ROLES = ("team_leader", "systems_engineer", "mission_analyst", "payload_lead", "power_engineer", "aocs_engineer",
         "comms_engineer", "thermal_engineer", "structures_engineer", "propulsion_engineer", "cost_engineer")


def _as(client, cid: str, name: str, seat: str = ""):
    h = {**getattr(client, "headers", {}), "X-C2O-Client": cid, "X-C2O-Name": name}
    if seat:
        h["X-C2O-Seat"] = seat
    return type(client)(client.base, h)


def plan(role: str, shared: bool = True) -> list[tuple[str, str, str]]:
    """(client id, name, role) of everyone placed in the room: the person filmed in ``role`` (with
    one classmate when ``shared``), then one classmate in every other role, then a second person
    in the Team leader, Systems and Customer roles. Deterministic."""
    if role not in ROLES + ("customer",):
        raise ValueError(f"unknown role {role!r}")
    out = [(ME[0], ME[1], role)]
    mates = iter(CLASSMATES)
    if shared:
        cid, name = next(mates)
        out.append((cid, name, role))
    for r in ROLES:
        if r != role:
            cid, name = next(mates)
            out.append((cid, name, r))
    for r in ("customer", "customer"):
        if r != role:
            cid, name = next(mates)
            out.append((cid, name, r))
    return out


def room(client, role: str, stage: str = "S1", week: int = 3, after: str = "", inputs: str = "",
         shared: bool = True, name: str = "NFI Team") -> str:
    """Seed the study (``nfi_seed.seed`` with the team preset, nobody claimed), put the people of
    ``plan(role)`` in their roles, make ``role`` the filmed person's active role, and set the
    instructor's week. Returns the study id."""
    if str(REPO / "video") not in sys.path:      # loaded by file path from a storyboard
        sys.path.insert(0, str(REPO / "video"))
    from c2ovideo import nfi_seed

    study = nfi_seed.seed(client, stage=stage, after=after, team=True, claim=False, name=name, inputs=inputs)
    for cid, pname, r in plan(role, shared):
        _as(client, cid, pname).post(f"/api/studies/{study}/team/claim", json={"seats": [r]}).raise_for_status()
    set_week(client, study, week)
    return study


def set_week(client, study: str, week: int) -> None:
    """The instructor sets the week the class is on (``stack.INSTRUCTOR``, the server's list)."""
    from c2ovideo import stack
    prof = type(client)(client.base, {**getattr(client, "headers", {}),
                                      "X-Goog-Authenticated-User-Email": f"accounts.google.com:{stack.INSTRUCTOR}"})
    prof.put(f"/api/guide/{study}/stage", json={"week": int(week), "unlocked": []}).raise_for_status()


#: The filmed person's decision records of class 1 (V-SCDF-25), in the logbook's record shape
#: (logbook/decisions.py clean_record). Invented; the Northern Fire and Ice need of the seed.
CLASS1_RECORDS = {
    "en": [
        {"decision_id": "D-1.4-PROBLEM",
         "choice": "Seasonal wildfire scars and river ice in northern communities, observed at the scale they need",
         "rationale": "The communities named both hazards in the interviews; free missions cannot be tasked by them.",
         "open_issues": "Which sites the communities choose."},
        {"decision_id": "D-1.4-SPACE",
         "options": [{"name": "Use Sentinel-2 and Landsat only"}, {"name": "Drones at each site"},
                     {"name": "A dedicated CubeSat", "summary": "tasked by the communities"}],
         "choice": "A dedicated CubeSat, with Sentinel-2 and Landsat kept as the reference",
         "rationale": "Only a dedicated satellite can be tasked by the communities and image at night.",
         "consequences": "Costs a launch and a ground segment; the free missions are used to calibrate it."},
        {"decision_id": "D-1.4-ARCHITECTURE",
         "options": [{"name": "One 3U CubeSat"}, {"name": "Two 3U CubeSats"}],
         "choice": "One 3U CubeSat, four ground stations and mission control in Ottawa",
         "rationale": "One spacecraft meets the revisit of a seasonal product within the programme budget."},
    ],
    "fr": [
        {"decision_id": "D-1.4-PROBLEM",
         "choice": "Les cicatrices de feux et la glace des rivières dans les communautés du Nord, observées à l’échelle dont elles ont besoin",
         "rationale": "Les communautés ont nommé les deux aléas lors des entretiens ; elles ne peuvent pas programmer les missions gratuites.",
         "open_issues": "Les sites que les communautés choisiront."},
        {"decision_id": "D-1.4-SPACE",
         "options": [{"name": "Sentinel-2 et Landsat seulement"}, {"name": "Des drones sur chaque site"},
                     {"name": "Un CubeSat dédié", "summary": "programmé par les communautés"}],
         "choice": "Un CubeSat dédié, avec Sentinel-2 et Landsat comme référence",
         "rationale": "Seul un satellite dédié peut être programmé par les communautés et prendre des images de nuit.",
         "consequences": "Il faut un lancement et un segment sol ; les missions gratuites servent à l’étalonner."},
        {"decision_id": "D-1.4-ARCHITECTURE",
         "options": [{"name": "Un CubeSat 3U"}, {"name": "Deux CubeSat 3U"}],
         "choice": "Un CubeSat 3U, quatre stations sol et le centre de contrôle à Ottawa",
         "rationale": "Un seul satellite assure la revisite d’un produit saisonnier dans le budget du programme."},
    ],
}


def records_b64(lang: str = "en", which: str = "class1") -> str:
    """The records above as base64 JSON, for a storyboard ``js`` action that posts them to the
    logbook from the filmed browser (its own logbook cookie), with the study open::

        - python: {call: "video/c2ovideo/room_seed.py:records_b64", args: ["${lang}"], save: recs}
        - js: "(async () => { ... JSON.parse(decodeURIComponent(escape(atob('${recs}')))) ... })()"
    """
    import base64
    import json
    data = {"class1": CLASS1_RECORDS}[which][lang if lang in ("en", "fr") else "en"]
    return base64.b64encode(json.dumps(data, ensure_ascii=False).encode("utf-8")).decode("ascii")


#: posts each record of ``recs`` to the logbook as a decision of the open study, from the page
#: (the logbook cookie is this browser's; the X-C2O headers name the person, as the app does)
LOGBOOK_JS = ("(async () => { const recs = JSON.parse(decodeURIComponent(escape(atob('${recs}')))); "
              "for (const r of recs) { await fetch('/api/logbook/entries', {method: 'POST', credentials: 'same-origin', "
              "headers: {'Content-Type': 'application/json', 'X-C2O-Client': '" + ME[0] + "', "
              "'X-C2O-Name': encodeURIComponent('" + ME[1] + "')}, body: JSON.stringify({kind: 'decision', tool: 'design', "
              "lang: '${lang}', text: '-', record: r, context: {study_id: '${study}', level: 0}})}); } })()")


def change_mass(client, study: str, role: str, match: str, mass_kg: float, filmed_role: str = "") -> str:
    """Off camera, the classmate in ``role`` (``plan(filmed_role)``) sets the mass of the element
    whose name contains ``match``, as that role would from its own browser. Returns the element id."""
    who = next((c, n) for c, n, r in plan(filmed_role or role) if r == role and c != ME[0])
    els = client.get(f"/api/studies/{study}/elements")
    els.raise_for_status()
    el = next(e for e in els.json() if match.lower() in str(e.get("name", "")).lower())
    r = _as(client, who[0], who[1], role).patch(f"/api/elements/{el['id']}",
                                               json={"version": el.get("version"), "mass_kg": float(mass_kg)})
    r.raise_for_status()
    return el["id"]


#: proposals the classmates have sent before the take (Seats › Proposals), by key, in both languages
PROPOSALS = {
    "heater": {"from": "thermal_engineer", "match": "BP4", "field": "power_avg_w", "add": 2.0,
               "affected": ["power_engineer"],
               "en": ("Battery heater of 2 W in eclipse",
                      "In the cold case the battery falls below 0 degC in the longest eclipse; a 2 W heater keeps it above 5 degC."),
               "fr": ("Réchauffeur de batterie de 2 W en éclipse",
                      "Dans le cas froid, la batterie passe sous 0 degC pendant l’éclipse la plus longue ; un réchauffeur de 2 W la garde au-dessus de 5 degC.")},
}


def propose(client, study: str, key: str, filmed_role: str, lang: str = "en") -> str:
    """Off camera, a classmate sends one of ``PROPOSALS`` to the role that owns the value; it
    stays pending. Returns the proposal id."""
    p = PROPOSALS[key]
    who = next((c, n) for c, n, r in plan(filmed_role) if r == p["from"] and (c != ME[0] or filmed_role != p["from"]))
    els = client.get(f"/api/studies/{study}/elements")
    els.raise_for_status()
    el = next(e for e in els.json() if p["match"].lower() in str(e.get("name", "")).lower())
    title, why = p[lang if lang in ("en", "fr") else "en"]
    r = _as(client, who[0], who[1], p["from"]).post(f"/api/studies/{study}/team/proposals", json={
        "target_type": "parameter",
        "target": {"element_id": el["id"], "field": p["field"], "value": round(float(el.get(p["field"]) or 0) + p["add"], 3)},
        "title": title, "rationale": why, "affected_roles": p["affected"]})
    r.raise_for_status()
    return r.json().get("id", "")
