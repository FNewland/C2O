"""Board stack-up: layer list, thickness, symmetry, reference planes, controlled impedance,
in-plane copper conductance and the KiCad ``(stackup ...)`` block.

Layers are listed top to bottom. Copper layers carry a thickness (``"1 oz"``, ``"35 um"``), a
role (``signal``, ``plane`` or ``mixed``) and a copper fill fraction used for heat spreading
(default 0.9 for planes, 0.3 for signal layers [ASSUMPTION: typical]). Dielectrics carry a
thickness, er, loss tangent and thermal conductivity (default 0.3 W/m/K, typical FR-4 or
polyimide through the thickness [ASSUMPTION]).

A signal layer's line type follows from its neighbours: a copper layer at the outside with a
plane under it is a microstrip; a layer with a plane above and below is a stripline
(asymmetric when the two dielectric distances differ). Solder mask is ignored in the
impedance (it lowers a microstrip's Z0 by a few per cent; P2).
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import impedance
from .copper import K_COPPER
from .qty import OZ_THICKNESS_M


@dataclass
class Layer:
    name: str
    type: str                     # copper | prepreg | core | mask
    thickness: float              # m
    role: str = ""                # copper: signal | plane | mixed
    er: float = 4.3
    tan_d: float = 0.02
    k: float = 0.3                # W/m/K (dielectric)
    material: str = ""
    copper_fill: float | None = None
    net: str = ""                 # plane net (GND, VBUS...)

    @property
    def is_copper(self) -> bool:
        return self.type == "copper"

    @property
    def fill(self) -> float:
        if self.copper_fill is not None:
            return self.copper_fill
        return {"plane": 0.9, "mixed": 0.6}.get(self.role, 0.3)


@dataclass
class Geometry:
    """Line geometry of one copper layer, from the stack-up."""
    layer: str
    kind: str                     # microstrip | stripline | stripline_asym
    t: float
    er: float
    h: float | None = None        # microstrip: dielectric to the plane below/above
    h1: float | None = None       # stripline: dielectric to the plane above
    h2: float | None = None       # stripline: dielectric to the plane below
    ref_planes: tuple[str, ...] = ()

    def args(self) -> dict:
        return {k: v for k, v in (("h", self.h), ("h1", self.h1), ("h2", self.h2)) if v is not None}


@dataclass
class Stackup:
    layers: list[Layer]
    name: str = ""
    finish: str = "ENIG"
    notes: list[str] = field(default_factory=list)

    @property
    def copper(self) -> list[Layer]:
        return [lay for lay in self.layers if lay.is_copper]

    @property
    def thickness(self) -> float:
        return sum(lay.thickness for lay in self.layers if lay.type != "mask")

    def index(self, name: str) -> int:
        for i, lay in enumerate(self.layers):
            if lay.name == name:
                return i
        raise KeyError(f"no layer {name!r} in the stack-up")

    def is_outer(self, name: str) -> bool:
        cu = self.copper
        return name in (cu[0].name, cu[-1].name)

    def symmetric(self, tol: float = 1e-9) -> tuple[bool, list[str]]:
        """Copper weights and dielectric thicknesses mirror about the centre."""
        core = [lay for lay in self.layers if lay.type != "mask"]
        issues = []
        for a, b in zip(core, reversed(core)):
            if a.type != b.type and {a.type, b.type} != {"prepreg", "core"}:
                issues.append(f"{a.name} ({a.type}) faces {b.name} ({b.type})")
            elif abs(a.thickness - b.thickness) > tol + 1e-6 * max(a.thickness, b.thickness):
                issues.append(f"{a.name} {a.thickness*1e6:.0f} um vs {b.name} {b.thickness*1e6:.0f} um")
        half = len(core) // 2
        return (not issues), issues[:max(1, half)] if issues else []

    def geometry(self, layer: str) -> Geometry:
        """Reference planes and dielectric distances of a copper layer."""
        i = self.index(layer)
        lay = self.layers[i]
        if not lay.is_copper:
            raise ValueError(f"{layer} is not a copper layer")

        def walk(step):
            d, er_t, j = 0.0, 0.0, i + step
            while 0 <= j < len(self.layers):
                x = self.layers[j]
                if x.is_copper:
                    if x.role == "plane":
                        return d, er_t / d if d else 1.0, x.name
                    return None
                if x.type != "mask":
                    d += x.thickness
                    er_t += x.er * x.thickness
                j += step
            return None
        up, down = walk(-1), walk(+1)
        if up and down:
            er = (up[1] * up[0] + down[1] * down[0]) / (up[0] + down[0])
            kind = "stripline" if abs(up[0] - down[0]) <= 1e-9 else "stripline_asym"
            return Geometry(layer, kind, lay.thickness, er, h1=up[0], h2=down[0],
                            ref_planes=(up[2], down[2]))
        ref = up or down
        if ref is None:
            raise ValueError(f"{layer} has no adjacent reference plane")
        if not self.is_outer(layer):
            raise ValueError(f"{layer} is an inner layer with a plane on one side only; "
                             "add the second plane or treat it as a microstrip (P2)")
        return Geometry(layer, "microstrip", lay.thickness, ref[1], h=ref[0], ref_planes=(ref[2],))

    def in_plane_conductance(self, k_cu: float = K_COPPER) -> float:
        """Sum of k t over all layers (W/K per square): the board's lateral heat conductance."""
        return sum((k_cu * lay.fill if lay.is_copper else lay.k) * lay.thickness
                   for lay in self.layers if lay.type != "mask")

    def through_conductance_per_area(self) -> float:
        """Through-thickness conductance per area (W/m^2/K), layers in series."""
        r = sum(lay.thickness / (K_COPPER if lay.is_copper else lay.k)
                for lay in self.layers if lay.type != "mask")
        return 1.0 / r

    def table(self) -> list[dict]:
        out = []
        for lay in self.layers:
            d = {"name": lay.name, "type": lay.type, "thickness_um": lay.thickness * 1e6}
            if lay.is_copper:
                d.update(role=lay.role, oz=lay.thickness / OZ_THICKNESS_M, fill=lay.fill, net=lay.net)
            elif lay.type != "mask":
                d.update(er=lay.er, tan_d=lay.tan_d, k_W_mK=lay.k, material=lay.material)
            out.append(d)
        return out

    # ------------------------------------------------------------------ KiCad
    def kicad_layer_names(self) -> list[str]:
        cu = self.copper
        n = len(cu)
        return ["F.Cu"] + [f"In{i}.Cu" for i in range(1, n - 1)] + ["B.Cu"]

    def kicad_stackup(self) -> str:
        """The ``(stackup ...)`` S-expression of a ``.kicad_pcb`` setup section."""
        names = iter(self.kicad_layer_names())
        lines = ["    (stackup"]
        d = 0
        masks = [lay for lay in self.layers if lay.type == "mask"]
        if masks and self.layers[0].type == "mask":
            lines.append(f'      (layer "F.Mask" (type "Top Solder Mask") (thickness {self.layers[0].thickness*1e3:.4f}))')
        for lay in self.layers:
            if lay.type == "mask":
                continue
            if lay.is_copper:
                lines.append(f'      (layer "{next(names)}" (type "copper") (thickness {lay.thickness*1e3:.4f}))')
            else:
                d += 1
                mat = lay.material or "FR4"
                lines.append(f'      (layer "dielectric {d}" (type "{lay.type}") (thickness {lay.thickness*1e3:.4f}) '
                             f'(material "{mat}") (epsilon_r {lay.er:g}) (loss_tangent {lay.tan_d:g}))')
        if masks and self.layers[-1].type == "mask":
            lines.append(f'      (layer "B.Mask" (type "Bottom Solder Mask") (thickness {self.layers[-1].thickness*1e3:.4f}))')
        lines += [f'      (copper_finish "{self.finish}")', "      (dielectric_constraints no)", "    )"]
        return "\n".join(lines)


def solve_controlled(st: Stackup, layer: str, target_ohm: float, pair: bool = False,
                     spacing: float | None = None) -> dict:
    """Width for a target impedance on a layer (closed form), with the line geometry."""
    g = st.geometry(layer)
    kind = ("diff_" + ("microstrip" if g.kind == "microstrip" else "stripline")) if pair else g.kind
    geom = g.args()
    if pair:
        geom["s"] = spacing
    w = impedance.solve_width(target_ohm, kind, g.er, g.t, **geom)
    z, ee = impedance.line_z0(kind, w, g.er, g.t, **geom)
    return {"layer": layer, "kind": kind, "width_m": w, "z_ohm": z, "er_eff": ee,
            "er": g.er, "t_m": g.t, "ref_planes": list(g.ref_planes), **{k: v for k, v in geom.items()},
            "delay_ps_per_mm": impedance.delay_s_per_m(ee) * 1e9}
