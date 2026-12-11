#!/usr/bin/env python3
"""French typography of the house style (design/tools/i18n/STYLE_FR.md §7): narrow no-break space
(U+202F) inside guillemets and before ; ! ?, no-break space (U+00A0) before a colon, between a
number and its unit, and around the h of a time of day.

    python3 tools/fr_typography.py            # normalise every *.fr.md under winter2027 in place
    python3 tools/fr_typography.py --check

`fr_typo(text)` is also applied by the builders to every French string they write.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

NN, NB = " ", " "


def fr_typo(text: str) -> str:
    def fix(seg: str) -> str:
        seg = re.sub(r"«[  ]", "«" + NN, seg)
        seg = re.sub(r"[  ]»", NN + "»", seg)
        seg = re.sub(r"(?<=\S)[  ]([;!?])", NN + r"\1", seg)
        seg = re.sub(r"(?<=\S) :(?=\s|$|\*)", NB + ":", seg)
        seg = re.sub(r"(\d) h (\d\d)\b", r"\1" + NB + "h" + NB + r"\2", seg)
        seg = re.sub(r"(\d) h\b", r"\1" + NB + "h", seg)
        seg = re.sub(r"(\d) (%|Wh|kg|°)", r"\1" + NB + r"\2", seg)
        return seg
    # leave code spans, placeholders, HTML comments and URLs alone
    parts = re.split(r"(`[^`\n]*`|\{\{[^}]*\}\}|<!--.*?-->|https?://\S+)", text, flags=re.S)
    return "".join(p if i % 2 else fix(p) for i, p in enumerate(parts))


def main() -> int:
    here = Path(__file__).resolve().parents[1]
    bad = 0
    for p in sorted(here.rglob("*.fr.md")):
        if "build" in p.parts:
            continue
        s = p.read_text(encoding="utf-8")
        t = fr_typo(s)
        if s != t:
            bad += 1
            if "--check" not in sys.argv:
                p.write_text(t, encoding="utf-8")
    print(f"{bad} French files {'need' if '--check' in sys.argv else 'had'} typographic fixes")
    return 1 if bad and "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
