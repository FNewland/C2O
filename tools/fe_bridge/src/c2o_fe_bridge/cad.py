"""Parametric 6U primary structure with CadQuery (optional extra ``c2o-fe_bridge[cad]``).

CadQuery (Apache-2.0) and its OpenCASCADE bindings run in-process; they are imported only
inside these functions so the rest of the tool works without them. Two STEP files are made
from the same parameters (millimetres, as CAD tools expect):

* the **analysis model**: mid-surfaces of the decks and side walls (with optional lightening
  windows) and the four rail axes as edges, meshed by Gmsh into S8R shells and B32 beams;
* the **design model**: solids (equal-angle rails, walls of the web thickness with their
  windows, decks of their thickness) to open in FreeCAD or any CAD tool.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


def available() -> bool:
    try:
        import cadquery  # noqa: F401
    except Exception:
        return False
    return True


def version() -> str:
    try:
        import cadquery
        return cadquery.__version__
    except Exception:
        return "not installed"


@dataclass
class FrameGeometry:
    """All lengths in metres."""
    X: float
    Y: float
    levels: list[float]
    window_margin: float | None = None      # inset of one window per wall bay; None = solid walls
    rail_leg: float = 8.5e-3
    rail_t: float = 2.0e-3
    wall_t: float = 1.0e-3
    deck_t: list[float] = field(default_factory=list)

    def wall_corners(self):
        X2, Y2 = self.X / 2, self.Y / 2
        return {"my": ((-X2, -Y2), (X2, -Y2)), "px": ((X2, -Y2), (X2, Y2)),
                "py": ((X2, Y2), (-X2, Y2)), "mx": ((-X2, Y2), (-X2, -Y2))}

    def windows(self):
        """Window rectangles per wall: (name, (s0, s1) along the wall, (z0, z1))."""
        if not self.window_margin:
            return []
        m = self.window_margin
        out = []
        for name, (a, b) in self.wall_corners().items():
            L = abs(b[0] - a[0]) + abs(b[1] - a[1])
            for z0, z1 in zip(self.levels, self.levels[1:]):
                if L - 2 * m > 0 and z1 - z0 - 2 * m > 0:
                    out.append((name, (m, L - m), (z0 + m, z1 - m)))
        return out


def _mm(v):
    return 1e3 * v


def midsurface_step(g: FrameGeometry, path: str | Path) -> Path:
    """STEP of the analysis model (faces and rail edges), in mm."""
    import cadquery as cq
    V = lambda x, y, z: cq.Vector(_mm(x), _mm(y), _mm(z))  # noqa: E731
    X2, Y2 = g.X / 2, g.Y / 2
    shapes = []
    for z in g.levels:
        shapes.append(cq.Face.makeFromWires(cq.Wire.makePolygon(
            [V(-X2, -Y2, z), V(X2, -Y2, z), V(X2, Y2, z), V(-X2, Y2, z)], close=True)))
    z0, z1 = g.levels[0], g.levels[-1]
    wins = g.windows()
    for name, (a, b) in g.wall_corners().items():
        outer = cq.Wire.makePolygon([V(a[0], a[1], z0), V(b[0], b[1], z0), V(b[0], b[1], z1),
                                     V(a[0], a[1], z1)], close=True)
        L = abs(b[0] - a[0]) + abs(b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        holes = []
        for wn, (s0, s1), (w0, w1) in wins:
            if wn != name:
                continue
            p = lambda s, z: V(a[0] + ux * s, a[1] + uy * s, z)  # noqa: E731
            holes.append(cq.Wire.makePolygon([p(s0, w0), p(s1, w0), p(s1, w1), p(s0, w1)], close=True))
        shapes.append(cq.Face.makeFromWires(outer, holes))
    for sx in (-1, 1):
        for sy in (-1, 1):
            shapes.append(cq.Edge.makeLine(V(sx * X2, sy * Y2, z0), V(sx * X2, sy * Y2, z1)))
    path = Path(path)
    cq.Compound.makeCompound(shapes).exportStep(str(path))
    return path


def solid_step(g: FrameGeometry, path: str | Path) -> Path:
    """STEP of the design model (solids), in mm: rails as equal angles inside the corners,
    walls of ``wall_t`` with their windows, decks of their thickness."""
    import cadquery as cq
    X, Y, Z0, Z1 = _mm(g.X), _mm(g.Y), _mm(g.levels[0]), _mm(g.levels[-1])
    H, leg, t, tw = Z1 - Z0, _mm(g.rail_leg), _mm(g.rail_t), _mm(g.wall_t)
    parts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            xo, yo = sx * X / 2, sy * Y / 2
            pts = [(xo, yo), (xo - sx * leg, yo), (xo - sx * leg, yo - sy * t), (xo - sx * t, yo - sy * t),
                   (xo - sx * t, yo - sy * leg), (xo, yo - sy * leg)]
            parts.append(cq.Workplane("XY").workplane(offset=Z0).polyline(pts).close().extrude(H))
    for name, (a, b) in g.wall_corners().items():
        a, b = (_mm(a[0]), _mm(a[1])), (_mm(b[0]), _mm(b[1]))
        if name in ("px", "mx"):
            xw = a[0] - (tw / 2 if a[0] > 0 else -tw / 2)
            w = cq.Workplane("XY").box(tw, Y, H).translate((xw, 0, (Z0 + Z1) / 2))
        else:
            yw = a[1] - (tw / 2 if a[1] > 0 else -tw / 2)
            w = cq.Workplane("XY").box(X, tw, H).translate((0, yw, (Z0 + Z1) / 2))
        L = abs(b[0] - a[0]) + abs(b[1] - a[1])
        ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
        for wn, (s0, s1), (w0, w1) in g.windows():
            if wn != name:
                continue
            s0, s1, w0, w1 = _mm(s0), _mm(s1), _mm(w0), _mm(w1)
            cx, cy = a[0] + ux * (s0 + s1) / 2, a[1] + uy * (s0 + s1) / 2
            dx = (s1 - s0) if abs(ux) > 0.5 else 3 * tw
            dy = (s1 - s0) if abs(uy) > 0.5 else 3 * tw
            w = w.cut(cq.Workplane("XY").box(dx, dy, w1 - w0).translate((cx, cy, (w0 + w1) / 2)))
        parts.append(w)
    for z, td in zip(g.levels, g.deck_t or [3e-3] * len(g.levels)):
        zc = min(max(_mm(z), Z0 + _mm(td) / 2), Z1 - _mm(td) / 2)
        parts.append(cq.Workplane("XY").box(X - 2 * tw, Y - 2 * tw, _mm(td)).translate((0, 0, zc)))
    asm = parts[0]
    for p in parts[1:]:
        asm = asm.add(p)
    path = Path(path)
    cq.exporters.export(cq.Workplane("XY").newObject([o for o in asm.vals()]), str(path))
    return path
