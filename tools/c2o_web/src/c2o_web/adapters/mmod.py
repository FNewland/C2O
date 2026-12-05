"""mmod: expected penetrations per face on the unfolded spacecraft, flux against particle size."""
from __future__ import annotations

import re

from ._generic import with_generic
from ._h import K, col, num, panel, raw, series, table

FACE = {"+X": "px", "-X": "mx", "+Y": "py", "-Y": "my", "+Z": "pz", "-Z": "mz"}


def adapt(r):
    panels = []
    t = table(r, "per face")
    if t:
        want = None
        for c in r.get("checks") or []:
            m = re.search(r"at ([\d.]+) mm", c.get("name", ""))
            if m:
                want = float(m.group(1))
        i_w, i_f, i_d, i_m = col(t, "wall"), col(t, "face"), col(t, "N debris"), col(t, "N meteoroid")
        walls = sorted({num(row[i_w]) for row in t["rows"] if num(row[i_w]) is not None})
        wall = want if want in walls else (walls[0] if walls else None)
        faces = {}
        for row in t["rows"]:
            if num(row[i_w]) == wall and str(row[i_f]) in FACE:
                faces[FACE[str(row[i_f])]] = {"value": (num(row[i_d]) or 0) + (num(row[i_m]) or 0), "label": str(row[i_f])}
        if len(faces) >= 4:
            panels.append(panel("cubenet", "mm-faces", K("viz.mm.faces_title", w=wall), say="viz.mm.faces_say", unit="", faces=faces))
    t = table(r, "face factors")
    if t and not panels:
        i_f, i_d = col(t, "face"), col(t, "debris face factor")
        faces = {FACE[str(row[i_f])]: {"value": num(row[i_d]), "label": str(row[i_f])} for row in t["rows"] if str(row[i_f]) in FACE}
        panels.append(panel("cubenet", "mm-factors", "viz.mm.factors_title", say="viz.mm.factors_say", unit="", faces=faces))
    t = table(r, "cumulative flux")
    if t:
        d = [num(row[0]) for row in t["rows"]]
        lines = [series(t["head"][j].split(" (")[0], d, [num(row[j]) for row in t["rows"]]) for j in range(1, min(len(t["head"]), 5))]
        panels.insert(0, panel("line", "mm-flux", "viz.mm.flux_title", say="viz.mm.flux_say", area=False,
                               x={"label": "viz.mm.size", "unit": "mm", "scale": "log"},
                               y={"label": "viz.mm.flux", "unit": "m⁻² yr⁻¹", "scale": "log"}, series=lines))
    out = with_generic(r, panels)
    out["panels"] = [p for p in out["panels"] if not (p["id"].startswith("gen-table") and panels)]
    return out
