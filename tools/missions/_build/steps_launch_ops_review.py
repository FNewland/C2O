"""Launch interface, the simulator configuration and operations readiness, compliance, the review pack."""
from __future__ import annotations

import json

import yaml

from c2o_core import seed as _seed
from steps_build_test import sib
from steps_detailed import BY_REF, cfg, ex
from thread import REPO, TOOLS, Seed, approval


IODINE_INHIBITS = {
    "schema": "c2o.launch_if.inhibits/1",
    "title": "EOSAT-1 hazard paths with the iodine thruster (V2 Ch. 7 H-03, H-03a; X2/X4 RF architecture)",
    "note": ("Events are failures or out-of-sequence actions. SWA, SWB, SWC: separation switch fails closed; LIGHT: "
             "body cells illuminated; PA_SW: beacon PA enable; BW_ANT: antenna burn-wire FET. Iodine thruster (no "
             "valves, no pressure vessel; EOSAT1_IODINE_BASELINE 8.3, 9.1): PROP_LINE, the PCDU propulsion line "
             "switch, held off by the three separation switches and default OFF in software, counted as one "
             "inhibit as extension X4 counts it; HTR_CMD, the reservoir heater command; PPU_EN, the power-unit "
             "enable; ARM_CMD, the two-step PROP_ARM within 300 s before PROP_EXECUTE. Without heat the iodine "
             "stays solid (H-03); a firing also needs the power unit and the arm (H-03a). V2 Chapter 10 is not yet "
             "revised for the iodine unit, so the trees are built from V2 Chapter 7 (revised) and the "
             "configuration. Software-commanded switches are not credited as RF inhibits (CDS 2.3.7 as read in V2)."),
    "rules_from": ["cds-14.1"],
    "paths": {
        "rf_as_written": {"hazard": "inadvertent RF emission",
                          "gates": {"bus": {"or": [{"and": ["SWA", "SWB", "SWC"]}, "LIGHT"]}},
                          "top": {"and": ["bus", "PA_SW"]}, "not_credited": ["PA_SW"],
                          "required": {"rule": "rf_inhibits_min"}, "stages": 3},
        "rf_corrected": {"hazard": "inadvertent RF emission (switch placement of V2-DR-12, proposed)",
                         "gates": {"bus": {"or": [{"and": ["SWA", "SWB", "SWC"]}, {"and": ["LIGHT", "SWA", "SWB", "SWC"]}]}},
                         "top": {"and": ["bus", "PA_SW"]}, "not_credited": ["PA_SW"],
                         "required": {"rule": "rf_inhibits_min"}, "stages": 3},
        "deploy_corrected": {"hazard": "early deployment (UHF antenna burn wire)",
                             "gates": {"bus": {"or": [{"and": ["SWA", "SWB", "SWC"]}, {"and": ["LIGHT", "SWA", "SWB", "SWC"]}]}},
                             "top": {"and": ["bus", "BW_ANT"]}, "not_credited": ["BW_ANT"]},
        "iodine_heating": {"hazard": "inadvertent iodine heating and vapour release in the dispenser (H-03, critical)",
                           "top": {"and": ["PROP_LINE", "HTR_CMD"]}, "stages": 2},
        "thruster_firing": {"hazard": "inadvertent thruster firing in the dispenser (H-03a)",
                            "top": {"and": ["PROP_LINE", "PPU_EN", "ARM_CMD"]},
                            "required": {"rule": "propulsion_inhibits_min"}, "stages": 3},
    },
}


def launch_if_cases(th):
    """A-1, B-4: inhibit trees of the iodine unit, the LSP fit on the configured design (timer and RF
    inhibits as designed), the 113 mm thruster in the envelope, and the weighed mass in every fit."""
    mp = ex("launch_if", "eosat1_massprops.yaml")
    mp.pop("expect", None)
    mp["title"] = "EOSAT-1 mass properties at the dispenser interface with the iodine load and the weighed dry mass"
    mp.pop("remove", None)        # solid iodine is loaded at the factory; nothing is removed for shipping
    cds = ex("launch_if", "eosat1_fit_cds_6u.yaml")
    lsp = ex("launch_if", "eosat1_fit_lsp.yaml")
    tl = ex("launch_if", "eosat1_timeline.yaml")
    for c in (cds, lsp, tl):
        c.pop("expect", None)
    for c in (cds, lsp):            # a declared input of launch_if: the tools host copies it beside the case
        t = c.get("test_levels")
        if isinstance(t, dict) and "environment" in t:
            t["environment"] = "spx_rpug_v11_environment.yaml"
    weighed = [Seed(into="spacecraft.mass", step="mfg-asbuilt", case="eosat1_asbuilt_pfm.yaml", output="measured_mass_kg",
                    unit="kg", transform=lambda v: [f"{v:g} kg", {"eosat1": "prop.propellant_mass_kg"}],
                    note="weighed dry mass from the as-built record plus the iodine load")]
    cds["title"] = "EOSAT-1 against a CDS Rev. 14.1 6U slot, weighed mass and the iodine thruster length"
    cds["note"] = ("Exits 1 on purpose: the weighed dry mass plus the iodine load is over the CDS 6U figure, and the "
                   "113 mm thruster unit makes the stowed envelope 113 mm on the 100 mm axis (EOSAT1_IODINE_BASELINE 11.3 "
                   "item 3): it must sit in the dispenser's extra volume or the envelope needs a waiver.")
    # the bus is 100 mm deep in X and the unit 113 mm long on that axis: the envelope carries the unit
    cds["spacecraft"]["envelope"] = ["113 mm", {"eosat1": "geometry.bus.size_m[1]"}, {"eosat1": "geometry.bus.size_m[2]"}]
    lsp["title"] = "EOSAT-1 against NASA LSP-REQ-317.01 Rev. B, configured design (timer and RF inhibits as built)"
    lsp["note"] = ("Exits 1 on purpose: LSP-REQ-317.01 6.2.5 prohibits propulsion, the configured separation timer "
                   "gives first RF at 31.7 min against 45 min (6.2.10), and the configured switch placement gives one "
                   "independent RF inhibit against three (6.2.11). The V2 corrections X8 and V2-DR-12 are proposals.")
    lsp["spacecraft"]["timers"] = {"case": "eosat1_timeline.yaml", "design": "configured"}
    lsp["spacecraft"]["inhibits"] = {"case": "eosat1_inhibits.yaml", "path": "rf_as_written"}
    th.step(
        "launch-if-fit", "launch_if", phase="D", stage="manufacture",
        title={"en": "Launch interface: dispenser fit, mass properties, inhibits and timers",
               "fr": "Interface lanceur : compatibilité avec le distributeur, propriétés de masse, inhibitions et minuteries"},
        cases=[{"name": "eosat1_massprops.yaml", "template": mp, "seeds": [
                    Seed(into="mass", step="mfg-asbuilt", case="eosat1_asbuilt_pfm.yaml", output="measured_mass_kg",
                         unit="kg", transform=lambda v: [f"{v:g} kg", {"eosat1": "prop.propellant_mass_kg"}],
                         note="weighed dry mass from the as-built record plus the iodine load")]},
               {"name": "eosat1_fit_cds_6u.yaml", "template": cds, "seeds": weighed},
               {"name": "eosat1_fit_lsp.yaml", "template": lsp, "seeds": weighed + [
                    Seed(into="spacecraft.pressure_vessel", source="eosat1",
                         output="subsystems/prop.yaml: solid iodine, no tank pressure (EOSAT1_IODINE_BASELINE 1)",
                         value=False)]},
               {"name": "eosat1_inhibits.yaml", "template": IODINE_INHIBITS, "seeds": [], "meta": False},
               {"name": "eosat1_timeline.yaml", "template": tl, "seeds": [], "meta": False},
               sib("launch_if", "v2_extensions.yaml")],
        outside=[{"step": "testlevels-environment", "output": "launch environment file the test levels were derived from",
                  "into": "test_levels.environment"},
                 {"step": "struct-loads", "output": "first mode 122.5 Hz (stowed, X)", "into": "fit: stiffness line (by hand)"},
                 {"source": "eosat1", "output": "EOSAT1_IODINE_BASELINE 2.1, 11.3: unit 96 x 96 x 113 mm in a bus 100 mm "
                                                "deep in X (13 mm beyond the -X face)",
                  "into": "eosat1_fit_cds_6u.yaml: spacecraft.envelope[0]"},
                 BY_REF("prop.yaml masses, geometry.yaml envelope, aocs.yaml inertia")],
        notes={"en": "The inhibit trees are the thread's own: V2 Chapter 10 still counts the former valves, so the "
                     "propulsion paths are built from V2 Chapter 7 as revised (H-03 iodine heating, H-03a firing) and "
                     "the simulator configuration. Every fit uses the weighed dry mass of the as-built record plus "
                     "the iodine load. The centre-of-gravity rows still use V2's S1 E-10 positions of the former "
                     "module (v2_extensions.yaml).",
               "fr": "Les arbres d'inhibitions sont propres au fil : le chapitre 10 de V2 compte encore les anciennes "
                     "vannes, donc les chemins de propulsion sont construits à partir du chapitre 7 de V2 révisé (H-03 "
                     "chauffage de l'iode, H-03a allumage) et de la configuration du simulateur. Chaque vérification "
                     "de compatibilité utilise la masse sèche pesée du dossier tel que construit plus la charge d'iode. "
                     "Les lignes de centre de gravité utilisent encore les positions S1 E-10 de l'ancien module "
                     "retenues par V2 (v2_extensions.yaml)."})


# ---------------------------------------------------------------------- operate
TOL = 0.01         # the package's compare.rel_tol: one tolerance for every row (independent check B-5)
READ = "read"      # a value the tool read from the configuration it is compared with: a consistency check only
COMPUTED = "computed"
TEACHING = "teaching"


def _row(name, tool_value, unit, step, key, cfg_value, group=COMPUTED, note=""):
    try:
        agree = abs(float(tool_value) - float(cfg_value)) <= TOL * max(abs(float(cfg_value)), 1e-12)
    except (TypeError, ValueError):
        agree = tool_value == cfg_value
    return {"quantity": name, "tool_value": tool_value, "unit": unit, "from_step": step, "config_key": key,
            "config_value": cfg_value, "agree": bool(agree), "group": group, "note": note}


def sim_config(th):
    aocs, eps, prop, sim = cfg("subsystems/aocs.yaml"), cfg("subsystems/eps.yaml"), cfg("subsystems/prop.yaml"), cfg("simulation.yaml")
    ov = th.result("gnc-lab-control", "eosat1_export.yaml")["result"]["overlay"]
    r = []
    for mode in ("NOMINAL", "FINE_POINT"):
        for k in ("omega_n_rad_s", "zeta", "pointing_sigma_deg"):
            r.append(_row(f"AOCS {mode} {k}", ov["control"]["modes"][mode][k], "", "gnc-lab-control",
                          f"subsystems/aocs.yaml:control.modes.{mode}.{k}", aocs["control"]["modes"][mode].get(k),
                          READ, "gnc_lab reads the mode values from aocs.yaml (modes_from_eosat1)"))
    wheel = th.out("adcsbud-budgets", "wheels.capacity_per_wheel_Nms", "eosat1_actuators.yaml")
    rw = aocs["reaction_wheels"]
    h_cfg = rw["rotor_inertia_kgm2"] * rw["max_speed_rpm"] * 2 * 3.141592653589793 / 60
    r.append(_row("Wheel momentum capacity", round(wheel, 5), "N m s", "adcsbud-budgets",
                  "subsystems/aocs.yaml:reaction_wheels (rotor inertia x maximum speed)", round(h_cfg, 5), READ,
                  "adcsbud computes it from the same rotor inertia and speed"))
    r.append(_row("Battery capacity", eps["battery"]["capacity_wh"], "Wh", "powerbal-cases",
                  "subsystems/eps.yaml:battery.capacity_wh", eps["battery"]["capacity_wh"], READ, "powerbal reads eps.yaml"))
    r.append(_row("Propulsion line power", 82.0, "W", "pcb-pdm", "simulation.yaml:eps.line_power_w.prop",
                  sim["eps"]["line_power_w"]["prop"], READ, "seeded into the pcb case from simulation.yaml"))
    r.append(_row("Propulsion line trip", 4.0, "A", "harness-pfm", "simulation.yaml:eps.overcurrent.thresholds_a.prop",
                  sim["eps"]["overcurrent"]["thresholds_a"]["prop"], READ, "harness reads the trips from simulation.yaml"))
    rho200 = th.out("orbenv-environment", "track.F200.rho", "eosat1_density.yaml")
    r.append(_row("Design density for disturbance torque", float(f"{rho200:.3g}"), "kg/m3", "orbenv-environment",
                  "subsystems/aocs.yaml:disturbances.rho_kgm3", aocs["disturbances"]["rho_kgm3"],
                  note="the configuration carries a bounding 2.0e-12; orbenv gives 1.11e-12 at F10.7 200"))
    dv = th.result("dvbud-budget", "eosat1_budget.yaml")["result"]
    r.append(_row("Delta-v capability, full iodine load", round(dv["capability"]["blowdown"]["capability_m_s"], 1), "m/s",
                  "dvbud-budget", "EOSAT1_IODINE_BASELINE 5 (354 m/s); prop.yaml thrust, Isp, load", 354.0))
    r.append(_row("Delta-v required with margins", round(dv["total_m_s"], 2), "m/s", "dvbud-budget",
                  "EOSAT1_IODINE_BASELINE 4 (65.76 m/s)", 65.76,
                  note="dvbud applies the arc loss in the propellant check, so its total stays at the impulsive 64.28"))
    yt = th.result("powerbal-cases", "eosat1_balance_arc_campaign.yaml")["result"]["year_table"]
    worst = min(yt, key=lambda x: x["ratio"])
    r.append(_row("Generation, end of life, worst day", round(min(x["gen_W"] for x in yt), 1), "W", "powerbal-cases",
                  "sim/tools/power_budget.py arc profile [SIM] (45.1 W)", 45.1,
                  note="powerbal's year table and the simulator's power budget use different orbit models"))
    r.append(_row("Generation/load ratio on the arc profile", round(worst["ratio"], 3), "", "powerbal-cases",
                  "sim/tools/power_budget.py arc profile [SIM] (1.15)", 1.15))
    tprop = th.out("thermnet-cases", "prop.max_c", "eosat1_hot_arc_campaign.yaml")
    r.append(_row("Thruster module peak temperature in a campaign", round(tprop, 1), "degC", "thermnet-cases",
                  "simulator measurement [SIM] (50.6 degC); limit 50 degC", 50.6,
                  note="thermnet gives the orbit-mean cycle (47.1 degC); the simulator integrates the 20 min arc"))
    scdf = th.result("spacecdf-study")["scalars"]
    r.append(_row("Spacecraft dry mass, SpaceCDF export", scdf["export_sc_dry_mass_kg"], "kg", "spacecdf-study",
                  "subsystems/prop.yaml:sc_dry_mass_kg", prop["sc_dry_mass_kg"]))
    r.append(_row("Propellant load, SpaceCDF export", scdf["export_propellant_mass_kg"], "kg", "spacecdf-study",
                  "subsystems/prop.yaml:propellant_mass_kg", prop["propellant_mass_kg"]))
    r.append(_row("Simulator loader errors on the SpaceCDF export", scdf["simconfig_loader_errors"], "", "spacecdf-study",
                  "smo_common.config loaders (strict)", 0))
    mass = th.out("mfg-asbuilt", "measured_mass_kg", "eosat1_asbuilt_pfm.yaml")
    r.append(_row("Dry mass, weighed", mass, "kg", "mfg-asbuilt", "subsystems/prop.yaml:sc_dry_mass_kg",
                  prop["sc_dry_mass_kg"], TEACHING, "the weighed mass is teaching data of the as-built record"))
    checks = [{"name": x["quantity"] + " agrees with the configuration", "passed": x["agree"],
               "detail": f'{x["tool_value"]} {x["unit"]} from {x["from_step"]}; {x["config_key"]} = {x["config_value"]}'
                         + (f'. {x["note"]}' if x["note"] else "")} for x in r if x["group"] == COMPUTED]
    comp = [x for x in r if x["group"] == COMPUTED]
    n_ok = sum(x["agree"] for x in comp)
    n_read = sum(1 for x in r if x["group"] == READ)
    md = ["# The design reaching the simulator configuration", "",
          f"One tolerance for every row: {TOL:.0%} relative, the package's compare.rel_tol. "
          f"{n_ok} of the {len(comp)} values the tools computed agree with `sim/configs/eosat1`. "
          f"{n_read} further values were read by the tools from the same configuration; they are listed as a "
          "consistency check and are not counted. The weighed dry mass is teaching data and is not counted either.",
          "", "The configuration flown in operations is the repository's `sim/configs/eosat1`; the only tool output "
          "written in its file format is the gnc_lab AOCS overlay (`aocs_overlay.yaml`). No step merges approved "
          "overlays into a configuration (WORKFLOW edge 26).", "", "## Checks (computed values)", ""]
    md += [f'- **{"pass" if c["passed"] else "fail"}** {c["name"]}: {c["detail"]}' for c in checks]
    titles = {COMPUTED: "Values the tools computed", READ: "Values the tools read from the configuration (not counted)",
              TEACHING: "Teaching data (not counted)"}
    for g in (COMPUTED, READ, TEACHING):
        md += ["", f"## {titles[g]}", "",
               "| Quantity | Tool value | Unit | From step | Configuration key | Configuration value | Within 1 % | Note |",
               "|---|---|---|---|---|---|---|---|"]
        md += [f'| {x["quantity"]} | {x["tool_value"]} | {x["unit"]} | {x["from_step"]} | `{x["config_key"]}` | '
               f'{x["config_value"]} | {"yes" if x["agree"] else "no"} | {x["note"]} |' for x in r if x["group"] == g]
    nums = ["| Label | Value | Unit | Tool | Inputs | Check |", "|---|---|---|---|---|---|"] + [
        f'| {x["quantity"]} | {x["tool_value"]} | {x["unit"]} | {x["from_step"]} | {x["config_key"]} | '
        f'{x["group"]}, {"within 1 %" if x["agree"] else "differs"} |' for x in r]
    case = {"schema": "c2o.simconfig.compare/1", "title": "EOSAT-1 tool outputs against the simulator configuration",
            "configuration": "sim/configs/eosat1", "rel_tol": TOL,
            "compare": [{"quantity": x["quantity"], "step": x["from_step"], "config_key": x["config_key"],
                         "group": x["group"]} for x in r],
            "context": {"phase": "E", "element": "1000 Space segment", "baseline": "OB-1"},
            "seeded_from": [{"tool": x["from_step"], "output": x["quantity"], "value": x["tool_value"],
                             "into": x["config_key"]} for x in r]}
    seeds = [{"step": x["from_step"], "output": x["quantity"], "value": x["tool_value"],
              **({"unit": x["unit"]} if x["unit"] else {}), "into": x["config_key"]} for x in r]
    th.record(
        "sim-configuration", "simconfig", phase="E", stage="compliance",
        title={"en": "The design in the simulator configuration: which outputs match which values",
               "fr": "La conception dans la configuration du simulateur : quels résultats correspondent à quelles valeurs"},
        case_texts={"eosat1_simconfig_compare.yaml": _seed.dump_case(case)},
        out_files={"simconfig_result.md": "\n".join(md) + "\n", "NUMBERS.md": "\n".join(nums) + "\n",
                   "comparison.json": json.dumps(r, indent=1)},
        web_result={"exit_code": 0 if n_ok == len(comp) else 1, "passed": n_ok == len(comp), "kind": "compare",
                    "title": case["title"], "checks": checks,
                    "scalars": {"values_compared": len(comp), "values_agree": n_ok, "values_read": n_read,
                                "rel_tol": TOL}, "result": {"rows": r}},
        seeded_from=seeds)
    th.state["steps"]["sim-configuration"]["notes"] = {
        "en": "Recorded by the thread job (no tool command line). One tolerance, 1 %, for every row. Values a tool read "
              "from sim/configs/eosat1 itself (six AOCS mode values, wheel capacity, battery capacity, propulsion line "
              "power and trip) are shown apart and not counted; the image size row of version 2 was a unit "
              "conversion (4 MiB written as 4.19 MB) and is dropped.",
        "fr": "Enregistré par la tâche du fil (pas de ligne de commande d'outil). Une seule tolérance, 1 %, pour chaque "
              "ligne. Les valeurs qu'un outil a lues dans sim/configs/eosat1 elle-même (six valeurs des modes SCAO, "
              "capacité des roues, capacité de la batterie, puissance et seuil de la ligne de propulsion) sont "
              "présentées à part et ne sont pas comptées ; la ligne de taille d'image de la version 2 était une "
              "conversion d'unités (4 Mio écrits 4,19 Mo) et est retirée."}
    th.save()


def ops_readiness(th):
    leop = ex("ait_kit", "leop_svt_coverage.yaml")
    cpt = ex("ait_kit", "cpt_commissioning_coverage.yaml")
    th.step(
        "ops-readiness", "ait_kit", phase="E", stage="compliance",
        title={"en": "Operations readiness: LEOP and commissioning cards covered by tests before launch",
               "fr": "Aptitude aux opérations : fiches LEOP et de recette couvertes par des essais avant le lancement"},
        cases=[{"name": "leop_svt_coverage.yaml", "template": leop, "seeds": []},
               {"name": "cpt_commissioning_coverage.yaml", "template": cpt, "seeds": []}],
        outside=[{"step": "sim-configuration", "output": "the configuration the cards run against (sim/configs/eosat1)",
                  "into": "cards[].card"},
                 {"step": "ait-kit-eps", "output": "AIT-EPS-001 procedure (card COM-001 already run as a test)",
                  "into": "cards[card=commissioning/eps_checkout.md]"},
                 BY_REF("procedures/leop/*.md, procedures/commissioning/*.md (operations cards)")])


# ---------------------------------------------------------------------- review
BUILT = "2026-12-05"     # the date of this build (UTC), also written as mission.yaml built


def compliance_cases(th):
    rep = ex("compliance", "eosat1_report.yaml")
    life = ex("compliance", "eosat1_lifetime_solar_cycle.yaml")
    cas = ex("compliance", "eosat1_casualty.yaml")
    col = ex("compliance", "eosat1_collision.yaml")
    lt = ex("compliance", "eosat1_lifetime.yaml")
    for c in (rep, life, cas, col, lt):
        c.pop("reproduce", None)
    # B-1: the deterministic cases include the cycle-25/26 forecast S5-DR-12 uses, so the rows judged on the worst
    # case see 4.9 to 5.2 years, not the CIRA-72 x 0.35 figure of 4.17 years
    start = 2028.633812457221
    life["activity"] += [
        {"name": "forecast nominal (cycle 25/26)", "model": "spacecdf", "scenario": "nominal", "start_year": start},
        {"name": "forecast weak (cycle 25/26)", "model": "spacecdf", "scenario": "weak", "start_year": start}]
    life["title"] = "EOSAT-1 lifetime: deterministic cases with the cycle-25/26 forecast, and the solar-cycle ensemble"
    life["note"] = (life.get("note", "").rstrip() + " Thread v3: the deterministic cases add the NRLMSIS 2.1 global-mean "
                    "table along the NOAA cycle-25 prediction with a cycle-26 scenario, from the end of the routine "
                    "phase (2028.63), as S5-DR-12 and dvbud use.")
    # A-1 residue: no propellant tank on the iodine spacecraft
    cas["spacecdf_components"] = [c for c in cas.get("spacecdf_components") or [] if "tank" not in c["name"]] + [
        {"name": "iodine thruster unit (aluminium body, ceramic reservoir matrix)", "mass_kg": 0.82, "quantity": 1}]
    th.step(
        "compliance-debris", "compliance", phase="F", stage="compliance",
        title={"en": "Debris-mitigation compliance: lifetime, casualty risk, collision exposure",
               "fr": "Conformité à la réduction des débris : durée de vie, risque au sol, exposition aux collisions"},
        cases=[{"name": "eosat1_report.yaml", "template": rep, "seeds": []},
               {"name": "eosat1_lifetime_solar_cycle.yaml", "template": life, "seeds": [
                    Seed(into="orbits[name=disposal].perigee", source="author",
                         output="disposal perigee of the dvbud budget line (513 x 390 km)", value="390 km")], "meta": False},
               {"name": "eosat1_casualty.yaml", "template": cas, "seeds": [], "meta": False},
               {"name": "eosat1_collision.yaml", "template": col, "seeds": [], "meta": False},
               {"name": "eosat1_lifetime.yaml", "text": yaml.safe_dump(lt, sort_keys=False, allow_unicode=True, width=110),
                "sibling": True}],
        outside=[{"step": "dvbud-budget", "output": "disposal to a 513 x 390 km orbit (budget line)",
                  "into": "eosat1_lifetime_solar_cycle.yaml: orbits[name=disposal]"},
                 {"step": "orbenv-environment", "output": "natural decay lifetimes (compliance recomputes them with its own model)",
                  "into": "comparison only"},
                 {"step": "mmod-environment", "output": "debris flux at 10 cm (compliance takes a spatial density by hand)",
                  "into": "eosat1_collision.yaml: phases[].spatial_density_per_km3 (not wired)"},
                 {"step": "dependability-analysis", "output": "mission reliability at 3 yr (the declared disposal probability "
                                                               "0.92 is an L2 extension, pending the FMECA)",
                  "into": "eosat1_report.yaml: declared.disposal_probability (not wired)"}],
        notes={"en": "The collision case reads its lifetimes from eosat1_lifetime.yaml, the configuration's CIRA-72 "
                     "lifetime case, kept beside the cases. Platform note: compliance recomputes lifetime, flux and "
                     "reliability with its own models; it does not read the orbenv, mmod or dependability results.",
               "fr": "Le cas de collision lit ses durées de vie dans eosat1_lifetime.yaml, le cas de durée de vie "
                     "CIRA-72 de la configuration, placé à côté des cas. Note de plateforme : compliance recalcule la "
                     "durée de vie, le flux et la fiabilité avec ses propres modèles ; il ne lit pas les résultats "
                     "d'orbenv, de mmod ni de dependability."})


def review_pack_cases(th):
    pack = ex("review_pack", "ar/pack_ar.yaml")
    pack.pop("expect", None)
    strip = lambda rel: yaml.safe_dump(_seed.strip_meta(yaml.safe_load((th.pkg / rel).read_text())),  # noqa: E731
                                       sort_keys=False, allow_unicode=True)
    pack.update({"title": "EOSAT-1 acceptance review data pack from the thread's own evidence",
                 "gates": "gates_ar.yaml", "vcd": "vcd_ar.yaml", "evidence": ["evidence_ait.yaml", "evidence_mfg.yaml"],
                 "budgets": ["budget_mass.yaml", "budget_power_arc.yaml"], "risks": "risks_x09.yaml",
                 "items": ["items_ar.yaml"], "baseline": f"eosat1-thread-{BUILT}", "date": BUILT})
    pack.pop("results", None)
    pack["fail_on"] = ["outcome"]
    rp = TOOLS / "review_pack/examples/eosat1"
    # A-3: the deviation for the mass is requested, not granted (it agrees with action A-07); the NCR tally stays
    # D2's teaching data and the step says so
    items = yaml.safe_load((rp / "ar/items_ar.yaml").read_text(encoding="utf-8"))
    for it in items["items"]:
        if it["id"] == "RFD-001":
            it.update(status="open", title="Wet mass 12.41 kg (weighed) above 12.00 kg; mission-specific allocation of "
                                           "the 6UXL slot requested (X-02), not yet granted")
            it.pop("closed_at", None)
    items["source"] = (items.get("source", "") + "; thread v3: RFD-001 open (action A-07). The NCR tally is D2's teaching "
                       "data, not the thread's records")
    th.step(
        "review-pack-ar", "review_pack", phase="D", stage="requirements",
        title={"en": "Acceptance review data pack assembled from the thread's results",
               "fr": "Dossier de revue d'acceptation assemblé à partir des résultats du fil"},
        cases=[{"name": "pack_ar.yaml", "template": pack, "seeds": []},
               {"name": "gates_ar.yaml", "text": (rp / "ar/gates_ar.yaml").read_text(), "sibling": True},
               {"name": "items_ar.yaml", "text": yaml.safe_dump(items, sort_keys=False, allow_unicode=True, width=110),
                "sibling": True},
               {"name": "risks_x09.yaml", "text": (rp / "risks_x09.yaml").read_text(), "sibling": True},
               {"name": "vcd_ar.yaml", "text": strip("cases/se_trace/eosat1_vcd_ar.yaml"), "sibling": True},
               {"name": "evidence_ait.yaml", "text": strip("cases/se_trace/eosat1_evidence_ait.yaml"), "sibling": True},
               {"name": "evidence_mfg.yaml", "text": strip("cases/se_trace/eosat1_evidence_mfg.yaml"), "sibling": True},
               {"name": "budget_mass.yaml", "text": strip("cases/se_trace/eosat1_mass.yaml"), "sibling": True},
               {"name": "budget_power_arc.yaml", "text": strip("cases/se_trace/eosat1_power_arc.yaml"), "sibling": True}],
        outside=[{"step": "se-vcd", "output": "VCD at the acceptance review and its evidence files", "into": "vcd, evidence"},
                 {"step": "se-mass-budget", "output": "mass budget on the iodine configuration", "into": "budgets[0]"},
                 {"step": "se-margins", "output": "power budget on the arc-campaign load", "into": "budgets[1]"},
                 {"source": "standard", "output": "D2 extension X-09 risk seed; ECSS-M-ST-10C AR gate criteria (gates_ar.yaml)",
                  "into": "risks, gates"},
                 {"source": "standard", "output": "D2 Worked Example 9B NCR tally (teaching data, not the thread's records)",
                  "into": "items_ar.yaml: tallies"}],
        notes={"en": "The NCR tally of the pack (27 raised, two major open at the review) is D2 Worked Example 9B "
                     "teaching data, not the thread's records: the as-built and AIT logs of this thread show no open NCR, "
                     "and the mass non-conformance appears as the open SR-MASS-001 line of the VCD. RFD-001 (mass) is "
                     "open, as action A-07 asks.",
               "fr": "Le décompte des non-conformités du dossier (27 ouvertes, deux majeures ouvertes à la revue) est "
                     "une donnée pédagogique de l'exemple traité 9B de D2, pas un enregistrement du fil : les registres "
                     "tel que construit et AIT de ce fil ne montrent aucune non-conformité ouverte, et la non-conformité "
                     "de masse apparaît comme la ligne SR-MASS-001 ouverte du DCV. La RFD-001 (masse) est ouverte, comme "
                     "le demande l'action A-07."})


STEPS = [("launch-if-fit", launch_if_cases), ("sim-configuration", sim_config), ("ops-readiness", ops_readiness),
         ("review-pack-ar", review_pack_cases), ("compliance-debris", compliance_cases)]
