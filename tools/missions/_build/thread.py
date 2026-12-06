"""The thread job: run a mission once through the tools as a seeded thread.

Used by ``eosat1_thread.py``. One :class:`Thread` holds the package folder, a
scratch c2o_web data folder and the state of the steps done so far, so the
thread can be built a step at a time (``--only``) and frozen at the end.

Each step: build its case files from templates with ``c2o_core.seed``, save
them in the scratch workspace, run each through the c2o_web runner (the same
sandboxed child the tools host uses, so ``web_result.json`` carries ``view``
and ``viz``), copy the run into the package, and keep the approval record.
A tool whose case cannot run in the sandbox runs through the same worker
function without the sandbox (``sandbox=False``); the step records it.
"""
from __future__ import annotations

import asyncio
import copy
import datetime as _dt
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import yaml

from c2o_core import mission, seed
from c2o_core.seed import Seed

REPO = Path(__file__).resolve().parents[3]
TOOLS = REPO / "tools"
KEEP_OUT_EXT = (".md", ".png", ".svg", ".csv", ".json", ".yaml", ".yml", ".txt", ".html", ".inp", ".dat", ".xml",
                ".reqif", ".sdoc", ".tex", ".d", ".log")
MAX_OUT_FILE = 4 * 1024 * 1024


def now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class Thread:
    def __init__(self, package: Path, work: Path, mission_id: str = "eosat1"):
        self.pkg = Path(package)
        self.work = Path(work)
        self.id = mission_id
        self.state_path = self.work / "state.json"
        self.state: dict = json.loads(self.state_path.read_text()) if self.state_path.is_file() else {"steps": {}}
        self._runner = None
        self._tools = None
        self._ws = None

    # ------------------------------------------------------------------ c2o_web
    def _web(self):
        if self._runner is None:
            from c2o_web import registry, runner as runner_mod, workspace
            from c2o_web.config import Config
            cfg = Config(data_dir=self.work / "web-data", run_timeout_s=600, run_mem_mb=3072, concurrency=1,
                         user_quota_mb=2000, max_runs_kept=500)
            self._cfg = cfg
            self._tools = registry.discover(frozenset())
            self._runner = runner_mod.Runner(cfg, self._tools)
            self._ws = workspace.Workspace(cfg.data_dir, "thread-job")
        return self._runner, self._tools, self._ws

    def run_dir(self, step: str, case: str | None = None) -> Path:
        """The package folder of a step's run (the first, or the one for ``case``)."""
        st = self.state["steps"][step]
        for r in st["runs"]:
            if case is None or Path(r["case"]).name == case:
                return self.pkg / r["dir"]
        raise KeyError(f"{step}: no run for {case}")

    def out(self, step: str, output: str, case: str | None = None):
        """One upstream output value (for approval texts and findings)."""
        return seed.read_output(self.run_dir(step, case), output)[0]

    def result(self, step: str, case: str | None = None) -> dict:
        return json.loads((self.run_dir(step, case) / "web_result.json").read_text(encoding="utf-8"))

    def checks(self, step: str, case: str | None = None) -> list[dict]:
        return self.result(step, case).get("checks") or []

    # ------------------------------------------------------------------ a step
    def step(self, sid: str, tool: str, *, phase: str, stage: str, title: dict, cases: list[dict],
             approval: dict | None = None, outside: list[dict] | None = None, sandbox: bool = True,
             lang: str = "en", notes: dict | None = None) -> dict:
        """Build, run and record one step.

        ``cases``: each ``{name, template (path or mapping), seeds [Seed], drop [paths],
        context, sibling (bool: a file a case names, not run), text (ready YAML text)}``.
        ``outside``: extra ``seeded_from`` rows for the step (sources that are not a
        single case value, e.g. "eosat1: subsystems/eps.yaml by reference").
        ``notes``: ``{en, fr}`` kept on the step in mission.yaml (how the step was run,
        e.g. outside the sandbox, and why).
        """
        rec = {"id": sid, "tool": tool, "phase": phase, "stage": stage, "title": title, "cases": [], "runs": [],
               "seeded_from": [], "sandbox": sandbox}
        cdir = self.pkg / "cases" / tool
        cdir.mkdir(parents=True, exist_ok=True)
        old = self.state["steps"].get(sid)
        if old:                                              # a rebuild replaces the step's files
            for r in old.get("runs", []):
                shutil.rmtree(self.pkg / r["dir"], ignore_errors=True)
            for c in old.get("cases", []):
                (self.pkg / c).unlink(missing_ok=True)
        runs = {s: self.run_dir(s) for s, st in self.state["steps"].items() if st.get("runs") and s != sid}
        for s_id, st in self.state["steps"].items():
            if s_id != sid:
                for r in st.get("runs") or []:
                    runs[f"{s_id}/{Path(r['case']).name}"] = self.pkg / r["dir"]
        step_cases = {s: (st["tool"], Path(st["runs"][0]["case"]).name)
                      for s, st in self.state["steps"].items() if st.get("runs")}
        to_run = []
        for c in cases:
            name = c["name"]
            if c.get("text") is not None:
                text, rows = c["text"], []
            else:
                tpl = c["template"]
                if not isinstance(tpl, dict):
                    tpl = yaml.safe_load(Path(tpl).read_text(encoding="utf-8"))
                tpl = copy.deepcopy(tpl)
                for path in c.get("drop") or []:
                    _drop(tpl, path)
                doc, rows = seed.seed_case(tpl, c.get("seeds") or [], runs, step_cases,
                                           context=c.get("context") or {"phase": phase})
                if c.get("meta") is False:        # a file other tools' cases read as data
                    doc = seed.strip_meta(doc)
                text = seed.dump_case(doc)
            (cdir / name).write_text(text, encoding="utf-8")
            rec["cases"].append(f"cases/{tool}/{name}")
            for r in seed.mission_rows(rows):
                if r not in rec["seeded_from"]:
                    rec["seeded_from"].append(r)
            if not c.get("sibling"):
                to_run.append(name)
        for r in outside or []:
            if r not in rec["seeded_from"]:
                rec["seeded_from"].append(r)
        for name in to_run:
            run = self._run(tool, name, [Path(p).name for p in rec["cases"]], sandbox, lang)
            rec["runs"].append(run)
            print(f"  {sid}: {name}: {run['state']} passed={run.get('passed')} "
                  f"checks={run.get('n_checks')} failed={run.get('failed')} viz={run.get('viz')}"
                  + (f" ERROR {run['error']}" if run.get("error") else ""), flush=True)
        if approval:
            rec["approval"] = approval
        if notes:
            rec["notes"] = notes
        self.state["steps"][sid] = rec
        self.save()
        return rec

    def record(self, sid: str, tool: str, *, phase: str, stage: str, title: dict, case_texts: dict[str, str],
               out_files: dict[str, str | bytes], web_result: dict | None = None, seeded_from: list[dict] | None = None,
               approval: dict | None = None) -> dict:
        """A step whose outputs were produced outside the tools (SpaceCDF, the simulator
        configuration check): write its case files and a run folder from given files."""
        old = self.state["steps"].get(sid)
        if old:
            for r in old.get("runs", []):
                shutil.rmtree(self.pkg / r["dir"], ignore_errors=True)
            for c in old.get("cases", []):
                (self.pkg / c).unlink(missing_ok=True)
        cdir = self.pkg / "cases" / tool
        cdir.mkdir(parents=True, exist_ok=True)
        rec = {"id": sid, "tool": tool, "phase": phase, "stage": stage, "title": title, "cases": [], "runs": [],
               "seeded_from": seeded_from or [], "sandbox": None}
        for name, text in case_texts.items():
            (cdir / name).write_text(text, encoding="utf-8")
            rec["cases"].append(f"cases/{tool}/{name}")
        rid = f"{int(time.time()):010d}-{os.urandom(6).hex()}"
        rdir = self.pkg / "runs" / tool / rid
        (rdir / "out").mkdir(parents=True)
        for name, data in out_files.items():
            p = rdir / "out" / name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data if isinstance(data, bytes) else data.encode("utf-8"))
        first = next(iter(case_texts))
        (rdir / "status.json").write_text(json.dumps({"state": "done", "tool": tool, "source": "case",
                                                       "case": first, "lang": "en"}), encoding="utf-8")
        if web_result is not None:
            (rdir / "web_result.json").write_text(json.dumps(web_result), encoding="utf-8")
        rec["runs"].append({"id": rid, "case": f"cases/{tool}/{first}", "dir": f"runs/{tool}/{rid}", "state": "done",
                            "passed": (web_result or {}).get("passed")})
        if approval:
            rec["approval"] = approval
        self.state["steps"][sid] = rec
        self.save()
        return rec

    def approve(self, sid: str, approval: dict) -> None:
        self.state["steps"][sid]["approval"] = approval
        self.save()

    def _run(self, tool: str, name: str, all_names: list[str], sandbox: bool, lang: str) -> dict:
        runner, tools, ws = self._web()
        if tool not in tools:
            raise RuntimeError(f"tool {tool} is not installed")
        t = tools[tool]
        # the workspace holds exactly this step's cases of the tool (plus earlier steps' cases)
        for n in all_names:
            ws.write_case(tool, n, (self.pkg / "cases" / tool / n).read_text(encoding="utf-8"), 2000)

        async def go():
            rid = runner.submit(t, ws, "case", name, lang)
            await runner.drain()
            return rid
        rid = asyncio.run(go())
        src = ws.run_path(tool, rid)
        status = json.loads((src / "status.json").read_text(encoding="utf-8"))
        note = None
        if not sandbox:
            # the same worker function, in a child without the sandbox (the case needs a
            # loopback socket or a file outside the run folder); the sandboxed attempt is kept in log
            spec = json.loads((src / "spec.json").read_text(encoding="utf-8"))
            shutil.rmtree(src / "out", ignore_errors=True)
            (src / "out").mkdir()
            code = ("import json,sys;sys.path.insert(0,sys.argv[1]);from c2o_web import worker;"
                    "spec=json.load(open(sys.argv[2]));import os;os.chdir(os.path.dirname(spec['case']));"
                    "res=worker._run(spec);json.dump(res,open(sys.argv[3],'w'))")
            p = subprocess.run([sys.executable, "-B", "-c", code, str(TOOLS / "c2o_web" / "src"),
                                str(src / "spec.json"), str(src / "web_result.json")],
                               capture_output=True, text=True, timeout=900, cwd=str(src))
            res = json.loads((src / "web_result.json").read_text(encoding="utf-8")) if p.returncode == 0 else {}
            status.update(state="done" if res.get("exit_code") in (0, 1) and not res.get("error") else "failed",
                          exit_code=res.get("exit_code"), passed=res.get("passed"), error=res.get("error"),
                          denied=False, sandbox=False)
            if p.returncode != 0:
                status["error"] = (p.stderr or "")[-400:]
            (src / "status.json").write_text(json.dumps(status), encoding="utf-8")
            note = "run without the c2o_web sandbox"
        dst = self.pkg / "runs" / tool / rid
        (dst / "out").mkdir(parents=True)
        # stored files name no path of the machine that built them (independent check D): the run folder
        # becomes ".", the scratch folder "<work>", the repository "<repo>"
        subs = [(str(src.resolve() / "input") + "/", ""), (str(src.resolve() / "input"), "."),
                (str(src.resolve()) + "/", ""), (str(src.resolve()), "."), (str(src) + "/", ""), (str(src), "."),
                (str(self.work.resolve()), "<work>"), (str(self.work), "<work>"), (str(REPO) + "/", ""),
                (str(REPO), "<repo>")]

        def clean(text: str) -> str:
            for a, b in subs:
                text = text.replace(a, b)
            return text
        for p in sorted((src / "out").rglob("*")):
            if p.is_file() and not p.is_symlink() and p.suffix.lower() in KEEP_OUT_EXT \
                    and p.stat().st_size <= MAX_OUT_FILE and len(p.relative_to(src / "out").parts) <= 3:
                q = dst / "out" / p.relative_to(src / "out")
                q.parent.mkdir(parents=True, exist_ok=True)
                if p.suffix.lower() in (".png",):
                    shutil.copyfile(p, q)
                else:
                    try:
                        q.write_text(clean(p.read_text(encoding="utf-8")), encoding="utf-8")
                    except UnicodeDecodeError:
                        shutil.copyfile(p, q)
        res = {}
        if (src / "web_result.json").is_file():
            res = json.loads(clean((src / "web_result.json").read_text(encoding="utf-8")))
            res.pop("stdout", None)
            res["stderr"] = (res.get("stderr") or "")[-2000:]
            (dst / "web_result.json").write_text(json.dumps(res), encoding="utf-8")
        for k in ("created", "started", "finished"):
            status.pop(k, None)
        (dst / "status.json").write_text(clean(json.dumps(status)), encoding="utf-8")
        if not any((dst / "out").iterdir()):
            (dst / "out" / "run_log.txt").write_text(
                (src / "log.txt").read_text(encoding="utf-8", errors="replace")[-4000:] or "no output\n",
                encoding="utf-8")
        checks = res.get("checks") or []
        return {"id": rid, "case": f"cases/{tool}/{name}", "dir": f"runs/{tool}/{rid}", "state": status.get("state"),
                "passed": res.get("passed"), "n_checks": len(checks),
                "failed": [c.get("name") for c in checks if not c.get("passed")],
                "viz": bool(res.get("viz")), "error": status.get("error") or res.get("error"),
                **({"note": note} if note else {})}

    def save(self) -> None:
        self.work.mkdir(parents=True, exist_ok=True)
        self.state_path.write_text(json.dumps(self.state, indent=1), encoding="utf-8")

    # ------------------------------------------------------------------ freeze
    def _previous_approvals(self) -> dict[str, dict]:
        """The approvals of the package being replaced, by step id (to keep their decision times)."""
        try:
            doc = yaml.safe_load((self.pkg / "mission.yaml").read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            return {}
        return {s["id"]: s["approval"] for s in doc.get("thread") or []
                if isinstance(s, dict) and isinstance(s.get("approval"), dict)}

    def freeze(self, order: list[str], header: dict) -> mission.Mission:
        thread = []
        n = 0
        before = self._previous_approvals()
        for sid in order:
            st = self.state["steps"].get(sid)
            if st is None:
                continue
            n += 1
            ap = dict(st.get("approval") or {})
            ap = {"schema": "c2o.context.approval/1", "id": f"APR-{n:04d}", **ap}
            ap.setdefault("evidence", [{"tool": st["tool"], "run": r["id"]} for r in st["runs"]])
            prev = before.get(sid)
            newest = max((int(r["id"].split("-")[0]) for r in st["runs"]), default=0)
            newest_at = _dt.datetime.fromtimestamp(newest, _dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            if prev and _same_decision(prev, ap) and all(str(p.get("at", "")) > newest_at for p in prev["decided_by"]):
                # an unchanged decision on unchanged evidence keeps its times; a decision never predates its runs
                ap["decided_by"] = [dict(d, at=p.get("at", d.get("at"))) for d, p in zip(ap["decided_by"], prev["decided_by"])]
            assert all(str(d["at"]) >= newest_at for d in ap["decided_by"]), f"{sid}: decision before its runs"
            ap["content_sha"] = ""
            seen = {s["id"] for s in thread}
            seeds = [s for s in st["seeded_from"] if not s.get("step") or s["step"] in seen]
            row = {"id": sid, "tool": st["tool"], "stage": st["stage"], "phase": st["phase"],
                   "title": st["title"], "cases": st["cases"], "seeded_from": seeds, "approval": ap,
                   "runs": [{"id": r["id"], "case": r["case"], "dir": r["dir"]} for r in st["runs"]]}
            if st.get("notes"):
                row["notes"] = st["notes"]
            thread.append(row)
        doc = {"schema": "c2o.mission/1", "id": self.id, **header, "thread": thread}
        (self.pkg / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100),
                                               encoding="utf-8")
        # remove run and case folders no step refers to
        keep_runs = {r["dir"] for s in thread for r in s["runs"]}
        for tooldir in (self.pkg / "runs").iterdir() if (self.pkg / "runs").is_dir() else []:
            for rd in tooldir.iterdir():
                if f"runs/{tooldir.name}/{rd.name}" not in keep_runs:
                    shutil.rmtree(rd)
            if not any(tooldir.iterdir()):
                tooldir.rmdir()
        keep_cases = {c for s in thread for c in s["cases"]}
        for tooldir in (self.pkg / "cases").iterdir():
            for cf in tooldir.iterdir():
                if f"cases/{tooldir.name}/{cf.name}" not in keep_cases:
                    cf.unlink()
            if not any(tooldir.iterdir()):
                tooldir.rmdir()
        self.outside_files = _named_files_outside(self.pkg, thread)
        mission.write_manifest(self.pkg)
        return mission.load(self.pkg)


def _named_files_outside(pkg: Path, thread: list[dict]) -> dict[str, list[str]]:
    """File names a step's case files name that are not among the step's cases (contract rule 3). The tools
    host supplies some of them (a tool's declared inputs, data files of its examples); the caller reports them."""
    import re
    out: dict[str, list[str]] = {}
    for st in thread:
        names = {Path(c).name for c in st["cases"]}
        found = set()
        for c in st["cases"]:
            try:
                doc = yaml.safe_load((pkg / c).read_text(encoding="utf-8"))
            except (OSError, yaml.YAMLError):
                continue
            doc = seed.strip_meta(doc) if isinstance(doc, dict) else doc

            def walk(v):
                if isinstance(v, dict):
                    for x in v.values():
                        walk(x)
                elif isinstance(v, list):
                    for x in v:
                        walk(x)
                elif isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_.-]+\.(ya?ml|csv|json)", v):
                    found.add(v)
            walk(doc)
        missing = sorted(f for f in found if f not in names)
        if missing:
            out[st["id"]] = missing
    return out


def _same_decision(prev: dict, new: dict) -> bool:
    """Same decision by the same seats with the same actions (rationale wording may differ)."""
    seats = lambda a: [(d.get("role"), d.get("seat"), d.get("person")) for d in a.get("decided_by") or []]  # noqa: E731
    acts = lambda a: [(x.get("id"), x.get("text")) for x in a.get("actions") or []]  # noqa: E731
    return prev.get("decision") == new.get("decision") and seats(prev) == seats(new) and acts(prev) == acts(new)


def _drop(doc: dict, path: str) -> None:
    toks = seed.parse_path(path)
    obj = doc
    try:
        for tok in toks[:-1]:
            obj = seed._step(obj, tok, path)
    except seed.SeedError:
        return
    kind, v = toks[-1]
    if kind == "key" and isinstance(obj, dict):
        obj.pop(v, None)
    elif kind == "index" and isinstance(obj, list) and -len(obj) <= v < len(obj):
        del obj[v]
    elif kind == "find" and isinstance(obj, list):
        obj[:] = [x for x in obj if not (isinstance(x, dict) and str(x.get(v[0])) == v[1])]


def approval(decision: str, by: list[tuple[str, str]], rationale: str, *, ci: str, baseline: str, phase: str,
             element: str | None = None, actions: list[dict] | None = None, changes: list[dict] | None = None,
             sources: list[dict] | None = None) -> dict:
    """An approval record (WORKFLOW 3.4). ``by``: (role, seat) pairs; no personal names.
    ``actions``: open findings carried with an approval ("approved with action")."""
    rec = {"ci": ci, "version": 1, "baseline": baseline, "phase": phase}
    if element:
        rec["element"] = element
    rec["decision"] = decision
    if changes:
        rec["changes"] = changes
    rec["proposed_by"] = "c2o-seed"
    if sources:
        rec["sources"] = sources
    rec["decided_by"] = [{"role": role, "seat": seat, "at": now()} for role, seat in by]
    if actions:
        rec["actions"] = actions
        en = lambda t: t["en"] if isinstance(t, dict) else t  # noqa: E731
        rationale = rationale.rstrip() + " Approved with actions: " + " ".join(
            f"[{a['id']}] {en(a['text'])} (owner: {a['owner']}{', assigned' if a.get('assigned') else ''}; "
            f"due {a['due']})" for a in actions)
    rec["rationale"] = rationale
    return rec


__all__ = ["Thread", "Seed", "approval", "REPO", "TOOLS"]
