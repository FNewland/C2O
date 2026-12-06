"""Design stage (Phase 0/A into B): the SpaceCDF study, the requirement baseline, the mass budget."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import yaml

from c2o_core import seed
from thread import REPO, TOOLS, Seed, approval

EX = TOOLS / "se_trace" / "examples" / "eosat1"


def _cfg(rel: str) -> dict:
    return yaml.safe_load((REPO / "sim" / "configs" / "eosat1" / rel).read_text(encoding="utf-8"))


def spacecdf_study(th):
    out = th.work / "spacecdf"
    if not (out / "rollup.json").is_file():
        subprocess.run([sys.executable, str(Path(__file__).with_name("spacecdf_eosat1.py")), str(out)],
                       cwd=str(REPO / "design"), check=True, capture_output=True, timeout=1200)
    roll = json.loads((out / "rollup.json").read_text())
    ready = json.loads((out / "readiness.json").read_text())
    reqs = json.loads((out / "requirements.json").read_text())
    prop, eps = _cfg("subsystems/prop.yaml"), _cfg("subsystems/eps.yaml")
    study = yaml.safe_load((out / "study.yaml").read_text())
    exp_prop = yaml.safe_load((out / "sim_config" / "subsystems" / "prop.yaml").read_text())
    m = roll["mass"]
    val = ready.get("validation") or {}
    disposal = [r for r in reqs if "25 years" in r["text"]]
    totals = ready.get("totals") or {}
    checks = [
        {"name": "Dry mass with margins within the CDS 6U limit", "passed": m["total_dry_kg"] <= m["limit_kg"],
         "detail": f'{m["total_dry_kg"]:.3f} kg against {m["limit_kg"]:.2f} kg ({m["limit_source"]})'},
        {"name": "Dry mass agrees with the simulator baseline within 10 %",
         "passed": abs(m["cbe_kg"] - prop["sc_dry_mass_kg"]) <= 0.1 * prop["sc_dry_mass_kg"],
         "detail": f'SpaceCDF current best estimate {m["cbe_kg"]:.3f} kg from knowledge-base parts; '
                   f'sim/configs/eosat1 prop.yaml sc_dry_mass_kg {prop["sc_dry_mass_kg"]:.2f} kg'},
        {"name": "Propellant load agrees with the simulator baseline",
         "passed": abs(exp_prop["propellant_mass_kg"] - prop["propellant_mass_kg"]) < 0.005,
         "detail": f'export {exp_prop["propellant_mass_kg"]} kg; baseline {prop["propellant_mass_kg"]} kg iodine'},
        {"name": "Battery capacity agrees with the simulator baseline",
         "passed": abs(yaml.safe_load((out / "sim_config/subsystems/eps.yaml").read_text())["battery"]["capacity_wh"]
                       - eps["battery"]["capacity_wh"]) < 0.5,
         "detail": f'{eps["battery"]["capacity_wh"]} Wh in both'},
        {"name": "Exported simulator configuration passes the simulator's loaders",
         "passed": not val.get("errors"),
         "detail": "; ".join(e.split("\n")[0] for e in val.get("errors") or []) or "no errors"},
        {"name": "Requirements derived from the objectives", "passed": len(reqs) >= 4,
         "detail": f"{len(reqs)} requirements suggested and accepted; 11 rows in rtm.csv"},
        {"name": "Disposal requirement agrees with objective OBJ-4 (5 years)", "passed": not disposal,
         "detail": (f'{disposal[0]["id"]} states 25 years; OBJ-4 and REQ-MIS-004 state 5 years' if disposal
                    else "consistent")},
        {"name": "Orbit-average power available from the roll-up",
         "passed": roll["power"].get("orbit_average_w") is not None,
         "detail": f'sum of on-powers {roll["power"]["sum_on_power_w"]} W; orbit average '
                   f'{roll["power"].get("orbit_average_w")} (needs the operating modes and duty cycles)'},
    ]
    scalars = {"mass_cbe_kg": m["cbe_kg"], "mass_with_maturity_kg": m["with_maturity_kg"],
               "mass_total_dry_kg": m["total_dry_kg"], "mass_limit_kg": m["limit_kg"],
               "harness_kg": m["harness_kg"], "system_margin_percent": m["system_margin_percent"],
               "power_sum_on_w": roll["power"]["sum_on_power_w"], "n_requirements": len(reqs),
               "simconfig_values_from_design": totals.get("design"), "simconfig_values_default": totals.get("default"),
               "simconfig_loader_errors": len(val.get("errors") or []),
               "export_sc_dry_mass_kg": exp_prop["sc_dry_mass_kg"],
               "export_propellant_mass_kg": exp_prop["propellant_mass_kg"],
               "orbit_altitude_km": study["requirements"]["orbit"]["altitude_km"],
               "orbit_inclination_deg": study["requirements"]["orbit"]["inclination_deg"],
               "design_lifetime_years": study["requirements"]["design_lifetime_years"],
               "payload_temp_min_c": study["requirements"]["payloads"][0]["temperature_range_c"][0],
               "payload_temp_max_c": study["requirements"]["payloads"][0]["temperature_range_c"][1],
               "payload_pointing_accuracy_deg": study["requirements"]["payloads"][0]["pointing_accuracy_deg"],
               "link_margin_min_db": 3.0}
    md = ["# EOSAT-1 study in SpaceCDF: exports and comparison with the simulator baseline", "",
          "The study was entered headless (tools/missions/_build/spacecdf_eosat1.py): the 6u_eo_cubesat template's "
          "mission requirements, a mission need with four objectives, a product tree of knowledge-base parts, three "
          "ground stations and the read-only EOSAT-1 TM/TC database import. Files beside this one: `rollup.json`, "
          "`rtm.csv`, `requirements.json`, `readiness.json`, and the exported simulator files `sim_config_*.yaml`.",
          "", "## Checks", ""]
    md += [f'- **{"pass" if c["passed"] else "fail"}** {c["name"]}: {c["detail"]}' for c in checks]
    md += ["", "## Mass roll-up (kg)", "", "| Unit | Quantity | CBE | Category | With margin |", "|---|---|---|---|---|"]
    md += [f'| {u["name"]} | {u["quantity"]} | {u["cbe"]} | {u["category"]} | {u["with_margin"]} |' for u in m["units"]]
    md += ["", f'Harness estimate {m["harness_kg"]} kg; system margin {m["system_margin_percent"]} %; total dry '
               f'{m["total_dry_kg"]} kg; limit {m["limit_kg"]} kg.', "",
           "## Simulator configuration export, by area", "", "| Area | From the design | Default | Missing | Unsupported |",
           "|---|---|---|---|---|"]
    md += [f'| {a["id"]} | {a["design"]} | {a["default"]} | {a["missing"]} | {a["unsupported"]} |' for a in ready["areas"]]
    md += ["", "## Requirements", ""] + [f'- `{r["id"]}` {r["text"]}' for r in reqs] + [""]
    numbers = ["| Label | Value | Unit | Tool | Inputs | Check |", "|---|---|---|---|---|---|"]
    for k, unit in (("mass_cbe_kg", "kg"), ("mass_total_dry_kg", "kg"), ("mass_limit_kg", "kg"),
                    ("power_sum_on_w", "W"), ("n_requirements", ""), ("simconfig_loader_errors", "")):
        numbers.append(f"| SpaceCDF {k} | {scalars[k]} | {unit} | spacecdf-server 2.0.0 | study.yaml | roll-up |")
    files = {"spacecdf_result.md": "\n".join(md), "NUMBERS.md": "\n".join(numbers) + "\n"}
    for name in ("rollup.json", "rtm.csv", "requirements.json", "readiness.json"):
        files[name] = (out / name).read_bytes()
    for rel in ("subsystems/prop.yaml", "subsystems/eps.yaml", "orbit.yaml", "mission.yaml"):
        files["sim_config_" + rel.replace("/", "_")] = (out / "sim_config" / rel).read_bytes()
    study_text = (out / "study.yaml").read_text()
    th.record(
        "spacecdf-study", "spacecdf", phase="A", stage="design",
        title={"en": "Concept study: need, requirements, budgets, baseline design",
               "fr": "Étude de concept : besoin, exigences, bilans, conception de référence"},
        case_texts={"eosat1_study.yaml": study_text}, out_files=files,
        web_result={"exit_code": 1, "passed": False, "kind": "study", "title": "EOSAT-1 study in SpaceCDF",
                    "checks": checks, "scalars": scalars, "result": {"rollup": roll}},
        seeded_from=[
            {"source": "spacecdf", "output": "template 6u_eo_cubesat: orbit.altitude_km", "value": 513.0, "unit": "km",
             "into": "requirements.orbit.altitude_km"},
            {"source": "author", "output": "mission need and four objectives (sim/configs/eosat1/mission.yaml: ocean "
                                           "current monitoring, bands 443/560/665/865 nm)", "into": "mission_need"},
            {"source": "spacecdf", "output": "knowledge base parts (12 units incl. thr-thrustme-npt30-1u)",
             "into": "product_tree"},
            {"source": "eosat1", "output": "TM/TC database (CDR import, 1036 rows)", "into": "cdr_database"}])



# Requirements the D2 VCD sample closes that the X-04 seed set does not hold (independent check C-4).
# Wording from the VCD evidence, the series findings and, for SR-CDS-001, se_trace's timer example.
VCD_ONLY = [
    {"id": "SR-LCH-001", "level": "system", "parent": ["MR-006"], "method": ["T"], "owner": "STR",
     "text": "The spacecraft shall withstand the protoflight launch environment of the selected launcher "
             "(random, sine and shock levels) without loss of function."},
    {"id": "SR-RAD-001", "level": "system", "parent": ["MR-003"], "method": ["A"], "owner": "SYS",
     "text": "Every EEE part shall be rated for the total ionising dose of the 3-year design life behind "
             "2.5 mm of aluminium with a radiation design margin of 2."},
    {"id": "SR-WDG-001", "level": "subsystem", "parent": ["SR-RED-001"], "method": ["I", "T"], "owner": "OBC",
     "text": "The on-board computer watchdog shall reset the processor within the timeout stated in the "
             "user manual (10 s)."},
    {"id": "SR-CLK-001", "level": "subsystem", "parent": ["MR-005"], "method": ["A", "T"], "owner": "OBC",
     "text": "The on-board time shall drift by less than 1 ms per day without ground correction."},
    {"id": "SR-FDIR-001", "level": "system", "parent": ["MR-003"], "method": ["T", "D"], "owner": "SYS",
     "text": "The spacecraft shall detect, isolate and recover from each single failure listed in the FDIR "
             "table without ground intervention."},
    {"id": "SR-ITU-001", "level": "system", "parent": ["MR-002"], "method": ["A"], "owner": "TTC",
     "text": "The S-band downlink power flux density at the Earth's surface shall stay within the limits of "
             "ITU Radio Regulations Article 21."},
    {"id": "SR-CDS-001", "level": "system", "parent": ["MR-006"], "method": ["I", "T"], "owner": "SYS",
     "text": "The spacecraft shall not transmit until at least 45 min after deployment from the dispenser."},
    {"id": "SR-DRAG-001", "level": "system", "parent": ["MR-004"], "method": ["A"], "owner": "FDYN",
     "text": "Lifetime and disposal analyses shall use a drag area no smaller than the mean cross-section in "
             "the flight attitude."},
    {"id": "SR-PROP-001", "level": "subsystem", "parent": ["SR-DV-001"], "method": ["T", "D"], "owner": "PROP",
     "text": "The thruster shall not fire unless every arm interlock is met: reservoir temperature, iodine "
             "above the residual, a healthy neutraliser, AOCS mode and error, state of charge, mission phase "
             "and sunlight."},
]


def requirement_set() -> dict:
    """The thread's system set: D2's X-04 seed set as revised for iodine, with SSR-PROP-001/002 moved to the
    iodine unit (D2 keeps the former wording on purpose, finding D2-DR-20) and the VCD-only lines added."""
    seedset = yaml.safe_load((EX / "requirements" / "eosat1_seed_set.yaml").read_text(encoding="utf-8"))
    seedset["title"] = "EOSAT-1 system requirement set (D2 X-04 seed set) on the iodine configuration"
    seedset["note"] = (seedset.get("note", "").rstrip() + " Thread changes (worked example v3): SSR-PROP-001 and "
                       "SSR-PROP-002 state the iodine unit (D2 keeps the former wording as finding D2-DR-20), and "
                       "the nine requirements the D2 VCD sample closes but the seed set lacks are added, so every "
                       "VCD line of the thread has a requirement.")
    for r in seedset["requirements"]:
        if r["id"] == "SSR-PROP-001":
            r["text"] = "The thruster unit shall be loaded with no less than 0.378 kg of solid iodine."
            r["config"] = [{"key": "subsystems/prop.yaml:propellant_mass_kg", "compare": ">=", "threshold": "0.378 kg"}]
        if r["id"] == "SSR-PROP-002":
            r["text"] = ("The thruster specific impulse shall be no less than 1165 s at the N1 operating point "
                         "(0.80 mN, 60 W).")
            r["config"] = [{"key": "subsystems/prop.yaml:isp_s", "compare": ">=", "threshold": "1165 s"}]
    have = {r["id"] for r in seedset["requirements"]}
    seedset["requirements"] += [dict(r) for r in VCD_ONLY if r["id"] not in have]
    return seedset


def se_requirements(th):
    scdf = th.work / "spacecdf"
    tmp = th.work / "se_import"
    subprocess.run(["c2o-se_trace", "import", "--input", str(scdf / "rtm.csv"), "--out", str(tmp)],
                   check=True, capture_output=True, timeout=300)
    imp = yaml.safe_load((tmp / "rtm.yaml").read_text())
    imp["spec"] = "EOSAT1-MRD-SPACECDF"
    imp = {"schema": imp["schema"], "title": "EOSAT-1 requirements imported from the SpaceCDF RTM (11 rows)",
           **{k: v for k, v in imp.items() if k != "schema"}}
    imp["seeded_from"] = [{"tool": "spacecdf", "case": "eosat1_study.yaml", "output": "export/rtm.csv",
                           "value": f"{len(imp['requirements'])} requirements", "into": "requirements"}]
    imp["context"] = {"phase": "A", "element": "0000 Mission", "baseline": "MB-1"}
    seedset = requirement_set()
    th.step(
        "se-requirements", "se_trace", phase="B", stage="requirements",
        title={"en": "Requirement baseline: SpaceCDF import and the traced system set",
               "fr": "Référentiel d'exigences : import SpaceCDF et jeu système tracé"},
        cases=[{"name": "eosat1_spacecdf_rtm.yaml", "text": seed.dump_case(imp)},
               {"name": "eosat1_requirements.yaml", "template": seedset, "seeds": [],
                "context": {"phase": "B", "element": "1000 Space segment", "baseline": "FB-1"}}],
        outside=[{"step": "spacecdf-study", "output": "export/rtm.csv", "value": "11 requirements",
                  "into": "eosat1_spacecdf_rtm.yaml: requirements"},
                 {"source": "standard", "output": "D2 extension X-04 seed set as revised for iodine (47 requirements)",
                  "into": "eosat1_requirements.yaml: requirements"},
                 {"source": "author", "output": "SSR-PROP-001/002 on the iodine unit (EOSAT1_IODINE_BASELINE 1, 3.2) "
                                                "and nine requirements behind D2 VCD lines",
                  "into": "eosat1_requirements.yaml: requirements"},
                 {"source": "eosat1", "output": "configuration keys by reference (thresholds traced to sim/configs/eosat1)",
                  "into": "eosat1_requirements.yaml: requirements[].config"}],
        notes={"en": "The system set is D2's X-04 seed set as revised for the iodine thruster (D2 commit of "
                     "2026-12-04, 22:10). Two requirements D2 keeps in the former wording on purpose (finding "
                     "D2-DR-20) are restated for the iodine unit, and nine requirements behind lines of the D2 VCD "
                     "sample are added from the VCD evidence and the series findings. The tools host runs the "
                     "structure check only; the trace of thresholds against the configuration runs on the command "
                     "line (c2o-se_trace trace).",
               "fr": "Le jeu système est le jeu d'amorçage X-04 de D2, révisé pour le propulseur à iode (révision "
                     "de D2 du 4 décembre 2026, 22 h 10). Deux exigences que D2 garde volontairement dans leur "
                     "ancienne rédaction (constat D2-DR-20) sont reformulées pour l'unité à iode, et neuf exigences "
                     "correspondant à des lignes de l'exemple de DCV de D2 sont ajoutées à partir des preuves du DCV "
                     "et des constats de la collection. Le serveur d'outils n'exécute que la vérification de "
                     "structure ; la trace des seuils face à la configuration s'exécute en ligne de commande "
                     "(c2o-se_trace trace)."})


def se_mass_budget(th):
    from c2o_se_trace import seeders
    roll = json.loads((th.work / "spacecdf" / "rollup.json").read_text())
    doc, rows = seeders.mass_budget_from_spacecdf(
        roll, title="EOSAT-1 Phase A mass budget from the SpaceCDF roll-up",
        propellant={"eosat1": "subsystems/prop.yaml:propellant_mass_kg"},
        propellant_source="prop.yaml propellant_mass_kg (0.378 kg iodine)")
    for r in rows:
        r["tool"], r["case"] = "spacecdf", "eosat1_study.yaml"
    doc["seeded_from"] = seed.case_rows(rows)
    doc["context"] = {"phase": "A", "element": "1000 Space segment", "baseline": "MB-1"}
    live = yaml.safe_load((EX / "budgets" / "eosat1_mass.yaml").read_text())
    live["title"] = "EOSAT-1 mass budget by review on the iodine configuration (thermal-network nodes)"
    live["propellant"] = {"value": {"eosat1": "subsystems/prop.yaml:propellant_mass_kg"},
                          "source": "prop.yaml propellant_mass_kg (iodine, 0.378 kg)"}
    for it in live["items"]:
        if it["name"].startswith("propulsion unit"):
            it["cbe"] = "0.82 kg"
            it["source"] = "iodine thruster unit dry mass: 1.20 kg wet less 0.378 kg iodine (EOSAT1_IODINE_BASELINE 3.3)"
    th.step(
        "se-mass-budget", "se_trace", phase="B", stage="requirements",
        title={"en": "Mass budget: SpaceCDF roll-up against the configured spacecraft",
               "fr": "Bilan de masse : synthèse SpaceCDF face au satellite configuré"},
        cases=[{"name": "eosat1_mass_spacecdf.yaml", "text": seed.dump_case(doc)},
               {"name": "eosat1_mass.yaml", "template": live,
                "seeds": [Seed(into="items[name=propulsion unit dry].cbe", source="eosat1",
                               output="EOSAT1_IODINE_BASELINE.md 3.3: unit dry mass", value="0.82 kg")],
                "context": {"phase": "B", "element": "1000 Space segment", "baseline": "AB-1"}}],
        outside=[{"step": "spacecdf-study", "output": f"rollup.mass.units ({len(roll['mass']['units'])} units)",
                  "value": roll["mass"]["cbe_kg"], "unit": "kg", "into": "eosat1_mass_spacecdf.yaml: items[].cbe"},
                 {"step": "spacecdf-study", "output": "rollup.mass.limit_kg", "value": roll["mass"]["limit_kg"],
                  "unit": "kg", "into": "eosat1_mass_spacecdf.yaml: allocation.value"},
                 {"source": "eosat1", "output": "subsystems/tcs.yaml: network.nodes.*.mass_kg (by reference)",
                  "into": "eosat1_mass.yaml: items[].cbe"}])


STEPS = [("spacecdf-study", spacecdf_study), ("se-requirements", se_requirements),
         ("se-mass-budget", se_mass_budget)]
