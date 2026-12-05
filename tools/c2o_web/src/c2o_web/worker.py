"""The child process that runs one case (or describes one tool) for the web front-end.

The server never imports a tool. It writes ``spec.json`` into a fresh run
directory and starts::

    python -I -B -c "<bootstrap>" spec.json

with resource limits set before ``exec`` (address space, CPU seconds, file
size, open files, no core dumps) and a wall-clock timeout. Before any tool
code runs, this module installs a Python audit hook that

* refuses every write, rename, delete or directory change outside the run
  directory (and the shared matplotlib cache);
* refuses every read or directory listing outside the run directory, the
  Python installation and installed packages, the tools' own folders
  (examples, benchmarks, data), the EOSAT-1 configuration, the book fonts
  and the public system data folders (``/usr/share``: fonts, time zones);
* refuses starting processes and opening network sockets.

So a case file that names ``/etc/passwd`` or ``../../other-user/case.yaml``
fails with "permission denied" even if the tool would follow the path.

Modes (``spec["mode"]``):

``run``       call ``<tool>.cli.main(["run", "--input", case, "--out", out,
              "--plot", "--format", "md", "--lang", lang])``, capture the
              ``CaseResult`` the tool returns, and write ``web_result.json``
              (exit status, checks, scalars, structured result, custom-view
              series).
``describe``  import ``<tool>.cases`` and report its run kinds and the
              allowed-key sets (``*_KEYS``), for the form editor.
"""
from __future__ import annotations

import contextlib
import io
import json
import math
import os
import sys
import time
import traceback

_MAX_SERIES = 1500        # points per custom-view series sent to the browser


# ---------------------------------------------------------------------- confinement
class Sandbox:
    """Path rules enforced by the audit hook (see module docstring)."""

    def __init__(self, write_roots, read_roots):
        self.write = [self._norm(p) for p in write_roots if p]
        self.read = [self._norm(p) for p in read_roots if p] + self.write
        self.denied: list[str] = []

    @staticmethod
    def _norm(p) -> str:
        return os.path.realpath(os.fsdecode(p))

    @staticmethod
    def _under(p: str, roots) -> bool:
        for r in roots:
            if p == r or p.startswith(r.rstrip(os.sep) + os.sep):
                return True
        return False

    def check_read(self, path) -> None:
        if path is None or isinstance(path, int):
            return
        p = self._norm(path)
        if not self._under(p, self.read):
            self.denied.append(p)
            raise PermissionError(f"c2o-web: reading {p} is not allowed for a case")

    def check_write(self, path) -> None:
        if path is None or isinstance(path, int):
            return
        p = self._norm(path)
        if not self._under(p, self.write):
            self.denied.append(p)
            raise PermissionError(f"c2o-web: writing {p} is not allowed for a case")


_WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND
_DENY_EVENTS = {
    "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.spawn", "os.fork",
    "os.forkpty", "pty.spawn", "socket.connect", "socket.bind", "socket.getaddrinfo",
    "socket.sendto", "webbrowser.open", "os.kill", "os.killpg",
}
_WRITE_PATH_EVENTS = {
    "os.remove", "os.rmdir", "os.mkdir", "os.chmod", "os.chown", "os.truncate", "os.utime",
    "os.chflags", "os.lchflags", "os.setxattr", "os.removexattr", "shutil.rmtree", "os.mkfifo",
    "os.mknod",
}
_TWO_PATH_EVENTS = {"os.rename", "os.replace", "os.link", "os.symlink", "shutil.copyfile",
                    "shutil.copytree", "shutil.move"}
_READ_PATH_EVENTS = {"os.listdir", "os.scandir", "os.chdir", "os.listxattr", "os.getxattr",
                     "glob.glob", "glob.glob/2"}


def install(box: Sandbox) -> None:
    def hook(event, args):
        if event == "open":
            path, mode, flags = (list(args) + [None, None, None])[:3]
            if isinstance(path, int) or path is None:
                return
            write = bool(mode and any(c in str(mode) for c in "wax+")) or bool(
                isinstance(flags, int) and flags & _WRITE_FLAGS)
            (box.check_write if write else box.check_read)(path)
        elif event in _DENY_EVENTS:
            raise PermissionError(f"c2o-web: {event} is not allowed for a case")
        elif event in _WRITE_PATH_EVENTS:
            if args:
                box.check_write(args[0])
        elif event in _TWO_PATH_EVENTS:
            for a in args[:2]:
                if isinstance(a, (str, bytes, os.PathLike)):
                    box.check_write(a)
        elif event in _READ_PATH_EVENTS:
            a = args[0] if args else None
            if event.startswith("glob.") and isinstance(a, (str, bytes)):
                a = os.path.dirname(os.fsdecode(a)) or "."
                # the pattern's fixed head is what gets listed
                while any(ch in a for ch in "*?["):
                    a = os.path.dirname(a) or "."
            if a is None:
                a = "."
            box.check_read(a)
    sys.addaudithook(hook)


# ---------------------------------------------------------------------- helpers
def _text(x, lang):
    if hasattr(x, "render"):
        try:
            return x.render(lang)
        except Exception:  # noqa: BLE001
            return str(x)
    return "" if x is None else str(x)


def _jsonable(x, depth=0):
    """Best-effort conversion of a tool's result data to JSON (numpy, paths, Msg)."""
    if depth > 40:
        return str(x)
    if x is None or isinstance(x, (bool, int, str)):
        return x
    if isinstance(x, float):
        return x if math.isfinite(x) else None
    if isinstance(x, dict):
        return {str(k): _jsonable(v, depth + 1) for k, v in x.items()}
    if isinstance(x, (list, tuple, set)):
        return [_jsonable(v, depth + 1) for v in x]
    tolist = getattr(x, "tolist", None)
    if callable(tolist):
        try:
            return _jsonable(tolist(), depth + 1)
        except Exception:  # noqa: BLE001
            pass
    item = getattr(x, "item", None)
    if callable(item):
        try:
            return _jsonable(item(), depth + 1)
        except Exception:  # noqa: BLE001
            pass
    if hasattr(x, "render"):
        return _text(x, "en")
    return str(x)


def downsample(xs, ys_by_name, limit=_MAX_SERIES):
    """Keep at most ``limit`` points per series (every n-th point plus the last)."""
    n = len(xs)
    if n <= limit:
        return list(xs), {k: list(v) for k, v in ys_by_name.items()}
    step = math.ceil(n / limit)
    idx = list(range(0, n, step))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    return [xs[i] for i in idx], {k: [v[i] for i in idx] for k, v in ys_by_name.items()}


def checks_of(res, lang) -> list[dict]:
    out = []
    for c in getattr(res, "checks", []) or []:
        out.append({"name": _text(getattr(c, "name", ""), lang),
                    "passed": bool(getattr(c, "passed", False)),
                    "detail": _text(getattr(c, "detail", ""), lang)})
    return out


# ---------------------------------------------------------------------- modes
def _run(spec: dict) -> dict:
    import importlib
    from . import views

    lang = spec.get("lang", "en")
    cli = importlib.import_module(spec["cli_module"])
    captured: list = []

    def wrap(fn):
        def inner(*a, **kw):
            r = fn(*a, **kw)
            captured.append((a[0] if a else kw.get("path"), r))
            return r
        inner.__wrapped__ = fn
        return inner

    patched = []
    for mod in (cli, sys.modules.get(spec["cli_module"].rsplit(".", 1)[0] + ".cases")):
        if mod is not None and callable(getattr(mod, "run_case", None)):
            patched.append((mod, mod.run_case))
            mod.run_case = wrap(mod.run_case)
    argv = ["run", "--input", spec["case"], "--out", spec["out"], "--plot", "--format", "md",
            "--lang", lang]
    stdout, stderr = io.StringIO(), io.StringIO()
    t0 = time.monotonic()
    code, error = 0, None
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        try:
            rc = cli.main(argv)
            code = int(rc or 0)
        except SystemExit as exc:  # argparse, or a tool that exits
            code = exc.code if isinstance(exc.code, int) else (0 if exc.code is None else 2)
            if not isinstance(exc.code, int) and exc.code is not None:
                error = str(exc.code)
        except PermissionError as exc:
            code, error = 3, str(exc)
        except Exception as exc:  # noqa: BLE001  (a case error is the user's to fix)
            code, error = 2, f"{type(exc).__name__}: {exc}"
            traceback.print_exc(file=stderr)
    for mod, fn in patched:
        mod.run_case = fn
    # A tool may call run_case again inside its own run (struct's method status runs its
    # benchmarks, which run other examples): keep the result of the case this run is for.
    want = os.path.realpath(spec["case"])
    def _same(path):
        try:
            return os.path.realpath(os.fspath(path)) == want
        except TypeError:
            return False
    mine = [r for path, r in captured if _same(path)]
    res = mine[0] if mine else (captured[0][1] if captured else None)
    out = {"exit_code": code, "error": error, "seconds": round(time.monotonic() - t0, 3),
           "stdout": stdout.getvalue()[-200_000:], "stderr": stderr.getvalue()[-20_000:]}
    if res is not None:
        out["kind"] = getattr(res, "kind", None)
        out["title"] = _text(getattr(res, "title", ""), lang)
        out["passed"] = bool(getattr(res, "passed", code == 0))
        out["checks"] = checks_of(res, lang)
        out["scalars"] = _jsonable(getattr(res, "scalars", {}) or {})
        data = dict(getattr(res, "data", {}) or {})
        data.pop("_plot", None)
        out["result"] = _jsonable(data)
        try:
            out["view"] = views.extract(spec["tool"], res)
        except Exception as exc:  # noqa: BLE001  (a view is a bonus, never a failure)
            out["view"] = None
            out["view_error"] = f"{type(exc).__name__}: {exc}"
        try:                                # the graphic view (adapters/, static/viz/)
            from . import adapters
            out["viz"] = adapters.adapt(spec["tool"], adapters.normalise(res, lang, spec["tool"]))
        except Exception as exc:  # noqa: BLE001  (a picture is a bonus, never a failure)
            out["viz"] = None
            out["viz_error"] = f"{type(exc).__name__}: {exc}"
    return out


def _describe(spec: dict) -> dict:
    import importlib
    base = spec["cli_module"].rsplit(".", 1)[0]
    out: dict = {"kinds": [], "key_sets": {}, "version": None, "doc": None}
    try:
        pkg = importlib.import_module(base)
        out["version"] = getattr(pkg, "__version__", None)
    except Exception as exc:  # noqa: BLE001
        out["error"] = f"{type(exc).__name__}: {exc}"
        return out
    try:
        cases = importlib.import_module(base + ".cases")
    except Exception as exc:  # noqa: BLE001
        out["cases_error"] = f"{type(exc).__name__}: {exc}"
        return out
    out["doc"] = (cases.__doc__ or "").strip()[:4000] or None
    runners = getattr(cases, "RUNNERS", None)
    if isinstance(runners, dict):
        out["kinds"] = [str(k) for k in runners]
    for name, val in vars(cases).items():
        if name.endswith("_KEYS") and isinstance(val, (set, frozenset)) and all(
                isinstance(v, str) for v in val):
            out["key_sets"][name] = sorted(val)
    return out


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    spec_path = os.path.realpath(argv[0])
    with open(spec_path, encoding="utf-8") as fh:
        spec = json.load(fh)
    run_dir = os.path.dirname(spec_path)
    os.chdir(run_dir)
    for p in spec.get("sys_path", []):
        if p not in sys.path:
            sys.path.insert(0, p)
    sys.dont_write_bytecode = True
    os.environ.update({"MPLBACKEND": "Agg", "HOME": run_dir, "TMPDIR": os.path.join(run_dir, "tmp")})
    os.makedirs(os.environ["TMPDIR"], exist_ok=True)
    read_roots = list(spec.get("allow_read", [])) + [p for p in sys.path if p]
    # public system data: fonts (matplotlib scans for them), time zones
    read_roots += [sys.prefix, sys.base_prefix, sys.exec_prefix, "/usr/share", "/usr/local/share",
                   "/etc/fonts", "/dev/null", "/dev/urandom"]
    box = Sandbox([run_dir] + list(spec.get("allow_write", [])), read_roots)
    # Import what the result handling needs before the hook is in place.
    from . import views  # noqa: F401
    from . import adapters
    adapters.preload()
    install(box)
    mode = spec.get("mode", "run")
    try:
        out = _run(spec) if mode == "run" else _describe(spec)
    except Exception as exc:  # noqa: BLE001
        out = {"exit_code": 4, "error": f"{type(exc).__name__}: {exc}"}
    out["denied"] = box.denied[:20]
    with open(os.path.join(run_dir, "web_result.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, default=str)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
