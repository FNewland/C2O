"""Wire physics and current derating.

* AWG geometry: d_n = 0.127 mm x 92^((36 - n)/39); copper resistance per metre at a
  temperature, R' = rho20 (1 + alpha20 (T - 20 C)) / A (NIST Handbook 100).
* Conductor mass per metre from the copper density (NIST HB100 Table 12 route).
* Derated current of a wire in vacuum and in a bundle, by two standards:
  - ``msfc``: MSFC-STD-3012A Appendix A table, bundle rule (29 - N)/28, rating factors;
  - ``ecss``: ECSS-Q-ST-30-11C Rev.2 clause 6.32.4b radiative balance, Table 6-41 bundle
    factor K and Table 6-42 partial-loading factor L.

All functions take and return SI (m, ohm, K, A, kg/m). Every derated value comes with the
clause it rests on so outputs can cite it.
"""
from __future__ import annotations

import bisect
import math
from dataclasses import dataclass

from . import data

_D = data.load("derating.yaml")
_CU = _D["copper"]
RHO20 = float(_CU["rho20_ohm_m"]["value"])
ALPHA20 = float(_CU["alpha20_per_K"]["value"])
DENSITY_CU = float(_CU["density_kg_m3"]["value"])
T20 = 293.15


# ------------------------------------------------------------------ geometry and resistance
MIL = 25.4e-6


def awg_diameter_m(n: int, rounded: bool = True) -> float:
    """Solid-conductor diameter of AWG ``n`` (m).

    ``rounded=True``: ASTM B258 commercial diameter, the formula value rounded to the nearest
    0.1 mil for gauges 0000 to 44 (NIST HB100 §3, Table 1); every NIST table rests on it.
    ``rounded=False``: the unrounded law, as books/S3, D4 and V1 compute it (up to 0.8 % lower
    resistance at AWG 26)."""
    d = 0.127e-3 * 92.0 ** ((36 - n) / 39.0)
    if rounded and n <= 44:
        d = round(d / MIL, 1) * MIL
    return d


def awg_area_m2(n: int, rounded: bool = True) -> float:
    d = awg_diameter_m(n, rounded)
    return math.pi * d * d / 4.0


def resistance_per_m(n: int, temp_K: float = T20, rho20: float = RHO20,
                     alpha: float = ALPHA20, rounded: bool = True) -> float:
    """Copper resistance per metre of AWG ``n`` at ``temp_K`` (ohm/m)."""
    return rho20 * (1.0 + alpha * (temp_K - T20)) / awg_area_m2(n, rounded)


def conductor_mass_per_m(n: int, stranding: float = 1.0, rounded: bool = True) -> float:
    """Copper mass per metre (kg/m); ``stranding`` > 1 for a stranded conductor."""
    return DENSITY_CU * awg_area_m2(n, rounded) * stranding


def insulation_mass_per_m(n: int, od_m: float, density: float) -> float:
    """Insulation annulus between the conductor and outer diameter ``od_m`` (kg/m)."""
    d = awg_diameter_m(n, True)
    return max(0.0, math.pi / 4.0 * (od_m ** 2 - d ** 2)) * density


# ------------------------------------------------------------------ ECSS single-wire formula
def ecss_single_wire_A(r20_ohm_m: float, od_m: float, t_wire_K: float, t_env_K: float,
                       emissivity: float | None = None, ct: float | None = None,
                       tref_K: float | None = None) -> float:
    """ECSS-Q-ST-30-11C Rev.2 6.32.4b: current at which a single wire in vacuum, cooled by
    radiation only, reaches ``t_wire_K`` in a black-body environment at ``t_env_K``.

    I^2 R_Tref (1 + Ct (Tw - Tref)) = eps sigma pi D (Tw^4 - Tenv^4)
    """
    ann = _D["ecss_q_st_30_11c_rev2"]["annex_c"]
    sigma = float(_D["ecss_q_st_30_11c_rev2"]["single_wire_formula"]["sigma"])
    eps = float(ann["emissivity"] if emissivity is None else emissivity)
    ct = float(ann["ct_copper"] if ct is None else ct)
    tref = float(ann["tref_K"] if tref_K is None else tref_K)
    q = eps * sigma * math.pi * od_m * (t_wire_K ** 4 - t_env_K ** 4)
    r = r20_ohm_m * (1.0 + ct * (t_wire_K - tref))
    if q <= 0:
        return 0.0
    return math.sqrt(q / r)


def ecss_annex_c_current(awg: int, t_env_K: float, t_wire_K: float,
                         metal: str = "copper") -> float:
    """Single-wire current with the Annex C parameters (Table C-1 / C-2)."""
    ann = _D["ecss_q_st_30_11c_rev2"]["annex_c"]
    table = ann[metal]
    if awg not in table:
        raise KeyError(f"AWG {awg} not in ECSS-Q-ST-30-11C Annex C Table C-{1 if metal == 'copper' else 2}")
    r_mohm, d_mm = table[awg]
    ct = ann["ct_copper"] if metal == "copper" else ann["ct_aluminium"]
    return ecss_single_wire_A(r_mohm * 1e-3, d_mm * 1e-3, t_wire_K, t_env_K, ct=ct)


# ------------------------------------------------------------------ bundle factors
def msfc_bundle_factor(n: int) -> float:
    b = _D["msfc_std_3012a"]["bundle"]
    if n < 1:
        raise ValueError("bundle count N must be >= 1")
    if n < int(b["n_limit"]):
        return (29.0 - n) / 28.0
    return float(b["floor"])


def ecss_bundle_k(n: int) -> float:
    """Table 6-41; between listed counts the next larger count is used (conservative)."""
    t = _D["ecss_q_st_30_11c_rev2"]["bundle_k"]
    counts, ks = t["counts"], t["k"]
    if n < 1:
        raise ValueError("bundle count N must be >= 1")
    i = bisect.bisect_left(counts, n)
    if i >= len(counts):
        return float(ks[-1])
    return float(ks[i])


def ecss_partial_l(fraction_loaded: float) -> float:
    """Table 6-42: 1.2 below 25 % of wires loaded, 1.1 from 25 to 50 %, 1.0 above 50 %."""
    t = _D["ecss_q_st_30_11c_rev2"]["bundle_l"]
    e1, e2 = t["fraction_edges"]
    if fraction_loaded < e1:
        return float(t["l"][0])
    if fraction_loaded <= e2:
        return float(t["l"][1])
    return float(t["l"][2])


# ------------------------------------------------------------------ derated current
@dataclass
class Derated:
    awg: int
    standard: str
    single_A: float
    bundle_factor: float
    rating_factor: float
    current_A: float
    n_bundle: int
    clause: str
    status: str = "V"

    def as_dict(self) -> dict:
        return {"awg": self.awg, "standard": self.standard, "single_A": self.single_A,
                "bundle_factor": self.bundle_factor, "rating_factor": self.rating_factor,
                "derated_A": self.current_A, "n_bundle": self.n_bundle, "clause": self.clause,
                "status": self.status}


def derated_current(awg: int, n_bundle: int = 1, standard: str = "msfc",
                    wire_rating_C: float = 200.0, t_env_K: float | None = None,
                    fraction_loaded: float = 1.0) -> Derated:
    """Derated current of one conductor of AWG ``awg`` in a bundle of ``n_bundle`` wires.

    ``msfc``: table value for 200 C wire x rating factor (150 C: 0.65; 135 C: 0.45) x bundle
    factor. ``ecss``: 6.32.4b with the Annex C parameters, wire surface 50 K below the
    rating, environment ``t_env_K`` (default 70 C, as Annex C), x K (Table 6-41) x L.
    """
    if standard == "msfc":
        m = _D["msfc_std_3012a"]
        table = m["single_wire_vacuum_A"]["values"]
        if awg not in table:
            raise KeyError(f"AWG {awg} has no MSFC-STD-3012A vacuum rating (table covers 26 to 2)")
        rf_tab = {float(k): float(v) for k, v in m["rating_factor_vacuum"]["values"].items()}
        if float(wire_rating_C) not in rf_tab:
            raise ValueError(f"MSFC-STD-3012A gives factors for {sorted(rf_tab)} C wire only "
                             "(105 C wire is not used in vacuum)")
        rf = rf_tab[float(wire_rating_C)]
        bf = msfc_bundle_factor(n_bundle)
        single = float(table[awg])
        return Derated(awg, "msfc", single, bf, rf, single * rf * bf, n_bundle,
                       "MSFC-STD-3012A App. A Wire and Cable (p. 127-128)")
    if standard == "ecss":
        e = _D["ecss_q_st_30_11c_rev2"]
        t_wire = wire_rating_C + 273.15 - float(e["wire"]["surface_margin_K"])
        t_env = (70.0 + 273.15) if t_env_K is None else t_env_K
        single = ecss_annex_c_current(awg, t_env, t_wire)
        k = ecss_bundle_k(n_bundle)
        lf = ecss_partial_l(fraction_loaded) if n_bundle > 1 else 1.0
        return Derated(awg, "ecss", single, k * lf, 1.0, single * k * lf, n_bundle,
                       "ECSS-Q-ST-30-11C Rev.2 6.32.4b, Annex C, Tables 6-41/6-42")
    raise ValueError("standard must be 'msfc' or 'ecss'")


# ------------------------------------------------------------------ voltage rules
def wire_voltage_ok(v_app: float, v_rating: float, standard: str = "msfc",
                    dwv: float | None = None) -> tuple[bool, str]:
    """ECSS 6.32.4a: application voltage <= 50 % of the wire rating.
    MSFC App. A: DWV rating >= 2 x the highest application voltage."""
    if standard == "ecss":
        lim = float(_D["ecss_q_st_30_11c_rev2"]["wire"]["voltage_factor"]) * v_rating
        return v_app <= lim, f"{v_app:.1f} V <= {lim:.0f} V (50 % of {v_rating:.0f} V)"
    need = float(_D["msfc_std_3012a"]["dwv_factor"]["value"]) * v_app
    got = v_rating if dwv is None else dwv
    return got >= need, f"wire DWV {got:.0f} V >= {need:.1f} V (2 x {v_app:.1f} V)"
