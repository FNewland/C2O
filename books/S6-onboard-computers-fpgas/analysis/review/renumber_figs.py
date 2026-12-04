"""Reviewer: renumber figures so numbers follow order of first appearance; rename PNG + script stems."""
import re, subprocess
from pathlib import Path
VOL = Path(__file__).resolve().parents[2]
CH = VOL/"chapters"; FS = VOL/"figures/scripts"; FO = VOL/"figures/out"
# (chapter file prefix, {old_n: new_n}, {old_stem: new_stem})
MAP = {
 "01": {1:2, 2:1},
 "05": {2:1, 3:2, 1:3},
 "06": {3:4, 4:3},
 "07": {3:4, 4:3},
 "09": {2:3, 3:2},
 "13": {1:2, 2:1},
}
stems = {}
for ch, m in MAP.items():
    c = int(ch)
    for f in FO.glob(f"fig_S6_{ch}_*_*.png"):
        n = int(f.stem.split("_")[3]); slug = "_".join(f.stem.split("_")[4:])
        if n in m: stems[f.stem] = f"fig_S6_{ch}_{m[n]}_{slug}"
    # labels in all chapter files
    for p in CH.glob("*.md"):
        t = p.read_text(); t0 = t
        def sub(mo):
            n = int(mo.group(2)); return f"{mo.group(1)}{c}.@@{m.get(n, n)}"
        t = re.sub(r"(Figures? |Figure )%d\.(\d+)\b" % c, sub, t)
        # handle "Figures 5.1 and 5.2" second number
        t = re.sub(r"(Figures %d\.@@\d+(?:,| and| to|–)\s*)%d\.(\d+)\b" % (c, c), lambda mo: f"{mo.group(1)}{c}.@@{m.get(int(mo.group(2)), int(mo.group(2)))}", t)
        t = t.replace(f"{c}.@@", f"{c}.")
        if t != t0: p.write_text(t)
# rename files: two-phase
for old, new in stems.items():
    (FO/f"{old}.png").rename(FO/f"{old}.tmp_png")
    (FS/f"{old}.py").rename(FS/f"{old}.tmp_py")
for old, new in stems.items():
    (FO/f"{old}.tmp_png").rename(FO/f"{new}.png")
    (FS/f"{old}.tmp_py").rename(FS/f"{new}.py")
    s = (FS/f"{new}.py").read_text().replace(old, new); (FS/f"{new}.py").write_text(s)
for p in CH.glob("*.md"):
    t = p.read_text(); t0 = t
    for old, new in stems.items(): t = t.replace(f"{old}.png", f"@@{new}.png")
    t = t.replace("@@fig_", "fig_")
    if t != t0: p.write_text(t)
for k,v in stems.items(): print(k, "->", v)
