"""The SIL test harness: simulator and external OBSW as separate processes, a ground
client that commands them like the MCS, and checks of the TM/TC behaviour.

The simulator (GPL-3.0) is only ever run as an external program
(``python -m smo_simulator.server`` with its own source tree on ``PYTHONPATH``,
bytecode writing off so nothing is written into ``sim/``), and spoken to over its
TM/TC ports and its instructor HTTP API. The OBSW runs as
``python -m c2o_fsw_sil.runtime``. Each simulator instance binds its own
loopback address (127.x.y.z), so its fixed ports 8001/8002 do not collide with
another simulator on the same machine.
"""
from __future__ import annotations

import json
import os
import random
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from . import framing as F
from . import packets as P
from . import services as S
from ._core import eosat1
from .database import Database

PKG_SRC = Path(__file__).resolve().parents[1]
TOOLS = Path(__file__).resolve().parents[3]


def cleanup(workdir: Path | None) -> None:
    """Remove a process working directory unless ``$C2O_FSW_SIL_KEEP`` is set (to keep logs)."""
    if workdir and not os.environ.get("C2O_FSW_SIL_KEEP"):
        shutil.rmtree(workdir, ignore_errors=True)


class SimUnavailable(RuntimeError):
    """The simulator cannot be started here (no checkout, missing dependency, ports busy)."""


def sim_root(explicit: str | Path | None = None) -> Path | None:
    """The ``sim/`` tree to run: argument, ``$C2O_FSW_SIL_SIM_ROOT``, else the checkout's."""
    if explicit:
        return Path(explicit).resolve()
    env = os.environ.get("C2O_FSW_SIL_SIM_ROOT")
    if env:
        return Path(env).resolve()
    repo = eosat1.find_repo_root(Path(__file__))
    return repo / "sim" if repo else None


def sim_available(root: Path | None = None) -> tuple[bool, str]:
    root = sim_root(root)
    if root is None or not (root / "packages" / "smo-simulator" / "src" / "smo_simulator" / "server.py").is_file():
        return False, "simulator source tree not found"
    try:
        import importlib.util
        for mod in ("aiohttp", "yaml", "numpy"):
            if importlib.util.find_spec(mod) is None:
                return False, f"Python module {mod!r} (needed by the simulator) is not installed"
    except Exception as e:  # pragma: no cover
        return False, str(e)
    return True, ""


def free_loopback() -> str:
    """A loopback address of its own for one simulator instance (Linux routes all of 127/8)."""
    rnd = random.Random(os.getpid() ^ int(time.time() * 1e6))
    for _ in range(50):
        host = f"127.{rnd.randint(1, 250)}.{rnd.randint(0, 250)}.{rnd.randint(2, 250)}"
        ok = True
        for port in (8001, 8002):
            with socket.socket() as s:
                try:
                    s.bind((host, port))
                except OSError:
                    ok = False
                    break
        if ok:
            return host
    raise SimUnavailable("no free loopback address for the simulator ports")


def free_port(host: str = "127.0.0.1") -> int:
    with socket.socket() as s:
        s.bind((host, 0))
        return s.getsockname()[1]


@dataclass
class SimProcess:
    """The GPL simulator as an external process."""
    config: Path | None = None
    root: Path | None = None
    speed: float = 1.0
    patched_bus_port: int | None = None
    host: str = ""
    http_port: int = 0
    proc: subprocess.Popen | None = None
    workdir: Path | None = None
    provenance: dict = field(default_factory=dict)

    def start(self, timeout: float = 90.0) -> "SimProcess":
        ok, why = sim_available(self.root)
        if not ok:
            raise SimUnavailable(why)
        root = sim_root(self.root)
        cfg = Path(self.config) if self.config else root / "configs" / "eosat1"
        self.host = self.host or free_loopback()
        self.http_port = self.http_port or free_port(self.host)
        self.workdir = Path(tempfile.mkdtemp(prefix="c2o_fsw_sil_sim_"))
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join(str(root / "packages" / p / "src") for p in
                                            ("smo-common", "smo-simulator"))
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env.pop("SMO_BIND", None)
        cmd = [sys.executable, "-B", "-m", "smo_simulator.server", "--config", str(cfg) + os.sep,
               "--host", self.host, "--port", str(self.http_port), "--speed", str(self.speed), "--no-vr"]
        if self.patched_bus_port:
            cmd += ["--obsw-bus-port", str(self.patched_bus_port)]
        self.provenance = {"program": "smo_simulator.server (GPL-3.0, external process)",
                           "cmd": cmd, "host": self.host,
                           "server_py_blob": eosat1.git_blob_sha(
                               (root / "packages/smo-simulator/src/smo_simulator/server.py").read_bytes()),
                           "engine_py_blob": eosat1.git_blob_sha(
                               (root / "packages/smo-simulator/src/smo_simulator/engine.py").read_bytes())}
        log = open(self.workdir / "sim.log", "w", encoding="utf-8")
        self.proc = subprocess.Popen(cmd, cwd=self.workdir, env=env, stdout=log, stderr=subprocess.STDOUT)
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout:
            if self.proc.poll() is not None:
                raise SimUnavailable(f"simulator exited ({self.proc.returncode}); see {self.workdir}/sim.log")
            try:
                self.state()
                return self
            except (urllib.error.URLError, ConnectionError, OSError, ValueError):
                time.sleep(0.3)
        self.stop()
        raise SimUnavailable("simulator did not answer /api/state in time")

    @property
    def url(self) -> str:
        return f"http://{self.host}:{self.http_port}"

    def state(self) -> dict:
        with urllib.request.urlopen(self.url + "/api/state", timeout=3) as r:
            return json.loads(r.read())

    def instructor(self, cmd: dict) -> dict:
        req = urllib.request.Request(self.url + "/api/command", data=json.dumps(cmd).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as r:
            return json.loads(r.read() or b"{}")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()
                self.proc.wait(5)
        cleanup(self.workdir)


@dataclass
class ObswProcess:
    """The external OBSW (``c2o_fsw_sil.runtime``) as a separate process."""
    config: Path
    mode: str = "proxy"
    sim_host: str = "127.0.0.1"
    speed: float = 1.0
    bus_port: int = 8110
    eosat1_root: Path | None = None
    replay: Path | None = None
    proc: subprocess.Popen | None = None
    workdir: Path | None = None
    ports: dict = field(default_factory=dict)

    @property
    def log_path(self) -> Path:
        return self.workdir / "obsw_log.jsonl"

    def start(self, timeout: float = 30.0) -> "ObswProcess":
        self.workdir = Path(tempfile.mkdtemp(prefix="c2o_fsw_sil_obsw_"))
        ready = self.workdir / "ready.json"
        env = dict(os.environ)
        env["PYTHONPATH"] = os.pathsep.join([str(PKG_SRC), str(TOOLS / "c2o_core" / "src"),
                                             env.get("PYTHONPATH", "")])
        cmd = [sys.executable, "-m", "c2o_fsw_sil.runtime", "--config", str(self.config),
               "--mode", self.mode, "--sim-host", self.sim_host, "--bus-port", str(self.bus_port),
               "--ground-tc-port", "0", "--ground-tm-port", "0", "--speed", str(self.speed),
               "--log", str(self.log_path), "--ready-file", str(ready)]
        if self.eosat1_root:
            cmd += ["--eosat1", str(self.eosat1_root)]
        if self.replay:
            cmd += ["--replay", str(self.replay)]
        err = open(self.workdir / "obsw.stderr", "w", encoding="utf-8")
        self.proc = subprocess.Popen(cmd, cwd=self.workdir, env=env, stdout=err, stderr=subprocess.STDOUT)
        t0 = time.monotonic()
        while time.monotonic() - t0 < timeout:
            if self.proc.poll() is not None:
                raise RuntimeError(f"OBSW exited: {(self.workdir / 'obsw.stderr').read_text()[-2000:]}")
            if ready.is_file():
                self.ports = json.loads(ready.read_text())["ports"]
                return self
            time.sleep(0.1)
        self.stop()
        raise RuntimeError("OBSW did not start")

    def stop(self) -> None:
        if self.proc and self.proc.poll() is None:
            self.proc.terminate()
            try:
                self.proc.wait(10)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    def log(self) -> list[dict]:
        if not self.workdir or not self.log_path.is_file():
            return []
        return [json.loads(x) for x in self.log_path.read_text(encoding="utf-8").splitlines() if x.strip()]


@dataclass
class Rx:
    t: float
    vc: int
    pk: P.Packet


class Ground:
    """A ground client with the MCS's behaviour on the wire: framed TCs on one TCP
    connection (APID 1, sequence count from 1), framed TM read from another."""

    def __init__(self, host: str, tc_port: int, tm_port: int, apid: int = 1, prof="eosat1",
                 db: Database | None = None):
        self.apid, self.prof, self.db = apid, P.profile(prof), db
        self.tm = socket.create_connection((host, tm_port), timeout=10)
        self.tc = socket.create_connection((host, tc_port), timeout=10)
        self.tm.settimeout(0.5)
        self.rx: list[Rx] = []
        self.sent: list[dict] = []
        self.seq = 0
        self.cv = threading.Condition()
        self._run = True
        self.th = threading.Thread(target=self._reader, daemon=True)
        self.th.start()

    def _reader(self) -> None:
        d = F.Deframer()
        while self._run:
            try:
                data = self.tm.recv(65536)
            except socket.timeout:
                continue
            except OSError:
                break
            if not data:
                break
            now = time.monotonic()
            recs = d.feed(data)
            with self.cv:
                for vc, raw in recs:
                    try:
                        self.rx.append(Rx(now, vc, P.parse(raw, self.prof)))
                    except ValueError:
                        continue
                self.cv.notify_all()

    def close(self) -> None:
        self._run = False
        for s in (self.tc, self.tm):
            try:
                s.close()
            except OSError:
                pass

    def send(self, service: int, subtype: int, data: bytes = b"", raw: bytes | None = None,
             label: str = "") -> tuple[int, float]:
        self.seq = (self.seq % 0x3EFF) + 1      # stays below the OBSW's internal range 0x3F00
        pkt = raw if raw is not None else P.build_tc(self.apid, service, subtype, data, seq=self.seq,
                                                     prof=self.prof)
        t = time.monotonic()
        self.tc.sendall(F.frame(pkt))
        self.sent.append({"seq": self.seq, "service": service, "subtype": subtype, "t": t, "label": label})
        return self.seq, t

    def wait(self, pred: Callable[[list[Rx]], Any], timeout: float) -> Any:
        end = time.monotonic() + timeout
        with self.cv:
            while True:
                r = pred(self.rx)
                if r:
                    return r
                left = end - time.monotonic()
                if left <= 0:
                    return pred(self.rx)
                self.cv.wait(min(left, 0.2))

    def s1_for(self, seq: int, after: float) -> list[tuple[int, float, dict]]:
        out = []
        for r in self.rx:
            if r.t < after or r.pk.service != 1:
                continue
            info = S.parse_s1(r.pk.subtype, r.pk.data)
            if info.get("seq") == seq and info.get("apid", self.apid) == self.apid:
                out.append((r.pk.subtype, r.t, info))
        return out

    def wait_s1(self, seq: int, after: float, timeout: float) -> list[tuple[int, float, dict]]:
        def done(_rx):
            s = self.s1_for(seq, after)
            return s if any(x[0] in (2, 4, 7, 8) for x in s) else None
        self.wait(done, timeout)
        return self.s1_for(seq, after)

    def samples(self, pid: int, after: float) -> list[tuple[float, float]]:
        """(time, value) of a parameter from TM[3,25] (any SID that carries it) and TM[20,2]."""
        out = []
        for r in self.rx:
            if r.t < after:
                continue
            pk = r.pk
            if pk.service == 3 and pk.subtype == 25 and self.db is not None and len(pk.data) >= 2:
                sid = struct.unpack(">H", pk.data[:2])[0]
                hk = self.db.hk.get(sid)
                if hk and any(p == pid for p, _, _ in hk.params):
                    try:
                        out.append((r.t, hk.unpack(pk.data)[pid]))
                    except ValueError:
                        pass
            elif pk.service == 20 and pk.subtype == 2:
                rep = S.parse_param_report(pk.data)
                if rep.get("param_id") == pid and rep.get("validity", 1):
                    out.append((r.t, rep["value"]))
        return out

    def events(self, after: float) -> list[dict]:
        return [S.parse_event(r.pk.data) | {"t": r.t, "severity_subtype": r.pk.subtype}
                for r in self.rx if r.t >= after and r.pk.service == 5]

    def reports(self, after: float) -> list[tuple[int, int]]:
        return [(r.pk.service, r.pk.subtype) for r in self.rx if r.t >= after and r.pk.service != 1]


OPS = {">": lambda a, b: a > b, ">=": lambda a, b: a >= b, "<": lambda a, b: a < b,
       "<=": lambda a, b: a <= b, "==": lambda a, b: abs(a - b) <= 1e-6 * max(1.0, abs(b)),
       "!=": lambda a, b: abs(a - b) > 1e-6 * max(1.0, abs(b))}


def check_param(ground: Ground, pid: int, op: str, value: float, after: float, timeout: float) -> dict:
    """True when a sample after ``after`` satisfies ``op value`` within ``timeout`` (the MCS
    tlm_check meaning: the condition holds at least once inside the window)."""
    fn = OPS[op]

    def ok(_rx):
        return next((s for s in ground.samples(pid, after) if fn(s[1], value)), None)
    hit = ground.wait(ok, timeout)
    seen = ground.samples(pid, after)
    return {"param_id": pid, "op": op, "value": value, "passed": bool(hit),
            "last": seen[-1][1] if seen else None, "n_samples": len(seen),
            "latency_s": (hit[0] - after) if hit else None}
