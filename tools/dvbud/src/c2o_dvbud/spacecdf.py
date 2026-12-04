"""Access to SpaceCDF's disposal model (``spacecdf_common.physics.disposal``, MIT).

TOOL_MAP §0 and the T9 spec: the tool does not re-implement SpaceCDF's Phase A disposal
model; it imports it so both give the same answer, and adds depth around it (eccentric
orbits, perigee and sail sizing, the configuration's own exponential method).

``spacecdf-common`` is MIT, so the in-process import respects the licence boundary
(TOOL_MAP principle 8). It is an optional dependency: when it is not installed, the module is
looked for in a C2O checkout at ``design/packages/spacecdf-common/src``. Functions that need it
raise :class:`SpaceCDFUnavailable` with that explanation.
"""
from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np


class SpaceCDFUnavailable(ImportError):
    pass


@lru_cache(maxsize=1)
def disposal_module():
    try:
        from spacecdf_common.physics import disposal  # type: ignore
        return disposal
    except ImportError:
        pass
    here = Path(__file__).resolve()
    for parent in here.parents:
        src = parent / "design" / "packages" / "spacecdf-common" / "src"
        if (src / "spacecdf_common" / "physics" / "disposal.py").is_file():
            if str(src) not in sys.path:
                sys.path.append(str(src))
            try:
                from spacecdf_common.physics import disposal  # type: ignore
                return disposal
            except ImportError as exc:  # pragma: no cover - broken checkout
                raise SpaceCDFUnavailable(f"spacecdf_common found at {src} but not importable: {exc}")
    raise SpaceCDFUnavailable(
        "SpaceCDF's disposal model is needed for NRLMSIS 2.1 density and solar-cycle scenarios: "
        "pip install -e design/packages/spacecdf-common (MIT), or use the exponential model")


def available() -> bool:
    try:
        disposal_module()
        return True
    except SpaceCDFUnavailable:
        return False


def _interp_extrap(xs: np.ndarray, ys: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Linear interpolation with linear extrapolation beyond both ends (as SpaceCDF's _interp1)."""
    i = np.clip(np.searchsorted(xs, x, side="right") - 1, 0, len(xs) - 2)
    x0, x1 = xs[i], xs[i + 1]
    return ys[..., i] + (x - x0) / (x1 - x0) * (ys[..., i + 1] - ys[..., i])


@lru_cache(maxsize=1)
def _tables():
    d = disposal_module()
    alts = np.array(d._ALTS, dtype=float)
    f107s = np.array([float(f) for f, _ in d._LOG_RHO])
    logrho = np.array([row for _, row in d._LOG_RHO], dtype=float)
    return alts, f107s, logrho


def density(alt_km, f107: float):
    """SpaceCDF's NRLMSIS 2.1 global-mean density, vectorised over altitude (km), kg/m^3.

    Reproduces ``disposal.density_kg_m3`` exactly (a test asserts it): log-density linear in
    altitude per F10.7 row (extrapolated beyond 150-720 km), then linear in F10.7 (clamped).
    """
    alts, f107s, logrho = _tables()
    h = np.atleast_1d(np.asarray(alt_km, dtype=float))
    f = min(max(float(f107), f107s[0]), f107s[-1])
    cols = _interp_extrap(alts, logrho, h)                  # (n_f107, n_h)
    j = int(np.clip(np.searchsorted(f107s, f, side="right") - 1, 0, len(f107s) - 2))
    w = (f - f107s[j]) / (f107s[j + 1] - f107s[j])
    out = 10.0 ** (cols[j] + w * (cols[j + 1] - cols[j]))
    return out if np.ndim(alt_km) else float(out[0])


def f107_at(year: float, scenario: str = "nominal") -> float:
    return float(disposal_module().f107_at(year, scenario))


def decay_lifetime_years(altitude_km: float, start_year: float, mass_kg: float, area_m2: float,
                         scenario: str = "nominal", cd: float | None = None,
                         stop_km: float = 150.0) -> float:
    d = disposal_module()
    return float(d.decay_lifetime_years(float(altitude_km), float(start_year), float(mass_kg),
                                        float(area_m2), scenario,
                                        d.CD_DEFAULT if cd is None else float(cd), float(stop_km)))


def constants() -> dict:
    d = disposal_module()
    return {"cd_default": d.CD_DEFAULT, "sail_effective_fraction": d.SAIL_EFFECTIVE_FRACTION,
            "bus_area_with_sail_m2": d.BUS_AREA_WITH_SAIL_M2, "re_m": d.RE_M, "mu": d.MU,
            "scenarios": dict(d.SOLAR_SCENARIOS), "ised_rules": dict(d.ISED_RULES)}
