"""Reviewer: scripted comparison of numbers in the chapter text with script output and NUMBERS_chNN.md.
For each chapter, every decimal number with >= 3 significant figures (or a decimal point) in the prose
is looked up among the values the chapter's scripts produced (JSON, output logs) at the printed
precision, and in the chapter's number log. Prints matched / unmatched with context."""
import re, json, sys, math, random
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]; AN = VOL/"analysis"
SCRIPTS = {1:["ch01_hk_data_rate"],2:["ch02_redundancy","ch02_trade_can_spw","ch02_bus_switchover_check"],
 3:["ch03_cpu_budget","ch03_processor_trade"],4:["ch04_boot_timeline"],5:["ch05_secded","ch05_memory_map","ch05_problems"],
 6:["ch06_can_load","ch06_problems"],7:["ch07_radiation","ch07_problems"],8:["ch08_mitigation","ch08_problems"],
 9:["ch09_clock_budget","ch09_cuc"],10:["ch10_fpga_trade"],11:["ch11_fpga_scrub","ch11_tmr_overhead"],
 12:["ch12_fpga_flow","ch12_problems"],13:["ch13_junction_temp","ch13_derating","ch13_parts_count","ch13_heat_telemetry","ch13_problems"],
 14:["ch14_injection_campaign","ch14_memory_check","ch14_test_levels","ch14_problems"]}
def nums_from_obj(o, acc):
    if isinstance(o, dict):
        for v in o.values(): nums_from_obj(v, acc)
    elif isinstance(o, (list, tuple)):
        for v in o[:5000]: nums_from_obj(v, acc)
    elif isinstance(o, bool): pass
    elif isinstance(o, (int, float)): acc.append(float(o))
    elif isinstance(o, str): acc.extend(parse_nums(o))
def parse_nums(s):
    out = []
    s = s.replace(" ", "").replace(" ", "")
    s = re.sub(r"(\d) (\d{3})(?!\d)", r"\1\2", s); s = re.sub(r"(\d) (\d{3})(?!\d)", r"\1\2", s)
    s = s.replace("−", "-").replace("×10", "e").replace("× 10", "e")
    for m in re.finditer(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", s):
        try: out.append(float(m.group(0)))
        except: pass
    return out
def known_for(ch):
    acc = []
    for stem in SCRIPTS[ch]:
        for f in list(AN.glob(stem + "*.json")) + list(AN.glob("results_" + stem.split("_",1)[0] + "*.json")):
            try: nums_from_obj(json.loads(f.read_text()), acc)
            except Exception: pass
        for f in [AN/f"{stem}_output.txt", AN/"_scratch/logs"/f"{stem}.py.log"]:
            if f.exists(): acc.extend(parse_nums(f.read_text()))
    if ch >= 9:
        for f in AN.glob(f"results_ch{ch:02d}*.json"): nums_from_obj(json.loads(f.read_text()), acc)
    nl = AN/f"NUMBERS_ch{ch:02d}.md"
    log = parse_nums(nl.read_text()) if nl.exists() else []
    return acc, log
def matches(x, dec, pool):
    tol = 0.5 * 10**(-dec) + 1e-12
    for v in pool:
        for s in (1, 100, 0.01, 1e3, 1e-3, 1e6, 1e-6, 1e9, 1e-9):
            if abs(abs(v)*s - x) <= tol * 1.0000001: return True
    return False
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
TXT = re.compile(r"(?<![\w.§])[-−]?(\d{1,3}(?:[  ]\d{3})+|\d+\.\d+|\d{3,})(?:\s?[×x]\s?10\^?\{?([-−]?\d+)\}?|e([-−]?\d+))?")
def main(sample=None):
    rows = []
    for ch in range(1, 15):
        f = next((VOL/"chapters").glob(f"{ch:02d}_*.md"))
        pool, log = known_for(ch)
        incode = False
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if line.startswith("```"): incode = not incode
            if incode or line.startswith("#") or line.startswith("![") : continue
            plain = re.sub(r"`[^`]*`", "", line)
            plain = plain.translate(SUP)
            plain = re.sub(r"\\times\s*10\^\{?(-?\d+)\}?", r"× 10^\1", plain).replace("$", "")
            plain = re.sub(r"\[[A-Z][A-Za-z0-9.\-]+(?:-\d+)?\]", "", plain)  # citation keys
            plain = re.sub(r"(Table|Figure|Chapter|§|Problem|example|SID|S6-DR-|E|H|R-OBC-|CTG-|0x)[\s-]?[\dA-F.]+", "", plain)
            plain = re.sub(r"\b(19|20)\d\d\b", "", plain)  # years
            for m in TXT.finditer(plain):
                t = m.group(1).replace(" ", "").replace(" ", "")
                x = float(t); dec = len(t.split(".")[1]) if "." in t else 0
                ex = m.group(2) or m.group(3)
                if ex: x *= 10**int(ex.replace("−", "-")); dec = dec - int(ex.replace("−","-"))
                ok_s = matches(x, dec, pool); ok_l = matches(x, dec, log)
                rows.append((ch, i, m.group(0), ok_s, ok_l, plain[max(0, m.start()-50):m.end()+40]))
    return rows
if __name__ == "__main__":
    rows = main()
    n = len(rows); ms = sum(r[3] for r in rows); ml = sum(r[4] for r in rows)
    print(f"{n} numeric tokens; matched to script output {ms}; to number log {ml}; neither {sum(1 for r in rows if not (r[3] or r[4]))}")
    for r in rows:
        if not (r[3] or r[4]): print(f"UNMATCHED ch{r[0]}:{r[1]} '{r[2]}' … {r[5]}")
