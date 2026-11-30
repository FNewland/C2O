"""series_tables.py — give every table the open space book series look:
header cells in Montserrat SemiBold 7.4 pt (\\sfoth), a light rule under every body row (\\sforowrule).
    python3 tools/series_tables.py chapters/*.tex        (idempotent; run after all text patches are merged)
Only rows between the first \\midrule and \\bottomrule are given row rules; the last body row keeps \\bottomrule.
"""
import re, sys


def split_cells(row):
    """Split a table row at top-level & (not inside braces, not escaped)."""
    cells, depth, cur, i = [], 0, "", 0
    while i < len(row):
        c = row[i]
        if c == "\\" and i + 1 < len(row):
            cur += row[i:i + 2]; i += 2; continue
        if c == "{": depth += 1
        elif c == "}": depth -= 1
        if c == "&" and depth == 0:
            cells.append(cur); cur = ""
        else:
            cur += c
        i += 1
    cells.append(cur)
    return cells


def fix_table(body):
    if "\\sfoth" in body:
        return body
    m_top = body.find("\\toprule"); m_mid = body.find("\\midrule", m_top + 1)
    if m_top < 0 or m_mid < 0:
        return body
    head = body[m_top + len("\\toprule"):m_mid]
    # header: may start with a \caption row (xltabular) — leave anything before the last "\\" row alone
    hrow_end = head.rfind("\\\\")
    if hrow_end < 0:
        return body
    pre_start = head.rfind("\\\\", 0, hrow_end)
    lead = head[:pre_start + 2] if pre_start >= 0 else ""
    hrow = head[pre_start + 2 if pre_start >= 0 else 0:hrow_end]
    cells = split_cells(hrow)
    new_cells = []
    for c in cells:
        s = c.strip()
        if not s:
            new_cells.append(c); continue
        mc = re.match(r"^(\\multicolumn\{[^}]*\}\{[^}]*\}\{)(.*)\}$", s, re.S)
        if mc:
            new_cells.append(" " + mc.group(1) + "\\sfoth{" + mc.group(2) + "}} ")
        else:
            s2 = re.sub(r"^\\textbf\{(.*)\}$", r"\1", s, flags=re.S)
            new_cells.append(" \\sfoth{" + s2 + "} ")
    head2 = lead + "&".join(new_cells) + head[hrow_end:]
    # body rows: add a light rule after each row except the last one before \bottomrule
    m_bot = body.find("\\bottomrule", m_mid)
    if m_bot < 0:
        return body[:m_top + len("\\toprule")] + head2 + body[m_mid:]
    rows = body[m_mid:m_bot]
    parts = re.split(r"(\\\\(?:\[[^\]]*\])?[ \t]*\n)", rows)
    # parts: [text, sep, text, sep, ..., tail]; add the rule after every separator except the last
    seps = [i for i in range(1, len(parts), 2)]
    for k in seps[:-1]:
        nxt = parts[k + 1] if k + 1 < len(parts) else ""
        if nxt.lstrip().startswith(("\\midrule", "\\cmidrule", "\\sforowrule", "\\endhead", "\\bottomrule")):
            continue
        parts[k] = parts[k] + "\\sforowrule\n"
    rows2 = "".join(parts)
    return body[:m_top + len("\\toprule")] + head2 + rows2 + body[m_bot:]


def process(text):
    out = []; i = 0
    for m in re.finditer(r"\\begin\{(tabularx|xltabular|tabular|longtable)\}.*?\\end\{\1\}", text, re.S):
        out.append(text[i:m.start()]); out.append(fix_table(m.group(0))); i = m.end()
    out.append(text[i:])
    return "".join(out)


if __name__ == "__main__":
    n = 0
    for p in sys.argv[1:]:
        s = open(p).read(); s2 = process(s)
        if s2 != s:
            open(p, "w").write(s2); n += 1
    print("files changed:", n)
