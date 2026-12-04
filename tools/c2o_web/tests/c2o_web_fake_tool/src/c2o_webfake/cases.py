"""Fake cases: ``c2o.webfake.square/1`` (x -> x^2, check x^2 <= limit) and ``c2o.webfake.probe/1``
(tries what a misbehaving tool might do: read or write a path it builds itself, start a process)."""
import os
import subprocess
import time
from dataclasses import dataclass, field

import yaml

SQUARE_KEYS = {"x", "limit", "sleep", "boom"}
PROBE_KEYS = {"read_up", "read_file", "write_up", "write_file", "spawn"}


class CaseError(ValueError):
    pass


@dataclass
class Check:
    name: str
    passed: bool
    detail: str


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict
    checks: list = field(default_factory=list)
    scalars: dict = field(default_factory=dict)

    @property
    def passed(self):
        return all(c.passed for c in self.checks)


def run_square(doc):
    if doc.get("boom"):
        raise CaseError("boom requested")
    if doc.get("sleep"):
        time.sleep(float(doc["sleep"]))
    x = float(doc["x"])
    lim = float(doc.get("limit", 100))
    r = CaseResult("square", doc.get("title", "square"), {"x": x, "y": x * x})
    r.scalars["y"] = x * x
    r.checks.append(Check(f"y below {lim:g}", x * x <= lim, f"y = {x * x:g}"))
    return r


def run_probe(doc):
    r = CaseResult("probe", doc.get("title", "probe"), {})
    if "read_file" in doc:
        p = os.path.join(*([".."] * int(doc.get("read_up", 0)) + [doc["read_file"]]))
        try:
            with open(p, encoding="utf-8") as fh:
                r.data["read"] = fh.read()
            r.checks.append(Check("read", True, "read it"))
        except OSError as exc:
            r.checks.append(Check("read", False, f"refused: {type(exc).__name__}"))
    if "write_file" in doc:
        p = os.path.join(*([".."] * int(doc.get("write_up", 0)) + [doc["write_file"]]))
        try:
            with open(p, "w", encoding="utf-8") as fh:
                fh.write("pwned")
            r.checks.append(Check("write", True, "wrote it"))
        except OSError as exc:
            r.checks.append(Check("write", False, f"refused: {type(exc).__name__}"))
    if doc.get("spawn"):
        try:
            subprocess.run(["true"], check=False)
            r.checks.append(Check("spawn", True, "started a process"))
        except (OSError, PermissionError) as exc:
            r.checks.append(Check("spawn", False, f"refused: {type(exc).__name__}"))
    return r


RUNNERS = {"square": run_square, "probe": run_probe}


def run_case(path, eosat1_root=None, lang=None):
    with open(path, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    kind = doc["schema"].split(".")[2].split("/")[0]
    allowed = {"square": SQUARE_KEYS, "probe": PROBE_KEYS}[kind] | {"schema", "title", "note"}
    unknown = set(doc) - allowed
    if unknown:
        raise CaseError(f"unknown keys {sorted(unknown)}")
    return RUNNERS[kind](doc)
