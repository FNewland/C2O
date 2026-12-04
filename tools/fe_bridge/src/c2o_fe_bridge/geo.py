"""Gmsh ``.geo`` scripts for the scripted geometries (built-in kernel, transfinite meshes) and
for meshing a STEP file (OpenCASCADE kernel). Each function returns the script text; the
mesh is made by running the ``gmsh`` executable (``programs.run_gmsh``).

Entities are created with explicit tags in a fixed order so that a script reproduces the
node and element numbering of the equivalent Gmsh API calls in the S1 analysis scripts.
"""
from __future__ import annotations


def _f(x: float) -> str:
    return f"{x:.12g}"


def _order(order: int) -> str:
    if order not in (1, 2):
        raise ValueError("element order must be 1 or 2")
    return "Mesh.SecondOrderIncomplete = 1;\nMesh.ElementOrder = %d;\n" % order


def rect_plate(a: float, b: float, nx: int, ny: int, order: int = 2) -> str:
    """Structured quad mesh of the rectangle [0, a] x [0, b] in z = 0 (physical surface "plate")."""
    s = "General.Terminal = 0;\n"
    for k, (x, y) in enumerate(((0, 0), (a, 0), (a, b), (0, b)), start=1):
        s += f"Point({k}) = {{{_f(x)}, {_f(y)}, 0}};\n"
    for k in range(4):
        s += f"Line({k + 1}) = {{{k + 1}, {(k + 1) % 4 + 1}}};\n"
    s += "Curve Loop(1) = {1, 2, 3, 4};\nPlane Surface(1) = {1};\n"
    s += f"Transfinite Curve{{1, 3}} = {nx + 1};\nTransfinite Curve{{2, 4}} = {ny + 1};\n"
    s += "Transfinite Surface{1};\nRecombine Surface{1};\n"
    s += 'Physical Surface("plate", 1) = {1};\n'
    return s + _order(order)


def line_beam(length: float, n_el: int, order: int = 2) -> str:
    """Straight beam along x from 0 to ``length`` (physical curve "beam")."""
    s = "General.Terminal = 0;\n"
    s += f"Point(1) = {{0, 0, 0}};\nPoint(2) = {{{_f(length)}, 0, 0}};\nLine(1) = {{1, 2}};\n"
    s += f"Transfinite Curve{{1}} = {n_el + 1};\n"
    s += 'Physical Curve("beam", 1) = {1};\n'
    return s + _order(order)


def solid_bar(a: float, b: float, length: float, na: int, nb: int, nl: int, order: int = 2) -> str:
    """Hexahedral mesh of the bar [0, a] x [0, b] x [0, length] (physical volume "solid")."""
    s = "General.Terminal = 0;\n"
    for k, (x, y) in enumerate(((0, 0), (a, 0), (a, b), (0, b)), start=1):
        s += f"Point({k}) = {{{_f(x)}, {_f(y)}, 0}};\n"
    for k in range(4):
        s += f"Line({k + 1}) = {{{k + 1}, {(k + 1) % 4 + 1}}};\n"
    s += "Curve Loop(1) = {1, 2, 3, 4};\nPlane Surface(1) = {1};\n"
    s += f"Transfinite Curve{{1, 3}} = {na + 1};\nTransfinite Curve{{2, 4}} = {nb + 1};\n"
    s += "Transfinite Surface{1};\nRecombine Surface{1};\n"
    s += (f"out[] = Extrude {{0, 0, {_f(length)}}} {{ Surface{{1}}; Layers{{{nl}}}; Recombine; }};\n"
          'Physical Volume("solid", 1) = {out[1]};\n')
    if order == 2:
        s += "Mesh.SecondOrderIncomplete = 1;\nMesh.ElementOrder = 2;\n"
    return s


def box6u(X: float, Y: float, zl: list[float], nx: int, order: int = 2) -> tuple[str, dict]:
    """The scripted 6U box: decks at the levels ``zl``, four side walls between levels, four
    corner rails. ``nx`` elements across X; Y and each bay get the same element size.

    Returns the script and the physical-group names: decks ``d<k>``, walls ``my px py mx``
    (edge i of a deck runs from corner i to i + 1: -Y, +X, +Y, -X), rails ``rail``.
    """
    ny = int(round(nx * Y / X))
    s = "General.Terminal = 0;\n"
    corners = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    P, tag = {}, 0
    for k, z in enumerate(zl):
        for i, (sx, sy) in enumerate(corners):
            tag += 1
            P[(k, i)] = tag
            s += f"Point({tag}) = {{{_f(sx * X / 2)}, {_f(sy * Y / 2)}, {_f(z)}}};\n"
    Lh, Lv, tag = {}, {}, 0
    for k in range(len(zl)):
        for i in range(4):
            tag += 1
            Lh[(k, i)] = tag
            s += f"Line({tag}) = {{{P[(k, i)]}, {P[(k, (i + 1) % 4)]}}};\n"
    for k in range(len(zl) - 1):
        for i in range(4):
            tag += 1
            Lv[(k, i)] = tag
            s += f"Line({tag}) = {{{P[(k, i)]}, {P[(k + 1, i)]}}};\n"
    for (k, i), ln in Lh.items():
        s += f"Transfinite Curve{{{ln}}} = {(nx if i in (0, 2) else ny) + 1};\n"
    for (k, i), ln in Lv.items():
        nz = int(round(nx * (zl[k + 1] - zl[k]) / X))
        s += f"Transfinite Curve{{{ln}}} = {nz + 1};\n"
    surf, loop = {}, 0
    for k in range(len(zl)):
        loop += 1
        s += f"Curve Loop({loop}) = {{{', '.join(str(Lh[(k, i)]) for i in range(4))}}};\n"
        s += f"Plane Surface({loop}) = {{{loop}}};\n"
        surf[f"d{k}"] = [loop]
    names = {0: "my", 1: "px", 2: "py", 3: "mx"}
    for k in range(len(zl) - 1):
        for i in range(4):
            loop += 1
            s += (f"Curve Loop({loop}) = {{{Lh[(k, i)]}, {Lv[(k, (i + 1) % 4)]}, "
                  f"{-Lh[(k + 1, i)]}, {-Lv[(k, i)]}}};\nPlane Surface({loop}) = {{{loop}}};\n")
            surf.setdefault(names[i], []).append(loop)
    for k in range(1, loop + 1):
        s += f"Transfinite Surface{{{k}}};\nRecombine Surface{{{k}}};\n"
    groups = {}
    for gid, (name, tags) in enumerate(surf.items(), start=1):
        s += f'Physical Surface("{name}", {gid}) = {{{", ".join(map(str, tags))}}};\n'
        groups[name] = gid
    s += f'Physical Curve("rail", 100) = {{{", ".join(str(t) for t in Lv.values())}}};\n'
    return s + _order(order), groups


def step_shells(step_file: str, h: float, order: int = 2) -> str:
    """Mesh the faces and edges of a STEP file (OpenCASCADE kernel) with quadrilaterals of size
    about ``h``. Faces and edges are fragmented first so that the mesh is conforming."""
    s = ("General.Terminal = 0;\nSetFactory(\"OpenCASCADE\");\n"
         "Geometry.OCCTargetUnit = \"M\";\n"
         f"Merge \"{step_file}\";\n"
         "BooleanFragments{ Surface{:}; Curve{:}; Delete; }{}\n"
         f"Mesh.MeshSizeMin = {_f(0.5 * h)};\nMesh.MeshSizeMax = {_f(h)};\n"
         "Mesh.MeshSizeFromPoints = 0;\nMesh.MeshSizeExtendFromBoundary = 0;\n"
         "Mesh.Algorithm = 8;\nMesh.RecombineAll = 1;\nMesh.RecombinationAlgorithm = 1;\n")
    return s + _order(order)
