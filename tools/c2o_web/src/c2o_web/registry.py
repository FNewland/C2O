"""Finding the installed tools, their EOSAT-1 examples and their case types.

A tool appears on the site when it is installed (``pip install tools/<name>``)
and has a console script ``c2o-<key> = "c2o_<name>.cli:main"`` with a ``run``
sub-command (the TOOL_MAP CLI contract). Nothing in c2o_web lists tools by
hand. A tool may also declare itself in the entry-point group ``c2o.tools``
(``<key> = "<package>.cli:main"``) when its script has another name.

The server never imports a tool: discovery reads package metadata and the
files under ``tools/<name>/examples/``; the run kinds and allowed keys come
from a ``describe`` run of the worker (a child process, cached).
"""
from __future__ import annotations

import importlib.util
import re
from dataclasses import dataclass, field
from importlib import metadata
from pathlib import Path

import yaml

from . import chain

KEY_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
SCHEMA_RE = re.compile(r"^c2o\.([a-z0-9_]+)\.([a-z0-9_]+)/(\d+)$")
EXCLUDED = {"core", "web"}
COMMON_KEYS = {"schema", "title", "note", "source", "expect"}
MAX_EXAMPLE_BYTES = 512 * 1024


@dataclass
class Example:
    id: str                 # path relative to the examples folder, posix
    schema: str | None
    title: str
    path: Path


@dataclass
class CaseType:
    schema: str
    kind: str
    examples: list[str] = field(default_factory=list)
    keys: list[str] = field(default_factory=list)          # allowed top-level keys, when known


@dataclass
class Tool:
    key: str
    cli_module: str
    package: str
    dist: str
    version: str
    summary: str
    src_dir: Path | None
    root: Path | None
    examples_dir: Path | None
    examples: dict[str, Example] = field(default_factory=dict)
    describe: dict | None = None
    web: dict = field(default_factory=dict)          # [tool.c2o_web] of the tool's pyproject.toml

    @property
    def stage(self) -> str:
        return chain.place(self.key)[0]

    def title(self, lang: str) -> tuple[str, str]:
        """(text, language of the text)."""
        t = chain.place(self.key)[1]
        if t:
            return t.get(lang) or t["en"], lang if t.get(lang) else "en"
        return self.key, "en"

    def blurb(self, lang: str) -> tuple[str, str]:
        b = chain.place(self.key)[2]
        if b:
            return b.get(lang) or b["en"], lang if b.get(lang) else "en"
        return self.summary or "", "en"

    @property
    def feeds(self) -> list[str]:
        return list(chain.place(self.key)[3])

    def case_types(self) -> list[CaseType]:
        types: dict[str, CaseType] = {}
        for ex in self.examples.values():
            if not ex.schema:
                continue
            m = SCHEMA_RE.match(ex.schema)
            kind = m.group(2) if m else ex.schema
            ct = types.setdefault(ex.schema, CaseType(ex.schema, kind))
            ct.examples.append(ex.id)
        known = {ct.kind for ct in types.values()}
        for k in (self.describe or {}).get("kinds", []) or []:
            m = SCHEMA_RE.match(k)
            if m:          # a tool whose runners are keyed by schema
                if k not in types:
                    types[k] = CaseType(k, m.group(2))
                continue
            if k not in known:
                s = f"c2o.{self.key}.{k}/1"
                types.setdefault(s, CaseType(s, k))
        for ct in types.values():
            ct.keys = self._keys_for(ct)
        return sorted(types.values(), key=lambda c: c.kind)

    def _keys_for(self, ct: CaseType) -> list[str]:
        sets = (self.describe or {}).get("key_sets", {}) or {}
        seen: set[str] = set()
        for ex_id in ct.examples:
            doc = load_yaml(self.examples[ex_id].path)
            if isinstance(doc, dict):
                seen |= set(doc)
        need = seen - COMMON_KEYS
        named = sets.get(f"{ct.kind.upper()}_KEYS")
        if named and need <= set(named):
            best = set(named)
        else:
            cands = [set(v) for v in sets.values() if need and need <= set(v)]
            best = min(cands, key=len) if cands else set()
        keys = sorted((best | seen | {"title", "note"}) - {"schema"})
        return keys


_MODULE_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$")
_REL_RE = re.compile(r"^[A-Za-z0-9_][A-Za-z0-9_.\-]*(/[A-Za-z0-9_][A-Za-z0-9_.\-]*)*$")


def web_options(root: Path | None) -> dict:
    """What a tool asks of the run sandbox, from ``[tool.c2o_web]`` in its pyproject.toml.

    Only these keys are read, each checked here (anything else is ignored)::

        loopback = true                          # sockets on 127.0.0.0/8 and ::1 only
        child_modules = ["pkg.mod"]              # `python -m pkg.mod` children, same sandbox
        read = ["sim/packages"]                  # repository folders the run may read
        inputs = [{path = "design/configs/x.yaml", key = "rates"}]
                                                 # repository files copied into the run folder;
                                                 # a case's `key: .../x.yaml` is pointed at the copy

    Paths are relative to the repository root, plain (no ``..``, no leading ``/``).
    """
    out: dict = {"loopback": False, "child_modules": [], "read": [], "inputs": []}
    if root is None:
        return out
    try:
        import tomllib
        doc = tomllib.loads((Path(root) / "pyproject.toml").read_text(encoding="utf-8"))
    except (OSError, ValueError, ImportError):
        return out
    w = (doc.get("tool") or {}).get("c2o_web") or {}
    if not isinstance(w, dict):
        return out
    out["loopback"] = w.get("loopback") is True
    out["child_modules"] = [m for m in w.get("child_modules") or [] if isinstance(m, str) and _MODULE_RE.match(m)]
    out["read"] = [r for r in w.get("read") or [] if isinstance(r, str) and _REL_RE.match(r) and ".." not in r.split("/")]
    for i in w.get("inputs") or []:
        if (isinstance(i, dict) and isinstance(i.get("path"), str) and _REL_RE.match(i["path"])
                and ".." not in i["path"].split("/")
                and (i.get("key") is None or (isinstance(i.get("key"), str) and re.fullmatch(r"[a-z_][a-z0-9_]{0,40}", i["key"])))):
            out["inputs"].append({"path": i["path"], "key": i.get("key")})
    return out


def localise_inputs(tool: "Tool", text: str) -> str:
    """Point a case's declared input keys at the run folder's copy (``key: file.yaml``).

    ``rates: ../../../../design/configs/reliability_rates.yaml`` becomes
    ``rates: reliability_rates.yaml``; comments and every other line stay as written."""
    for inp in (tool.web or {}).get("inputs", []):
        base = inp["path"].rsplit("/", 1)[-1]
        # the repository path the case names, from its tail: ".../<parent folder>/<file>"
        tail = "/".join(inp["path"].split("/")[-2:])
        lead = (rf"\s*{re.escape(inp['key'])}\s*:\s*\[?\s*" if inp.get("key")
                else r"\s*(?:-\s+|[A-Za-z_][\w]*\s*:\s*\[?\s*)")
        pat = re.compile(rf"^({lead})([\"']?)[^\s\"'#\[\]]*?/{re.escape(tail)}\2(\s*\]?[ \t]*(#.*)?)$", re.M)
        text = pat.sub(lambda m: f"{m.group(1)}{base}{m.group(3)}", text)
    return text


def load_yaml(path: Path):
    try:
        if path.stat().st_size > MAX_EXAMPLE_BYTES:
            return None
        return yaml.safe_load(path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError, UnicodeDecodeError):
        return None


def scan_examples(examples_dir: Path | None) -> dict[str, Example]:
    out: dict[str, Example] = {}
    if not examples_dir or not examples_dir.is_dir():
        return out
    base = examples_dir.resolve()
    for p in sorted(base.rglob("*")):
        if p.suffix not in (".yaml", ".yml") or not p.is_file() or p.is_symlink():
            continue
        rel = p.relative_to(base).as_posix()
        if len(rel.split("/")) > 4:
            continue
        doc = load_yaml(p)
        schema = doc.get("schema") if isinstance(doc, dict) and isinstance(doc.get("schema"), str) else None
        title = str(doc.get("title") or "") if isinstance(doc, dict) else ""
        out[rel] = Example(rel, schema, title or rel, p)
    return out


def _tool_from(key: str, value: str, dist) -> Tool | None:
    module = value.split(":", 1)[0].strip()
    if not KEY_RE.match(key) or key in EXCLUDED or not module.endswith(".cli"):
        return None
    package = module.split(".", 1)[0]
    try:
        spec = importlib.util.find_spec(package)       # finds, does not import
    except (ImportError, ValueError):
        spec = None
    src_dir = root = None
    if spec is not None and spec.origin:
        pkg_dir = Path(spec.origin).resolve().parent
        src_dir = pkg_dir.parent
        if src_dir.name == "src":
            root = src_dir.parent
    examples_dir = None
    if root is not None:
        for cand in (root / "examples" / "eosat1", root / "examples"):
            if cand.is_dir():
                examples_dir = cand
                break
    md = dist.metadata if dist is not None else None
    return Tool(key=key, cli_module=module, package=package,
                dist=(md["Name"] if md else package), version=(dist.version if dist else "?"),
                summary=(md["Summary"] or "") if md else "", src_dir=src_dir, root=root,
                examples_dir=examples_dir, examples=scan_examples(examples_dir), web=web_options(root))


def discover(only: frozenset[str] | set[str] = frozenset()) -> dict[str, Tool]:
    """Every installed tool, keyed by the name after ``c2o-``."""
    found: dict[str, Tool] = {}
    eps = list(metadata.entry_points(group="c2o.tools"))
    eps += [ep for ep in metadata.entry_points(group="console_scripts") if ep.name.startswith("c2o-")]
    for ep in eps:
        key = ep.name[4:] if ep.group == "console_scripts" else ep.name
        if key in found or (only and key not in only):
            continue
        t = _tool_from(key, ep.value, getattr(ep, "dist", None))
        if t is not None:
            found[key] = t
    return found


def make_tool(key: str, cli_module: str, root: Path, summary: str = "", version: str = "0") -> Tool:
    """A tool given by hand (tests, or a tool run from a source folder)."""
    root = Path(root).resolve()
    src = root / "src"
    ex = root / "examples" / "eosat1"
    ex = ex if ex.is_dir() else (root / "examples" if (root / "examples").is_dir() else None)
    return Tool(key=key, cli_module=cli_module, package=cli_module.split(".")[0], dist=key,
                version=version, summary=summary, src_dir=src if src.is_dir() else None, root=root,
                examples_dir=ex, examples=scan_examples(ex), web=web_options(root))
