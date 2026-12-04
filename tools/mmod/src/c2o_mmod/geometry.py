"""EOSAT-1 surfaces for the MMOD sum, read through ``c2o_core.eosat1`` (read-only).

geometry.yaml body frame (ruling Q4): +X ~ velocity, +Y = orbit normal, +Z = zenith,
-Z = nadir in NOMINAL; so in NOMINAL the body frame is the local frame the risk
model uses. Bus size [x, y, z] = [0.100, 0.226, 0.366] m: the +-X faces are y z,
the +-Y faces x z, the +-Z faces x y. Wings: ``panels`` x ``panel_size_m`` each,
single-axis drive about body Y (Sun tracking), both sides exposed.
"""
from __future__ import annotations

from .risk import Surface, Wings

FACE_NAMES = {"px": "+X", "mx": "-X", "py": "+Y", "my": "-Y", "pz": "+Z", "mz": "-Z"}


def eosat1_surfaces(cfg=None) -> tuple[list[Surface], Wings, dict]:
    """(faces, wings, provenance) from the EOSAT-1 configuration."""
    if cfg is None:
        from c2o_core import eosat1
        cfg = eosat1.load()
    g = cfg.geometry
    sx, sy, sz = g.bus_size_m
    faces = []
    for p in g.body_panels:
        n = tuple(float(x) for x in p["normal"])
        ax = [abs(x) for x in n].index(1.0)
        area = {0: sy * sz, 1: sx * sz, 2: sx * sy}[ax]
        faces.append(Surface(FACE_NAMES.get(p["face"], p["face"]), area, n))
    wing_area = sum(w["panels"] * w["panel_size_m"][0] * w["panel_size_m"][1] for w in g.wings)
    axis = tuple(float(abs(x)) for x in g.wings[0]["mount_axis"]) if g.wings else (0.0, 1.0, 0.0)
    prov = {"bus_size_m": list(g.bus_size_m), "source": str(g.sources.get("bus_size_m", "geometry.yaml")),
            "wings": [w["id"] for w in g.wings]}
    return faces, Wings(wing_area, axis), prov
