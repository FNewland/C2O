"""Replay the S1 volume's cached CalculiX results through the tool's post-processing.

``S1Replay(dir)`` is a ``runner`` for :func:`cases.run_frame`: instead of running ``ccx`` it
checks that the deck the tool wrote is the deck S1's ``ch10_eosat1_fe.py`` ran (same nodes,
same element connectivities, sets, materials, sections, springs, masses, steps; element labels
and output requests aside) and then reads that run's ``.dat`` file from S1's work directory
(``books/S1-spacecraft-structures/analysis/out/fe_work``). Same deck, same solver version: the
results are the ones the tool would compute, so the nx 10 numbers of S1 WE 10.2 to 10.4 can be
checked in seconds where a run takes twenty minutes or more. Files are only read.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

from .programs import Run, SolverError

NUM = re.compile(r"^[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?$")
IGNORED = {"*NODE FILE", "*EL FILE"}


def _norm(line: str) -> tuple:
    return tuple(round(float(t), 9) if NUM.match(t.strip()) else t.strip() for t in line.split(",") if t.strip())


def canonical_deck(text: str) -> dict:
    """A CalculiX deck as comparable data, free of element labels: node coordinates by id,
    element connectivities per (type, element set) as a multiset, node sets, element sets, and
    every other keyword block as its normalised lines. Output-file requests are ignored."""
    out: dict = {"nodes": {}, "elements": {}, "nsets": {}, "other": Counter()}
    state = {"kw": None, "opts": "", "lines": []}

    def flush():
        kw, opts, lines = state["kw"], state["opts"], state["lines"]
        if kw is None or kw in IGNORED:
            return
        if kw == "*NODE":
            for ln in lines:
                t = ln.split(",")
                out["nodes"][int(t[0])] = tuple(round(float(x), 12) for x in t[1:4])
        elif kw == "*ELEMENT":
            o = dict(p.split("=") for p in opts.split(",") if "=" in p)
            items = [int(x) for x in ",".join(lines).split(",") if x.strip()]
            n = {"S8R": 8, "S6": 6, "S4": 4, "S3": 3, "B32": 3, "B31": 2, "SPRING2": 2, "MASS": 1,
                 "C3D20R": 20, "C3D10": 10}[o["TYPE"]]
            conns = [tuple(items[i + 1:i + 1 + n]) for i in range(0, len(items), n + 1)]
            es = o["ELSET"] if o["TYPE"] not in ("SPRING2", "MASS") else o["TYPE"]
            out["elements"].setdefault((o["TYPE"], es), Counter()).update(conns)
        elif kw == "*NSET":
            name = opts.split("=")[1]
            out["nsets"][name] = sorted(int(x) for ln in lines for x in ln.split(",") if x.strip())
        elif kw in ("*SPRING", "*MASS"):
            out["other"].update([(kw, tuple(_norm(ln) for ln in lines))])
        elif kw == "*ELSET":
            out["other"].update([(kw, opts, tuple(sorted(x.strip() for ln in lines for x in ln.split(",") if x.strip())))])
        else:
            out["other"].update([(kw + "," + opts, tuple(_norm(ln) for ln in lines))])

    for raw in text.splitlines():
        ln = raw.strip()
        if not ln or ln.startswith("**"):
            continue
        if ln.startswith("*"):
            flush()
            head = [h.strip() for h in ln.split(",")]
            state.update(kw=head[0].upper(), opts=",".join(head[1:]), lines=[])
        else:
            state["lines"].append(ln)
    flush()
    return out


def deck_differences(a: str, b: str) -> list[str]:
    """Human-readable differences between two decks ([] when they define the same analysis)."""
    A, B = canonical_deck(a), canonical_deck(b)
    diff = []
    if A["nodes"] != B["nodes"]:
        diff.append(f"nodes differ ({len(A['nodes'])} vs {len(B['nodes'])})")
    for k in sorted(set(A["elements"]) | set(B["elements"])):
        if A["elements"].get(k) != B["elements"].get(k):
            diff.append(f"elements {k} differ")
    for k in sorted(set(A["nsets"]) | set(B["nsets"])):
        if A["nsets"].get(k) != B["nsets"].get(k):
            diff.append(f"node set {k} differs")
    for k in (A["other"] - B["other"]):
        diff.append(f"only in the tool's deck: {str(k)[:120]}")
    for k in (B["other"] - A["other"]):
        diff.append(f"only in the S1 deck: {str(k)[:120]}")
    return diff


class S1Replay:
    """``runner`` that replays S1's cached ``ccx`` runs after checking the decks are the same."""
    replay = True

    def __init__(self, fe_work: str | Path, prefix: str = "eosat1_"):
        self.dir = Path(fe_work)
        self.prefix = prefix
        self.used: list[str] = []

    def __call__(self, name: str, deck: str, workdir) -> Run:
        book = self.prefix + name.removeprefix("frame_")
        inp, dat = self.dir / f"{book}.inp", self.dir / f"{book}.dat"
        if not (inp.is_file() and dat.is_file()):
            raise SolverError(f"no cached S1 run {book} in {self.dir}")
        diff = deck_differences(deck, inp.read_text(encoding="utf-8"))
        if diff:
            raise SolverError(f"the tool's deck {name} is not S1's {book}: " + "; ".join(diff[:5]))
        Path(workdir).mkdir(parents=True, exist_ok=True)
        (Path(workdir) / f"{name}.inp").write_text(deck, encoding="utf-8")
        self.used.append(book)
        return Run(name, self.dir, "", {"dat": dat, "frd": self.dir / f"{book}.frd",
                                       "inp": Path(workdir) / f"{name}.inp"},
                   {"program": "replay of S1 cached ccx run", "version": "S1 NUMBERS_ch10: ccx 2.21",
                    "cmd": [str(inp)], "returncode": 0, "duration_s": 0.0})
