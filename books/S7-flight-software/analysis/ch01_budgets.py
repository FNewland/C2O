#!/usr/bin/env python3
"""S7 Chapter 1 -- first OBSW budgets for EOSAT-1.

Worked examples 1.1 (function allocation counts), 1.2 (CPU, RAM and
non-volatile memory budget) and 1.3 (housekeeping generation budget), plus
the numbers behind the chapter's problems and design-review findings
S7-DR-01 and S7-DR-02.

Every configuration value is read from sim/configs/eosat1/.  Values the
configuration does not define are labelled ASSUMPTION in the output and in
analysis/NUMBERS_ch01.md.  Writes ch01_budgets.json next to this script.
Stdlib + PyYAML.  Run: python3 ch01_budgets.py
"""
from __future__ import annotations
import json, math, collections
from pathlib import Path
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
def load(rel):
    with open(CFG / rel, encoding="utf-8") as fh:
        return yaml.safe_load(fh)

out: dict = {}
KiB, MiB, GiB = 1024, 1024**2, 1024**3

# ---------------------------------------------------------------- WE1.1
cat = load("commands/tc_catalog.yaml")["commands"]
pus = load("mcs/pus_services.yaml")["services"]
svc_counts = collections.Counter(c["service"] for c in cat)
svc_cfg = sorted(int(k[1:]) for k in pus)
svc_tc = sorted(svc_counts)
only_reports = sorted(set(svc_cfg) - set(svc_tc))
unknown = sorted(set(svc_tc) - set(svc_cfg))
grp = {"HEATER": "TCS", "ST1": "AOCS", "ST2": "AOCS", "ST": "AOCS", "RW": "AOCS",
       "MTQ": "AOCS", "FPA": "PAYLOAD", "SYS": "OBC"}
s8 = collections.Counter(grp.get(c["name"].split("_")[0], c["name"].split("_")[0])
                         for c in cat if c["service"] == 8)
out["WE1_1"] = {"tc_total": len(cat), "per_service": dict(sorted(svc_counts.items())),
                "services_configured": svc_cfg, "services_without_tc": only_reports,
                "tc_services_not_configured": unknown,
                "s8_functions_by_subsystem": dict(s8.most_common()),
                "s8_total": sum(s8.values()),
                "check_every_service_one_owner": (not unknown) and len(svc_cfg) == 15}

# ---------------------------------------------------------------- WE1.2 CPU
obdh = load("subsystems/obdh.yaml")
U0 = obdh["cpu_baseline_pct"]
mode_offset = {"NOMINAL": 0, "SAFE": -10, "EMERGENCY": 20}   # obdh_basic.py mode_load
sigma = 2.0                                                  # obdh_basic.py gauss(0, 2.0)
policy = {"PDR": 50, "CDR": 25, "launch": 10}                # E-9 [ASSUMPTION]
cpu = {}
for m, d in mode_offset.items():
    u = U0 + d
    u3 = u + 3 * sigma
    cpu[m] = {"load_pct": u, "load_3sigma_pct": u3, "margin_pct": 100 - u,
              "margin_3sigma_pct": 100 - u3,
              "meets": {p: (100 - u3) >= v for p, v in policy.items()}}
out["WE1_2_cpu"] = {"baseline_pct": U0, "yellow_pct": 85, "red_pct": 98,
                    "margin_to_yellow_pts": 85 - U0, "per_mode": cpu, "policy_E9": policy,
                    "max_load_meeting_PDR_pct": 100 - policy["PDR"]}

# ---------------------------------------------------------------- WE1.2 RAM
mm = load("memory/memory_map.yaml")
reg = {r["name"]: r for r in mm["regions"]}
TC_FRAME_MAX = 1024           # CCSDS 232.0-B-4 4.1.2.7
TC_PKT_MAX = TC_FRAME_MAX - 5 - 2   # frame header 5, FECF 2
slot = TC_PKT_MAX + 8         # stored TC + 8-octet time tag/ID [ASSUMPTION]
n_par = len(load("telemetry/parameters.yaml")["parameters"])
ram_items = [
    ("Application image copy (code + data)", reg["app_a"]["size"], "C", "memory_map.yaml app_a.size"),
    ("RTEMS kernel, workspace and C library heap", 2 * MiB, "A", "ASSUMPTION 2 MiB"),
    ("Task stacks: 12 tasks x 32 KiB", 12 * 32 * KiB, "A", "ASSUMPTION 12 tasks, 32 KiB each"),
    ("S11 schedule: 256 slots x max TC", pus["s11"]["max_commands"] * slot, "C", "pus_services s11.max_commands; TC packet <= 1017 octets"),
    ("S18 OBCPs: 16 x 32 steps x max TC", pus["s18"]["max_procedures"] * pus["s18"]["max_steps_per_procedure"] * slot, "C", "pus_services s18"),
    ("S19 rules: 32 x max TC", pus["s19"]["max_rules"] * slot, "C", "pus_services s19.max_rules"),
    ("S12 definitions: 64 x 64 octets", pus["s12"]["max_definitions"] * 64, "A", "64-octet record ASSUMPTION"),
    ("S5 event log: 500 x 64 octets", pus["s5"]["max_log_entries"] * 64, "A", "64-octet entry ASSUMPTION"),
    ("Parameter pool: %d x 16 octets" % n_par, n_par * 16, "A", "parameters.yaml count; 16 octets each ASSUMPTION"),
    ("TM frame output queue: 64 x 1115", 64 * 1115, "A", "rfsim.yaml frame length; 64-frame queue ASSUMPTION"),
    ("TC input buffers: 16 x 1024", 16 * TC_FRAME_MAX, "A", "16-frame buffer ASSUMPTION"),
    ("Scratch RAM window (S6)", reg["scratch_ram"]["size"], "C", "memory_map.yaml scratch_ram.size"),
]
ram_total = sum(b for _, b, _, _ in ram_items)
RAM = 256 * MiB
out["WE1_2_ram"] = {"items": [{"item": n, "bytes": b, "label": l, "basis": s} for n, b, l, s in ram_items],
                    "total_bytes": ram_total, "total_MiB": round(ram_total / MiB, 2),
                    "capacity_MiB": 256, "used_pct": round(100 * ram_total / RAM, 2),
                    "margin_pct": round(100 - 100 * ram_total / RAM, 2),
                    "check_assumed_share_pct": round(100 * sum(b for _, b, l, _ in ram_items if l == "A") / ram_total, 1)}

kern = 2 * MiB
out["WE1_2_ram"]["kernel_growth_factor_to_PDR_limit"] = round((0.5 * RAM - (ram_total - kern)) / kern, 1)
dbl = ram_total + sum(b for _, b, l, _ in ram_items if l == "A")
out["WE1_2_ram"]["assumed_doubled_pct_of_RAM"] = round(100 * dbl / RAM, 2)
out["WE1_2_ram"]["stored_command_tables_bytes"] = sum(b for n, b, _, _ in ram_items if n.startswith(("S11", "S18", "S19")))

# ---------------------------------------------------------------- WE1.2 NV
stores = pus["s15"]["stores"] if "stores" in pus["s15"] else None
if stores is None:
    raise SystemExit("s15 stores not found")
st_items = [(v["name"], v["capacity_bytes"]) for v in (stores.values() if isinstance(stores, dict) else stores)]
nv_items = [("app_a image", reg["app_a"]["size"]), ("app_b image", reg["app_b"]["size"]),
            ("config store", reg["config"]["size"])] + st_items
nv_total = sum(b for _, b in nv_items)
FLASH = 2 * GiB
out["WE1_2_nv"] = {"items": [{"item": n, "bytes": b} for n, b in nv_items], "total_bytes": nv_total,
                   "total_MiB": round(nv_total / MiB, 2), "stores_MiB": round(sum(b for _, b in st_items) / MiB, 2),
                   "used_pct_of_2GiB": round(100 * nv_total / FLASH, 3),
                   "boot_prom_KiB": (reg["boot_rom"]["size"] + reg["boot_backup"]["size"]) // KiB,
                   "check_flash_decimal_2e9_pct": round(100 * nv_total / 2e9, 3)}

# ---------------------------------------------------------------- WE1.3 HK
base = json.load(open(HERE / "00_baseline_check.json"))
per = {d["sid"]: d for d in base["per_sid"]}
gen = sum(d["bps"] for d in per.values())
# independent route: recompute from octets and intervals
gen2 = sum(d["packet_octets"] * 8 / d["interval_s"] for d in per.values())
OVH = (1115 / 1107) * (255 / 223)
boot = per[1]["bps"] + per[11]["bps"]
rung = {"SAFE": 1000, "LOW": 16000, "HIGH": 128000}
hk = {"all_sids_bps": round(gen, 1), "all_sids_bps_route2": round(gen2, 1),
      "channel_bps": round(gen * OVH, 1), "overhead_factor": round(OVH, 4),
      "duty_pct": {k: round(100 * gen * OVH / v, 2) for k, v in rung.items()},
      "boot_set_bps": round(boot, 1), "boot_channel_bps": round(boot * OVH, 1),
      "boot_duty_SAFE_pct": round(100 * boot * OVH / 1000, 1),
      "largest_sid": max(per.values(), key=lambda d: d["bps"])["sid"],
      "sid1_share_pct": round(100 * per[1]["bps"] / gen, 1)}
# problem 1.3: AOCS (SID 2) at 1 s
g13 = gen - per[2]["bps"] + per[2]["packet_octets"] * 8 / 1.0
hk["P1_3_sid2_at_1s_bps"] = round(g13, 1)
hk["P1_3_channel_bps"] = round(g13 * OVH, 1)
hk["P1_3_duty_LOW_pct"] = round(100 * g13 * OVH / 16000, 2)
# problem 1.4: which SIDs fit SAFE with boot set
spare_gen = (1000 - boot * OVH) / OVH
fit = [s for s, d in per.items() if s not in (1, 11) and d["bps"] <= spare_gen]
hk["P1_4_spare_generation_bps"] = round(spare_gen, 1)
hk["P1_4_sids_that_fit"] = fit
hk["P1_4_duty_with_fit_pct"] = round(100 * (boot + sum(per[s]["bps"] for s in fit)) * OVH / 1000, 1)
# S7-DR-01: manual section 5 table vs configuration
man = {"NOMINAL": 256 * 8 * 1.0, "SAFE": 128 * 8 * 0.1, "BOOTLOADER": 64 * 8 * 0.01}
hk["DR01_manual_bps"] = man
hk["DR01_config_beacon_bps"] = round(per[11]["bps"], 2)
hk["DR01_config_beacon_octets"] = per[11]["packet_octets"]
hk["DR01_nominal_diff_pct"] = round(100 * (man["NOMINAL"] - gen) / gen, 1)
out["WE1_3_hk"] = hk

# problem 1.5: NV for two images + config + four stores in a 4 MiB-aligned layout
out["P1_5"] = {"bytes": nv_total, "MiB": round(nv_total / MiB, 2)}

# problem 1.6: baseline load that lets EMERGENCY meet the PDR step at +3 sigma
out["P1_6_max_baseline_pct"] = 100 - policy["PDR"] - mode_offset["EMERGENCY"] - 3 * sigma
# problem 1.7: S11 + S18 + S19 tables with 72-octet slots (64-octet typical TC + 8) instead of worst case
small = 64 + 8
n_slots = pus["s11"]["max_commands"] + pus["s18"]["max_procedures"] * pus["s18"]["max_steps_per_procedure"] + pus["s19"]["max_rules"]
out["P1_7"] = {"slots": n_slots, "worst_case_bytes": n_slots * slot, "typical_bytes": n_slots * small,
               "saving_bytes": n_slots * (slot - small), "saving_pct_of_total": round(100 * n_slots * (slot - small) / ram_total, 1)}
(HERE / "ch01_budgets.json").write_text(json.dumps(out, indent=1))
for k, v in out.items():
    print(k, json.dumps(v)[:900])
