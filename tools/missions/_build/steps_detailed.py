"""Detailed design (Phases B and C): environment, subsystem analyses, dependability, margins."""
from __future__ import annotations

import yaml

from thread import REPO, TOOLS, Seed, approval


def ex(tool: str, name: str) -> dict:
    return yaml.safe_load((TOOLS / tool / "examples" / "eosat1" / name).read_text(encoding="utf-8"))


def cfg(rel: str) -> dict:
    return yaml.safe_load((REPO / "sim" / "configs" / "eosat1" / rel).read_text(encoding="utf-8"))


ORBIT = Seed(into="_", source="eosat1", output="orbit.yaml:altitude_km", value=513, unit="km")
# Mission duration (independent check C-6). The baseline is the 3-year design life (eps.yaml
# array_losses.design_life_years, REQ-MIS-003, REQ-SYS-005): every exposure case (radiation, atomic oxygen,
# debris, power, dependability) uses it. Only the drag make-up line of the delta-v budget uses the 2-year
# routine phase (MR-003), because propellant is spent on station-keeping during routine operations only.
DESIGN_LIFE = Seed(into="_", source="eosat1", output="subsystems/eps.yaml: array_losses.design_life_years "
                   "(3-year design life, the exposure baseline)", value="3 yr")
BY_REF = lambda what, into="(case references)": {"source": "eosat1", "output": what, "into": into}  # noqa: E731


# ---------------------------------------------------------------------- environment
def orbenv_env(th):
    dens = ex("orbenv", "eosat1_density.yaml")
    dens["title"] = "EOSAT-1 neutral density at the operating altitude for three solar-activity cases"
    life = ex("orbenv", "eosat1_lifetime.yaml")
    life["title"] = "EOSAT-1 natural decay lifetime and drag make-up at the iodine wet mass"
    ao = ex("orbenv", "eosat1_ao.yaml")
    wet = cfg("subsystems/prop.yaml")["sc_dry_mass_kg"] + cfg("subsystems/prop.yaml")["propellant_mass_kg"]
    th.step(
        "orbenv-environment", "orbenv", phase="B", stage="environment",
        title={"en": "Orbit environment: density, decay lifetime, atomic oxygen",
               "fr": "Environnement orbital : densité, durée de vie, oxygène atomique"},
        cases=[
            {"name": "eosat1_density.yaml", "template": dens, "seeds": [
                Seed(into="altitudes[2]", step="spacecdf-study", output="orbit_altitude_km", unit="km", quantity=True),
                Seed(into="f107", source="standard", output="EOSAT1_SERIES_BASELINE: solar activity cases (D3)",
                     value=[70, 140, 200], unit="sfu")]},
            {"name": "eosat1_lifetime.yaml", "template": life, "seeds": [
                Seed(into="spacecdf.mass", source="eosat1",
                     output="subsystems/prop.yaml: sc_dry_mass_kg + propellant_mass_kg", value=round(wet, 3),
                     unit="kg", quantity=True),
                Seed(into="ballistic_coefficients_kg_m2[0]", source="eosat1",
                     output="subsystems/prop.yaml: ballistic coefficient (decay-method comment)", value=77.9,
                     unit="kg/m2")]},
            {"name": "eosat1_ao.yaml", "template": ao, "seeds": [
                Seed(into="duration", source=DESIGN_LIFE.source, output=DESIGN_LIFE.output, value="3 yr")]},
        ],
        notes={"en": "The density case needs eosat1_msis_track.csv, a data file of the orbenv examples that the tools "
                     "host supplies with the tool; the package holds YAML cases only. Atomic-oxygen exposure uses the "
                     "3-year design life, the thread's exposure baseline.",
               "fr": "Le cas de densité lit eosat1_msis_track.csv, un fichier de données des exemples d'orbenv que "
                     "le serveur d'outils fournit avec l'outil ; le paquet ne contient que des cas YAML. L'exposition "
                     "à l'oxygène atomique porte sur la durée de vie de conception de 3 ans, la référence du fil "
                     "pour les expositions."})


def radenv_env(th):
    th.step(
        "radenv-environment", "radenv", phase="B", stage="environment",
        title={"en": "Radiation environment: dose behind shielding, cell damage, memory upsets",
               "fr": "Environnement radiatif : dose sous blindage, dégradation des cellules, basculements mémoire"},
        cases=[
            {"name": "eosat1_dose_sphere.yaml", "template": ex("radenv", "eosat1_dose_sphere.yaml"), "seeds": [
                Seed(into="report_depth", source="standard",
                     output="EOSAT1_SERIES_BASELINE: 2.5 mm Al-equivalent shielding (D3 X-1)", value="2.5 mm Al"),
                Seed(into="tid.rdm_required", source="standard", output="ECSS-E-ST-10-12C 5.2 radiation design margin",
                     value=2)]},
            {"name": "eosat1_ddd_cell.yaml", "template": ex("radenv", "eosat1_ddd_cell.yaml"), "seeds": []},
            {"name": "eosat1_see_sdram.yaml", "template": ex("radenv", "eosat1_see_sdram.yaml"), "seeds": []},
            {"name": "eosat1_sector_obc.yaml", "sibling": True,
             "text": (TOOLS / "radenv/examples/eosat1/eosat1_sector_obc.yaml").read_text().replace(
                 '{name: "propulsion + propellant", mass_kg: 1.55,',
                 '{name: "iodine thruster unit with its 0.378 kg load", mass_kg: 1.20,')},
        ],
        notes={"en": "The upset case needs eosat1_gcr_let_obc.csv, a data file of the radenv examples that the tools "
                     "host supplies with the tool. The sector-shielding file beside the cases (not run in this step) "
                     "carries the 1.20 kg iodine unit in place of the former 1.55 kg wet module.",
               "fr": "Le cas de basculements lit eosat1_gcr_let_obc.csv, un fichier de données des exemples de radenv "
                     "que le serveur d'outils fournit avec l'outil. Le fichier de blindage par secteurs placé à côté "
                     "des cas (non exécuté dans cette étape) porte l'unité à iode de 1,20 kg à la place de l'ancien "
                     "module de 1,55 kg avec ergols."},
        outside=[BY_REF("subsystems/eps.yaml: array_losses.design_life_years (3 yr), annual_degradation")])


def mmod_env(th):
    th.step(
        "mmod-environment", "mmod", phase="B", stage="environment",
        title={"en": "Meteoroids and debris: flux and probability of no penetration",
               "fr": "Météoroïdes et débris : flux et probabilité de non-perforation"},
        cases=[{"name": "eosat1_flux.yaml", "template": ex("mmod", "eosat1_flux_d3.yaml"), "seeds": []},
               {"name": "eosat1_risk.yaml", "template": ex("mmod", "eosat1_risk_d3.yaml"), "seeds": [
                   Seed(into="exposure", source=DESIGN_LIFE.source, output=DESIGN_LIFE.output, value="3 yr"),
                   Seed(into="checks.pnp_min.thickness", source="author",
                        output="struct-loads case eosat1_modal_x.yaml: beam.box.wall_t (box wall of the stick model)",
                        value="1 mm")]}],
        outside=[BY_REF("orbit.yaml: inclination_deg; geometry.yaml (faces, NOMINAL attitude)"),
                 {"step": "struct-loads", "output": "case input beam.box.wall_t of eosat1_modal_x.yaml", "value": "1.0 mm",
                  "into": "eosat1_risk.yaml: checks.pnp_min.thickness"}])




# ---------------------------------------------------------------------- subsystems
PROP = cfg("subsystems/prop.yaml")
IODINE_KG = PROP["propellant_mass_kg"]
MODULE_DRY_KG = 0.82          # EOSAT1_IODINE_BASELINE 3.3 (1.20 kg wet unit less 0.378 kg iodine)


def struct_loads(th):
    loads = ex("struct", "eosat1_loads_rail_end.yaml")
    loads["title"] = "EOSAT-1 rail-end bearing under the axial limit load at the iodine wet mass"
    modal = ex("struct", "eosat1_modal_x.yaml")
    modal["title"] = "EOSAT-1 stowed stick model in X with the iodine thruster module"
    for k in ("expect", "checks"):
        loads.pop(k, None)
    modal.pop("expect", None)
    rnd = ex("struct", "eosat1_random_imager.yaml")
    rnd.pop("expect", None)
    th.step(
        "struct-loads", "struct", phase="B", stage="subsystems",
        title={"en": "Structure: launch loads, first modes, random response",
               "fr": "Structure : charges de lancement, premiers modes, réponse aléatoire"},
        cases=[
            {"name": "eosat1_loads_rail_end.yaml", "template": loads, "seeds": [
                Seed(into="mass[1]", source="eosat1", output="subsystems/prop.yaml:propellant_mass_kg",
                     value=IODINE_KG, unit="kg", quantity=True)]},
            {"name": "eosat1_modal_x.yaml", "template": modal, "seeds": [
                Seed(into="oscillators[name=propulsion module (wet)].mass", source="eosat1",
                     output="EOSAT1_IODINE_BASELINE 3.3: module dry mass and iodine load",
                     value=[f"{MODULE_DRY_KG} kg", f"{IODINE_KG} kg"]),
                Seed(into="masses[name=unallocated (E-08)].mass", source="eosat1",
                     output="EOSAT1_IODINE_BASELINE 3.3: unallocated margin 0.77 -> 1.10 kg", value="1.10 kg")]},
            {"name": "eosat1_random_imager.yaml", "template": rnd, "seeds": []},
            {"name": "eosat1_sine.yaml", "template": ex("struct", "eosat1_sine.yaml"), "drop": ["expect"], "seeds": []},
            {"name": "s1_extensions.yaml", "text": (TOOLS / "struct/examples/eosat1/s1_extensions.yaml").read_text(),
             "sibling": True},
        ],
        outside=[BY_REF("subsystems/tcs.yaml node masses, geometry.yaml bus size, prop.yaml sc_dry_mass_kg"),
                 {"source": "standard", "output": "SpaceX RPUG v11 Table 4-6 MPE +3 dB; GSFC-STD-7000B Table 2.4-4; "
                                                  "S1 extension E-02 quasi-static factors (10 g axial, 17 g lateral)",
                  "into": "load_cases, spectra"}])


def thermnet_cases(th):
    hot = ex("thermnet", "eosat1_we63_hot.yaml")
    cold = ex("thermnet", "eosat1_we73_load_shed.yaml")
    for c in (hot, cold):
        c.pop("expect", None)
        c["network"] = "eosat1"
        c["limits"] = {"payload": ["0 degC", "0 degC"]}        # filled by the seeds from the SpaceCDF study
    hot["title"] = "EOSAT-1 hot case, imaging with the cooler on, iodine configuration"
    hot["report_nodes"] = ["structure", "obc", "battery", "payload", "aocs", "prop", "thruster", "panel_mx", "wing_py"]
    cold["title"] = "EOSAT-1 cold-season load shed, tumbling, battery and OBC heaters, iodine configuration"
    cold["report_nodes"] = ["battery", "structure", "obc", "payload", "prop", "thruster", "panel_mz"]
    arc = {k: v for k, v in hot.items() if k not in ("note", "loads", "heaters")}
    arc["title"] = "EOSAT-1 hot case during a disposal campaign: one 20 min arc per orbit, orbit-average loads"
    arc["note"] = ("Orbit-average dissipation of one 20 min arc per 94.5 min orbit (EOSAT1_IODINE_BASELINE 6, 7): "
                   "68 % of the 60 W firing power in the module, 5 % in the reservoir, the 20 W reservoir heater for "
                   "12 min, PPU housekeeping 2 W for 45 min. thermnet takes one constant load per node, so this case "
                   "gives the orbit mean and cannot show the peak at the end of an arc.")
    arc["loads"] = {"obc": "3 W", "structure": "3 W", "ttc": "5.75 W", "aocs": "12 W", "payload": "2.4 W"}
    arc["heaters"] = ["battery", "obc"]
    frac = 1200.0 / 5669.0
    limits = [
        Seed(into="limits.battery", source="standard", output="GS-BPX charge range (V1 Table 3.5)",
             value=["0 degC", "45 degC"]),
        Seed(into="limits.obc", source="standard", output="iOBC-class operating range (V1 H3.2)",
             value=["-25 degC", "85 degC"]),
        Seed(into="limits.payload[0]", step="spacecdf-study", output="payload_temp_min_c", unit="degC", quantity=True),
        Seed(into="limits.payload[1]", step="spacecdf-study", output="payload_temp_max_c", unit="degC", quantity=True),
        Seed(into="limits.prop", source="standard", output="NPT30-I2 brochure: operating temperature -40 to +50 degC",
             value=["-40 degC", "50 degC"]),
        Seed(into="uncertainty", source="standard", output="S2 Ch. 11 / ECSS-E-ST-31C: Phase B uncorrelated model",
             value="10 K"),
    ]
    th.step(
        "thermnet-cases", "thermnet", phase="B", stage="subsystems",
        title={"en": "Thermal: hot, cold and firing-campaign cases against unit limits",
               "fr": "Thermique : cas chaud, froid et campagne de poussée face aux limites des équipements"},
        cases=[
            {"name": "eosat1_hot_imaging.yaml", "template": hot, "seeds": limits},
            {"name": "eosat1_cold_load_shed.yaml", "template": cold, "seeds": limits},
            {"name": "eosat1_hot_arc_campaign.yaml", "template": arc, "seeds": limits + [
                Seed(into="loads.prop", source="eosat1",
                     output="prop.yaml firing_power_w 60 W x 0.68 x 1200/5669 s + PPU 2 W x 45/94.5 min",
                     value=round(60 * 0.68 * frac + 2 * 45 / 94.5, 2), unit="W", quantity=True),
                Seed(into="loads.thruster", source="eosat1",
                     output="60 W x 0.05 x 1200/5669 s + reservoir heater 20 W x 12/94.5 min",
                     value=round(60 * 0.05 * frac + 20 * 12 / 94.5, 2), unit="W", quantity=True)]},
        ],
        outside=[BY_REF("subsystems/tcs.yaml: network (16 nodes, live file with the iodine thruster and the -X doubler)")])


def powerbal_cases(th):
    siz = ex("powerbal", "eosat1_sizing.yaml")
    siz.pop("expect", None)
    siz["title"] = "EOSAT-1 wing and battery sizing with the arc-campaign load"
    bal = ex("powerbal", "eosat1_balance.yaml")
    bal.pop("expect", None)
    bal["title"] = "EOSAT-1 energy balance over the year, end of life, nominal operations"
    balarc = ex("powerbal", "eosat1_balance.yaml")
    balarc.pop("expect", None)
    balarc["title"] = "EOSAT-1 energy balance during a disposal campaign: one 20 min arc per orbit"
    rad = ex("powerbal", "eosat1_radiation.yaml")
    rad.pop("expect", None)
    rad["title"] = "EOSAT-1 wing radiation degradation over 3 years with the radenv fluence"
    disc = ex("powerbal", "eosat1_eclipse_discharge.yaml")
    disc.pop("expect", None)
    disc["title"] = "EOSAT-1 battery through one firing orbit: arc in sunlight, then the longest eclipse"
    disc["profile"]["segments"] = [
        {"name": "arc in sunlight (battery share)", "duration": "20 min", "power": "-17.8 W"},
        {"name": "recharge before eclipse", "duration": "20 min", "power": "20 W"},
        {"name": "longest eclipse", "duration": "34.9423 min", "power": "-22.8 W"}]
    phi = '["3yr_0.95"].cell.phi_1MeV_eq_cm2'
    th.step(
        "powerbal-cases", "powerbal", phase="B", stage="subsystems",
        title={"en": "Power: array and battery sizing, radiation loss, energy balance with firing arcs",
               "fr": "Énergie : dimensionnement panneaux et batterie, pertes par rayonnement, bilan avec arcs de poussée"},
        cases=[
            {"name": "eosat1_radiation.yaml", "template": rad, "seeds": [
                Seed(into=f"fluence.{k}", step="radenv-environment", case="eosat1_ddd_cell.yaml", output=phi, digits=4, unit="1/cm2")
                for k in ("pmax", "voc", "isc")]},
            {"name": "eosat1_sizing.yaml", "template": siz, "seeds": [
                Seed(into="wing.loads.arc_campaign", source="eosat1",
                     output="EOSAT1_IODINE_BASELINE 11.1: orbit-average load on the arc profile [SIM]", value=39.2,
                     unit="W", quantity=True)]},
            {"name": "eosat1_balance.yaml", "template": bal, "seeds": []},
            {"name": "eosat1_balance_arc_campaign.yaml", "template": balarc, "seeds": [
                Seed(into="loads.orbit_average", source="eosat1",
                     output="EOSAT1_IODINE_BASELINE 11.1: orbit-average load on the arc profile [SIM]", value=39.2,
                     unit="W", quantity=True)]},
            {"name": "eosat1_arc_orbit_battery.yaml", "template": disc, "seeds": [
                Seed(into="profile.segments[0].power", source="eosat1",
                     output="EOSAT1_IODINE_BASELINE 6: battery supplies 87.8 W load less 70 W daylight generation",
                     value="-17.8 W")]},
        ],
        outside=[BY_REF("subsystems/eps.yaml (array loss stack, battery 100 Wh), orbit.yaml TLE (source: eosat1)")])


def adcsbud_cases(th):
    dist = ex("adcsbud", "eosat1_disturbances.yaml")
    dist["title"] = "EOSAT-1 worst-case disturbance torques at 513 km with orbenv densities"
    dist.pop("expect", None)
    seeds = [Seed(into=f"aero.density_cases[{i}].rho", step="orbenv-environment", output=f"track.F{f}.rho",
                  digits=4, unit="kg/m3", quantity=True) for i, f in enumerate((70, 140, 200))]
    act = ex("adcsbud", "eosat1_actuators.yaml")
    act.pop("expect", None)
    pt = ex("adcsbud", "eosat1_pointing.yaml")
    pt.pop("expect", None)
    mom = ex("adcsbud", "eosat1_momentum_worst.yaml")
    mom.pop("expect", None)
    th.step(
        "adcsbud-budgets", "adcsbud", phase="B", stage="subsystems",
        title={"en": "Attitude budgets: disturbances, wheels and magnetorquers, pointing",
               "fr": "Bilans d'attitude : perturbations, roues et magnétocoupleurs, pointage"},
        cases=[{"name": "eosat1_disturbances.yaml", "template": dist, "seeds": seeds},
               {"name": "eosat1_actuators.yaml", "template": act, "seeds": []},
               {"name": "eosat1_momentum_worst.yaml", "template": mom, "seeds": []},
               {"name": "eosat1_pointing.yaml", "template": pt, "seeds": [
                   Seed(into="budgets[0].requirements.APE", step="spacecdf-study",
                        output="payload_pointing_accuracy_deg", unit="deg", quantity=True)]}],
        outside=[BY_REF("subsystems/aocs.yaml (inertia, wheels, magnetorquers, sensors, disturbances)")])


def dvbud_cases(th):
    res = th.result("orbenv-environment", "eosat1_density.yaml")["result"]["points"]
    i = next(k for k, p in enumerate(res) if abs(p["h_km"] - 513) < 0.01 and p["f107"] == 140)
    bud = ex("dvbud", "eosat1_budget.yaml")
    bud["title"] = "EOSAT-1 delta-v budget with the iodine thruster: 2-year active phase and disposal"
    dis = ex("dvbud", "eosat1_disposal.yaml")
    dec = ex("dvbud", "eosat1_natural_decay.yaml")
    for c in (bud, dis, dec):
        c.pop("expect", None)
    # B-1: judge the disposal on the case the books use (S5-DR-12: 4.94 to 5.20 years on the cycle-25/26
    # forecast, at or over the limit; L2-DR-02), not on the configuration's CIRA-72 x 0.35 table (4.17 yr)
    dis["checks"]["model"] = "cycle_weak"
    dis["title"] = "EOSAT-1 disposal options from 513 km at the end of the 2-year routine phase (S5 Ch 15)"
    # C-7: the natural-decay case starts at the orbit epoch (2026.63); its model names say so, and it carries
    # no disposal (the disposal starts 2 years later, in eosat1_disposal.yaml)
    dec.pop("propulsive", None)
    dec["models"] = {f"{k}_from_2026": v for k, v in dec["models"].items()}
    dec["title"] = "EOSAT-1 natural decay from 513 km at the orbit epoch 2026.63, no disposal (S5 Ch 5)"
    proposed = th.out("orbenv-environment", f"points[{i}].rho_kg_m3", "eosat1_density.yaml")
    th.step(
        "dvbud-budget", "dvbud", phase="B", stage="subsystems",
        title={"en": "Delta-v and propellant budget, disposal options, natural decay",
               "fr": "Bilan de delta-v et d'ergols, options de retrait, décroissance naturelle"},
        cases=[{"name": "eosat1_budget.yaml", "template": bud, "seeds": [
                    Seed(into="drag.rho", step="orbenv-environment", output=f"points[{i}].rho_kg_m3", digits=4,
                         unit="kg/m3", note="proposed; approved value 6.45e-13 kg/m3 (design case, F10.7 about 150)",
                         transform=lambda _v: "6.45e-13 kg/m3")]},
               {"name": "eosat1_disposal.yaml", "template": dis, "seeds": []},
               {"name": "eosat1_natural_decay.yaml", "template": dec, "seeds": []}],
        outside=[BY_REF("subsystems/prop.yaml (thrust 0.8 mN, Isp 1165 s, 0.378 kg iodine, floor 19 g), orbit.yaml"),
                 {"source": "standard", "output": "S5-DR-12 and L2-DR-02: the disposal is judged on the cycle-25/26 "
                                                  "forecast (cycle_weak, the upper end of S5's 4.94 to 5.20 years)",
                  "into": "eosat1_disposal.yaml: checks.model"}],
        notes={"en": "Two epochs: the disposal case starts at 2028.63, the end of the 2-year routine phase; the "
                     "natural-decay case starts at the orbit epoch 2026.63 and its model names carry _from_2026. "
                     "The drag make-up line covers the 2-year routine phase only; the exposure cases of the thread "
                     "use the 3-year design life. Platform note: the stored result calls the electric thruster's "
                     "capability \"blow-down quadrature\", a label of the tool's former monopropellant path.",
               "fr": "Deux époques : le cas de retrait commence en 2028,63, à la fin de la phase de routine de 2 ans ; "
                     "le cas de décroissance naturelle commence à l'époque de l'orbite, 2026,63, et ses noms de "
                     "modèles portent _from_2026. La ligne de compensation de la traînée ne couvre que la phase de "
                     "routine de 2 ans ; les cas d'exposition du fil utilisent la durée de vie de conception de 3 ans. "
                     "Note de plateforme : le résultat enregistré appelle la capacité du propulseur électrique "
                     "« blow-down quadrature », une étiquette de l'ancienne branche monoergol de l'outil."})
    # C-1: the case's own record says what was approved in place of the proposed density
    cp = th.pkg / "cases" / "dvbud" / "eosat1_budget.yaml"
    doc = yaml.safe_load(cp.read_text(encoding="utf-8"))
    for r in doc.get("seeded_from") or []:
        if r.get("into") == "drag.rho":
            r["approved"] = "6.45e-13 kg/m3 (prop.yaml design case, F10.7 about 150), approved with changes"
    from c2o_core import seed as _seed
    cp.write_text(_seed.dump_case(doc), encoding="utf-8")
    th.state["steps"]["dvbud-budget"]["_proposed_rho"] = proposed
    th.save()




def _fe_extensions_iodine() -> str:
    """The fe_bridge S1 extension file with the iodine module (independent check A-1, action A-14 of v2)."""
    t = (TOOLS / "fe_bridge/examples/eosat1/fe_s1_extensions.yaml").read_text(encoding="utf-8")
    old_u = 'value: 0.77\n    unit: kg\n    reason: "E-08 / NUMBERS H1.6 dry mass no tcs.yaml node carries (unallocated)"'
    new_u = ('value: 1.10\n    unit: kg\n    reason: "E-08 / NUMBERS H1.6 dry mass no tcs.yaml node carries (unallocated); '
             '1.10 kg on the iodine baseline (EOSAT1_IODINE_BASELINE 3.3, 0.77 kg before the 0.33 kg saving)"')
    old_p = "value: 0.400\n    unit: kg\n    reason: \"E-10 propellant load used by S1"
    new_p = "value: 0.378\n    unit: kg\n    reason: \"Iodine load of prop.yaml (worked-example thread); formerly the E-10 propellant load used by S1"
    assert old_u in t and old_p in t
    return t.replace(old_u, new_u).replace(old_p, new_p)


def fe_bridge_cases(th):
    frame = ex("fe_bridge", "eosat1_frame_fe.yaml")
    frame.pop("expect", None)
    for it in frame.get("masses") or frame.get("units") or []:
        if isinstance(it, dict) and it.get("name") == "prop":
            it["mass"] = ["0.82 kg", {"eosat1": "s1.e10.propellant_mass"}]   # iodine unit dry + load (thread file)
    frame["requirements"]["mass"] = "12.378 kg"
    frame["compare"]["struct_case"] = "struct_modal_x.yaml"
    frame["title"] = "EOSAT-1 stowed frame shell model with the iodine thruster unit"
    # the example compares with ../../../struct/examples/eosat1/eosat1_modal_x.yaml, a path the tools
    # host refuses; the thread's own struct case is copied beside this one instead
    from c2o_core import seed as _seed
    modal = _seed.strip_meta(yaml.safe_load((th.pkg / "cases/struct/eosat1_modal_x.yaml").read_text()))
    modal["extensions"] = ["struct_s1_extensions.yaml"]
    th.step(
        "fe-bridge-frame", "fe_bridge", phase="C", stage="subsystems", sandbox=False,
        title={"en": "Finite elements: the frame model against the hand calculation",
               "fr": "Éléments finis : le modèle du châssis face au calcul manuel"},
        cases=[{"name": "eosat1_frame_fe.yaml", "template": frame, "seeds": [
                    Seed(into="requirements.mass", source="eosat1",
                         output="subsystems/prop.yaml: sc_dry_mass_kg + propellant_mass_kg (12.0 + 0.378 kg)",
                         value="12.378 kg")]},
               {"name": "struct_modal_x.yaml", "text": yaml.safe_dump(modal, sort_keys=False, allow_unicode=True),
                "sibling": True},
               {"name": "struct_s1_extensions.yaml",
                "text": (TOOLS / "struct/examples/eosat1/s1_extensions.yaml").read_text(), "sibling": True},
               {"name": "fe_s1_extensions.yaml", "text": _fe_extensions_iodine(), "sibling": True}],
        outside=[BY_REF("geometry.yaml bus size; S1 extension frame section (fe_s1_extensions.yaml)"),
                 {"step": "struct-loads", "output": "the approved struct stick model (eosat1_modal_x.yaml), copied "
                                                    "beside this case as struct_modal_x.yaml",
                  "into": "eosat1_frame_fe.yaml: compare.struct_case"},
                 {"source": "eosat1", "output": "EOSAT1_IODINE_BASELINE 3.3: unit dry mass 0.82 kg, iodine 0.378 kg, "
                                                "unallocated 1.10 kg", "into": "fe_s1_extensions.yaml, masses[name=prop]"}],
        notes={"en": "Run outside the tools-host sandbox: the case starts Gmsh and CalculiX, which the sandbox does not "
                     "allow (fe_bridge declares no [tool.c2o_web] exceptions). The approved struct case and its S1 "
                     "extension file are copied beside this case because the example names them by a path outside "
                     "the run folder. The thread's copy of fe_s1_extensions.yaml carries the iodine unit (0.82 kg dry, "
                     "0.378 kg iodine) and the 1.10 kg unallocated mass; S1 itself is not yet revised.",
               "fr": "Exécuté hors du bac à sable du serveur d'outils : le cas lance Gmsh et CalculiX, ce que le bac à "
                     "sable n'autorise pas (fe_bridge ne déclare aucune exception [tool.c2o_web]). Le cas struct "
                     "approuvé et son fichier d'extension S1 sont copiés à côté de ce cas, car l'exemple les désigne "
                     "par un chemin hors du dossier d'exécution. La copie de fe_s1_extensions.yaml du fil porte "
                     "l'unité à iode (0,82 kg à sec, 0,378 kg d'iode) et la masse non allouée de 1,10 kg ; S1 "
                     "lui-même n'est pas encore révisé."})


def _has(th, step, output, case=None):
    try:
        th.out(step, output, case)
        return True
    except Exception:  # noqa: BLE001
        return False


def gnc_lab_cases(th):
    ctl = ex("gnc_lab", "eosat1_control.yaml")
    ctl.pop("expect", None)
    exp = ex("gnc_lab", "eosat1_export.yaml")
    exp.pop("expect", None)
    exp.pop("sil", None)       # the sil block copies the whole configuration; the tools host sandbox refuses it
    th.step(
        "gnc-lab-control", "gnc_lab", phase="C", stage="subsystems",
        title={"en": "GNC: controller design and the AOCS export for the simulator",
               "fr": "GNC : conception du contrôleur et export AOCS pour le simulateur"},
        cases=[{"name": "eosat1_control.yaml", "template": ctl, "seeds": [
                    Seed(into="disturbance", step="adcsbud-budgets", case="eosat1_disturbances.yaml", output="rss",
                         digits=3, unit="N m", quantity=True)]},
               {"name": "eosat1_export.yaml", "template": exp, "seeds": []}],
        outside=[BY_REF("subsystems/aocs.yaml (inertia, control modes, magnetorquers, sensors)")])


def sclink_cases(th):
    lad = ex("sclink", "eosat1_downlink_ladder.yaml")
    lad["checks"].pop("published", None)
    vol = ex("sclink", "eosat1_data_volume.yaml")
    vol.pop("checks", None)
    up = ex("sclink", "eosat1_uplink.yaml")
    if isinstance(up.get("checks"), dict):
        up["checks"].pop("published", None)
    th.step(
        "sclink-budget", "sclink", phase="B", stage="subsystems",
        title={"en": "Link budget: downlink rate ladder, uplink, daily data volume",
               "fr": "Bilan de liaison : paliers de débit descendant, liaison montante, volume quotidien"},
        cases=[{"name": "eosat1_downlink_ladder.yaml", "template": lad, "seeds": [
                    Seed(into="checks.min_margin_db", step="spacecdf-study", output="link_margin_min_db", unit="dB",
                         note="SpaceCDF REQ-STD-008: at least 3 dB at minimum elevation")]},
               {"name": "eosat1_uplink.yaml", "template": up, "seeds": []},
               {"name": "eosat1_data_volume.yaml", "template": vol, "seeds": []}],
        outside=[BY_REF("subsystems/ttc.yaml (rate tiers, PA level), orbit.yaml ground stations and TLE")])


def optpay_cases(th):
    bud = ex("optpay", "eosat1_budget.yaml")
    dv = ex("optpay", "eosat1_datavol.yaml")
    for c in (bud, dv):
        c.pop("expect", None)
    # B-3: the budget answers REQ-MIS-001 too (GSD <= 10 m), and the daily volume uses the routine plan
    bud["title"] = "EOSAT-1 optical payload budget (all four budgets, with the REQ-MIS-001 ground sample distance)"
    frames = Seed(into="datavol.frames_per_day", source="eosat1",
                  output="planning/standard_plans.yaml nominal_ops_day: two daylight imaging acquisitions per 24 h",
                  value=2)
    th.step(
        "optpay-budget", "optpay", phase="B", stage="subsystems",
        title={"en": "Optical payload: geometry, radiometry, MTF and data volume",
               "fr": "Charge utile optique : géométrie, radiométrie, FTM et volume de données"},
        cases=[{"name": "eosat1_budget.yaml", "template": bud, "seeds": [
                    Seed(into="geometry.checks.gsd_max", source="spacecdf",
                         output="REQ-MIS-001: ground sample distance <= 10 m at nadir (SpaceCDF RTM)", value="10 m"),
                    frames]},
               {"name": "eosat1_datavol.yaml", "template": dv, "seeds": [
                    Seed(into="frames_per_day", source=frames.source, output=frames.output, value=2)]},
               {"name": "eosat1_instrument.yaml", "text": (TOOLS / "optpay/examples/eosat1/eosat1_instrument.yaml").read_text(),
                "sibling": True},
               {"name": "p1_extensions.yaml", "text": (TOOLS / "optpay/examples/eosat1/p1_extensions.yaml").read_text(),
                "sibling": True}],
        outside=[BY_REF("subsystems/payload.yaml (bands, focal plane, store), ttc.yaml rate tiers"),
                 {"step": "spacecdf-study", "output": "REQ-MIS-001: ground sample distance <= 10 m, SNR >= 100 at 443 nm",
                  "into": "eosat1_budget.yaml: geometry.checks.gsd_max"}])


def dependability_cases(th):
    rbd = ex("dependability", "eosat1_rbd_mission.yaml")
    rbd["rates"] = "reliability_rates.yaml"
    rbd.pop("expect", None)
    fm = ex("dependability", "eosat1_fmeca.yaml")
    der = ex("dependability", "eosat1_derating.yaml")
    for c in (fm, der):
        c.pop("expect", None)
    fm_text = yaml.safe_dump(fm, sort_keys=False, allow_unicode=True, width=110)
    if "reliability_rates.yaml" in fm_text:
        for k, v in list(fm.items()):
            if isinstance(v, str) and v.endswith("reliability_rates.yaml"):
                fm[k] = "reliability_rates.yaml"
    th.step(
        "dependability-analysis", "dependability", phase="C", stage="requirements",
        title={"en": "Dependability: FMECA, mission reliability, part derating",
               "fr": "Sûreté de fonctionnement : AMDEC, fiabilité de mission, déclassement des composants"},
        cases=[{"name": "eosat1_fmeca.yaml", "template": fm, "seeds": []},
               {"name": "eosat1_rbd_mission.yaml", "template": rbd, "seeds": [
                   Seed(into="rates", source="spacecdf",
                        output="design/configs/reliability_rates.yaml (a declared input: the tools host copies it "
                               "beside the case)",
                        value="reliability_rates.yaml"),
                   Seed(into="requirement.R_min", source="author", output="D4 Ch. 3: mission reliability requirement 0.80 at 3 yr",
                        value=0.80)]},
               {"name": "eosat1_derating.yaml", "template": der, "seeds": []}],
        outside=[BY_REF("fdir/, scenarios/ failure catalogue; eps.yaml bus voltages; tcs.yaml alarm thresholds")])


def se_margins(th):
    from c2o_core import seed as _seed
    from c2o_se_trace import seeders
    yt = th.result("powerbal-cases", "eosat1_balance.yaml")["result"]["year_table"]
    i = min(range(len(yt)), key=lambda k: yt[k]["gen_W"])
    power = {
        "schema": "c2o.se_trace.budget/1", "budget": "power", "kind": "capability",
        "title": "EOSAT-1 power at end of life, worst day of the year, nominal and arc-campaign loads",
        "unit": "W", "policy": ["gsfc_std_1000_rev_i", "esa_sre_pa_2011_097"],
        "capability": {"value": "0 W", "source": "c2o-powerbal balance: lowest orbit-average generation of the year, end of life"},
        "snapshots": [{"review": "CDR", "phase": "C"}, {"review": "AR", "phase": "D"}],
        "items": [{"name": "orbit-average load, arc campaign (one 20 min arc per orbit)", "value": "39.2 W",
                   "category": "C"}]}
    res = th.result("dvbud-budget", "eosat1_budget.yaml")["result"]
    dv, rows = seeders.dv_budget_from_dvbud(
        res["lines"], title="EOSAT-1 delta-v budget from the dvbud lines, iodine thruster",
        capability_m_s=res["capability"]["blowdown"]["capability_m_s"],
        capability_source="c2o-dvbud budget: rocket equation on 0.378 kg iodine at 1165 s, 12.378 kg wet",
        policy=["eosat1_prop_rule", "esa_sre_pa_2011_097"])
    for r in rows:
        r["tool"], r["case"] = "dvbud", "eosat1_budget.yaml"
    dv["seeded_from"] = _seed.case_rows(rows)
    dv["context"] = {"phase": "C", "element": "1700 Propulsion", "baseline": "AB-1"}
    th.step(
        "se-margins", "se_trace", phase="C", stage="requirements",
        title={"en": "Margins: power and delta-v budgets from the analysis results",
               "fr": "Marges : bilans de puissance et de delta-v issus des résultats d'analyse"},
        cases=[{"name": "eosat1_power_arc.yaml", "template": power, "seeds": [
                    Seed(into="capability.value", step="powerbal-cases", case="eosat1_balance.yaml",
                         output=f"year_table[{i}].gen_W", digits=4, unit="W", quantity=True),
                    Seed(into="items[0].value", source="eosat1",
                         output="EOSAT1_IODINE_BASELINE 11.1: orbit-average load on the arc profile [SIM] (the load "
                                "of the powerbal arc-campaign case)", value=39.2, unit="W", quantity=True)]},
               {"name": "eosat1_dv_iodine.yaml", "text": _seed.dump_case(dv)}],
        outside=[{"step": "dvbud-budget", "output": f"lines ({len(res['lines'])} lines) and capability",
                  "value": round(res["total_m_s"], 2), "unit": "m/s", "into": "eosat1_dv_iodine.yaml: items[].value"}])


STEPS = [("orbenv-environment", orbenv_env), ("radenv-environment", radenv_env), ("mmod-environment", mmod_env),
         ("struct-loads", struct_loads), ("fe-bridge-frame", fe_bridge_cases), ("thermnet-cases", thermnet_cases),
         ("powerbal-cases", powerbal_cases), ("adcsbud-budgets", adcsbud_cases), ("gnc-lab-control", gnc_lab_cases),
         ("dvbud-budget", dvbud_cases), ("sclink-budget", sclink_cases), ("optpay-budget", optpay_cases),
         ("dependability-analysis", dependability_cases), ("se-margins", se_margins)]
