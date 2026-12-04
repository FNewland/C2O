"""Read an EOSAT-1 operations card (Markdown, dialect 3 of sim/docs/PROCEDURE_SCHEMA.md).

The card is data: this module parses the text format, it does not import any
simulator code (TOOL_MAP principle 8). Format, as shipped in
``sim/configs/eosat1/procedures/**/*.md``::

    # COM-001: EPS Power System Checkout
    **Subsystem:** EPS
    **Phase:** COMMISSIONING
    ...
    ## Purpose / ## Prerequisites (- [ ] items)
    ## Procedure Steps
    ### Step 1 — Baseline Bus Voltage Measurement
    **TC:** `HK_REQUEST(sid=1)` (Service 3, Subtype 27)
    **Verify:** `eps.bus_voltage` (0x0105) in range [28.4V, 34.0V] within 10s
    **Action:** Record bus voltage.
    **GO/NO-GO:** Bus voltage regulated within specification
    ## Off-Nominal Handling / ## Post-Conditions / ## Exit state

A step runs from its ``### Step <id>`` heading to the next ``### Step`` or
level-2 heading. Only annotations that start a line (after an optional list
or quote marker) are read; a mnemonic quoted inside prose is not a command.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

TAGS = {"TC": "tc", "Verify": "verify", "Action": "action", "GO/NO-GO": "gonogo",
        "GO/NOGO": "gonogo", "LABEL": "label", "BRANCH": "branch"}
_TAG = re.compile(r"^[ \t]*(?:[-*+]\s+|>\s*)?\*\*(TC|Verify|Action|GO/NO-?GO|LABEL|BRANCH):?\*\*:?\s*(.*)$")
_STEP = re.compile(r"^###\s+Step\s+([0-9]+[A-Za-z]?)\b\s*(?:[—–:-]+\s*)?(.*)$")
_H1 = re.compile(r"^#\s+([A-Z]+-\d+[A-Z]?)\s*[:—–-]\s*(.*)$")
_H2 = re.compile(r"^##\s+(.*?)\s*$")
_FIELD = re.compile(r"^\*\*([A-Za-z][A-Za-z /&-]*):\*\*\s*(.*)$")
_CHECK = re.compile(r"^\s*-\s*\[[ xX]\]\s*(.*)$")


@dataclass
class Item:
    """One annotation line (with its continuation lines) inside a step."""
    kind: str            # tc, verify, action, gonogo, label, branch
    text: str
    line: int            # 1-based line number in the card


@dataclass
class CardStep:
    id: str
    title: str
    items: list[Item] = field(default_factory=list)
    line: int = 0

    def of(self, kind: str) -> list[Item]:
        return [i for i in self.items if i.kind == kind]


@dataclass
class Card:
    id: str
    title: str
    path: str
    fields: dict[str, str] = field(default_factory=dict)
    sections: dict[str, str] = field(default_factory=dict)
    prerequisites: list[str] = field(default_factory=list)
    postconditions: list[str] = field(default_factory=list)
    steps: list[CardStep] = field(default_factory=list)
    outside: dict[str, int] = field(default_factory=dict)   # annotations outside the steps
    trailing_labels: list[Item] = field(default_factory=list)  # **LABEL:** lines after the steps

    def step(self, sid: str) -> CardStep:
        for s in self.steps:
            if s.id == str(sid):
                return s
        raise KeyError(f"{self.id}: no step {sid!r}")

    def count(self, kind: str) -> int:
        return sum(len(s.of(kind)) for s in self.steps)

    def summary(self) -> dict:
        return {"id": self.id, "title": self.title, "steps": len(self.steps),
                "tc": self.count("tc"), "verify": self.count("verify"),
                "action": self.count("action"), "gonogo": self.count("gonogo"),
                "tc_outside_steps": self.outside.get("tc", 0),
                "verify_outside_steps": self.outside.get("verify", 0)}


def _tag_kind(tag: str) -> str:
    return "gonogo" if tag.upper().startswith("GO/NO") else TAGS[tag]


def parse(text: str, path: str = "") -> Card:
    """Parse the Markdown text of one operations card."""
    lines = text.splitlines()
    card = Card(id="", title="", path=str(path))
    section = ""
    sec_lines: dict[str, list[str]] = {}
    step: CardStep | None = None
    last: Item | None = None
    last_field: str | None = None
    for no, raw in enumerate(lines, 1):
        line = raw.rstrip()
        m1 = _H1.match(line)
        if m1 and not card.id:
            card.id, card.title = m1.group(1), m1.group(2).strip()
            continue
        m2 = _H2.match(line)
        if m2 and not line.startswith("###"):
            section = m2.group(1).strip()
            sec_lines.setdefault(section, [])
            step, last, last_field = None, None, None
            continue
        if not section:
            mf = _FIELD.match(line)
            if mf:
                last_field = mf.group(1).strip()
                card.fields[last_field] = mf.group(2).strip()
            elif line.strip() and last_field:
                card.fields[last_field] += " " + line.strip()
            elif not line.strip():
                last_field = None
            continue
        ms = _STEP.match(line)
        if ms and _is_steps(section):
            step = CardStep(ms.group(1), ms.group(2).strip(), line=no)
            card.steps.append(step)
            last = None
            continue
        mt = _TAG.match(line)
        if mt:
            kind = _tag_kind(mt.group(1))
            item = Item(kind, mt.group(2).strip(), no)
            if step is not None and _is_steps(section):
                step.items.append(item)
                last = item
            else:
                card.outside[kind] = card.outside.get(kind, 0) + 1
                if kind == "label" and card.steps:
                    card.trailing_labels.append(item)
                last = None
            continue
        if last is not None and line.strip() and not line.lstrip().startswith(("#", "**")):
            last.text += " " + line.strip()          # continuation of a wrapped annotation
            continue
        if not line.strip():
            last = None
        sec_lines.setdefault(section, []).append(line)
    for name, body in sec_lines.items():
        card.sections[name] = "\n".join(body).strip()
    for name, body in card.sections.items():
        low = name.lower()
        target = (card.prerequisites if low.startswith("prerequisite") else
                  card.postconditions if low.startswith("post") else None)
        if target is None:
            continue
        for ln in body.splitlines():
            mc = _CHECK.match(ln)
            if mc:
                target.append(mc.group(1).strip())
            elif target and ln.startswith("  ") and ln.strip():
                target[-1] += " " + ln.strip()
    if not card.id:
        raise ValueError(f"{path or 'card'}: no '# <ID>: <title>' heading")
    return card


def _is_steps(section: str) -> bool:
    return section.lower().startswith("procedure steps") or section.lower() == "steps"


def load(path: str | Path) -> Card:
    path = Path(path)
    return parse(path.read_text(encoding="utf-8"), str(path))


def find_card(ref: str | Path, procedures_dir: Path | None = None) -> Path:
    """A card path: absolute, relative to the cwd, or relative to ``procedures/``."""
    p = Path(ref)
    if p.is_file():
        return p
    if procedures_dir is not None and (procedures_dir / p).is_file():
        return procedures_dir / p
    raise FileNotFoundError(f"operations card {ref!r} not found"
                            + (f" (also looked in {procedures_dir})" if procedures_dir else ""))
