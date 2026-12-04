#!/usr/bin/env python3
"""S5 Ch 5 -- EOSAT-1 projected area, ballistic coefficient and the drag-area finding.

A1  Ram-face area of the bus and total wing area from geometry.yaml.
A2  Projected area along the velocity over one orbit with the single-axis drive
    tracking the Sun (eps.yaml sada_axis y = orbit normal, sada_tracking true):
    the wing normal follows the Sun's projection on the body X-Z plane, so the
    angle phi between wing normal and zenith advances uniformly at the orbit
    rate and the projected wing area is A_w |sin(phi)|. Orbit mean by
    quadrature, checked against the closed form A_w * 2/pi.
A3  Ballistic coefficient and design-case drag make-up for: configured area,
    body face only (wings feathered edge-on), Sun tracking, and Sun tracking
    with the wings feathered edge-on through eclipse (eclipse fraction 0.355,
    O1 Ch 9, centred on orbit midnight).
A4  Options for the design-review finding: altitude after 2 years with no drag
    make-up (B geometry, design density held constant and NRLMSIS 2.1 with the
    nominal solar-cycle prediction); drag make-up over the 2-year active phase
    under the nominal prediction.

Run: python3 -I ch05_projected_area.py
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import yaml

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
REPO = HERE.parents[3]
CFG = REPO / "sim" / "configs" / "eosat1"
import ch05_lifetime as L  # noqa: E402
from spacecdf_common.physics import disposal as scd  # noqa: E402

M_WET, M_DRY, CD = 12.40, 12.0, 2.2
RHO_DESIGN = 6.45e-13
V = 7605.424262664998          # m/s, circular at R_E + 513 km (baseline H3)
YEAR = 365.25 * 86400
ECL_FRAC = 0.355               # O1 Ch 9: eclipse fraction on the epoch day


def geometry():
    geo = yaml.safe_load((CFG / "geometry.yaml").read_text(encoding="utf-8"))
    bx, by, bz = geo["bus"]["size_m"]
    a_body = by * bz
    a_w = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1] for w in geo["wings"])
    return a_body, a_w


def area_series(a_body, a_w, n=3600, feather_in_eclipse=False):
    phi = np.linspace(0, 2 * math.pi, n, endpoint=False)    # 0 = orbit noon (Sun at zenith)
    wing = a_w * np.abs(np.sin(phi))
    if feather_in_eclipse:
        half = math.pi * ECL_FRAC                            # eclipse half-angle about phi = pi
        ecl = np.abs(phi - math.pi) < half
        wing = np.where(ecl, 0.0, wing)
    return phi, a_body + wing


def dv_per_year(B, rho=RHO_DESIGN):
    return rho * V**2 / (2 * B) * YEAR


def main():
    a_body, a_w = geometry()
    print(f"A1 body ram face {a_body:.6f} m2, wings total {a_w:.6f} m2")
    phi, A = area_series(a_body, a_w)
    mean_q = A.mean()
    mean_cf = a_body + a_w * 2 / math.pi
    print(f"A2 orbit-mean area (quadrature) {mean_q:.6f} m2; closed form {mean_cf:.6f} m2; "
          f"max {A.max():.6f} min {A.min():.6f}")
    _, Af = area_series(a_body, a_w, feather_in_eclipse=True)
    cases = {
        "body face only, wings feathered": a_body,
        "Sun tracking, orbit mean": mean_cf,
        "Sun tracking, feathered in eclipse": Af.mean(),
    }
    for name, area in cases.items():
        B = M_WET / (CD * area)
        print(f"A3 {name:38s} A={area:.4f} m2  B={B:6.2f} kg/m2  dv={dv_per_year(B):6.2f} m/s/yr "
              f"(2 yr {2*dv_per_year(B):6.2f})")
    print(f"A3 configured B 77.9 kg/m2 (A = 12.0/(2.2*77.9) = {M_DRY/(CD*77.9):.4f} m2) -> dv "
          f"{dv_per_year(77.9):.3f} m/s/yr (2 yr {2*dv_per_year(77.9):.2f})")
    print(f"A3 feathering in eclipse saves {(1 - (Af.mean()-a_body)/(mean_cf-a_body))*100:.1f} % of the wing drag")

    # A4 options
    B_geo = M_WET / (CD * mean_cf)
    t0 = 2026 + 231.5 / 365.25
    const = lambda h, t: RHO_DESIGN * L.rho_exp(h) / L.rho_exp(513.0)   # noqa: E731  design-scaled exponential
    nom = lambda h, t: scd.density_kg_m3(h, scd.f107_at(t, "nominal"))  # noqa: E731
    for label, fn in (("design-scaled exponential", const), ("NRLMSIS 2.1 nominal cycle", nom)):
        t, hist = L.life_circular(513.0, B_geo, fn, t0=t0, return_history=True)
        hist = np.array(hist)
        h2 = np.interp(2.0, hist[:, 0], hist[:, 1]) if hist[-1, 0] > 2.0 else float("nan")
        h3 = np.interp(3.0, hist[:, 0], hist[:, 1]) if hist[-1, 0] > 3.0 else float("nan")
        print(f"A4 no make-up, B={B_geo:.2f}, {label}: altitude at 2 yr {h2:.1f} km, at 3 yr {h3:.1f} km, "
              f"re-entry after {t:.2f} yr")
    # make-up dv under nominal cycle holding 513 km for 2 years (density at 513 each day)
    ts = t0 + np.arange(0, 730) / 365.25
    rho = np.array([scd.density_kg_m3(513.0, scd.f107_at(t, "nominal")) for t in ts])
    dv_nom = np.sum(rho * V**2 / (2 * B_geo)) * 86400
    dv_nom_cfg = np.sum(rho * V**2 / (2 * 77.9)) * 86400
    print(f"A4 hold 513 km for 2 yr, nominal cycle (mean F10.7 "
          f"{np.mean([scd.f107_at(t,'nominal') for t in ts]):.1f}): dv {dv_nom:.2f} m/s with B_geo, "
          f"{dv_nom_cfg:.2f} m/s with B=77.9")
    # natural decay from 513 km if altitude is held to the end of the 2-year phase
    t2 = t0 + 2.0
    for sc in ("strong", "nominal", "weak"):
        fn = lambda h, t, sc=sc: scd.density_kg_m3(h, scd.f107_at(t, sc))  # noqa: E731
        print(f"A4 residual natural lifetime from 513 km starting {t2:.2f}, B_geo, {sc} cycle 26: "
              f"{L.life_circular(513.0, B_geo, fn, t0=t2):.2f} yr; with B=77.9: "
              f"{L.life_circular(513.0, 77.9, fn, t0=t2):.2f} yr")
    # disposal dv from a decayed circular altitude to a 390 km perigee (vis-viva)
    mu = L.MU
    for h in (513.0, 480.0, 450.0):
        r1 = L.RE + h * 1e3
        rp = L.RE + 390e3
        dv = math.sqrt(mu / r1) - math.sqrt(mu * (2 / r1 - 2 / (r1 + rp)))
        print(f"A4 disposal dv from {h:.0f} km circular to 390 km perigee: {dv:.2f} m/s")


if __name__ == "__main__":
    main()
