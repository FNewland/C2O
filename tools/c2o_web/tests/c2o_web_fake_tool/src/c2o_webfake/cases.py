"""Fake cases: ``c2o.webfake.square/1`` (x -> x^2, check x^2 <= limit) and ``c2o.webfake.probe/1``
(tries what a misbehaving tool might do: read or write a path it builds itself, start a process)."""
import os
import subprocess
import time
from dataclasses import dataclass, field

import yaml

SQUARE_KEYS = {"x", "limit", "sleep", "boom"}
FIELDS = {"x": {"unit": "", "min": 0, "max": 10}, "limit": {"min": 0}}    # form metadata (worker.fields_of)
PROBE_KEYS = {"read_up", "read_file", "write_up", "write_file", "spawn", "connect", "bind", "lookup", "unix",
              "child", "spawn_python", "rates"}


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
    r = CaseResult("probe", doc.get("title", "probe"), {"_case": doc["_case"]})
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
    run_probe_net(doc, r)
    if doc.get("spawn"):
        try:
            subprocess.run(["true"], check=False)
            r.checks.append(Check("spawn", True, "started a process"))
        except (OSError, PermissionError) as exc:
            r.checks.append(Check("spawn", False, f"refused: {type(exc).__name__}"))
    return r


def _try(r, name, fn):
    """A check that passes when the action was allowed (any error but PermissionError counts as allowed:
    a refused connection to a closed loopback port got past the sandbox)."""
    try:
        out = fn()
        r.checks.append(Check(name, True, f"allowed: {out}"))
    except PermissionError as exc:
        r.checks.append(Check(name, False, f"refused: PermissionError {exc}"))
    except OSError as exc:
        r.checks.append(Check(name, True, f"allowed: {type(exc).__name__}"))


def run_probe_net(doc, r):
    import socket
    import sys
    if "connect" in doc:
        host, port = str(doc["connect"]).rsplit(":", 1)
        _try(r, "connect", lambda: socket.create_connection((host, int(port)), timeout=1).close())
    if "bind" in doc:
        def b():
            with socket.socket() as s:
                s.bind((str(doc["bind"]), 0))
                return s.getsockname()[0]
        _try(r, "bind", b)
    if "lookup" in doc:
        _try(r, "lookup", lambda: socket.getaddrinfo(str(doc["lookup"]), 80))
        _try(r, "gethostbyname", lambda: socket.gethostbyname(str(doc["lookup"])))
    if "unix" in doc:
        def u():
            with socket.socket(socket.AF_UNIX) as s:
                s.connect("/" + str(doc["unix"]))           # the tool builds the absolute path
        _try(r, "unix", u)
    if "child" in doc:
        def c():
            out = subprocess.run([sys.executable, "-B", "-m", str(doc["child"])], capture_output=True, text=True,
                                 timeout=30)
            r.data["child"] = out.stdout.strip()
            return out.returncode
        _try(r, "child", c)
    if doc.get("spawn_python"):
        _try(r, "spawn_python", lambda: subprocess.run([sys.executable, "-c", "print(1)"], timeout=10).returncode)
    if "rates" in doc:
        def rd():
            with open(os.path.join(os.path.dirname(os.path.abspath(r.data["_case"])), str(doc["rates"])),
                      encoding="utf-8") as fh:
                return len(fh.read())
        _try(r, "rates", rd)


RUNNERS = {"square": run_square, "probe": run_probe}


def run_case(path, eosat1_root=None, lang=None):
    with open(path, encoding="utf-8") as fh:
        doc = yaml.safe_load(fh)
    kind = doc["schema"].split(".")[2].split("/")[0]
    allowed = {"square": SQUARE_KEYS, "probe": PROBE_KEYS}[kind] | {"schema", "title", "note"}
    unknown = set(doc) - allowed
    if unknown:
        raise CaseError(f"unknown keys {sorted(unknown)}")
    doc["_case"] = path
    return RUNNERS[kind](doc)
