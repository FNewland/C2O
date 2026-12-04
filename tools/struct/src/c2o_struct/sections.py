"""Cross-section properties (thin and thick walled, exact rectangles, no fillets). SI units."""
from __future__ import annotations

import math


def rectangle(b: float, h: float) -> dict:
    """Solid rectangle, width b, depth h (bending about the axis parallel to b)."""
    A = b * h
    I = b * h ** 3 / 12.0
    a, c = max(b, h), min(b, h)
    J = a * c ** 3 * (1.0 / 3.0 - 0.21 * c / a * (1.0 - c ** 4 / (12.0 * a ** 4)))   # Roark-type closed form
    return dict(A=A, I=I, I_other=h * b ** 3 / 12.0, c=h / 2.0, r=math.sqrt(I / A), J=J)


def tube(D: float, t: float) -> dict:
    """Circular tube, outer diameter D, wall t. J closed (exact), thin-wall and slit (open) forms."""
    ro, ri = D / 2.0, D / 2.0 - t
    A = math.pi * (ro ** 2 - ri ** 2)
    I = math.pi / 4.0 * (ro ** 4 - ri ** 4)
    rm = (ro + ri) / 2.0
    return dict(A=A, I=I, c=ro, r=math.sqrt(I / A), J=2.0 * I, J_thin=2.0 * math.pi * rm ** 3 * t,
                J_slit=2.0 * math.pi * rm * t ** 3 / 3.0, rm=rm)


def equal_angle(b: float, t: float) -> dict:
    """Equal-leg angle, legs b, thickness t; axes u, v along the legs from the heel.

    Returns area, centroid (uc, vc) from the heel, Iu, Iv, Iuv about centroidal axes
    parallel to the legs, principal Imax, Imin, r_min and the open-section J.
    """
    A1, A2 = b * t, (b - t) * t
    c1 = (b / 2.0, t / 2.0)
    c2 = (t / 2.0, t + (b - t) / 2.0)
    A = A1 + A2
    uc = (A1 * c1[0] + A2 * c2[0]) / A
    vc = (A1 * c1[1] + A2 * c2[1]) / A
    Iu = (b * t ** 3 / 12 + A1 * (c1[1] - vc) ** 2) + (t * (b - t) ** 3 / 12 + A2 * (c2[1] - vc) ** 2)
    Iv = (t * b ** 3 / 12 + A1 * (c1[0] - uc) ** 2) + ((b - t) * t ** 3 / 12 + A2 * (c2[0] - uc) ** 2)
    Iuv = A1 * (c1[0] - uc) * (c1[1] - vc) + A2 * (c2[0] - uc) * (c2[1] - vc)
    Iavg, R = (Iu + Iv) / 2.0, math.hypot((Iu - Iv) / 2.0, Iuv)
    J = (b * t ** 3 + (b - t) * t ** 3) / 3.0
    return dict(A=A, uc=uc, vc=vc, Iu=Iu, Iv=Iv, Iuv=Iuv, Imax=Iavg + R, Imin=Iavg - R,
                r_min=math.sqrt((Iavg - R) / A), J=J)


def box_from_rails(rail: dict, half_width: float, E: float, G: float, wall_t: float,
                   shear_eff: float = 1.0) -> dict:
    """Idealised box of four corner rails (flanges) and two shear webs.

    Bending: the four rails at distance d = half_width - uc from the neutral axis,
    each with its own I (Iu of an equal angle) plus A d^2; the walls are left out
    (conservative). Shear: two webs of depth 2 d and thickness wall_t x shear_eff.
    """
    d = half_width - rail.get("uc", 0.0)
    I = 4.0 * (rail.get("Iu", rail.get("I", 0.0)) + rail["A"] * d ** 2)
    depth = 2.0 * d
    GA = G * 2.0 * depth * wall_t * shear_eff
    return dict(I=I, EI=E * I, GA=GA, d=d, web_depth=depth, A_rails=4.0 * rail["A"])


def closed_cell_torsion(width: float, depth: float, wall_t: float, shear_eff: float = 1.0) -> dict:
    """Bredt-Batho single-cell torsion constant J = 4 A^2 t / perimeter (uniform wall)."""
    A = width * depth
    t = wall_t * shear_eff
    return dict(A_enclosed=A, J=4.0 * A ** 2 * t / (2.0 * (width + depth)))
