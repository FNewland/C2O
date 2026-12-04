"""Stale results: evidence whose inputs no longer match the controlled configuration.

books/D2 Appendix D.4: a result is stale when the hash of the inputs it was produced from no
longer matches the configuration at the review's baseline. The pack lists every stale result with
the requirements (and VCD lines) that rest on it.

A results manifest (``c2o.review_pack.results/1``) records, for each result file, the inputs it
was produced from and their hashes at the time it was produced::

    results:
      - id: RES-PWR-001
        file: ../results/power_budget_run.json       # relative to the manifest
        tool: sim/tools/power_budget.py
        produced: 2026-12-01
        inputs: [subsystems/eps.yaml, orbit.yaml, "subsystems/aocs.yaml:mass_properties.mass_kg"]
        supports: [SR-PWR-001, SR-PWR-002]
        input_shas: {...}          # written by ``c2o-review_pack stamp``
        inputs_sha: ...            # SHA-256 over the sorted "ref sha" lines

An input is a configuration file (hashed as ``git hash-object`` does, so it equals the blob
SHA of the committed file), a key ``file.yaml:key.path`` (SHA-256 of the canonical JSON of the
value as written, read through ``c2o_core.eosat1``) or ``file:<path>`` relative to the manifest
(git blob SHA). A result marked ``ci: true`` is re-run on every configuration change by continuous
integration and is reported as such, never as stale.

No git command is run: the baseline tag is a label; the configuration checked is the one on disk
(check out the tag first).
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

RESULTS_SCHEMA = "c2o.review_pack.results/1"
RESULT_KEYS = {"id", "file", "tool", "produced", "inputs", "supports", "input_shas", "inputs_sha",
               "ci", "note", "version"}
FILE_KEYS = {"schema", "title", "note", "config_root", "results"}


class StaleError(ValueError):
    pass


def _git_blob_sha(data: bytes) -> str:
    try:
        from c2o_core.eosat1 import git_blob_sha
        return git_blob_sha(data)
    except ImportError:  # pragma: no cover
        h = hashlib.sha1()
        h.update(b"blob %d\0" % len(data))
        h.update(data)
        return h.hexdigest()


def value_sha(value) -> str:
    blob = json.dumps(value, sort_keys=True, default=str, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def combined_sha(shas: dict[str, str]) -> str:
    text = "".join(f"{k} {v}\n" for k, v in sorted(shas.items()))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class ResultRecord:
    id: str
    file: str
    tool: str = ""
    produced: str = ""
    inputs: list[str] = field(default_factory=list)
    supports: list[str] = field(default_factory=list)
    input_shas: dict[str, str] = field(default_factory=dict)
    inputs_sha: str = ""
    ci: bool = False
    note: str = ""
    version: str = ""

    def as_record(self) -> dict:
        d = {"id": self.id, "file": self.file}
        for k in ("tool", "version", "produced"):
            if getattr(self, k):
                d[k] = getattr(self, k)
        d["inputs"] = list(self.inputs)
        if self.supports:
            d["supports"] = list(self.supports)
        if self.ci:
            d["ci"] = True
        if self.note:
            d["note"] = self.note
        if self.input_shas:
            d["input_shas"] = dict(sorted(self.input_shas.items()))
        if self.inputs_sha:
            d["inputs_sha"] = self.inputs_sha
        return d


@dataclass
class Manifest:
    results: list[ResultRecord]
    path: Path
    config_root: str = ""
    title: str = ""
    note: str = ""


def load_manifest(path: str | Path) -> Manifest:
    path = Path(path)
    d = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(d, dict) or d.get("schema") != RESULTS_SCHEMA:
        raise StaleError(f"{path}: schema must be {RESULTS_SCHEMA}")
    bad = set(d) - FILE_KEYS
    if bad:
        raise StaleError(f"{path}: unknown keys {sorted(bad)}")
    recs, seen = [], set()
    for i, r in enumerate(d.get("results") or []):
        bad = set(r) - RESULT_KEYS
        if bad:
            raise StaleError(f"{path}: results[{i}]: unknown keys {sorted(bad)}")
        if not r.get("id") or r["id"] in seen or not r.get("file"):
            raise StaleError(f"{path}: results[{i}] needs a unique id and a file")
        seen.add(r["id"])
        recs.append(ResultRecord(id=str(r["id"]), file=str(r["file"]), tool=str(r.get("tool", "")),
                                 produced=str(r.get("produced", "")), inputs=[str(x) for x in r.get("inputs") or []],
                                 supports=[str(x) for x in r.get("supports") or []],
                                 input_shas={str(k): str(v) for k, v in (r.get("input_shas") or {}).items()},
                                 inputs_sha=str(r.get("inputs_sha", "")), ci=bool(r.get("ci", False)),
                                 note=str(r.get("note", "")), version=str(r.get("version", ""))))
    return Manifest(recs, path, str(d.get("config_root", "")), str(d.get("title", "")), str(d.get("note", "")))


def config_root_of(m: Manifest, override: str | Path | None = None) -> Path:
    if override:
        return Path(override)
    if m.config_root:
        return (m.path.parent / m.config_root).resolve()
    from c2o_core import eosat1
    return eosat1.default_root()


class _Reader:
    """Reads input refs under one configuration root (the loader is made only when a key is asked)."""

    def __init__(self, root: Path, base: Path):
        self.root, self.base, self._cfg = Path(root), Path(base), None

    def cfg(self):
        if self._cfg is None:
            from c2o_core import eosat1
            self._cfg = eosat1.load(self.root, numbers=None)
        return self._cfg

    def sha(self, ref: str) -> str | None:
        """Hash of one input, or None when the input does not exist."""
        if ref.startswith("file:"):
            p = (self.base / ref[5:]).resolve()
            return _git_blob_sha(p.read_bytes()) if p.is_file() else None
        if ":" in ref:
            rel = ref.split(":", 1)[0]
            if not (self.root / rel).is_file():
                return None
            try:
                return value_sha(self.cfg().raw(ref))
            except (KeyError, ValueError):
                return None
        p = self.root / ref
        return _git_blob_sha(p.read_bytes()) if p.is_file() else None


def current_shas(rec: ResultRecord, root: Path, base: Path) -> dict[str, str | None]:
    rd = _Reader(root, base)
    return {ref: rd.sha(ref) for ref in rec.inputs}


def stamp(m: Manifest, ids: list[str] | None = None, root: str | Path | None = None,
          write: bool = True) -> list[str]:
    """Record the present input hashes of the named results (all when ids is None)."""
    root = config_root_of(m, root)
    done = []
    for rec in m.results:
        if ids and rec.id not in ids:
            continue
        shas = current_shas(rec, root, m.path.parent)
        missing = [k for k, v in shas.items() if v is None]
        if missing:
            raise StaleError(f"{rec.id}: inputs not found under {root}: {missing}")
        rec.input_shas = {k: str(v) for k, v in shas.items()}
        rec.inputs_sha = combined_sha(rec.input_shas)
        done.append(rec.id)
    if ids:
        unknown = set(ids) - {r.id for r in m.results}
        if unknown:
            raise StaleError(f"no result ids {sorted(unknown)} in {m.path}")
    if write:
        doc = {"schema": RESULTS_SCHEMA}
        if m.title:
            doc["title"] = m.title
        if m.note:
            doc["note"] = m.note
        if m.config_root:
            doc["config_root"] = m.config_root
        doc["results"] = [r.as_record() for r in m.results]
        m.path.write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True, width=100),
                          encoding="utf-8", newline="\n")
    return done


def _result_passed(path: Path) -> bool | None:
    if not path.is_file() or path.suffix.lower() != ".json":
        return None
    try:
        d = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if isinstance(d, dict):
        if "passed" in d:
            return bool(d["passed"])
        if "exit_status" in d:
            return d["exit_status"] == 0
    return None


def check(m: Manifest, root: str | Path | None = None, evidence=(), vcd_lines=()) -> list[dict]:
    """Status of every result: current, stale, unstamped, missing (file or input) or ci.

    ``evidence`` (se_trace Evidence records) adds requirements: an evidence record whose document
    is the result file names the requirement it closes. ``vcd_lines`` gives their VCD status.
    """
    root = config_root_of(m, root)
    base = m.path.parent
    ev_by_file: dict[Path, list[str]] = {}
    for e in evidence:
        doc = getattr(e, "document", "") or ""
        if not doc:
            continue
        p = Path(doc)
        if not p.is_absolute():
            p = Path(getattr(e, "base", ".")) / p
        ev_by_file.setdefault(p.resolve(), []).append(e.requirement)
    vstat = {ln.id: ln.status for ln in vcd_lines}
    out = []
    for rec in m.results:
        f = (base / rec.file).resolve()
        reqs = list(dict.fromkeys(rec.supports + ev_by_file.get(f, [])))
        row = {"id": rec.id, "file": rec.file, "tool": rec.tool, "produced": rec.produced,
               "requirements": reqs, "vcd": {r: vstat[r] for r in reqs if r in vstat},
               "passed": _result_passed(f), "changed": [], "missing_inputs": []}
        if rec.ci:
            row["status"] = "ci"
        elif not f.is_file():
            row["status"] = "missing-file"
        elif not rec.inputs_sha:
            row["status"] = "unstamped"
        else:
            now = current_shas(rec, root, base)
            row["missing_inputs"] = [k for k, v in now.items() if v is None]
            row["changed"] = [k for k, v in now.items() if v is not None and rec.input_shas.get(k) != v]
            if row["missing_inputs"]:
                row["status"] = "missing-input"
            elif combined_sha({k: str(v) for k, v in now.items()}) != rec.inputs_sha:
                row["status"] = "stale"
            else:
                row["status"] = "current"
        out.append(row)
    return out


def stale_rows(rows: list[dict]) -> list[dict]:
    return [r for r in rows if r["status"] in ("stale", "missing-input", "missing-file", "unstamped")]
