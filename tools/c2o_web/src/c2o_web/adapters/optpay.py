"""optpay: ground footprint and swath to scale, MTF against spatial frequency with the requirement
at Nyquist, SNR against radiance from the tool's noise terms, data volume against the downlink."""
from __future__ import annotations

import math

from ._generic import with_generic
from ._h import K, get, num, panel, raw, series, tile, vs


def adapt(r):
    kind = r.get("kind")
    panels, verdicts = [], []
    if kind in ("geometry", "budget"):
        p, v = _geometry(r, get(r, "data", "geometry") or r["data"])
        panels += p
        verdicts += v
    if kind in ("mtf", "budget"):
        panels += _mtf(r, get(r, "data", "mtf") or r["data"])
    if kind in ("radiometry", "budget"):
        panels += _snr(r, get(r, "data", "radiometry") or r["data"])
    if kind in ("datavol", "budget"):
        p, v = _datavol(r, get(r, "data", "datavol") or r["data"])
        panels += p
        verdicts += v
    if not panels and not verdicts:
        return None
    out = with_generic(r, panels, verdicts)
    out["panels"] = [p for p in out["panels"] if not p["id"].startswith("gen-table") and not (panels and p["id"] == "gen-limits")]
    return out


def _geometry(r, g):
    nad = g.get("nadir") or {}
    at = g.get("along_track") or {}
    sw = num(nad.get("swath_flat_km"))
    if sw is None:
        return [], []
    strip = num(at.get("strip_km")) or sw / 2
    gsd = num(nad.get("gsd_m"))
    lim_c = next((c for c in r.get("checks") or [] if "km >=" in c.get("detail", "")), None)
    v, lim = vs({"detail": lim_c["detail"].replace(">=", " vs ")}) if lim_c else (None, None)
    verdicts = [tile("viz.op.swath", sw, "km", lim, ">=", digits=1,
                     say=K("viz.op.swath_say", s=sw, l=lim or 0, m=(sw - lim) if lim else 0, g=gsd or 0, h=num(nad.get("altitude_km")) or 0))]
    rects = [{"x0": -sw / 2, "x1": sw / 2, "y0": 0.0, "y1": strip, "role": "swath", "label": K("viz.op.swath_lbl", s=sw)}]
    if lim:
        rects.append({"x0": -lim / 2, "x1": lim / 2, "y0": 0.0, "y1": strip, "role": "allowed", "label": K("viz.op.req_lbl", l=lim),
                      "key": "viz.op.required"})
    arrows = [{"x0": 0.0, "y0": 0.0, "x1": 0.0, "y1": strip, "label": "viz.op.ground_track"}]
    p = panel("plan", "op-footprint", "viz.op.fp_title", say=K("viz.op.fp_say", s=sw, t=strip, v=num(at.get("v_ground_km_s")) or 0),
              unit="km", x={"label": "viz.op.cross", "unit": "km"}, y={"label": "viz.op.along", "unit": "km"},
              rects=rects, arrows=arrows, points=[])
    va = g.get("vs_altitude") or []
    panels = [p]
    if va:
        panels.append(panel("line", "op-gsd-alt", "viz.op.gsd_title", say="viz.op.gsd_say", x={"label": "viz.op.altitude", "unit": "km"},
                            y={"label": "viz.op.gsd", "unit": "m", "zero": False},
                            series=[series("viz.op.gsd", [num(x.get("altitude_km")) for x in va], [num(x.get("gsd_m")) for x in va])],
                            markers=[{"x": num(nad.get("altitude_km")), "y": gsd, "label": K("viz.op.at_case", g=gsd or 0)}] if gsd else [],
                            area=False))
    return panels, verdicts


def _mtf(r, m):
    bands = m.get("bands") or {}
    req = None
    for c in r.get("checks") or []:
        if "MTF" in c.get("name", "") or "mtf" in c.get("name", "").lower():
            v, req = vs({"detail": c.get("detail", "").replace(">=", " vs ")})
    lines = []
    for b, x in bands.items():
        cv = x.get("curve") or {}
        if cv.get("nu_px") and cv.get("along"):
            lines.append(series(f"{b} nm", cv["nu_px"], cv["along"]))
    if not lines:
        return []
    nyq = 0.5
    return [panel("line", "op-mtf", "viz.op.mtf_title", say=K("viz.op.mtf_say", r=req or 0),
                  x={"label": "viz.op.freq", "unit": "cy/px"}, y={"label": "viz.op.mtf", "zero": True},
                  series=lines, hlines=[{"y": req, "label": "viz.op.mtf_req"}] if req else [],
                  vlines=[{"x": nyq, "label": "viz.op.nyquist"}], area=False)]


def _snr(r, rad):
    bands = rad.get("bands") or {}
    lines, spec = [], None
    for b, x in bands.items():
        typ = (x.get("levels") or {}).get("typ") or {}
        resp = num(x.get("responsivity_e_per_L"))
        nz = typ.get("noise") or {}
        if resp is None or not nz:
            continue
        floor2 = sum((num(nz.get(k)) or 0) ** 2 for k in ("dark_shot_e", "read_e", "quant_e"))
        lmax = num(((x.get("levels") or {}).get("max") or {}).get("radiance")) or 2 * (num(typ.get("radiance")) or 100)
        Ls = [lmax * 10 ** (k / 20 - 3) for k in range(0, 61)]
        snr = [resp * L / math.sqrt(resp * L + floor2) for L in Ls]
        lines.append(series(f"{b} nm", Ls, snr))
        spec = spec or x.get("snr_spec")
    if not lines:
        return []
    return [panel("line", "op-snr", "viz.op.snr_title", say="viz.op.snr_say",
                  x={"label": "viz.op.radiance", "unit": "W/(m²·sr·µm)", "scale": "log"}, y={"label": "viz.op.snr_full", "scale": "log"},
                  series=lines, area=False)]


def _datavol(r, d):
    for c in r.get("checks") or []:
        if "MB/day" in c.get("detail", "") and " vs " in c["detail"]:
            a, b = c["detail"].split(" vs ", 1)
            gen, dl = num(a), num(b)
            return [], [tile("viz.op.vol_share", 100 * gen / dl if gen and dl else None, "%", 100.0, "<=", digits=0,
                             say=K("viz.op.vol_say", g=gen or 0, d=dl or 0))]
    return [], []
