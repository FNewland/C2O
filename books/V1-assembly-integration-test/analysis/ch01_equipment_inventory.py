#!/usr/bin/env python3
"""V1 Chapter 1 -- the EOSAT-1 equipment list as an AIT inventory.

    python3 books/V1-assembly-integration-test/analysis/ch01_equipment_inventory.py

Reads the EOSAT-1 subsystem files (read-only) and builds the unit inventory of
Table 1.3 with the mass roll-up that Chapter 1 uses as its worked example.

Independent checks
  * mass roll-up by two bookkeeping routes: (a) the thermal-network node masses
    of tcs.yaml plus the battery and propulsion entries it gives as heat
    capacities, (b) the dry mass in prop.yaml / aocs.yaml. Their difference is
    the unallocated mass (iodine baseline 2026-12-04: 10.90 kg vs 12.0 kg; the
    former monopropellant module gave 11.23 kg).
  * wheel-mass check: 4 x the RW-0.03 datasheet mass quoted in aocs.yaml
    against the 0.9 kg AOCS node.
  * power-line count against eps.yaml power_lines.
Dependencies: Python 3.10+, PyYAML.
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"


def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


eps = load("subsystems/eps.yaml")
tcs = load("subsystems/tcs.yaml")["network"]
prop = load("subsystems/prop.yaml")
aocs = load("subsystems/aocs.yaml")
ttc = load("subsystems/ttc.yaml")
pay = load("subsystems/payload.yaml")
sim = load("simulation.yaml")

nodes = {n["name"]: n for n in tcs["nodes"]}

# Masses stated in the configuration (comments in tcs.yaml give the two
# entries that the network stores as heat capacities).
BATTERY_KG = 0.5 + 0.1          # tcs.yaml battery node comment: BPX 0.5 kg + 0.1 kg bracket
PROP_DRY_KG = 0.82              # tcs.yaml mass comment: iodine thruster 0.82 kg dry (prop + thruster nodes)
FORMER_PROP_DRY_KG = 1.15       # former LMP-103S module, tcs.yaml at commit 300f32c (comparison only)
RW_UNIT_KG = 0.185              # aocs.yaml reaction_wheels comment: RW-0.03 class ~185 g

# Inventory rows: unit, supplier/reference document, config source, mass (kg or
# None if not modelled separately), heritage category (V1-X01 / EXTENSIONS_ch01),
# first integration stage (Chapter 4 integration tree).
rows = [
    ("Primary structure, rails, decks, brackets, harness", "commercial 6U frame [ASSUMPTION]", "tcs.yaml structure",
     nodes["structure"]["mass_kg"], "B", "S0 structure and harness"),
    ("Body panels (6 faces, cells on 5)", "project build on commercial cells", "eps.yaml solar_panels; tcs.yaml panel_*",
     sum(nodes[k]["mass_kg"] for k in ("panel_px", "panel_mx", "panel_py", "panel_my", "panel_pz", "panel_mz")),
     "B", "S4 closure"),
    ("Solar wings, 2 x double-deployable, with HDRM", "EnduroSat 6U Deployable Solar Array", "eps.yaml wing_*; tcs.yaml wing_*",
     nodes["wing_py"]["mass_kg"] + nodes["wing_my"]["mass_kg"], "B", "S4 closure"),
    ("Battery pack, 100 Wh 8S1P, with bracket", "GomSpace NanoPower BPX DS 1076870", "eps.yaml battery; tcs.yaml battery",
     BATTERY_KG, "B", "S1 power core"),
    ("OBC pair, PDU/EPS electronics", "project software on commercial boards", "obdh.yaml; eps.yaml obc_power_w; tcs.yaml obc",
     nodes["obc"]["mass_kg"], "C", "S1 power core"),
    ("S-band transceiver pair and two patch antennas", "EnduroSat S-band transceiver", "ttc.yaml; eps.yaml transponder_*; tcs.yaml ttc",
     nodes["ttc"]["mass_kg"], "B", "S2 avionics and RF"),
    ("UHF beacon and tape-spring dipole", "commercial UHF beacon [ASSUMPTION]", "ttc.yaml beacon; geometry.yaml uhf_dipole",
     None, "B", "S2 avionics and RF"),
    ("Imager (TriScape100 envelope, custom optics)", "Simera Sense TriScape100 datasheet (power, mass, envelope)", "payload.yaml; eps.yaml payload_*; tcs.yaml payload",
     nodes["payload"]["mass_kg"], "C", "S3 payload"),
    ("Focal-plane cooler", "miniature cooler class", "payload.yaml fpa_cooler_*; tcs.yaml fpa",
     None, "C", "S3 payload"),
    ("AOCS suite: 4 wheels, 3 rods, 2 star trackers, gyros, magnetometer, 6 Sun sensors, GPS", "RW-0.03 class wheels; NCTR-M016 class rods", "aocs.yaml; tcs.yaml aocs",
     nodes["aocs"]["mass_kg"], "B", "S2 avionics and RF"),
    ("Iodine gridded-ion thruster (dry)", "ThrustMe NPT30-I2-1U class", "prop.yaml; tcs.yaml prop, thruster",
     PROP_DRY_KG, "B", "S3 payload and propulsion"),
]


def main():
    print("V1 Ch.1 equipment inventory")
    m_rows = sum(r[3] for r in rows if r[3] is not None)
    node_sum = sum(n["mass_kg"] for n in tcs["nodes"] if "mass_kg" in n)
    route_a = node_sum + BATTERY_KG + PROP_DRY_KG
    dry_prop = prop["sc_dry_mass_kg"]
    dry_aocs = aocs["mass_properties"]["mass_kg"]
    mp = prop["propellant_mass_kg"]
    wet = dry_prop + mp
    unalloc = dry_prop - route_a
    print(f"rows listed                         {len(rows)}")
    print(f"node masses (mass_kg entries)       {node_sum:.2f} kg")
    print(f"route A: nodes + battery + prop dry {route_a:.2f} kg   (inventory sum {m_rows:.2f})")
    assert abs(route_a - m_rows) < 1e-9
    print(f"route B: prop.yaml dry              {dry_prop:.2f} kg   (aocs.yaml {dry_aocs:.2f})")
    print(f"unallocated dry mass                {unalloc:.2f} kg  = {unalloc/dry_prop*100:.1f} % of dry")
    print(f"  former module {FORMER_PROP_DRY_KG} kg -> route A {route_a-PROP_DRY_KG+FORMER_PROP_DRY_KG:.2f} kg,"
          f" unallocated {dry_prop-route_a+PROP_DRY_KG-FORMER_PROP_DRY_KG:.2f} kg (difference {FORMER_PROP_DRY_KG-PROP_DRY_KG:.2f} kg)")
    print(f"wet mass                            {wet:.3f} kg; over CDS 6U 12.00 kg by {wet-12.0:.3f} kg"
          f" ({(wet-12.0)/12.0*100:.1f} %)")
    # largest contributors
    big = sorted([r for r in rows if r[3]], key=lambda r: -r[3])
    for r in big:
        print(f"   {r[3]:5.2f} kg  {r[3]/dry_prop*100:5.1f} %  {r[0]}")
    # wheel check
    wheels = aocs["reaction_wheels"]["count"] * RW_UNIT_KG
    left = nodes["aocs"]["mass_kg"] - wheels
    print(f"wheels 4 x {RW_UNIT_KG} kg = {wheels:.2f} kg; AOCS node {nodes['aocs']['mass_kg']} kg leaves {left:.2f} kg"
          f" for rods, trackers, gyros, magnetometer, Sun sensors, GPS")
    # power lines
    lines = eps["power_lines"]
    on = [k for k, v in lines.items() if v]
    print(f"power lines {len(lines)}; on at power-up {len(on)} ({', '.join(on)})")
    # unit powers
    print(f"unit powers: OBC/PDU {eps['obc_power_w']} W; RX {eps['transponder_rx_power_w']} W; TX "
          f"{eps['transponder_power_w']}/{eps['transponder_hi_power_w']} W; payload {eps['payload_standby_power_w']}/"
          f"{eps['payload_power_w']} W; cooler {eps['fpa_cooler_power_w']} W; beacon {ttc['beacon']['dc_power_w']} W")
    cells = sum(v for k, v in eps["solar_panels"].items() if k.endswith("_area_m2"))
    print(f"total cell area {cells:.3f} m2 (body {cells-0.24:.3f} + wings 0.240)")
    print(f"separation timer {sim['phases']['separation_timer_s']:.0f} s = {sim['phases']['separation_timer_s']/60:.0f} min")
    # heritage tally
    cat = {}
    for r in rows:
        cat[r[4]] = cat.get(r[4], 0) + 1
    print("heritage categories:", cat)
    mB = sum(r[3] for r in rows if r[3] and r[4] == "B")
    mC = sum(r[3] for r in rows if r[3] and r[4] == "C")
    print(f"modelled mass in category B {mB:.2f} kg ({mB/route_a*100:.0f} %), C {mC:.2f} kg ({mC/route_a*100:.0f} %)")
    # Problem 1.6: CG uncertainty along Z from the unallocated mass anywhere along the bus
    half_z = 0.366 / 2
    print(f"P1.6 CG shift up to +/-{unalloc*half_z/wet*1000:.1f} mm along Z ({unalloc*half_z/wet/0.070*100:.0f} % of +/-70 mm)")
    # Problem 1.7: second transponder ~0.25 kg
    print(f"P1.7 second transponder 0.25 kg = {0.25/unalloc*100:.0f} % of gap; remaining {unalloc-0.25:.2f} kg"
          f" ({(unalloc-0.25)/unalloc*100:.0f} %)")
    return dict(route_a=route_a, unalloc=unalloc, wet=wet)


if __name__ == "__main__":
    main()
