#!/usr/bin/env python3
"""Cross-reference check: figures, tables, sections, worked examples, equations, files."""
import re
from pathlib import Path
VOL = Path(__file__).resolve().parents[1]; CH = VOL / "chapters"
files = sorted(CH.glob("*.md")); text = {f.name: f.read_text() for f in files}
allt = "\n".join(text.values())
out = []
figdef, tabdef, secdef, wedef, probdef = {}, {}, set(), set(), set()
for n, t in text.items():
    for m in re.finditer(r"!\[Figure ([A-Z0-9]+\.\d+)\]\(([^)]+)\)", t):
        figdef[m.group(1)] = (n, m.group(2))
        if not (VOL / m.group(2)).exists(): out.append(f"MISSING FILE {n}: {m.group(2)}")
        fid = m.group(1); slug = m.group(2)
        ch = fid.split(".")[0]
        if ch.isdigit() and f"fig_s8_{int(ch):02d}_{fid.split('.')[1]}_" not in slug: out.append(f"FIG NAME/NUMBER mismatch {n}: Figure {fid} -> {slug}")
        cap = re.search(r"\*\*Figure " + re.escape(fid) + r"\*\* — ", t)
        if not cap: out.append(f"NO CAPTION {n}: Figure {fid}")
    for m in re.finditer(r"^\*\*Table ([A-Z0-9]+\.\d+)\*\* — .*\n\n?\|", t, re.M): tabdef[m.group(1)] = n
    for m in re.finditer(r"^\*\*Table ([A-Z0-9]+\.\d+)\*\*", t, re.M):
        if m.group(1) not in tabdef: out.append(f"TABLE CAPTION not directly before a table {n}: {m.group(1)}")
        tabdef.setdefault(m.group(1), n)
    for m in re.finditer(r"^#{2,4} ([A-Z0-9]+(?:\.\d+)+)", t, re.M): secdef.add(m.group(1))
    for m in re.finditer(r"[Ww]orked [Ee]xample (\d+\.\d+)[ :—]", t): 
        if re.search(r"^#+ .*[Ww]orked [Ee]xample " + re.escape(m.group(1)), t, re.M): wedef.add(m.group(1))
    for m in re.finditer(r"^\*\*Worked [Ee]xample (\d+\.\d+)", t, re.M): wedef.add(m.group(1))
    for m in re.finditer(r"^(?:\*\*)?(\d+\.\d+)(?:\*\*)? ", t, re.M): probdef.add(m.group(1))
    for m in re.finditer(r"^\d+\. \*\*", t, re.M): pass
# order of first reference and numbering in sequence
for n, t in text.items():
    for kind, defs in (("Figure", figdef), ("Table", tabdef)):
        ids = [i for i, (v) in defs.items() if (v[0] if isinstance(v, tuple) else v) == n]
        def key(i): a, b = i.split("."); return (a, int(b))
        nums = sorted(ids, key=key)
        # sequential?
        by_ch = {}
        for i in nums: by_ch.setdefault(i.split(".")[0], []).append(int(i.split(".")[1]))
        for c, l in by_ch.items():
            if l != list(range(1, len(l) + 1)): out.append(f"{kind} numbering gap {n}: {c}.{l}")
        # first textual reference order (excluding the definition/caption lines)
        body = re.sub(r"!\[" + kind + r" [^\]]+\]\([^)]+\)|\*\*" + kind + r" [A-Z0-9.]+\*\*", "", t)
        first = {}
        for m in re.finditer(kind + r"s? ([A-Z0-9]+\.\d+)", body):
            first.setdefault(m.group(1), m.start())
        order = [i for i in sorted(first, key=first.get) if i in ids]
        if order != sorted(order, key=key): out.append(f"{kind} first-reference order {n}: {order}")
        for i in ids:
            if i not in first: out.append(f"{kind} {i} never referenced in text ({n})")
# dangling references across the book
for n, t in text.items():
    for m in re.finditer(r"Figures? ([A-Z0-9]+\.\d+)", t):
        if m.group(1) not in figdef: out.append(f"DANGLING Figure {m.group(1)} in {n}")
    for m in re.finditer(r"Tables? ([A-Z0-9]+\.\d+)", t):
        if m.group(1) not in tabdef: out.append(f"DANGLING Table {m.group(1)} in {n}")
    for m in re.finditer(r"(?:Section|§)\s?(\d+\.\d+(?:\.\d+)?)", t):
        s = m.group(1); pre = t[max(0, m.start()-40):m.start()]
        if re.search(r"(CCSDS|ECSS|manual|RR|ITU|YUEN|05_ttc|DSN|Article|\[)[^\]]*$", pre): continue
        if s not in secdef: out.append(f"DANGLING section {s} in {n}: …{pre[-30:]}")
    for m in re.finditer(r"[Ww]orked [Ee]xamples? (\d+\.\d+)", t):
        if m.group(1) not in wedef: out.append(f"DANGLING Worked example {m.group(1)} in {n}")
# figure files present but unused
used = {v[1].split("/")[-1] for v in figdef.values()}
for p in (VOL / "figures" / "out").glob("*.png"):
    if p.name not in used: out.append(f"UNUSED figure file {p.name}")
for p in (VOL / "figures" / "scripts").glob("*.py"):
    if not (VOL / "figures" / "out" / (p.stem + ".png")).exists(): out.append(f"script without png {p.name}")
print("\n".join(out) if out else "no cross-reference problems found")
print(f"figures {len(figdef)}, tables {len(tabdef)}, sections {len(secdef)}, worked examples {len(wedef)}")
