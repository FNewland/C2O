"""Per-person case workspaces: where they live, what may be named, and when they go.

Layout under ``C2O_WEB_DATA``::

    ws/<h>/meta.json                    last change, creation time
    ws/<h>/cases/<tool>/<name>.yaml     the person's case files
    ws/<h>/runs/<tool>/<run id>/        one run: spec.json, input/, out/, web_result.json
    mplcache/                           matplotlib's font cache, shared, written by runs

``<h>`` is a SHA-256 of the person's id (the IAP e-mail, or ``local:<hex>`` for a
browser on a laptop), so the folder name does not show who it belongs to.
Every path the API touches is built here from a tool key, a case name or a run
id that has passed the patterns below; the browser never sends a path.

Retention (like the participant logbooks, LOGBOOK_SPEC.md): a person's whole
workspace is deleted ``retention_h`` after their last change (default 7 days,
so a case survives between two classes of a week), each run's results
``run_retention_h`` after the run (default 48 h), and any file older than
``max_age_h`` (default 30 days) even while the person keeps working. The purge
runs at start-up and every hour; it is idempotent.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import shutil
import time
from pathlib import Path

CASE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,62}(\.[A-Za-z0-9_-]{1,16})?\.ya?ml$")
RUN_RE = re.compile(r"^[0-9]{10}-[0-9a-f]{12}$")
TOOL_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
MAX_CASE_BYTES = 256 * 1024
MAX_CASES_PER_TOOL = 200


class WorkspaceError(ValueError):
    """A request the workspace refuses (bad name, quota); the text is a catalogue key."""

    def __init__(self, key: str, **kw):
        super().__init__(key)
        self.key, self.kw = key, kw


def person_hash(person_id: str) -> str:
    return hashlib.sha256(("c2o-web:" + person_id).encode("utf-8")).hexdigest()[:32]


def normal_case_name(name: str) -> str:
    name = (name or "").strip()
    if name and not name.lower().endswith((".yaml", ".yml")):
        name += ".yaml"
    if not CASE_RE.match(name) or ".." in name:
        raise WorkspaceError("err.case_name")
    return name


def tree_size(p: Path) -> int:
    total = 0
    for root, _dirs, files in os.walk(p):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


class Workspace:
    """One person's workspace."""

    def __init__(self, data_dir: Path, person_id: str):
        self.person_id = person_id
        self.root = (Path(data_dir) / "ws" / person_hash(person_id)).resolve()

    # -- paths
    def _tool(self, tool: str) -> str:
        if not TOOL_RE.match(tool or ""):
            raise WorkspaceError("err.tool")
        return tool

    def cases_dir(self, tool: str) -> Path:
        return self.root / "cases" / self._tool(tool)

    def runs_dir(self, tool: str) -> Path:
        return self.root / "runs" / self._tool(tool)

    def case_path(self, tool: str, name: str) -> Path:
        p = (self.cases_dir(tool) / normal_case_name(name)).resolve()
        if p.parent != self.cases_dir(tool).resolve():
            raise WorkspaceError("err.case_name")
        return p

    def run_path(self, tool: str, run_id: str) -> Path:
        if not RUN_RE.match(run_id or ""):
            raise WorkspaceError("err.run_id")
        return self.runs_dir(tool) / run_id

    # -- bookkeeping
    def touch(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        meta = self.meta()
        meta.setdefault("created", time.time())
        meta["last_write"] = time.time()
        tmp = self.root / "meta.json.tmp"
        tmp.write_text(json.dumps(meta), encoding="utf-8")
        os.replace(tmp, self.root / "meta.json")

    def meta(self) -> dict:
        try:
            return json.loads((self.root / "meta.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def size(self) -> int:
        return tree_size(self.root) if self.root.exists() else 0

    def check_quota(self, quota_mb: int, adding: int = 0) -> None:
        if self.size() + adding > quota_mb * 1024 * 1024:
            raise WorkspaceError("err.quota", mb=quota_mb)

    # -- cases
    def list_cases(self, tool: str) -> list[dict]:
        d = self.cases_dir(tool)
        if not d.is_dir():
            return []
        out = []
        for p in sorted(d.iterdir()):
            if p.is_file() and not p.is_symlink() and CASE_RE.match(p.name):
                st = p.stat()
                out.append({"name": p.name, "bytes": st.st_size, "modified": st.st_mtime})
        return out

    def read_case(self, tool: str, name: str) -> str:
        p = self.case_path(tool, name)
        if not p.is_file() or p.is_symlink():
            raise FileNotFoundError(name)
        return p.read_text(encoding="utf-8")

    def write_case(self, tool: str, name: str, text: str, quota_mb: int) -> str:
        data = text.encode("utf-8")
        if len(data) > MAX_CASE_BYTES:
            raise WorkspaceError("err.case_too_big", kb=MAX_CASE_BYTES // 1024)
        p = self.case_path(tool, name)
        if not p.exists() and len(self.list_cases(tool)) >= MAX_CASES_PER_TOOL:
            raise WorkspaceError("err.too_many_cases", n=MAX_CASES_PER_TOOL)
        self.check_quota(quota_mb, len(data))
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(p.name + ".tmp")
        tmp.write_bytes(data)
        os.replace(tmp, p)
        self.touch()
        return p.name

    def delete_case(self, tool: str, name: str) -> bool:
        p = self.case_path(tool, name)
        if p.is_file():
            p.unlink()
            self.touch()
            return True
        return False

    # -- runs
    def new_run(self, tool: str) -> tuple[str, Path]:
        run_id = f"{int(time.time()):010d}-{secrets.token_hex(6)}"
        p = self.run_path(tool, run_id)
        p.mkdir(parents=True)
        return run_id, p

    def list_runs(self, tool: str) -> list[dict]:
        d = self.runs_dir(tool)
        if not d.is_dir():
            return []
        out = []
        for p in sorted(d.iterdir(), reverse=True):
            if not RUN_RE.match(p.name):
                continue
            try:
                st = json.loads((p / "status.json").read_text(encoding="utf-8"))
            except (OSError, ValueError):
                st = {"state": "unknown"}
            st["id"] = p.name
            out.append(st)
        return out

    def prune_runs(self, tool: str, keep: int) -> None:
        runs = [p for p in sorted(self.runs_dir(tool).glob("*")) if RUN_RE.match(p.name)]
        for p in runs[:-keep] if len(runs) > keep else []:
            shutil.rmtree(p, ignore_errors=True)

    def delete_all(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)


def purge(data_dir: Path, retention_h: float, run_retention_h: float, max_age_h: float,
          now: float | None = None) -> dict:
    """Apply the retention rules to every workspace. Returns counts (no names)."""
    now = time.time() if now is None else now
    stats = {"workspaces_deleted": 0, "runs_deleted": 0, "cases_deleted": 0}
    base = Path(data_dir) / "ws"
    if not base.is_dir():
        return stats
    for ws in base.iterdir():
        if not ws.is_dir():
            continue
        try:
            meta = json.loads((ws / "meta.json").read_text(encoding="utf-8"))
            last = float(meta.get("last_write", 0))
        except (OSError, ValueError):
            last = ws.stat().st_mtime
        if now - last > retention_h * 3600:
            shutil.rmtree(ws, ignore_errors=True)
            stats["workspaces_deleted"] += 1
            continue
        for run in ws.glob("runs/*/*"):
            if RUN_RE.match(run.name):
                started = int(run.name.split("-")[0])
                if now - started > min(run_retention_h, max_age_h) * 3600:
                    shutil.rmtree(run, ignore_errors=True)
                    stats["runs_deleted"] += 1
        for case in ws.glob("cases/*/*"):
            try:
                if case.is_file() and now - case.stat().st_mtime > max_age_h * 3600:
                    case.unlink()
                    stats["cases_deleted"] += 1
            except OSError:
                pass
    return stats


def usage(data_dir: Path, now: float | None = None) -> dict:
    """Counts for the instructor page: never names, never case text."""
    now = time.time() if now is None else now
    base = Path(data_dir) / "ws"
    out = {"workspaces": 0, "active_24h": 0, "cases": 0, "runs": 0, "runs_24h": 0, "bytes": 0,
           "by_tool": {}}
    if not base.is_dir():
        return out
    for ws in base.iterdir():
        if not ws.is_dir():
            continue
        out["workspaces"] += 1
        try:
            last = float(json.loads((ws / "meta.json").read_text(encoding="utf-8")).get("last_write", 0))
        except (OSError, ValueError):
            last = 0
        if now - last < 86400:
            out["active_24h"] += 1
        for case in ws.glob("cases/*/*"):
            out["cases"] += 1
            t = out["by_tool"].setdefault(case.parent.name, {"cases": 0, "runs": 0})
            t["cases"] += 1
        for run in ws.glob("runs/*/*"):
            if RUN_RE.match(run.name):
                out["runs"] += 1
                if now - int(run.name.split("-")[0]) < 86400:
                    out["runs_24h"] += 1
                t = out["by_tool"].setdefault(run.parent.name, {"cases": 0, "runs": 0})
                t["runs"] += 1
        out["bytes"] += tree_size(ws)
    return out
