"""Running cases: the queue, the child process, its limits, and reading the result.

One run = one child process (``worker.py``) in a fresh folder under the
person's workspace::

    runs/<tool>/<id>/spec.json        what to run (written here, never by the browser)
    runs/<tool>/<id>/input/           the tool's EOSAT-1 examples (copies) and, for a
                                      saved case, the person's own case files on top
    runs/<tool>/<id>/out/             what the tool writes with --out (result .md,
                                      NUMBERS.md, figures, attachments)
    runs/<tool>/<id>/web_result.json  exit status, checks, scalars, custom-view series
    runs/<tool>/<id>/status.json      queued / running / done / failed / timeout
    runs/<tool>/<id>/log.txt          the child's own stdout and stderr

Limits on the child: address space ``run_mem_mb``, CPU seconds and a wall-clock
``run_timeout_s`` (the whole process group is killed), largest file
``run_file_mb``, 256 open files, no core dumps, one thread for the maths
libraries, a scrubbed environment, and the audit-hook sandbox of worker.py.
At most ``concurrency`` runs at once, ``queue`` waiting, one per person.
"""
from __future__ import annotations

import asyncio
import json
import os
import re
import shutil
import signal
import sys
import time
from pathlib import Path

import yaml

from .config import Config
from . import registry
from .registry import Tool
from .workspace import Workspace, WorkspaceError

_SRC = str(Path(__file__).resolve().parents[1])
BOOT = ("import sys; sys.path.insert(0, sys.argv[1]); "
        "from c2o_web import worker; sys.exit(worker.main(sys.argv[2:]))")
FIGURE_EXT = (".png", ".svg")
# Case metadata for the coming mission-context and approve-baseline design: stored in
# the person's case file and shown with the result, removed from the copy the tool
# runs (tools refuse unknown keys), not checked or enforced yet.
#   context:     {phase: "B", element: "EOSAT-1 > EPS > battery", baseline: "PDR-2"}
#   seeded_from: [{tool: thermnet, case: hot.yaml, output: battery.max_c, value: 31.2}]
META_KEYS = ("context", "seeded_from")


def case_meta(doc) -> dict:
    """The metadata a case carries (only the known shapes; anything else is dropped)."""
    out: dict = {}
    if not isinstance(doc, dict):
        return out
    ctx = doc.get("context")
    if isinstance(ctx, dict):
        out["context"] = {k: str(ctx[k]) for k in ("phase", "element", "baseline") if ctx.get(k) is not None}
    seeds = doc.get("seeded_from")
    if isinstance(seeds, list):
        out["seeded_from"] = [{k: (s[k] if isinstance(s[k], (int, float)) else str(s[k]))
                               for k in ("tool", "case", "output", "value", "unit", "into", "version") if s.get(k) is not None}
                              for s in seeds[:50] if isinstance(s, dict)]
    return out
_DRIVE = re.compile(r"^[A-Za-z]:[\\/]")


# ---------------------------------------------------------------------- case checks
def check_case_text(text: str) -> tuple[object, list[dict]]:
    """Parse a case and list what the site refuses before running it.

    Problems are ``{"key": catalogue key, "where": dotted path, ...}``. File
    names inside a case are fine (``network: my_network.yaml``) as long as they
    stay in the case's own folder: no absolute path, no ``..``, no ``~``.
    """
    try:
        doc = yaml.safe_load(text)
    except yaml.YAMLError as exc:
        mark = getattr(exc, "problem_mark", None)
        return None, [{"key": "err.yaml", "line": (mark.line + 1) if mark else None,
                       "detail": str(getattr(exc, "problem", "") or exc)[:200]}]
    problems: list[dict] = []
    if not isinstance(doc, dict):
        return doc, [{"key": "err.not_mapping", "where": ""}]
    if not isinstance(doc.get("schema"), str):
        problems.append({"key": "err.no_schema", "where": "schema"})

    def walk(v, where):
        if isinstance(v, dict):
            for k, x in v.items():
                walk(x, f"{where}.{k}" if where else str(k))
        elif isinstance(v, list):
            for i, x in enumerate(v):
                walk(x, f"{where}[{i}]")
        elif isinstance(v, str):
            if "\x00" in v:
                problems.append({"key": "err.path", "where": where})
                return
            parts = re.split(r"[\\/]", v)
            if ".." in (p.strip() for p in parts):
                problems.append({"key": "err.path", "where": where})
            elif not any(c.isspace() for c in v) and (v.startswith(("/", "~", "\\")) or _DRIVE.match(v)):
                problems.append({"key": "err.path", "where": where})
    walk(doc, "")
    return doc, problems


# ---------------------------------------------------------------------- limits
def _limits(cfg: Config):
    def apply():  # runs in the child between fork and exec
        import resource
        os.setsid()
        mem = cfg.run_mem_mb * 1024 * 1024
        for res, val in ((resource.RLIMIT_AS, mem),
                         (resource.RLIMIT_CPU, cfg.run_timeout_s + 5),
                         (resource.RLIMIT_FSIZE, cfg.run_file_mb * 1024 * 1024),
                         (resource.RLIMIT_NOFILE, 256),
                         (resource.RLIMIT_CORE, 0)):
            try:
                resource.setrlimit(res, (val, val))
            except (ValueError, OSError):
                pass
        os.nice(5)
    return apply


def child_env(cfg: Config, run_dir: Path, lang: str) -> dict:
    env = {
        "PATH": "/usr/local/bin:/usr/bin:/bin",
        "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
        "HOME": str(run_dir), "TMPDIR": str(run_dir / "tmp"),
        "MPLBACKEND": "Agg", "MPLCONFIGDIR": str(Path(cfg.data_dir).resolve() / "mplcache"),
        "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
        "NUMEXPR_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1", "PYTHONIOENCODING": "utf-8",
        "C2O_LANG": lang,
    }
    if cfg.eosat1_root:
        env["C2O_EOSAT1"] = cfg.eosat1_root
    if cfg.numbers_file:
        env["C2O_O1_NUMBERS"] = cfg.numbers_file
    return env


def find_repo_root(starts) -> Path | None:
    for s in starts:
        if s is None:
            continue
        for d in [Path(s).resolve(), *Path(s).resolve().parents]:
            if (d / "sim" / "configs" / "eosat1").is_dir():
                return d
    return None


class Runner:
    def __init__(self, cfg: Config, tools: dict[str, Tool]):
        self.cfg = cfg
        self.tools = tools
        self.sem = asyncio.Semaphore(cfg.concurrency)
        self.waiting = 0
        self.running = 0
        self.busy_people: set[str] = set()
        self.tasks: set[asyncio.Task] = set()
        self.started_total = 0
        (Path(cfg.data_dir) / "mplcache").mkdir(parents=True, exist_ok=True)
        self._read_roots = self._compute_read_roots()
        self._repo = find_repo_root([t.root for t in self.tools.values()] + [self.cfg.eosat1_root])

    def _compute_read_roots(self) -> list[str]:
        roots: list[str] = list(self.cfg.extra_read_roots)
        for t in self.tools.values():
            for p in (t.root, t.src_dir):
                if p:
                    roots.append(str(p))
        try:
            import importlib.util
            spec = importlib.util.find_spec("c2o_core")
            if spec and spec.origin:
                core_pkg = Path(spec.origin).resolve().parent
                roots.append(str(core_pkg.parents[1] if core_pkg.parent.name == "src" else core_pkg))
        except (ImportError, ValueError):
            pass
        if self.cfg.eosat1_root:
            roots.append(self.cfg.eosat1_root)
        if self.cfg.numbers_file:
            roots.append(str(Path(self.cfg.numbers_file).parent))
        repo = find_repo_root([t.root for t in self.tools.values()] + [Path(roots[-1]) if roots else None])
        if repo is not None:
            roots += [str(repo / "sim" / "configs" / "eosat1"), str(repo / "books"),
                      str(repo / "design" / "docs" / "assets" / "fonts")]
        return sorted(set(roots))

    # -- one child process
    def _tool_sandbox(self, tool: Tool | None) -> dict:
        """The exceptions a tool declared (registry.web_options), as worker spec keys."""
        w = (tool.web if tool is not None else None) or {}
        out: dict = {}
        if w.get("loopback"):
            out["net"] = "loopback"
        if w.get("child_modules"):
            out["child_modules"] = list(w["child_modules"])
        if w.get("read") and self._repo is not None:
            out["extra_read"] = [str(self._repo / r) for r in w["read"] if (self._repo / r).is_dir()]
        return out

    async def _exec(self, run_dir: Path, spec: dict, lang: str, tool: Tool | None = None) -> tuple[str, dict]:
        (run_dir / "tmp").mkdir(exist_ok=True)
        extra = self._tool_sandbox(tool)
        spec = {**spec, "allow_read": self._read_roots + extra.pop("extra_read", []),
                "allow_write": [str(Path(self.cfg.data_dir).resolve() / "mplcache")],
                "sys_path": list(self.cfg.extra_sys_path), **extra}
        (run_dir / "spec.json").write_text(json.dumps(spec), encoding="utf-8")
        log = open(run_dir / "log.txt", "wb")
        try:
            proc = await asyncio.create_subprocess_exec(
                sys.executable, "-I", "-B", "-c", BOOT, _SRC, str(run_dir / "spec.json"),
                cwd=str(run_dir), env=child_env(self.cfg, run_dir, lang), stdin=asyncio.subprocess.DEVNULL,
                stdout=log, stderr=log, preexec_fn=_limits(self.cfg))
            try:
                await asyncio.wait_for(proc.wait(), timeout=self.cfg.run_timeout_s)
                state = "finished"
            except asyncio.TimeoutError:
                state = "timeout"
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
                await proc.wait()
        finally:
            log.close()
        try:
            res = json.loads((run_dir / "web_result.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            res = {"exit_code": None, "error": None}
            if state == "finished":
                state = "crashed"
        res["returncode"] = proc.returncode
        return state, res

    # -- describe (cached per tool version)
    async def describe(self, tool: Tool) -> dict:
        if tool.describe is not None:
            return tool.describe
        d = Path(self.cfg.data_dir).resolve() / "describe" / tool.key
        cache = d / "describe.json"
        try:
            cached = json.loads(cache.read_text(encoding="utf-8"))
            if cached.get("_version") == tool.version:
                tool.describe = cached
                return cached
        except (OSError, ValueError):
            pass
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)
        async with self.sem:
            state, res = await self._exec(d, {"mode": "describe", "tool": tool.key,
                                              "cli_module": tool.cli_module}, "en")
        res["_version"] = tool.version
        res["_state"] = state
        tool.describe = res
        cache.write_text(json.dumps(res), encoding="utf-8")
        return res

    # -- runs
    def _prepare_input(self, tool: Tool, ws: Workspace, run_dir: Path, source: str, name: str) -> str:
        inp = run_dir / "input"
        inp.mkdir()
        if tool.examples_dir and tool.examples_dir.is_dir():
            for ex in tool.examples.values():
                dst = inp / ex.id
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ex.path, dst)
            # sibling data files the examples read (CSV, JSON), never links or big files
            for p in tool.examples_dir.rglob("*"):
                rel = p.relative_to(tool.examples_dir)
                if (p.is_file() and not p.is_symlink() and p.suffix in (".csv", ".json", ".txt", ".md")
                        and p.stat().st_size < 512 * 1024 and len(rel.parts) <= 4):
                    dst = inp / rel
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(p, dst)
        self._copy_inputs(tool, inp)
        if source == "example":
            if name not in tool.examples:
                raise WorkspaceError("err.no_example")
            if (inp / name).parent != inp:
                self._copy_inputs(tool, (inp / name).parent)          # beside an example in a sub-folder
            self._localise(tool, inp / name)
            return str(inp / name)
        from . import mission_values
        cdir = ws.cases_dir(tool.key)
        for c in ws.list_cases(tool.key):
            shutil.copyfile(cdir / c["name"], inp / c["name"])
            if c["name"] != name:              # a sibling the case may name: the tool reads it too,
                self._strip_meta(inp / c["name"])   # and refuses the metadata keys
                self._resolve_sibling(ws, inp / c["name"])
        target = inp / name
        self._localise(tool, target)
        try:
            doc = yaml.safe_load(target.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError):
            doc = None
        # values the case takes from the SpaceCDF register ({register: key}) are written into the
        # copy the tool reads; the saved case keeps the reference (mission_values.py)
        resolved, reg_meta = mission_values.resolve_for_run(ws, doc)
        if isinstance(doc, dict) and (reg_meta or any(k in doc for k in META_KEYS)):
            self._meta = case_meta(doc)
            if reg_meta:
                self._meta["register"] = reg_meta["register"]
                self._meta["seeded_from"] = [*self._meta.get("seeded_from", []), *reg_meta["rows"]][:50]
            target.write_text(yaml.safe_dump({k: v for k, v in resolved.items() if k not in META_KEYS},
                                             sort_keys=False, allow_unicode=True), encoding="utf-8")
        return str(target)

    @staticmethod
    def _resolve_sibling(ws: Workspace, path: Path) -> None:
        """A sibling case the run may read: its register references are resolved too. One that
        cannot be resolved is left as written (the run that names it reports the problem)."""
        from . import mission_values
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
            resolved, meta = mission_values.resolve_for_run(ws, doc)
        except (OSError, yaml.YAMLError, UnicodeDecodeError, WorkspaceError):
            return
        if meta:
            path.write_text(yaml.safe_dump(resolved, sort_keys=False, allow_unicode=True), encoding="utf-8")

    def _copy_inputs(self, tool: Tool, inp: Path) -> None:
        """The repository data files a tool declared (``inputs``), copied beside the cases."""
        for i in (tool.web or {}).get("inputs", []):
            if self._repo is None:
                return
            src = (self._repo / i["path"]).resolve()
            if (src.is_file() and not (self._repo / i["path"]).is_symlink() and src.is_relative_to(self._repo.resolve())
                    and src.stat().st_size < 1024 * 1024):
                dst = inp / src.name
                if not dst.exists():
                    shutil.copyfile(src, dst)

    @staticmethod
    def _localise(tool: Tool, case: Path) -> None:
        if not (tool.web or {}).get("inputs"):
            return
        try:
            text = case.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return
        new = registry.localise_inputs(tool, text)
        if new != text:
            case.write_text(new, encoding="utf-8")

    @staticmethod
    def _strip_meta(path: Path) -> None:
        """Remove the case metadata from a sibling file in the run's input (never from the saved case)."""
        try:
            doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError, UnicodeDecodeError):
            return
        if isinstance(doc, dict) and any(k in doc for k in META_KEYS):
            path.write_text(yaml.safe_dump({k: v for k, v in doc.items() if k not in META_KEYS},
                                           sort_keys=False, allow_unicode=True), encoding="utf-8")

    def queue_state(self) -> dict:
        return {"running": self.running, "waiting": self.waiting, "slots": self.cfg.concurrency,
                "queue": self.cfg.queue, "started_total": self.started_total}

    def submit(self, tool: Tool, ws: Workspace, source: str, name: str, lang: str) -> str:
        """Start a run; returns its id. Raises WorkspaceError when busy or refused."""
        if ws.person_id in self.busy_people:
            raise WorkspaceError("err.one_at_a_time")
        if self.waiting >= self.cfg.queue:
            raise WorkspaceError("err.queue_full")
        if source == "case":
            text = ws.read_case(tool.key, name)
            _doc, problems = check_case_text(text)
            if problems:
                raise WorkspaceError("err.case_refused", problems=problems)
        ws.check_quota(self.cfg.user_quota_mb)
        ws.touch()
        run_id, run_dir = ws.new_run(tool.key)
        self._meta = {}
        case_path = self._prepare_input(tool, ws, run_dir, source, name)
        (run_dir / "out").mkdir()
        status = {"state": "queued", "tool": tool.key, "source": source, "case": name,
                  "lang": lang, "created": time.time(), **self._meta}
        self._status(run_dir, status)
        self.busy_people.add(ws.person_id)
        self.waiting += 1
        task = asyncio.ensure_future(self._run(tool, ws, run_dir, case_path, status, lang))
        self.tasks.add(task)
        task.add_done_callback(self.tasks.discard)
        self.started_total += 1
        return run_id

    @staticmethod
    def _status(run_dir: Path, status: dict) -> None:
        tmp = run_dir / "status.json.tmp"
        tmp.write_text(json.dumps(status), encoding="utf-8")
        os.replace(tmp, run_dir / "status.json")

    async def _run(self, tool: Tool, ws: Workspace, run_dir: Path, case_path: str, status: dict,
                   lang: str) -> None:
        try:
            async with self.sem:
                self.waiting -= 1
                self.running += 1
                status.update(state="running", started=time.time())
                self._status(run_dir, status)
                try:
                    state, res = await self._exec(run_dir, {
                        "mode": "run", "tool": tool.key, "cli_module": tool.cli_module,
                        "case": case_path, "out": str(run_dir / "out"), "lang": lang}, lang, tool)
                finally:
                    self.running -= 1
            if state == "finished":
                state = "done" if res.get("exit_code") in (0, 1) and not res.get("error") else "failed"
            status.update(state=state, finished=time.time(), exit_code=res.get("exit_code"),
                          passed=res.get("passed"), error=res.get("error"),
                          denied=bool(res.get("denied")))
            self._status(run_dir, status)
        except Exception as exc:  # noqa: BLE001
            status.update(state="failed", error=f"{type(exc).__name__}: {exc}", finished=time.time())
            self._status(run_dir, status)
        finally:
            self.busy_people.discard(ws.person_id)
            try:
                ws.prune_runs(tool.key, self.cfg.max_runs_kept)
            except OSError:
                pass

    async def drain(self) -> None:
        if self.tasks:
            await asyncio.gather(*list(self.tasks), return_exceptions=True)


# ---------------------------------------------------------------------- reading results
def parse_numbers(md: str) -> tuple[list[str], list[list[str]]]:
    """The NUMBERS.md table (header, rows); empty when there is none."""
    lines = [ln.strip() for ln in md.splitlines() if ln.strip().startswith("|")]
    if len(lines) < 2:
        return [], []

    def cells(ln):
        return [c.strip() for c in ln.strip().strip("|").split("|")]
    head = cells(lines[0])
    rows = [cells(ln) for ln in lines[2:] if not set(ln.replace("|", "").strip()) <= set("-: ")]
    rows = [r for r in rows if r != head]
    return head, rows


_CHECK_LINE = re.compile(r"^\s*[-*]\s+\*\*(\w+)\*\*\s+(.*)$")


def checks_from_markdown(md: str) -> list[dict]:
    """Fallback when the tool's CaseResult was not captured: "- **pass** name: detail"."""
    out = []
    for ln in md.splitlines():
        m = _CHECK_LINE.match(ln)
        if m and m.group(1).lower() in ("pass", "fail", "passed", "failed", "ok", "réussi", "échec"):
            name, _, detail = m.group(2).partition(": ")
            out.append({"name": name, "passed": m.group(1).lower() in ("pass", "passed", "ok", "réussi"),
                        "detail": detail})
    return out


def read_run(run_dir: Path) -> dict:
    try:
        status = json.loads((run_dir / "status.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        status = {"state": "unknown"}
    out = {"status": status}
    if status.get("state") in ("queued", "running"):
        return out
    try:
        res = json.loads((run_dir / "web_result.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        res = {}
    od = run_dir / "out"
    files = sorted(p.name for p in od.iterdir() if p.is_file() and not p.is_symlink()) if od.is_dir() else []
    md_name = next((f for f in files if f.endswith("_result.md")), None)
    md = (od / md_name).read_text(encoding="utf-8", errors="replace") if md_name else res.get("stdout", "")
    numbers_md = (od / "NUMBERS.md").read_text(encoding="utf-8", errors="replace") if "NUMBERS.md" in files else ""
    head, rows = parse_numbers(numbers_md)
    checks = res.get("checks")
    if checks is None:
        checks = checks_from_markdown(md)
    out.update({
        "title": res.get("title"), "kind": res.get("kind"), "exit_code": res.get("exit_code"),
        "error": res.get("error"), "passed": res.get("passed"), "seconds": res.get("seconds"),
        "checks": checks, "scalars": res.get("scalars") or {}, "markdown": md,
        "numbers": {"head": head, "rows": rows},
        "figures": [f for f in files if f.endswith(FIGURE_EXT)],
        "files": files, "view": res.get("view"), "viz": res.get("viz"), "denied": bool(res.get("denied")),
        "stderr": (res.get("stderr") or "")[-4000:] if res.get("exit_code") not in (0, 1) else "",
    })
    return out
