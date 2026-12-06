"""A small, safe Markdown-to-HTML renderer for tool results.

Tool results contain text from the case (titles, notes, node names), so the
renderer escapes everything first and only then adds the few constructs the
tools write: headings, paragraphs, bullet and numbered lists, pipe tables,
fenced code blocks, ``**bold**`` and ```code```. No raw HTML, no links, no
images pass through. Headings are shifted down (``#`` becomes ``<h3>``) so the
page's own outline stays correct.
"""
from __future__ import annotations

import html
import re

_BOLD = re.compile(r"\*\*(.+?)\*\*")
_CODE = re.compile(r"`([^`]+)`")


def _inline(text: str) -> str:
    parts = _CODE.split(text)
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append(f"<code>{html.escape(p)}</code>")
        else:
            out.append(_BOLD.sub(r"<strong>\1</strong>", html.escape(p)))
    return "".join(out)


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def render(md: str, shift: int = 2, table_label: str = "") -> str:
    lines = (md or "").replace("\r\n", "\n").split("\n")
    out: list[str] = []
    i, n = 0, len(lines)
    para: list[str] = []
    last_head, n_tables = "", 0

    def flush():
        if para:
            out.append("<p>" + _inline(" ".join(s.strip() for s in para)) + "</p>")
            para.clear()

    while i < n:
        ln = lines[i]
        s = ln.strip()
        if s.startswith("```"):
            flush()
            j = i + 1
            body = []
            while j < n and not lines[j].strip().startswith("```"):
                body.append(lines[j])
                j += 1
            out.append('<pre class="code" tabindex="0"><code>' + html.escape("\n".join(body)) + "</code></pre>")
            i = j + 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            flush()
            lvl = min(6, len(m.group(1)) + shift)
            last_head = re.sub(r"[*_`]", "", m.group(2)).strip()
            out.append(f"<h{lvl}>{_inline(m.group(2))}</h{lvl}>")
            i += 1
            continue
        if s.startswith("|") and i + 1 < n and re.match(r"^\|?\s*:?-{2,}", lines[i + 1].strip()):
            flush()
            head = _cells(s)
            rows = []
            j = i + 2
            while j < n and lines[j].strip().startswith("|"):
                rows.append(_cells(lines[j]))
                j += 1
            n_tables += 1                    # each table region gets its own name (axe landmark-unique)
            name = f"{table_label} {n_tables}" + (f", {last_head}" if last_head else "")
            lab = f' aria-label="{html.escape(name)}"' if table_label else ""
            t = [f'<div class="table-wrap" role="region" tabindex="0"{lab}><table>',
                 "<thead><tr>" + "".join(f'<th scope="col">{_inline(c)}</th>' for c in head) + "</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table></div>")
            out.append("".join(t))
            i = j
            continue
        if re.match(r"^[-*]\s+", s) or re.match(r"^\d+[.)]\s+", s):
            flush()
            ordered = bool(re.match(r"^\d", s))
            tag = "ol" if ordered else "ul"
            items = []
            while i < n and (re.match(r"^\s*[-*]\s+", lines[i]) if not ordered
                             else re.match(r"^\s*\d+[.)]\s+", lines[i])):
                items.append(re.sub(r"^\s*(?:[-*]|\d+[.)])\s+", "", lines[i]))
                i += 1
                while i < n and lines[i].startswith("  ") and lines[i].strip() and not re.match(
                        r"^\s*(?:[-*]|\d+[.)])\s+", lines[i]):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            out.append(f"<{tag}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + f"</{tag}>")
            continue
        if not s:
            flush()
        else:
            para.append(s)
        i += 1
    flush()
    return "\n".join(out)
