"""radenv: dose against shield depth, sector shielding, upset rates, displacement damage, spectra."""
from __future__ import annotations

import re

from ._h import K, check, col, get, num, panel, raw, series, table, tile

FACES = {"px": "+X", "mx": "−X", "py": "+Y", "my": "−Y", "pz": "+Z", "mz": "−Z"}


def adapt(r):
    fn = {"dose": _dose, "sector": _sector, "see": _see, "ddd": _ddd, "spectra": _spectra}.get(r.get("kind"))
    return fn(r) if fn else None


def _rdm(r):
    c = check(r, "RDM")
    if not c:
        return None
    m = re.search(r"RDM ([\d.]+)", c.get("detail", ""))
    lim = re.search(r"RDM >= ([\d.]+)", c["name"])
    return tile("viz.re.rdm", float(m.group(1)) if m else None, "", float(lim.group(1)) if lim else None, ">=", digits=1,
                say=raw(c.get("detail", "")), st="pass" if c["passed"] else "fail")


def _dose(r):
    d = r["data"]
    depths = d.get("depths_mm") or []
    lines = []
    for case, v in d.items():
        if not isinstance(v, dict):
            continue
        for method, m in v.items():
            if isinstance(m, dict) and m.get("total") and m.get("depths_mm"):
                lines.append(series(f"{case} {method}", m["depths_mm"], m["total"]))
    t = table(r, "dose")
    rep = num(t["rows"][0][col(t, "depth")]) if t and t["rows"] else None
    verdicts = []
    if t and t["rows"]:
        row = t["rows"][0]
        verdicts.append(tile(K("viz.re.dose_at", d=rep), num(row[col(t, "sphere_total")]), "rad", st="info", digits=0,
                             say=K("viz.re.dose_say", c=raw(row[0]), m=raw(row[1]))))
    rd = _rdm(r)
    if rd:
        verdicts.append(rd)
    hl, say = [], "viz.re.dose_title_say"
    tid = d.get("tid") or {}
    if tid:
        first = next(iter(tid.values()))
        req, rating = num(first.get("rating_required_rad")), num(first.get("rating_rad") or first.get("rating"))
        if req:
            hl.append({"y": req, "label": "viz.re.rating_needed"})
            say = K("viz.re.rating_say", d=num(first.get("dose_rad")) or 0, k=num(first.get("rdm_required")) or 0, r=req)
        if rating:
            hl.append({"y": rating, "label": "viz.re.part_rating"})
    return {"verdicts": verdicts,
            "panels": [panel("line", "re-dose", "viz.re.dose_title", say=say,
                             x={"label": "viz.ax.depth", "unit": "mm Al", "scale": "log"},
                             y={"label": "viz.ax.dose", "unit": "rad", "scale": "log"}, series=lines[:6], area=False,
                             hlines=hl, vlines=[{"x": rep, "label": "viz.re.design_depth"}] if rep else [])] if lines else []}


def _sector(r):
    d = r["data"]
    t = table(r, "sector")
    panels, verdicts = [], []
    rd = _rdm(r)
    if rd:
        verdicts.append(rd)
    if t and t["rows"]:
        row = t["rows"][0]
        items = [{"name": K(f"viz.re.{k}"), "value": num(row[col(t, k)])} for k in ("sector_rad", "walls_rad", "sphere_min_rad")
                 if col(t, k) is not None]
        panels.append(panel("bars", "re-sector", K("viz.re.sector_title", c=raw(row[0])), say="viz.re.sector_say", unit="rad",
                            x={"label": "viz.ax.dose", "unit": "rad"}, items=items))
    faces = d.get("face_mm_al") or {}
    if faces:
        panels.append(panel("cubenet", "re-faces", "viz.re.faces_title", say="viz.re.faces_say", unit="mm Al",
                            faces={k: {"value": num(v), "label": FACES.get(k, k)} for k, v in faces.items()}))
    return {"verdicts": verdicts, "panels": panels}


def _see(r):
    t = table(r, "see")
    if not t:
        return None
    i_t, i_s, i_u = col(t, "term"), col(t, "spectrum"), col(t, "upsets_day")
    items = [{"name": raw(f"{row[i_t]} · {row[i_s]}"), "value": num(row[i_u])} for row in t["rows"] if num(row[i_u]) is not None]
    worst = max(items, key=lambda it: it["value"]) if items else None
    return {"verdicts": [tile("viz.re.upsets", worst["value"], "viz.re.per_day", st="info", digits=1,
                              say=K("viz.re.upsets_say", s=worst["name"]))] if worst else [],
            "panels": [panel("bars", "re-see", "viz.re.see_title", say="viz.re.see_say", unit="/d",
                             x={"label": "viz.re.upsets_axis", "unit": "/d"}, items=items)]}


def _ddd(r):
    t = table(r, "ddd")
    if not t:
        return None
    i_c, i_i, i_r, i_k = col(t, "case"), col(t, "item"), col(t, "remaining"), col(t, "configured")
    items = [{"name": raw(f"{row[i_i]} · {row[i_c]}"), "value": num(row[i_r]), "limit": num(row[i_k]), "cmp": "≥",
              "status": ("pass" if num(row[i_r]) >= num(row[i_k]) else "fail") if num(row[i_k]) is not None else None}
             for row in t["rows"] if num(row[i_r]) is not None]
    return {"verdicts": [], "panels": [panel("bars", "re-ddd", "viz.re.ddd_title", say="viz.re.ddd_say", unit="",
                                             x={"label": "viz.pb.remaining"}, items=items, limit_label="viz.re.configured")]}


def _spectra(r):
    oa = get(r, "data", "orbit_average") or {}
    lines = []
    for name, sp in oa.items():
        if isinstance(sp, dict):
            pts = sorted((num(k), num(v)) for k, v in sp.items() if num(k) and num(v))
            lines.append(series(name, [p[0] for p in pts], [p[1] for p in pts]))
    return {"verdicts": [], "panels": [panel("line", "re-spectra", "viz.re.spectra_title", say="viz.re.spectra_say",
                                             x={"label": "viz.re.energy", "unit": "MeV", "scale": "log"},
                                             y={"label": "viz.re.flux", "unit": "cm⁻² s⁻¹", "scale": "log"},
                                             series=lines, area=False)] if lines else []}
