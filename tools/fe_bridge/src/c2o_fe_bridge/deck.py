"""CalculiX input-deck writers (text only).

The keywords used are the ones documented in the CalculiX CrunchiX User's Manual: *NODE,
*ELEMENT, *NSET, *ELSET, *MATERIAL/*ELASTIC/*DENSITY, *SHELL SECTION, *BEAM SECTION,
*RIGID BODY, *MASS, *SPRING, *BOUNDARY, *STEP with *FREQUENCY or *STATIC, *DLOAD GRAV,
*CLOAD, *NODE PRINT, *EL PRINT, *NODE FILE.
"""
from __future__ import annotations

from typing import Iterable


def nodes(nd: dict) -> str:
    return "*NODE\n" + "".join(f"{n},{x:.9g},{y:.9g},{z:.9g}\n" for n, (x, y, z) in sorted(nd.items()))


def elements(etype: str, elset: str, elems: dict) -> str:
    s = f"*ELEMENT,TYPE={etype},ELSET={elset}\n"
    for e, conn in sorted(elems.items()):
        # ccx continues a line after 16 entries
        items = [str(e)] + [str(c) for c in conn]
        rows = [items[i:i + 16] for i in range(0, len(items), 16)]
        s += ",\n".join(",".join(r) for r in rows) + "\n"
    return s


def nset(name: str, ids: Iterable[int]) -> str:
    ids = list(ids)
    s = f"*NSET,NSET={name}\n"
    for i in range(0, len(ids), 12):
        s += ",".join(str(x) for x in ids[i:i + 12]) + "\n"
    return s


def elset(name: str, members: Iterable) -> str:
    members = [str(m) for m in members]
    s = f"*ELSET,ELSET={name}\n"
    for i in range(0, len(members), 12):
        s += ",".join(members[i:i + 12]) + "\n"
    return s


def material(name: str, E: float, nu: float, rho: float) -> str:
    return f"*MATERIAL,NAME={name}\n*ELASTIC\n{E:g},{nu:g}\n*DENSITY\n{rho:.6g}\n"


def shell_section(elset_name: str, mat: str, t: float) -> str:
    return f"*SHELL SECTION,ELSET={elset_name},MATERIAL={mat}\n{t:.6g}\n"


def solid_section(elset_name: str, mat: str) -> str:
    return f"*SOLID SECTION,ELSET={elset_name},MATERIAL={mat}\n"


def beam_rect(elset_name: str, mat: str, a: float, b: float, n1=(1, 0, 0)) -> str:
    return (f"*BEAM SECTION,ELSET={elset_name},MATERIAL={mat},SECTION=RECT\n{a:g},{b:g}\n"
            f"{n1[0]:g},{n1[1]:g},{n1[2]:g}\n")


def spring(eid: int, n1: int, n2: int, dof: int, k: float, elset_name: str | None = None) -> str:
    es = elset_name or f"EK{eid}"
    return (f"*ELEMENT,TYPE=SPRING2,ELSET={es}\n{eid},{n1},{n2}\n"
            f"*SPRING,ELSET={es}\n{dof},{dof}\n{k:.6E},\n")


def point_mass(eid: int, node: int, m: float, elset_name: str) -> str:
    return f"*ELEMENT,TYPE=MASS,ELSET={elset_name}\n{eid},{node}\n*MASS,ELSET={elset_name}\n{m:g}\n"


def ground_springs(support: dict, first_eid: int, first_gnode: int, k: float = 1e12):
    """Ground each support node through SPRING2 elements to its own fixed node so reactions
    are read at pure ground nodes. ``support``: {node: (dofs, xyz)}.
    Returns (ground nodes, text, ground node ids, next element id)."""
    gn, txt, gset = {}, "", []
    eid, gid = first_eid, first_gnode
    for n, (dofs, xyz) in sorted(support.items()):
        gn[gid] = xyz
        gset.append(gid)
        for d in dofs:
            txt += spring(eid, n, gid, d, k, f"GS{eid}")
            eid += 1
        gid += 1
    return gn, txt, gset, eid


def frequency_step(n_modes: int, shift: float | None = None, print_nset: str | None = None,
                   frd: bool = False) -> str:
    s = "*STEP\n*FREQUENCY\n" + (f"{n_modes},{shift:g}\n" if shift is not None else f"{n_modes}\n")
    if print_nset:
        s += f"*NODE PRINT,NSET={print_nset}\nU\n"
    if frd:
        s += "*NODE FILE\nU\n"
    return s + "*END STEP\n"


def grav_step(g: float, direction, elsets: Iterable[str], extra: str = "") -> str:
    """Static step with a gravity load ``g`` (m/s2) along ``direction`` on the element sets."""
    s = "*STEP\n*STATIC\n*DLOAD,OP=NEW\n"
    for es in elsets:
        s += f"{es},GRAV,{g:g},{direction[0]:g},{direction[1]:g},{direction[2]:g}\n"
    return s + extra + "*END STEP\n"
