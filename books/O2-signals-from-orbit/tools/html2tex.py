#!/usr/bin/env python3
"""Convert the 'Signals from Orbit' HTML book (textbook2/) into a LuaLaTeX project.

Usage: python3 html2tex.py SRC_DIR OUT_DIR
Produces OUT_DIR/{main.tex, sfo.sty, chapters/*.tex, fig/*.png, svg/*.pdf, latexmkrc}.
Equation blocks (div.eq) are emitted as \\begin{eqblock} ... with their text verbatim-ish;
a later hand pass turns them into real maths.
"""
import json, os, re, shutil, sys
from bs4 import BeautifulSoup, NavigableString, Tag
import cairosvg

SRC, OUT = sys.argv[1], sys.argv[2]
os.makedirs(f"{OUT}/chapters", exist_ok=True)
os.makedirs(f"{OUT}/fig", exist_ok=True)
os.makedirs(f"{OUT}/svg", exist_ok=True)

contents = json.load(open(f"{SRC}/contents.json"))
CH = [c for c in contents if len(c) > 2 and isinstance(c[0], int)]
APPS = [c for c in contents if len(c) > 2 and isinstance(c[0], str)]
LABS = [(c[0], c[4], c[5]) for c in CH]

# ------------------------------------------------------------------ escaping
TEX_SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
               "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
def esc(s):
    s = "".join(TEX_SPECIAL.get(ch, ch) for ch in s)
    s = s.replace("\u00a0", "~").replace("\u2009", r"\,").replace("\u202f", r"\,")
    return s

def lab(page, ident):
    return f"{page}:{ident}"

# ------------------------------------------------------------------ figure/section number maps (first pass)
figmap = {}   # (page, "7.4") -> label
secmap = {}   # "4.5" -> label (chapters only; numbers are global like 4.5)
def first_pass(page, soup):
    main = soup.find("main")
    n = 0
    for fig in main.find_all("figure"):
        n += 1
        cap = fig.find("figcaption")
        b = cap.find("b") if cap else None
        label = f"fig:{page}-{n}"
        fig["data-label"] = label
        if b:
            m = re.search(r"(?:Figure|Fig\.)\s*([A-Z]?L?[0-9A-Z]+\.[0-9]+[a-z]?)", b.get_text())
            if m:
                figmap[(page, m.group(1))] = label
                figmap[("*", m.group(1))] = label
    for h in main.find_all(["h2", "h3"]):
        num = h.find("span", class_="num")
        if num:
            key = num.get_text().strip().rstrip(".")
            secmap[key] = f"sec:{page}-{key}"

# ------------------------------------------------------------------ SVG -> PDF
COL = {"ink": "#16222c", "sig": "#a2275d", "acc": "#0b6e83", "noise": "#7d8a96", "soft": "#e6f0f2", "muted": "#56636e"}
CLS = {"fig-sig": COL["sig"], "fig-acc": COL["acc"], "fig-noise": COL["noise"], "fig-soft": COL["soft"]}
svg_count = {}
def svg_to_pdf(page, svg):
    svg_count[page] = svg_count.get(page, 0) + 1
    name = f"{page}_d{svg_count[page]:02d}"
    raw = str(svg)
    for low, cam in [("viewbox", "viewBox"), ("markerwidth", "markerWidth"), ("markerheight", "markerHeight"),
                     ("refx", "refX"), ("refy", "refY"), ("markerunits", "markerUnits"),
                     ("preserveaspectratio", "preserveAspectRatio"), ("textlength", "textLength"),
                     ("lengthadjust", "lengthAdjust"), ("gradientunits", "gradientUnits"),
                     ("patternunits", "patternUnits"), ("stddeviation", "stdDeviation"),
                     ("<lineargradient", "<linearGradient"), ("</lineargradient", "</linearGradient"),
                     ("<radialgradient", "<radialGradient"), ("</radialgradient", "</radialGradient"),
                     ("<textpath", "<textPath"), ("</textpath", "</textPath"), ("<clippath", "<clipPath"), ("</clippath", "</clipPath")]:
        raw = re.sub(r"(?<![A-Za-z])" + re.escape(low) + r"(?=[=\s>])", cam, raw)
    s = BeautifulSoup(raw, "xml").find("svg")
    s["xmlns"] = "http://www.w3.org/2000/svg"
    if s.get("style"): del s["style"]
    for el in s.find_all(True):
        classes = el.get("class") or []
        if isinstance(classes, str): classes = classes.split()
        for c in classes:
            if c in CLS:
                col = CLS[c]
                if c == "fig-soft":
                    if el.get("fill") != "none": el["fill"] = col
                else:
                    if el.get("fill") != "none" and "fill:none" not in (el.get("style") or ""):
                        el["fill"] = col
                    if el.name not in ("text", "tspan"):
                        el["stroke"] = el.get("stroke", col) if el.get("stroke") not in (None, "currentColor") else col
        for a in ("fill", "stroke", "color"):
            if el.get(a) == "currentColor": el[a] = COL["ink"]
        st = el.get("style")
        if st: el["style"] = st.replace("currentColor", COL["ink"])
        if el.name == "text" and not el.get("font-family"):
            el["font-family"] = "DejaVu Sans"
    for a in ("fill", "stroke"):
        if s.get(a) == "currentColor": s[a] = COL["ink"]
    if not s.get("fill") : pass
    svgtxt = str(s).replace("currentColor", COL["ink"])
    vb = [float(x) for x in s.get("viewBox", "0 0 640 300").replace(",", " ").split()]
    cairosvg.svg2pdf(bytestring=svgtxt.encode(), write_to=f"{OUT}/svg/{name}.pdf",
                     output_width=vb[2], output_height=vb[3])
    return name, vb[2]

# ------------------------------------------------------------------ inline conversion
def href_to_tex(a, inner):
    h = a.get("href", "")
    if not h: return inner
    if h.startswith("http") or h.startswith("mailto:"):
        return r"\href{" + h.replace("%", r"\%").replace("#", r"\#").replace("_", r"\_") + "}{" + inner + "}"
    m = re.match(r"([a-zA-Z0-9_]+)\.html(?:#(.*))?$", h)
    if m:
        page, ident = m.group(1), m.group(2)
        target = lab(page, ident) if ident else f"page:{page}"
        return r"\hyperref[" + target + "]{" + inner + "}"
    if h.startswith("#"):
        return r"\hyperref[" + lab(CUR, h[1:]) + "]{" + inner + "}"
    return inner

def inline(node):
    out = []
    for ch in node.children:
        if isinstance(ch, NavigableString):
            if type(ch).__name__ == "Comment": continue
            out.append(esc(str(ch)))
            continue
        t = ch.name
        if t in ("svg",): continue
        inner = inline(ch)
        idt = ch.get("id")
        anchor = r"\phantomsection\label{" + lab(CUR, idt) + "}" if idt else ""
        if t in ("strong", "b"): out.append(anchor + r"\textbf{" + inner + "}")
        elif t in ("em", "i"): out.append(anchor + r"\emph{" + inner + "}")
        elif t == "code": out.append(anchor + r"\code{" + inner + "}")
        elif t == "sub": out.append(r"\textsubscript{" + inner + "}")
        elif t == "sup": out.append(r"\textsuperscript{" + inner + "}")
        elif t == "small": out.append(r"{\small " + inner + "}")
        elif t == "br": out.append(r"\newline ")
        elif t == "a": out.append(anchor + href_to_tex(ch, inner))
        elif t == "span":
            cls = ch.get("class") or []
            if "term" in cls: out.append(anchor + r"\term{" + inner + "}")
            elif "tag" in cls or "num" in cls: continue
            elif "where" in cls: out.append(r"\par\eqwhere{" + inner + "}")
            else: out.append(anchor + inner)
        elif t == "img": continue
        else: out.append(anchor + inner)
    return "".join(out)

def fix_refs(s):
    # "Figure 7.4" -> Figure~\ref{...}
    def fr(m):
        word, num = m.group(1), m.group(2)
        key = (CUR, num) if (CUR, num) in figmap else ("*", num)
        if key in figmap: return f"{word}~\\ref{{{figmap[key]}}}"
        return m.group(0)
    s = re.sub(r"(Figure|Fig\.|Figures)\s+([A-Z]?L?[0-9A-Z]{1,2}\.[0-9]+[a-z]?)(?![0-9])", fr, s)
    def sr(m):
        num = m.group(1)
        if num in secmap: return f"\\S\\ref{{{secmap[num]}}}"
        return m.group(0)
    s = re.sub(r"§\s?([0-9A-G]{1,2}\.[0-9]+)", sr, s)
    return s

# ------------------------------------------------------------------ block conversion
def table_to_tex(tbl):
    rows = []
    for tr in tbl.find_all("tr"):
        cells = [(c.name, re.sub(r"\s+", " ", inline(c)).strip(), "n" in (c.get("class") or [])) for c in tr.find_all(["th", "td"])]
        rows.append(cells)
    if not rows: return ""
    ncol = max(len(r) for r in rows)
    plain = lambda t: len(re.sub(r"\\[a-zA-Z]+|[{}]", "", t))
    body_len = [0] * ncol; head_len = [0] * ncol
    for r in rows:
        for i, c in enumerate(r):
            if c[0] == "th": head_len[i] = max(head_len[i], plain(c[1]))
            else: body_len[i] = max(body_len[i], plain(c[1]))
    need = [max(body_len[i], (head_len[i] + 1) // 2, 4) for i in range(ncol)]
    numeric = [all(r[i][2] for r in rows if i < len(r) and r[i][0] == "td") and any(i < len(r) and r[i][0]=="td" for r in rows) for i in range(ncol)]
    natural = sum(max(body_len[i], head_len[i]) for i in range(ncol))
    if natural <= 62 and ncol <= 4:
        spec = "".join("r" if numeric[i] else "l" for i in range(ncol))
        env_open, env_close = r"\begin{tabular}{@{}" + spec + "@{}}", r"\end{tabular}"
    else:
        w = [min(n, 60) for n in need]; tot = sum(w)
        cols = []
        for i in range(ncol):
            h = w[i] * ncol / tot
            al = r"\raggedleft" if numeric[i] else r"\raggedright"
            cols.append(r">{" + al + r"\arraybackslash\hsize=" + f"{h:.3f}" + r"\hsize}X")
        env_open, env_close = r"\begin{tabularx}{\linewidth}{@{}" + "".join(cols) + "@{}}", r"\end{tabularx}"
    lines = [r"\begin{center}\small", env_open, r"\toprule"]
    head_done = False
    for r in rows:
        is_head = all(c[0] == "th" for c in r) and not head_done
        cells = [c[1] for c in r] + [""] * (ncol - len(r))
        if is_head: cells = [r"\textbf{" + c + "}" if c else "" for c in cells]
        lines.append(" & ".join(cells) + r" \\")
        if is_head: lines.append(r"\midrule"); head_done = True
    lines += [r"\bottomrule", env_close, r"\end{center}"]
    return "\n".join(lines)

def pre_to_tex(pre):
    txt = pre.get_text()
    txt = txt.replace("\t", "    ").rstrip("\n")
    return "\\begin{codeblock}\n" + txt + "\n\\end{codeblock}"

def figure_to_tex(fig):
    label = fig.get("data-label")
    cap = fig.find("figcaption")
    captex = ""
    if cap:
        b = cap.find("b")
        if b and re.match(r"\s*(Figure|Fig\.|Cover)", b.get_text()): b.decompose()
        captex = fix_refs(inline(cap).strip())
    parts = []
    svgs = fig.find_all("svg")
    imgs = fig.find_all("img")
    for svg in svgs:
        name, w = svg_to_pdf(CUR, svg)
        width = r"\linewidth" if w >= 420 else f"{w/640:.2f}\\linewidth"
        parts.append(r"\includegraphics[width=" + width + "]{svg/" + name + "}")
    for img in imgs:
        src = img["src"]
        shutil.copy(f"{SRC}/{src}", f"{OUT}/{src}")
        parts.append(r"\includegraphics[width=\linewidth,height=0.42\textheight,keepaspectratio]{" + src + "}")
    if not parts: return ""
    body = "\n\\par\\medskip\n".join(parts)
    nested = fig.find_parent(lambda t: t.name in ("li", "section", "div") and (
        t.name == "li" or "worked" in (t.get("class") or []) or "box" in (t.get("class") or [])))
    if nested:
        return ("\\begin{center}\n" + body + "\n\\captionof{figure}{" + captex + "}\\label{" + label + "}\n\\end{center}")
    return ("\\begin{figure}[htbp]\n\\centering\n" + body + "\n\\caption{" + captex + "}\\label{" + label + "}\n\\end{figure}")

def box_to_tex(div):
    cls = div.get("class") or []
    kind = "keybox" if "key" in cls else "pitfallbox" if "pitfall" in cls else "trybox" if "tryit" in cls else "keybox"
    tag = div.find("span", class_="tag")
    title = inline(tag).strip() if tag else ""
    if tag: tag.decompose()
    body = blocks(div)
    return "\\begin{" + kind + "}{" + fix_refs(title) + "}\n" + body + "\n\\end{" + kind + "}"

def worked_to_tex(sec):
    tag = sec.find("span", class_="tag", recursive=False)
    title = inline(tag).strip() if tag else "Worked example"
    if tag: tag.decompose()
    h3 = sec.find("h3", recursive=False)
    sub = inline(h3).strip() if h3 else ""
    if h3: h3.decompose()
    body = blocks(sec)
    full = title + (": " + sub if sub else "")
    anchor = r"\phantomsection\label{" + lab(CUR, sec["id"]) + "}" if sec.get("id") else ""
    return "\\begin{workedbox}{" + fix_refs(full) + "}" + anchor + "\n" + body + "\n\\end{workedbox}"

def list_to_tex(lst):
    cls = lst.get("class") or []
    env = "enumerate" if lst.name == "ol" else "itemize"
    if "steps" in cls: env = "steps"
    items = []
    for li in lst.find_all("li", recursive=False):
        anchor = r"\phantomsection\label{" + lab(CUR, li["id"]) + "}" if li.get("id") else ""
        has_block = li.find(["p", "div", "pre", "ul", "ol", "figure", "table"], recursive=False) or li.find("div", recursive=False)
        content = blocks(li) if has_block else fix_refs(inline(li).strip())
        items.append(r"\item " + anchor + content)
    return "\\begin{" + env + "}\n" + "\n".join(items) + "\n\\end{" + env + "}"

def heading(tag, level_map):
    num = tag.find("span", class_="num")
    key = num.get_text().strip().rstrip(".") if num else None
    if num: num.decompose()
    title = inline(tag).strip()
    cmd = level_map[tag.name]
    labels = []
    if key and key in secmap: labels.append(secmap[key])
    if tag.get("id"): labels.append(lab(CUR, tag["id"]))
    star = "*" if (cmd.endswith("*")) else ""
    return "\\" + cmd + "{" + title + "}" + "".join("\\label{" + l + "}" for l in labels)

LEVELS = {"h2": "section", "h3": "subsection", "h4": "subsubsection"}
def blocks(node):
    out = []
    for ch in node.children:
        if isinstance(ch, NavigableString):
            t = str(ch).strip()
            if t and type(ch).__name__ != "Comment": out.append(esc(t))
            continue
        t = ch.name
        cls = ch.get("class") or []
        anchor = r"\phantomsection\label{" + lab(CUR, ch["id"]) + "}" if ch.get("id") and t not in ("h2", "h3", "h4", "section") else ""
        if t in ("nav", "script", "style"): continue
        if t == "header": continue
        if t in ("h2", "h3", "h4"): out.append(heading(ch, LEVELS))
        elif t == "p":
            if "lede" in cls: continue
            out.append(anchor + fix_refs(inline(ch).strip()))
        elif t in ("ul", "ol"): out.append(anchor + list_to_tex(ch))
        elif t == "pre": out.append(anchor + pre_to_tex(ch))
        elif t == "figure": out.append(anchor + figure_to_tex(ch))
        elif t == "table": out.append(anchor + table_to_tex(ch))
        elif t == "div":
            if "eq" in cls:
                where = ch.find("span", class_="where")
                wtex = fix_refs(inline(where).strip()) if where else ""
                if where: where.decompose()
                txt = ch.get_text().rstrip()
                out.append(anchor + "\\begin{eqblock}\n" + txt + "\n\\end{eqblock}" + ("\n\\eqwhere{" + wtex + "}" if wtex else ""))
            elif "box" in cls: out.append(anchor + box_to_tex(ch))
            elif "table-wrap" in cls:
                tb = ch.find("table"); out.append(anchor + (table_to_tex(tb) if tb else ""))
            elif "plate" in cls or "scroll" in cls: out.append(blocks(ch))
            else: out.append(anchor + blocks(ch))
        elif t == "section":
            if "worked" in cls: out.append(worked_to_tex(ch))
            else:
                if ch.get("id"): out.append(r"\phantomsection\label{" + lab(CUR, ch["id"]) + "}")
                out.append(blocks(ch))
        elif t == "details": out.append(blocks(ch))
        elif t == "summary": out.append(r"\textbf{" + inline(ch) + "}")
        elif t == "svg":
            name, w = svg_to_pdf(CUR, ch)
            out.append(r"\begin{center}\includegraphics[width=\linewidth]{svg/" + name + r"}\end{center}")
        elif t in ("dl",):
            items = []
            for dt in ch.find_all("dt"):
                dd = dt.find_next_sibling("dd")
                a = r"\phantomsection\label{" + lab(CUR, dt["id"]) + "}" if dt.get("id") else ""
                items.append(r"\item[" + inline(dt).strip() + "] " + a + (inline(dd).strip() if dd else ""))
            out.append("\\begin{description}\n" + "\n".join(items) + "\n\\end{description}")
        else:
            out.append(anchor + fix_refs(inline(ch)))
    return "\n\n".join(x for x in out if x.strip())

# ------------------------------------------------------------------ drive
pages = ["index"] + [c[1] for c in CH] + [l[1] for l in LABS] + [a[1] for a in APPS]
soups = {}
for p in pages:
    soups[p] = BeautifulSoup(open(f"{SRC}/{p}.html").read(), "html.parser")
    CUR = p
    first_pass(p, soups[p])

def page_body(p, chapter_cmd, title_override=None):
    global CUR
    CUR = p
    main = soups[p].find("main")
    head = main.find("header", class_="chap-head")
    h1 = head.find("h1") if head else main.find("h1")
    title = title_override or (inline(h1).strip() if h1 else p)
    lede = head.find("p", class_="lede") if head else None
    lede_tex = fix_refs(inline(lede).strip()) if lede else ""
    if head: head.decompose()
    body = blocks(main)
    s = "\\" + chapter_cmd + "{" + title + "}\\label{page:" + p + "}\n"
    if lede_tex: s += "\\begin{lede}" + lede_tex + "\\end{lede}\n\n"
    return s + body + "\n"

# chapters
parts = {1: "Waves, signals and the link", 7: "The ground station", 10: "The receiver, stage by stage", 15: "From bits to data"}
for c in CH:
    tex = page_body(c[1], "chapter")
    # demote headings inside chapters: h2->section already
    open(f"{OUT}/chapters/{c[1]}.tex", "w").write(tex)
# labs: each a section inside appendix A
for n, lp, lt in LABS:
    tex = page_body(lp, "section", title_override=f"Lab {n}: " + esc(lt))
    tex = tex.replace("\\subsection{", "\\subsubsection{").replace("\\section{", "\\subsection{")
    tex = tex.replace("\\subsection{Lab ", "\\section{Lab ", 1)
    open(f"{OUT}/chapters/{lp}.tex", "w").write(tex)
for a in APPS:
    tex = page_body(a[1], "chapter")
    open(f"{OUT}/chapters/{a[1]}.tex", "w").write(tex)
# front matter from index
CUR = "index"
main = soups["index"].find("main")
head = main.find("header", class_="chap-head") or main.find("header")
lede = main.find("p", class_="lede")
front = "\\chapter*{About this book}\\addcontentsline{toc}{chapter}{About this book}\\label{page:index}\n"
if lede: front += "\\begin{lede}" + inline(lede).strip() + "\\end{lede}\n\n"
if head: head.decompose()
# drop the contents table (LaTeX has its own) but keep the rest
for tw in main.find_all("div", class_="table-wrap"):
    tw.decompose()
front += blocks(main)
open(f"{OUT}/chapters/front.tex", "w").write(front)

# main.tex
inc = []
for c in CH:
    if c[0] in parts: inc.append("\\part{" + parts[c[0]] + "}")
    inc.append("\\input{chapters/" + c[1] + "}")
apps = ["\\appendix", "\\part*{Appendices}\\addcontentsline{toc}{part}{Appendices}", "\\input{chapters/appA}"]
apps_labs = "\n".join("\\input{chapters/" + l[1] + "}" for l in LABS)
main_tex = r"""% Signals from Orbit — LaTeX edition. Build:  latexmk   (XeLaTeX via latexmkrc; LuaLaTeX also works)
\documentclass[11pt,openany]{book}
\usepackage{sfo}
\title{Signals from Orbit}
\subtitle{A beginner's textbook on RF signal processing for satellite ground stations}
\author{Franz Newland}
\date{Edition 2 \textperiodcentered{} October 2026}
\begin{document}
\frontmatter
\sfotitlepage
\tableofcontents
\input{chapters/front}
\mainmatter
""" + "\n".join(inc) + "\n" + "\n".join(apps[:2]) + "\n\\input{chapters/appA}\n" + "\n".join(
    "\\input{chapters/" + a[1] + "}" for a in APPS if a[1] != "appA") + "\n\\end{document}\n"
open(f"{OUT}/main.tex", "w").write(main_tex)
# appA includes the labs at its end
with open(f"{OUT}/chapters/appA.tex", "a") as f:
    f.write("\n" + apps_labs + "\n")
print("pages", len(pages), "svgs", sum(svg_count.values()), "figs", len(os.listdir(f"{OUT}/fig")))
