"""Structural checks for P1 chapters: figure/table/WE/equation numbering order,
cross-references to missing items, figure files present, heading format."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
CH = sorted((VOL / "chapters").glob("*.md"))
issues = []
defs = {"Figure": {}, "Table": {}, "WE": {}}
for f in CH:
    t = f.read_text(encoding="utf-8")
    m = re.match(r"(\d+)_", f.name)
    num = int(m.group(1))
    chap = str(num) if num < 90 else None
    # appendix letter
    if num >= 91 and num < 99:
        chap = "ABCDEF"[num - 91]
    # figure image lines
    for im in re.finditer(r"!\[([^\]]*)\]\(([^)]+)\)", t):
        p = VOL / im.group(2)
        if not p.exists():
            issues.append(f"{f.name}: missing figure file {im.group(2)}")
    # captions
    for kind in ("Figure", "Table"):
        caps = [m.group(1) for m in re.finditer(rf"^\*\*{kind} ([0-9A-F]+\.\d+)\*\* —", t, re.M)]
        for c in caps:
            defs[kind][c] = f.name
        if chap:
            want = [c for c in caps]
            nums = [int(c.split(".")[1]) for c in caps if c.split(".")[0] == chap]
            if nums != list(range(1, len(nums) + 1)):
                issues.append(f"{f.name}: {kind} captions out of sequence {caps}")
            wrong = [c for c in caps if c.split(".")[0] != chap]
            if wrong:
                issues.append(f"{f.name}: {kind} captions with wrong chapter {wrong}")
            # first reference order
            refs = []
            for r in re.finditer(rf"(?<!\*\*)(?<!!\[){kind}s? ({chap}\.\d+)", t):
                if r.group(1) not in refs:
                    refs.append(r.group(1))
            capsorder = [c for c in caps]
            firstref = [c for c in refs if c in capsorder]
            if firstref != sorted(firstref, key=lambda c: int(c.split('.')[1])):
                issues.append(f"{f.name}: {kind} first-reference order {firstref}")
            for c in capsorder:
                if c not in refs:
                    issues.append(f"{f.name}: {kind} {c} never referenced in text")
    wes = [m.group(1) for m in re.finditer(r"^###+ Worked [Ee]xample (\d+\.\d+)", t, re.M)]
    for w in wes:
        defs["WE"][w] = f.name
    if chap and chap.isdigit():
        n = [int(w.split(".")[1]) for w in wes]
        if n != list(range(1, len(n) + 1)):
            issues.append(f"{f.name}: worked examples out of sequence {wes}")
    # heading format
    if chap and chap.isdigit():
        h1 = re.findall(r"^# .*", t, re.M)
        if not h1 or not h1[0].startswith(f"# Chapter {chap} — "):
            issues.append(f"{f.name}: H1 {h1[:1]}")
        for h in re.findall(r"^## (.*)", t, re.M):
            if not re.match(rf"{chap}\.\d+ ", h) and h not in ("Learning outcomes", "Summary", "Problems", "Sources cited in this chapter"):
                issues.append(f"{f.name}: H2 '{h}'")
        for h in re.findall(r"^### (.*)", t, re.M):
            if not re.match(rf"{chap}\.\d+\.\d+ ", h) and not h.startswith("Worked Example"):
                issues.append(f"{f.name}: H3 '{h}'")
# cross references to nonexistent items
for f in CH:
    t = f.read_text(encoding="utf-8")
    for kind, pat in (("Figure", r"(?:Figure|Fig\.)s? ([0-9A-F]+\.\d+)"), ("Table", r"Tables? ([0-9A-F]+\.\d+)"),
                      ("WE", r"(?:WE|Worked [Ee]xample) ([0-9]+\.\d+)")):
        for r in re.finditer(pat, t):
            if r.group(1) not in defs[kind]:
                issues.append(f"{f.name}: reference to undefined {kind} {r.group(1)}")
    # 'and N.M' continuation, e.g. 'Tables 6.2 and 6.3'
    for r in re.finditer(r"(Figures|Tables) ([0-9]+\.\d+)(?:,? (?:and|to) ([0-9]+\.\d+))", t):
        k = r.group(1)[:-1]
        if r.group(3) not in defs[k]:
            issues.append(f"{f.name}: reference to undefined {k} {r.group(3)}")
# figure files without reference
outs = {p.name for p in (VOL / "figures" / "out").glob("*.png")}
used = set()
for f in CH:
    used |= set(re.findall(r"figures/out/([^)]+\.png)", f.read_text(encoding="utf-8")))
for o in sorted(outs - used):
    issues.append(f"unreferenced figure file {o}")
scripts = {p.stem for p in (VOL / "figures" / "scripts").glob("fig_*.py")}
for s in sorted(scripts):
    if s + ".png" not in used:
        issues.append(f"figure script {s} has no referenced output")
print("\n".join(issues) if issues else "no structural issues")
