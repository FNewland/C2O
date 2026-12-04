#!/usr/bin/env python3
"""Ch. 6 -- PUS-C core services: acceptance trace, HK packing, database consistency.

WE6.1  Flies the real simulator engine (sim/packages/smo-simulator, GPL-3.0, run as a
       reference model, not reused) with the OBC in the application image and mission
       phase 6, and sends:
         (a) TTC_SET_DATA_RATE(rate=0x01 HIGH), S8 func 65, with the antenna stowed;
         (b) the same TC[17,1] twice more: once with its packet CRC corrupted, once
             addressed to an APID the spacecraft does not own;
       and decodes every TM packet the engine queues (service, subtype, request id,
       failure code, failure notice).
WE6.2  Re-packs HK structure SID 2 (AOCS) with bit-level fields for booleans and small
       enumerations, from the ranges documented in telemetry/parameters.yaml.
       Second route: the octet count of the existing packing is rebuilt with the
       simulator's TMBuilder.
       Also lists every S12 monitoring limit that lies outside the range the HK packing
       of the same parameter can represent.
WE6.3  Database consistency: tc_catalog.yaml vs xtce/eosat1.xml (commands), parameters.yaml
       vs XTCE parameters, HK structures vs XTCE containers, S12/S19/OBCP references.

Run: python3 ch06_pus_core.py -> ch06_pus_core.json
"""
from __future__ import annotations

import json
import os
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
for p in ("smo-common", "smo-simulator", "smo-rfsim"):
    sys.path.insert(0, str(REPO / f"sim/packages/{p}/src"))
os.environ.setdefault("SMO_DUMP_DIR", str(HERE / "_dumps" / "ch06"))  # inside the volume


def load(rel):
    return yaml.safe_load((CFG / rel).read_text(encoding="utf-8"))


R: dict = {}

# =============================================================== WE6.1 acceptance trace
import logging  # noqa: E402
logging.disable(logging.CRITICAL)
from smo_simulator.engine import SimulationEngine  # noqa: E402
from smo_common.protocol.ecss_packet import build_tc_packet, decommutate_packet  # noqa: E402

eng = SimulationEngine(CFG)
eng._spacecraft_phase = 6
eng.subsystems["obdh"]._state.sw_image = 1
eng.tm_builder.set_apid(1)                      # application APID (mission.yaml)
captured: list[bytes] = []
orig = eng._enqueue_tm


def tap(pkt):
    captured.append(bytes(pkt))
    return orig(pkt)


eng._enqueue_tm = tap
eng._tick_once(1.0)


def decode_s1(pkt):
    d = decommutate_packet(pkt)
    svc, sub = d.secondary.service, d.secondary.subtype
    out = {"svc": svc, "sub": sub, "octets": len(pkt), "apid": d.primary.apid}
    f = d.data_field
    if svc == 1:
        if sub in (1, 7):
            rid = struct.unpack(">I", f[:4])[0]
            out.update(request_id=f"0x{rid:08X}", rid_seq=rid & 0x3FFF, rid_apid=rid >> 14,
                       rid_width=4)
        elif sub in (2, 8):
            rid, code = struct.unpack(">IH", f[:6])
            notice = f[7:7 + f[6]].decode("utf-8", "replace") if len(f) > 6 else ""
            out.update(request_id=f"0x{rid:08X}", rid_seq=rid & 0x3FFF, code=f"0x{code:04X}",
                       notice=notice, rid_width=4)
        elif sub == 3:
            out.update(request_id=f"0x{struct.unpack('>H', f[:2])[0]:04X}", rid_width=2)
        elif sub == 4:
            rid, code = struct.unpack(">HH", f[:4])
            out.update(request_id=f"0x{rid:04X}", code=f"0x{code:04X}", rid_width=2)
    elif svc == 5:
        eid = struct.unpack(">H", f[:2])[0]
        n = f[7]
        out.update(event=f"0x{eid:04X}", text=f[8:8 + n].decode("ascii", "replace"))
    out["sec_hdr_octet0"] = f"0x{pkt[6]:02X}"
    return out


def send(raw, label):
    captured.clear()
    eng._dispatch_tc(raw)          # on-board path after the link layer (engine._dispatch_tc)
    trace = [decode_s1(p) for p in captured
             if decommutate_packet(p) and decommutate_packet(p).secondary.service in (1, 5)]
    return {"label": label, "tc_hex": raw.hex(" ").upper(), "tm": trace}


ttc = eng.subsystems["ttc"]
ant = getattr(getattr(ttc, "_state", None), "antenna_deployed", None)
R["we61_antenna_deployed_before"] = ant
eng.subsystems["eps"]._state.power_lines["ttc_tx"] = True   # transmitter line on
ttc_state = eng.subsystems["ttc"]._state
ttc_state.beacon_mode = False                   # application running: beacon rung released
ttc_state.antenna_deployed = False              # the case of the example: antenna still stowed
eng._tick_once(1.0)
R["we61_ttc_tx_line_on"] = True
R["we61_beacon_mode"] = ttc_state.beacon_mode
R["we61_antenna_deployed"] = ttc_state.antenna_deployed
tc_a = build_tc_packet(1, 8, 1, bytes([65, 0x01]), seq_count=42)
R["we61_a"] = send(tc_a, "TTC_SET_DATA_RATE(HIGH), antenna stowed")
tc_b = bytearray(build_tc_packet(1, 17, 1, b"", seq_count=43))
tc_b[-1] ^= 0xFF
R["we61_b"] = send(bytes(tc_b), "TC[17,1] with corrupted packet CRC")
tc_c = build_tc_packet(0x3F, 17, 1, b"", seq_count=44)
R["we61_c"] = send(tc_c, "TC[17,1] addressed to APID 0x03F")
R["we61_crc_checked_at_acceptance"] = not any(t["sub"] == 1 for t in R["we61_b"]["tm"] if t["svc"] == 1)
R["we61_apid_checked_at_acceptance"] = not any(t["sub"] == 1 for t in R["we61_c"]["tm"] if t["svc"] == 1)

# =============================================================== WE6.2 SID 2 re-pack
hk = load("telemetry/hk_structures.yaml")["structures"]
P = {int(p["id"]) if isinstance(p["id"], int) else int(str(p["id"]), 0): p
     for p in load("telemetry/parameters.yaml")["parameters"]}
sid2 = next(s for s in hk if s["sid"] == 2)
FMT_BITS = {"B": 8, "b": 8, "H": 16, "h": 16, "I": 32, "i": 32, "f": 32, "d": 64}
# Bit widths from documented ranges (parameters.yaml descriptions; aocs_mode_codes.yaml).
modes = load("aocs/aocs_mode_codes.yaml")
mode_count = len(modes.get("modes", modes)) if isinstance(modes, (dict, list)) else 16


def needed_bits(pid, name, desc):
    d = (desc or "").lower()
    if any(k in name for k in ("_enabled", "_valid", "pointing_limits_valid", "mode_demoted",
                               "fine_degraded", "desat_inhibit", "desat_ineffective",
                               "wheels_commissioned", "gyro_saturated")):
        return 1, "boolean"
    if name.endswith("st1_status") or name.endswith("st2_status"):
        return 3, "enum 0-4"
    if name.endswith("st_selected"):
        return 2, "enum 1-2"
    if name.endswith("gps_fix") or name.endswith("attitude_source"):
        return 2, "enum 0-3 / 0-2"
    if name.endswith("gyro_units_on"):
        return 2, "count 0-3"
    if name.endswith("gyro_units_mask"):
        return 3, "3-bit mask"
    if name in ("aocs.mode", "aocs.commanded_mode"):
        return max(1, (mode_count - 1).bit_length()), f"enum of {mode_count} modes"
    if name.endswith("submode"):
        return 4, "enum, <16 sub-modes [ASSUMPTION]"
    return None, ""


rows, now_bits, new_bits = [], 0, 0
for p in sid2["parameters"]:
    pid = p["param_id"]
    q = P.get(pid, {})
    nb = FMT_BITS[p["pack_format"]]
    bits, why = needed_bits(pid, q.get("name", ""), q.get("description", ""))
    now_bits += nb
    if bits is not None and p["pack_format"] in ("B", "b"):
        new_bits += bits
        rows.append({"param": f"0x{pid:04X}", "name": q.get("name"), "now": nb, "new": bits, "basis": why})
    else:
        new_bits += nb
pad_bits = (-new_bits) % 8
R["we62"] = {
    "n_params": len(sid2["parameters"]),
    "param_octets_now": now_bits // 8,
    "param_octets_new": (new_bits + pad_bits) // 8,
    "packet_octets_now": 19 + now_bits // 8,
    "packet_octets_new": 19 + (new_bits + pad_bits) // 8,
    "octets_saved": now_bits // 8 - (new_bits + pad_bits) // 8,
    "bps_saved": round((now_bits // 8 - (new_bits + pad_bits) // 8) * 8 / sid2["interval_s"], 1),
    "interval_s": sid2["interval_s"], "n_repacked": len(rows), "repacked": rows,
    "mode_count": mode_count,
}
from smo_common.telemetry.tm_builder import TMBuilder  # noqa: E402
tb = TMBuilder(apid=1, time_source=lambda: 0.0)
built = tb.build_hk_packet(2, {}, [(p["param_id"], p["pack_format"], p.get("scale", 1))
                                   for p in sid2["parameters"]])
R["we62"]["tmbuilder_packet_octets"] = len(built)
R["we62"]["tmbuilder_agrees"] = len(built) == R["we62"]["packet_octets_now"]
total_bps = sum((19 + sum(struct.calcsize(">" + q["pack_format"]) for q in s["parameters"])) * 8
                / s["interval_s"] for s in hk)
R["we62"]["share_of_all_hk_pct"] = round(100 * R["we62"]["bps_saved"] / total_bps, 2)

# S12 limits outside the representable range of the HK packing of the same parameter
RANGE = {"B": (0, 255), "b": (-128, 127), "H": (0, 65535), "h": (-32768, 32767),
         "I": (0, 2**32 - 1), "i": (-2**31, 2**31 - 1)}
packing = {}
for s in hk:
    for p in s["parameters"]:
        if p["pack_format"] in RANGE:
            lo, hi = RANGE[p["pack_format"]]
            sc = p.get("scale", 1)
            packing.setdefault(p["param_id"], []).append((s["sid"], lo / sc, hi / sc))
s12 = load("monitoring/s12_definitions.yaml")["s12_definitions"]
outside = []
for i, d in enumerate(s12):
    for sid, lo, hi in packing.get(d["param_id"], []):
        if d["check_type"] == 0 and (d["low_limit"] < lo - 1e-9 or d["high_limit"] > hi + 1e-9):
            # report only when the crossing side is reachable on board (limit inside physics)
            outside.append({"mon": i, "name": d["name"], "param": f"0x{d['param_id']:04X}",
                            "limits": [d["low_limit"], d["high_limit"]], "sid": sid,
                            "hk_range": [round(lo, 6), round(hi, 6)]})
R["s12_vs_hk_range"] = outside

# =============================================================== WE6.3 database consistency
tc = load("commands/tc_catalog.yaml")["commands"]
ns = {"x": "http://www.omg.org/spec/XTCE/20180204"}
root = ET.parse(CFG / "xtce/eosat1.xml").getroot()
xt_cmds = {e.get("name") for e in root.iter("{%s}MetaCommand" % ns["x"])}
xt_pars = {e.get("name") for e in root.iter("{%s}Parameter" % ns["x"])}
xt_cont = {e.get("name") for e in root.iter("{%s}SequenceContainer" % ns["x"])}
cat_names = {c["name"] for c in tc}
par_names = {p["name"].replace(".", "_") for p in P.values()}
hk_sids = sorted(s["sid"] for s in hk)
cont_sids = sorted(int(c.split("SID")[1]) for c in xt_cont if "SID" in c)
s19 = load("monitoring/s19_rules.yaml")["s19_rules"]
s12_pids = {d["param_id"] for d in s12}
ev = {int(e["id"]) if isinstance(e["id"], int) else int(str(e["id"]), 0)
      for e in load("events/event_catalog.yaml")["events"]}
funcs = {c.get("func_id") for c in tc if c["service"] == 8}
s19_bad = []
for r in s19:
    t = r["trigger"]
    if t["kind"] == "param" and t["id"] not in s12_pids:
        s19_bad.append((r["ea_id"], "param not monitored"))
    if t["kind"] == "event" and t["id"] not in ev:
        s19_bad.append((r["ea_id"], "event not catalogued"))
    if r["action_func_id"] not in funcs:
        s19_bad.append((r["ea_id"], "func not catalogued"))
obcp_funcs = []
for f in sorted((CFG / "obcp").glob("*.yaml")):
    for st in yaml.safe_load(f.read_text())["procedure"]["steps"]:
        if st.get("service") == 8 and st.get("func_id") not in funcs:
            obcp_funcs.append((f.name, st.get("func_id")))
hk_pids = {p["param_id"] for s in hk for p in s["parameters"]}
R["we63"] = {
    "tc_catalog": len(tc), "tc_service8": sum(1 for c in tc if c["service"] == 8),
    "xtce_metacommands": len(xt_cmds),
    "catalog_not_in_xtce": sorted(cat_names - xt_cmds),
    "xtce_not_in_catalog": sorted(xt_cmds - cat_names),
    "parameters_yaml": len(P), "xtce_parameters": len(xt_pars),
    "params_missing_in_xtce": len(par_names - xt_pars),
    "hk_sids": hk_sids, "xtce_hk_container_sids": cont_sids,
    "hk_sids_without_container": sorted(set(hk_sids) - set(cont_sids)),
    "hk_param_ids_not_in_parameters_yaml": sorted(f"0x{x:04X}" for x in hk_pids - set(P)),
    "s12_params_not_in_parameters_yaml": sorted(f"0x{x:04X}" for x in s12_pids - set(P)),
    "s19_reference_problems": s19_bad, "obcp_unknown_funcs": obcp_funcs,
    "s12_definitions": len(s12), "s19_rules": len(s19), "events": len(ev),
}

# figures quoted in the text
from smo_common.protocol.pus_services import FAILURE_CODES, FAILURE_REASON_MAX_BYTES  # noqa: E402
from smo_common.telemetry import tm_builder as _tmb  # noqa: E402
a = R["we61_a"]["tm"]
R["text_numbers"] = {
    "s1_nominal_octets": sum(t["octets"] for t in R["we61_b"]["tm"] if t["svc"] == 1),
    "s1_failure_octets_with_notice": a[2]["octets"],
    "s1_failure_octets_without_notice": 6 + 9 + 6 + 2,
    "s1_failure_max_octets": 6 + 9 + 6 + 1 + FAILURE_REASON_MAX_BYTES + 2,
    "failure_reason_max": FAILURE_REASON_MAX_BYTES,
    "event_aux_max": _tmb.EVENT_AUX_TEXT_MAX,
    "event_max_octets": 6 + 9 + 2 + 1 + 4 + 1 + _tmb.EVENT_AUX_TEXT_MAX + 2,
    "event_rejected_octets": a[3]["octets"],
    "failure_codes_n": len(FAILURE_CODES),
    "failure_codes": {f"0x{k:04X}": v for k, v in FAILURE_CODES.items()},
    "s8_funcs_used": R["we63"]["tc_service8"], "s8_func_space": 256,
    "refusal_plus_event_safe_s_raw": round((a[2]["octets"] + a[3]["octets"]) * 8 / 1000, 2),
    "refusal_plus_event_safe_s_coded": round((a[2]["octets"] + a[3]["octets"]) * 8 / 1000 * 1.1596, 2),
    "prob68_octets": 21 + 19 + (23 + 1 + 47) + a[3]["octets"],
}
(HERE / "ch06_pus_core.json").write_text(json.dumps(R, indent=2, default=str), encoding="utf-8")
print(json.dumps(R, indent=1, default=str)[:7000])
