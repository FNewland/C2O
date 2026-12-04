"""Reviewer's format pass: chapter titles in title case, problem numbering N.M in every chapter,
one paragraph per problem and answer, and a uniform 'Sources cited in this chapter' section."""
import re
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
CH = VOL / "chapters"
TITLES = {9: "Ocean Colour from a Small Satellite",
          10: "Calibration: Pre-Flight, On-Board and Vicarious",
          11: "The Payload Data Chain and Compression",
          12: "Thermal, Structural and Contamination Interfaces",
          13: "Optical Assembly, Integration and Test",
          14: "Commissioning, In-Flight Performance and Hand-Over to Operations"}
VOLS = {"D1": "Concurrent Spacecraft Design", "D2": "Space Systems Engineering", "D3": "Space Environment",
        "D4": "Product Assurance and Reliability", "O1": "Spacecraft Mission Operations",
        "O2": "Signals from Orbit", "S1": "Spacecraft Structures", "S2": "Spacecraft Thermal Control",
        "S3": "Spacecraft Power Systems", "S4": "Attitude Determination and Control",
        "S5": "Orbit Determination, Control and Propulsion", "S6": "Onboard Computers and FPGAs",
        "S7": "Flight Software", "S8": "Spacecraft Communications", "V1": "Assembly, Integration and Test",
        "V2": "Launch Interfaces and Procurement", "L1": "Space Law, Licensing and Export", "P2": "RF Payloads"}
srcs = (VOL / "SOURCES.md").read_text(encoding="utf-8")
known = re.findall(r"^\d+\. \*\*([^*]+)\*\*", srcs, re.M)
for f in sorted(CH.glob("[01][0-9]_*.md")):
    ch = int(f.name[:2])
    if ch == 0: continue
    t = f.read_text(encoding="utf-8")
    if ch in TITLES:
        t = re.sub(r"^# Chapter \d+ — .*$", f"# Chapter {ch} — {TITLES[ch]}", t, count=1, flags=re.M)
    # split off the end matter
    i = t.index("\n## Problems")
    body, end = t[:i], t[i:]
    # remove an existing sources/references section
    j = re.search(r"\n(?:---\n\n)?## (?:Sources cited in this chapter|References)\n", end)
    old_src = ""
    if j:
        old_src = end[j.end():]
        end = end[:j.start()].rstrip() + "\n"
    # problem numbering
    end = re.sub(r"^(\d+)\. ", lambda m: f"**{ch}.{m.group(1)}** ", end, flags=re.M)
    # one paragraph per numbered entry
    lines = end.split("\n"); out = []
    for ln in lines:
        if re.match(rf"^\*\*{ch}\.\d+\*\*", ln) and out and out[-1].strip() != "":
            out.append("")
        out.append(ln)
    end = "\n".join(out)
    # sources-cited section
    text_all = body + end
    keys = []
    for k in re.findall(r"\[([A-Z][A-Za-z0-9.\-/ §;,]+?)\]", text_all):
        for part in re.split(r"[;,]\s*", k):
            part = part.strip().split(" ")[0]
            if part in known and part not in keys:
                keys.append(part)
    for k in re.findall(r"\b(" + "|".join(re.escape(x) for x in known) + r")\b", old_src):
        if k not in keys: keys.append(k)
    body_nc = re.sub(r"`[^`]*`", " ", body)
    vols = [v for v in VOLS if re.search(rf"(?<!block )(?<!blocks )(?<![–-])\b{v}\b(?![–-]\w)(?! block)", body_nc)]
    sec = "\n---\n\n## Sources cited in this chapter\n\n"
    sec += ", ".join(keys) + " (full entries, with URLs and the dates they were checked, in `SOURCES.md`)."
    if "EOSAT1_SERIES_BASELINE" in text_all:
        sec += " The editor's series baseline of shared EOSAT-1 values [EOSAT1_SERIES_BASELINE]."
    if vols:
        sec += " Volumes of this series cited by number: " + "; ".join(f"{v}, *{VOLS[v]}*" for v in vols) + "."
    m = re.search(r"EOSAT-1 configuration[^\n]*", old_src)
    if m:
        sec += " " + m.group(0).strip()
    else:
        sec += " EOSAT-1 configuration files and simulator models are cited where used."
    t = body + end.rstrip() + "\n" + sec + "\n"
    f.write_text(t, encoding="utf-8")
    print(f.name, len(keys), "keys;", ",".join(vols))
