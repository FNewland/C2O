"""Random vibration test levels from a maximum predicted environment.

Method (TOOL_MAP T5; GEVS Table 2.2-2; ECSS-E-ST-10-03C Table 6-6):

1. The launch provider's maximum predicted environment (MPE, also called the
   maximum expected flight level, MEFL; SpaceX quotes P95/50) is the limit level.
2. Each model takes its margin in dB from the standard file:
   test ASD = MPE x 10^(margin/10), so g_rms scales by 10^(margin/20).
3. Where the standard (or the project) asks for it, the level is enveloped with
   a workmanship minimum (GEVS Table 2.4-4) so that a benign launch environment
   still screens workmanship. The envelope is exact (see :mod:`curve`).
4. Duration per axis comes from the same row.

Also: test tolerance bands, run-up levels, time-level equivalence and the
P95/50 statistic used to derive an MPE from a small set of flight data.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np

from .curve import crossings, envelope
from .psd import PSD, as_psd, psd_from_spec
from .standards import MODELS, Rule, Standard, load_standard


@dataclass
class RandomLevel:
    model: str
    psd: PSD
    grms: float
    duration_s: float
    margin_db: float
    workmanship_floor: bool
    workmanship_bands_hz: list[tuple[float, float]] = field(default_factory=list)
    rules: list[Rule] = field(default_factory=list)

    @property
    def confirmed(self) -> bool:
        return all(r.confirmed for r in self.rules)

    def to_dict(self) -> dict:
        return {"model": self.model, "grms": self.grms, "duration_s": self.duration_s,
                "margin_db": self.margin_db, "workmanship_floor": self.workmanship_floor,
                "workmanship_governs_hz": [list(b) for b in self.workmanship_bands_hz],
                "breakpoints": [[f, p] for f, p in self.psd.points()],
                "sources": [r.cite() for r in self.rules], "confirmed": self.confirmed}


def workmanship(standard: str | Standard = "gevs") -> PSD:
    """The standard's workmanship minimum spectrum (GEVS Table 2.4-4)."""
    std = load_standard(standard)
    sec = std.section("random", "workmanship")
    r = std.rule("random", "workmanship")
    return psd_from_spec(sec["spectrum"], name="workmanship", source=r.cite())


def generalized(model: str, standard: str | Standard = "gevs", mass_kg: float | None = None) -> PSD:
    """GEVS generalized component spectrum (Table 2.4-3) for ``qualification``
    (also protoflight) or ``acceptance``. Refuses masses above the table's limit:
    the mass attenuation rule is not implemented (to confirm)."""
    std = load_standard(standard)
    lim = std.section("random", "generalized")["mass_limit_kg"]
    if mass_kg is not None and mass_kg > lim:
        raise NotImplementedError(
            f"mass {mass_kg} kg above {lim} kg: GEVS mass attenuation is not implemented "
            "(rule to confirm against §2.4.2.5)")
    key = "acceptance" if model == "acceptance" else "qualification"
    sec = std.section("random", "generalized", key)
    return psd_from_spec(sec["spectrum"], name=f"generalized {key}",
                         source=std.rule("random", "generalized", key).cite())


def workmanship_bands(level: PSD, wm: PSD) -> list[tuple[float, float]]:
    """Frequency bands where ``wm`` exceeds ``level`` (exact crossings)."""
    xs = crossings(level, wm)
    edges = [max(level.f_min, wm.f_min)] + xs + [min(level.f_max, wm.f_max)]
    out = []
    for a, b in zip(edges[:-1], edges[1:]):
        m = math.sqrt(a * b)
        if wm.value_at(m) > level.value_at(m):
            out.append((a, b))
    return out


def margin_factor(margin_db: float, three_db_as_two: bool = True) -> float:
    """ASD factor for a margin in dB.

    ``three_db_as_two=True`` (default) reads every 3 dB as a factor of 2 on the
    ASD (sqrt 2 on g_rms): 2^(dB/3). That is how GEVS writes its own tables
    (Table 2.4-3: qualification 0.16 g2/Hz = 2 x acceptance 0.08 g2/Hz) and how
    books/V1 and S1 compute "MPE + 3 dB". ``False`` gives 10^(dB/10)
    (3 dB -> 1.995), 0.05 % lower in g_rms.
    """
    return 2.0 ** (margin_db / 3.0) if three_db_as_two else 10.0 ** (margin_db / 10.0)


def random_level(mpe, model: str = "protoflight", standard: str | Standard = "gevs",
                 workmanship_floor: bool | None = None, floor: PSD | str | None = None,
                 margin_db: float | None = None, duration_s: float | None = None,
                 three_db_as_two: bool = True) -> RandomLevel:
    """Test level for one model.

    ``mpe``: limit level (PSD, break-point list or spec mapping).
    ``workmanship_floor``: envelope with the workmanship spectrum; ``None`` uses
    the standard's ``applies_to`` row (only rows with status V are applied by
    default). ``floor``: the floor spectrum or the id of the standard that
    defines it (default ``gevs``). ``margin_db`` / ``duration_s`` override the
    standard (state the reason in the case file).
    """
    if model not in MODELS:
        raise ValueError(f"model must be one of {MODELS}")
    std = load_standard(standard)
    p = as_psd(mpe)
    rules: list[Rule] = []
    if margin_db is None or duration_s is None:
        r = std.model_rule("random", model)
        rules.append(r)
        margin_db = r.value["margin_db"] if margin_db is None else margin_db
        duration_s = r.value["duration_s"] if duration_s is None else duration_s
    level = p.scaled(margin_factor(margin_db, three_db_as_two), name=f"{model} (MPE {margin_db:+g} dB)")
    bands: list[tuple[float, float]] = []
    if workmanship_floor is None:
        workmanship_floor = False
        if std.has("random", "workmanship", "applies_to", model):
            ap = std.section("random", "workmanship", "applies_to", model)
            workmanship_floor = ap.get("status") == "V"
            if workmanship_floor:
                rules.append(Rule(True, ap.get("clause", ""), ap.get("status"), std.id))
    if workmanship_floor:
        wm = floor if isinstance(floor, PSD) else workmanship(floor or "gevs")
        if not isinstance(floor, PSD):
            src = load_standard(floor or "gevs")
            rules.append(src.rule("random", "workmanship"))
        bands = workmanship_bands(level, wm)
        level = as_psd(envelope([level, wm], "max", name=f"{model} (envelope with workmanship)"))
    return RandomLevel(model, level, level.grms(), float(duration_s), float(margin_db),
                       bool(workmanship_floor), bands, rules)


def random_levels(mpe, standard: str | Standard = "gevs", models: Sequence[str] = MODELS,
                  **kw) -> dict[str, RandomLevel]:
    return {m: random_level(mpe, m, standard, **kw) for m in models}


def protoflight_envelope_grms(mpe_bp: Sequence[Sequence[float]], wm_bp: Sequence[Sequence[float]],
                              margin_db: float = 3.0) -> float:
    """g_rms of max(MPE + margin, workmanship) from two break-point lists (benchmark form)."""
    lvl = PSD.from_points(mpe_bp).scaled(margin_factor(margin_db))
    return as_psd(envelope([lvl, PSD.from_points(wm_bp)], "max")).grms()


# ------------------------------------------------------------------ tolerances and run-up
def tolerance_band(psd, standard: str | Standard = "gevs") -> dict:
    """Lower and upper ASD tolerance curves and their g_rms, plus the overall
    g_rms band (GEVS §1.13; ECSS-E-ST-10-03C Table 4-1)."""
    std = load_standard(standard)
    tol = std.section("random", "tolerance")
    r = std.rule("random", "tolerance")
    p = as_psd(psd)
    lo, hi = p, p
    for b in tol["bands"]:
        band = [(b["f_lo"], b["f_hi"])]
        lo = as_psd(lo.scaled_in_bands(band, -b["minus_db"]))
        hi = as_psd(hi.scaled_in_bands(band, b["plus_db"]))
    g = p.grms()
    k = tol["grms_pct"] / 100.0
    return {"lower": lo, "upper": hi, "grms": g, "grms_lower_curve": lo.grms(),
            "grms_upper_curve": hi.grms(), "grms_overall_min": (1 - k) * g,
            "grms_overall_max": (1 + k) * g, "source": r.cite()}


def runup_levels(grms: float, steps_db: Iterable[float] = (-12.0, -6.0, -3.0, 0.0)) -> list[tuple[float, float]]:
    """(dB, g_rms) of the run-up (equalisation) levels."""
    return [(float(d), grms * 10.0 ** (d / 20.0)) for d in steps_db]


def equivalent_duration(t1_s: float, grms1: float, grms2: float, b: float) -> float:
    """Time at ``grms2`` giving the same fatigue damage as ``t1`` at ``grms1``,
    damage ~ t G^b (Basquin exponent b, illustrative): t2 = t1 (G1/G2)^b."""
    return t1_s * (grms1 / grms2) ** b


def p95_50(samples: Sequence[float], p: float = 0.95, confidence: float = 0.50,
           lognormal: bool = True) -> dict:
    """Normal tolerance limit (P95/50 by default) of a small sample at one frequency.

    The ASD samples are taken as lognormal (log10 normal) as in NASA-HDBK-7005;
    the one-sided tolerance factor is k = t'_{conf}(n-1, z_p sqrt(n)) / sqrt(n)
    (non-central t). Returns the limit and k.
    """
    from scipy import stats
    x = np.asarray(samples, dtype=float)
    if x.size < 2:
        raise ValueError("need at least two samples")
    y = np.log10(x) if lognormal else x
    n = y.size
    m, s = float(y.mean()), float(y.std(ddof=1))
    zp = float(stats.norm.ppf(p))
    k = float(stats.nct.ppf(confidence, df=n - 1, nc=zp * math.sqrt(n)) / math.sqrt(n))
    lim = m + k * s
    return {"n": n, "k": k, "z_p": zp, "limit": 10 ** lim if lognormal else lim,
            "mean": 10 ** m if lognormal else m, "s": s}


__all__ = ["RandomLevel", "margin_factor", "workmanship", "generalized", "workmanship_bands", "random_level",
           "random_levels", "protoflight_envelope_grms", "tolerance_band", "runup_levels",
           "equivalent_duration", "p95_50"]


def random_notch(psd, fn: float, q: float, limit_grms: float, half_width: float = 0.1) -> dict:
    """Notch a random input so the Miles response of a mode (fn, Q) meets a limit.

    Miles' response depends on the ASD at fn only, so the depth is
    20 log10(limit / Miles) dB (<= 0) applied over fn (1 -+ half_width). The
    exact SDOF response of the notched input is returned as the check (it is
    slightly above the limit because energy outside the band still excites the
    mode).
    """
    from .response import miles, sdof_grms
    p = as_psd(psd)
    g = miles(p, fn, q)
    depth = min(0.0, 20.0 * math.log10(limit_grms / g))
    band = (fn * (1 - half_width), fn * (1 + half_width))
    notched = as_psd(p.scaled_in_bands([band], depth, name=f"{p.name} notched"))
    return {"depth_db": depth, "band_hz": band, "notched": notched, "grms_notched": notched.grms(),
            "miles_before": g, "miles_after": miles(notched, fn, q),
            "sdof_after": sdof_grms(notched, fn, q)}


__all__.append("random_notch")
