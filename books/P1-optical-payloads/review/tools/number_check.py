"""Scripted number check: every decimal number with >= 3 significant digits in a chapter is
looked for (at its printed precision, also as a percentage or per-mille) among the values in the
analysis JSON files of that chapter, the baseline JSON, and the chapter's NUMBERS_chNN.md table.
Prints per-chapter counts and the unmatched numbers with context for manual review."""
import json, re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
AN = VOL / "analysis"

def flat(o, out):
    if isinstance(o, dict):
        for v in o.values(): flat(v, out)
    elif isinstance(o, (list, tuple)):
        for v in o: flat(v, out)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        out.append(float(o))
    elif isinstance(o, str):
        for m in re.findall(r"-?\d+\.?\d*(?:e-?\d+)?", o):
            try: out.append(float(m))
            except ValueError: pass
    return out

def md_numbers(p):
    t = p.read_text(encoding="utf-8").replace(" ", "").replace(" ", "")
    t = t.replace("−", "-")
    return [float(x) for x in re.findall(r"-?\d+\.\d+|-?\d{3,}", t)]

base = flat(json.load(open(AN / "00_baseline_check.json")), [])
NUMPAT = re.compile(r"(?<![\w.])(−?\d{1,3}(?:[  ]\d{3})+(?:\.\d+)?|−?\d+\.\d+|−?\d{3,})(?![\w.])")
def sig_ok(s):
    d = s.replace("−", "").replace(".", "").lstrip("0")
    return len(d) >= 3

def match(val, ndp, pool):
    tol = 0.5 * 10 ** (-ndp) + 1e-12
    for scale in (1, 100, 1000, 0.001, 1e-3 * 1e-3, 1e3 * 1e3, 1e6, 1e-6, 1/1000):
        for p in pool:
            if abs(abs(p * scale) - abs(val)) <= tol * (1 + 1e-9):
                return True
    return False

report = []
tot = totm = 0
only = sys.argv[1:]
for ch in range(1, 15):
    f = next((VOL / "chapters").glob(f"{ch:02d}_*.md"))
    if only and str(ch) not in only: continue
    pool = list(base)
    for j in AN.glob(f"ch{ch:02d}_*.json"):
        pool += flat(json.load(open(j)), [])
    nm = AN / f"NUMBERS_ch{ch:02d}.md"
    if nm.exists(): pool += md_numbers(nm)
    pool += md_numbers(VOL / "NUMBERS.md")
    text = f.read_text(encoding="utf-8")
    # drop problem-statement inputs? keep all; skip code spans, IDs and years
    text_nc = re.sub(r"`[^`]*`", " ", text)
    n = m = 0
    unmatched = []
    for line in text_nc.splitlines():
        if line.startswith("|---") or line.startswith("!["): continue
        for g in NUMPAT.finditer(line):
            s = g.group(1)
            if not sig_ok(s): continue
            v = float(s.replace("−", "-").replace(" ", "").replace(" ", ""))
            if 1900 <= v <= 2030 and "." not in s: continue   # years
            ndp = len(s.split(".")[1]) if "." in s else 0
            n += 1
            if match(v, ndp, pool): m += 1
            else:
                a = max(0, g.start() - 50); unmatched.append(f"  {s!r:>12}  …{line[a:g.end()+30].strip()}…")
    tot += n; totm += m
    report.append(f"Chapter {ch}: {m}/{n} numbers matched")
    report += unmatched
print("\n".join(report))
print(f"TOTAL matched {totm}/{tot}")
