#!/usr/bin/env python3
"""S1 Ch. 10 -- shared FE route: Gmsh geometry and mesh -> CalculiX deck -> ccx -> parsed results.

Functions only (no output when run). Used by ch10_fe_benchmarks.py and ch10_eosat1_fe.py.
Requires the gmsh Python module (Gmsh 4.15) and a CalculiX `ccx` executable on PATH.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

CCX = shutil.which("ccx") or "ccx"
# Scratch decks and solver files stay inside the volume folder (reviewer change, 2026-12-01).
WORK = Path(os.environ.get("S1_FE_WORK", str(Path(__file__).resolve().parent / "out" / "fe_work")))


def ccx_version() -> str:
    try:
        out = subprocess.run([CCX, "-v"], capture_output=True, text=True, timeout=30).stdout
        m = re.search(r"Version\s+([\d.]+)", out)
        return m.group(1) if m else "unknown"
    except Exception:
        return "not found"


def run_ccx(name: str, deck: str) -> dict:
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / f"{name}.inp").write_text(deck)
    p = subprocess.run([CCX, "-i", name], cwd=WORK, capture_output=True, text=True,
                       env={**os.environ, "OMP_NUM_THREADS": str(os.cpu_count() or 4),
                            "CCX_NPROC_EQUATION_SOLVER": str(os.cpu_count() or 4)})
    log = p.stdout + p.stderr
    if "*ERROR" in log:
        raise RuntimeError(f"ccx error in {name}:\n" + "\n".join(l for l in log.splitlines() if "ERROR" in l)[:2000])
    return {"dat": (WORK / f"{name}.dat").read_text(), "frd": WORK / f"{name}.frd", "log": log}


# ----------------------------------------------------------------------------- parsers
_num = r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?"


def parse_frequencies(dat: str):
    """Eigenvalue tables of every *FREQUENCY step: list of dicts per step."""
    steps = []
    for blk in dat.split("E I G E N V A L U E   O U T P U T")[1:]:
        freqs, part, meff, tot = [], [], [], None
        lines = blk.splitlines()
        mode = None
        for ln in lines:
            if "P A R T I C I P A T I O N" in ln:
                mode = "part"; continue
            if "E F F E C T I V E   M O D A L" in ln:
                mode = "meff"; continue
            if "T O T A L   E F F E C T I V E" in ln:
                mode = "tot"; continue
            if "E I G E N V A L U E    N U M B E R" in ln or "S T E P" in ln:
                break
            toks = ln.split()
            if not toks:
                continue
            if mode is None and len(toks) == 5 and toks[0].isdigit():
                freqs.append(float(toks[3]))
            elif mode == "part" and len(toks) == 7 and toks[0].isdigit():
                part.append([float(x) for x in toks[1:]])
            elif mode == "meff" and len(toks) == 7 and toks[0].isdigit():
                meff.append([float(x) for x in toks[1:]])
            elif mode == "tot" and len(toks) == 6:
                try:
                    tot = [float(x) for x in toks]
                except ValueError:
                    pass
        steps.append({"f": np.array(freqs), "part": np.array(part), "meff": np.array(meff), "total_mass": tot})
    return steps


def parse_mode_node_disp(dat: str, nodes: list[int]):
    """Per-mode displacement of selected nodes (from *NODE PRINT U inside *FREQUENCY)."""
    out = []
    for blk in dat.split("E I G E N V A L U E    N U M B E R")[1:]:
        d = {}
        for ln in blk.splitlines():
            t = ln.split()
            if len(t) == 4 and t[0].isdigit() and int(t[0]) in nodes:
                d[int(t[0])] = [float(x) for x in t[1:]]
        out.append(d)
    return out


def parse_forces(dat: str):
    """All 'forces (fx,fy,fz)' tables: list of {node: [fx,fy,fz]} per occurrence."""
    res = []
    for blk in dat.split("forces (fx,fy,fz)")[1:]:
        d = {}
        for ln in blk.splitlines()[1:]:
            t = ln.split()
            if len(t) == 4 and t[0].isdigit():
                d[int(t[0])] = [float(x) for x in t[1:]]
            elif t and not t[0].isdigit() and d:
                break
        res.append(d)
    return res


def parse_energy(dat: str):
    """Element energies from *EL PRINT ENER: list of total energy per table."""
    tots = []
    for blk in dat.split("internal energy density")[1:]:
        s = 0.0
        for ln in blk.splitlines()[1:]:
            t = ln.split()
            if len(t) >= 3 and t[0].isdigit():
                s += float(t[-1])
            elif t and not t[0].isdigit() and s:
                break
        tots.append(s)
    return tots


def parse_el_stress(dat: str):
    """Integration-point stresses from *EL PRINT S: list of arrays (n, 6) [sxx syy szz sxy sxz syz]."""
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


def von_mises(s):
    sxx, syy, szz, sxy, sxz, syz = (s[:, i] for i in range(6))
    return np.sqrt(0.5 * ((sxx - syy)**2 + (syy - szz)**2 + (szz - sxx)**2) + 3 * (sxy**2 + sxz**2 + syz**2))


def parse_frd_modes(frd: Path, wanted_nodes=None, max_modes=6):
    """Nodal displacement blocks (DISP) from a .frd file: list of {node: (ux,uy,uz)}."""
    modes, cur, in_disp = [], None, False
    with open(frd) as fh:
        for ln in fh:
            if ln.startswith(" -4  DISP"):
                in_disp, cur = True, {}
                continue
            if in_disp:
                if ln.startswith(" -3"):
                    modes.append(cur)
                    in_disp = False
                    if len(modes) >= max_modes:
                        break
                    continue
                if ln.startswith(" -1"):
                    n = int(ln[3:13])
                    if wanted_nodes is None or n in wanted_nodes:
                        cur[n] = (float(ln[13:25]), float(ln[25:37]), float(ln[37:49]))
    return modes


# ----------------------------------------------------------------------------- deck helpers
def fmt_nodes(nodes: dict) -> str:
    return "*NODE\n" + "".join(f"{n},{x:.9g},{y:.9g},{z:.9g}\n" for n, (x, y, z) in sorted(nodes.items()))


def fmt_elems(etype: str, elset: str, elems: dict) -> str:
    s = f"*ELEMENT,TYPE={etype},ELSET={elset}\n"
    for e, conn in sorted(elems.items()):
        s += f"{e}," + ",".join(str(c) for c in conn) + "\n"
    return s


def fmt_set(kind: str, name: str, ids) -> str:
    ids = list(ids)
    s = f"*{kind},{kind[1:]}={name}\n" if False else f"*{kind},{'NSET' if kind == 'NSET' else 'ELSET'}={name}\n"
    for i in range(0, len(ids), 12):
        s += ",".join(str(x) for x in ids[i:i + 12]) + "\n"
    return s


def ground_springs(support: dict, first_eid: int, first_gnode: int, k: float = 1e12):
    """Ground each support node translationally through SPRING2 elements to its own fixed node,
    so that reaction forces are read at pure ground nodes. support: {node: (dofs, xyz)}."""
    nodes, txt, gset = {}, "", []
    eid, gid = first_eid, first_gnode
    for n, (dofs, xyz) in sorted(support.items()):
        nodes[gid] = xyz
        gset.append(gid)
        for d in dofs:
            txt += f"*ELEMENT,TYPE=SPRING2,ELSET=GS{eid}\n{eid},{n},{gid}\n*SPRING,ELSET=GS{eid}\n{d},{d}\n{k:.6E},\n"
            eid += 1
        gid += 1
    return nodes, txt, gset, eid
