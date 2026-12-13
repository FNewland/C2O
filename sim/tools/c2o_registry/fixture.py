"""The shared fixture: ``shared/registry_fixture.json`` (invented people only).

Other work packages code against it until the registry runs (ARCHITECTURE §3). It has the
registry's own file shape (CLASS_REGISTRY.md §3) and, under ``examples``, what the API answers
for a few accounts at a few moments, produced by the same code as the server.

    python sim/tools/c2o_registry/fixture.py           # rewrite shared/registry_fixture.json
    python sim/tools/c2o_registry/fixture.py --check   # exit 1 if the file is out of date

Every person here is invented. Contact addresses use example.org (RFC 2606).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE.parent) not in sys.path:
    sys.path.insert(0, str(HERE.parent))

from c2o_registry import catalog, usernames  # noqa: E402

ROOT = HERE.parents[2]
OUT = ROOT / "shared" / "registry_fixture.json"
DOMAIN = "c2o.live"
CLASS_ID = "orbit-north-2027w"           # WP1 schedule.yaml course.class_id
TA = "ta.demo@c2o.live"                  # an invented teaching assistant

#: (given, family, language, level). Invented.
PEOPLE = [
    ("Amélie", "Tremblay", "fr", "ug"), ("Étienne", "Gagnon", "fr", "grad"),
    ("Zoë", "Nakamura", "en", "ug"), ("Jean-François", "Côté", "fr", "ug"),
    ("Ngozi", "Okafor", "en", "grad"), ("Mateo", "García López", "en", "ug"),
    ("Siobhán", "O'Neill", "en", "ug"), ("Priya", "Raman", "en", "grad"),
    ("Wei", "Zhang", "en", "ug"), ("Chloé", "Bérubé", "fr", "ug"),
    ("Kwame", "Mensah", "en", "ug"), ("Inès", "Haddad", "fr", "grad"),
    ("Lukas", "Becker", "en", "ug"), ("Sofia", "Rossi", "en", "ug"),
    ("Mathis", "Lavoie", "fr", "ug"), ("Aisha", "Rahman", "en", "grad"),
    ("Noah", "Thompson", "en", "ug"), ("Léa", "Fortin", "fr", "ug"),
    ("Daniel", "Kowalski", "en", "ug"), ("Fatou", "Diallo", "fr", "grad"),
    ("Sam", "Lee", "en", "ug"), ("Sam", "Lee", "en", "grad"),
    ("Olivia", "Chen", "en", "ug"), ("Gabriel", "Roy", "fr", "ug"),
    ("Hana", "Yilmaz", "en", "grad"), ("Maëlle", "Pelletier", "fr", "ug"),
]


def _people() -> list[dict]:
    taken: list[str] = []
    out = []
    for given, family, lang, level in PEOPLE:
        acct = usernames.make(given, family, taken, domain=DOMAIN)
        taken.append(acct)
        pid = usernames.person_id(acct)
        out.append({
            "id": pid, "given": given, "family": family, "lang": lang, "level": level,
            "account": acct, "contact": f"{acct.split('@')[0]}@example.org",
            "status": "active", "account_state": "active", "twosv": True,
        })
    # one late addition whose account is prepared but not yet created, one not yet enrolled in 2SV
    for p in out:
        if p["id"] == "hana-yilmaz":
            p.update(account_state="prepared", twosv=None)
        if p["id"] == "daniel-kowalski":
            p["twosv"] = False
    return out


GARNET_OPS = {
    "flight_director": (["etienne-gagnon"], ["aisha-rahman"]),
    "eps_tcs": (["amelie-tremblay", "kwame-mensah"], ["noah-thompson"]),
    "aocs": (["zoe-nakamura", "lukas-becker"], ["lea-fortin"]),
    "ttc": (["wei-zhang", "chloe-berube", "siobhan-oneill"], ["sam-lee"]),
    "payload_ops": (["ines-haddad", "mateo-garcia-lopez"], ["olivia-chen"]),
    "fdir_systems": (["ngozi-okafor", "priya-raman"], ["sam-lee2"]),
    "propulsion": (["jean-francois-cote", "ngozi-okafor"], ["fatou-diallo"]),   # Ngozi holds two
}
GREY_OPS = {
    "flight_director": (["aisha-rahman"], ["etienne-gagnon"]),
    "eps_tcs": (["noah-thompson", "maelle-pelletier"], ["kwame-mensah"]),
    "aocs": (["lea-fortin", "gabriel-roy"], ["lukas-becker"]),
    "ttc": (["sam-lee", "daniel-kowalski"], ["wei-zhang"]),
    "payload_ops": (["olivia-chen", "hana-yilmaz"], ["ines-haddad"]),
    "fdir_systems": (["sam-lee2", "mathis-lavoie"], ["priya-raman"]),
    "propulsion": (["fatou-diallo", "sofia-rossi"], ["jean-francois-cote"]),
}

DESIGN = {
    "team_leader": ["etienne-gagnon", "priya-raman"],
    "systems_engineer": ["ngozi-okafor", "aisha-rahman", "sam-lee2", "fatou-diallo"],
    "mission_analyst": ["zoe-nakamura", "mathis-lavoie", "lea-fortin"],
    "payload_lead": ["ines-haddad", "wei-zhang", "olivia-chen"],
    "power_engineer": ["kwame-mensah", "chloe-berube", "noah-thompson"],
    "aocs_engineer": ["lukas-becker", "jean-francois-cote", "hana-yilmaz"],
    "comms_engineer": ["sofia-rossi", "gabriel-roy", "sam-lee"],
    "thermal_engineer": ["daniel-kowalski", "maelle-pelletier"],
    "structures_engineer": ["amelie-tremblay", "mateo-garcia-lopez", "siobhan-oneill"],
    "propulsion_engineer": ["fatou-diallo"],                        # Fatou holds two roles
    "observer": [],
}

WEEKS = ["2027-01-11", "2027-01-18", "2027-01-25", "2027-02-01", "2027-02-08", "2027-02-22",
         "2027-03-01", "2027-03-08", "2027-03-15", "2027-03-22", "2027-04-05", "2027-04-12"]
THEMES = [
    ("Introductions, set-up, mission need and alternatives", "Présentations, mise en route, besoin de la mission et solutions possibles"),
    ("MCR; mission and segment level", "MCR ; niveaux mission et segment"),
    ("Space-segment subteams, part 1", "Sous-équipes du segment spatial, partie 1"),
    ("Space-segment subteams, part 2", "Sous-équipes du segment spatial, partie 2"),
    ("Resolve conflicts; prepare the PDR", "Résoudre les conflits ; préparer la PDR"),
    ("PDR", "PDR"),
    ("Operations training starts", "Début de la formation aux opérations"),
    ("LEOP and commissioning walkthrough (1)", "LEOP et mise en service, parcours guidé (1)"),
    ("LEOP and commissioning walkthrough (2)", "LEOP et mise en service, parcours guidé (2)"),
    ("Simulation: Garnet on console, Grey observing", "Simulation : Grenat en console, Gris en observation"),
    ("Simulation: Grey on console, Garnet observing", "Simulation : Gris en console, Grenat en observation"),
    ("Mission reviews and course review", "Revues de mission et bilan du cours"),
]


def _sim(start: str, *, on_console=None, observing=None, scenario=None, others="view", also=()) -> dict:
    kind = "cold" if start == "cold" else "breakpoint"
    return {"config": "eosat1", "start": {"type": kind, "name": start if kind != "cold" else None},
            "scenario": scenario, "voice": True, "on_console": on_console, "observing": observing,
            "others": others, "also": list(also)}


#: Mirrors WP1's schedule.yaml of 2026-12-11 (written out here so the fixture does not move
#: when that file does); the instructor preparation slot is the fixture's own.
CLASS_RUNS = {1: ["design"], 2: ["design"], 3: ["design", "tools"], 4: ["design", "tools"],
              5: ["design", "tools"], 6: ["design"], 12: ["design", "tools"]}
CLASS_SIM = {7: ("card-LEOP-001", None, None, "first_contact"), 8: ("card-LEOP-001", None, None, None),
             9: ("card-COM-001", None, None, None), 10: ("card-LEOP-001", "garnet", "grey", None),
             11: ("card-COM-001", "grey", "garnet", None)}
#: Breakpoints the instructor reloads during the slot (WP1: weeks 8 and 9).
ALSO = {8: ("card-LEOP-004", "card-LEOP-005", "card-LEOP-002"),
        9: ("card-COM-004", "card-COM-005", "card-COM-009", "card-COM-012")}
LABS = ("2027-01-27", "2027-02-03", "2027-02-10", "2027-02-17")
PRACTICE = (("2027-03-10", "garnet", "card-LEOP-001"), ("2027-03-11", "grey", "card-LEOP-001"),
            ("2027-03-17", "grey", "card-COM-001"), ("2027-03-18", "garnet", "card-COM-001"),
            ("2027-03-31", "grey", "card-COM-001"))


def _slots() -> list[dict]:
    slots = []
    for n, (day, (en, fr)) in enumerate(zip(WEEKS, THEMES), 1):
        s = {"id": f"w{n:02d}-class", "date": day, "start": "17:30", "end": "20:30",
             "class": CLASS_ID, "team": None, "audience": "class",
             "title": {"en": f"Week {n}: {en}", "fr": f"Semaine {n} : {fr}"}}
        if n in CLASS_SIM:
            bp, on, obs, scen = CLASS_SIM[n]
            s.update(kind="sim", runs=["tools", "sim"],
                     sim=_sim(bp, on_console=on, observing=obs, scenario=scen, also=ALSO.get(n, ())))
        else:
            s.update(kind="class", runs=CLASS_RUNS[n])
        slots.append(s)
    for day in LABS:
        slots.append({"id": f"lab-{day}", "date": day, "start": "17:30", "end": "19:30", "kind": "open-lab",
                      "class": CLASS_ID, "team": None, "audience": "class", "runs": ["design"],
                      "title": {"en": "Open lab", "fr": "Atelier libre"}})
    for day, team, bp in PRACTICE:
        tl = catalog.TEAMS[team]
        slots.append({"id": f"sim-{day}-{team}", "date": day, "start": "17:30", "end": "19:30",
                      "kind": "sim", "class": CLASS_ID, "team": team, "audience": "team",
                      "runs": ["tools", "sim"], "sim": _sim(bp, on_console=team),
                      "title": {"en": f"Team practice: {tl[0]}", "fr": f"Entraînement d’équipe : {tl[1]}"},
                      "draft": day == "2027-03-31"})
    slots.append({"id": "prep-2027-02-28", "date": "2027-02-28", "start": "14:00", "end": "16:00", "kind": "sim",
                  "class": CLASS_ID, "team": None, "audience": "instructors", "runs": ["tools", "sim"],
                  "sim": _sim("card-LEOP-001", others="blocked"),
                  "title": {"en": "Instructor preparation", "fr": "Préparation enseignant"}})
    return sorted(slots, key=lambda s: (s["date"], s["start"], s["id"]))


def build_class() -> dict:
    people = _people()
    everyone = [p["id"] for p in people]
    roles = {k: list(v) for k, v in DESIGN.items()}
    roles["customer"] = list(everyone)
    order = catalog.roles_for("9", ["propulsion_engineer"])
    garnet = sorted({pid for ops, _ in GARNET_OPS.values() for pid in ops})
    grey = sorted({pid for ops, _ in GREY_OPS.values() for pid in ops})
    return {
        "id": CLASS_ID,
        "title": {"en": "ORBIT NORTH (GNG 3100 / SYS 5186), winter 2027",
                  "fr": "ORBIT NORTH (GNG 3100 / SYS 5186), hiver 2027"},
        "term": {"starts": "2027-01-11", "ends": "2027-04-14"},
        "state": "active",
        "people": people,
        "missions": [
            {"id": "boreale", "title": {"en": "BORÉALE-1, Arctic sea-ice watch", "fr": "BORÉALE-1, veille de la banquise arctique"},
             "kind": "design", "from": "blank", "spacecdf_study": None},
            {"id": "eosat1", "title": {"en": "EOSAT-1 worked example", "fr": "Exemple traité EOSAT-1"},
             "kind": "example", "from": "eosat1", "spacecdf_study": None},
        ],
        "design": {"mission": "boreale", "preset": "9", "optional": ["propulsion_engineer"],
                   "roles": {k: roles.get(k, []) for k in order}},
        "teams": {"garnet": {"members": garnet}, "grey": {"members": grey}},
        "ops": {
            "garnet": {pos: {"operators": ops, "observers": obs} for pos, (ops, obs) in GARNET_OPS.items()},
            "grey": {pos: {"operators": ops, "observers": obs} for pos, (ops, obs) in GREY_OPS.items()},
        },
        "access": {
            "missions": {"boreale": {"class": "edit"}, "eosat1": {"class": "view"}},
            "sim": {"configs": ["eosat1"], "start_points": ["cold"] + list(catalog.CARD_BREAKPOINTS),
                    "outside_slot": "view"},
        },
        # the teaching team (invented): a teaching assistant who runs sessions without the owner's
        # rights over accounts; the owner is an instructor through SMO_INSTRUCTORS
        "staff": [{"account": TA, "given": "Robin", "family": "Dubois", "role": "ta"}],
        "settings": {"week": None, "breaks": ["2027-02-15", "2027-03-29"]},
    }


def build_fixture(*, examples: bool = True) -> dict:
    doc = {
        "c2o_registry": 1,
        "kind": "fixture",
        "note": "Invented people only. Shape: docs/plan_2027-01/CLASS_REGISTRY.md. "
                "Regenerate with: python sim/tools/c2o_registry/fixture.py",
        "domain": DOMAIN,
        "time_zone": "America/Toronto",
        "instructors": ["instructor.demo@c2o.live"],
        "classes": [build_class()],
        "timetable": {"slots": _slots()},
    }
    if examples:
        try:
            from c2o_registry import examples as ex
        except ImportError:
            return doc
        doc["examples"] = ex.build(doc)
    return doc


def render(doc: dict) -> str:
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    text = render(build_fixture())
    if "--check" in argv:
        ok = OUT.is_file() and OUT.read_text(encoding="utf-8") == text
        print("registry fixture is up to date" if ok else f"{OUT} is out of date: rerun fixture.py")
        return 0 if ok else 1
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
