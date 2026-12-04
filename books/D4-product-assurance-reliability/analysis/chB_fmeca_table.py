#!/usr/bin/env python3
"""D4 Appendix B -- prints the EOSAT-1 FMECA worksheet summary (from analysis/ch05_fmeca.py) and the
critical-item list (from analysis/ch15_ncr_cil.py) as Markdown tables, so the appendix is generated
from the same data as Chapters 5 and 15.  Run: python3 analysis/chB_fmeca_table.py [--json]"""
from __future__ import annotations
import contextlib, io, json, sys
from pathlib import Path
sys.dont_write_bytecode = True  # no __pycache__ outside the volume (review 2026-12-03)
sys.path.insert(0, str(Path(__file__).resolve().parent))
with contextlib.redirect_stdout(io.StringIO()):
    import ch05_fmeca as fm                 # noqa: E402
    import ch15_ncr_cil as cl               # noqa: E402

def det_text(d):
    out = []
    for r in d:
        k = r[0]
        if k == "fdir": out.append(f"FDIR {r[1]} {r[2]:g}")
        elif k == "s12": out.append(f"S12 0x{r[1]:04X}")
        elif k == "s19": out.append(f"S19 ea {r[1]}")
        elif k == "prop": out.append(f"prop fault {r[1]}")
        elif k == "ttc": out.append(f"ttc.yaml {r[1]}")
        elif k == "tm": out.append(f"ground: TM {r[1]}")
        else: out.append(str(r))
    return "; ".join(out) if out else "none on board"

FINAL = {"D4-DR-51": "D4-DR-02", "D4-DR-52": "D4-DR-04", "D4-DR-53": "D4-DR-05", "D4-DR-61": "D4-DR-06"}   # Appendix F, Table F.3
def fin(t):
    for a, b in FINAL.items(): t = t.replace(a, b)
    return t
rows = fm.table
summary = dict(n=len(rows), critical=sum(t["critical"] for t in rows), spf=sum(t["spf"] for t in rows),
               cat1=sum(t["sev"] == 1 for t in rows))

def main():
    if "--json" in sys.argv:
        print(json.dumps(dict(summary=summary, rows=rows), indent=1, default=str)); return
    print(summary)
    print("| ID | Item | Failure mode | Sev | P (3 y) | PN | CN | Crit | SPF | Detection | Compensating provision |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for t in rows:
        print(f"| {t['id']} | {t['item']} | {t['mode']} | {t['sev']} | {t['P']:.2e} | {t['PN']} | {t['CN']} | {'Y' if t['critical'] else '—'} | {'Y' if t['spf'] else '—'} | {det_text(t['det'])} | {fin(t['comp'])} |")
    print()
    print("| CIL id | Item | Basis | Close-out route | Closes |")
    print("|---|---|---|---|---|")
    for x in cl.cil:
        print(f"| {x['id']} | {x['item']} | {x['basis']} | {x['route']} | {x['closes']} |")


if __name__ == "__main__":
    main()
