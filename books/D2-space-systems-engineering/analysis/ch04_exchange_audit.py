#!/usr/bin/env python3
"""D2 worked examples 4B and 4C: the functional chain numbers and the exchange loss audit.

4B  'acquire image -> store -> downlink' chain on EOSAT-1 (payload.yaml, ttc.yaml values).
4C  Which of the twelve fields of a D2 requirement record survive each SpaceCDF export
    (ReqIF 1.2, Capella, textual SysML v2, ECSS-E-TM-10-25). The carriage table is an audit of
    the exporter source code: every claim is tied to a code pattern the script asserts is
    present in design/packages/spacecdf-agents/.../exporters/. A stdlib-only ReqIF round trip
    of the Chapter 2 seed set then shows what string typing does to numbers and lists.

Usage: python3 ch04_exchange_audit.py
"""
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import ch02_requirements_metrics as rq  # noqa: E402

EXP = ROOT / "design" / "packages" / "spacecdf-agents" / "src" / "spacecdf_agents" / "exporters"

# ----------------------------------------------------------------------------- 4B
v = rq._v
img = v("subsystems/payload.yaml:image_size_mb")
store = v("subsystems/payload.yaml:total_storage_mb")
hi = v("subsystems/ttc.yaml:tm_rate_hi_bps")
lo = v("subsystems/ttc.yaml:tm_rate_lo_bps")
raw = v("subsystems/payload.yaml:data_rate_mbps")
print("4B  functional chain acquire -> store -> downlink")
print(f"  image {img} MiB; memory {store} MB -> {store / img:.0f} images")
print(f"  dump one image at HIGH {hi} bit/s: {img * 2**20 * 8 / hi:.1f} s; at LOW {lo} bit/s:"
      f" {img * 2**20 * 8 / lo:.0f} s ({img * 2**20 * 8 / lo / 60:.1f} min)")
px = v("subsystems/payload.yaml:pixels_across_track")
bits = v("subsystems/payload.yaml:bits_per_pixel")
bands = len(v("mission.yaml:payload.bands"))
lines = 2048          # commanded strip length, payload.yaml comment (not a config key)
frame_mb = px * bands * bits * lines / 8 / 1e6
print(f"  derived raw frame {px} px x {bands} bands x {bits} bit x {lines} lines = {frame_mb:.1f} MB"
      f" = {frame_mb / img:.1f} x the configured image_size_mb (payload.yaml records this gap)")
print(f"  raw readout {raw} Mbit/s / HIGH downlink {hi} bit/s = {raw * 1e6 / hi:.0f}")

# ----------------------------------------------------------------------------- 4C carriage audit
FIELDS = ["id", "text", "level", "parent", "rationale", "method", "owner", "tbd_flag",
          "tbd_close", "trace_key", "trace_op", "trace_value"]
# carried: 'Y' as a typed model element/attribute, 'S' as a string attribute, 'C' comment only, '-' lost
AUDIT = {
    "ReqIF 1.2 (reqif/adapter.py)": {
        "id": ("Y", "reqif/adapter.py", r"external_id"), "text": ("S", "reqif/adapter.py", r"code, text, rationale"),
        "level": ("S", "reqif/adapter.py", r"rationale, level"), "parent": ("Y", "reqif/adapter.py", r"SPEC-HIERARCHY"),
        "rationale": ("S", "reqif/adapter.py", r"code, text, rationale"),
        "method": ("S", "reqif/adapter.py", r"verification_method"), "owner": ("S", "reqif/adapter.py", r"owner seat"),
        "tbd_flag": ("S", "reqif/adapter.py", r"open-item flag"), "tbd_close": ("S", "reqif/adapter.py", r"open-item note"),
        "trace_key": ("S", "reqif/adapter.py", r"threshold_param_path"), "trace_op": ("S", "reqif/adapter.py", r"threshold_op"),
        "trace_value": ("S", "reqif/adapter.py", r"threshold_value"),
    },
    "Capella (capella/mapping.py)": {
        "id": ("Y", "capella/mapping.py", r'"identifier": code'), "text": ("Y", "capella/mapping.py", r'"text": text'),
        "level": ("S", "capella/mapping.py", r'"chapter_name": r.get\("level"\)'),
        "parent": ("Y", "capella/mapping.py", r"Requirements:Folder"),
        "rationale": ("S", "capella/mapping.py", r'"description": r.get\("rationale"\)'),
    },
    "SysML v2 text (sysmlv2/study.sysml.j2)": {
        "id": ("Y", "sysmlv2/study.sysml.j2", r"requirement \{\{ r.name \}\}"),
        "text": ("Y", "sysmlv2/study.sysml.j2", r"doc /\* \{\{ r.text \}\} \*/"),
        "parent": ("C", "sysmlv2/study.sysml.j2", r"// derived from \{\{ r.parent \}\}"),
    },
    "ECSS-E-TM-10-25 (ecss_10_25/exporter.py)": {
        "id": ("Y", "ecss_10_25/exporter.py", r'shortName=_short\(r.get\("code"\)'),
        "text": ("Y", "ecss_10_25/exporter.py", r'm.Definition\(iid=stable_iid\("reqdef"'),
        "level": ("Y", "ecss_10_25/exporter.py", r"RequirementsGroup\(iid=stable_iid\(\"reqgroup\""),
    },
}
print("\n4C  carriage of the 12 requirement fields (Y typed, S string, C comment, - lost)")
summary = {}
for fmt, d in AUDIT.items():
    for f, (kind, file, pat) in d.items():
        s = (EXP / file).read_text(encoding="utf-8")
        assert re.search(pat, s), (fmt, f, pat)
    row = [d.get(f, ("-",))[0] for f in FIELDS]
    kept = sum(1 for c in row if c in "YS")
    typed = sum(1 for c in row if c == "Y")
    summary[fmt] = (kept, typed, row)
    print(f"  {fmt:<42} " + " ".join(row) + f"   kept {kept}/12, as typed model data {typed}/12")
print("  fields: " + ", ".join(FIELDS))
print("  (every Y/S/C entry is backed by a code pattern asserted present in the exporter source)")

# ----------------------------------------------------------------------------- stdlib ReqIF round trip
NS = "http://www.omg.org/spec/ReqIF/20110401/reqif.xsd"


def record(r):
    t = r.get("trace") or {}
    return {"id": r["id"], "text": r["text"], "level": r["lvl"], "parent": r["parent"],
            "rationale": "", "method": r["method"], "owner": r["owner"], "tbd_flag": r["tbd"] or "",
            "tbd_close": r["tbd_close"] or "", "trace_key": t.get("key", t.get("fn", "")),
            "trace_op": t.get("op", ""), "trace_value": t.get("value", "")}


def to_reqif(recs, encode):
    root = ET.Element("REQ-IF", xmlns=NS)
    content = ET.SubElement(ET.SubElement(root, "CORE-CONTENT"), "REQ-IF-CONTENT")
    objs = ET.SubElement(content, "SPEC-OBJECTS")
    for rec in recs:
        so = ET.SubElement(objs, "SPEC-OBJECT", IDENTIFIER=rec["id"])
        vals = ET.SubElement(so, "VALUES")
        for f in FIELDS[1:]:
            ET.SubElement(vals, "ATTRIBUTE-VALUE-STRING", {"THE-VALUE": encode(rec[f]),
                                                           "DEFINITION": f})
    return ET.tostring(root, encoding="unicode")


def from_reqif(xml, decode):
    root = ET.fromstring(xml)
    out = []
    for so in root.iter(f"{{{NS}}}SPEC-OBJECT"):
        rec = {"id": so.get("IDENTIFIER")}
        for av in so.iter(f"{{{NS}}}ATTRIBUTE-VALUE-STRING"):
            rec[av.get("DEFINITION")] = decode(av.get("THE-VALUE"))
        out.append(rec)
    return out


recs = [record(r) for r in rq.REQS]
for label, enc, dec in (("str() encoding", str, lambda s: s),
                        ("JSON encoding", lambda x: json.dumps(x), json.loads)):
    back = from_reqif(to_reqif(recs, enc), dec)
    bad_fields = sum(1 for a, b in zip(recs, back) for f in FIELDS if a[f] != b[f])
    bad_recs = sum(1 for a, b in zip(recs, back) if any(a[f] != b[f] for f in FIELDS))
    print(f"  round trip of {len(recs)} requirements, {label}: {bad_fields} field values changed type or value"
          f" in {bad_recs} requirements")

# ----------------------------------------------------------------------------- problem answers
print("\nChapter 4 problem answers")
pl = v("subsystems/eps.yaml:payload_power_w")
print(f"  P4.3 imager current on the 5.0 V rail at {pl} W: {pl / 5.0:.2f} A; standby"
      f" {v('subsystems/eps.yaml:payload_standby_power_w') / 5.0:.2f} A")
setup_h, doc_h, mod_h = 300.0, 6.0, 2.0   # [ASSUMPTION] problem 4.6 data
print(f"  P4.6 break-even changes = setup / (document cost - model cost) = {setup_h:.0f}/({doc_h:.0f}-{mod_h:.0f})"
      f" = {setup_h / (doc_h - mod_h):.0f} changes")
for n_req, rate in ((47, 0.255), (200, 0.255)):
    print(f"        a {n_req}-requirement baseline at {100 * rate:.1f} % volatility over B-D gives"
          f" {n_req * rate:.0f} requirement changes; x3 artefacts touched each = {3 * n_req * rate:.0f} updates")
