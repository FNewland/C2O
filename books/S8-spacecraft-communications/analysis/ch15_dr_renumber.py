#!/usr/bin/env python3
"""Apply the final design-review identifiers of Appendix F (Table F.2) to Chapters 1-12
and their CHANGES logs. Dry run by default: prints each change. Use --apply to write.
The mapping is per file because provisional numbers collided between chapters."""
import re, sys
from pathlib import Path
VOL = Path(__file__).resolve().parents[1]
M912 = {"31": "11", "32": "12", "33": "01", "41": "10", "42": "13", "51": "14", "52": "15", "53": "16",
        "61": "17", "62": "18", "63": "19"}
MAP = {"01": {"11": "01"}, "02": {"21": "02", "22": "03", "23": "04"}, "03": {"31": "05"},
       "04": {"41": "06"}, "05": {"50": "07"}, "06": {}, "07": {"70": "08", "71": "09"},
       "08": {"80": "10", "41": "10"}, "09": M912, "10": M912, "11": M912, "12": M912}
apply = "--apply" in sys.argv
for ch, m in MAP.items():
    files = list((VOL/"chapters").glob(f"{ch}_*.md")) + [VOL/"analysis"/f"CHANGES_ch{ch}.md"]
    for f in files:
        if not f.exists(): continue
        s = f.read_text(encoding="utf-8")
        def sub(x):
            old = x.group(1)
            return f"S8-DR-{m[old]}" if old in m else x.group(0)
        n = re.sub(r"S8-DR-(\d\d)", sub, s)
        n = n.replace("(provisional)", "").replace(" (provisional number)", "") if apply else n
        if n != s:
            changed = sorted(set(re.findall(r"S8-DR-\d\d", s)))
            print(f"{f.name}: {changed} -> {sorted(set(re.findall(r'S8-DR-\d\d', n)))}")
            if apply: f.write_text(n, encoding="utf-8")
print("applied" if apply else "dry run (use --apply to write)")
