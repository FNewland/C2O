"""series_save.py - page-size helper for the SP2 series restyle (Signals from Orbit rev 4, Ch 10-17, labs, App D).

The style itself comes from tools/sfo_series_style.py (apply_style). This module adds only:
  W        the 4.43 in text width;
  setup()  apply_style() plus the small marker size the rev 4 scripts were drawn with (3.5 pt);
  save()   writes <name>.png next to this file at 300 dpi, exactly 4.43 in (1329 px) wide: the subplot margins
           are adjusted until the drawn content fills the width (1 pt in the script = 1 pt on paper), and only
           the height is trimmed to the content.
"""
import os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox
sys.path.insert(0, "tools")
from sfo_series_style import apply_style

W = 4.43
OUT = os.path.dirname(os.path.abspath(__file__))


def setup(**extra):
    apply_style()
    plt.rcParams.update({"lines.markersize": 3.5, "legend.handlelength": 1.6})
    plt.rcParams.update(extra)


def save(fig, name, pad=0.03, fit=True):
    """Save at exactly W inches wide; fit=True moves subplot margins so content spans [pad, W-pad]."""
    for _ in range(6):
        fig.canvas.draw()
        tb = fig.get_tightbbox(fig.canvas.get_renderer())
        dl, dr = pad - tb.x0, (W - pad) - tb.x1
        if not fit or (abs(dl) < 0.004 and abs(dr) < 0.004):
            break
        sp = fig.subplotpars
        fig.subplots_adjust(left=sp.left + dl / W, right=sp.right + dr / W)
    fig.canvas.draw()
    tb = fig.get_tightbbox(fig.canvas.get_renderer())
    if tb.x0 < -0.001 or tb.x1 > W + 0.001:
        print(f"WARNING {name}: content spans x {tb.x0:.3f}..{tb.x1:.3f} in, outside 0..{W}")
    box = Bbox([[0, tb.y0 - pad], [W, tb.y1 + pad]])
    out = os.path.join(OUT, name + ".png")
    fig.savefig(out, dpi=300, bbox_inches=box)
    plt.close(fig)
    print("wrote", out)
