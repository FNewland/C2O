"""Worked-example mission packages (``c2o.mission/1``).

A mission package is a read-only directory that holds one mission run once
through the tool chain, each tool's case seeded from the previous tool's
approved output::

    <missions>/<id>/
      mission.yaml                      this file's schema (below), with the manifest
      cases/<tool>/<name>.yaml          the case files of each step (and any sibling
                                        files a case names, such as a network file)
      runs/<tool>/<run id>/out/...      what ``c2o-<tool> run --out`` wrote for each case
      runs/<tool>/<run id>/web_result.json   optional: the c2o_web worker's capture
      runs/<tool>/<run id>/status.json       optional
      approvals/<APR id>.yaml           optional: approval records kept as files

``mission.yaml``::

    schema: c2o.mission/1
    id: eosat1                          # = the directory name, [a-z0-9][a-z0-9_-]{0,31}
    version: 1                          # integer, raised when the package is rebuilt
    title: {en: ..., fr: ...}
    description: {en: ..., fr: ...}
    spacecraft: EOSAT-1                 # optional
    built: 2026-12-10                   # optional, date the thread job ran
    compare: {rel_tol: 0.01, abs_tol: 1.0e-9}   # optional, defaults shown
    thread:                             # ordered: upstream first
      - id: orbenv-density              # step id, unique, [a-z0-9][a-z0-9_-]{0,47}
        tool: orbenv                    # tool key (the name after c2o-)
        stage: environment              # optional, a c2o_web chain stage key
        phase: B                        # optional, ECSS phase 0 A B C D E F
        title: {en: ..., fr: ...}       # optional
        notes: {en: ..., fr: ...}       # optional: how the step was run, platform notes
        cases: [cases/orbenv/eosat1_density.yaml]
        seeded_from:                    # optional; step = an earlier step id
          - {step: spacecdf-concept, output: orbit.altitude, value: 513, unit: km,
             into: altitude}
        approval: {schema: c2o.context.approval/1, ...}   # or approvals/APR-0001.yaml
        runs:
          - {id: 1733338920-9c41e0aa12bf, case: cases/orbenv/eosat1_density.yaml,
             dir: runs/orbenv/1733338920-9c41e0aa12bf, show: [orbenv_result.md]}
    manifest:                           # every other file of the package, sha256 hex
      cases/orbenv/eosat1_density.yaml: 3b7d...

``seeded_from`` entries with ``step`` refer to an earlier step; an entry may
instead name an outside ``source`` (``spacecdf``, ``eosat1``, ``standard``).
The approval record follows WORKFLOW_AND_NAVIGATION.md section 3.4; its
``content_sha`` is :func:`content_sha` of the step's case files. Its optional
``actions`` (open findings carried with the decision) are checked: each has an
``id`` unique in the package, an ``owner`` seat, a ``due`` review gate
(:data:`GATES`) and a ``text`` (a string or ``{en, fr}``); ``assigned``
(the owner did not sign and was assigned by the deciders) and ``merges``
(ids folded into this one) are optional.

:func:`load` reads and checks a package and raises :class:`MissionError` with
every problem found; :func:`check` returns the problems without raising;
:func:`build_manifest` and :func:`write_manifest` are for the job that writes a
package. Only the standard library and PyYAML are used.
"""
from __future__ import annotations

import hashlib
import os
import re
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

import yaml

SCHEMA = "c2o.mission/1"
APPROVAL_SCHEMA = "c2o.context.approval/1"
ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
STEP_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
TOOL_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
# the case-name rule of the c2o_web workspaces, so a case can be copied under its own name
CASE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,62}(\.[A-Za-z0-9_-]{1,16})?\.ya?ml$")
RUN_RE = re.compile(r"^[0-9]{10}-[0-9a-f]{12}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
PHASES = ("0", "A", "B", "C", "D", "E", "F")
DECISIONS = ("approved", "approved_with_changes", "rejected")
GATES = ("MDR", "PRR", "SRR", "PDR", "CDR", "QR", "AR", "ORR", "FRR", "LRR", "CRR", "ELR", "MCR")
ACTION_KEYS = {"id", "owner", "due", "text", "assigned", "merges"}
SOURCE_KINDS = ("spacecdf", "eosat1", "standard", "author", "catalogue", "mission")
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_FILES = 5000
MAX_DEPTH = 8


class MissionError(ValueError):
    """A package that does not pass :func:`check`; ``problems`` lists them all."""

    def __init__(self, problems: list[dict]):
        self.problems = problems
        super().__init__("; ".join(f"{p['code']} {p.get('where', '')}: {p.get('detail', '')}".strip()
                                   for p in problems[:10]))


@dataclass
class Run:
    id: str
    case: str
    dir: str
    show: list[str] = field(default_factory=list)


@dataclass
class Step:
    id: str
    tool: str
    cases: list[str]
    stage: str | None = None
    phase: str | None = None
    title: dict = field(default_factory=dict)
    seeded_from: list[dict] = field(default_factory=list)
    approval: dict | None = None
    approval_file: str | None = None
    runs: list[Run] = field(default_factory=list)
    notes: dict = field(default_factory=dict)

    @property
    def upstream(self) -> list[str]:
        """Ids of the earlier steps this step was seeded from, in order, no repeats."""
        out: list[str] = []
        for s in self.seeded_from:
            if s.get("step") and s["step"] not in out:
                out.append(s["step"])
        return out


@dataclass
class Mission:
    id: str
    root: Path
    version: int
    title: dict
    description: dict
    thread: list[Step]
    manifest: dict[str, str]
    spacecraft: str | None = None
    built: str | None = None
    rel_tol: float = 0.01
    abs_tol: float = 1e-9

    def steps_for(self, tool: str) -> list[Step]:
        return [s for s in self.thread if s.tool == tool]

    def step(self, step_id: str) -> Step | None:
        return next((s for s in self.thread if s.id == step_id), None)

    @property
    def tools(self) -> list[str]:
        out: list[str] = []
        for s in self.thread:
            if s.tool not in out:
                out.append(s.tool)
        return out

    def downstream(self, step_id: str) -> list[str]:
        return [s.id for s in self.thread if step_id in s.upstream]

    def path(self, rel: str) -> Path:
        """Absolute path of a file listed in the manifest (KeyError otherwise)."""
        if rel not in self.manifest:
            raise KeyError(rel)
        return self.root / rel

    def text(self, rel: str) -> str:
        return self.path(rel).read_text(encoding="utf-8")


# ---------------------------------------------------------------------- hashing
def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def content_sha(manifest: dict[str, str], files: list[str]) -> str:
    """Digest of a step's approved content: SHA-256 of ``path NUL sha LF`` lines,
    sorted by path, over the given package files (their manifest hashes)."""
    h = hashlib.sha256()
    for rel in sorted(files):
        h.update(f"{rel}\0{manifest[rel]}\n".encode("utf-8"))
    return h.hexdigest()


def package_files(root: Path) -> list[str]:
    """Every regular file under ``root`` except mission.yaml, posix relative paths.
    Raises MissionError on links, special files, too deep or too many files."""
    root = Path(root)
    out: list[str] = []
    problems: list[dict] = []
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        d = Path(dirpath)
        for name in list(dirnames):
            if (d / name).is_symlink():
                problems.append(_p("file.link", (d / name).relative_to(root).as_posix()))
                dirnames.remove(name)
        for name in filenames:
            p = d / name
            rel = p.relative_to(root).as_posix()
            if rel == "mission.yaml":
                continue
            if p.is_symlink() or not p.is_file():
                problems.append(_p("file.link", rel))
                continue
            if len(PurePosixPath(rel).parts) > MAX_DEPTH:
                problems.append(_p("file.depth", rel))
                continue
            out.append(rel)
    if len(out) > MAX_FILES:
        problems.append(_p("file.count", "", f"{len(out)} files, at most {MAX_FILES}"))
    if problems:
        raise MissionError(problems)
    return sorted(out)


def build_manifest(root: Path) -> dict[str, str]:
    """The manifest a package should carry: every file but mission.yaml."""
    return {rel: sha256_file(Path(root) / rel) for rel in package_files(root)}


def write_manifest(root: Path) -> dict[str, str]:
    """Rewrite ``manifest:`` in ``root/mission.yaml`` from the files on disk, and fill
    each inline approval's ``content_sha``. For the job that writes a package."""
    root = Path(root)
    doc = yaml.safe_load((root / "mission.yaml").read_text(encoding="utf-8"))
    man = build_manifest(root)
    for st in doc.get("thread") or []:
        if isinstance(st, dict) and isinstance(st.get("approval"), dict):
            cases = [c for c in st.get("cases") or [] if c in man]
            st["approval"]["content_sha"] = content_sha(man, cases)
    doc["manifest"] = man
    (root / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100),
                                       encoding="utf-8")
    return man


# ---------------------------------------------------------------------- checking
def _p(code: str, where: str = "", detail: str = "") -> dict:
    return {"code": code, "where": where, "detail": detail}


def _safe_rel(v: Any) -> bool:
    if not isinstance(v, str) or not v or "\\" in v or "\x00" in v:
        return False
    pp = PurePosixPath(v)
    return not pp.is_absolute() and ".." not in pp.parts and "." not in pp.parts and not v.startswith("~") \
        and len(pp.parts) <= MAX_DEPTH and not re.match(r"^[A-Za-z]:", v)


def _bilingual(v: Any) -> bool:
    return isinstance(v, dict) and all(isinstance(v.get(k), str) and v[k].strip() for k in ("en", "fr"))


def _check_approval(rec: Any, where: str, step_cases: list[str], run_ids: set[str],
                    manifest: dict[str, str], problems: list[dict]) -> dict | None:
    if not isinstance(rec, dict):
        problems.append(_p("approval.type", where, "a mapping or a path to one"))
        return None
    if rec.get("schema") != APPROVAL_SCHEMA:
        problems.append(_p("approval.schema", where, f"expected {APPROVAL_SCHEMA}"))
    for k in ("id", "rationale", "content_sha"):
        if not isinstance(rec.get(k), str) or not rec[k].strip():
            problems.append(_p("approval.missing", f"{where}.{k}"))
    if rec.get("decision") not in DECISIONS:
        problems.append(_p("approval.decision", f"{where}.decision", f"one of {', '.join(DECISIONS)}"))
    by = rec.get("decided_by")
    if not isinstance(by, list) or not by or not all(isinstance(d, dict) and d.get("at") and
                                                     (d.get("person") or d.get("role")) for d in by):
        problems.append(_p("approval.decided_by", f"{where}.decided_by",
                           "a list of {person or role, at}"))
    if rec.get("decision") == "approved_with_changes" and not rec.get("changes"):
        problems.append(_p("approval.changes", f"{where}.changes"))
    for i, ev in enumerate(rec.get("evidence") or []):
        if isinstance(ev, dict) and ev.get("run") and ev["run"] not in run_ids:
            problems.append(_p("approval.evidence", f"{where}.evidence[{i}]", f"run {ev['run']} is not in this step"))
    acts = rec.get("actions")
    if acts is not None:
        if not isinstance(acts, list):
            problems.append(_p("approval.actions", f"{where}.actions", "a list"))
            acts = []
        for i, a in enumerate(acts):
            aw = f"{where}.actions[{i}]"
            if not isinstance(a, dict):
                problems.append(_p("approval.actions", aw, "a mapping"))
                continue
            bad = sorted(set(a) - ACTION_KEYS)
            if bad:
                problems.append(_p("approval.actions", aw, f"unknown keys {bad}"))
            for k in ("id", "owner"):
                if not isinstance(a.get(k), str) or not a[k].strip():
                    problems.append(_p("approval.actions", f"{aw}.{k}"))
            if a.get("due") not in GATES:
                problems.append(_p("approval.actions", f"{aw}.due", f"a review gate, one of {' '.join(GATES)}"))
            t = a.get("text")
            if not ((isinstance(t, str) and t.strip()) or _bilingual(t)):
                problems.append(_p("approval.actions", f"{aw}.text", "a string or a mapping with en and fr"))
    cs = rec.get("content_sha")
    if isinstance(cs, str) and all(c in manifest for c in step_cases):
        want = content_sha(manifest, step_cases)
        if cs != want:
            problems.append(_p("approval.content_sha", f"{where}.content_sha",
                               "does not match the step's case files"))
    return rec


def check(root: Path, verify_hashes: bool = True) -> tuple[Mission | None, list[dict]]:
    """Read and check a package. Returns (mission or None, problems). Codes:

    ``mission.missing`` no mission.yaml; ``mission.yaml`` does not parse;
    ``mission.schema`` / ``mission.id`` / ``mission.field`` header errors;
    ``thread.*`` step errors; ``file.*`` path errors (``file.missing``: a path
    named in mission.yaml or the manifest is not there; ``file.unlisted``: a file
    on disk not in the manifest; ``file.link``); ``manifest.hash`` a file whose
    SHA-256 differs; ``approval.*`` approval record errors.
    """
    root = Path(root)
    problems: list[dict] = []
    my = root / "mission.yaml"
    if not my.is_file() or my.is_symlink():
        return None, [_p("mission.missing", "mission.yaml")]
    try:
        doc = yaml.safe_load(my.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as exc:
        return None, [_p("mission.yaml", "mission.yaml", str(exc)[:200])]
    if not isinstance(doc, dict):
        return None, [_p("mission.yaml", "mission.yaml", "not a mapping")]
    if doc.get("schema") != SCHEMA:
        problems.append(_p("mission.schema", "schema", f"expected {SCHEMA}"))
    mid = doc.get("id")
    if not isinstance(mid, str) or not ID_RE.match(mid):
        problems.append(_p("mission.id", "id", "lower-case letters, digits, - and _"))
    elif mid != root.name:
        problems.append(_p("mission.id", "id", f"{mid!r} is not the directory name {root.name!r}"))
    if not isinstance(doc.get("version"), int) or isinstance(doc.get("version"), bool):
        problems.append(_p("mission.field", "version", "an integer"))
    for k in ("title", "description"):
        if not _bilingual(doc.get(k)):
            problems.append(_p("mission.field", k, "a mapping with non-empty en and fr"))
    cmp_ = doc.get("compare") or {}
    rel_tol, abs_tol = 0.01, 1e-9
    if not isinstance(cmp_, dict):
        problems.append(_p("mission.field", "compare"))
    else:
        try:
            rel_tol = float(cmp_.get("rel_tol", rel_tol))
            abs_tol = float(cmp_.get("abs_tol", abs_tol))
            if rel_tol < 0 or abs_tol < 0:
                raise ValueError
        except (TypeError, ValueError):
            problems.append(_p("mission.field", "compare", "rel_tol and abs_tol are numbers >= 0"))

    # manifest against the disk
    manifest = doc.get("manifest")
    if not isinstance(manifest, dict) or not manifest:
        problems.append(_p("manifest.missing", "manifest"))
        manifest = {}
    clean_manifest: dict[str, str] = {}
    for rel, sha in manifest.items():
        if not _safe_rel(rel) or rel == "mission.yaml":
            problems.append(_p("file.path", f"manifest.{rel}"))
        elif not isinstance(sha, str) or not SHA_RE.match(sha):
            problems.append(_p("manifest.sha", f"manifest.{rel}", "64 lower-case hex digits"))
        else:
            clean_manifest[rel] = sha
    try:
        on_disk = set(package_files(root))
    except MissionError as exc:
        problems += exc.problems
        on_disk = set()
    for rel in sorted(on_disk - set(manifest)):
        problems.append(_p("file.unlisted", rel))
    for rel, sha in sorted(clean_manifest.items()):
        if rel not in on_disk:
            problems.append(_p("file.missing", rel, "listed in the manifest"))
        elif verify_hashes:
            p = root / rel
            if p.stat().st_size > MAX_FILE_BYTES:
                problems.append(_p("file.size", rel, f"over {MAX_FILE_BYTES // (1024 * 1024)} MB"))
            elif sha256_file(p) != sha:
                problems.append(_p("manifest.hash", rel, "SHA-256 differs from the manifest"))

    def need_file(rel, where):
        if not _safe_rel(rel):
            problems.append(_p("file.path", where, str(rel)))
            return False
        if rel not in clean_manifest:
            problems.append(_p("file.missing", where, f"{rel} is not in the manifest"))
            return False
        return True

    # the thread
    thread = doc.get("thread")
    steps: list[Step] = []
    if not isinstance(thread, list) or not thread:
        problems.append(_p("thread.missing", "thread"))
        thread = []
    seen: set[str] = set()
    for i, st in enumerate(thread):
        w = f"thread[{i}]"
        if not isinstance(st, dict):
            problems.append(_p("thread.type", w))
            continue
        sid = st.get("id")
        if not isinstance(sid, str) or not STEP_RE.match(sid):
            problems.append(_p("thread.id", f"{w}.id"))
            sid = f"_{i}"
        elif sid in seen:
            problems.append(_p("thread.duplicate", f"{w}.id", sid))
        w = f"thread.{sid}"
        tool = st.get("tool")
        if not isinstance(tool, str) or not TOOL_RE.match(tool):
            problems.append(_p("thread.tool", f"{w}.tool"))
            tool = ""
        phase = st.get("phase")
        if phase is not None:
            phase = str(phase)
            if phase not in PHASES:
                problems.append(_p("thread.phase", f"{w}.phase", "one of 0 A B C D E F"))
        stage = st.get("stage")
        if stage is not None and (not isinstance(stage, str) or not TOOL_RE.match(stage)):
            problems.append(_p("thread.stage", f"{w}.stage"))
            stage = None
        title = st.get("title") or {}
        if title and not _bilingual(title):
            problems.append(_p("thread.title", f"{w}.title", "a mapping with non-empty en and fr"))
        notes = st.get("notes") or {}
        if notes and not _bilingual(notes):
            problems.append(_p("thread.notes", f"{w}.notes", "a mapping with non-empty en and fr"))
            notes = {}
        cases = st.get("cases")
        if not isinstance(cases, list) or not cases:
            problems.append(_p("thread.cases", f"{w}.cases", "a non-empty list of package paths"))
            cases = []
        good_cases = []
        for j, c in enumerate(cases):
            if need_file(c, f"{w}.cases[{j}]"):
                if not str(c).lower().endswith((".yaml", ".yml")):
                    problems.append(_p("thread.cases", f"{w}.cases[{j}]", "a YAML case file"))
                elif not CASE_NAME_RE.match(PurePosixPath(c).name):
                    problems.append(_p("thread.cases", f"{w}.cases[{j}]", "file name not usable as a case name"))
                else:
                    good_cases.append(c)
        seeds = st.get("seeded_from") or []
        if not isinstance(seeds, list):
            problems.append(_p("thread.seeded_from", f"{w}.seeded_from"))
            seeds = []
        for j, s in enumerate(seeds):
            if not isinstance(s, dict):
                problems.append(_p("thread.seeded_from", f"{w}.seeded_from[{j}]"))
            elif s.get("step") is not None:
                if s["step"] not in seen:
                    problems.append(_p("thread.seed_order", f"{w}.seeded_from[{j}]",
                                       f"{s['step']} is not an earlier step"))
            elif s.get("source") not in SOURCE_KINDS:
                problems.append(_p("thread.seeded_from", f"{w}.seeded_from[{j}]",
                                   f"step, or source one of {', '.join(SOURCE_KINDS)}"))
        runs: list[Run] = []
        for j, r in enumerate(st.get("runs") or []):
            rw = f"{w}.runs[{j}]"
            if not isinstance(r, dict) or not isinstance(r.get("id"), str) or not RUN_RE.match(r["id"]):
                problems.append(_p("thread.run", rw, "id like 1733338920-9c41e0aa12bf"))
                continue
            if r.get("case") not in good_cases:
                problems.append(_p("thread.run", f"{rw}.case", "one of the step's cases"))
            d = r.get("dir")
            if not _safe_rel(d):
                problems.append(_p("file.path", f"{rw}.dir"))
                continue
            d = d.rstrip("/")
            if not any(k.startswith(d + "/out/") for k in clean_manifest):
                problems.append(_p("file.missing", f"{rw}.dir", f"{d}/out/ has no files in the manifest"))
            show = r.get("show") or []
            if not isinstance(show, list):
                problems.append(_p("thread.run", f"{rw}.show"))
                show = []
            for k, name in enumerate(show):
                need_file(f"{d}/out/{name}" if isinstance(name, str) and "/" not in name else None,
                          f"{rw}.show[{k}]")
            runs.append(Run(r["id"], str(r.get("case")), d, [s for s in show if isinstance(s, str)]))
        appr = st.get("approval")
        appr_file = None
        rec = None
        if appr is None:
            problems.append(_p("approval.missing", f"{w}.approval"))
        else:
            if isinstance(appr, str):
                if need_file(appr, f"{w}.approval"):
                    appr_file = appr
                    try:
                        appr = yaml.safe_load((root / appr).read_text(encoding="utf-8"))
                    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
                        problems.append(_p("approval.type", f"{w}.approval", str(exc)[:200]))
                        appr = None
                else:
                    appr = None
            if appr is not None:
                rec = _check_approval(appr, f"{w}.approval", good_cases, {r.id for r in runs},
                                      clean_manifest, problems)
        steps.append(Step(sid, tool, good_cases, stage, phase, title if isinstance(title, dict) else {},
                          [s for s in seeds if isinstance(s, dict)], rec, appr_file, runs, notes))
        seen.add(sid)
    names: dict[tuple[str, str], str] = {}
    for st in steps:           # a case is copied into a workspace under its own file name
        for c in st.cases:
            key = (st.tool, PurePosixPath(c).name)
            if key in names and names[key] != c:
                problems.append(_p("thread.case_name", f"thread.{st.id}.cases", f"{key[1]} twice for {st.tool}"))
            names[key] = c
    action_ids: dict[str, str] = {}
    for st in steps:           # action ids are unique across the package (merged ids are listed, not reused)
        for a in (st.approval or {}).get("actions") or []:
            if isinstance(a, dict) and isinstance(a.get("id"), str):
                if a["id"] in action_ids:
                    problems.append(_p("approval.actions", f"thread.{st.id}.approval.actions",
                                       f"{a['id']} also in {action_ids[a['id']]}"))
                action_ids[a["id"]] = st.id
    if problems:
        return None, problems
    m = Mission(id=mid, root=root, version=doc["version"], title=doc["title"],
                description=doc["description"], thread=steps, manifest=clean_manifest,
                spacecraft=doc.get("spacecraft"), built=str(doc["built"]) if doc.get("built") else None,
                rel_tol=rel_tol, abs_tol=abs_tol)
    return m, []


def load(root: Path, verify_hashes: bool = True) -> Mission:
    """Read and check a package; MissionError lists every problem."""
    m, problems = check(root, verify_hashes)
    if problems:
        raise MissionError(problems)
    return m


def discover(base: Path | None) -> dict[str, Path]:
    """Package directories under ``base`` (those with a mission.yaml), by id. A
    missing ``base`` gives an empty map; names starting with ``_`` are fixtures
    and are skipped."""
    out: dict[str, Path] = {}
    if base is None or not Path(base).is_dir():
        return out
    for d in sorted(Path(base).iterdir()):
        if d.is_dir() and not d.is_symlink() and ID_RE.match(d.name) and (d / "mission.yaml").is_file():
            out[d.name] = d
    return out
