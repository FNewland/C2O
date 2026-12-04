#!/usr/bin/env python3
"""L1 Chapter 10 -- re-entry casualty screening, expected third-party loss and a
maximum-probable-loss (MPL) style bound for EOSAT-1, compared with regime insurance figures.

Run:  python3 books/L1-space-law-licensing-export/analysis/ch10_insurance_mpl.py
Writes analysis/ch10_insurance_mpl.json and prints a report.

Method
  1. Casualty expectation E_c of EOSAT-1's uncontrolled re-entry from SpaceCDF's
     reentry_casualty() (design/packages/spacecdf-common/.../physics/debris.py): survival
     rules by material, 15 J impact-energy threshold, debris casualty area
     DCA = sum (0.6 + sqrt(A_i))^2 (0.36 m^2 human area), population density by
     inclination band. Component list: Chapter 12's screening list (ch12_debris.json D8;
     masses partly assumed there, pending L2's E-6 analysis).
  2. Independent check: recompute each fragment's casualty area and E_c by hand from the
     fragment table (second implementation, not calling SpaceCDF).
  3. Expected third-party loss  E[L] = E_c * V  with V an assumed loss per casualty.
  4. MPL-style bound after 14 CFR 440.3: count the largest number of casualties n whose
     probability P(N >= n) is at least 1e-7, with N ~ Poisson(E_c) (fragments independent);
     second method: exact Poisson-binomial over fragments.
  5. Ratio of the UK EUR 60 m baseline (UK-CAA-INS) to E[L] and to the MPL-style bound.

Inputs labelled C (calculated), A (assumed), R (read from a config or source).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "design" / "packages" / "spacecdf-common" / "src"))
from spacecdf_common.physics.debris import reentry_casualty  # noqa: E402

INCLINATION_DEG = 97.39          # R: mission.yaml / orbit.yaml
# Screening component list: the one Chapter 12 uses (ch12_debris.py block D8, an assumption
# pending L2's E-6 analysis), read from ch12_debris.json so that both chapters quote one E_c.
COMPONENTS = json.loads((HERE / "ch12_debris.json").read_text())["D8"]["components"]
V_EUR = 10.0e6                   # A: loss per casualty, illustrative round value (not sourced)
UK_BASELINE_EUR = 60.0e6         # R: UK-CAA-INS, OSA standard orbital mission
MPL_THRESHOLD = 1.0e-7           # R: 14 CFR 440.3, third-party losses
CASUALTY_LIMIT = 1.0e-4          # R: NASA-STD-8719.14 / TC-LAUNCH-REQ collective risk


def poisson_tail(lam: float, n: int) -> float:
    """P(N >= n) for N ~ Poisson(lam)."""
    if n <= 0:
        return 1.0
    s = sum(math.exp(-lam) * lam**k / math.factorial(k) for k in range(n))
    return max(0.0, 1.0 - s) if lam > 1e-3 else _poisson_tail_series(lam, n)


def _poisson_tail_series(lam: float, n: int) -> float:
    # for small lam, 1 - sum loses precision: sum the tail directly
    return sum(math.exp(-lam) * lam**k / math.factorial(k) for k in range(n, n + 30))


def poisson_binomial_tail(ps: list[float], n: int) -> float:
    """Exact P(at least n successes) for independent Bernoulli(p_i)."""
    dist = [1.0]
    for p in ps:
        new = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            new[k] += v * (1 - p)
            new[k + 1] += v * p
        dist = new
    return sum(dist[n:])


def mpl_count(tail, threshold: float) -> int:
    n = 0
    while tail(n + 1) >= threshold:
        n += 1
    return n


def main() -> dict:
    r = reentry_casualty(COMPONENTS, INCLINATION_DEG)
    ec = r["casualty_expectation"]
    dens = r["population_density_km2"]

    # independent check: recompute DCA and E_c from the fragment geometry
    dca_check = 0.0
    frag_ps = []
    for f in r["fragments"]:
        if not f["counted"]:
            continue
        a_one = (0.6 + math.sqrt(f["piece_area_m2"])) ** 2
        dca_check += f["pieces"] * a_one
        frag_ps += [a_one * dens * 1e-6] * f["pieces"]
    ec_check = dca_check * dens * 1e-6

    el = ec * V_EUR
    el_limit = CASUALTY_LIMIT * V_EUR
    el_1e5 = 1.0e-5 * V_EUR
    p1 = poisson_tail(ec, 1)
    p2 = poisson_tail(ec, 2)
    p1_exact = poisson_binomial_tail(frag_ps, 1)
    p2_exact = poisson_binomial_tail(frag_ps, 2)
    n_mpl = mpl_count(lambda n: poisson_tail(ec, n), MPL_THRESHOLD)
    n_mpl_exact = mpl_count(lambda n: poisson_binomial_tail(frag_ps, n), MPL_THRESHOLD)
    # E_c at which a second casualty would enter the MPL (P(N>=2) ~ E_c^2/2 = 1e-7)
    ec_two = math.sqrt(2 * MPL_THRESHOLD)
    ec_three = (6 * MPL_THRESHOLD) ** (1 / 3)
    mpl_eur = n_mpl * V_EUR

    out = {
        "inputs": {"inclination_deg": INCLINATION_DEG, "components": COMPONENTS,
                   "V_eur_assumed": V_EUR, "uk_baseline_eur": UK_BASELINE_EUR,
                   "mpl_threshold": MPL_THRESHOLD, "casualty_limit": CASUALTY_LIMIT},
        "spacecdf": {k: r[k] for k in ("surviving_mass_kg", "dca_m2", "population_density_km2",
                                       "casualty_expectation", "one_in", "compliant")},
        "fragments": r["fragments"],
        "check": {"dca_m2": round(dca_check, 3), "ec": float(f"{ec_check:.3e}"),
                  "single_fragment_minimum_area_m2": 0.36,
                  "counted_pieces": len(frag_ps), "human_area_floor_m2": round(0.36 * len(frag_ps), 2),
                  "dca_exceeds_floor": dca_check > 0.36 * len(frag_ps)},
        "margin_factor_vs_1e-4": round(CASUALTY_LIMIT / ec, 2),
        "expected_loss_eur": round(el),
        "expected_loss_at_1e-4_eur": round(el_limit),
        "expected_loss_at_1e-5_eur": round(el_1e5),
        "p_at_least_1_poisson": float(f"{p1:.3e}"),
        "p_at_least_2_poisson": float(f"{p2:.3e}"),
        "p_at_least_1_exact": float(f"{p1_exact:.3e}"),
        "p_at_least_2_exact": float(f"{p2_exact:.3e}"),
        "mpl_casualties_poisson": n_mpl,
        "mpl_casualties_exact": n_mpl_exact,
        "ec_at_which_two_casualties_enter_mpl": float(f"{ec_two:.3e}"),
        "ec_at_which_three_casualties_enter_mpl": float(f"{ec_three:.3e}"),
        "mpl_bound_eur": mpl_eur,
        "factor_uk_over_EL_at_1e-4": round(UK_BASELINE_EUR / el_limit),
        "factor_uk_over_EL_at_1e-5": round(UK_BASELINE_EUR / el_1e5),
        "poisson_over_exact_p2": round(p2 / p2_exact, 2),
        "lens_fragment": {"area_m2": 0.001478, "casualty_area_m2": round((0.6 + math.sqrt(0.001478)) ** 2, 4),
                          "ec_contribution": float(f"{(0.6 + math.sqrt(0.001478)) ** 2 * dens * 1e-6:.3e}")},
        "ratio_uk_to_expected_loss": round(UK_BASELINE_EUR / el),
        "ratio_uk_to_mpl_bound": round(UK_BASELINE_EUR / mpl_eur, 1) if mpl_eur else None,
    }
    return out


if __name__ == "__main__":
    o = main()
    (HERE / "ch10_insurance_mpl.json").write_text(json.dumps(o, indent=1))
    s = o["spacecdf"]
    print(f"Surviving mass {s['surviving_mass_kg']} kg; DCA {s['dca_m2']} m2 (check {o['check']['dca_m2']})")
    print(f"E_c = {s['casualty_expectation']:.3e} (1 in {s['one_in']}); check {o['check']['ec']:.3e}; "
          f"margin factor vs 1e-4 = {o['margin_factor_vs_1e-4']}")
    print(f"E[L] = EUR {o['expected_loss_eur']:,}; at 1e-4: {o['expected_loss_at_1e-4_eur']:,}; "
          f"at 1e-5: {o['expected_loss_at_1e-5_eur']:,}")
    print(f"P(N>=1) {o['p_at_least_1_poisson']:.3e} (exact {o['p_at_least_1_exact']:.3e}); "
          f"P(N>=2) {o['p_at_least_2_poisson']:.3e} (exact {o['p_at_least_2_exact']:.3e})")
    print(f"MPL casualties {o['mpl_casualties_poisson']} (exact {o['mpl_casualties_exact']}); "
          f"E_c for two: {o['ec_at_which_two_casualties_enter_mpl']:.3e}")
    print(f"MPL bound EUR {o['mpl_bound_eur']:,.0f}; UK/E[L] = {o['ratio_uk_to_expected_loss']:,}; "
          f"UK/MPL = {o['ratio_uk_to_mpl_bound']}")
