#!/usr/bin/env python3
"""Scripted number check for S8.
(1) every decimal number in analysis/NUMBERS_chNN.md must be reproduced (to its printed precision,
    allowing unit scalings) by some value in that chapter's fresh script outputs (or 00_baseline);
(2) every such number should also appear in the chapter text (or be marked as notes-only);
(3) every decimal number with a unit-like context in the chapter text is looked up in all outputs.
Writes review/numbers_check.txt."""
import re, json, glob
from pathlib import Path
VOL = Path(__file__).resolve().parents[1]; A = VOL / "analysis"
NUM = re.compile(r"(?<![\w.])[−-]?\d+(?:[  ]\d{3})*\.\d+(?:[eE][−-]?\d+)?")
def vals_from_text(t):
    out = []
    for m in re.finditer(r"-?\d+\.\d+(?:[eE][-+]?\d+)?|-?\d+(?:[eE][-+]?\d+)?", t):
        try: out.append(float(m.group()))
        except ValueError: pass
    return out
def load(ch):
    pats = [f"ch{ch}_*.json", f"ch{ch}_*.out", "00_baseline_check.out", "00_baseline_check.json"]
    v = []
    for p in pats:
        for f in A.glob(p): v += vals_from_text(f.read_text(errors="ignore"))
    for f in A.glob(f"ch{ch}_*.npz"): pass
    return set(round(x, 9) for x in v)
ALL = None
def norm(s): return float(s.replace("−", "-").replace(" ", "").replace(" ", ""))
def matches(x, dec, pool):
    tol = 0.5 * 10 ** (-dec) + 1e-9
    for sc in (1, 1e3, 1e-3, 1e6, 1e-6, 100, 0.01, 1e9, 1e-9):
        for s in (1, -1):
            t = s * x / sc
            for v in pool:
                if abs(v - t) <= tol / sc * (1 if sc >= 1 else 1) + 1e-12 and abs(v - t) <= abs(tol / sc): return True
    return False
def main():
    global ALL
    ALL = set()
    for f in list(A.glob("*.json")) + list(A.glob("*.out")): ALL |= set(round(x, 9) for x in vals_from_text(f.read_text(errors="ignore")))
    rep = []; tot = ok = intext = 0
    for nf in sorted(A.glob("NUMBERS_ch*.md")):
        ch = nf.stem[-2:]
        pool = load(ch)
        chap = next((VOL / "chapters").glob(f"{ch}_*.md")).read_text()
        chap_n = chap.replace(" ", "").replace(" ", "")
        miss, notext = [], []
        for line in nf.read_text().splitlines():
            if not line.startswith("|") or "---" in line: continue
            cells = line.split("|")
            body = "|".join(cells[1:4])  # quantity/value/unit columns
            for m in NUM.finditer(body):
                s = m.group(); x = norm(s); dec = len(s.split(".")[1].split("e")[0].split("E")[0])
                tot += 1
                if matches(x, dec, pool): ok += 1
                else: miss.append(s)
                if s.replace(" ", "").replace(" ", "").replace("−", "−") in chap_n or s.replace("−", "-") in chap_n: intext += 1
                else: notext.append(s)
        rep.append(f"ch{ch}: unmatched-in-outputs {len(miss)}: {' '.join(miss[:80])}")
        rep.append(f"ch{ch}: NUMBERS value not found verbatim in chapter text {len(notext)}: {' '.join(notext[:60])}")
    rep.insert(0, f"NUMBERS decimal values checked: {tot}; reproduced by fresh script output: {ok}; found verbatim in chapter text: {intext}")
    # text side
    tt = tm = 0; tmiss = {}
    for cf in sorted((VOL / "chapters").glob("[01][0-9]_*.md")):
        t = cf.read_text(); pool = load(cf.name[:2]) if cf.name[:2] != "00" else ALL
        t = re.sub(r"^\s*(- )?\[[A-Z0-9_]+\].*$", "", t, flags=re.M)  # reference lists
        for m in NUM.finditer(t):
            s = m.group(); x = norm(s); dec = len(s.split(".")[1].split("e")[0])
            ctx = t[max(0, m.start()-25):m.end()+12].replace("\n", " ")
            if re.search(r"(§|Table |Figure |Chapter |Problem |Example |Section |B-|G-|Rev\.|v\d|[0-9]\.[0-9]\.[0-9]|E\d|\d\.\d\.\d)", t[max(0,m.start()-9):m.end()+2]): continue
            tt += 1
            if matches(x, dec, pool): tm += 1
            else: tmiss.setdefault(cf.name, []).append(ctx)
    rep.append(f"\nChapter-text decimal numbers checked: {tt}; matched to that chapter's own script output (or 00_baseline): {tm}")
    for k, v in tmiss.items():
        rep.append(f"--- {k}: {len(v)} unmatched")
        rep += ["   " + c for c in v]
    (VOL / "review" / "numbers_check.txt").write_text("\n".join(rep) + "\n")
    print("\n".join(rep[:40]))
main()
