"""Chapter 7 numbers: COM-001 converted to an automated test procedure (canonical runner steps),
static audit of the 73 EOSAT-1 procedures, AIT (test-mode) limit set check, archive sizing.

Run:  python3 books/V1-assembly-integration-test/analysis/ch07_egse.py
The procedure audit is run with its output redirected into analysis/out_v1b/ (the tool's default
writes into sim/workspace/, which this volume must not touch).
"""
import re, sys, json
from pathlib import Path
from v1b_common import load, limit, Log, REPO, EOSAT1, OUT

L = Log(7, "ch07_egse.py", "EGSE and test software")
sys.path.insert(0, str(REPO / "sim" / "packages" / "smo-common" / "src"))
sys.path.insert(0, str(REPO / "sim" / "tools"))
from smo_common.procedures import markdown_steps  # noqa: E402

# ------------------------------------------------------------------ COM-001 conversion
text = (EOSAT1 / "procedures" / "commissioning" / "eps_checkout.md").read_text(encoding="utf-8")
steps, problems = markdown_steps(text)
n_cmd = sum(s["type"] == "command" for s in steps)
n_gng = sum(s["type"] == "go_nogo" for s in steps)
L.add("C7.1", "COM-001 steps extracted by the MCS markdown adapter (commands / GO-NO-GO)", f"{n_cmd} / {n_gng}", "",
      "smo_common.procedures.markdown_steps", f"adapter problems reported: {len(problems)}", "calculated")

body = text.split("## Procedure Steps")[1].split("## Off-Nominal")[0]
blocks = re.split(r"(?m)^### Step (\d+)", body)[1:]
params = load("telemetry/parameters.yaml")
pnames = {p["name"]: p["id"] for p in (params["parameters"] if isinstance(params, dict) else params)}
re_v = re.compile(r"\*\*Verify:\*\*\s*`([a-z_]+\.[a-z0-9_]+)`\s*\((0x[0-9A-Fa-f]+)\)\s*(.*)")
re_range = re.compile(r"in range \[([-\d.]+)\s*\w*,\s*([-\d.]+)\s*\w*\]\s*within (\d+)s")
re_cmp = re.compile(r"([<>]=?|=)\s*~?([-\d.]+)\s*(%|W|V)?\s*within (\d+)s")
# ground feasibility per step: G = on the bench with EGSE as is, S = needs a stimulus (solar array simulator), O = orbit only
feas = {1: "G", 2: "G", 3: "S", 4: "S", 5: "S", 6: "S", 7: "G"}
why = {3: "array output needs a solar array simulator (SAS) or illumination",
       4: "eclipse = SAS output to zero; SoC slope then follows the bench load",
       5: "eclipse exit = SAS restored", 6: "orbit-average balance = SAS run through an orbit profile"}
tlm, unparsed, nverify, feas_count = [], 0, 0, {"G": 0, "S": 0, "O": 0}
for i in range(0, len(blocks), 2):
    num, blk = int(blocks[i]), blocks[i + 1]
    for line in blk.splitlines():
        if not line.startswith("**Verify:**"):
            continue
        nverify += 1
        feas_count[feas[num]] += 1
        m = re_v.match(line)
        if not m:
            unparsed += 1
            continue
        name, pid, rest = m.groups()
        assert pnames.get(name) == int(pid, 16), (name, pid)
        r = re_range.search(rest)
        c = re_cmp.search(rest)
        if r:
            tlm.append({"type": "tlm_check", "parameter": name, "condition": ">=", "value": float(r.group(1)), "timeout_s": int(r.group(3)), "step": num})
            tlm.append({"type": "tlm_check", "parameter": name, "condition": "<=", "value": float(r.group(2)), "timeout_s": int(r.group(3)), "step": num})
        elif c:
            op = {"=": "=="}.get(c.group(1), c.group(1))
            tlm.append({"type": "tlm_check", "parameter": name, "condition": op, "value": float(c.group(2)), "timeout_s": int(c.group(4)), "step": num})
        else:
            unparsed += 1
L.add("C7.2", "Verify lines in COM-001", nverify, "", "eps_checkout.md", "count by regex on **Verify:**", fmt="{:d}")
L.add("C7.3", "Verify lines convertible to tlm_check steps / left as operator checks", f"{nverify-unparsed} / {unparsed}", "",
      "name-ID pairs all agree with telemetry/parameters.yaml", "sum = C7.2", "calculated")
L.add("C7.4", "tlm_check steps generated (a range gives two checks)", len(tlm), "", "C7.3", "–", fmt="{:d}")
L.add("C7.5", "COM-001 verifications on the bench as is / with a solar array simulator / orbit only",
      f"{feas_count['G']} / {feas_count['S']} / {feas_count['O']}", "", "step classification in this script", "sum = C7.2", "calculated")
(OUT / "com001_ait.json").write_text(json.dumps({"id": "AIT-EPS-001", "derived_from": "COM-001",
                                                 "steps": steps, "tlm_checks": tlm}, indent=1))

# ------------------------------------------------------------------ static audit of all procedures
import procedure_audit as pa  # noqa: E402
pa.OUT_DIR = OUT / "procedure_audit"
import contextlib, io
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    rc = pa.main()
summ = json.loads((pa.OUT_DIR / "procedure_audit.json").read_text())["summary"]
L.add("C7.6", "Procedures scanned / audit findings", f"{summ['n_procedures']} / {summ['n_findings']}", "",
      "sim/tools/procedure_audit.py (output redirected)", "procedure_index lists 73", "calculated")
L.add("C7.7", "TC catalogue entries / TM parameters / in HK / on demand",
      f"{summ['tc_catalog_entries']} / {summ['param_catalog_entries']} / {summ['hk_params']} / {summ['on_demand_params']}",
      "", "audit summary", "HK + on-demand ≤ catalogue", "calculated")

# ------------------------------------------------------------------ XTCE export consistency
import xml.etree.ElementTree as ET
ns = "{http://www.omg.org/spec/XTCE/20180204}"
xt = ET.parse(EOSAT1 / "xtce" / "eosat1.xml").getroot()
x_cmd = {m.get("name") for m in xt.iter(ns + "MetaCommand")}
cat_cmd = {c["name"] for c in load("commands/tc_catalog.yaml")["commands"]}
x_par = len(list(xt.iter(ns + "Parameter")))
x_hdr = sum(1 for p in xt.iter(ns + "Parameter") if p.get("name", "").startswith(("ccsds_", "pus_", "hk_")))
L.add("C7.14", "XTCE MetaCommands / catalogue commands / names in one but not the other", f"{len(x_cmd)} / {len(cat_cmd)} / {len(x_cmd ^ cat_cmd)}", "",
      "xtce/eosat1.xml; commands/tc_catalog.yaml", "set difference empty", "calculated")
L.add("C7.15", "XTCE Parameter elements / of which packet-header fields (CCSDS, PUS, SID)", f"{x_par} / {x_hdr}", "", "xtce/eosat1.xml", f"{x_par} − {x_hdr} = {x_par-x_hdr} vs {summ['param_catalog_entries']} in parameters.yaml", "calculated")

# ------------------------------------------------------------------ AIT limit set (V1-X15) against TVAC plateaus (NUMBERS H3)
bat = limit(0x0407); obc = limit(0x0406)
plate = {"battery": (-5.0, 32.0), "obc": (-22.6, 43.0)}
ait = {"battery": {"red_low": -10.0, "red_high": bat["red_high"]}, "obc": {"red_low": -25.0, "red_high": obc["red_high"]}}
flight = {"battery": bat, "obc": obc}
tol = 2.0  # K chamber control tolerance on a plateau [ASSUMPTION]
for k, (lo, hi) in plate.items():
    f = flight[k]; a = ait[k]
    L.add(f"C7.8{k[0]}", f"{k.upper()} cold plateau minus flight red-low / yellow-low", f"{lo-f['red_low']:+.1f} / {lo-f['yellow_low']:+.1f}", "K",
          f"plateau {lo} °C (H3); limits.yaml", "negative = alarm in flight limit set", "calculated")
    L.add(f"C7.9{k[0]}", f"{k.upper()} cold plateau margin to AIT red-low", lo - a["red_low"], "K",
          f"AIT red-low {a['red_low']} °C (V1-X15)", f"must exceed chamber tolerance {tol} K", fmt="{:+.1f}")
    L.add(f"C7.10{k[0]}", f"{k.upper()} hot plateau margin to flight yellow-high", f["yellow_high"] - hi, "K",
          f"plateau {hi} °C", "positive = no hot alarm", fmt="{:+.1f}")
# FPA decontamination
fpa = limit(0x0408)
L.add("C7.11", "FPA decontamination (+50 °C) above FPA red-high, expected alarm in TVAC bake", 50 - fpa["red_high"], "K",
      "tc_catalog; limits 0x0408", "same as C5.15", fmt="{:.1f}")

# ------------------------------------------------------------------ archive sizing for the TVAC campaign
rate_low = 16000.0   # bit/s ttc.yaml LOW tier, used as the umbilical TM rate [ASSUMPTION: umbilical carries the same frames]
hours = json.loads((OUT.parent / "ch10_tvac.json").read_text(encoding="utf-8"))["T.campaign_4cyc_h"]["value"]  # Ch. 10 chamber time (review 2026-12-03; was H4.8 104.7 h)
size_GB = rate_low / 8 * 3600 * hours / 1e9
L.add("C7.12", f"Raw TM archive for {hours:.0f} h of TVAC at 16 kbit/s", size_GB * 1000, "MB", "ttc.yaml LOW; ch10_tvac.json", f"16 000/8 B/s × {hours*3600:.0f} s", fmt="{:.0f}")
L.add("C7.13", "Same with HIGH tier 128 kbit/s throughout (upper bound)", size_GB * 8 * 1000, "MB", "×8", "–", fmt="{:.0f}")

# ------------------------------------------------------------------ problem answers
L.add("P7.6", "Archive for a 14-day campaign at 16 kbit/s, 3 copies", 16000 / 8 * 86400 * 14 * 3 / 1e9, "GB", "problem data", "–", fmt="{:.1f}")
L.write("The procedure audit ran on the configuration at the time of writing; rerunning after a configuration change "
        "may change C7.6 and C7.7.")
