"""Dose-depth curves (solid sphere, slab) and total ionising dose with a margin.

Two methods:

``csda`` (default; the books/D3 Chapter 6 method, pure Python)
    Protons (trapped and solar): straight-ahead CSDA transport with NIST PSTAR
    ranges in Al; dose in Si from the residual-energy stopping power; nuclear
    attenuation neglected. Electrons: straight-ahead CSDA with ESTAR ranges in
    Al. This ignores multiple scattering and so overstates electron
    penetration: the electron term is an upper bound (SHIELDOSE-2 gives
    0.6 of it at 2.5 mm for EOSAT-1, see VALIDATION.md). Bremsstrahlung:
    ESTAR radiation yield, half the radiated energy inward, mu_en/rho(Si) at
    0.3 MeV, no photon attenuation. Solid-sphere geometry: the fluence is
    omnidirectional and every direction sees the same path x.
    Semi-infinite slab: D_slab(x) = 1/2 int_0^1 D_sph(x/mu) dmu.

``shieldose2``
    SHIELDOSE-2 v2.10 (Seltzer 1994) through IRBEM, optional extra (LGPL,
    loaded at call time). Same spectra, same depths.

Doses are rad(Si); depths are g/cm2 inside (``*_mm`` helpers use Al at
2.70 g/cm3, EOSAT1_EXTENSIONS X-1).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from . import stopping
from .runits import RAD_PER_MEV_G, YEAR_S, g_cm2_al
from .solar import active_years, eosat1_L, solar_fluence
from .spectra import Spectrum, eosat1_trapped

DEPTHS_MM = (0.1, 0.2, 0.3, 0.5, 0.75, 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10, 12, 15, 20)
GRID_MM = tuple(np.logspace(np.log10(0.05), np.log10(200), 160))
COMPONENTS = ("p", "e", "s", "brem")
EOSAT1_T0_YEAR = 2026.64            # TLE epoch 2026-08-20 as used by books/D3


def environment(years: float = 3.0, confidence: float = 0.95, t0_year: float = EOSAT1_T0_YEAR,
                proton_model: str = "AP8MIN", electron_model: str = "AE8MAX",
                L_samples=None, storm: bool = False, cycle: int = 25,
                trapped_p: Spectrum | None = None, trapped_e: Spectrum | None = None) -> dict:
    """Mission radiation environment as integral spectra.

    Defaults give the EOSAT-1 baseline of books/D3 Ch. 6: AP-8 MIN, AE-8 MAX
    orbit averages for the TLE, ESP at ``confidence`` over the years of high
    activity inside [t0, t0 + years], times the orbit-average transmission.
    Other orbits: pass ``trapped_p``/``trapped_e`` flux spectra and ``L_samples``.
    """
    p_flux = trapped_p or eosat1_trapped(proton_model)
    e_flux = trapped_e or eosat1_trapped(electron_model)
    L = eosat1_L() if L_samples is None else L_samples
    ay = active_years(t0_year, t0_year + years, cycle)
    s = solar_fluence(ay, confidence, L, storm, label=f"ESP {confidence:.0%} transmitted")
    baseline = (trapped_p is None and trapped_e is None and L_samples is None and not storm
                and proton_model == "AP8MIN" and electron_model == "AE8MAX"
                and t0_year == EOSAT1_T0_YEAR and cycle == 25)
    return {"p": p_flux.fluence(years), "e": e_flux.fluence(years), "s": s,
            "p_flux": p_flux, "e_flux": e_flux, "years": years, "confidence": confidence,
            "active_years": ay, "t0_year": t0_year, "eosat1_baseline": baseline}


def eosat1_shieldose2(years: float, confidence: float) -> dict:
    """Shipped SHIELDOSE-2 table for the EOSAT-1 baseline environment:
    {geometry: {component: array over DEPTHS_MM}}; KeyError if the case is not shipped."""
    from . import data
    a = data.table("eosat1_shieldose2")
    m = (np.isclose(a[:, 0], years)) & (np.isclose(a[:, 1], confidence))
    if not m.any():
        raise KeyError(f"no shipped SHIELDOSE-2 case for {years:g} yr, {confidence:g}")
    out = {"depth_mm": None}
    for gi, geom in enumerate(("semi_infinite", "finite_slab", "sphere")):
        b = a[m & (a[:, 3] == gi)]
        out["depth_mm"] = b[:, 2]
        out[geom] = {k: b[:, 4 + j] for j, k in enumerate(("solar", "p", "e", "brem", "total"))}
    return out


def _component_doses(x_list, env: dict) -> dict[str, np.ndarray]:
    pAl, pSi = stopping.table("pstar", "Al"), stopping.table("pstar", "Si")
    eAl, eSi = stopping.table("estar", "Al"), stopping.table("estar", "Si")
    muen = stopping.mu_en_si(0.3)
    sp = {k: env[k].differential() for k in ("p", "e", "s")}
    out = {k: [] for k in COMPONENTS}
    for x in x_list:
        for key in ("p", "s"):
            Eg, dF, _ = sp[key]
            Er = pAl.residual(Eg, x)
            m = Er > 0
            out[key].append(np.trapezoid(dF[m] * pSi.stopping(Er[m]), Eg[m]) * RAD_PER_MEV_G)
        Eg, dF, _ = sp["e"]
        Er = eAl.residual(Eg, x)
        m = Er > 0
        out["e"].append(np.trapezoid(dF[m] * eSi.stopping(Er[m]), Eg[m]) * RAD_PER_MEV_G)
        Y = eAl.radiation_yield(Eg)
        Yr = np.where(m, eAl.radiation_yield(np.where(m, Er, 1.0)), 0.0)
        rad = Eg * Y - np.where(m, Er, 0.0) * Yr       # MeV radiated in the shield per electron
        psi = 0.5 * np.trapezoid(dF * rad, Eg)          # inward energy fluence, MeV/cm2
        out["brem"].append(psi * muen * RAD_PER_MEV_G)
    return {k: np.array(v) for k, v in out.items()}


def slab_from_sphere(xg, Dsph, x, n: int = 400) -> float:
    """Semi-infinite slab dose at depth x from the solid-sphere curve:
    D_slab(x) = 1/2 int_0^1 D_sph(x/mu) dmu (midpoint rule, n points)."""
    mu = (np.arange(n) + 0.5) / n
    path = x / mu
    Dp = np.exp(np.interp(np.log(path), np.log(xg), np.log(np.maximum(Dsph, 1e-30)),
                          right=np.log(max(Dsph[-1], 1e-30))))
    return float(0.5 * np.mean(Dp))


@dataclass
class DoseDepth:
    depths_mm: np.ndarray
    components: dict[str, np.ndarray]
    total: np.ndarray
    slab_semi: np.ndarray
    grid_mm: np.ndarray
    grid_total: np.ndarray
    method: str = "csda"
    meta: dict = field(default_factory=dict)

    @property
    def depths_g_cm2(self) -> np.ndarray:
        return g_cm2_al(self.depths_mm)

    def sphere(self, x_g_cm2):
        """Solid-sphere total dose (rad) at areal density x by log-log interpolation."""
        xg = g_cm2_al(self.grid_mm)
        return np.exp(np.interp(np.log(np.asarray(x_g_cm2, float)), np.log(xg),
                                np.log(np.maximum(self.grid_total, 1e-30))))

    def slab(self, x_g_cm2):
        """Semi-infinite slab dose (rad) at x, interpolated on the depth table."""
        return np.exp(np.interp(np.log(np.asarray(x_g_cm2, float)), np.log(self.depths_g_cm2),
                                np.log(self.slab_semi)))

    def at_mm(self, mm: float) -> dict:
        i = int(np.argmin(np.abs(self.depths_mm - mm)))
        if abs(self.depths_mm[i] - mm) > 1e-9:
            raise KeyError(f"{mm} mm is not one of the tabulated depths")
        d = {k: float(v[i]) for k, v in self.components.items()}
        d.update(total=float(self.total[i]), slab_semi=float(self.slab_semi[i]),
                 slab_two_sided=2 * float(self.slab_semi[i]))
        return d

    def to_dict(self) -> dict:
        return {"method": self.method, "depths_mm": self.depths_mm.tolist(),
                **{k: v.tolist() for k, v in self.components.items()},
                "total": self.total.tolist(), "slab_semi": self.slab_semi.tolist(),
                "slab_two_sided": (2 * self.slab_semi).tolist(), **self.meta}


def dose_depth(env: dict, depths_mm=DEPTHS_MM, method: str = "csda") -> DoseDepth:
    """Solid-sphere and semi-infinite-slab dose (rad Si) at ``depths_mm`` of Al."""
    mm = np.asarray(depths_mm, float)
    meta = {"years": env["years"], "confidence": env["confidence"],
            "active_years": env["active_years"]}
    if method == "csda":
        comp = _component_doses(g_cm2_al(mm), env)
        cg = _component_doses(g_cm2_al(np.array(GRID_MM)), env)
        Dg = sum(cg.values())
        slab = np.array([slab_from_sphere(g_cm2_al(np.array(GRID_MM)), Dg, x) for x in g_cm2_al(mm)])
        return DoseDepth(mm, comp, sum(comp.values()), slab, np.array(GRID_MM), Dg, "csda", meta)
    if method == "shieldose2":
        from .irbem import available, shieldose2
        if not available():
            if not env.get("eosat1_baseline"):
                raise RuntimeError("SHIELDOSE-2 needs the irbem extra for this environment "
                                   "(only the EOSAT-1 baseline is shipped)")
            t = eosat1_shieldose2(env["years"], env["confidence"])
            idx = [int(np.argmin(np.abs(t["depth_mm"] - x))) for x in mm]
            if any(abs(t["depth_mm"][i] - x) > 1e-9 for i, x in zip(idx, mm)):
                raise RuntimeError("shipped SHIELDOSE-2 table holds only DEPTHS_MM; install the irbem extra")
            sph = {k: v[idx] for k, v in t["sphere"].items()}
            comp = {"p": sph["p"], "e": sph["e"], "s": sph["solar"], "brem": sph["brem"]}
            meta["finite_slab"] = t["finite_slab"]["total"][idx].tolist()
            meta["source"] = "shipped table eosat1_shieldose2 (IRBEM not installed)"
            return DoseDepth(mm, comp, sph["total"], t["semi_infinite"]["total"][idx],
                             t["depth_mm"], t["sphere"]["total"], "shieldose2", meta)
        sol, tp, te = (env[k].differential() for k in ("s", "p_flux", "e_flux"))
        grid = np.array(GRID_MM)[::3]
        r = shieldose2(g_cm2_al(mm), solar=sol[:2], trapped_p=tp[:2], electrons=te[:2],
                       duration_s=env["years"] * YEAR_S)
        rg = shieldose2(g_cm2_al(grid[:71]), solar=sol[:2], trapped_p=tp[:2], electrons=te[:2],
                        duration_s=env["years"] * YEAR_S)
        sph = r["sphere"]
        comp = {"p": np.array(sph["p"]), "e": np.array(sph["e"]), "s": np.array(sph["solar"]),
                "brem": np.array(sph["brem"])}
        meta["finite_slab"] = r["finite_slab"]["total"]
        return DoseDepth(mm, comp, np.array(sph["total"]), np.array(r["semi_infinite"]["total"]),
                         grid[:71], np.array(rg["sphere"]["total"]), "shieldose2", meta)
    raise ValueError("method is 'csda' or 'shieldose2'")


def penetrating_check(env: dict, x_g_cm2: float) -> dict:
    """Second route for the proton term at one depth: penetrating fluence x mean
    residual stopping power (and the cruder N x S(50 MeV))."""
    Eg, dF, _ = env["p"].differential()
    pAl, pSi = stopping.table("pstar", "Al"), stopping.table("pstar", "Si")
    Er = pAl.residual(Eg, x_g_cm2)
    m = Er > 0
    N = float(np.trapezoid(dF[m], Eg[m]))
    S_mean = float(np.trapezoid(dF[m] * pSi.stopping(Er[m]), Eg[m]) / N)
    return {"N_penetrating_cm2": N, "S_mean_MeV_cm2_g": S_mean,
            "dose_rad": N * S_mean * RAD_PER_MEV_G,
            "rough_N_x_S50_rad": N * float(pSi.stopping(50.0)) * RAD_PER_MEV_G}


def rdm(rating_rad: float, dose: float) -> float:
    """Radiation design margin = part rating / mission dose (ECSS-E-ST-10-12C 5.2)."""
    return rating_rad / dose


def tid_check(dose: float, rating_rad: float | None = None, rdm_required: float = 2.0) -> dict:
    """TID at a stated depth with the ECSS margin: required rating = RDM x dose."""
    out = {"dose_rad": dose, "rdm_required": rdm_required, "rating_required_rad": rdm_required * dose}
    if rating_rad is not None:
        out["rating_rad"] = rating_rad
        out["rdm"] = rating_rad / dose
        out["passed"] = bool(rating_rad / dose >= rdm_required)
    return out
