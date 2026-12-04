"""NUMBERS.md rows (drafting brief section 4; TOOL_MAP principle 11).

Each computed, estimated or assumed number a volume prints gets a row with the
value, unit, tool and version, a SHA-256 of the inputs, the date and the
independent check.
"""
from __future__ import annotations

import hashlib
import json
import math
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Any, Iterable

KINDS = ("calculated", "estimated", "assumed")
HEADER = ("| Label | Value | Unit | Kind | Tool | Version | Inputs SHA-256 | Date | Check |\n"
          "|---|---|---|---|---|---|---|---|---|\n")


def inputs_sha(inputs: Any) -> str:
    """SHA-256 of the canonical JSON form of ``inputs`` (sorted keys, floats repr)."""
    blob = json.dumps(inputs, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def _fmt(v: Any, sig: int) -> str:
    if isinstance(v, float):
        if v == 0 or not math.isfinite(v):
            return str(v)
        return f"{v:.{sig}g}"
    return str(v)


@dataclass
class NumberRow:
    value: Any
    unit: str
    label: str
    tool: str
    version: str
    inputs_sha: str
    check: str
    kind: str = "calculated"
    when: str = field(default_factory=lambda: date.today().isoformat())
    basis: str = ""          # for estimated/assumed rows: the basis or [ASSUMPTION: ...]

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"kind must be one of {KINDS}")
        if self.kind == "assumed" and not self.basis:
            raise ValueError("an assumed number needs a basis ([ASSUMPTION: ...])")

    def markdown(self, sig: int = 6) -> str:
        check = self.check.replace("|", "\\|")
        if self.basis:
            check = f"{check} ({self.basis})" if check else self.basis
        cells = [self.label, _fmt(self.value, sig), self.unit, self.kind, self.tool,
                 self.version, self.inputs_sha[:12], self.when, check]
        return "| " + " | ".join(str(c).replace("\n", " ") for c in cells) + " |\n"


def write_numbers_md(rows: Iterable[NumberRow], path: str | Path, append: bool = False,
                     title: str | None = None, sig: int = 6) -> Path:
    """Write (or append) rows as a Markdown table. Appending to an existing table
    adds rows without repeating the header."""
    path = Path(path)
    rows = list(rows)
    exists = path.is_file() and path.stat().st_size > 0
    with path.open("a" if append else "w", encoding="utf-8", newline="\n") as fh:
        if not (append and exists):
            if title:
                fh.write(f"# {title}\n\n")
            fh.write(HEADER)
        for r in rows:
            fh.write(r.markdown(sig))
    return path
