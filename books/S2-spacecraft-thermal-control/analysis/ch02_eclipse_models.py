#!/usr/bin/env python3
"""S2 Chapter 2: EOSAT-1 beta angle and eclipse over a year, three shadow models.

Volume S2, *Spacecraft Thermal Control* (CC BY 4.0).

Routes, each independent of the simulator code:
  A. Analytic: beta from the low-precision Sun (c2o_core.orbit) with the node
     drifting at the SGP4 secular rate; eclipse fraction for a circular orbit at
     the configured 513 km with cylindrical, conical-umbra and umbra+penumbra
     shadow limits (c2o_core.orbit.eclipse_fraction, Earth radius 6371 km as the
     simulator).
  B. Propagated: the canonical TLE (orbit.yaml) propagated with the `sgp4`
     package (WGS-72) for one orbit per day over a year at 2 s steps; for each
     sample the Sun's visible fraction is computed from the apparent discs of
     Sun and Earth (spherical Earth, 6371 km), as the simulator's single eclipse
     authority describes. Reported: umbra fraction, umbra+penumbra fraction, and
     the light-weighted dark fraction 1 - mean(sun fraction).
  C. Brute-force numeric check of the cylindrical formula at three betas
     (c2o_core.orbit.eclipse_fraction_numerical).

Also: penumbra crossing duration at the two beta extremes, the dates of the beta
extremes, the solar flux on those dates, and the beta at which eclipses vanish.

Run:  python3 ch02_eclipse_models.py        (about 20 s)
"""
from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
CFG = REPO / "sim" / "configs" / "eosat1"
sys.dont_write_bytecode = True  # no __pycache__ outside the volume
sys.path.insert(0, str(REPO / "tools" / "c2o_core" / "src"))
from c2o_core import orbit as co  # noqa: E402
from c2o_core.constants import AU, R_SUN  # noqa: E402
from sgp4.api import Satrec, WGS72  # noqa: E402

orb = yaml.safe_load(open(CFG / "orbit.yaml", encoding="utf-8"))
TLE1, TLE2 = orb["tle_line1"], orb["tle_line2"]
H_M = float(orb["altitude_km"]) * 1e3
RE_M = float(orb["earth_radius_km"]) * 1e3
EPOCH = datetime.fromisoformat(orb["t0_epoch"].replace("Z", "+00:00"))
PERIOD_S = 86400.0 / float(TLE2[52:63])

sat = Satrec.twoline2rv(TLE1, TLE2, WGS72)
raan0 = math.radians(float(TLE2[17:25]))
inc = math.radians(float(TLE2[8:16]))
raan_dot = sat.nodedot / 60.0          # rad/s

out: dict = {"inputs": {"tle": [TLE1, TLE2], "h_km": H_M / 1e3, "re_km": RE_M / 1e3,
                        "period_min": PERIOD_S / 60, "raan_dot_deg_day": math.degrees(raan_dot) * 86400}}

# ---------------------------------------------------------------------------
# A. analytic beta and eclipse
# ---------------------------------------------------------------------------
days, beta = co.beta_series(raan0, inc, EPOCH, EPOCH, 365.0, 1.0, raan_dot=raan_dot)
beta_deg = np.degrees(beta)
k_min, k_max = int(np.argmin(np.abs(beta_deg))), int(np.argmax(np.abs(beta_deg)))


def fr(model: str, b_deg: float) -> float:
    return co.eclipse_fraction(H_M, math.radians(b_deg), model, RE_M)


A = {"beta_min_deg": float(beta_deg.min()), "beta_max_deg": float(beta_deg.max()),
     "date_abs_beta_min": (EPOCH + timedelta(days=float(days[k_min]))).date().isoformat(),
     "date_abs_beta_max": (EPOCH + timedelta(days=float(days[k_max]))).date().isoformat(),
     "ltan_epoch_h": co.ltan_from_raan(raan0, EPOCH)}
for model in ("cylindrical", "conical", "penumbra"):
    A[f"beta_star_deg_{model}"] = math.degrees(co.beta_star(H_M, RE_M, model))
    for b in (0.0, 20.8, 31.2):
        f = fr(model, b)
        A[f"f_{model}_beta{b:g}"] = f
        A[f"t_{model}_beta{b:g}_min"] = f * PERIOD_S / 60
# penumbra crossing per transition (entry or exit)
for b in (20.8, 31.2):
    A[f"penumbra_crossing_s_beta{b:g}"] = (fr("penumbra", b) - fr("conical", b)) / 2 * PERIOD_S
A["f_cyl_series"] = [fr("cylindrical", float(x)) for x in beta_deg]
A["f_umbra_series"] = [fr("conical", float(x)) for x in beta_deg]

# C. numeric check of the cylindrical formula
A["check_numeric_cyl"] = {str(b): co.eclipse_fraction_numerical(H_M, math.radians(b), 200000, RE_M)
                          for b in (0.0, 20.8, 31.2)}
out["analytic"] = A
out["days"] = days.tolist()
out["beta_deg"] = beta_deg.tolist()

# ---------------------------------------------------------------------------
# B. propagated: SGP4 + finite-disc shadow
# ---------------------------------------------------------------------------


def disc_overlap(theta: np.ndarray, a: np.ndarray, b: float | np.ndarray) -> np.ndarray:
    """Fraction of a disc of angular radius a hidden by a disc of radius b at separation theta."""
    a = np.broadcast_to(a, theta.shape).astype(float)
    b = np.broadcast_to(b, theta.shape).astype(float)
    f = np.zeros_like(theta)
    full = theta <= (b - a)
    f[full] = 1.0
    part = (theta < a + b) & ~full
    t, aa, bb = theta[part], a[part], b[part]
    # small-angle planar lens area
    c1 = np.clip((t ** 2 + aa ** 2 - bb ** 2) / (2 * t * aa), -1, 1)
    c2 = np.clip((t ** 2 + bb ** 2 - aa ** 2) / (2 * t * bb), -1, 1)
    lens = (aa ** 2 * np.arccos(c1) + bb ** 2 * np.arccos(c2)
            - 0.5 * np.sqrt(np.clip((-t + aa + bb) * (t + aa - bb) * (t - aa + bb) * (t + aa + bb), 0, None)))
    f[part] = lens / (np.pi * aa ** 2)
    return f


step = 2.0
n_step = int(PERIOD_S / step)
B_rows = []
alt_all = []
for d in range(0, 365, 1):
    t_start = EPOCH + timedelta(days=d)
    ts = [t_start + timedelta(seconds=k * step) for k in range(n_step)]
    jd = np.array([2440587.5 + t.timestamp() / 86400.0 for t in ts])
    jd_i = np.floor(jd)
    fr_ = jd - jd_i
    e, r, v = sat.sgp4_array(jd_i, fr_)
    r = r * 1e3
    s_hat = co.sun_vector_eci(t_start + timedelta(seconds=PERIOD_S / 2))
    s_dist = co.sun_distance(t_start)
    rn = np.linalg.norm(r, axis=1)
    alt_all.append(rn - RE_M)
    # direction from satellite to Earth centre and to Sun (Sun far: ~s_hat)
    to_sun = s_hat[None, :] * s_dist - r
    to_sun /= np.linalg.norm(to_sun, axis=1)[:, None]
    to_earth = -r / rn[:, None]
    theta = np.arccos(np.clip(np.sum(to_sun * to_earth, axis=1), -1, 1))
    a_sun = np.full_like(theta, math.asin(float(R_SUN) / s_dist))
    b_earth = np.arcsin(RE_M / rn)
    hidden = disc_overlap(theta, a_sun, b_earth)
    sunfrac = 1 - hidden
    # beta from the propagated orbit normal
    h = np.cross(r[0], v[0])
    h /= np.linalg.norm(h)
    b_prop = math.degrees(math.asin(float(np.dot(h, s_hat))))
    B_rows.append({"day": d, "beta_deg": b_prop,
                   "f_umbra": float(np.mean(sunfrac <= 1e-9)),
                   "f_any_shadow": float(np.mean(sunfrac < 1 - 1e-9)),
                   "f_dark_weighted": float(1 - np.mean(sunfrac))})
alt_all = np.concatenate(alt_all)
B = {"rows": B_rows,
     "beta_range_deg": [min(r["beta_deg"] for r in B_rows), max(r["beta_deg"] for r in B_rows)],
     "f_umbra_range": [min(r["f_umbra"] for r in B_rows), max(r["f_umbra"] for r in B_rows)],
     "f_any_range": [min(r["f_any_shadow"] for r in B_rows), max(r["f_any_shadow"] for r in B_rows)],
     "f_dark_range": [min(r["f_dark_weighted"] for r in B_rows), max(r["f_dark_weighted"] for r in B_rows)],
     "alt_km_6371_min_mean_max": [float(alt_all.min() / 1e3), float(alt_all.mean() / 1e3), float(alt_all.max() / 1e3)],
     "radius_km_mean": float(alt_all.mean() / 1e3 + RE_M / 1e3)}
B["t_dark_range_min"] = [x * PERIOD_S / 60 for x in B["f_dark_range"]]
out["propagated"] = B
# Problem 2.2: dawn-dusk SSO (LTAN 18:00) at 513 km, same inclination: beta = asin(sin(i + delta))
# (node 90 deg east of the Sun, equation of time neglected); eclipse-free while beta > beta*.
dd = {}
decs = []
t0 = datetime(2027, 1, 1, tzinfo=timezone.utc)
for k in range(365):
    _, dec = co.sun_ra_dec(t0 + timedelta(days=k))
    decs.append(dec)
decs = np.array(decs)
b_dd = np.degrees(np.arcsin(np.sin(inc + decs)))
bstar_cyl = math.degrees(co.beta_star(H_M, RE_M, "cylindrical"))
ecl_days = np.where(b_dd < bstar_cyl)[0]
dd["beta_min_deg"] = float(b_dd.min())
dd["beta_max_deg"] = float(b_dd.max())
dd["beta_star_deg"] = bstar_cyl
dd["dec_threshold_deg"] = math.degrees(math.pi - math.radians(bstar_cyl) - inc)
dd["eclipse_season_first"] = (t0 + timedelta(days=int(ecl_days.min()))).date().isoformat() if len(ecl_days) else None
dd["eclipse_season_last"] = (t0 + timedelta(days=int(ecl_days.max()))).date().isoformat() if len(ecl_days) else None
dd["eclipse_days"] = int(len(ecl_days))
dd["max_eclipse_min"] = fr("cylindrical", float(b_dd.min())) * PERIOD_S / 60
out["dawn_dusk_problem"] = dd
out["number_log_sampling"] = {"step_s": 30.0, "samples_per_orbit": PERIOD_S / 30.0,
                              "resolution": 30.0 / PERIOD_S}
out["number_log"] = {"beta_deg": [-31.2, -20.8], "f_ecl": [0.351, 0.372], "t_min": [33.2, 35.2]}

if __name__ == "__main__":
    (HERE / "ch02_eclipse_models.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"raan dot {out['inputs']['raan_dot_deg_day']:.5f} deg/day; period {PERIOD_S/60:.2f} min")
    print(f"A beta {A['beta_min_deg']:.2f} .. {A['beta_max_deg']:.2f}; |beta| min on {A['date_abs_beta_min']},"
          f" max on {A['date_abs_beta_max']}; LTAN {A['ltan_epoch_h']:.2f} h")
    for model in ("cylindrical", "conical", "penumbra"):
        print(f"  {model:12s} beta* {A[f'beta_star_deg_{model}']:.2f}; f(0) {A[f'f_{model}_beta0']:.4f} "
              f"f(20.8) {A[f'f_{model}_beta20.8']:.4f} ({A[f't_{model}_beta20.8_min']:.2f} min) "
              f"f(31.2) {A[f'f_{model}_beta31.2']:.4f} ({A[f't_{model}_beta31.2_min']:.2f} min)")
    print(f"  penumbra crossing {A['penumbra_crossing_s_beta20.8']:.1f} s (20.8), {A['penumbra_crossing_s_beta31.2']:.1f} s (31.2)")
    print(f"  numeric cyl check {A['check_numeric_cyl']}")
    print("dawn-dusk", out["dawn_dusk_problem"], "NL sampling", out["number_log_sampling"])
    print(f"B beta {B['beta_range_deg']}, umbra {B['f_umbra_range']}, any {B['f_any_range']}, "
          f"dark-weighted {B['f_dark_range']} ({B['t_dark_range_min'][0]:.2f}-{B['t_dark_range_min'][1]:.2f} min); "
          f"alt (6371) {B['alt_km_6371_min_mean_max']}")
