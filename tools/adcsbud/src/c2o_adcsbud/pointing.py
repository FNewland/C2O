"""Pointing and knowledge error budgets in the indices of ECSS-E-ST-60-10C.

Method (ECSS-E-HB-60-10A clause 5.5.4 and Annex C.7; ESSB-HB-E-003 steps):

1. Each contributor has a time class: ``bias`` (constant over the observation),
   ``random`` (white or fast noise), ``periodic`` (sinusoid, amplitude A at frequency f)
   or ``drift`` (a rate r). Its value is given as a 1-sigma (``sigma``), a known mean
   (``mean``), a uniform bound (``bound``, sigma = B / sqrt 3) or a sinusoid amplitude
   (``amplitude``, sigma = A / sqrt 2).
2. Each contributor enters the indices its class belongs to (defaults below, the user may
   list them). Knowledge indices (AKE, RKE, MKE) take only contributors marked
   ``knowledge: true``; performance indices (APE, RPE, MPE, PDE, PRE) take all.
3. Windowed indices (RPE, RKE, PDE, PRE) over a window dt: biases drop out; a periodic
   term keeps the part that changes within the window, A_w = A sin(pi min(f dt, 1/2));
   a drift spans r dt, taken as a uniform +-r dt / 2 about the window mean.
4. Per index: mu = sum of means; sigma^2 = sum of variances of uncorrelated terms plus
   (sum of sigmas)^2 within each correlation group (the conservative rule of 5.5.4);
   total = |mu| + n_P sigma with n_P the two-sided normal quantile of the confidence
   level (99.73 % -> 3.0).
5. Two cross-boresight axes with the same budget combine to a radial (line-of-sight)
   value by ``sqrt2`` (sqrt 2 x per-axis value, as books/S4 Chapter 11) or ``rayleigh``
   (sigma sqrt(-2 ln(1 - P)), zero mean, equal axes).

Angles are radians inside; the case files and the tables use arcsec or deg.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

from ._core import margins

ARCSEC = math.pi / 180.0 / 3600.0
INDICES = ("APE", "AKE", "MPE", "MKE", "RPE", "RKE", "PDE", "PRE")
KNOWLEDGE = {"AKE", "MKE", "RKE"}
WINDOWED = {"RPE", "RKE", "PDE", "PRE"}
DEFAULT_INDICES = {
    "bias": ("APE", "AKE", "MPE", "MKE"),
    "random": ("APE", "AKE", "RPE", "RKE", "PRE"),
    "periodic": ("APE", "AKE", "MPE", "MKE", "RPE", "RKE", "PDE"),
    "drift": ("RPE", "RKE", "PDE"),
}
VALUE_TYPES = ("sigma", "mean", "bound", "amplitude", "rate")


#: the rounded probability levels of ECSS-E-ST-60-10C (Gaussian 1, 2, 3 sigma)
ECSS_LEVELS = {0.6827: 1.0, 0.9545: 2.0, 0.9973: 3.0}


def n_sigma(confidence: float) -> float:
    """Two-sided normal quantile n_P: P(|x| < n_P sigma) = confidence.

    The rounded levels 68.27 %, 95.45 % and 99.73 % return exactly 1, 2 and 3, the way
    ECSS-E-ST-60-10C and the volumes use them; other levels use the normal quantile.
    """
    from scipy.stats import norm
    if not 0 < confidence < 1:
        raise ValueError("confidence is a probability in (0, 1)")
    for p, n in ECSS_LEVELS.items():
        if abs(confidence - p) < 5e-5:
            return n
    return float(norm.ppf(0.5 + confidence / 2.0))


def periodic_window_change(amplitude: float, frequency_hz: float, window_s: float) -> float:
    """Largest change of A sin(2 pi f t) within a window dt: 2 A sin(pi min(f dt, 1/2)).

    ECSS-E-HB-60-10A C.7.4: a 0.005 deg sine at 0.001 rad/s over 10 s gives 5e-5 deg; a
    0.001 deg, 40 Hz microvibration over 10 s gives 2 x 0.001 = 0.002 deg.
    """
    return 2.0 * amplitude * math.sin(math.pi * min(frequency_hz * window_s, 0.5))


def position_to_angle(position_error: float, range_m: float) -> float:
    """Angle subtended by a position error at a range, rad (orbit knowledge -> angle)."""
    return math.atan2(position_error, range_m)


def timing_to_angle(time_error: float, rate: float) -> float:
    """Angle swept at ``rate`` during a time-tag error, rad."""
    return rate * time_error


@dataclass
class Contributor:
    name: str
    kind: str                       # bias | random | periodic | drift
    value: float                    # rad (or rad/s for value_type rate)
    value_type: str = "sigma"
    indices: tuple[str, ...] | None = None
    knowledge: bool = True
    frequency_hz: float | None = None
    group: str | None = None        # correlated contributors share a group
    basis: str = ""

    def __post_init__(self):
        if self.kind not in DEFAULT_INDICES:
            raise ValueError(f"{self.name}: kind must be one of {sorted(DEFAULT_INDICES)}")
        if self.value_type not in VALUE_TYPES:
            raise ValueError(f"{self.name}: value_type must be one of {VALUE_TYPES}")
        if self.kind == "drift" and self.value_type != "rate":
            raise ValueError(f"{self.name}: a drift is given as a rate")
        if self.value_type == "rate" and self.kind != "drift":
            raise ValueError(f"{self.name}: value_type rate is for drift contributors")
        if self.indices is None:
            self.indices = DEFAULT_INDICES[self.kind]
        bad = set(self.indices) - set(INDICES)
        if bad:
            raise ValueError(f"{self.name}: unknown indices {sorted(bad)}")

    def stats(self, index: str, window_s: float | None = None) -> tuple[float, float] | None:
        """(mean, sigma) of this contributor in ``index``, or None if it does not enter."""
        if index not in self.indices or (index in KNOWLEDGE and not self.knowledge):
            return None
        v = self.value
        windowed = index in WINDOWED
        if self.kind == "bias" and windowed:
            return None
        if self.kind == "drift":
            if window_s is None:
                raise ValueError(f"{self.name}: a drift needs the index window")
            return 0.0, v * window_s / 2.0 / math.sqrt(3.0)
        if self.kind == "periodic" and windowed:
            if window_s is None or self.frequency_hz is None:
                raise ValueError(f"{self.name}: a periodic term in {index} needs frequency_hz and a window")
            amp = v if self.value_type == "amplitude" else v * math.sqrt(2.0)
            v = 0.5 * periodic_window_change(amp, self.frequency_hz, window_s)
            return 0.0, v / math.sqrt(2.0)
        if self.value_type == "sigma":
            return 0.0, v
        if self.value_type == "mean":
            return v, 0.0
        if self.value_type == "bound":
            return 0.0, v / math.sqrt(3.0)
        return 0.0, v / math.sqrt(2.0)      # amplitude of a sinusoid


@dataclass
class IndexResult:
    index: str
    mean: float
    sigma: float
    n_p: float
    total: float
    requirement: float | None
    confidence: float
    lines: list[dict] = field(default_factory=list)
    radial: float | None = None
    radial_method: str | None = None

    @property
    def margin(self) -> float | None:
        return None if self.requirement is None else self.requirement - self.value_for_check

    @property
    def value_for_check(self) -> float:
        return self.radial if self.radial is not None else self.total

    @property
    def margin_pct(self) -> float | None:
        if self.requirement is None:
            return None
        return margins.margin_pct(self.requirement, self.value_for_check)

    @property
    def passed(self) -> bool | None:
        return None if self.requirement is None else self.value_for_check <= self.requirement

    def to_dict(self, unit: float = ARCSEC) -> dict:
        d = {"index": self.index, "mean": self.mean / unit, "sigma": self.sigma / unit, "n_p": self.n_p,
             "total": self.total / unit, "confidence": self.confidence}
        if self.radial is not None:
            d.update(radial=self.radial / unit, radial_method=self.radial_method)
        if self.requirement is not None:
            d.update(requirement=self.requirement / unit, margin=self.margin / unit,
                     margin_pct=self.margin_pct, passed=self.passed)
        d["lines"] = [{**ln, "mean": ln["mean"] / unit, "sigma": ln["sigma"] / unit} for ln in self.lines]
        return d


def combine(contributors: list[Contributor], index: str, confidence: float = 0.9973,
            window_s: float | None = None, requirement: float | None = None,
            radial: str | None = None) -> IndexResult:
    """Combine the contributors of one axis into one index (sum of means, RSS of sigmas)."""
    if index not in INDICES:
        raise ValueError(f"index must be one of {INDICES}")
    mu, var = 0.0, 0.0
    groups: dict[str, float] = {}
    lines = []
    for c in contributors:
        st = c.stats(index, window_s)
        if st is None:
            continue
        m, s = st
        mu += m
        if c.group:
            groups[c.group] = groups.get(c.group, 0.0) + s
        else:
            var += s * s
        lines.append({"name": c.name, "kind": c.kind, "mean": m, "sigma": s, "group": c.group,
                      "basis": c.basis})
    var += sum(g * g for g in groups.values())
    sig = math.sqrt(var)
    n_p = n_sigma(confidence)
    total = abs(mu) + n_p * sig
    tot_var = var if var > 0 else 1.0
    for ln in lines:
        ln["variance_share"] = (ln["sigma"] ** 2 / tot_var) if not ln["group"] else None
    res = IndexResult(index, mu, sig, n_p, total, requirement, confidence, lines)
    if radial:
        res.radial = radial_value(mu, sig, confidence, radial)
        res.radial_method = radial
    return res


def radial_value(mu: float, sigma: float, confidence: float, method: str = "sqrt2") -> float:
    """Line-of-sight (two equal axes) value from one axis' mean and sigma."""
    if method == "sqrt2":
        return math.sqrt(2.0) * (abs(mu) + n_sigma(confidence) * sigma)
    if method == "rayleigh":
        if mu:
            raise ValueError("the Rayleigh route is for zero-mean axes")
        return sigma * math.sqrt(-2.0 * math.log(1.0 - confidence))
    raise ValueError("radial method is 'sqrt2' or 'rayleigh'")


@dataclass
class Budget:
    name: str
    contributors: list[Contributor]
    confidence: float = 0.9973
    windows: dict[str, float] = field(default_factory=dict)
    requirements: dict[str, float] = field(default_factory=dict)
    radial: str | None = None

    def evaluate(self, indices=None) -> dict[str, IndexResult]:
        idx = indices or [i for i in INDICES if any(i in c.indices for c in self.contributors)]
        return {i: combine(self.contributors, i, self.confidence, self.windows.get(i),
                           self.requirements.get(i), self.radial) for i in idx}


# ------------------------------------------------------------------ stability helpers
def deadband_drift(torque: float, inertia: float, deadband: float, window_s: float,
                   rate_gate: float | None = None) -> dict:
    """Free drift of a rigid body under a constant torque inside a control deadband.

    acceleration a = T/I; time to cross the band from rest sqrt(2 db / a); drift within a
    window 1/2 a dt^2; time to reach a rate gate w/a (books/S4 Chapter 11).
    """
    a = torque / inertia
    out = {"accel_rad_s2": a, "exit_time_s": math.sqrt(2 * deadband / a),
           "drift_in_window_rad": 0.5 * a * window_s ** 2}
    if rate_gate is not None:
        out["rate_gate_time_s"] = rate_gate / a
    return out


def imbalance_allocation(angle: float, inertia: float, lever_arm: float) -> dict:
    """Wheel imbalance allowed for a rigid-body jitter allocation above the control bandwidth.

    Dynamic imbalance U_d = theta I (kg m^2); static U_s = theta I / r (kg m).
    """
    return {"dynamic_kgm2": angle * inertia, "static_kgm": angle * inertia / lever_arm}


__all__ = ["Contributor", "Budget", "IndexResult", "combine", "n_sigma", "radial_value",
           "periodic_window_change", "position_to_angle", "timing_to_angle", "deadband_drift",
           "imbalance_allocation", "INDICES", "ARCSEC"]
