"""Shared drawing helpers for the textbook's function-tree and decision-flow figures
(Ch 6 function trees, Ch 13 make/buy and export-classification flows).

Everything is drawn on an inch grid at W = 5.3 in, which the book prints at the
4.42 in text width (scale 0.834): body text 8.5 pt prints at 7.1 pt, the
smallest size used here.

Box heights are computed from the number of lines of the string that will be
rendered, so a French translation (i18n_fr_strings.py) that needs a line break
simply carries a "\\n" and the box grows to fit.
"""
from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

import i18n_fig
from oer_style import COLORS

W = 5.3                     # figure width (in) → 4.42 in printed
FS = 8.5                    # body text (pt)
FS_HEAD = 9                 # headings / outcome names (pt)
LINE = 0.145                # line pitch at 8.5 pt (in)
PAD = 0.03                  # FancyBboxPatch pad (in)
GREY = COLORS["grey"]


def nlines(s: str) -> int:
    """Lines of the string as it will be rendered (French when FIG_LANG=fr)."""
    return i18n_fig.tr(s).count("\n") + 1 if s else 0


def new_canvas(height: float):
    fig = plt.figure(figsize=(W, height))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, height)
    ax.set_axis_off()
    ax.grid(False)
    return fig, ax


def box(ax, x, top, w, h, face, edge, lw=1.1, dashed=False, z=2):
    ax.add_patch(FancyBboxPatch((x + PAD, top - h + PAD), w - 2 * PAD, h - 2 * PAD,
                                boxstyle=f"round,pad={PAD}", facecolor=face, edgecolor=edge,
                                linewidth=lw, linestyle="--" if dashed else "-", zorder=z))


def arrow(ax, p0, p1, color=GREY, lw=1.1):
    ax.annotate("", xy=p1, xytext=p0, zorder=1,
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, mutation_scale=8,
                                shrinkA=0, shrinkB=0))


# --------------------------------------------------------------------------- trees
def tree_height(items, gap_group=0.12):
    """Canvas height needed by `draw_tree` for these items."""
    h = 0.04
    for i, it in enumerate(items):
        if i and it[0] == 0:
            h += gap_group if items[i - 1][0] > 0 else 0.0
        h += _row_h(it)
    return h + 0.02


def _row_h(it):
    n = max(nlines(it[2]), 1)
    return 0.07 + 0.155 * n + 0.08


def draw_tree(ax, items, top, *, indent=0.34, id_w=0.56, gap_group=0.12):
    """Indented function tree.

    items: (depth, ID, text, tag, colour) — depth 0 boxes are filled with
    `colour`; deeper boxes are white with a `colour` edge; `tag` (allocated
    subsystem, may be None) is set right-aligned in italic.  Children hang from
    an elbow connector dropped from their parent's left edge.
    """
    y = top
    parents: dict[int, tuple[float, float]] = {}   # depth → (connector x, y of box bottom)
    for i, it in enumerate(items):
        depth, fid, text, tag, col = it
        if i and depth == 0:
            y -= gap_group if items[i - 1][0] > 0 else 0.0
        h = _row_h(it) - 0.06
        x0 = depth * indent
        filled = depth == 0
        box(ax, x0, y, W - x0, h, col if filled else "white", col, lw=1.2 if filled else 1.0)
        tc = "white" if filled else COLORS["ink"]
        ym = y - h / 2 + 0.01
        ax.text(x0 + 0.10, ym, fid, ha="left", va="center_baseline", fontsize=FS, fontweight="bold",
                color=tc, zorder=3)
        ax.text(x0 + 0.10 + id_w, ym, text, ha="left", va="center_baseline", fontsize=FS, color=tc,
                linespacing=1.25, zorder=3)
        if tag:
            ax.text(W - 0.10, ym, tag, ha="right", va="center_baseline", fontsize=FS, style="italic",
                    color="white" if filled else col, zorder=3)
        if depth > 0 and depth - 1 in parents:
            px, pyb = parents[depth - 1]
            ax.plot([px, px, x0 + PAD], [pyb, ym, ym], color=col, lw=1.0, zorder=1,
                    solid_joinstyle="miter")
        parents[depth] = (x0 + 0.16, y - h + PAD)
        for d in list(parents):
            if d > depth:
                del parents[d]
        y -= h + 0.06
    return y


# --------------------------------------------------------------------------- flows
P = 0.178                   # rendered line pitch of 8.5 pt text at linespacing 1.25 (in)
HEAD = 0.20                 # height taken by a 9 pt bold outcome name (in)


def _outcome_text(ax, x, ym, head, body):
    t = HEAD + P * nlines(body)
    y0 = ym + t / 2
    ax.text(x + 0.12, y0, head, ha="left", va="top", fontsize=FS_HEAD, fontweight="bold",
            color="white", zorder=3)
    ax.text(x + 0.12, y0 - HEAD, body, ha="left", va="top", fontsize=FS, color="white",
            zorder=3, linespacing=1.25)


def _q_h(q):
    return 0.16 + P * nlines(q)


def _o_h(body):
    return 0.18 + HEAD + P * nlines(body)


def flow_cascade(ax, top, start, steps, last, *, qw=2.6, ox=2.98, gap=0.30,
                 yes="Yes", no="No"):
    """Vertical cascade of yes/no questions.

    start: text of the start pill; steps: list of (question, outcome_head,
    outcome_body, colour); last: (head, body, colour) reached on the final "No".
    Questions sit in the left column, the "Yes" outcome of each to its right.
    Returns the y of the bottom of the drawing.
    """
    ow = W - ox
    cx = qw / 2
    hs = 0.14 + P * nlines(start)
    box(ax, 0.1, top, qw - 0.2, hs, COLORS["ink"], COLORS["ink"])
    ax.text(cx, top - hs / 2, start, ha="center", va="center", fontsize=FS_HEAD,
            fontweight="bold", color="white", zorder=3, linespacing=1.25)
    y = top - hs
    for i, (q, head, body, col) in enumerate(steps):
        arrow(ax, (cx, y), (cx, y - gap))
        if i:
            ax.text(cx + 0.07, y - gap / 2, no, ha="left", va="center", fontsize=FS,
                    style="italic", color=GREY)
        y -= gap
        h = max(_q_h(q), _o_h(body))
        ym = y - h / 2
        box(ax, 0, y, qw, h, COLORS["band"], COLORS["accent"])
        ax.text(0.12, ym, q, ha="left", va="center", fontsize=FS, color=COLORS["ink"],
                zorder=3, linespacing=1.25)
        box(ax, ox, y, ow, h, col, col)
        _outcome_text(ax, ox, ym, head, body)
        arrow(ax, (qw, ym), (ox, ym))
        ax.text((qw + ox) / 2, ym + 0.05, yes, ha="center", va="bottom", fontsize=FS,
                style="italic", color=GREY)
        y -= h
    head, body, col = last
    arrow(ax, (cx, y), (cx, y - gap))
    ax.text(cx + 0.07, y - gap / 2, no, ha="left", va="center", fontsize=FS, style="italic",
            color=GREY)
    y -= gap
    hl = _o_h(body)
    box(ax, 0, y, qw, hl, col, col)
    _outcome_text(ax, 0, y - hl / 2, head, body)
    return y - hl


def cascade_height(start, steps, last, gap=0.30):
    h = 0.04 + 0.14 + P * nlines(start)
    for q, head, body, col in steps:
        h += gap + max(_q_h(q), _o_h(body))
    h += gap + _o_h(last[1])
    return h + 0.04
