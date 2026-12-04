"""Shared result model for the C2O tools: ``Check``, ``CaseResult`` and a Markdown renderer.

Added 2026-12-04 from the near copies in ``tools/testlevels`` and
``tools/struct`` (``cases.Check`` / ``cases.CaseResult`` / ``cli.render_md``).
Tools may adopt it when convenient; nothing here changes an existing tool.

    res = CaseResult("random", "Random vibration, EOSAT-1 imager", data={...},
                     tool="c2o_struct", version="0.1.0")
    res.check("mos_positive", mos > 0, f"MoS {mos:.2f}", key="struct.check.mos", kw={...})
    res.table("levels", ["f (Hz)", "ASD (g2/Hz)"], rows)
    res.note("[TYPICAL, NOT AN ALLOWABLE] ...")
    print(render_md(res, lang="fr")); res.exit_code  # 0 pass, 1 a check failed

A check name or a table / column header may be an i18n key: ``Check.key``
(with ``kw``) is looked up through :func:`c2o_core.i18n.t`; a table name is
looked up as ``<table_prefix><name>`` when that key exists. Notes are plain
text or ``(key, kwargs)`` tuples.
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from typing import Any, Iterable

import yaml

from . import i18n
from .numbers import NumberRow, inputs_sha

TO_CONFIRM = "[TO CONFIRM]"


@dataclass
class Check:
    name: str
    passed: bool
    detail: str = ""
    key: str = ""                 # i18n key of the check name
    kw: dict = field(default_factory=dict)

    def label(self, lang: str | None = None) -> str:
        return i18n.t(self.key, lang, **self.kw) if self.key else self.name

    def as_dict(self) -> dict:
        return {"name": self.name, "passed": bool(self.passed), "detail": self.detail}


def note_text(n: Any, lang: str | None = "en") -> str:
    """A note is plain text or an ``(i18n key, kwargs)`` tuple."""
    if isinstance(n, tuple):
        return i18n.t(n[0], lang, **(n[1] if len(n) > 1 else {}))
    return str(n)


@dataclass
class CaseResult:
    kind: str
    title: str
    data: dict = field(default_factory=dict)
    rows: list[NumberRow] = field(default_factory=list)
    checks: list[Check] = field(default_factory=list)
    tables: list[tuple[str, list[str], list[list[Any]]]] = field(default_factory=list)
    notes: list[Any] = field(default_factory=list)
    tool: str = ""
    version: str = ""
    method_status: str = ""      # "validated", "engineering estimate", ... ("" = not shown)

    @property
    def passed(self) -> bool:
        return all(c.passed for c in self.checks)

    @property
    def exit_code(self) -> int:
        """0 when every check passes, 1 otherwise (TOOL_MAP principle 2)."""
        return 0 if self.passed else 1

    # -- builders ---------------------------------------------------------------
    def check(self, name: str, passed: bool, detail: str = "", key: str = "",
              kw: dict | None = None) -> Check:
        c = Check(name, bool(passed), detail, key, dict(kw or {}))
        self.checks.append(c)
        return c

    def table(self, name: str, header: list[str], rows: Iterable[Iterable[Any]]) -> None:
        self.tables.append((name, list(header), [list(r) for r in rows]))

    def note(self, text: Any) -> None:
        self.notes.append(text)

    def number(self, label: str, value: Any, unit: str, inputs: Any, check: str = "",
               kind: str = "calculated", basis: str = "") -> NumberRow:
        r = NumberRow(value=value, unit=unit, label=label, tool=self.tool, version=self.version,
                      inputs_sha=inputs_sha(inputs), check=check, kind=kind, basis=basis)
        self.rows.append(r)
        return r

    # -- output -----------------------------------------------------------------
    def as_dict(self, lang: str | None = "en") -> dict:
        d = {"kind": self.kind, "title": self.title, "tool": self.tool, "version": self.version}
        if self.method_status:
            d["method_status"] = self.method_status
        d.update({"passed": self.passed, "checks": [c.as_dict() for c in self.checks],
                  "notes": [note_text(n, lang) for n in self.notes], "result": self.data})
        return d

    def dump(self, fmt: str = "md", lang: str | None = None) -> str:
        if fmt == "md":
            return render_md(self, lang)
        d = json.loads(json.dumps(self.as_dict(lang or "en"), default=jsonable))
        if fmt == "json":
            return json.dumps(d, indent=2, ensure_ascii=False)
        if fmt == "yaml":
            return yaml.safe_dump(d, sort_keys=False, allow_unicode=True)
        raise ValueError(f"unknown format {fmt!r}")


def jsonable(x: Any) -> Any:
    """``default=`` for json.dumps: numpy arrays and scalars, then ``str``."""
    try:
        import numpy as np
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, np.generic):
            return x.item()
    except ImportError:  # pragma: no cover
        pass
    if hasattr(x, "as_dict"):
        return x.as_dict()
    return str(x)


def fmt_cell(c: Any, sig: int = 4) -> str:
    if isinstance(c, bool):
        return "yes" if c else "no"
    if isinstance(c, float):
        if c == 0 or not math.isfinite(c):
            return str(c)
        return f"{c:.{sig}g}"
    return "" if c is None else str(c)


def _maybe(key: str, lang: str | None, default: str) -> str:
    try:
        return i18n.t(key, lang)
    except KeyError:
        return default


def render_md(res: CaseResult, lang: str | None = None, table_prefix: str = "",
              header_prefix: str = "", sig: int = 4) -> str:
    """Markdown report: title, method status, tables, notes, checks, result YAML.

    ``table_prefix``: i18n prefix for table titles (``"struct.table."``); a
    table is titled only when the key exists. ``header_prefix``: same for
    column headers (falls back to the header as written).
    """
    out = [f"# {res.title}", ""]
    if res.method_status:
        out += [f"*{i18n.t('result.method_status', lang)} {res.method_status}*", ""]
    for name, head, rows in res.tables:
        if not rows:
            continue
        if table_prefix:
            title = _maybe(table_prefix + name, lang, "")
            if title:
                out += [f"**{title}**", ""]
        cols = [_maybe(header_prefix + h, lang, h) if header_prefix else h for h in head]
        out.append("| " + " | ".join(str(h).replace("|", "\\|") for h in cols) + " |")
        out.append("|" + "---|" * len(head))
        for r in rows:
            out.append("| " + " | ".join(fmt_cell(c, sig).replace("|", "\\|") for c in r) + " |")
        out.append("")
    if any(TO_CONFIRM in str(c) for _, _, rows in res.tables for r in rows for c in r):
        out += [i18n.t("result.to_confirm", lang), ""]
    if res.notes:
        out += [f"## {i18n.t('result.notes', lang)}", ""]
        out += [f"- {note_text(n, lang)}" for n in res.notes] + [""]
    if res.checks:
        out += [f"## {i18n.t('result.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("result.pass" if c.passed else "result.fail", lang)
            detail = f" ({c.detail})" if c.detail else ""
            out.append(f"- **{mark}** {c.label(lang)}{detail}")
        out.append("")
    out += [f"## {i18n.t('result.result', lang)}", "", "```yaml",
            yaml.safe_dump(json.loads(json.dumps(res.data, default=jsonable)), sort_keys=False,
                           allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


__all__ = ["Check", "CaseResult", "render_md", "note_text", "fmt_cell", "jsonable",
           "TO_CONFIRM"]
