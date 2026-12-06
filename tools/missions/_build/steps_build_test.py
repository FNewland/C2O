"""Build (boards, harness, gateware, software, parts) and test (SIL, levels, AIT, VCD)."""
from __future__ import annotations

import yaml

import json
from pathlib import Path

from c2o_core import seed as _seed
from steps_detailed import BY_REF, cfg, ex
from thread import REPO, TOOLS, Seed, approval


def sib(tool: str, name: str) -> dict:
    return {"name": name, "text": (TOOLS / tool / "examples" / "eosat1" / name).read_text(encoding="utf-8"),
            "sibling": True}


# ---------------------------------------------------------------------- build
def pcb_cases(th):
    tree = ex("pcb", "pdm_powertree.yaml")
    tree["title"] = "EOSAT-1 PDM-A power tree, nine lines, with the 82 W iodine thruster line"
    tree.pop("expect", None)
    der = ex("pcb", "pdm_derating.yaml")
    der.pop("expect", None)
    th.step(
        "pcb-pdm", "pcb", phase="C", stage="electronics",
        title={"en": "Power distribution board: power tree and part stress",
               "fr": "Carte de distribution : arbre d'alimentation et contraintes des composants"},
        cases=[{"name": "pdm_powertree.yaml", "template": tree, "seeds": [
                    Seed(into="elements[name=prop].power", source="eosat1", output="simulation.yaml:eps.line_power_w.prop",
                         value=cfg("simulation.yaml")["eps"]["line_power_w"]["prop"], unit="W",
                         transform=lambda _v: {"eosat1": "simulation.yaml:eps.line_power_w.prop", "unit": "W"},
                         note="82 W: 60 W firing, 20 W reservoir heater, 2 W PPU"),
                    Seed(into="elements[name=prop].trip", source="eosat1",
                         output="simulation.yaml:eps.overcurrent.thresholds_a.prop",
                         value=cfg("simulation.yaml")["eps"]["overcurrent"]["thresholds_a"]["prop"], unit="A",
                         transform=lambda _v: {"eosat1": "simulation.yaml:eps.overcurrent.thresholds_a.prop",
                                               "unit": "A"})]},
               {"name": "pdm_derating.yaml", "template": der, "seeds": []}],
        outside=[BY_REF("eps.yaml line powers, simulation.yaml trips, shed levels and bus protection"),
                 {"step": "dependability-analysis", "output": "derating rule set EEE-INST-002 (same policy)",
                  "into": "pdm_derating.yaml: policy"}])


def harness_cases(th):
    h = ex("harness", "eosat1_harness.yaml")
    h.pop("expect", None)
    th.step(
        "harness-pfm", "harness", phase="C", stage="electronics",
        title={"en": "Harness: lines, wire gauges, voltage drop and protection coordination",
               "fr": "Harnais : lignes, sections de fil, chute de tension et coordination des protections"},
        cases=[{"name": "eosat1_harness.yaml", "template": h, "seeds": []}],
        outside=[{"step": "pcb-pdm", "output": "nine PDM lines with their design currents and trips (same configuration keys)",
                  "into": "eosat1.power_lines"},
                 BY_REF("simulation.yaml line powers and trips, geometry.yaml unit positions")])


def fpga_cases(th):
    seu = ex("fpga_flow", "eosat1_seu_ch11.yaml")
    seu.pop("expect", None)
    seu["title"] = "Scrub period for an SRAM alternative to the EOSAT-1 payload FPGA, with the radenv upset rate"
    seu["upset_rates"]["radenv_total"] = "0 /day"      # filled by the seed below
    seu["central"] = "radenv_total"                    # B-2: the check uses the seeded rate, protons included
    edac = ex("fpga_flow", "eosat1_edac_ch08.yaml")
    edac.pop("expect", None)
    th.step(
        "fpga-seu", "fpga_flow", phase="C", stage="electronics",
        title={"en": "FPGA: upset budget, scrubbing and memory protection",
               "fr": "FPGA : bilan des basculements, rafraîchissement et protection mémoire"},
        cases=[{"name": "eosat1_seu.yaml", "template": seu, "seeds": [
                    Seed(into="upset_rates.ch7_sdram", step="radenv-environment", case="eosat1_see_sdram.yaml",
                         output='heavy_ion["GCR LIS (upper bound)"].rate_per_bit_day', digits=5, unit="per bit per day",
                         transform=lambda v: f"{v:g} /day"),
                    Seed(into="upset_rates.radenv_total", step="radenv-environment", case="eosat1_see_sdram.yaml",
                         output='heavy_ion["GCR LIS (upper bound)"].total_per_bit_day', digits=5,
                         unit="per bit per day", transform=lambda v: f"{v:g} /day",
                         note="heavy ions plus trapped protons, the rate the check uses")]},
               {"name": "eosat1_edac.yaml", "template": edac, "seeds": []}],
        outside=[BY_REF("eps.yaml design life (3 yr), orbit period")])


def fsw_kit_cases(th):
    rg = ex("fsw_kit", "eosat1_rate_groups.yaml")
    pus = ex("fsw_kit", "eosat1_pus_coverage.yaml")
    dd = ex("fsw_kit", "eosat1_dictdiff_xtce.yaml")
    for c in (rg, pus, dd):
        c.pop("expect", None)
    th.step(
        "fsw-kit-checks", "fsw_kit", phase="C", stage="electronics",
        title={"en": "Flight software: task timing, dictionary and PUS coverage",
               "fr": "Logiciel de vol : ordonnancement, dictionnaire et couverture PUS"},
        cases=[{"name": "eosat1_rate_groups.yaml", "template": rg, "seeds": []},
               {"name": "eosat1_pus_coverage.yaml", "template": pus, "seeds": []},
               {"name": "eosat1_dictdiff_xtce.yaml", "template": dd, "seeds": []},
               sib("fsw_kit", "s7_extensions.yaml")],
        outside=[BY_REF("telemetry/, commands/ catalogues, xtce/, aocs.yaml integration step, obdh.yaml watchdog"),
                 {"step": "gnc-lab-control", "output": "controller rates (control loop period = RG-A period)",
                  "into": "tasks[name=RG-A].period (by reference)"}])


WIRE_G_PER_M = {"22": 5.6, "24": 3.7, "26": 2.4, "28": 1.6}     # [ASSUMPTION] as the mfg example (28 AWG added)
MICRO_D_G = {9: 4.5, 15: 6.0, 21: 7.5, 25: 8.5, 37: 11.0}       # [ASSUMPTION] plug with backshell
RF_G = {"sma": 2.0, "mmcx": 1.0}


def mfg_harness_from_thread(th) -> tuple[dict, float, dict]:
    """The thread's harness (harness-pfm step) as an mfg wire list (c2o.mfg.harness/1), its BOM mass and counts.

    Wires, gauges and lengths come from the harness run's wiring list; connectors are the harness-side plugs of
    the 22 unit connectors; contacts are two per conductor. Masses per metre and per part are the mfg example's
    engineering estimates (labelled)."""
    run = th.run_dir("harness-pfm")
    res = json.loads((run / "web_result.json").read_text(encoding="utf-8"))["result"]
    rows = []
    for line in (run / "out" / "wiring_list.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(c) >= 8 and c[0].startswith("W") and c[0][1:].isdigit():
            rows.append(c)
    coax_len = sum(float(c[7]) for c in rows if c[5] == "coax")
    lead = {"dist": "pert", "o": "2 wk", "m": "4 wk", "p": "8 wk"}
    types, wires = {}, []
    for c in rows:
        awg = c[5]
        t = "COAX" if awg == "coax" else f"W{awg}"
        if t not in types:
            if t == "COAX":
                mpm = round(1000 * res["mass"]["coax_kg"] / coax_len, 2) if coax_len else 9.0
                types[t] = {"pn": "EO1-1190-CX", "name": "RF coaxial cable, RG-178 class", "mass_per_m": f"{mpm} gram",
                            "lead": lead, "source": "harness-pfm run: coax mass over coax length"}
            else:
                types[t] = {"pn": f"EO1-1190-W{awg}", "name": f"Wire {awg} AWG, ETFE, silver-plated copper",
                            "mass_per_m": f"{WIRE_G_PER_M.get(awg, 3.7)} gram", "lead": lead,
                            "source": "[ASSUMPTION] engineering estimate of mass per metre (mfg example)"}
        wires.append({"id": c[0], "type": t, "from": c[3], "to": c[4], "length": f"{float(c[7]):.3f} m"})
    conns = []
    for ref, d in res["connectors"].items():
        fam, n = d["family"], int(d["contacts"])
        if fam == "micro-d":
            pn, name, g = f"EO1-1190-MDM{n}", f"Micro-D {n}-way plug with backshell", MICRO_D_G.get(n, 4.5 + 0.2 * (n - 9))
        else:
            pn, name, g = f"EO1-1190-{fam.upper()}", f"{fam.upper()} RF plug", RF_G.get(fam, 2.0)
        conns.append({"ref": f"P-{ref}", "pn": pn, "name": name, "mass": f"{g} gram",
                      "lead": {"dist": "pert", "o": "4 wk", "m": "8 wk", "p": "16 wk"}})
    n_crimp = 2 * sum(1 for c in rows if c[5] != "coax")
    contacts = [{"pn": "EO1-1190-CT24", "name": "Crimp contact, size 22-28 AWG", "qty": n_crimp, "mass": "0.05 gram",
                 "lead": {"dist": "pert", "o": "4 wk", "m": "6 wk", "p": "12 wk"}}]
    doc = {"schema": "c2o.mfg.harness/1",
           "title": "EOSAT-1 PFM harness wire list from the harness-pfm step (thread's own harness)",
           "source": "harness-pfm run wiring list and connector table (c2o-harness); masses per metre and per part "
                     "are engineering estimates [ASSUMPTION]",
           "prefix": "EO1-1190", "service_loop": 0.1, "wire_types": types, "wires": wires,
           "connectors": conns, "contacts": contacts}
    mass = 0.0
    lengths = {}
    for w in wires:
        lengths[w["type"]] = lengths.get(w["type"], 0.0) + float(w["length"].split()[0])
    for t, L in lengths.items():
        mass += L * 1.1 * float(types[t]["mass_per_m"].split()[0]) / 1000
    mass += sum(float(c["mass"].split()[0]) for c in conns) / 1000 + n_crimp * 0.05 / 1000
    counts = {"wires": len(wires), "conductors": sum(1 for c in rows if c[5] != "coax"), "contacts": n_crimp,
              "connectors": len(conns),
              "mdm9": sum(1 for c in conns if c["pn"] == "EO1-1190-MDM9"),
              "by_pn": {pn: sum(1 for c in conns if c["pn"] == pn) for pn in sorted({c["pn"] for c in conns})}}
    return doc, mass, counts


def _harness_bom_mass(th, harness: dict) -> float:
    """The mass mfg itself books for the wire list (its importer, so the BOM total is exact)."""
    import tempfile
    from c2o_mfg import importers
    with tempfile.TemporaryDirectory() as td:
        f = Path(td) / "eosat1_harness_wirelist.yaml"
        f.write_text(yaml.safe_dump(harness, sort_keys=False), encoding="utf-8")
        parts, lines = importers.harness_parts(f, {"harness": f.name, "parent": "EO1-1190"}, "harness")
    mass = {p.pn: p.mass_kg for p in parts}
    return sum(ln.qty * (mass.get(ln.pn) or 0.0) for ln in lines)


def _kicad_parts_yaml() -> str:
    """The separation-switch board's KiCad BOM CSV as a c2o.mfg.parts/1 file (package cases are YAML only)."""
    import csv
    rows = list(csv.DictReader((TOOLS / "mfg/examples/eosat1/eosat1_switch_board_kicad_bom.csv").open(encoding="utf-8")))
    parts, qty = [], {}
    for r in rows:
        if (r.get("DNP") or "").strip():
            continue
        pn = f"EO1-1140-{r['MPN']}"
        foot = r["Footprint"].split(":")[-1]
        parts.append({"pn": pn, "name": f"{r['Value']} {foot}", "kind": "buy", "rev": "-",
                      "supplier": r["Manufacturer"], "mass": r["Mass"],
                      "lead": {"dist": "pert", "o": "4 wk", "m": "6 wk", "p": "10 wk"}})
        qty[pn] = int(r["Qty"])
    doc = {"schema": "c2o.mfg.parts/1",
           "title": "Separation-switch board EO1-1140, parts from its KiCad BOM (DNP left out)",
           "source": "eosat1_switch_board_kicad_bom.csv of the mfg examples (KiCad 9 sch export bom), written as a "
                     "parts file because a worked-example package holds YAML cases only; parts [ASSUMPTION]",
           "parts": parts}
    return yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=110), qty


def mfg_cases(th):
    """A-1 and C-2: the BOM, parts, as-built and hand-over on the iodine baseline, built on the thread's own
    harness step and with every named file in the package. No revised V1/D2 source exists for these files yet
    (D2 X-06 cost lines and V1 are not revised); the iodine values come from EOSAT1_IODINE_BASELINE 1 and 3.3."""
    bom = ex("mfg", "eosat1_bom_pfm.yaml")
    ab = ex("mfg", "eosat1_asbuilt_pfm.yaml")
    ho = ex("mfg", "eosat1_handover_pfm.yaml")
    for c in (bom, ab, ho):
        c.pop("expect", None)
    iodine = cfg("subsystems/prop.yaml")["propellant_mass_kg"]
    dry_limit = round(12.00 - iodine, 3)
    harness, h_mass, hc = mfg_harness_from_thread(th)
    sw_parts, sw_qty = _kicad_parts_yaml()
    # parts file: the iodine unit, the 1.10 kg unallocated line, the structure less the thread's harness
    parts = yaml.safe_load((TOOLS / "mfg/examples/eosat1/eosat1_parts.yaml").read_text(encoding="utf-8"))
    struct_node = next(n["mass_kg"] for n in cfg("subsystems/tcs.yaml")["network"]["nodes"] if n["name"] == "structure")
    h_mass = _harness_bom_mass(th, harness)
    for pt in parts["parts"]:
        if pt.get("pn") == "EO1-1700":
            pt["source"] = ("D2 X-06 'propulsion' cost line (written for the former 1U monopropellant module; the cost "
                            "basis is not yet revised for the iodine unit, action A-33)")
        elif pt.get("pn") == "EO1-1710-001":
            pt.update(name="Iodine gridded-ion thruster unit (NPT30-I2 class), dry, with PPU and two neutralisers",
                      kind="buy", mass="0.82 kg", supplier="[ASSUMPTION] NPT30-I2-1U class unit",
                      source="EOSAT1_IODINE_BASELINE 1, 3.3: 1.20 kg wet less 0.378 kg solid iodine; the maker "
                             "delivers the unit loaded, the dry BOM books the unit dry")
        elif pt.get("pn") == "EO1-1990":
            pt.update(mass="1.10 kg", source="[EXTENSION D2 X-01] 12.0 kg dry mass less the tcs.yaml nodes and the "
                                             "0.82 kg iodine unit; 0.77 kg before the iodine unit saved 0.33 kg "
                                             "(EOSAT1_IODINE_BASELINE 3.3)")
        elif pt.get("pn") == "EO1-1110-001":
            pt["mass"] = f"{1000 * (struct_node - h_mass):.4f} gram"
            pt["source"] = (f"tcs.yaml structure node {struct_node} kg less the harness of the harness-pfm step "
                            f"({h_mass:.4f} kg in this BOM)")
        elif pt.get("pn") == "EO1-1190":
            pt["source"] = "D2 X-06 'harness' cost line; wire list eosat1_harness_wirelist.yaml from the harness-pfm step"
    bom["allocation"]["source"] = (f"CDS Rev 14.1 Table 1 6U typical maximum (D2 X-02, SR-MASS-001); dry BOM; the "
                                   f"thruster unit arrives loaded with {iodine} kg of solid iodine, booked outside "
                                   f"the dry BOM")
    bom["title"] = "EOSAT-1 protoflight model, design baseline at CDR, iodine thruster"
    for imp in bom["imports"]:
        if "kicad_csv" in imp:
            imp.pop("kicad_csv")
            imp["parts"] = "eosat1_switch_board_parts.yaml"
            imp["qty"] = sw_qty
            imp.pop("lead", None)
            imp.pop("prefix", None)
            imp["source"] = "separation-switch board parts from its KiCad BOM (eosat1_switch_board_parts.yaml)"
        elif "harness" in imp:
            imp["harness"] = "eosat1_harness_wirelist.yaml"
    # the structure line is the tcs.yaml structure node less what this BOM books separately inside it (the
    # harness of the harness-pfm step and the separation-switch board), so the as-designed dry mass stays 12.0 kg
    import tempfile
    from c2o_mfg.bom import load_bom
    st = next(pt for pt in parts["parts"] if pt.get("pn") == "EO1-1110-001")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        for _ in range(2):
            (td / "eosat1_bom_pfm.yaml").write_text(yaml.safe_dump(bom, sort_keys=False), encoding="utf-8")
            (td / "eosat1_parts.yaml").write_text(yaml.safe_dump(parts, sort_keys=False), encoding="utf-8")
            (td / "eosat1_switch_board_parts.yaml").write_text(sw_parts, encoding="utf-8")
            (td / "eosat1_harness_wirelist.yaml").write_text(yaml.safe_dump(harness, sort_keys=False), encoding="utf-8")
            total = load_bom(td / "eosat1_bom_pfm.yaml").mass_flat()
            cur = float(str(st["mass"]).split()[0]) / 1000
            st["mass"] = f"{1000 * (cur - (total - 12.0)):.4f} gram"
    st["source"] = (f"tcs.yaml structure node {struct_node} kg less the harness of the harness-pfm step and the "
                    f"separation-switch board, which this BOM books separately")
    parts_text = yaml.safe_dump(parts, sort_keys=False, allow_unicode=True, width=110)
    # as-built: the unit's weighed dry mass scaled to the iodine unit; harness counts of the thread's harness
    for it in ab["items"]:
        if it.get("pn") == "EO1-1710-001":
            it["mass"] = "0.829 kg"
        elif it.get("pn") == "EO1-1190-MDM9":
            it["qty"] = hc["by_pn"].get("EO1-1190-MDM9", 0) - 1        # one replaced by the A variant (NCR-PFM-007)
        elif it.get("pn") == "EO1-1190-CT24":
            it["qty"] = hc["contacts"]
    for n in ab.get("ncrs") or []:
        if n["id"] == "NCR-PFM-007":
            n["title"] = "P-BAT.J1 harness plug differs from the drawing"
    for r in ab.get("rfws") or []:
        if r["id"] == "RFW-PFM-002":
            r["title"] = "Accept EO1-1190-MDM9A at P-BAT.J1"
    ab["source"] = ab["source"].rstrip() + (" Thread changes: the iodine unit's weighed mass (0.829 kg) and the harness "
                                            "quantities of the harness-pfm step.")
    ab["measured"]["method"] = ("three-cell weighing platform (V2 A12 set-up), RBF pin fitted; dry mass = scale reading "
                                f"less the {iodine} kg iodine load recorded in the thruster unit's log sheet")
    for ev in ho["evidence"]:
        if ev.get("requirement") == "SR-MASS-001":
            ev["limit"] = {"max": f"{dry_limit} kg"}
            ev["document"] = (f"PFM weighing 2026-04-08; dry mass against the 12.00 kg allocation less the {iodine} kg "
                              f"iodine load ({dry_limit} kg)")
    trav = (TOOLS / "mfg/examples/eosat1/eosat1_traveller_harness.yaml").read_text(encoding="utf-8")
    trav = (trav.replace("Cut and strip 84 wires", f"Cut and strip {hc['wires']} wires")
                .replace("Crimp 168 contacts", f"Crimp {hc['contacts']} contacts")
                .replace("Insert contacts in 20 connectors", f"Insert contacts in {hc['connectors']} connectors"))
    th.step(
        "mfg-asbuilt", "mfg", phase="D", stage="manufacture",
        title={"en": "Manufacturing: bill of materials, as-built record, hand-over evidence",
               "fr": "Fabrication : nomenclature, dossier tel que construit, preuves de remise"},
        cases=[{"name": "eosat1_bom_pfm.yaml", "template": bom, "seeds": []},
               {"name": "eosat1_asbuilt_pfm.yaml", "template": ab, "seeds": []},
               {"name": "eosat1_handover_pfm.yaml", "template": ho, "seeds": [
                    Seed(into="evidence[0].limit.max", source="eosat1",
                         output="12.00 kg allocation less subsystems/prop.yaml propellant_mass_kg", value=f"{dry_limit} kg")]},
               {"name": "eosat1_parts.yaml", "text": parts_text, "sibling": True},
               {"name": "eosat1_switch_board_parts.yaml", "text": sw_parts, "sibling": True},
               {"name": "eosat1_harness_wirelist.yaml", "sibling": True,
                "text": yaml.safe_dump(harness, sort_keys=False, allow_unicode=True, width=110)},
               {"name": "eosat1_traveller_harness.yaml", "text": trav, "sibling": True},
               sib("mfg", "eosat1_traveller_switch_board.yaml")],
        outside=[{"step": "se-mass-budget", "output": "mass allocation 12.00 kg (same source: CDS Rev 14.1)",
                  "into": "eosat1_bom_pfm.yaml: allocation.mass"},
                 {"step": "harness-pfm", "output": f"wiring list ({hc['wires']} wires) and {hc['connectors']} connectors",
                  "into": "eosat1_harness_wirelist.yaml"},
                 {"source": "eosat1", "output": "EOSAT1_IODINE_BASELINE 1, 3.3: iodine unit 0.82 kg dry, 0.378 kg "
                                                "iodine, unallocated 1.10 kg", "into": "eosat1_parts.yaml"},
                 {"source": "author", "output": "serial numbers, lots, measured masses, NCRs: teaching data [ASSUMPTION]",
                  "into": "eosat1_asbuilt_pfm.yaml"}],
        notes={"en": "No revised V1 or D2 source exists yet for the BOM, parts list and hand-over of the iodine "
                     "spacecraft, so the thread's own files carry the iodine values of EOSAT1_IODINE_BASELINE (unit "
                     "0.82 kg dry, 1.10 kg unallocated, 0.378 kg iodine loaded by the maker, dry limit "
                     f"{dry_limit} kg). The harness in the BOM is the wire list of the harness-pfm step; the "
                     "separation-switch board's KiCad CSV is written as a YAML parts file. The cost basis of the "
                     "propulsion lines is still the former module's (action A-33).",
               "fr": "Aucune source révisée de V1 ou de D2 n'existe encore pour la nomenclature, la liste de pièces et "
                     "la remise du satellite à iode ; les fichiers propres au fil portent donc les valeurs iode "
                     "d'EOSAT1_IODINE_BASELINE (unité de 0,82 kg à sec, 1,10 kg non alloués, 0,378 kg d'iode chargés "
                     f"par le fabricant, limite à sec de {dry_limit} kg). Le harnais de la nomenclature est la liste "
                     "de fils de l'étape harness-pfm ; le CSV KiCad de la carte des interrupteurs de séparation est "
                     "écrit comme fichier de pièces YAML. La base de coût des lignes de propulsion reste celle de "
                     "l'ancien module (action A-33)."})


# ---------------------------------------------------------------------- test
def fsw_sil_cases(th):
    sil = ex("fsw_sil", "sil_com001_eps_checkout.yaml")
    bud = ex("fsw_sil", "budget_eps_hk.yaml")
    comp = ex("fsw_sil", "compat_eosat1_pus.yaml")
    for c in (sil, bud, comp):
        c.pop("expect", None)
    th.step(
        "fsw-sil-tests", "fsw_sil", phase="D", stage="test",
        title={"en": "Software in the loop: EPS checkout card against the simulated spacecraft",
               "fr": "Logiciel dans la boucle : fiche de recette EPS face au satellite simulé"},
        cases=[{"name": "compat_eosat1_pus.yaml", "template": comp, "seeds": []},
               {"name": "budget_eps_hk.yaml", "template": bud, "seeds": []},
               {"name": "sil_com001_eps_checkout.yaml", "template": sil, "seeds": []},
               sib("fsw_sil", "obsw_eps.yaml")],
        outside=[{"step": "fsw-kit-checks", "output": "PUS service coverage and TM/TC dictionary (same catalogues)",
                  "into": "compat_eosat1_pus.yaml"},
                 BY_REF("procedures/commissioning/eps_checkout.md (COM-001), telemetry and command catalogues")],
        notes={"en": "Run in the tools-host sandbox with the exceptions fsw_sil declares ([tool.c2o_web] in its "
                     "pyproject.toml): loopback sockets only, the simulator and the external OBSW as declared child "
                     "modules, sim/packages read only.",
               "fr": "Exécuté dans le bac à sable du serveur d'outils avec les exceptions que fsw_sil déclare "
                     "([tool.c2o_web] dans son pyproject.toml) : sockets de bouclage seulement, le simulateur et "
                     "l'OBSW externe comme modules enfants déclarés, sim/packages en lecture seule."})


def testlevels_cases(th):
    rnd = ex("testlevels", "eosat1_random_protoflight.yaml")
    sine = ex("testlevels", "eosat1_sine_protoflight.yaml")
    shock = ex("testlevels", "eosat1_shock.yaml")
    tvac = ex("testlevels", "eosat1_tvac_protoflight.yaml")
    for c in (rnd, sine, shock, tvac):
        c.pop("expect", None)
    tvac["title"] = "EOSAT-1 protoflight TVAC with the predicted ranges from the thermal cases"
    tvac["units"] += [
        {"name": "imager", "predicted": ["0 degC", "0 degC"], "limits": ["-20 degC", "40 degC"]},
        {"name": "iodine thruster module", "predicted": ["0 degC", "0 degC"], "limits": ["-40 degC", "50 degC"]}]

    def t(i, lohi, node, case):
        return Seed(into=f"units[{i}].predicted[{lohi}]", step="thermnet-cases", case=case,
                    output=f"{node}.{'max_c' if lohi else 'min_c'}", digits=3, unit="degC", quantity=True)
    cold, hot, arc = "eosat1_cold_load_shed.yaml", "eosat1_hot_imaging.yaml", "eosat1_hot_arc_campaign.yaml"
    th.step(
        "testlevels-environment", "testlevels", phase="D", stage="test",
        title={"en": "Test levels: random, sine, shock and thermal vacuum with margins",
               "fr": "Niveaux d'essai : aléatoire, sinus, choc et vide thermique avec leurs marges"},
        cases=[{"name": "eosat1_random_protoflight.yaml", "template": rnd, "seeds": [
                    Seed(into="responses[0].fn_hz", step="struct-loads", case="eosat1_modal_x.yaml",
                         output="modes[0].f_hz", digits=4, unit="Hz")]},
               {"name": "eosat1_sine_protoflight.yaml", "template": sine, "seeds": []},
               {"name": "eosat1_shock.yaml", "template": shock, "seeds": []},
               {"name": "eosat1_tvac_protoflight.yaml", "template": tvac, "seeds": [
                    t(0, 0, "battery", cold), t(0, 1, "battery", hot), t(1, 0, "obc", cold), t(1, 1, "obc", hot),
                    t(2, 0, "payload", cold), t(2, 1, "payload", hot), t(3, 0, "prop", cold), t(3, 1, "prop", arc),
                    Seed(into="units[2].limits[0]", step="spacecdf-study", output="payload_temp_min_c", unit="degC",
                         quantity=True),
                    Seed(into="units[2].limits[1]", step="spacecdf-study", output="payload_temp_max_c", unit="degC",
                         quantity=True),
                    Seed(into="units[3].limits", source="standard",
                         output="NPT30-I2 brochure: operating temperature -40 to +50 degC", value=["-40 degC", "50 degC"]),
               ]},
               sib("testlevels", "spx_rpug_v11_environment.yaml")],
        outside=[{"source": "standard", "output": "SpaceX RPUG v11 environment; GSFC-STD-7000B (GEVS) protoflight factors",
                  "into": "environment, standard"}])


def ait_kit_cases(th):
    proc = ex("ait_kit", "ait_eps_001_procedure.yaml")
    rep = ex("ait_kit", "ait_eps_001b_report.yaml")
    ncr = ex("ait_kit", "ncr_log_tvac.yaml")
    th.step(
        "ait-kit-eps", "ait_kit", phase="D", stage="test",
        title={"en": "AIT: EPS functional test procedure, report and non-conformances",
               "fr": "AIT : procédure d'essai fonctionnel EPS, rapport et non-conformités"},
        cases=[{"name": "ait_eps_001_procedure.yaml", "template": proc, "seeds": []},
               {"name": "ait_eps_001b_report.yaml", "template": rep, "seeds": []},
               {"name": "ncr_log_tvac.yaml", "template": ncr, "seeds": []},
               sib("ait_kit", "ait_eps_001b_bench.yaml"), sib("ait_kit", "ait_eps_001b_asrun.yaml")],
        outside=[BY_REF("procedures/commissioning/eps_checkout.md (card COM-001), mcs/limits.yaml, TM/TC catalogues"),
                 {"step": "fsw-sil-tests", "output": "the same card run in software first (SIL-COM-001)",
                  "into": "ait_eps_001_procedure.yaml: card"},
                 {"step": "testlevels-environment", "output": "TVAC plateaus and cycles (no ait_kit procedure type reads them yet)",
                  "into": "ncr_log_tvac.yaml: context only"}])


def se_vcd(th):
    from c2o_se_trace import seeders
    ait_dir = th.run_dir("ait-kit-eps", "ait_eps_001b_report.yaml") / "out"
    ait_file = next(ait_dir.glob("*_vcd_evidence.yaml"))
    ait_doc = yaml.safe_load(ait_file.read_text())
    ev_ait, rows = seeders.evidence_from_ait_kit(ait_doc, requirement_map={"R-EPS-BUS": "IR-EPS-001"},
                                                 configuration_tag="eosat1-AR")
    ev_ait["evidence"] = [e for e in ev_ait["evidence"] if e["requirement"].startswith(("IR-", "SR-", "MR-"))]
    mfg_file = th.run_dir("mfg-asbuilt", "eosat1_handover_pfm.yaml") / "out" / "se_trace_evidence.yaml"
    ev_mfg = yaml.safe_load(mfg_file.read_text())
    vcd = yaml.safe_load((TOOLS / "se_trace/examples/eosat1/vcd/eosat1_vcd_ar_sample.yaml").read_text())
    vcd["title"] = "EOSAT-1 verification control document at the acceptance review, with tool evidence"
    results = {e["requirement"]: e for d in (ev_ait, ev_mfg) for e in d["evidence"]}
    seeded = []
    for ln in vcd["lines"]:
        e = results.get(ln["id"])
        if e:
            ln["evidence"] = e["id"]
            ln["status"] = "closed" if e["result"] == "pass" else "open-ncr"
            src = "ait-kit-eps" if e in ev_ait["evidence"] else "mfg-asbuilt"
            seeded.append({"step": src, "output": f"evidence {e['id']} ({e['result']})", "value": ln["status"],
                           "into": f"lines[id={ln['id']}].status"})
    # B-1: SR-EOL-001 is judged on the dvbud disposal check (the forecast case S5-DR-12 uses), not on the
    # configuration's 4.2-year solar-minimum figure
    dchk = [c for c in th.checks("dvbud-budget", "eosat1_disposal.yaml")]
    if dchk:
        ok = all(c.get("passed") for c in dchk)
        for ln in vcd["lines"]:
            if ln["id"] == "SR-EOL-001":
                ln["status"] = "closed" if ok else "open-ncr"
                ln["evidence"] = "dvbud disposal: " + "; ".join(str(c.get("detail") or c.get("name")) for c in dchk)
                seeded.append({"step": "dvbud-budget", "output": "disposal lifetime check (cycle-25/26 forecast, weak)",
                               "value": ln["status"], "into": "lines[id=SR-EOL-001].status"})
    vcd["seeded_from"] = [{"tool": s["step"], "output": s["output"], "value": s["value"], "into": s["into"]}
                          for s in seeded]
    vcd["context"] = {"phase": "D", "element": "1000 Space segment", "baseline": "ABL-1"}
    th.step(
        "se-vcd", "se_trace", phase="D", stage="requirements",
        title={"en": "Verification control document with the test and build evidence",
               "fr": "Dossier de contrôle de la vérification avec les preuves d'essai et de fabrication"},
        cases=[{"name": "eosat1_vcd_ar.yaml", "text": _seed.dump_case(vcd)},
               {"name": "eosat1_evidence_ait.yaml", "text": yaml.safe_dump(ev_ait, sort_keys=False, allow_unicode=True),
                "sibling": True},
               {"name": "eosat1_evidence_mfg.yaml", "text": yaml.safe_dump(ev_mfg, sort_keys=False, allow_unicode=True),
                "sibling": True}],
        outside=seeded + [{"step": "se-requirements", "output": "requirement ids of the system set (VCD lines)",
                           "into": "lines[].id"}])


STEPS = [("pcb-pdm", pcb_cases), ("harness-pfm", harness_cases), ("fpga-seu", fpga_cases),
         ("fsw-kit-checks", fsw_kit_cases), ("mfg-asbuilt", mfg_cases), ("fsw-sil-tests", fsw_sil_cases),
         ("testlevels-environment", testlevels_cases), ("ait-kit-eps", ait_kit_cases), ("se-vcd", se_vcd)]
