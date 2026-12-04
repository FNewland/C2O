"""Sector (ray-trace) shielding analysis in a CAD-free box model.

Geometry: a rectangular bus (half sizes hx, hy, hz about its centre) whose six
walls have aluminium-equivalent areal densities, plus internal units as
homogeneous boxes (mass / volume). From a dose point, N directions on a
Fibonacci sphere; along each ray the areal density is the exit wall at its
slant path (sigma / |cos|) plus the chord through every box it crosses.

Dose: SLANT method of ECSS-E-ST-10-12C 6.2.3a.5(b) with the solid-sphere
dose-depth curve, D = (1/N) sum_i D_sph(sigma_i); at least 1800 rays
(6.2.3a.8). Units not modelled are left out (conservative, 5.4b).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

FACES = ("px", "mx", "py", "my", "pz", "mz")


def fib_dirs(n: int) -> np.ndarray:
    """``n`` unit vectors on a Fibonacci sphere (deterministic, near-uniform)."""
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = np.pi * (1 + 5 ** 0.5) * i
    return np.c_[np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)]


def box_chord(p, d, lo, hi) -> np.ndarray:
    """Length of each ray (origin p, unit directions d) inside the box [lo, hi]."""
    with np.errstate(divide="ignore", invalid="ignore"):
        t1 = (lo - p) / d
        t2 = (hi - p) / d
    tmin = np.nanmax(np.minimum(t1, t2), axis=1)
    tmax = np.nanmin(np.maximum(t1, t2), axis=1)
    tmin = np.maximum(tmin, 0)
    return np.clip(tmax - tmin, 0, None)


@dataclass
class Box:
    name: str
    mass_kg: float
    lo: tuple[float, float, float]      # m
    hi: tuple[float, float, float]

    @property
    def density_g_cm3(self) -> float:
        return self.mass_kg / float(np.prod(np.subtract(self.hi, self.lo))) / 1000.0


@dataclass
class BoxModel:
    half_m: tuple[float, float, float]
    face_g_cm2: dict[str, float]
    boxes: list[Box] = field(default_factory=list)

    @classmethod
    def from_panel_masses(cls, size_m, panel_mass_kg: dict[str, float], boxes=()) -> "BoxModel":
        """Wall areal density = panel mass / face area (Al-equivalent, ECSS-E-ST-10-12C 6.2.3a.1)."""
        sx, sy, sz = size_m
        area = {"px": sy * sz, "mx": sy * sz, "py": sx * sz, "my": sx * sz, "pz": sx * sy, "mz": sx * sy}
        face = {k: panel_mass_kg[k] / area[k] * 0.1 for k in FACES}     # kg/m2 -> g/cm2
        return cls((sx / 2, sy / 2, sz / 2), face, list(boxes))

    def face_area_m2(self, f: str) -> float:
        hx, hy, hz = self.half_m
        return {"x": 4 * hy * hz, "y": 4 * hx * hz, "z": 4 * hx * hy}[f[1]]

    @property
    def modelled_mass_kg(self) -> float:
        walls = sum(self.face_g_cm2[f] * 10 * self.face_area_m2(f) for f in FACES)
        return walls + sum(b.mass_kg for b in self.boxes)

    def areal_density(self, point, dirs, with_boxes: bool = True, face_g_cm2=None):
        """Areal density (g/cm2) along each ray and the exit face of each ray."""
        p = np.asarray(point, float)
        half = np.asarray(self.half_m, float)
        face = face_g_cm2 or self.face_g_cm2
        with np.errstate(divide="ignore", invalid="ignore"):
            T = np.where(dirs != 0, (np.sign(dirs) * half - p) / dirs, np.inf)
        k = np.argmin(T, axis=1)
        s = dirs[np.arange(len(dirs)), k]
        names = np.array([("p" if sj > 0 else "m") + "xyz"[kj] for sj, kj in zip(s, k)])
        sig = np.array([face[n] for n in names]) / np.abs(s)
        if with_boxes:
            for b in self.boxes:
                L = box_chord(p, dirs, np.asarray(b.lo), np.asarray(b.hi)) * 100.0     # cm
                sig = sig + b.density_g_cm3 * L
        return sig, names


def omega_rect(a: float, b: float, dist: float) -> float:
    """Solid angle of an a x b rectangle seen from a point on its axis at ``dist``."""
    return 4 * np.arcsin(a * b / np.sqrt((a ** 2 + 4 * dist ** 2) * (b ** 2 + 4 * dist ** 2)))


def six_face_fractions(half_m) -> dict[str, float]:
    """Fraction of 4 pi each wall subtends from the box centre (sums to 1)."""
    hx, hy, hz = half_m
    geo = {"x": (2 * hy, 2 * hz, hx), "y": (2 * hx, 2 * hz, hy), "z": (2 * hx, 2 * hy, hz)}
    return {s + ax: float(omega_rect(*geo[ax]) / (4 * np.pi)) for ax in "xyz" for s in "pm"}


def sector_dose(sig_g_cm2, sphere_fn) -> np.ndarray:
    """Per-ray dose from a solid-sphere curve (callable x -> rad); mean is the sector dose."""
    return sphere_fn(np.asarray(sig_g_cm2, float))


def analyse(model: BoxModel, sphere_fn, point=(0.0, 0.0, 0.0), n_rays: int = 10000,
            threshold_g_cm2: float = 0.675) -> dict:
    """Sector dose at ``point`` with the usual breakdown (rays below a threshold,
    share by exit face, walls-only, minimum-thickness upper bound, mass to raise
    every wall to the threshold, a uniform enclosure)."""
    if n_rays < 1800:
        raise ValueError("ECSS-E-ST-10-12C 6.2.3a.8 asks for at least 1800 rays")
    dirs = fib_dirs(n_rays)
    sig, names = model.areal_density(point, dirs)
    sig_w, _ = model.areal_density(point, dirs, with_boxes=False)
    D = sector_dose(sig, sphere_fn)
    Dw = sector_dose(sig_w, sphere_fn)
    low = sig < threshold_g_cm2
    out = {"n_rays": n_rays, "point_m": list(point), "sector_dose_rad": float(D.mean()),
           "walls_only_rad": float(Dw.mean()),
           "sphere_at_min_rad": float(sphere_fn(np.array([sig.min()]))[0]),
           "sphere_at_threshold_rad": float(sphere_fn(np.array([threshold_g_cm2]))[0]),
           "sigma_min_g_cm2": float(sig.min()), "sigma_median_g_cm2": float(np.median(sig)),
           "frac_rays_below_threshold": float(low.mean()),
           "dose_share_below_threshold": float(D[low].sum() / D.sum()),
           "share_by_face": {f: float(D[names == f].sum() / D.sum()) for f in FACES},
           "face_g_cm2": dict(model.face_g_cm2), "modelled_mass_kg": model.modelled_mass_kg}
    add = {f: max(0.0, threshold_g_cm2 - model.face_g_cm2[f]) * 10 * model.face_area_m2(f) for f in FACES}
    out["mass_to_threshold_kg"] = add
    out["mass_to_threshold_total_kg"] = float(sum(add.values()))
    raised = {f: max(v, threshold_g_cm2) for f, v in model.face_g_cm2.items()}
    sigA, _ = model.areal_density(point, dirs, face_g_cm2=raised)
    out["dose_walls_at_threshold_rad"] = float(sector_dose(sigA, sphere_fn).mean())
    out["_sigma"] = sig
    out["_names"] = names
    return out


def enclosure(sig, sphere_fn, extra_g_cm2: float, size_m) -> dict:
    """Uniform enclosure adding ``extra_g_cm2`` to every ray (normal incidence: a
    lower bound on the benefit); mass of an Al box of outer size ``size_m``."""
    a, b, c = size_m
    area = 2 * (a * b + a * c + b * c)
    return {"extra_g_cm2": extra_g_cm2, "area_m2": area, "mass_kg": extra_g_cm2 * 10 * area,
            "dose_rad": float(sector_dose(np.asarray(sig) + extra_g_cm2, sphere_fn).mean())}
