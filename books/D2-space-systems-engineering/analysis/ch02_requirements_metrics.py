#!/usr/bin/env python3
"""D2 Chapter 2: the EOSAT-1 requirement baseline (seed set) and its metrics.

Holds the Chapter 2 seed requirement set (X-04 extended; wording is D2's, thresholds are
EOSAT-1 configuration values or derived from them) and computes, as the planned C2O tool
T1 `se_trace` will (tools/TOOL_MAP.md; called `reqtrace` in TOOLS.md):

  * structure metrics: counts per level, upward and downward trace coverage, orphans,
    childless system requirements, verification-method coverage (ECSS-E-ST-10C Annex N);
  * quality findings: ECSS-E-ST-10-06C clause 8.3.3 forbidden terms, missing "shall",
    compound requirements, missing number or unit (NASA SEH App. C checks);
  * TBD/TBC register and its burn-down from SRR to CDR;
  * requirement volatility for the X-10 change history (dated per EXTENSIONS_ch02.md);
  * config traces: each requirement that names a configuration key is evaluated against
    sim/configs/eosat1 through the read-only c2o_core reader (tool T0), with provenance.

Usage:  python3 ch02_requirements_metrics.py [--json out.json]
Imported by ch04_exchange_audit.py and the Chapter 2 figure scripts (REQS, evaluate()).
"""
import argparse
import sys as _sys
from pathlib import Path as _P
_sys.path.insert(0, str(_P(__file__).resolve().parent))
import json
import math
import pathlib
import re
import sys

import yaml

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools" / "c2o_core" / "src"))
from c2o_core import eosat1  # noqa: E402  (MIT, reads the configs as data only)

CFG = eosat1.load()
O1 = json.load(open(ROOT / "books" / "O1-spacecraft-mission-operations" / "numbers.json",
                    encoding="utf-8"))
G0 = 9.80665

# --------------------------------------------------------------------------- seed set
# lvl: MR mission, SR system, SSR subsystem, IR interface, OR operations.
# tbd: TBD/TBC flag at SRR and the review by which it closed ("open" = still open at CDR).
SEED = r"""
- {id: MR-001, lvl: MR, parent: [], method: [T, D], owner: SYS,
   text: "EOSAT-1 shall acquire ocean-colour imagery in four spectral bands centred at 443, 560, 665 and 865 nm.",
   trace: {kind: config, key: "mission.yaml:payload.bands", op: "==", value: [443, 560, 665, 865]}}
- {id: MR-002, lvl: MR, parent: [], method: [A], owner: SYS,
   text: "EOSAT-1 shall operate from a sun-synchronous orbit of 513 km mean altitude and 97.39 deg inclination.",
   trace: {kind: config, key: "mission.yaml:orbit.altitude_km", op: "==", value: 513.0}}
- {id: MR-003, lvl: MR, parent: [], method: [A, R], owner: SYS,
   text: "EOSAT-1 shall provide 2 years of routine operations followed by a disposal phase.",
   trace: {kind: manual, ref: "prop.yaml dV budget (2-yr active phase); eps.yaml design_life_years 3.0 (X-08)"}}
- {id: MR-004, lvl: MR, parent: [], method: [A], owner: SYS,
   text: "EOSAT-1 shall re-enter within 5 years of the end of its mission.",
   trace: {kind: manual, ref: "ISED/IADC 5-year rule (O1 Ch 19)"}}
- {id: MR-005, lvl: MR, parent: [], method: [A, D], owner: SYS,
   text: "EOSAT-1 shall deliver each acquired image to the ground within 24 h of acquisition.",
   tbd: TBC, tbd_close: PDR,
   trace: {kind: manual, ref: "O1 contact statistics (median gap 33.3 min)"}}
- {id: MR-006, lvl: MR, parent: [], method: [I], owner: SYS,
   text: "EOSAT-1 shall be launched as a 6U CubeSat in a rideshare dispenser.",
   trace: {kind: manual, ref: "EOSAT1_SERIES_BASELINE reference launch"}}

- {id: SR-PL-001, lvl: SR, parent: [MR-001], method: [A, T], owner: PAY,
   text: "The imager ground sample distance at nadir from 513 km shall be no greater than 40 m.",
   trace: {kind: computed, fn: gsd_m, op: "<=", value: 40.0}}
- {id: SR-PL-002, lvl: SR, parent: [MR-001], method: [A, T], owner: PAY,
   text: "The imager swath at nadir from 513 km shall be no less than 240 km.",
   trace: {kind: computed, fn: swath_km, op: ">=", value: 240.0}}
- {id: SR-PL-003, lvl: SR, parent: [MR-001], method: [T], owner: PAY,
   text: "The imager shall achieve a signal-to-noise ratio of at least 200 in each band and a radiometric accuracy of 5 %.",
   tbd: TBD, tbd_close: CDR, trace: {kind: none}}
- {id: SR-MASS-001, lvl: SR, parent: [MR-006], method: [I], owner: SYS,
   text: "The spacecraft wet mass at launch shall not exceed 12.00 kg.",
   trace: {kind: computed, fn: wet_mass_kg, op: "<=", value: 12.00}}
- {id: SR-PWR-001, lvl: SR, parent: [MR-003], method: [A, T], owner: EPS,
   text: "The orbit-average power generated at end of life at the worst-case beta angle shall be at least 1.10 times the orbit-average load in nominal imaging operations.",
   trace: {kind: computed, fn: power_ratio, op: ">=", value: 1.10}}
- {id: SR-PWR-002, lvl: SR, parent: [MR-003], method: [A, R], owner: EPS,
   text: "Continuous imaging shall be limited by an operating rule to a duty cycle of no more than 77.9 % at the worst-case beta angle.",
   trace: {kind: number, name: "Sustainable imaging duty — worst-beta (day 345, β=-31.2°)", op: ">=", value: 77.9}}
- {id: SR-LNK-001, lvl: SR, parent: [MR-005], method: [A, T], owner: TTC,
   text: "The S-band downlink margin at 5 deg elevation on the HIGH rate shall be at least 3 dB.",
   trace: {kind: number, name: "Downlink margin, worst case (5 deg)", op: ">=", value: 3.0}}
- {id: SR-DAT-001, lvl: SR, parent: [MR-005], method: [A, D], owner: TTC,
   text: "The spacecraft shall downlink one 4 MiB image in no more than 300 s at the HIGH rate.",
   trace: {kind: computed, fn: image_dump_s, op: "<=", value: 300.0}}
- {id: SR-DAT-002, lvl: SR, parent: [MR-005], method: [A, I], owner: OBDH,
   text: "The payload mass memory shall store no fewer than 1000 images of 4 MiB.",
   trace: {kind: computed, fn: images_stored, op: ">=", value: 1000}}
- {id: SR-DV-001, lvl: SR, parent: [MR-002, MR-004], method: [A], owner: PROP,
   text: "The propulsion system shall provide a delta-V capability of at least 65.76 m/s at the design specific impulse.",
   trace: {kind: computed, fn: dv_capability, op: ">=", value: 65.76}}
- {id: SR-EOL-001, lvl: SR, parent: [MR-004], method: [A], owner: FDYN,
   text: "After the disposal burns the predicted residual lifetime at solar minimum shall be less than 5 years.",
   trace: {kind: manual, ref: "prop.yaml comment: 4.2 yr at solar minimum from 513 x 390 km"}}
- {id: SR-AOCS-001, lvl: SR, parent: [SR-PL-001], method: [A, T], owner: AOCS,
   text: "The attitude control shall hold the imager boresight within 0.10 deg (3 sigma) of the commanded attitude during imaging.",
   tbd: TBC, tbd_close: PDR,
   trace: {kind: computed, fn: pointing_3sigma, op: "<=", value: 0.10}}
- {id: SR-RED-001, lvl: SR, parent: [MR-003], method: [R], owner: SYS,
   text: "The on-board computer, the S-band transponder and the battery power path shall each be cold-redundant.",
   trace: {kind: manual, ref: "O1 Ch 2; obdh.yaml, ttc.yaml, eps.yaml"}}
- {id: SR-THM-001, lvl: SR, parent: [MR-003], method: [A, T], owner: TCS,
   text: "Every unit shall remain within its qualification temperature range in all operational modes.",
   tbd: TBD, tbd_close: CDR, trace: {kind: none}}
- {id: SR-STR-001, lvl: SR, parent: [MR-006], method: [A, T], owner: STR,
   text: "The first natural frequency of the spacecraft in the launch configuration shall be adequate for the launcher.",
   tbd: TBD, tbd_close: open, trace: {kind: none}}

- {id: SSR-PL-001, lvl: SSR, parent: [SR-PL-001, SR-PL-002], method: [I], owner: PAY,
   text: "The imager focal plane shall have 8192 pixels across track at 5.5 um pitch behind an 84.5 mm focal length.",
   trace: {kind: config, key: "subsystems/payload.yaml:pixels_across_track", op: "==", value: 8192}}
- {id: SSR-PL-002, lvl: SSR, parent: [SR-PWR-001], method: [T], owner: PAY,
   text: "The imager shall draw no more than 5.5 W when imaging and 2.4 W in standby from the 5.0 V rail.",
   trace: {kind: config, key: "subsystems/eps.yaml:payload_power_w", op: "<=", value: 5.5}}
- {id: SSR-PL-003, lvl: SSR, parent: [SR-PWR-001], method: [T], owner: PAY,
   text: "The focal-plane cooler shall draw no more than 15.0 W when active.",
   trace: {kind: consistency, keys: ["subsystems/eps.yaml:fpa_cooler_power_w", "subsystems/payload.yaml:fpa_cooler_power_w"], op: "<=", value: 15.0}}
- {id: SSR-PL-004, lvl: SSR, parent: [SR-PL-003], method: [T], owner: PAY,
   text: "The focal plane shall be held at -15 C during imaging.",
   trace: {kind: config, key: "subsystems/payload.yaml:fpa_cooler_target_c", op: "==", value: -15.0}}
- {id: SSR-OBC-001, lvl: SSR, parent: [SR-PWR-001], method: [T], owner: OBDH,
   text: "The on-board computer shall draw no more than 6.0 W.",
   trace: {kind: config, key: "subsystems/eps.yaml:obc_power_w", op: "<=", value: 6.0}}
- {id: SSR-OBC-002, lvl: SSR, parent: [SR-DAT-002], method: [I], owner: OBDH,
   text: "The payload mass memory shall have a capacity of no less than 20000 MB.",
   trace: {kind: config, key: "subsystems/payload.yaml:total_storage_mb", op: ">=", value: 20000.0}}
- {id: SSR-EPS-001, lvl: SSR, parent: [SR-PWR-001], method: [I, T], owner: EPS,
   text: "The battery shall have a capacity of no less than 100 Wh at beginning of life.",
   trace: {kind: config, key: "subsystems/eps.yaml:battery.capacity_wh", op: ">=", value: 100.0}}
- {id: SSR-EPS-002, lvl: SSR, parent: [SR-PWR-001], method: [A], owner: EPS,
   text: "The solar cells shall have a bare efficiency of no less than 29.5 % at 28 C.",
   trace: {kind: config, key: "subsystems/eps.yaml:cell_efficiency", op: ">=", value: 0.295}}
- {id: SSR-TTC-001, lvl: SSR, parent: [SR-DAT-001], method: [T], owner: TTC,
   text: "The S-band transmitter shall support telemetry rates of 1, 16 and 128 kbit/s.",
   trace: {kind: config, key: "subsystems/ttc.yaml:tm_rate_hi_bps", op: "==", value: 128000}}
- {id: SSR-TTC-002, lvl: SSR, parent: [SR-PWR-001], method: [T], owner: TTC,
   text: "The S-band transmitter shall draw no more than 11.0 W at HIGH power.",
   trace: {kind: config, key: "subsystems/eps.yaml:transponder_hi_power_w", op: "<=", value: 11.0}}
- {id: SSR-AOCS-001, lvl: SSR, parent: [SR-AOCS-001], method: [A, T], owner: AOCS,
   text: "In NOMINAL mode the closed-loop pointing error shall not exceed 0.020 deg (1 sigma).",
   trace: {kind: config, key: "subsystems/aocs.yaml:control.modes.NOMINAL.pointing_sigma_deg", op: "<=", value: 0.020}}
- {id: SSR-PROP-001, lvl: SSR, parent: [SR-DV-001], method: [I], owner: PROP,
   text: "The propulsion module shall be loaded with no less than 0.400 kg of propellant.",
   trace: {kind: config, key: "subsystems/prop.yaml:propellant_mass_kg", op: ">=", value: 0.400}}
- {id: SSR-PROP-002, lvl: SSR, parent: [SR-DV-001], method: [T], owner: PROP,
   text: "The thruster specific impulse shall be no less than 196 s at end-of-life tank pressure.",
   trace: {kind: config, key: "subsystems/prop.yaml:isp_s", op: ">=", value: 196.0}}
- {id: SSR-TCS-001, lvl: SSR, parent: [SR-THM-001], method: [T], owner: TCS,
   text: "The battery heater shall provide no less than 8.0 W.",
   trace: {kind: number, name: "Heater: battery", op: ">=", value: 8.0}}
- {id: SSR-TCS-002, lvl: SSR, parent: [], method: [T], owner: TCS,
   text: "The on-board computer heater shall switch on below -10 C.",
   trace: {kind: none}}
- {id: SSR-STR-001, lvl: SSR, parent: [SR-STR-001], method: [A, T], owner: STR,
   text: "The structure shall be sized with sufficient stiffness for the launch environment.",
   tbd: TBD, tbd_close: open, trace: {kind: none}}

- {id: IR-EPS-001, lvl: IR, parent: [SR-PWR-001], method: [T], owner: EPS,
   text: "The unregulated bus delivered to every user shall lie between 24.0 V and 33.6 V.",
   trace: {kind: range, keys: ["subsystems/eps.yaml:battery.soc_0_v", "subsystems/eps.yaml:battery.soc_100_v"], value: [24.0, 33.6]}}
- {id: IR-PL-001, lvl: IR, parent: [SSR-PL-002], method: [T], owner: EPS,
   text: "The EPS shall supply the imager from a 5.0 V regulated rail rated for at least 5.5 W.",
   tbd: TBC, tbd_close: PDR, trace: {kind: config, key: "subsystems/eps.yaml:payload_power_w", op: "==", value: 5.5}}
- {id: IR-TTC-001, lvl: IR, parent: [SR-LNK-001], method: [T], owner: TTC,
   text: "The S-band uplink shall be at 2025.0 MHz and the downlink at 2200.0 MHz.",
   trace: {kind: config, key: "subsystems/ttc.yaml:dl_freq_mhz", op: "==", value: 2200.0}}
- {id: IR-GS-001, lvl: IR, parent: [SR-LNK-001], method: [A], owner: GND,
   text: "Each ground station shall provide an S-band G/T of no less than 18.5 dB/K.",
   trace: {kind: computed, fn: min_station_gt, op: ">=", value: 18.5}}
- {id: IR-AOCS-001, lvl: IR, parent: [SR-AOCS-001], method: [], owner: AOCS,
   text: "The star tracker shall deliver attitude quaternions to the on-board computer at 4 Hz.",
   tbd: TBC, tbd_close: CDR, trace: {kind: none}}
- {id: IR-LV-001, lvl: IR, parent: [SR-MASS-001], method: [I], owner: SYS,
   text: "The spacecraft shall fit the 6U dispenser envelope of the launch service agreement.",
   tbd: TBD, tbd_close: PDR, trace: {kind: none}}

- {id: OR-001, lvl: OR, parent: [MR-006], method: [T, D], owner: SYS,
   text: "The spacecraft shall not transmit until 1800 s after separation.",
   trace: {kind: config, key: "simulation.yaml:phases.separation_timer_s", op: "==", value: 1800.0}}
- {id: OR-002, lvl: OR, parent: [SR-RED-001], method: [T], owner: TTC,
   text: "After 24 h without a valid telecommand the spacecraft shall switch to the redundant transponder.",
   trace: {kind: config, key: "subsystems/ttc.yaml:cmd_loss_switch_timeout_s", op: "==", value: 86400}}
- {id: OR-003, lvl: OR, parent: [MR-003], method: [D], owner: OPS,
   text: "Every operations procedure shall be run on the simulator before the operational readiness review.",
   trace: {kind: computed, fn: procedure_count, op: "==", value: 73}}
- {id: OR-004, lvl: OR, parent: [MR-004], method: [D, R], owner: OPS,
   text: "The ground segment shall be able to command the disposal burns and passivation from any one station.",
   trace: {kind: manual, ref: "procedure NOM-014; EOL cards"}}
"""
REQS = yaml.safe_load(SEED)
for r in REQS:
    r.setdefault("tbd", None)
    r.setdefault("tbd_close", None)

# Requirement changes from the X-10 configuration history, dated per EXTENSIONS_ch02.md (E2-1).
CHANGES = [
    {"x10": "a", "what": "orbit 450 km -> 513 km", "phase": "B", "added": [],
     "modified": ["MR-002", "SR-DV-001", "SR-EOL-001"], "deleted": []},
    {"x10": "e", "what": "imager re-ruled: 8192 px pushbroom, 33.4 m GSD", "phase": "B", "added": ["SR-PL-002"],
     "modified": ["SR-PL-001", "SSR-PL-001"], "deleted": []},
    {"x10": "c", "what": "OBC power line 15 W -> 6 W", "phase": "C", "added": [],
     "modified": ["SSR-OBC-001"], "deleted": []},
    {"x10": "d", "what": "FPA cooler restored 10 W -> 15 W", "phase": "C", "added": [],
     "modified": ["SSR-PL-003"], "deleted": []},
    {"x10": "b", "what": "disposal burn added (34.3 m/s)", "phase": "D", "added": ["OR-004"],
     "modified": ["SR-DV-001", "SR-EOL-001", "MR-004"], "deleted": []},
    {"x10": "f", "what": "propulsion: LMP-103S module -> iodine gridded-ion thruster", "phase": "D", "added": [],
     "modified": ["SR-DV-001"], "deleted": []},
]


# --------------------------------------------------------------------------- computed traces
def _v(key):
    return CFG.get(key).raw


def gsd_m():
    h = _v("mission.yaml:orbit.altitude_km") * 1e3
    return h * _v("subsystems/payload.yaml:pixel_pitch_um") * 1e-6 / (
        _v("subsystems/payload.yaml:focal_length_mm") * 1e-3)


def swath_km():
    return gsd_m() * _v("subsystems/payload.yaml:pixels_across_track") / 1e3


def wet_mass_kg():
    return _v("subsystems/prop.yaml:sc_dry_mass_kg") + _v("subsystems/prop.yaml:propellant_mass_kg")


def _o1(name):
    for r in O1["rows"]:
        if r["name"] == name:
            return r["value"]
    raise KeyError(name)


def power_ratio():
    gen, load, _ = (float(x) for x in _o1("nominal_imaging — worst-beta (day 345, β=-31.2°)")
                    .replace("gen ", "").replace("load ", "").replace("margin ", "").split(" / "))
    return gen / load


def image_dump_s():
    return _v("subsystems/payload.yaml:image_size_mb") * 2**20 * 8 / _v("subsystems/ttc.yaml:tm_rate_hi_bps")


def images_stored():
    return _v("subsystems/payload.yaml:total_storage_mb") / _v("subsystems/payload.yaml:image_size_mb")


def dv_capability(prop_override=None):
    m_dry = _v("subsystems/prop.yaml:sc_dry_mass_kg")
    m_p = _v("subsystems/prop.yaml:propellant_mass_kg") if prop_override is None else prop_override
    isp = _v("subsystems/prop.yaml:isp_s")
    return isp * G0 * math.log((m_dry + m_p) / m_dry)


def pointing_3sigma():
    return 3 * _v("subsystems/aocs.yaml:control.modes.NOMINAL.pointing_sigma_deg")


def min_station_gt():
    gs = yaml.safe_load(open(ROOT / "sim/configs/eosat1/planning/ground_stations.yaml", encoding="utf-8"))
    return min(s["g_t_db"] for s in gs["ground_stations"])


def procedure_count():
    idx = yaml.safe_load(open(ROOT / "sim/configs/eosat1/procedures/procedure_index.yaml", encoding="utf-8"))
    return len(idx["procedures"])


OPS = {"==": lambda a, b: (a == b) if not isinstance(a, float) else abs(a - b) < 1e-9,
       "<=": lambda a, b: a <= b + 1e-12, ">=": lambda a, b: a >= b - 1e-12}


def evaluate(r):
    """Return (status, value, provenance) for one requirement's trace."""
    t = r.get("trace") or {"kind": "none"}
    k = t["kind"]
    if k == "config":
        val = CFG.get(t["key"])
        return ("PASS" if OPS[t["op"]](val.raw, t["value"]) else "FAIL"), val.raw, str(val.source)
    if k == "computed":
        x = globals()[t["fn"]]()
        return ("PASS" if OPS[t["op"]](x, t["value"]) else "FAIL"), x, f"computed:{t['fn']}"
    if k == "number":
        x = float(str(_o1(t["name"])).split()[0])
        return ("PASS" if OPS[t["op"]](x, t["value"]) else "FAIL"), x, "O1 numbers.json"
    if k == "consistency":
        vals = [CFG.get(key).raw for key in t["keys"]]
        ok = len(set(vals)) == 1 and OPS[t["op"]](vals[0], t["value"])
        return ("PASS" if ok else "FAIL"), vals, " = ".join(t["keys"])
    if k == "range":
        vals = [CFG.get(key).raw for key in t["keys"]]
        ok = vals[0] >= t["value"][0] - 1e-9 and vals[1] <= t["value"][1] + 1e-9
        return ("PASS" if ok else "FAIL"), vals, ", ".join(t["keys"])
    if k == "manual":
        return "MANUAL", None, t["ref"]
    return "NONE", None, ""


# --------------------------------------------------------------------------- quality rules
FORBIDDEN = ["and/or", "etc.", "goal", "shall be included but not limited to", "relevant",
             "necessary", "appropriate", "as far as possible", "optimize", "minimize",
             "maximize", "typical", "rapid", "user-friendly", "easy", "sufficient", "enough",
             "suitable", "satisfactory", "adequate", "quick", "first rate", "best possible",
             "great", "small", "large", "state of the art"]   # ECSS-E-ST-10-06C 8.3.3


def quality(r):
    t = r["text"]
    low = t.lower()
    f = []
    hits = [w for w in FORBIDDEN if re.search(r"\b" + re.escape(w) + r"\b", low)]
    if hits:
        f.append("forbidden term: " + ", ".join(hits))
    n_shall = low.count(" shall ")
    if n_shall == 0:
        f.append("no 'shall'")
    if n_shall > 1:
        f.append("more than one 'shall'")
    # compound: two quantified clauses joined by 'and' after the verb (a crude singularity check)
    after = low.split(" shall ", 1)[-1]
    nums = re.findall(r"\d+(?:\.\d+)?\s*(?:%|db|w|v|m|km|kg|s|nm|hz|mb|mib|deg|c|wh)\b", after)
    if " and a " in after or (" and " in after and len(nums) >= 2 and "between" not in after
                             and "each" not in after and "centred" not in after
                             and "at " not in after.split(" and ")[0][-12:] and "rates" not in after):
        f.append("possible compound requirement")
    if r["lvl"] != "MR" and not re.search(r"\d", t):
        f.append("no quantified threshold")
    return f


# --------------------------------------------------------------------------- metrics
def metrics():
    ids = {r["id"]: r for r in REQS}
    children = {i: [] for i in ids}
    for r in REQS:
        for p in r["parent"]:
            assert p in ids, (r["id"], p)
            children[p].append(r["id"])
    lv = {}
    for r in REQS:
        lv.setdefault(r["lvl"], []).append(r["id"])
    non_mr = [r for r in REQS if r["lvl"] != "MR"]
    orphans = [r["id"] for r in non_mr if not r["parent"]]
    up_cov = 100 * (len(non_mr) - len(orphans)) / len(non_mr)
    upper = [r for r in REQS if r["lvl"] in ("MR", "SR")]
    childless = [r["id"] for r in upper if not children[r["id"]]]
    down_cov = 100 * (len(upper) - len(childless)) / len(upper)
    no_method = [r["id"] for r in REQS if not r["method"]]
    meth_cov = 100 * (len(REQS) - len(no_method)) / len(REQS)
    q = {r["id"]: quality(r) for r in REQS}
    q = {k: v for k, v in q.items() if v}
    tbd = [r for r in REQS if r["tbd"]]
    order = ["SRR", "PDR", "CDR"]
    burn = {}
    for i, m in enumerate(order):
        # open at review m = flagged and not closed at m or before
        burn[m] = sum(1 for r in tbd if r["tbd_close"] == "open"
                      or order.index(r["tbd_close"]) > i)
    traced = [r for r in REQS if (r.get("trace") or {}).get("kind") not in (None, "none")]
    ev = {r["id"]: evaluate(r) for r in REQS}
    auto = {k: v for k, v in ev.items() if v[0] in ("PASS", "FAIL")}
    # method x level matrix
    mat = {}
    for r in REQS:
        for m in (r["method"] or ["-"]):
            mat[(r["lvl"], m)] = mat.get((r["lvl"], m), 0) + 1
    return dict(n=len(REQS), levels={k: len(v) for k, v in lv.items()}, orphans=orphans,
                up_cov=up_cov, childless=childless, down_cov=down_cov, no_method=no_method,
                meth_cov=meth_cov, quality=q, tbd_ids=[(r["id"], r["tbd"], r["tbd_close"]) for r in tbd],
                burn=burn, n_traced=len(traced), eval=ev,
                n_auto=len(auto), n_pass=sum(1 for v in auto.values() if v[0] == "PASS"),
                fails=[k for k, v in auto.items() if v[0] == "FAIL"], matrix=mat, children=children)


def volatility():
    n = len(REQS)
    by_phase = {}
    for c in CHANGES:
        s = set(c["added"]) | set(c["modified"]) | set(c["deleted"])
        by_phase.setdefault(c["phase"], set()).update(s)
    events = {}
    for c in CHANGES:
        events.setdefault(c["phase"], 0)
        events[c["phase"]] += len(c["added"]) + len(c["modified"]) + len(c["deleted"])
    return {p: dict(touched=len(s), events=events[p], pct=100 * events[p] / n,
                    pct_unique=100 * len(s) / n) for p, s in by_phase.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json")
    a = ap.parse_args()
    M = metrics()
    print("=" * 78 + "\n2A  EOSAT-1 seed requirement set: structure and coverage\n" + "=" * 78)
    print(f"  requirements: {M['n']}  by level: {M['levels']}")
    print(f"  upward trace coverage (non-mission levels with a parent): {M['up_cov']:.1f} %;"
          f" orphans: {M['orphans']}")
    print(f"  downward coverage (MR+SR with >= 1 child): {M['down_cov']:.1f} %; childless: {M['childless']}")
    print(f"  verification-method coverage: {M['meth_cov']:.1f} %; missing: {M['no_method']}")
    print(f"  quality findings ({len(M['quality'])} requirements):")
    for k, v in M["quality"].items():
        print(f"    {k}: {'; '.join(v)}")
    print(f"  TBD/TBC flagged at SRR: {len(M['tbd_ids'])} -> {M['tbd_ids']}")
    print(f"  open TBD/TBC at SRR / PDR / CDR: {M['burn']['SRR']} / {M['burn']['PDR']} / {M['burn']['CDR']}")
    print(f"  method x level counts: " + ", ".join(f"{k[0]}-{k[1]}:{v}" for k, v in sorted(M['matrix'].items())))
    print("\n  config traces:")
    for k, (st, val, src) in M["eval"].items():
        if st != "NONE":
            vs = f"{val:.4g}" if isinstance(val, float) else str(val)
            print(f"    {k:<12} {st:<6} value={vs:<22} {src}")
    print(f"  requirements with a trace: {M['n_traced']}; automatically evaluated: {M['n_auto']};"
          f" pass {M['n_pass']}, fail {M['fails']}")
    print(f"  check: GSD = 513e3 x 5.5e-6 / 0.0845 = {513e3 * 5.5e-6 / 0.0845:.2f} m (payload.yaml comment 33.4 m);"
          f" swath {swath_km():.1f} km (comment 273 km)")
    print(f"  check: dump time 4 MiB at 128 kbit/s = {image_dump_s():.1f} s (O1 log 262.1 s)")
    V = volatility()
    print("\n" + "=" * 78 + "\n2D  Requirement volatility on the X-10 changes (dated per E2-1)\n" + "=" * 78)
    for p in sorted(V):
        print(f"  Phase {p}: {V[p]['events']} change events touching {V[p]['touched']} requirements"
              f" -> volatility {V[p]['pct']:.1f} % of the {M['n']}-requirement baseline")
    tot = sum(v["events"] for v in V.values())
    print(f"  total {tot} events over Phases B-D = {100 * tot / M['n']:.1f} %")
    for rid in ("MR-002", "SR-PWR-001"):
        imp = impact(rid, M["children"])
        print(f"  impact set of a change to {rid}: {len(imp)} requirements -> {imp}")
    finding_dr21()
    if a.json:
        out = {k: v for k, v in M.items() if k not in ("eval", "matrix", "children")}
        out["eval"] = {k: [v[0], v[1] if not isinstance(v[1], float) else round(v[1], 4), v[2]]
                       for k, v in M["eval"].items()}
        out["volatility"] = V
        json.dump(out, open(a.json, "w"), indent=1, default=str)
    problems()


# --------------------------------------------------------------------------- problem answers
def impact(rid, children):
    seen, stack = set(), [rid]
    while stack:
        for c in children[stack.pop()]:
            if c not in seen:
                seen.add(c); stack.append(c)
    return sorted(seen)


def finding_dr21():
    """D2-DR-01: SR-DAT-001 rests on image_size_mb = 4.0, below the frame the focal plane makes."""
    px = _v("subsystems/payload.yaml:pixels_across_track")
    bits = _v("subsystems/payload.yaml:bits_per_pixel")
    bands = len(_v("mission.yaml:payload.bands"))
    lines = 2048                                   # payload.yaml comment (commanded strip)
    frame_mb = px * bands * bits * lines / 8 / 1e6
    hi = _v("subsystems/ttc.yaml:tm_rate_hi_bps")
    t_raw = frame_mb * 1e6 * 8 / hi
    mean_pass = 449.0
    print("\n" + "=" * 78 + "\nD2-DR-01  SR-DAT-001 image size versus the focal-plane frame\n" + "=" * 78)
    print(f"  raw frame {px} x {bands} x {bits} bit x {lines} lines = {frame_mb:.1f} MB"
          f" ({frame_mb / _v('subsystems/payload.yaml:image_size_mb'):.1f} x image_size_mb)")
    for cr in (1.0, 1.5, 4.0):
        t = t_raw / cr
        print(f"  compression {cr:>3}: {frame_mb / cr:6.1f} MB, dump {t:6.0f} s at HIGH = {t / mean_pass:4.1f} mean passes")
    # region of interest needed for one image per pass with 60 s overhead
    roi = (mean_pass - 60.0) * hi / 8 / 1e6 * 4.0 / frame_mb
    print(f"  fraction of the frame that fits one mean pass (60 s overhead) at compression 4: {100 * roi:.1f} %")
    return frame_mb


def problems():
    print("\n" + "=" * 78 + "\nChapter 2 problem answers\n" + "=" * 78)
    sys_3s = 0.10
    ctl = pointing_3sigma()
    rest = math.sqrt(sys_3s**2 - ctl**2)
    print(f"  P2.2 pointing: system {sys_3s} deg (3 sigma), control error {ctl:.3f} deg -> RSS remainder"
          f" {rest:.3f} deg; split equally over 2 contributors {rest / math.sqrt(2):.4f} deg each;"
          f" over 3: {rest / math.sqrt(3):.4f} deg each")
    n, n_mr, orph, nometh = 120, 10, 6, 9
    print(f"  P2.3 coverage: upward {(n - n_mr - orph) / (n - n_mr) * 100:.1f} %, method {(n - nometh) / n * 100:.1f} %")
    mean_pass = 449.0          # O1 power_budget.py contact statistics: mean pass 449 s
    for setup in (60.0, 120.0):
        k = int((mean_pass - setup) // image_dump_s())
        print(f"  P2.5 images per mean pass ({mean_pass:.0f} s) with {setup:.0f} s of acquisition and housekeeping:"
              f" {k}; time left {(mean_pass - setup) - k * image_dump_s():.0f} s")
    base, mod, add, dele = 180, 12, 3, 2
    print(f"  P2.7 volatility: ({mod}+{add}+{dele})/{base} = {100 * (mod + add + dele) / base:.1f} %")
    md = _v("subsystems/prop.yaml:sc_dry_mass_kg")
    isp = _v("subsystems/prop.yaml:isp_s")
    print(f"  P2.8 propellant at which SR-DV-001 just fails: {md * (math.exp(65.76 / (isp * G0)) - 1):.4f} kg")


if __name__ == "__main__":
    main()
