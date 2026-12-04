"""Strict check of every number in each chapter summary against the JSON outputs of the analysis
scripts only (no markdown logs), at the printed precision."""
import json, re
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]; AN = VOL / "analysis"
import importlib.util
spec = importlib.util.spec_from_file_location("nc", VOL / "review/tools/number_check.py")
src = (VOL / "review/tools/number_check.py").read_text()
flat = None
exec(src.split("base = flat")[0])          # reuse flat(), md_numbers()
pool = []
for j in AN.glob("*.json"): pool += flat(json.load(open(j)), [])
NUM = re.compile(r"(?<![\w.])(−?\d{1,3}(?:[  ]\d{3})+(?:\.\d+)?|−?\d+\.\d+|−?\d{2,})(?![\w.])")
tot = ok = 0; miss = []
for ch in range(1, 15):
    f = next((VOL / "chapters").glob(f"{ch:02d}_*.md")); t = f.read_text(encoding="utf-8")
    s = t[t.index("## Summary"):t.index("## Problems")]
    s = re.sub(r"`[^`]*`|P1-DR-\d+|S2-DR-\d+|COM-\d+|X-\d+|A-\d+|H\d|Chapter \d+|Chapters \d+[^ ]*|\d{3} nm|\d{3}/\d{3}/\d{3}/\d{3}", " ", s)
    for m in NUM.finditer(s):
        v = m.group(1); x = float(v.replace("−", "-").replace(" ", "").replace(" ", ""))
        nd = len(v.split(".")[1]) if "." in v else 0; tol = 0.5 * 10 ** -nd + 1e-12
        tot += 1
        if any(abs(abs(p * k) - abs(x)) <= tol for p in pool for k in (1, 100, 1e3, 1e-3, 1e6)): ok += 1
        else: miss.append(f"ch{ch}: {v}  …{s[max(0,m.start()-50):m.end()+20].strip()}…")
print(f"summary numbers matched to script JSON: {ok}/{tot}")
print("\n".join(miss))
