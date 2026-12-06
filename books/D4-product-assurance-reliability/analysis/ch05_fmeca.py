#!/usr/bin/env python3
"""D4 Chapter 5 -- FMECA of EOSAT-1 (ECSS-Q-ST-30-02C scheme).

Builds the EOSAT-1 FMECA worksheet used in Chapter 5, computes the failure-mode
probability over the 3-year design life, the probability number PN, severity number SN
and criticality number CN = SN x PN (ECSS-Q-ST-30-02C Tables 5-1, 5-2, clause 5.2n),
flags critical items (clause 5.3a: catastrophic, or CN >= 6) and single-point failures,
checks that every detection reference exists in the EOSAT-1 configuration
(fdir.yaml, s12_definitions.yaml, s19_rules.yaml, fault_propagation.yaml, ttc.yaml),
and computes the HSIA and cascade numbers quoted in the text.

    python3 analysis/ch05_fmeca.py           # report
    python3 analysis/ch05_fmeca.py --json    # machine-readable

Standard library + PyYAML. Unit failure rates: C2O planning table (X2), mode
apportionment fractions are [ASSUMPTION]s stated per row.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
CFG = ROOT / "sim" / "configs" / "eosat1"
RATES = yaml.safe_load((ROOT / "design" / "configs" / "reliability_rates.yaml").read_text())
FDIR = yaml.safe_load((CFG / "subsystems" / "fdir.yaml").read_text())
S12 = yaml.safe_load((CFG / "monitoring" / "s12_definitions.yaml").read_text())
S19 = yaml.safe_load((CFG / "monitoring" / "s19_rules.yaml").read_text())
PROPAG = yaml.safe_load((CFG / "fdir" / "fault_propagation.yaml").read_text())
TTC = yaml.safe_load((CFG / "subsystems" / "ttc.yaml").read_text())
EPS = yaml.safe_load((CFG / "subsystems" / "eps.yaml").read_text())
SIM = yaml.safe_load((CFG / "simulation.yaml").read_text())

HOURS_PER_YEAR = 365.25 * 24
T = float(EPS["array_losses"]["design_life_years"]) * HOURS_PER_YEAR   # 26 298 h
FIT = {k: v["fit"] for k, v in RATES["types"].items()}
SHOT = {k: v.get("one_shot", 1.0) for k, v in RATES["types"].items()}
DEFAULT_FIT = RATES["default_fit"]
DORMANT = RATES["dormant_ratio"]

# ECSS-Q-ST-30-02C Table 5-1 (severity number) and Table 5-2 (example probability levels)
SN = {1: 4, 2: 3, 3: 2, 4: 1}
SEV_NAME = {1: "catastrophic", 2: "critical", 3: "major", 4: "minor/negligible"}


def pn_tailored(p: float) -> int:
    """Tailored levels anchored to the X1 unreliability budget 1 - 0.80 = 0.20 (clause 5.2g NOTE 2):
    PN 4 above a tenth of the budget, then decades below."""
    if p > 2e-2:
        return 4
    if p > 2e-3:
        return 3
    if p > 2e-4:
        return 2
    return 1


def pn(p: float) -> int:
    if p > 1e-1:
        return 4
    if p > 1e-3:
        return 3
    if p > 1e-5:
        return 2
    return 1


# ---------------------------------------------------------------------------------------
# Worksheet. prob: ("fit", unit_fit, fraction)  -> P = 1 - exp(-fraction*fit*1e-9*T)
#                  ("shot", p_fail)             -> P = p_fail (one-shot, per event)
#                  ("given", P, basis)          -> P stated directly with its basis
# det: list of references checked against the configs:
#      ("fdir", parameter, threshold) | ("s12", param_id) | ("s19", ea_id)
#      | ("prop", fault_id) | ("ttc", key) | ("tm", "0xNNNN description")  (ground only)
# spf: True if the single failure ends the mission (severity <= 2) with no redundancy.
# ---------------------------------------------------------------------------------------
ROWS = [
    dict(id="EPS-01", item="Battery (8S1P)", mode="One cell shorted", cause="Latent cell defect, dendrite",
         phase="All", end="Pack loses one cell (8S to 7S); FDIR voltage thresholds no longer match SoC",
         sev=3, prob=("fit", FIT["battery"], 0.30),
         det=[("fdir", "eps.bus_voltage", 27.7), ("s12", 0x0105)],
         comp="Protection board; ground re-baselines thresholds (S3 owns the finding)", spf=False),
    dict(id="EPS-02", item="Battery (8S1P)", mode="Cell open circuit", cause="Tab weld or CID open",
         phase="All", end="No energy storage; bus collapses at first eclipse; loss of mission",
         sev=2, prob=("fit", FIT["battery"], 0.20),
         det=[("tm", "0x0109 battery current zero; bus collapse")],
         comp="None (single string)", spf=True),
    dict(id="EPS-03", item="Battery (8S1P)", mode="Capacity fade beyond prediction", cause="Cycling wear, temperature",
         phase="Routine", end="Shorter eclipse support; load-shed ladder entered more often",
         sev=3, prob=("fit", FIT["battery"], 0.40),
         det=[("fdir", "eps.bat_soc", 20.0), ("s12", 0x0101)],
         comp="Load-shed ladder; operations re-plan (O1)", spf=False),
    dict(id="EPS-04", item="Battery (8S1P)", mode="Overtemperature leading to thermal runaway",
         cause="Heater stuck on, overcharge, internal short",
         phase="All", end="Cell venting; damage propagates to adjacent units",
         sev=1, prob=("fit", FIT["battery"], 0.10),
         det=[("fdir", "tcs.temp_battery", 42.0), ("fdir", "tcs.temp_battery", 50.0),
              ("s19", 3002), ("prop", "tcs_battery_overtemp")],
         comp="Heater thermostat; FDIR heater off; charge protection", spf=False),
    dict(id="TCS-01", item="Battery heater", mode="Thermostat fails closed (heater stuck on)",
         cause="Contact weld", phase="All", end="Battery driven above its qualified temperature; cells damaged; loss of mission",
         sev=2, prob=("fit", FIT["thermal"], 0.5),
         det=[("fdir", "tcs.temp_battery", 42.0)],
         comp="FDIR forces heater line off; returns it to thermostat on clear", spf=False),
    dict(id="TCS-02", item="Battery heater", mode="Heater open circuit", cause="Element or lead break",
         phase="Eclipse, safe", end="Battery below 0 C; charging degrades cells",
         sev=3, prob=("fit", FIT["thermal"], 0.5),
         det=[("s12", 0x0102)],
         comp="Ground: attitude/thermal re-plan (FDIR <1 C rule cannot help)", spf=False),
    dict(id="EPS-05", item="EPS control/MPPT", mode="No charge regulation output", cause="Controller failure",
         phase="All", end="Array power not delivered; battery drains; loss of mission",
         sev=2, prob=("fit", FIT["eps"] / 2, 0.5),
         det=[("fdir", "eps.bat_soc", 15.0), ("fdir", "eps.bus_voltage", 27.7)],
         comp="None (single string)", spf=True),
    dict(id="EPS-06", item="PDM path A", mode="Distribution path open", cause="Switch or FET failure",
         phase="All", end="Loads on path lost until PDM B selected",
         sev=4, prob=("fit", FIT["eps"] / 2, 0.5),
         det=[("prop", "eps_undervoltage"), ("s12", 0x0105)],
         comp="PDM B, cold, by ground command", spf=False),
    dict(id="EPS-07", item="Non-switchable lines (obc, ttc_rx)", mode="Short to return",
         cause="Harness chafe, capacitor short",
         phase="All", end="No overcurrent trip on these lines; fault can load the main bus",
         sev=1, prob=("fit", FIT["eps"], 0.05),
         det=[],
         comp="Not defined in configs (D4-DR-52)", spf=False),
    dict(id="EPS-08", item="Solar wing (one of two)", mode="Fails to deploy", cause="Burn wire or hinge jam",
         phase="LEOP", end="About 60 % of peak generation; nominal profile still positive",
         sev=3, prob=("shot", 1 - SHOT["solar_array"]),
         det=[("tm", "0x0113 wing deployed flag; 0x014C/0x014D string yield"), ("s12", 0x014C)],
         comp="1-of-2 wings; payload duty reduced", spf=False),
    dict(id="TTC-01", item="S-band transponder (selected)", mode="Receiver chain deaf (no TC accepted)",
         cause="LNA or demodulator failure", phase="All", end="No commanding until the other unit is selected",
         sev=4, prob=("fit", FIT["transceiver"], 0.6),
         det=[("ttc", "cmd_loss_switch_timeout_s"), ("s19", 4003)],
         comp="Command-loss timer toggles to the other unit every 24 h", spf=False),
    dict(id="TTC-02", item="S-band transponder (selected)", mode="Transmitter or PA dead (TC still accepted)",
         cause="PA failure", phase="All", end="No telemetry; commanding still possible",
         sev=4, prob=("fit", FIT["transceiver"], 0.4),
         det=[("tm", "ground: no carrier; 0x050F PA temperature")],
         comp="Ground sends TTC_SWITCH_REDUNDANT (command path intact)", spf=False),
    dict(id="TTC-03", item="S-band PA", mode="Overtemperature", cause="5 W level latched, poor sink",
         phase="Passes", end="PA life consumed; possible PA loss",
         sev=4, prob=("given", 0.05, "[ASSUMPTION] operational event, 5 % over life"),
         det=[("fdir", "ttc.pa_temp", 75.0), ("s19", 4002), ("s12", 0x050F)],
         comp="PA off at 60 C (ea 4002), backstop at 75 C", spf=False),
    dict(id="TTC-04", item="S-band patches (burn-wire release)", mode="Release fails",
         cause="Restraint not severed, hinge jam", phase="LEOP",
         end="HIGH rung refused; image return limited to LOW (1/8 of the rate)",
         sev=2, prob=("shot", 1 - SHOT["antenna"]),
         det=[("tm", "0x0520 antenna_deployed microswitch; RSSI step")],
         comp="Redundant burn-wire circuit (same mechanism)", spf=True),
    dict(id="OBDH-01", item="OBC A", mode="Hard failure (no boot)", cause="Processor or memory failure",
         phase="All", end="Repeated resets; spacecraft emergency; OBC B needed",
         sev=4, prob=("fit", FIT["obc"], 0.7),
         det=[("fdir", "obdh.reboot_count", 4.0), ("s12", 0x030A)],
         comp="OBC B cold; switchover by ground command (D4-DR-51)", spf=False),
    dict(id="OBDH-02", item="OBC A", mode="Software hang or SEFI", cause="Radiation, software fault",
         phase="All", end="Watchdog reset; 10 s in bootloader then application",
         sev=4, prob=("given", 0.5, "[ASSUMPTION] at least one reset over 3 y is likely"),
         det=[("tm", "hardware watchdog; 0x030A reboot_count"), ("s19", 5001)],
         comp="Watchdog, auto-boot", spf=False),
    dict(id="OBDH-03", item="CAN bus (active of A/B)", mode="Bus failure", cause="Transceiver or stub short",
         phase="All", end="Subsystems unreachable; emergency latched",
         sev=4, prob=("fit", FIT["harness"], 1.0),
         det=[("fdir", "obdh.can_bus_status", 1.0), ("s19", 5002)],
         comp="Bus B via OBC_SELECT_BUS", spf=False),
    dict(id="AOCS-01", item="Magnetometer (single string)", mode="No output", cause="Fluxgate or electronics failure",
         phase="All", end="No B-dot, no magnetic desaturation; wheels saturate; loss of mission",
         sev=2, prob=("fit", DEFAULT_FIT, 1.0),
         det=[("tm", "0x025C mag_enabled, 0x0277 field magnitude (ground only)")],
         comp="None (single string)", spf=True),
    dict(id="AOCS-02", item="Magnetometer boom", mode="Fails to deploy", cause="Hinge or release jam",
         phase="LEOP", end="Field measured near spacecraft dipole; degraded desaturation",
         sev=3, prob=("shot", 1 - SHOT["antenna"]),
         det=[("tm", "field magnitude against IGRF (ground only)")],
         comp="Ground calibration of residual dipole", spf=False),
    dict(id="AOCS-03", item="Reaction wheel (one of four)", mode="Bearing seizure", cause="Lubricant loss",
         phase="All", end="Three wheels remain; full 3-axis control",
         sev=4, prob=("fit", FIT["reaction_wheel"], 0.5),
         det=[("fdir", "aocs.rw1_temp", 65.0), ("s12", 0x0207)],
         comp="3-of-4 pyramid", spf=False),
    dict(id="AOCS-04", item="Gyro unit (3 FOG axes)", mode="Rate output lost or biased", cause="Source or electronics failure",
         phase="All", end="No rate measurement for fine pointing; loss of mission",
         sev=2, prob=("fit", DEFAULT_FIT, 1.0),
         det=[("s12", 0x0270)],
         comp="None (single unit)", spf=True),
    dict(id="AOCS-05", item="Star camera ST1", mode="Blind or failed", cause="Sun/Earth intrusion, detector",
         phase="Imaging", end="Switch to ST2",
         sev=4, prob=("fit", FIT["star_tracker"], 1.0),
         det=[("s12", 0x0240), ("s19", 2002)],
         comp="ST2 (hot)", spf=False),
    dict(id="AOCS-06", item="CSS head (one of six)", mode="Open circuit", cause="Cell or lead break",
         phase="Safe mode", end="Five heads remain; Sun vector still valid with two lit",
         sev=4, prob=("fit", FIT["sun_sensor"], 1.0 / 6),
         det=[("tm", "0x027A-0x027F head currents (ground)")],
         comp="Six-head geometry", spf=False),
    dict(id="PLD-01", item="Imager detector chain", mode="No valid image data", cause="Detector or readout failure",
         phase="Imaging", end="No ocean-colour data; loss of mission",
         sev=2, prob=("fit", FIT["payload"], 0.5),
         det=[("s12", 0x0609)],
         comp="None (single string)", spf=True),
    dict(id="PLD-02", item="FPA cooler", mode="Cooler fails on, FPA overheats", cause="Controller failure",
         phase="Imaging", end="Imager powered off; imaging lost until recovered",
         sev=3, prob=("fit", FIT["payload"], 0.2),
         det=[("s12", 0x0408), ("s19", 3001)],
         comp="Payload line off (ea 3001)", spf=False),
    # iodine thruster since 2026-12-04 (prop.yaml); rows as tools/dependability eosat1_fmeca.yaml, same scores
    # as the former rows (latch-valve leak; tank rupture)
    dict(id="PROP-01", item="Iodine reservoir (seal, flow restrictor)", mode="Iodine loss outside firing",
         cause="Seal degradation; reservoir left hot after an arc",
         phase="Routine", end="Disposal delta-v lost",
         sev=3, prob=("fit", FIT["thruster"], 0.25),
         det=[("s12", 0x0B04), ("s19", 8004)],
         comp="Reservoir heater off after each arc; inhibit on iodine loss (ea 8004)", spf=False),
    dict(id="PROP-02", item="Iodine reservoir heater", mode="Heater stuck on, reservoir above the iodine melting point (113.7 °C)",
         cause="Heater switch failure",
         phase="Ground, launch", end="Hot iodine vapour and liquid released (toxic, corrosive; hazard report, Ch. 8)",
         sev=1, prob=("given", 1e-6, "[ASSUMPTION] design for minimum risk, not quantified"),
         det=[("s12", 0x0B04)],
         comp="Design for minimum risk; heater off on reservoir hot (ea 8003); prop line off", spf=False),
]


def prob_of(row: dict) -> float:
    kind = row["prob"][0]
    if kind == "fit":
        _, fit, frac = row["prob"]
        return 1.0 - math.exp(-fit * frac * 1e-9 * T)
    if kind == "shot":
        return row["prob"][1]
    return row["prob"][1]


def ref_exists(ref) -> bool:
    kind = ref[0]
    if kind == "fdir":
        return any(r["parameter"] == ref[1] and abs(float(r["threshold"]) - ref[2]) < 1e-9 for r in FDIR["rules"])
    if kind == "s12":
        return any(d.get("param_id") == ref[1] for d in S12.get("definitions", S12.get("monitors", [])) or [])
    if kind == "s19":
        rules = S19.get("rules", S19.get("event_actions", []))
        return any(r.get("ea_id") == ref[1] for r in rules)
    if kind == "prop":
        return any(c["fault_id"] == ref[1] for c in PROPAG["fault_cascades"])
    if kind == "ttc":
        return ref[1] in TTC
    if kind == "tm":
        return True        # ground observation; counted separately
    raise ValueError(ref)


def s12_list():
    for k in ("definitions", "monitors", "parameters"):
        if k in S12:
            return S12[k]
    # fall back: first list value
    return next(v for v in S12.values() if isinstance(v, list))


# make s12/s19 lookups robust to the top-level key name
_S12 = s12_list()
_S19 = next(v for v in S19.values() if isinstance(v, list))


def ref_exists2(ref) -> bool:
    if ref[0] == "s12":
        return any(d.get("param_id") == ref[1] for d in _S12)
    if ref[0] == "s19":
        return any(r.get("ea_id") == ref[1] for r in _S19)
    return ref_exists(ref)


table = []
for r in ROWS:
    p = prob_of(r)
    sn, pnum = SN[r["sev"]], pn(p)
    cn = sn * pnum
    onboard = [x for x in r["det"] if x[0] != "tm"]
    missing = [x for x in onboard if not ref_exists2(x)]
    critical = (r["sev"] == 1) or (cn >= 6)
    pnt = pn_tailored(p)
    crit_t = (r["sev"] == 1) or (sn * pnt >= 6)
    table.append(dict(id=r["id"], item=r["item"], mode=r["mode"], sev=r["sev"], P=p, PN=pnum, SN=sn, CN=cn,
                      PN_t=pnt, CN_t=sn * pnt, critical_t=crit_t,
                      critical=critical, spf=r["spf"], onboard_det=len(onboard) > 0,
                      missing_refs=[str(m) for m in missing], det=r["det"], comp=r["comp"], end=r["end"]))

n_rows = len(table)
n_pn3 = sum(1 for t in table if t["PN"] == 3)
crit_t_ids = [t["id"] for t in table if t["critical_t"]]
crit = [t for t in table if t["critical"]]
spf = [t for t in table if t["spf"]]
sev12_no_onboard = [t["id"] for t in table if t["sev"] <= 2 and not t["onboard_det"]]
bad_refs = [(t["id"], t["missing_refs"]) for t in table if t["missing_refs"]]
fdir_rules_covered = set()
for r in ROWS:
    for x in r["det"]:
        if x[0] == "fdir":
            fdir_rules_covered.add((x[1], x[2]))
fdir_all = {(r["parameter"], float(r["threshold"])) for r in FDIR["rules"]}
fdir_uncovered = sorted(fdir_all - fdir_rules_covered)
n_fdir_rules = len(FDIR["rules"])

# ---------------------------------------------------------------------------------------
# RPN comparison (SpaceCDF-style 1-5 scales) -- mapping is this chapter's [ASSUMPTION]
S5 = {1: 5, 2: 4, 3: 3, 4: 1}
O5 = {1: 1, 2: 2, 3: 3, 4: 5}


def d5(row):
    if any(x[0] != "tm" for x in row["det"]):
        return 1          # on-board automatic detection
    if row["det"]:
        return 3          # ground observation only
    return 5              # nothing


for t, r in zip(table, ROWS):
    t["RPN"] = S5[r["sev"]] * O5[t["PN"]] * d5(r)


def ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: -vals[i])
    rk = [0.0] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            rk[order[k]] = avg
        i = j + 1
    return rk


rk_cn = ranks([t["CN"] + (0.5 if t["sev"] == 1 else 0) for t in table])   # catastrophic tie-break
rk_rpn = ranks([t["RPN"] for t in table])
n = len(table)
mean = (n + 1) / 2
num = sum((a - mean) * (b - mean) for a, b in zip(rk_cn, rk_rpn))
den = math.sqrt(sum((a - mean) ** 2 for a in rk_cn) * sum((b - mean) ** 2 for b in rk_rpn))
spearman = num / den
rpn_top5 = [t["id"] for t in sorted(table, key=lambda t: -t["RPN"])[:5]]
critical_ids = [t["id"] for t in crit]
rpn_threshold = 30
rpn_flagged = [t["id"] for t in table if t["RPN"] >= rpn_threshold]
ecss_only = sorted(set(critical_ids) - set(rpn_flagged))
rpn_only = sorted(set(rpn_flagged) - set(critical_ids))

# ---------------------------------------------------------------------------------------
# HSIA 1 -- transponder command-loss chain
lam_x = FIT["transceiver"] * 1e-9
d = DORMANT
timeout_h = TTC["cmd_loss_switch_timeout_s"] / 3600.0
# probability that, when the selected unit fails within T, the cold spare has already failed dormant
num_i = 0.0
N = 20000
for i in range(N):
    t = (i + 0.5) * T / N
    num_i += lam_x * math.exp(-lam_x * t) * (1 - math.exp(-d * lam_x * t)) * T / N
p_fail_primary = 1 - math.exp(-lam_x * T)
p_spare_dead_given = num_i / p_fail_primary
# closed form: integral = (1-e^{-lT}) - l/(l+dl) (1 - e^{-(1+d) l T})
closed = (1 - math.exp(-lam_x * T)) - (1 / (1 + d)) * (1 - math.exp(-(1 + d) * lam_x * T))
p_spare_dead_given_cf = closed / p_fail_primary

# HSIA 2 -- reboot counter: cumulative, cleared only by ground (obc_clear_reboot_cnt)
fdir_reboot = next(r for r in FDIR["rules"] if r["parameter"] == "obdh.reboot_count")
s12_reboot = next(dd for dd in _S12 if dd.get("param_id") == 0x030A)
reboots_to_emergency = int(fdir_reboot["threshold"]) + 1
reboot_rate_per_month = 1.0          # [ASSUMPTION] illustrative: one reset of any cause per month
months_to_emergency = reboots_to_emergency / reboot_rate_per_month

# ---------------------------------------------------------------------------------------
# Cascade and protection ladder (linear OCV of eps.yaml)
v0, v100 = EPS["battery"]["soc_0_v"], EPS["battery"]["soc_100_v"]
cap_wh = EPS["battery"]["capacity_wh"]
bp = SIM["eps"]["bus_protection"]


def soc(v):
    return 100 * (v - v0) / (v100 - v0)


ladder = [("uv_v (load shed starts)", bp["uv_v"]), ("eps_safe_v (FDIR EPS safe)", bp["eps_safe_v"]),
          ("aocs_safe_v (FDIR AOCS safe)", bp["aocs_safe_v"]), ("cascade_v (eps_undervoltage)", bp["cascade_v"])]
ladder_soc = [(n_, v, soc(v)) for n_, v in ladder]
monotonic = all(ladder[i][1] > ladder[i + 1][1] for i in range(len(ladder) - 1))
load_nominal_w = 22.9               # O1 NUMBER_LOG nominal orbit-average load (also NUMBERS.md)
gaps = []
for i in range(len(ladder_soc) - 1):
    dsoc = ladder_soc[i][2] - ladder_soc[i + 1][2]
    gaps.append((ladder_soc[i][0], ladder_soc[i + 1][0], dsoc, dsoc / 100 * cap_wh / load_nominal_w * 3600))
i_load = load_nominal_w / bp["cascade_v"]
ir_drop = i_load * EPS["battery"]["internal_r_ohm"]
casc = next(c for c in PROPAG["fault_cascades"] if c["fault_id"] == "eps_undervoltage")
t_fire = casc["persist_s"]
timeline = sorted([(t_fire + c["delay_s"], c["target_subsystem"], c["action"]) for c in casc["cascades"]])

# shorted cell (EPS-01): 7S pack, same thresholds
v0_7, v100_7 = v0 * 7 / 8, v100 * 7 / 8
soc_eps_safe_7s = 100 * (bp["eps_safe_v"] - v0_7) / (v100_7 - v0_7)
soc_uv_7s = 100 * (bp["uv_v"] - v0_7) / (v100_7 - v0_7)

# process FMECA (crimp step) -- ECSS-Q-ST-30-02C clause 8: CN = SN x PN x DN; critical if
# SN >= 3 or PN = 4 or DN = 4 or CN >= 12. Scores are this chapter's illustrative [ASSUMPTION]s.
PROC = [("Wrong die or tool setting (under-crimp)", 3, 2, 3),
        ("Strands cut during stripping", 2, 3, 3),
        ("Insulation trapped in barrel", 3, 2, 2),
        ("Contact not seated in connector", 3, 2, 1),
        ("Wrong contact part number", 2, 1, 1),
        ("Bellmouth missing", 1, 2, 2)]
proc = []
for name, s, p_, dn in PROC:
    cn = s * p_ * dn
    proc.append(dict(step=name, SN=s, PN=p_, DN=dn, CN=cn, critical=(s >= 3 or p_ == 4 or dn == 4 or cn >= 12)))

res = dict(
    n_PN3=n_pn3, n_fdir_rules=n_fdir_rules, critical_tailored=crit_t_ids,
    T_h=T, n_rows=n_rows, n_critical=len(crit), critical=critical_ids, n_spf=len(spf), spf=[t["id"] for t in spf],
    sev12_without_onboard_detection=sev12_no_onboard, missing_refs=bad_refs, fdir_rules_not_cited=fdir_uncovered,
    rows=[{k: (round(v, 6) if isinstance(v, float) else v) for k, v in t.items() if k not in ("det",)} for t in table],
    spearman_CN_vs_RPN=spearman, rpn_top5=rpn_top5, rpn_threshold=rpn_threshold,
    critical_by_ecss_not_rpn=ecss_only, flagged_by_rpn_not_ecss=rpn_only,
    hsia_ttc=dict(timeout_h=timeout_h, p_primary_fail_T=p_fail_primary,
                  p_spare_dead_given_primary_fail=p_spare_dead_given, closed_form=p_spare_dead_given_cf),
    hsia_reboot=dict(fdir_threshold=fdir_reboot["threshold"], s12_high=s12_reboot["high_limit"],
                     reboots_to_emergency=reboots_to_emergency, months_at_1_per_month=months_to_emergency),
    ladder=ladder_soc, ladder_monotonic=monotonic, ladder_gaps_s=gaps, ir_drop_v=ir_drop, i_load_a=i_load,
    cascade_timeline=timeline,
    shorted_cell=dict(soc_at_eps_safe_7s=soc_eps_safe_7s, soc_at_uv_7s=soc_uv_7s, v100_7s=v100_7, v0_7s=v0_7),
    process_fmeca=proc,
)

if "--json" in sys.argv and __name__ == "__main__":
    print(json.dumps(res, indent=1, default=str))
    sys.exit(0)

print(f"T = {T:.0f} h; {n_rows} rows; {len(crit)} critical items; {len(spf)} SPF")
print(f"{'ID':8s} {'sev':>3s} {'P':>10s} {'PN':>2s} {'SN':>2s} {'CN':>2s} {'RPN':>4s} crit spf onboard")
for t in table:
    print(f"{t['id']:8s} {t['sev']:3d} {t['P']:10.3e} {t['PN']:2d} {t['SN']:2d} {t['CN']:2d} {t['RPN']:4d} "
          f"{'Y' if t['critical'] else '-':>4s} {'Y' if t['spf'] else '-':>3s} {'Y' if t['onboard_det'] else '-':>7s}")
print("critical:", critical_ids)
print(f"rows with PN = 3 (ECSS example scale): {n_pn3} of {n_rows}")
print("critical with tailored PN scale:", crit_t_ids, len(crit_t_ids))
print("tailored PN/CN:", [(t["id"], t["PN_t"], t["CN_t"]) for t in table])
print("SPF:", [t["id"] for t in spf])
print("severity 1-2 rows with no on-board detection:", sev12_no_onboard)
print("detection references missing from configs:", bad_refs or "none")
print(f"FDIR rules not cited by any row ({len(fdir_uncovered)} of {n_fdir_rules}):", fdir_uncovered)
print("rank (CN, RPN):", [(t["id"], a, b) for t, a, b in zip(table, rk_cn, rk_rpn)])
print(f"Spearman rank correlation CN vs RPN = {spearman:.2f}; RPN top 5 {rpn_top5}")
print(f"critical by ECSS but RPN < {rpn_threshold}: {ecss_only}; RPN >= {rpn_threshold} but not ECSS-critical: {rpn_only}")
print(f"HSIA TTC: timeout {timeout_h:.0f} h; P(primary fails in 3 y) {p_fail_primary:.4f}; "
      f"P(spare already dead | primary fails) {p_spare_dead_given:.5f} (closed form {p_spare_dead_given_cf:.5f})")
print(f"HSIA reboot: S12 alarm > {s12_reboot['high_limit']}, FDIR emergency > {fdir_reboot['threshold']} -> "
      f"{reboots_to_emergency} reboots; at 1/month -> {months_to_emergency:.0f} months without a ground clear")
print("ladder:", [(n_, v, round(s, 1)) for n_, v, s in ladder_soc], "monotonic", monotonic)
print("gaps at 22.9 W:", [(a, b, round(ds, 2), round(ts)) for a, b, ds, ts in gaps])
print(f"IR drop at {i_load:.2f} A: {ir_drop:.3f} V")
print("eps_undervoltage timeline (s after crossing):", timeline)
print(f"shorted cell: 7S OCV {v0_7:.1f}-{v100_7:.1f} V; EPS safe at {soc_eps_safe_7s:.1f} % SoC; uv at {soc_uv_7s:.1f} %")
print("process FMECA:", [(p_["step"], p_["CN"], p_["critical"]) for p_ in proc])

# ---------------------------------------------------------------- problem answers (Chapter 5)
p56_3y = 1 - math.exp(-0.4 * 1500e-9 * T)
p56_6m = 1 - math.exp(-0.4 * 1500e-9 * HOURS_PER_YEAR / 2)
print(f"P5.6: 3 y P = {p56_3y:.4f} (PN {pn(p56_3y)}); 6 months P = {p56_6m:.5f} (PN {pn(p56_6m)})")
print(f"P5.4: CN = {2*3*2}; P5.3: 5 reboots at 2 weeks = {5*2} weeks")
