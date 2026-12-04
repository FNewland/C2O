#!/usr/bin/env python3
"""D3 Chapter 10: solar UV exposure of EOSAT-1 surfaces in equivalent sun hours.

ESH per face = sum over time of max(0, n . s_hat) x (1 - shadow fraction)
x (1 AU / r_sun)^2 x dt, in hours, for the nominal nadir attitude (geometry.yaml
body frame) and Sun-tracking wings (SADA about +Y, wing normal in the body
X-Z plane towards the Sun's projection). Earth-albedo UV is neglected.

One orbit (30 s steps) is propagated every 5 days through one year from the TLE
epoch; the per-orbit ESH rate is scaled to the year. The same is repeated with
the ascending node moved 60 deg west (LTAN 06:00, dawn-dusk) for comparison.

Run: python3 analysis/ch10_uv_esh.py  (writes analysis/ch10_uv_esh.out.json)
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

import ch09_12_orbitlib as ol

HERE = Path(__file__).resolve().parent
FACES = {"+X (ram)": (1, 0, 0), "-X (wake)": (-1, 0, 0), "+Y": (0, 1, 0), "-Y": (0, -1, 0),
         "+Z (zenith)": (0, 0, 1), "-Z (nadir)": (0, 0, -1)}
STEP = 30.0


def tle_with_raan(l2: str, raan: float) -> str:
    return l2[:17] + f"{raan:8.4f}" + l2[25:]


def year_esh(raan_shift=0.0, day_step=5):
    inp = dict(ol.inputs())
    raan0 = float(inp["tle2"][17:25])
    inp["tle2"] = tle_with_raan(inp["tle2"], raan0 + raan_shift)
    t0 = datetime.fromisoformat(inp["t0"].replace("Z", "+00:00"))
    period_h = 24.0 / inp["n_rev_day"]
    keys = list(FACES) + ["wing front", "wing back"]
    acc = {k: 0.0 for k in keys}
    sunlit_frac, betas, n_orb = [], [], 0
    for d in range(0, 365, day_step):
        st = t0 + timedelta(days=d)
        i2 = dict(inp); i2["t0"] = st.strftime("%Y-%m-%dT%H:%M:%SZ")
        trk = ol.baseline.track(i2, hours=period_h, step_s=STEP)
        esh = {k: 0.0 for k in keys}
        lit = 0.0
        for r in trk:
            s, dist = ol.sun_eci(r[0])
            sh = ol.shadow_fraction(r[4], s, dist)
            w = (1 - sh) * (ol.AU_KM / dist) ** 2 * STEP / 3600.0
            lit += (1 - sh) / len(trk)
            x, y, z = ol.lvlh(r[4], r[5])
            for k, (a, b, c) in FACES.items():
                esh[k] += max(0.0, float(np.dot(a * x + b * y + c * z, s))) * w
            sp = np.array([np.dot(s, x), np.dot(s, z)])
            nrm = np.linalg.norm(sp)
            if nrm > 1e-9:
                nw = (sp[0] * x + sp[1] * z) / nrm
                esh["wing front"] += max(0.0, float(np.dot(nw, s))) * w
                esh["wing back"] += max(0.0, float(np.dot(-nw, s))) * w
        for k in keys:
            acc[k] += esh[k] / period_h          # ESH per hour of orbit time
        sunlit_frac.append(lit)
        betas.append(ol.beta_angle_deg(trk[0][4], trk[0][5], ol.sun_eci(trk[0][0])[0]))
        n_orb += 1
    per_year = {k: acc[k] / n_orb * 8766.0 for k in keys}
    return {"esh_per_year_h": per_year, "sunlit_fraction_mean": float(np.mean(sunlit_frac)),
            "beta_min_deg": float(min(betas)), "beta_max_deg": float(max(betas)),
            "orbits_sampled": n_orb}


def main():
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    out["nominal_LTAN10"] = year_esh(0.0)
    out["dawn_dusk_LTAN06"] = year_esh(-60.0)
    n = out["nominal_LTAN10"]
    # check: a surface always normal to the Sun gets sunlit_fraction x 8766 h (x <1/r^2> ~ 1.00014)
    out["check_sun_normal_ESH_per_year"] = n["sunlit_fraction_mean"] * 8766.0
    out["active_phase_yr"] = 2.0
    out["esh_2yr_h"] = {k: 2.0 * v for k, v in n["esh_per_year_h"].items()}
    txt = json.dumps(out, indent=2)
    (HERE / "ch10_uv_esh.out.json").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    main()
