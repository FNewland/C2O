#!/usr/bin/env python3
"""S6 -- apply the final design-review numbering of Appendix E to the chapter files.

Default is a dry run that prints every change; pass --apply to rewrite the files.
Chapters 12-14, the appendices and the front and back matter already use the final IDs.
Mapping is per file because Chapter 5's provisional S6-DR-21/22 differ from the final 21/22.
"""
import re, sys
from pathlib import Path
CH = Path(__file__).resolve().parent.parent / "chapters"
MAP = {
    "05_memory_and_edac.md": {"21": "08", "22": "09", "23": "10", "24": "11"},
    "06_buses_and_interfaces.md": {"25": "02"},
    "07_radiation_and_electronics.md": {"26": "12"},
    "08_radiation_mitigation.md": {"27": "13", "28": "14", "29": "15", "26": "12", "25": "02", "21": "08"},
    "09_time_and_clocks.md": {"90": "16", "91": "17"},
    "10_fpga_technology.md": {"92": "18", "93": "19"},
    "11_fpga_radiation_design.md": {"93": "19", "92": "18"},
}
# cross-references to provisional numbers from other chapters
for f in ("01_obc_in_the_spacecraft.md", "02_obc_architectures.md", "03_processors.md", "04_inside_the_obc_board.md"):
    MAP[f] = {"21": "08", "22": "09", "25": "02", "26": "12", "27": "13", "28": "14", "29": "15",
              "90": "16", "91": "17", "92": "18", "93": "19"}
apply = "--apply" in sys.argv
for fname, m in MAP.items():
    p = CH / fname
    if not p.exists():
        continue
    s = p.read_text(encoding="utf-8")
    new = re.sub(r"S6-DR-(\d\d)\b", lambda x: "S6-DR-" + m.get(x.group(1), x.group(1)), s)
    n = sum(1 for a, b in zip(re.findall(r"S6-DR-\d\d", s), re.findall(r"S6-DR-\d\d", new)) if a != b)
    print(f"{fname}: {n} identifiers {'changed' if apply else 'would change'}")
    if apply and n:
        p.write_text(new, encoding="utf-8")
