#!/usr/bin/env python3
"""D3 baseline check: the headline EOSAT-1 environment numbers volume D3 rests on.

Reads the EOSAT-1 configuration (sim/configs/eosat1/) and computes:

  H1  Orbit geometry from the TLE: semi-major axis, period, speed, ram speed
      relative to the corotating atmosphere, orbits in the 2-year active phase.
  H2  Geomagnetic field magnitude along the orbit with the simulator's own
      tilted-dipole model (smo_common.attitude.igrf_dipole_eci constants), and
      the residual-dipole disturbance torque it implies (aocs.yaml).
  H3  Natural decay lifetime from 513 km: (a) reproduction of the method
      recorded in subsystems/prop.yaml (CIRA-72 exponential, x0.35 for solar
      minimum); (b) the open route the book will teach, NRLMSIS 2.1 global-mean
      density (pymsis) at sustained F10.7 = 70, 140, 200.
  H4  Atomic-oxygen ram fluence over the 2-year active phase along the real
      orbit (NRLMSIS 2.1 sampled on the SGP4 track) and the Kapton H erosion
      depth it implies.
  H5  SEU/EDAC: the per-bit upset rate implied by the simulator's SEU model
      (obdh_basic.py, 1.5e-4 /s) over the 256 MB EDAC RAM of the OBDH manual,
      and the expected number of uncorrectable double-bit words for several
      scrub intervals (analytic, checked by Monte Carlo).

Every value printed here is copied to NUMBERS.md with its check.
Run:  python3 analysis/00_baseline_check.py [--json out.json]
Needs: numpy, pyyaml, sgp4, pymsis (pip install pymsis; MSIS2 code is NRL's,
non-commercial use).
"""
from __future__ import annotations

import argparse
import json
import math
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]                       # .../c2o
CFG = REPO / "sim" / "configs" / "eosat1"
OBDH_PY = (REPO / "sim" / "packages" / "smo-simulator" / "src" / "smo_simulator"
           / "models" / "obdh_basic.py")

# Constants (WGS-84 and D1 Part V, so the volumes agree)
MU = 398600.4418            # km^3/s^2
RE = 6378.137               # km, WGS-84 equatorial radius
F_WGS84 = 1.0 / 298.257223563
OMEGA_E = 7.2921150e-5      # rad/s
YEAR_S = 365.25 * 86400.0
M_O = 15.999 * 1.66053907e-27   # kg, atomic oxygen
# Simulator tilted-dipole constants (smo_common/attitude.py)
B0_SURF = 3.12e-5           # T
DIPOLE_COLAT_DEG = 9.41
DIPOLE_ELONG_DEG = -72.7
# Kapton H erosion yield [cm^3/atom], Banks, de Groh & Miller, NASA/TM-2004-213400
EY_KAPTON = 3.0e-24

# CIRA-72 exponential atmosphere, base altitude [km], base density [kg/m^3],
# scale height [km]: the table subsystems/prop.yaml records it used (method
# reproduction only; the book teaches NRLMSIS).
CIRA72 = [
    (100, 5.297e-7, 5.877), (110, 9.661e-8, 7.263), (120, 2.438e-8, 9.473),
    (130, 8.484e-9, 12.636), (140, 3.845e-9, 16.149), (150, 2.070e-9, 22.523),
    (180, 5.464e-10, 29.740), (200, 2.789e-10, 37.105), (250, 7.248e-11, 45.546),
    (300, 2.418e-11, 53.628), (350, 9.518e-12, 53.298), (400, 3.725e-12, 58.515),
    (450, 1.585e-12, 60.828), (500, 6.967e-13, 63.822), (600, 1.454e-13, 71.835),
    (700, 3.614e-14, 88.667), (800, 1.170e-14, 124.64),
]


def load_yaml(p: Path):
    with open(p, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------- inputs
def read_inputs() -> dict:
    orbit = load_yaml(CFG / "orbit.yaml")
    prop = load_yaml(CFG / "subsystems" / "prop.yaml")
    aocs = load_yaml(CFG / "subsystems" / "aocs.yaml")
    l2 = orbit["tle_line2"]
    n_rev_day = float(l2[52:63])
    prop_txt = (CFG / "subsystems" / "prop.yaml").read_text(encoding="utf-8")
    m = re.search(r"B = m/\(C_D\*A\) = ([0-9.]+) kg/m2", prop_txt)
    bc = float(m.group(1))
    obdh_txt = OBDH_PY.read_text(encoding="utf-8")
    m2 = re.search(r"seu_prob = ([0-9.eE+-]+) \* dt", obdh_txt)
    seu_rate = float(m2.group(1))
    manual = (CFG / "manual" / "04_obdh.md").read_text(encoding="utf-8")
    m3 = re.search(r"\| RAM\s*\|\s*(\d+) MB \(EDAC protected\)", manual)
    ram_mb = int(m3.group(1))
    return {
        "tle1": orbit["tle_line1"], "tle2": orbit["tle_line2"],
        "t0": orbit["t0_epoch"], "alt_km": float(orbit["altitude_km"]),
        "inc_deg": float(orbit["inclination_deg"]), "n_rev_day": n_rev_day,
        "dry_kg": float(prop["sc_dry_mass_kg"]),
        "prop_kg": float(prop["propellant_mass_kg"]),
        "bc_kg_m2": bc,
        "residual_dipole_am2": aocs["disturbances"]["residual_dipole_am2"],
        "seu_rate_per_s": seu_rate, "ram_mb": ram_mb,
        "active_phase_yr": 2.0,   # prop.yaml dV budget: "2-yr active phase"
    }


# ---------------------------------------------------------------- H1
def h1_orbit(inp: dict) -> dict:
    n = inp["n_rev_day"] * 2 * math.pi / 86400.0          # rad/s
    a = (MU / n ** 2) ** (1 / 3)
    T = 2 * math.pi / n
    v = math.sqrt(MU / a)
    # check: period from Kepler with a = R_E + 513 km (D1 convention)
    a2 = RE + inp["alt_km"]
    T2 = 2 * math.pi * math.sqrt(a2 ** 3 / MU)
    orbits = inp["active_phase_yr"] * YEAR_S / T
    return {"a_km": a, "T_min": T / 60, "v_km_s": v,
            "T_check_min_from_RE_plus_h": T2 / 60, "orbits_active_phase": orbits}


# ---------------------------------------------------------------- track
def gmst_rad(jd_ut1: float) -> float:
    t = (jd_ut1 - 2451545.0) / 36525.0
    g = (67310.54841 + (876600 * 3600 + 8640184.812866) * t
         + 0.093104 * t * t - 6.2e-6 * t ** 3)
    return math.radians((g % 86400.0) / 240.0)


def ecef_to_geodetic(x, y, z):
    e2 = F_WGS84 * (2 - F_WGS84)
    lon = math.atan2(y, x)
    p = math.hypot(x, y)
    lat = math.atan2(z, p * (1 - e2))
    for _ in range(6):
        N = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
        h = p / math.cos(lat) - N
        lat = math.atan2(z, p * (1 - e2 * N / (N + h)))
    N = RE / math.sqrt(1 - e2 * math.sin(lat) ** 2)
    h = p / math.cos(lat) - N
    return math.degrees(lat), math.degrees(lon), h


def track(inp: dict, hours: float = 24.0, step_s: float = 30.0):
    from sgp4.api import Satrec, jday
    sat = Satrec.twoline2rv(inp["tle1"], inp["tle2"])
    t0 = datetime.fromisoformat(inp["t0"].replace("Z", "+00:00"))
    rows = []
    for k in range(int(hours * 3600 / step_s)):
        t = t0 + timedelta(seconds=k * step_s)
        jd, fr = jday(t.year, t.month, t.day, t.hour, t.minute,
                      t.second + t.microsecond * 1e-6)
        e, r, v = sat.sgp4(jd, fr)
        if e:
            raise RuntimeError(f"SGP4 error {e}")
        g = gmst_rad(jd + fr)
        c, s = math.cos(g), math.sin(g)
        x, y, z = c * r[0] + s * r[1], -s * r[0] + c * r[1], r[2]
        lat, lon, h = ecef_to_geodetic(x, y, z)
        r_v = np.array(r)
        v_rel = np.array(v) - np.cross([0.0, 0.0, OMEGA_E], r_v)
        rows.append((t, lat, lon, h, r_v, np.array(v), np.linalg.norm(v_rel), g))
    return rows


# ---------------------------------------------------------------- H2
def dipole_field_eci(r_km: np.ndarray, gmst: float) -> np.ndarray:
    colat, elong = math.radians(DIPOLE_COLAT_DEG), math.radians(DIPOLE_ELONG_DEG)
    m_ecef = np.array([math.sin(colat) * math.cos(elong),
                       math.sin(colat) * math.sin(elong), math.cos(colat)])
    cg, sg = math.cos(gmst), math.sin(gmst)
    m_hat = np.array([[cg, -sg, 0], [sg, cg, 0], [0, 0, 1]]) @ m_ecef
    r = np.linalg.norm(r_km)
    rh = r_km / r
    return B0_SURF * (RE / r) ** 3 * (3 * np.dot(m_hat, rh) * rh - m_hat)


def h2_field(inp: dict, trk) -> dict:
    B = np.array([np.linalg.norm(dipole_field_eci(row[4], row[7])) for row in trk])
    m = float(np.linalg.norm(inp["residual_dipole_am2"]))
    # analytic check: centred dipole at mean radius, |B| = B0 (RE/r)^3 sqrt(1+3 sin^2 lat_m)
    r_mean = float(np.mean([np.linalg.norm(row[4]) for row in trk]))
    b_eq = B0_SURF * (RE / r_mean) ** 3
    return {"B_min_uT": B.min() * 1e6, "B_max_uT": B.max() * 1e6,
            "B_mean_uT": B.mean() * 1e6,
            "check_B_eq_uT_mean_r": b_eq * 1e6, "check_B_pole_uT_mean_r": 2 * b_eq * 1e6,
            "residual_dipole_am2": m,
            "torque_max_Nm": m * B.max(), "torque_min_Nm": m * B.min()}


# ---------------------------------------------------------------- H3
def rho_cira(h_km: float, scale: float = 1.0) -> float:
    base = CIRA72[0]
    for row in CIRA72:
        if h_km >= row[0]:
            base = row
    h0, r0, H = base
    return scale * r0 * math.exp(-(h_km - h0) / H)


def decay_years(rho_fn, h0_km: float, bc: float, h_end: float = 120.0) -> float:
    """Integrate da/dt = -sqrt(mu a) rho / B for a circular orbit (RK4 on h)."""
    def dhdt(h):  # km/s
        a_m = (RE + h) * 1e3
        return -math.sqrt(MU * 1e9 * a_m) * rho_fn(h) / bc / 1e3
    h, t = h0_km, 0.0
    while h > h_end:
        dt = min(5.0 * 86400.0, max(600.0, 0.2 / abs(dhdt(h))))  # <=0.2 km per step
        k1 = dhdt(h); k2 = dhdt(h + 0.5 * dt * k1)
        k3 = dhdt(h + 0.5 * dt * k2); k4 = dhdt(h + dt * k3)
        h += dt * (k1 + 2 * k2 + 2 * k3 + k4) / 6
        t += dt
    return t / YEAR_S


def msis_global_mean_table(f107: float, ap: float = 15.0):
    import pymsis
    alts = np.arange(100.0, 621.0, 10.0)
    lats = np.arange(-87.5, 90.0, 5.0)
    lons = np.arange(0.0, 360.0, 15.0)
    dates = np.array(["2026-03-20T12:00", "2026-06-21T12:00",
                      "2026-09-22T12:00", "2026-12-21T12:00"], dtype="datetime64[m]")
    out = pymsis.calculate(dates, lons, lats, alts,
                           f107s=np.full(len(dates), f107),
                           f107as=np.full(len(dates), f107),
                           aps=np.full((len(dates), 7), ap), version=2.1)
    rho = out[..., pymsis.Variable.MASS_DENSITY]   # (date, lon, lat, alt)
    w = np.cos(np.radians(lats))[None, None, :, None]
    gm = (rho * w).sum(axis=(0, 1, 2)) / (w.sum() * len(dates) * len(lons))
    return alts, gm


def h3_lifetime(inp: dict) -> dict:
    bc, h0 = inp["bc_kg_m2"], inp["alt_km"]
    res = {"bc_kg_m2": bc,
           "cira_mean_yr": decay_years(lambda h: rho_cira(h), h0, bc),
           "cira_min_yr": decay_years(lambda h: rho_cira(h, 0.35), h0, bc)}
    # closed-form check (D1 7.3.3): tau ~ H B / (rho sqrt(mu a))
    rho0, H = rho_cira(h0), 63.822e3
    res["cira_mean_closed_form_yr"] = H * bc / (rho0 * math.sqrt(MU * 1e9 * (RE + h0) * 1e3)) / YEAR_S
    res["rho_513_cira_mean"] = rho0
    for f in (70.0, 140.0, 200.0):
        alts, gm = msis_global_mean_table(f)
        lg = np.log(gm)
        fn = (lambda h, alts=alts, lg=lg: float(np.exp(np.interp(h, alts, lg))))
        res[f"msis_F{int(f)}_yr"] = decay_years(fn, h0, bc)
        res[f"msis_F{int(f)}_rho513"] = fn(h0)
    # decay rate at 513 km, CIRA mean
    a_m = (RE + h0) * 1e3
    res["dadt_km_per_yr_cira_mean"] = math.sqrt(MU * 1e9 * a_m) * rho0 / bc * YEAR_S / 1e3
    return res


# ---------------------------------------------------------------- H4
def h4_atomic_oxygen(inp: dict, trk) -> dict:
    import pymsis
    res = {}
    dates = np.array([np.datetime64(r[0].replace(tzinfo=None), "s") for r in trk])
    lons = np.array([r[2] for r in trk]); lats = np.array([r[1] for r in trk])
    alts = np.array([r[3] for r in trk]); vrel = np.array([r[6] for r in trk])  # km/s
    T = inp["active_phase_yr"] * YEAR_S
    for f in (70.0, 140.0, 200.0):
        out = pymsis.calculate(dates, lons, lats, alts,
                               f107s=np.full(len(dates), f), f107as=np.full(len(dates), f),
                               aps=np.full((len(dates), 7), 15.0), version=2.1)
        nO = out[..., pymsis.Variable.O].ravel()          # m^-3
        rho = out[..., pymsis.Variable.MASS_DENSITY].ravel()
        flux = nO * vrel * 1e3 / 1e4                         # atoms/(cm^2 s), ram
        fluence = flux.mean() * T
        res[f"F{int(f)}"] = {
            "nO_mean_m3": float(nO.mean()), "rho_mean": float(rho.mean()),
            "O_mass_fraction": float((nO * M_O / rho).mean()),
            "ram_flux_cm2_s": float(flux.mean()),
            "fluence_2yr_cm2": float(fluence),
            "kapton_erosion_um": float(EY_KAPTON * fluence * 1e4),
        }
    res["v_rel_mean_km_s"] = float(vrel.mean())
    # independent route: CIRA-72 mean density at 513 km, O mass fraction 0.9 [ASSUMPTION]
    nO2 = 0.9 * rho_cira(inp["alt_km"]) / M_O
    flux2 = nO2 * vrel.mean() * 1e3 / 1e4
    res["check_cira_route"] = {"nO_m3": nO2, "ram_flux_cm2_s": flux2,
                               "fluence_2yr_cm2": flux2 * T,
                               "kapton_erosion_um": EY_KAPTON * flux2 * T * 1e4}
    return res


# ---------------------------------------------------------------- H5
def h5_edac(inp: dict, seed: int = 1) -> dict:
    lam = inp["seu_rate_per_s"]                       # upsets/s, whole RAM
    bits = inp["ram_mb"] * 2 ** 20 * 8
    words = bits // 32                                # 32-bit data words, SEC-DED [ASSUMPTION]
    per_bit_day = lam * 86400 / bits
    res = {"upsets_per_day": lam * 86400, "data_bits": bits, "words": words,
           "per_bit_per_day": per_bit_day}
    rng = np.random.default_rng(seed)
    for label, Tint in (("1h", 3600.0), ("1d", 86400.0), ("30d", 30 * 86400.0),
                        ("2yr_no_scrub", inp["active_phase_yr"] * YEAR_S)):
        mu = lam * Tint
        exp_dbl = mu ** 2 / (2 * words)               # pairs landing in one word
        per_year = exp_dbl * YEAR_S / Tint if label != "2yr_no_scrub" else exp_dbl
        # Monte Carlo check (only where the expectation is resolvable)
        mc = None
        if exp_dbl > 1e-3:
            trials = 4000
            hits = 0
            for _ in range(trials):
                k = rng.poisson(mu)
                idx = rng.integers(0, words, size=k)
                hits += k - np.unique(idx).size
            mc = hits / trials
        res[label] = {"upsets_in_interval": mu, "expected_double_words": exp_dbl,
                      "per_year_or_total": per_year, "monte_carlo": mc}
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", type=Path)
    args = ap.parse_args()
    inp = read_inputs()
    trk = track(inp)
    out = {"run_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
           "inputs": {k: v for k, v in inp.items() if k not in ("tle1", "tle2")},
           "H1_orbit": h1_orbit(inp),
           "track_alt_km_min_max": [min(r[3] for r in trk), max(r[3] for r in trk)],
           "H2_field": h2_field(inp, trk),
           "H3_lifetime": h3_lifetime(inp),
           "H4_atomic_oxygen": h4_atomic_oxygen(inp, trk),
           "H5_edac": h5_edac(inp)}
    txt = json.dumps(out, indent=2, default=float)
    print(txt)
    if args.json:
        args.json.write_text(txt, encoding="utf-8")


if __name__ == "__main__":
    main()
