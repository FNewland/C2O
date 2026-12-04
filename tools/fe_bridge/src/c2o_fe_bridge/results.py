"""Readers for CalculiX text results: the ``.dat`` file (eigenvalues, participation factors,
effective modal masses, printed node and element tables) and the ``.frd`` file (nodal
displacement blocks). Plus von Mises stress from the six stress components.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np


def frequencies(dat: str) -> list[dict]:
    """Every *FREQUENCY step: frequencies (Hz), participation factors and effective modal
    masses (n x 6: x y z rx ry rz) and the total effective mass row (6)."""
    steps = []
    for blk in dat.split("E I G E N V A L U E   O U T P U T")[1:]:
        freqs, part, meff, tot, mode = [], [], [], None, None
        for ln in blk.splitlines():
            if "P A R T I C I P A T I O N" in ln:
                mode = "part"
                continue
            if "E F F E C T I V E   M O D A L" in ln:
                mode = "meff"
                continue
            if "T O T A L   E F F E C T I V E" in ln:
                mode = "tot"
                continue
            if "E I G E N V A L U E    N U M B E R" in ln or "S T E P" in ln:
                break
            t = ln.split()
            if not t:
                continue
            if mode is None and len(t) == 5 and t[0].isdigit():
                freqs.append(float(t[3]))
            elif mode == "part" and len(t) == 7 and t[0].isdigit():
                part.append([float(x) for x in t[1:]])
            elif mode == "meff" and len(t) == 7 and t[0].isdigit():
                meff.append([float(x) for x in t[1:]])
            elif mode == "tot" and len(t) == 6:
                try:
                    tot = [float(x) for x in t]
                except ValueError:
                    pass
        steps.append({"f": np.array(freqs), "part": np.array(part), "meff": np.array(meff),
                      "total_mass": tot})
    return steps


def mode_node_disp(dat: str, wanted: list[int]) -> list[dict[int, list[float]]]:
    """Per-mode displacement of the wanted nodes (*NODE PRINT U inside *FREQUENCY)."""
    out = []
    wanted = set(wanted)
    for blk in dat.split("E I G E N V A L U E    N U M B E R")[1:]:
        d = {}
        for ln in blk.splitlines():
            t = ln.split()
            if len(t) == 4 and t[0].isdigit() and int(t[0]) in wanted:
                d[int(t[0])] = [float(x) for x in t[1:]]
        out.append(d)
    return out


def node_tables(dat: str, header: str) -> list[dict[int, list[float]]]:
    """All printed node tables whose title starts with ``header`` (for example
    "forces (fx,fy,fz)" or "displacements (vx,vy,vz)"), in file order."""
    res = []
    for blk in dat.split(header)[1:]:
        d = {}
        for ln in blk.splitlines()[1:]:
            t = ln.split()
            if len(t) == 4 and t[0].isdigit():
                d[int(t[0])] = [float(x) for x in t[1:]]
            elif t and not t[0].isdigit() and d:
                break
        res.append(d)
    return res


def forces(dat: str) -> list[dict[int, list[float]]]:
    return node_tables(dat, "forces (fx,fy,fz)")


def displacements(dat: str) -> list[dict[int, list[float]]]:
    return node_tables(dat, "displacements (vx,vy,vz)")


def element_stresses(dat: str) -> list[np.ndarray]:
    """Integration-point stresses of every *EL PRINT S table: arrays (n, 6) sxx syy szz sxy sxz syz."""
    res = []
    for blk in dat.split("stresses (elem, integ.pnt.,sxx,syy,szz,sxy,sxz,syz)")[1:]:
        rows = []
        for ln in blk.splitlines()[1:]:
            t = ln.split()
            if len(t) >= 8 and t[0].isdigit() and t[1].isdigit():
                rows.append([float(x) for x in t[2:8]])
            elif t and not t[0].isdigit() and rows:
                break
        res.append(np.array(rows))
    return res


def energy_totals(dat: str, elset: str) -> list[float]:
    """Totals of *EL PRINT ELSE, TOTALS=ONLY for an element set."""
    out = []
    for blk in dat.split(f"total internal energy for set {elset.upper()}")[1:]:
        t = [ln.split() for ln in blk.splitlines()[1:] if ln.split()]
        out.append(float(t[0][0]))
    return out


def von_mises(s: np.ndarray) -> np.ndarray:
    s = np.atleast_2d(s)
    sxx, syy, szz, sxy, sxz, syz = (s[:, i] for i in range(6))
    return np.sqrt(0.5 * ((sxx - syy) ** 2 + (syy - szz) ** 2 + (szz - sxx) ** 2)
                   + 3 * (sxy ** 2 + sxz ** 2 + syz ** 2))


def frd_displacements(frd: str | Path, max_blocks: int = 12, wanted=None) -> list[dict]:
    """Nodal DISP blocks of a ``.frd`` file: list of {node: (ux, uy, uz)}."""
    blocks, cur, inside = [], None, False
    with open(frd, encoding="utf-8", errors="replace") as fh:
        for ln in fh:
            if ln.startswith(" -4  DISP"):
                inside, cur = True, {}
                continue
            if inside:
                if ln.startswith(" -3"):
                    blocks.append(cur)
                    inside = False
                    if len(blocks) >= max_blocks:
                        break
                    continue
                if ln.startswith(" -1"):
                    n = int(ln[3:13])
                    if wanted is None or n in wanted:
                        cur[n] = (float(ln[13:25]), float(ln[25:37]), float(ln[37:49]))
    return blocks


def buckling_factors(dat: str) -> list[float]:
    """Buckling factors of a *BUCKLE step."""
    out = []
    for blk in dat.split("B U C K L I N G   F A C T O R   O U T P U T")[1:]:
        for ln in blk.splitlines():
            t = ln.split()
            if len(t) == 2 and t[0].isdigit():
                out.append(float(t[1]))
            elif out and t and not t[0].isdigit():
                break
    return out
