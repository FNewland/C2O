#!/usr/bin/env python3
"""Rewrite worksheet ties (LW-x.y[/part], WB-…[/q]) from the November 2026 numbering to winter 2027.

    python3 design/scripts/apply_worksheet_renumbering.py video/storyboards            # report only
    python3 design/scripts/apply_worksheet_renumbering.py video/storyboards --write    # rewrite in place

Reads design/configs/worksheets/renumber_winter2027.yaml. A tie to a part that no longer exists is
reported and left as it is. Decision ids (D-x.y-NAME) are not touched: they did not change.
Run it once: winter 2027 ids such as LW-1.3 also exist in the old numbering, so a second run would
move them again.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
MAP = ROOT / "design" / "configs" / "worksheets" / "renumber_winter2027.yaml"
TIE = re.compile(r"\b(LW-\d+\.\d+(?:/[\w\-]+)?|WB-(?:5\.\d(?:-[A-Z0-9]+)?|[A-C](?:-CTG-\d{3})?)(?:/[\w\-]+)?)")


def mapper():
    m = yaml.safe_load(MAP.read_text(encoding="utf-8"))
    parts, sheets, ops = m["learner_parts"], m["learner_worksheets"], m["ops_worksheets"]

    def new(tie: str) -> str | None:
        base, _, sub = tie.partition("/")
        if base.startswith("LW-"):
            return parts.get(tie) if sub else sheets.get(base)
        nb = ops.get(base, base)
        return nb + (f"/{sub}" if sub else "")
    return new


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="+", type=Path, help="files or folders (*.yaml, *.md, *.json)")
    ap.add_argument("--write", action="store_true", help="rewrite the files (default: report only)")
    args = ap.parse_args(argv)
    new = mapper()
    files = []
    for p in args.paths:
        files += sorted(x for x in p.rglob("*") if x.suffix in (".yaml", ".yml", ".md", ".json")) if p.is_dir() else [p]
    changed = missing = 0
    for f in files:
        text = f.read_text(encoding="utf-8")
        seen = []

        def sub(mo):
            nonlocal missing
            t = mo.group(1)
            n = new(t)
            if n is None:
                missing += 1
                print(f"{f}: no winter 2027 place for {t} (left as it is)")
                return t
            if n != t:
                seen.append((t, n))
            return n
        out = TIE.sub(sub, text)
        if out != text:
            changed += 1
            for a, b in sorted(set(seen)):
                print(f"{f}: {a} -> {b}")
            if args.write:
                f.write_text(out, encoding="utf-8")
    print(f"{changed} file(s) {'rewritten' if args.write else 'would change'}; {missing} tie(s) without a new place")
    return 0


if __name__ == "__main__":
    sys.exit(main())
