"""C2O timetable controller: a Cloud Run function called every 5 minutes by Cloud Scheduler.

It keeps the VMs in step with the timetable (README "Timetable controller"):

1. reads ``timetable.json`` and ``control.json`` (written by the welcome page on the ground VM)
   and ``override.json`` (written by ``c2o up``, ``c2o down``, ``c2o schedule pause``) from the
   control bucket in Toronto;
2. asks Compute Engine for the state of the ground, simulator and voice VMs;
3. decides with ``c2o_registry.controller.decide`` (the same code the tests run with a fake
   clock) and starts or stops only what differs;
4. writes ``status.json`` to the control bucket, and the "asleep" page (``asleep/index.html``)
   into the public site's bucket, which the load balancer shows on the signed-in hosts while
   their VMs are off.

Everything it needs comes from environment variables set at deploy time (common.sh
``deploy_controller``). It uses only the standard library and the metadata server's token.
``c2o_registry/`` is copied next to this file when it is deployed.

Local use (no Google): ``python3 main.py --dry-run --timetable t.json [--control c.json]
[--actual ground=RUNNING,sim=TERMINATED] [--now 2027-03-22T21:40:00Z]`` prints the decision.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Deployed, this file sits at /workspace/main.py with c2o_registry/ beside it: HERE has too few
# parents for the repository layout, so that candidate is only tried when it exists.
_repo_tools = [HERE.parents[2] / "sim" / "tools"] if len(HERE.parents) > 2 else []
for cand in (HERE, *_repo_tools):
    if (cand / "c2o_registry").is_dir() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))
        break

from c2o_registry import controller, timetable, tz  # noqa: E402

MD = "http://metadata.google.internal/computeMetadata/v1"
VERSION = 1


def cfg_from_env(env=None) -> dict:
    env = os.environ if env is None else env
    return {
        "project": env.get("C2O_PROJECT", ""), "zone": env.get("C2O_ZONE", ""),
        "vms": {"ground": env.get("C2O_VM_GROUND", "c2o-ground-vm"), "sim": env.get("C2O_VM_SIM", "c2o-sim-vm"),
                "voice": env.get("C2O_VM_VOICE", "c2o-voice-vm")},
        "control_bucket": env.get("C2O_CONTROL_BUCKET", ""), "site_bucket": env.get("C2O_SITE_BUCKET", ""),
        "sim_mode": env.get("C2O_SIM_MODE", "cloud"), "voice": env.get("C2O_VOICE", "yes") == "yes",
        "domain": env.get("C2O_DOMAIN", "c2o.live"), "contact": env.get("C2O_CONTACT", "franz.newland@gmail.com"),
    }


class GoogleIO:
    """Compute Engine and Cloud Storage over REST with the function's own service account."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self._tok = None

    def _token(self) -> str:
        if self._tok is None:
            req = urllib.request.Request(f"{MD}/instance/service-accounts/default/token",
                                         headers={"Metadata-Flavor": "Google"})
            with urllib.request.urlopen(req, timeout=10) as r:
                self._tok = json.load(r)["access_token"]
        return self._tok

    def _call(self, method: str, url: str, data: bytes | None = None, ctype: str = "application/json",
              extra: dict | None = None):
        h = {"Authorization": f"Bearer {self._token()}", **(extra or {})}
        if data is not None:
            h["Content-Type"] = ctype
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def _inst(self, name: str) -> str:
        c = self.cfg
        return (f"https://compute.googleapis.com/compute/v1/projects/{c['project']}/zones/{c['zone']}"
                f"/instances/{urllib.parse.quote(name)}")

    def status(self, name: str) -> str:
        st, b = self._call("GET", self._inst(name) + "?fields=status")
        if st == 404:
            return "NONE"
        if st != 200:
            raise RuntimeError(f"instances.get {name}: HTTP {st}")
        return json.loads(b).get("status", "UNKNOWN")

    def act(self, name: str, what: str, current: str) -> None:
        verb = "resume" if (what == "start" and current == "SUSPENDED") else what
        st, b = self._call("POST", self._inst(name) + f"/{verb}", b"")
        if st not in (200, 201):
            raise RuntimeError(f"instances.{verb} {name}: HTTP {st} {b[:200]!r}")

    def read(self, bucket: str, name: str) -> dict | None:
        st, b = self._call("GET", f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/"
                                  f"{urllib.parse.quote(name, safe='')}?alt=media")
        if st == 404:
            return None
        if st != 200:
            raise RuntimeError(f"read gs://{bucket}/{name}: HTTP {st}")
        return json.loads(b)

    def write(self, bucket: str, name: str, data: bytes, ctype: str, cache: str = "no-store") -> None:
        url = (f"https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o?uploadType=media&name="
               f"{urllib.parse.quote(name, safe='')}")
        st, b = self._call("POST", url, data, ctype)
        if st not in (200, 201):
            raise RuntimeError(f"write gs://{bucket}/{name}: HTTP {st}")
        meta = json.dumps({"cacheControl": cache}).encode()
        self._call("PATCH", f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{urllib.parse.quote(name, safe='')}",
                   meta, "application/json")


def run_once(io, now, cfg: dict, *, dry_run: bool = False) -> dict:
    """One controller run. ``io``: status(name), act(name, what, current), read(bucket, name),
    write(bucket, name, bytes, content_type, cache)."""
    warnings = []
    cb = cfg["control_bucket"]
    tt = ctl = ovr = prev = None
    try:
        tt = io.read(cb, "timetable.json")
        ctl = io.read(cb, "control.json")
        ovr = io.read(cb, "override.json")
        prev = io.read(cb, "status.json")
    except Exception as e:  # noqa: BLE001
        warnings.append({"code": "bucket-unreadable", "vm": "-", "detail": str(e)[:200]})
    tt = tt or {"slots": [], "time_zone": tz.DEFAULT_TZ}
    try:
        placed = timetable.placed(tt.get("slots") or [], tz.zone(tt.get("time_zone")))
    except Exception as e:  # noqa: BLE001 -- a bad file must not stop the VMs being managed
        placed = []
        warnings.append({"code": "bad-timetable", "vm": "-", "detail": str(e)[:200]})
    control = controller.merge_control(ctl, ovr)
    actual = {}
    for vm, name in cfg["vms"].items():
        try:
            actual[vm] = io.status(name)
        except Exception as e:  # noqa: BLE001
            actual[vm] = "UNKNOWN"
            warnings.append({"code": "status-failed", "vm": vm, "detail": str(e)[:200]})
    d = controller.decide(placed, now, control, actual, sim_mode=cfg["sim_mode"], voice=cfg["voice"])
    done = []
    for vm, what in d["actions"]:
        if dry_run:
            done.append([vm, what, "dry-run"])
            continue
        try:
            io.act(cfg["vms"][vm], what, actual.get(vm, ""))
            done.append([vm, what, "ok"])
        except Exception as e:  # noqa: BLE001
            done.append([vm, what, "failed"])
            warnings.append({"code": f"{what}-failed", "vm": vm, "detail": str(e)[:200]})
    asleep_hash = (prev or {}).get("asleep_hash")
    if cfg.get("site_bucket") and not dry_run:
        page = controller.asleep_html(controller.next_public_slot(placed, now), site=cfg["domain"],
                                      contact=cfg["contact"]).encode()
        h = hashlib.sha256(page).hexdigest()[:16]
        if h != asleep_hash:
            try:
                io.write(cfg["site_bucket"], "asleep/index.html", page, "text/html; charset=utf-8", "no-cache")
                io.write(cfg["site_bucket"], "asleep/asleep.css", controller.ASLEEP_CSS.encode(),
                         "text/css; charset=utf-8", "public, max-age=3600")
                asleep_hash = h
            except Exception as e:  # noqa: BLE001
                warnings.append({"code": "asleep-page-failed", "vm": "-", "detail": str(e)[:200]})
    status = {**d, "c2o_registry": 1, "kind": "controller_status", "version": VERSION, "done": done,
              "warnings": d["warnings"] + warnings, "asleep_hash": asleep_hash,
              "slots": len(placed), "timetable_rev": tt.get("rev")}
    if not dry_run:
        try:
            io.write(cb, "status.json", json.dumps(status, ensure_ascii=False).encode(), "application/json")
        except Exception:  # noqa: BLE001
            pass
    return status


def tick(request=None):
    """The HTTP entry point (Cloud Run functions, functions-framework)."""
    cfg = cfg_from_env()
    status = run_once(GoogleIO(cfg), tz.now_utc(), cfg)
    body = json.dumps({k: status[k] for k in ("at", "wanted", "actual", "done", "warnings", "reason")})
    return (body, 200, {"Content-Type": "application/json", "Cache-Control": "no-store"})


class FileIO:
    """Local dry runs: the bucket is a folder, the VM states are given."""

    def __init__(self, files: dict[str, dict | None], actual: dict[str, str], cfg: dict):
        self.files, self.cfg = files, cfg
        self.by_name = {cfg["vms"][k]: v for k, v in actual.items()}

    def status(self, name):
        return self.by_name.get(name, "NONE")

    def act(self, name, what, current):
        pass

    def read(self, bucket, name):
        return self.files.get(name)

    def write(self, *a, **k):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="C2O timetable controller, one dry run")
    ap.add_argument("--dry-run", action="store_true", required=True)
    ap.add_argument("--timetable", required=True)
    ap.add_argument("--control")
    ap.add_argument("--override")
    ap.add_argument("--actual", default="ground=TERMINATED,sim=TERMINATED,voice=TERMINATED")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    cfg = cfg_from_env()
    cfg["control_bucket"] = "local"
    files = {"timetable.json": json.loads(Path(a.timetable).read_text(encoding="utf-8"))}
    for k, f in (("control.json", a.control), ("override.json", a.override)):
        if f:
            files[k] = json.loads(Path(f).read_text(encoding="utf-8"))
    actual = dict(kv.split("=", 1) for kv in a.actual.split(",") if "=" in kv)
    now = tz.parse(a.now) if a.now else tz.now_utc()
    print(json.dumps(run_once(FileIO(files, actual, cfg), now, cfg, dry_run=True), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
