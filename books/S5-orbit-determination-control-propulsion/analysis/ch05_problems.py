#!/usr/bin/env python3
"""S5 Ch 5 -- numerical answers to the chapter problems (P5.1-P5.8)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parent))
import ch05_lifetime as L  # noqa: E402
from spacecdf_common.physics import disposal as scd  # noqa: E402

MU, RE = L.MU, L.RE


def main():
    # P5.1 3U at 450 km, m 4.0 kg, A 0.03 m^2, C_D 2.2; scale-height estimate and numerical (exp mean)
    B = 4.0 / (2.2 * 0.03)
    t_sh = L.life_scale_height(450.0, B)
    t_num = L.life_circular(450.0, B, lambda h, t: L.rho_exp(h))
    print(f"P5.1 B = {B:.1f} kg/m2; scale-height estimate {t_sh:.2f} yr; numerical {t_num:.2f} yr")
    # P5.2 EOSAT-1 with B doubled
    t2 = L.life_circular(513.0, 2 * 77.9, lambda h, t: L.rho_exp(h))
    print(f"P5.2 B = 155.8: lifetime (exp mean) {t2:.2f} yr vs 4.95 yr; ratio {t2/4.95084:.3f}")
    # P5.3 storm Ap 100 for 2 days at F10.7 140 (density x1.51, ch05_density D4)
    a = RE + 513e3
    rho = 5.2970e-13
    adot = rho * math.sqrt(MU * a) / 77.9
    da_extra = 0.51 * adot * 2 * 86400
    n = math.sqrt(MU / a**3)
    s = 0.75 * n * 0.51 * adot * (2 * 86400) ** 2
    print(f"P5.3 quiet decay {adot*86400:.2f} m/day; storm extra da over 2 days {da_extra:.1f} m; along-track "
          f"shift at end of storm {s:.0f} m")
    # P5.4 30 % density error, 12 h, design density, B 77.9
    adot_d = 6.45e-13 * math.sqrt(MU * a) / 77.9
    for t_h in (12, 24):
        print(f"P5.4 30 % density error: along-track after {t_h} h = {0.75*n*0.3*adot_d*(t_h*3600)**2:.0f} m")
    # P5.5 C_D 2.0 and 2.6 (area fixed at 0.07 m^2 with dry mass, B scales 2.2/C_D)
    for cd in (2.0, 2.6):
        t = L.life_circular(513.0, 77.9 * 2.2 / cd, lambda h, tt: L.rho_exp(h))
        print(f"P5.5 C_D {cd}: B {77.9*2.2/cd:.1f} kg/m2, lifetime {t:.2f} yr")
    # P5.6 differential drag: face-on wings vs feathered, design density
    A_on, A_off = 0.082716 + 0.285912, 0.082716
    B_on, B_off = 12.40 / (2.2 * A_on), 12.40 / (2.2 * A_off)
    d_adot = 6.45e-13 * math.sqrt(MU * a) * (1 / B_on - 1 / B_off)
    s_target = math.pi * a
    t = math.sqrt(s_target / (0.75 * n * abs(d_adot)))
    print(f"P5.6 B face-on {B_on:.2f}, feathered {B_off:.2f}; differential decay {abs(d_adot)*86400:.1f} m/day; "
          f"time to 180 deg separation {t/86400:.1f} days (altitude loss of the face-on one "
          f"{abs(6.45e-13*math.sqrt(MU*a)/B_on)*t/1e3:.1f} km)")
    # P5.7 feathered vs tracking, NRLMSIS nominal cycle
    t0 = 2026 + 231.5 / 365.25
    nom = lambda h, tt: scd.density_kg_m3(h, scd.f107_at(tt, "nominal"))  # noqa: E731
    for lab, B in (("feathered", 12.40 / (2.2 * A_off)), ("tracking", 21.29)):
        print(f"P5.7 {lab}: B {B:.1f}, lifetime from 513 km {L.life_circular(513.0, B, nom, t0=t0):.2f} yr")
    # P5.8 sustained F10.7 70 versus 140
    r70, r140 = 7.9741e-14, 5.2970e-13
    # derived numbers quoted in the chapter text
    print(f"T  P5.4 age for 500 m with a 30 % error: {12*math.sqrt(500/(0.75*n*0.3*adot_d*(12*3600)**2)):.1f} h")
    print(f"T  P5.5 spread: {(5.45/4.95084-1)*100:+.1f} % / {(4.19/4.95084-1)*100:+.1f} % (from rounded lifetimes)")
    print(f"T  body face / configured area: {0.082716/(12.0/(2.2*77.9)):.3f}; B ratio 77.9/21.29 = {77.9/21.29:.2f}")
    print(f"T  scale-height / integration (mean): {5.28939/4.95084:.3f}; eccentric circular limit / circular: "
          f"{4.95521/4.95084:.4f}")
    print(f"T  20 % density error / X3 1 km: {536.3/1000*100:.0f} %; geometric: {1962.2/1000:.2f} x")
    print(f"T  storm shift as time at 7605 m/s: {5470/7605.4:.2f} s (B 77.9), {20015/7605.4:.2f} s (B 21.3)")
    print(f"T  pymsis F200/F70 ratio at 300 km {3.541e-11/8.123e-12:.1f}, at 600 km {4.361e-13/1.954e-14:.1f}")
    print(f"P5.8 density ratio at 513 km F140/F70 = {r140/r70:.2f}; lifetimes 29.23 vs 5.45 yr (ch05_lifetime L3)")


if __name__ == "__main__":
    main()
