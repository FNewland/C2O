#!/usr/bin/env python3
"""D2 Chapter 5 — interface management: the numbers behind worked examples 5A, 5B, 5C
and the EOSAT-1 interface set (N2 with interface identifiers).

Reads sim/configs/eosat1 (read-only) and books/O1-.../numbers.json; prints every value the
chapter quotes, each with an independent check, and writes ch05_results.json.

  5A  EPS-payload ICD: bus range, load-shed ladder in SoC terms, rail currents, converter
      input current envelope, imager line-rate drift after the altitude change
  5B  space-ground ICD: link margin at 5 deg (HIGH rung, worst station) by a hand-coded
      budget, checked against sim/tools/link_budget_ladder.py (26.0 dB); image dump time
  5C  launch ICD mass line: 12.378 kg vs CDS 12.00 kg
  N2  EOSAT-1 interface register: counts by type and by pair
  MCO unit factor lbf.s -> N.s

Usage: python3 ch05_interfaces.py     (stdlib + PyYAML)
"""
import json
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import math
import pathlib

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CFG = ROOT / "sim" / "configs" / "eosat1"
O1N = ROOT / "books" / "O1-spacecraft-mission-operations" / "numbers.json"
MU = 398600.4418      # km3/s2
RE = 6378.137         # km
K_DB = -228.6         # dBW/(K Hz)
LBF = 4.4482216152605  # N per lbf (exact definition 0.45359237 kg x 9.80665 m/s2)


def load(p):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


eps = load(CFG / "subsystems" / "eps.yaml")
ttc = load(CFG / "subsystems" / "ttc.yaml")
pay = load(CFG / "subsystems" / "payload.yaml")
prop = load(CFG / "subsystems" / "prop.yaml")
sim = load(CFG / "simulation.yaml")
mission = load(CFG / "mission.yaml")
gs = load(CFG / "planning" / "ground_stations.yaml")["ground_stations"]
o1 = json.load(open(O1N, encoding="utf-8"))
out = {}


def hdr(t):
    print("\n" + "=" * 76 + "\n" + t + "\n" + "=" * 76)


# ----------------------------------------------------------------- 5A EPS-payload
hdr("5A  EPS-payload ICD")
b = eps["battery"]
v0, v100 = b["soc_0_v"], b["soc_100_v"]
slope = (v100 - v0) / 100.0                       # V per % SoC (linear OCV)
print(f"  bus range {v0:.1f}-{v100:.1f} V; OCV slope {slope:.3f} V/%; nominal {b['voltage_nom']} V")
assert abs((v0 + v100) / 2 - b["voltage_nom"]) < 1e-9   # check: midpoint = nominal
prot = sim["eps"]["bus_protection"]
ladder = {}
for k in ("uv_v", "eps_safe_v", "aocs_safe_v", "cascade_v"):
    soc = (prot[k] - v0) / slope
    ladder[k] = (prot[k], soc)
    print(f"  {k:12s} {prot[k]:.1f} V -> SoC {soc:.1f} %")
# load-shed levels by line (from O1 number log; simulation.yaml load_shed block)
row = [r for r in o1["rows"] if r["name"].startswith("On-board load-shed levels")][0]
shed = {}
for part in row["value"].split(","):
    name, v = part.strip().rsplit(" ", 1)
    shed[name] = (float(v), (float(v) - v0) / slope)
for k, (v, s) in shed.items():
    print(f"  shed {k:12s} {v:.1f} V -> SoC {s:.1f} %")
order = sim["eps"]["load_shed"]["order"]
assert list(shed) == order, "shed order mismatch between O1 log and simulation.yaml"
# rail currents on the 5.0 V rail
rail = 5.0
p_img, p_sb = eps["payload_power_w"], eps["payload_standby_power_w"]
i_img, i_sb = p_img / rail, p_sb / rail
print(f"  imager 5.0 V rail: imaging {p_img} W = {i_img:.2f} A; standby {p_sb} W = {i_sb:.2f} A")
# converter input current envelope [ASSUMPTION: point-of-load converter efficiency 0.85]
eta = 0.85
iin_max = p_img / eta / v0
iin_min = p_img / eta / v100
print(f"  bus-side input current (eta {eta}): {iin_min*1000:.0f}-{iin_max*1000:.0f} mA "
      f"(33.6 V .. 24.0 V)")
# check: ratio of currents equals ratio of voltages
assert abs(iin_max / iin_min - v100 / v0) < 1e-12
cool = eps["fpa_cooler_power_w"]
print(f"  FPA cooler line {cool} W; payload+cooler imaging {p_img+cool} W")
# readout / line rate: config sized at 450 km, check at 513 km
h = mission["orbit"]["altitude_km"]
f_mm = pay["focal_length_mm"]; pitch = pay["pixel_pitch_um"]; npx = pay["pixels_across_track"]


def geom(h_km):
    r = RE + h_km
    v_orb = math.sqrt(MU / r)               # km/s
    v_g = v_orb * RE / r                    # km/s ground-track speed
    gsd = h_km * 1e3 * pitch * 1e-6 / (f_mm * 1e-3)   # m
    swath = 2 * h_km * (npx * pitch * 1e-3 / 2) / f_mm  # km (tan half-FOV x 2h)
    line = v_g * 1e3 / gsd
    return v_g, gsd, swath, line


for hh in (450.0, h):
    vg, gsd, sw, lr = geom(hh)
    print(f"  at {hh:.0f} km: v_ground {vg:.3f} km/s, GSD {gsd:.1f} m, swath {sw:.1f} km, "
          f"velocity-matched line rate {lr:.1f} Hz")
vg513, gsd513, sw513, lr513 = geom(h)
vg450, gsd450, sw450, lr450 = geom(450.0)
dr_cfg = npx * 4 * pay["bits_per_pixel"] * pay["line_rate_hz"] / 1e6
dr_513 = npx * 4 * pay["bits_per_pixel"] * lr513 / 1e6
print(f"  configured line rate {pay['line_rate_hz']} Hz -> {dr_cfg:.1f} Mbit/s; at 513 km matched"
      f" {lr513:.1f} Hz -> {dr_513:.1f} Mbit/s; over-sampling {pay['line_rate_hz']/lr513:.3f}")
along = vg513 * 1e3 / pay["line_rate_hz"]
print(f"  along-track sample at 513 km with 244 Hz: {along:.1f} m (across-track {gsd513:.1f} m);"
      f" over-sampling {100*(pay['line_rate_hz']/lr513-1):.1f} %")
frame_bits = npx * 4 * pay["bits_per_pixel"] * 2048     # 2048 commanded lines (payload.yaml)
frame_MB = frame_bits / 8 / 1e6
print(f"  physical raw frame 8192 px x 4 bands x 12 bit x 2048 lines = {frame_MB:.1f} MB vs "
      f"image_size_mb {pay['image_size_mb']} (ratio {frame_MB/(pay['image_size_mb']*1.048576):.0f})")
out["5A"] = dict(frame_MB=frame_MB, bus=[v0, v100], slope=slope, ladder=ladder, shed=shed, i_img=i_img, i_sb=i_sb,
                 iin=[iin_min, iin_max], eta=eta, gsd=[gsd450, gsd513], swath=[sw450, sw513],
                 line=[lr450, lr513], dr_cfg=dr_cfg, dr_513=dr_513, vg=[vg450, vg513])

# ----------------------------------------------------------------- 5B space-ground
hdr("5B  Space-ground ICD: HIGH rung at 5 deg, worst station")


def slant(el_deg, h_km):
    e = math.radians(el_deg); r = RE + h_km
    return RE * (math.sqrt((r / RE) ** 2 - math.cos(e) ** 2) - math.sin(e))


tiers = {t["name"]: t for t in ttc["tm_rate_tiers"]}


def margin(tier, el, gt, h_km=h):
    d = slant(el, h_km)
    fspl = 20 * math.log10(d) + 20 * math.log10(ttc["dl_freq_mhz"]) + 32.45
    atm = ttc["atmospheric_loss_db"] * math.sin(math.radians(30)) / math.sin(math.radians(el)) \
        if el < 30 else ttc["atmospheric_loss_db"]
    derate = ttc["gt_derate_below_10deg_db"] if el < 10 else (
        ttc["gt_derate_below_30deg_db"] if el < 30 else 0.0)
    eirp = ttc["eirp_dbw"] + ttc["sc_gain_dbi"]
    cn0 = eirp - fspl - atm - ttc["polarization_loss_db"] - ttc["implementation_loss_db"] \
        + gt - derate - K_DB
    ebn0 = cn0 - 10 * math.log10(tier["bps"])
    req = ttc["required_eb_n0_db"] - tier["coding_gain_db"]
    return dict(d=d, fspl=fspl, atm=atm, derate=derate, eirp=eirp, cn0=cn0, ebn0=ebn0,
                req=req, m=ebn0 - req)


gts = {s["name"]: s["g_t_db"] for s in gs}
worst = min(gts, key=gts.get)
lb = margin(tiers["HIGH"], 5.0, gts[worst])
for k, v in lb.items():
    print(f"  {k:7s} {v:9.2f}")
print(f"  worst station {worst} G/T {gts[worst]} dB/K -> margin {lb['m']:.1f} dB "
      f"(sim/tools/link_budget_ladder.py: 26.0 dB)")
row = [r for r in o1["rows"] if r["name"].startswith("Downlink margin, worst case")][0]
assert abs(round(lb["m"], 1) - float(row["value"])) < 0.05, "disagrees with O1 log"
low = margin(tiers["LOW"], 5.0, gts[worst])
print(f"  LOW rung same geometry: {low['m']:.1f} dB; step HIGH->LOW "
      f"{low['m']-lb['m']:.2f} dB (= 10log(128/16) + coding-gain difference "
      f"{10*math.log10(8)+1.5:.2f})")
lb450 = margin(tiers["HIGH"], 5.0, gts[worst], 450.0)
print(f"  same link at the SRR altitude 450 km: range {lb450['d']:.1f} km, margin {lb450['m']:.1f} dB"
      f" (+{lb450['m']-lb['m']:.2f} dB)")
img_bits = pay["image_size_mb"] * 1024 * 1024 * 8      # 4 MiB raw frame
t_dump = img_bits / tiers["HIGH"]["bps"]
print(f"  dump of one {pay['image_size_mb']} MiB image at 128 kbit/s: {t_dump:.1f} s")
gt_range = (min(gts.values()), max(gts.values()))
out["5B"] = dict(lb=lb, worst=worst, low=low["m"], lb450=lb450, t_dump=t_dump, gt_range=gt_range,
                 tc_bps=ttc["tc_uplink_rate_bps"])

# ----------------------------------------------------------------- 5C launch mass
hdr("5C  Launch ICD mass line")
dry, mp = prop["sc_dry_mass_kg"], prop["propellant_mass_kg"]
wet = dry + mp
cds = 12.00
print(f"  wet {wet:.2f} kg vs CDS Rev 14.1 6U typical maximum {cds:.2f} kg: excess {wet-cds:.2f} kg"
      f" ({100*(wet-cds)/cds:.1f} % of the CDS figure)")
dvdm = prop["isp_s"] * 9.80665 / wet
print(f"  d(dV)/d(mp) at {prop['isp_s']:.0f} s, {wet:.3f} kg: {dvdm:.1f} m/s per kg = {dvdm*0.010:.2f} m/s per 10 g")
print(f"  HIGH-rung margin after a 10 dB power reduction: {lb['m']-10:.1f} dB")
out["5C"] = dict(dvdm=dvdm, wet=wet, cds=cds, excess=wet - cds, pct=100 * (wet - cds) / cds)

# ----------------------------------------------------------------- N2 register
hdr("N2  EOSAT-1 interface register (D2 proposal, derived from the configs)")
# (id, from, to, type, parameter, config source)
REG = [
    ("IF-EPS-OBC-01", "EPS", "OBDH", "E", "obc line, non-switchable, 6.0 W", "eps.yaml obc_power_w"),
    ("IF-EPS-TTC-01", "EPS", "TT&C", "E", "ttc_rx 1.5 W always on; ttc_tx 5/11 W; bus 24.0-33.6 V against 11-28 V stated for the reference transceiver (D2-DR-22)", "eps.yaml"),
    ("IF-EPS-PL-01", "EPS", "PL", "E", "5.0 V rail, 5.5 W imaging / 2.4 W standby", "eps.yaml"),
    ("IF-EPS-PL-02", "EPS", "PL", "E", "fpa_cooler line 15.0 W", "eps.yaml, payload.yaml"),
    ("IF-EPS-AOCS-01", "EPS", "AOCS", "E", "aocs_wheels line, 4-15 W by mode", "simulation.yaml, aocs.yaml"),
    ("IF-EPS-TCS-01", "EPS", "TCS", "E", "htr_bat 8 W, htr_obc 4 W", "tcs.yaml, simulation.yaml"),
    ("IF-EPS-PROP-01", "EPS", "PROP", "E", f"prop line: firing {prop['firing_power_w']:.0f} W + reservoir heater {prop['reservoir_heater_w']:.0f} W + PPU {prop['ppu_standby_power_w']:.0f} W; rating 82 W, trip 4.0 A; bus 24.0-33.6 V against 12-28 V stated for the unit (D2-DR-21)", "prop.yaml; simulation.yaml"),
    ("IF-OBC-EPS-01", "OBDH", "EPS", "D", "line switching TCs; HK 0x0100-0x010A", "eps.yaml param_ids"),
    ("IF-OBC-AOCS-01", "OBDH", "AOCS", "D", "mode TCs; HK 0x02xx", "aocs.yaml"),
    ("IF-OBC-TTC-01", "OBDH", "TT&C", "D", "TC frames 4 kbit/s in, TM 1/16/128 kbit/s out", "ttc.yaml"),
    ("IF-OBC-PL-01", "OBDH", "PL", "D", "capture TCs; image store 20 000 MB; HK 0x06xx", "payload.yaml"),
    ("IF-OBC-TCS-01", "OBDH", "TCS", "D", "heater TCs; HK 0x04xx", "tcs.yaml"),
    ("IF-OBC-PROP-01", "OBDH", "PROP", "D", "two-step arm 0xA5C3 within 300 s; HK 0x0Bxx", "prop.yaml"),
    ("IF-AOCS-EPS-01", "AOCS", "EPS", "D", "Sun vector for SADA tracking (0x02B3-B5)", "eps.yaml, aocs"),
    ("IF-AOCS-PL-01", "AOCS", "PL", "D", "FINE_POINT required for capture", "power_budget.py profile"),
    ("IF-AOCS-PROP-01", "AOCS", "PROP", "D", "arm interlock modes 4/5/9, att. error <= 2 deg", "prop.yaml interlocks"),
    ("IF-PROP-AOCS-01", "PROP", "AOCS", "M", f"thrust offset {prop['thrust_offset_mm']:.0f} mm -> {prop['thrust_n']*prop['thrust_offset_mm']*1e3:.1f} uN m torque", "prop.yaml"),
    ("IF-TCS-PL-01", "TCS", "PL", "T", "FPA target -15 C; payload-panel_mz 1.5 W/K", "payload.yaml, tcs.yaml"),
    ("IF-TCS-EPS-01", "TCS", "EPS", "T", "battery-panel_py 0.25 W/K; 0-45 C red limits", "tcs.yaml, limits.yaml"),
    ("IF-TCS-OBC-01", "TCS", "OBDH", "T", "obc-structure 0.6 W/K (assumed, not measured; D2-DR-23)", "tcs.yaml"),
    ("IF-TCS-PROP-01", "TCS", "PROP", "T", f"iodine reservoir {prop['interlocks']['reservoir_min_c']:.0f}-{prop['interlocks']['reservoir_max_c']:.0f} C to arm", "prop.yaml interlocks"),
    ("IF-STR-EPS-01", "STR", "EPS", "M", "wings on +/-Y, 1.07 kg each, hinge 0.05 W/K", "eps.yaml, tcs.yaml"),
    ("IF-STR-PL-01", "STR", "PL", "M", "-Z face aperture, no cells on -Z", "eps.yaml, tcs.yaml"),
    ("IF-STR-PROP-01", "STR", "PROP", "M", "thruster on -X, thrust +X body", "prop.yaml"),
    ("IF-STR-TTC-01", "STR", "TT&C", "R", "S-band patches on +Z and -Z, 3 dBi", "ttc.yaml"),
    ("IF-STR-AOCS-01", "STR", "AOCS", "M", "4-wheel pyramid, inertia 0.18/0.15/0.06 kg m2", "aocs.yaml"),
    ("IF-STR-OBC-01", "STR", "OBDH", "M", "avionics stack mount", "tcs.yaml node"),
    ("IF-STR-TCS-01", "STR", "TCS", "T", "panel-structure conductors 0.04-1.5 W/K", "tcs.yaml"),
    ("IF-PL-OBC-01", "PL", "OBDH", "D", "4 MiB raw frame per capture; readout 96 Mbit/s", "payload.yaml"),
    ("IF-TTC-OBC-01", "TT&C", "OBDH", "D", "decoded TCs; 24 h command-loss switch", "ttc.yaml"),
]
EXT = [
    ("IF-SC-LV-01", "S/C", "Dispenser", "M", f"wet mass {wet:.3f} kg vs 12.00 kg CDS figure", "prop.yaml; CDS"),
    ("IF-SC-LV-02", "S/C", "Dispenser", "M", "envelope 100 x 226 x 366 mm (6U)", "eps.yaml comment; CDS"),
    ("IF-SC-LV-03", "S/C", "Dispenser", "E", "three separation switches and RBF pin (series inhibit chain, V2); quiet period 1800 s configured against 2700 s in CDS 2.4.5: non-compliant, finding owned by V2 and V1", "simulation.yaml; CDS; V2 Ch 10"),
    ("IF-SC-GS-01", "S/C", "Ground", "R", "2025.0 MHz up / 2200.0 MHz down", "ttc.yaml"),
    ("IF-SC-GS-02", "S/C", "Ground", "R", "G/T 18.5-22.0 dB/K, 5 stations, 5 deg mask", "ground_stations.yaml"),
    ("IF-SC-GS-03", "S/C", "Ground", "S", "PUS packets, XTCE database", "xtce/eosat1.xml"),
    ("IF-SC-GS-04", "S/C", "Ground", "R", "UHF beacon 437.5 MHz, 1 kbit/s, 1.0 W", "ttc.yaml beacon"),
]
types = {}
pairs = set()
for r in REG:
    types[r[3]] = types.get(r[3], 0) + 1
    pairs.add(frozenset((r[1], r[2])))
nodes = ["STR", "EPS", "OBDH", "AOCS", "TT&C", "PL", "PROP", "TCS"]
npairs_possible = len(nodes) * (len(nodes) - 1) // 2
print(f"  internal interfaces {len(REG)} over {len(pairs)} of {npairs_possible} possible pairs;"
      f" by type {dict(sorted(types.items()))}; external {len(EXT)}")
assert sum(types.values()) == len(REG)
out["N2"] = dict(REG=REG, EXT=EXT, types=types, npairs=len(pairs), possible=npairs_possible,
                 nodes=nodes)

# ----------------------------------------------------------------- MCO factor
hdr("MCO  lbf.s vs N.s")
print(f"  1 lbf.s = {LBF:.4f} N.s; an impulse reported in lbf.s and read as N.s is "
      f"under-estimated by {LBF:.2f}x ({100*(1-1/LBF):.1f} % of it missing)")
out["MCO"] = dict(factor=LBF, missing_pct=100 * (1 - 1 / LBF))

# ----------------------------------------------------------------- 5D bought-unit supply range
hdr("5D  Supply range of two bus-fed bought units")
# Stated ranges: thruster 12-28 V (ThrustMe NPT30-I2 product sheet, 2021; to be confirmed against the
# current datasheet); S-band transceiver 11-28 V (eps.yaml comment on the reference part; to be
# confirmed against the vendor datasheet). Owner ruling of 15 Dec 2026: taught as findings, no fix.
UNITS_5D = {"prop": (12.0, 28.0, "prop"), "ttc_tx": (11.0, 28.0, "ttc_tx")}
d5d = {}
for name, (umin, umax, shed_key) in UNITS_5D.items():
    v_shed, soc_shed = shed[shed_key]
    soc_top = (umax - v0) / slope
    d5d[name] = dict(unit_min_v=umin, unit_max_v=umax, shed_v=v_shed, soc_shed=soc_shed, soc_top=soc_top,
                     band_pts=soc_top - soc_shed, over_v=v100 - umax, in_range_at_nominal=b["voltage_nom"] <= umax)
    assert umin < v0 and umax < v100           # lower end is inside; upper end is the conflict
    print(f"  {name:7s} unit {umin:.0f}-{umax:.0f} V on bus {v0:.1f}-{v100:.1f} V: line closed above {v_shed:.1f} V "
          f"({soc_shed:.1f} %), in range up to {umax:.1f} V ({soc_top:.1f} %), band {soc_top-soc_shed:.1f} points; "
          f"over-range by up to {v100-umax:.1f} V; nominal {b['voltage_nom']} V in range: {b['voltage_nom'] <= umax}")
out["5D"] = d5d

# ----------------------------------------------------------------- problems
hdr("Problem answers")
pa = {}
pa["P1"] = (15.0 / v0, 15.0 / v100)
print(f"  P1 AOCS FINE_POINT 15 W direct from bus: {pa['P1'][0]:.3f} A at 24.0 V, {pa['P1'][1]:.3f} A at 33.6 V")
bc = ttc["beacon"]
d5 = slant(5.0, h)
fspl_u = 20 * math.log10(d5) + 20 * math.log10(bc["dl_freq_mhz"]) + 32.45
cn0_u = 10 * math.log10(bc["rf_power_w"]) + bc["sc_gain_dbi"] - fspl_u - bc["atmospheric_loss_db"] \
    - bc["polarization_loss_db"] - bc["implementation_loss_db"] + bc["gs_g_t_db"] - K_DB
eb_u = cn0_u - 10 * math.log10(bc["bps"])
m_u = eb_u - (bc["required_eb_n0_db"] - bc["coding_gain_db"])
pa["P3"] = dict(fspl=fspl_u, cn0=cn0_u, ebn0=eb_u, margin=m_u)
print(f"  P3 UHF beacon at 5 deg: FSPL {fspl_u:.2f} dB, C/N0 {cn0_u:.2f} dBHz, Eb/N0 {eb_u:.2f} dB, margin {m_u:.1f} dB")
pa["P4"] = dict(excess=wet - cds, pct=100 * (wet - cds) / cds, alloc_pdr=14.95)
print(f"  P4 excess {wet-cds:.2f} kg ({100*(wet-cds)/cds:.1f} %); allocation for zero margin at PDR 14.95 kg (NUMBERS 1.10)")
pa["P5"] = 1588 / tiers["LOW"]["bps"] * 100
print(f"  P5 real-time HK 1588 bit/s of channel on the LOW rung: {pa['P5']:.1f} % duty")
F, tb, m_wet = prop["thrust_n"], 1200.0, wet      # one 20-min arc at N1
J = F * tb
J_lbf = J / LBF
pa["P6"] = dict(J=J, J_lbf=J_lbf, err=J - J_lbf, dv_true=J / m_wet, dv_read=J_lbf / m_wet)
print(f"  P6 impulse {J:.3f} N s; written in lbf s as {J_lbf:.4f}; read as N s -> error {J-J_lbf:.3f} N s;"
      f" dv true {J/m_wet*1000:.1f} mm/s vs modelled {J_lbf/m_wet*1000:.1f} mm/s")
out["problems"] = pa

with open(HERE / "ch05_results.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, default=str)
print("\nwrote ch05_results.json")
