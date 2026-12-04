"""Reviewer check: figure/table/equation numbering, references and figure files (S6 review)."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
CH = sorted((VOL/"chapters").glob("*.md"))
labels = {}
for p in CH:
    t = p.read_text()
    m = re.match(r"(\d+)_", p.name); n = int(m.group(1))
    # images
    for im in re.findall(r"!\[[^\]]*\]\(([^)]+)\)", t):
        if not (VOL/im).exists(): print("MISSING FILE", p.name, im)
    defs_f = re.findall(r"^\*\*Figure (\d+|[A-E])\.(\d+)\*\*", t, re.M)
    defs_t = re.findall(r"^\*\*Table (\d+|[A-E])\.(\d+)\*\*", t, re.M)
    for kind, defs in (("Figure", defs_f), ("Table", defs_t)):
        nums = [int(b) for a, b in defs]
        if nums != list(range(1, len(nums)+1)): print("NUMBERING", p.name, kind, defs)
        for a, b in defs: labels[(kind, a, b)] = p.name
        # order of first reference
        body = re.sub(r"^\*\*%s [^*]+\*\*.*$" % kind, "", t, flags=re.M)
        refs = re.findall(r"%ss? ((?:\d+|[A-E])\.\d+)" % kind, body)
        own = [r for r in refs if r.split(".")[0] == (defs[0][0] if defs else "?")]
        seen = []
        for r in own:
            if r not in seen: seen.append(r)
        expect = [f"{a}.{b}" for a, b in defs]
        if [s for s in seen if s in expect] != expect[:len([s for s in seen if s in expect])] or set(expect) - set(seen):
            print("ORDER/UNREF", p.name, kind, "first-ref order", seen, "defined", expect)
# global reference check
for p in CH:
    t = p.read_text()
    for kind in ("Figure", "Table"):
        for a, b in re.findall(r"%ss? (\d+|[A-E])\.(\d+)" % kind, t):
            if (kind, a, b) not in labels: print("DANGLING", p.name, kind, f"{a}.{b}")
    # equations
    eq_def = re.findall(r"\((\d+)\.(\d+)\)\s*\$\$|\\tag\{(\d+\.\d+)\}", t)
print("labels", len(labels))
