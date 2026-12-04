"""Meshes: a reader for Gmsh MSH 2.2 ASCII files and the Gmsh -> CalculiX node orderings.

Only the file is read; the Gmsh library is not used (licence boundary). Element node orders
differ between the two programs for line3, hex20 and tet10; :data:`ORDER` holds the maps
(checked in the tests against element volumes and edge midpoints).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

# gmsh element type -> (name, nodes per element, ccx type for shells/solids/beams)
GMSH_TYPES = {1: ("line2", 2), 2: ("tri3", 3), 3: ("quad4", 4), 4: ("tet4", 4), 5: ("hex8", 8),
              8: ("line3", 3), 9: ("tri6", 6), 11: ("tet10", 10), 15: ("point", 1),
              16: ("quad8", 8), 17: ("hex20", 20)}
CCX_TYPE = {"line2": "B31", "line3": "B32", "tri3": "S3", "tri6": "S6", "quad4": "S4",
            "quad8": "S8R", "tet4": "C3D4", "tet10": "C3D10", "hex8": "C3D8", "hex20": "C3D20R"}
# ccx node i = gmsh node ORDER[type][i]
ORDER = {
    "line3": [0, 2, 1],
    "tet10": [0, 1, 2, 3, 4, 5, 6, 7, 9, 8],
    "hex20": [0, 1, 2, 3, 4, 5, 6, 7, 8, 11, 13, 9, 16, 18, 19, 17, 10, 12, 14, 15],
}
DIM = {"point": 0, "line2": 1, "line3": 1, "tri3": 2, "tri6": 2, "quad4": 2, "quad8": 2,
       "tet4": 3, "tet10": 3, "hex8": 3, "hex20": 3}


@dataclass
class RawElement:
    eid: int
    kind: str
    physical: int
    entity: int
    nodes: list[int]


@dataclass
class RawMesh:
    nodes: dict[int, tuple[float, float, float]]
    elements: list[RawElement]
    physical_names: dict[tuple[int, int], str] = field(default_factory=dict)

    def entities(self, dim: int) -> dict[int, list[RawElement]]:
        out: dict[int, list[RawElement]] = {}
        for e in self.elements:
            if DIM[e.kind] == dim:
                out.setdefault(e.entity, []).append(e)
        return out

    def bbox(self, elems: list[RawElement]) -> np.ndarray:
        ids = sorted({n for e in elems for n in e.nodes})
        xyz = np.array([self.nodes[i] for i in ids])
        return np.array([xyz.min(axis=0), xyz.max(axis=0)])

    def by_physical(self, dim: int) -> dict[str, list[RawElement]]:
        out: dict[str, list[RawElement]] = {}
        for e in self.elements:
            if DIM[e.kind] == dim and e.physical:
                name = self.physical_names.get((dim, e.physical), str(e.physical))
                out.setdefault(name, []).append(e)
        return out


def read_msh22(path: str | Path) -> RawMesh:
    """Read a Gmsh MSH 2.2 ASCII file."""
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    i, nodes, elems, names = 0, {}, [], {}
    while i < len(lines):
        tag = lines[i].strip()
        if tag == "$MeshFormat":
            ver = lines[i + 1].split()
            if not ver[0].startswith("2") or ver[1] != "0":
                raise ValueError(f"{path}: MSH {ver[0]} binary={ver[1]}; write -format msh22 ASCII")
            i += 2
        elif tag == "$PhysicalNames":
            n = int(lines[i + 1])
            for ln in lines[i + 2:i + 2 + n]:
                d, t, name = ln.split(maxsplit=2)
                names[(int(d), int(t))] = name.strip('"')
            i += 2 + n
        elif tag == "$Nodes":
            n = int(lines[i + 1])
            for ln in lines[i + 2:i + 2 + n]:
                t = ln.split()
                nodes[int(t[0])] = (float(t[1]), float(t[2]), float(t[3]))
            i += 2 + n
        elif tag == "$Elements":
            n = int(lines[i + 1])
            for ln in lines[i + 2:i + 2 + n]:
                t = [int(x) for x in ln.split()]
                gt = t[1]
                if gt not in GMSH_TYPES:
                    raise ValueError(f"{path}: gmsh element type {gt} is not supported")
                ntag = t[2]
                tags = t[3:3 + ntag]
                elems.append(RawElement(t[0], GMSH_TYPES[gt][0], tags[0] if tags else 0,
                                        tags[1] if len(tags) > 1 else 0, t[3 + ntag:]))
            i += 2 + n
        else:
            i += 1
    return RawMesh(nodes, elems, names)


def ccx_connectivity(e: RawElement) -> list[int]:
    o = ORDER.get(e.kind)
    return [e.nodes[k] for k in o] if o else list(e.nodes)


@dataclass
class Mesh:
    """A mesh ready for a CalculiX deck: nodes and named element groups in ccx order."""
    nodes: dict[int, tuple[float, float, float]]
    groups: dict[str, dict[int, list[int]]] = field(default_factory=dict)
    types: dict[str, str] = field(default_factory=dict)
    parents: dict[str, list[str]] = field(default_factory=dict)   # part -> its groups (one per element type)

    def add(self, name: str, elems: list[RawElement]) -> None:
        """Add a part; a part meshed with two element types (quads and a few triangles) becomes
        one group per type, ``<name>_<ccx type>``, listed in ``parents[name]``."""
        kinds = {e.kind for e in elems}
        self.parents[name] = []
        for kind in sorted(kinds):
            gname = name if len(kinds) == 1 else f"{name}_{CCX_TYPE[kind]}"
            self.groups[gname] = {e.eid: ccx_connectivity(e) for e in elems if e.kind == kind}
            self.types[gname] = CCX_TYPE[kind]
            self.parents[name].append(gname)

    def used_nodes(self) -> dict[int, tuple[float, float, float]]:
        ids = {n for g in self.groups.values() for c in g.values() for n in c}
        return {i: self.nodes[i] for i in sorted(ids)}

    def group_nodes(self, names) -> set[int]:
        return {n for g in names for c in self.groups[g].values() for n in c}

    def n_elements(self, names=None) -> int:
        return sum(len(self.groups[g]) for g in (names or self.groups))

    def xyz(self, ids) -> np.ndarray:
        return np.array([self.nodes[i] for i in ids])


def nearest(nodes: dict, pts, pool=None) -> list[int]:
    """Node id nearest to each point (ties go to the lowest id, as Gmsh numbers them)."""
    ids = np.array(sorted(nodes) if pool is None else sorted(pool))
    xyz = np.array([nodes[i] for i in ids])
    return [int(ids[np.argmin(np.linalg.norm(xyz - np.asarray(p, float), axis=1))]) for p in pts]
