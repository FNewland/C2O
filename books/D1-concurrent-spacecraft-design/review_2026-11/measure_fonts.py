"""Measure printed font sizes of textbook figures at 4.42 in text width.
Usage: python3 measure_fonts.py [--lang en|fr] name [name...]
Runs each generator in-process (fresh subprocess per figure), records every Text
actually drawn during savefig, and reads the final PNG width (PNGs go to a temp dir; book PNGs are not touched).
Printed pt = fontsize x 4.42 / (PNG px / 200)."""
import os, sys, subprocess, json, tempfile
FIGDIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "assets", "figures"))
TEXTW = 4.42

CHILD = r'''
import sys, os, json, runpy, tempfile
FIGDIR = sys.argv[1]; name = sys.argv[2]
sys.path.insert(0, FIGDIR); os.chdir(FIGDIR)
import matplotlib; matplotlib.use("Agg")
import matplotlib.text as mtext, matplotlib.figure as mfig
from PIL import Image
rec = []
orig_draw = mtext.Text.draw
def draw(self, renderer):
    if self.get_visible() and self.get_text().strip():
        rec.append(self)
    return orig_draw(self, renderer)
mtext.Text.draw = draw
orig_save = mfig.Figure.savefig
out = {}
def savefig(self, fname, *a, **k):
    rec.clear()
    fname = os.path.join(os.path.join(tempfile.gettempdir(), "figfont_out"), os.path.basename(str(fname)))   # never touch the book PNGs
    os.makedirs(os.path.join(tempfile.gettempdir(), "figfont_out"), exist_ok=True)
    r = orig_save(self, fname, *a, **k)
    w, h = Image.open(fname).size
    dpi = k.get("dpi") or matplotlib.rcParams["savefig.dpi"]
    titles = set()
    for ax in self.axes:
        titles |= {id(ax.title), id(ax._left_title), id(ax._right_title),
                   id(ax.xaxis.label), id(ax.yaxis.label)}
    if self._suptitle is not None: titles.add(id(self._suptitle))
    seen = {}
    for t in rec:
        seen[id(t)] = (t.get_fontsize(), t.get_text().replace("\n"," ")[:40], id(t) in titles)
    vals = list(seen.values())
    allmin = min(vals, key=lambda v: v[0])
    tl = [v for v in vals if v[2]]
    tmin = min(tl, key=lambda v: v[0]) if tl else None
    fmax = max(v[0] for v in vals)
    out.update(file=os.path.basename(str(fname)), w_px=w, w_in=w/dpi, min_fs=allmin[0], min_txt=allmin[1],
               title_min_fs=tmin[0] if tmin else None, title_txt=tmin[1] if tmin else None, max_fs=fmax)
    return r
mfig.Figure.savefig = savefig
sys.argv = ["fig_%s.py" % name]
runpy.run_path(os.path.join(FIGDIR, "fig_%s.py" % name), run_name="__main__")
print("JSON" + json.dumps(out))
'''

def main(argv):
    langs = ["en", "fr"]
    if "--lang" in argv:
        i = argv.index("--lang"); langs = [argv[i+1]]; argv = argv[:i]+argv[i+2:]
    print(f"{'figure':22s} {'lang':4s} {'w_in':>5s} {'scale':>5s} {'minfs':>5s} {'min_pt':>6s} {'ttl_pt':>6s} {'max_pt':>6s}  smallest text")
    for name in argv:
        for lang in langs:
            env = {**os.environ, "FIG_LANG": lang}
            r = subprocess.run([sys.executable, "-c", CHILD, FIGDIR, name], env=env, capture_output=True, text=True)
            line = [l for l in r.stdout.splitlines() if l.startswith("JSON")]
            if not line:
                print(name, lang, "FAIL", r.stderr[-400:]); continue
            d = json.loads(line[-1][4:]); s = TEXTW/d["w_in"]
            tp = d["title_min_fs"]*s if d["title_min_fs"] else float("nan")
            flag = "" if d["min_fs"]*s >= 6.5 and (tp != tp or tp >= 7.5) else "  <-- LOW"
            print(f"{name:22s} {lang:4s} {d['w_in']:5.2f} {s:5.2f} {d['min_fs']:5.1f} {d['min_fs']*s:6.2f} {tp:6.2f} {d['max_fs']*s:6.2f}  {d['min_txt']!r} / ttl {d['title_txt']!r}{flag}")

if __name__ == "__main__":
    main(sys.argv[1:])
