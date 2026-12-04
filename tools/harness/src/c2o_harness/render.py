"""Markdown rendering of a case result, with table headers from the i18n catalogues."""
from __future__ import annotations

import json
import re

import yaml

from ._core import i18n
from .analysis import finding_text


def _cell(v) -> str:
    if isinstance(v, float):
        return f"{v:.4g}"
    return str(v)


def _head(key: str, lang) -> str:
    m = re.fullmatch(r"drop_mV_awg(\d+)", key)
    if m:
        return i18n.t("harness.col.drop_mV_awg", lang, awg=m.group(1))
    m = re.fullmatch(r"mohm_per_m_(-?\d+)C", key)
    if m:
        return i18n.t("harness.col.mohm_per_m_T", lang, t=m.group(1))
    return i18n.t(f"harness.col.{key}", lang)


def table_md(name, head, rows, lang=None) -> list[str]:
    out = [f"## {i18n.t('harness.table.' + name, lang)}", ""]
    out.append("| " + " | ".join(_head(h, lang) for h in head) + " |")
    out.append("|" + "---|" * len(head))
    for r in rows:
        out.append("| " + " | ".join(_cell(c).replace("|", "\\|") for c in r) + " |")
    out.append("")
    return out


def render_md(res, lang=None, tables: tuple[str, ...] | None = None) -> str:
    out = [f"# {res.title}", ""]
    for name, head, rows in res.tables:
        if tables is None or name in tables:
            out += table_md(name, head, rows, lang)
    if res.flags:
        out += [f"*{f}*" for f in res.flags] + [""]
    if res.findings:
        out += [f"## {i18n.t('harness.findings', lang)}", ""]
        out += [f"- **{f['id']}** {finding_text(f, lang)}" for f in res.findings] + [""]
    if res.checks:
        out += [f"## {i18n.t('harness.checks', lang)}", ""]
        for c in res.checks:
            mark = i18n.t("harness.pass" if c.passed else ("harness.fail" if c.fail else "harness.note"), lang)
            out.append(f"- **{mark}** {c.name(lang)}: {c.detail(lang)}")
        out.append("")
    if tables is None:
        out += [f"## {i18n.t('harness.result', lang)}", "", "```yaml",
                yaml.safe_dump(json.loads(json.dumps(res.data, default=str)), sort_keys=False,
                               allow_unicode=True).rstrip(), "```", ""]
    return "\n".join(out)


def ait_md(ait: dict, lang=None) -> str:
    from .aittests import render_item
    out = [f"# {i18n.t('harness.ait.heading', lang, name=ait['harness'])}", "",
           i18n.t("harness.ait.order", lang, order=", ".join(i18n.t(f"harness.ait.kind.{k}", lang)
                                                             for k in ait["order"])), "",
           i18n.t("harness.ait.dwv", lang, v=", ".join(f"{k} ({n})" for k, n in ait["dwv_levels"].items()),
                  form=""), ""]
    head = ["id", "kind", "item", "from", "to", "limit", "unit", "method", "clause"]
    def tr(r, f):
        k = r.get("i18n", {}).get(f)
        return render_item(tuple(k), lang) if k else r[f]

    def unit(u):
        return i18n.t("harness.ait.u." + u.replace(" ", "_"), lang)

    rows = [[r["id"], i18n.t(f"harness.ait.kind.{r['kind']}", lang), tr(r, "item"), r["from"], tr(r, "to"),
             "-" if r["limit"] is None else r["limit"], unit(r["unit"]), tr(r, "method"),
             r["clause"] + (f" {r['flag']}" if r.get("flag") else "")] for r in ait["tests"]]
    out += table_md("ait", head, rows, lang)
    out += [i18n.t("harness.ait.note", lang), ""]
    return "\n".join(out)
