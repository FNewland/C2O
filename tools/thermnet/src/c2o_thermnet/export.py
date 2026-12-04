"""ESATAN-style node and conductor listing (TOOL_MAP T6 output, R1 X8).

Writes the network as ``$NODES`` / ``$CONDUCTORS`` blocks in the ESATAN
thermal-modelling-language layout (diffusion nodes with label, temperature in
degC and capacitance; linear conductors ``GL`` in W/K; radiative conductors
``GR`` in m^2), with the external surfaces as comments. It is a readable
hand-over listing, not a full ESATAN model: the orbital loads are not exported.
"""
from __future__ import annotations

from .network import K0, Network


def esatan_text(net: Network, title: str = "C2O thermnet export", T: dict | None = None) -> str:
    num = {nm: i + 1 for i, nm in enumerate(net.names)}
    T = T or {}
    init = net.initial if net.initial is not None else [293.15] * net.n
    out = [f"# {title}", f"# source: {net.source or '-'}", "$MODEL C2O_THERMNET", "$NODES"]
    for i, nm in enumerate(net.names):
        t = T.get(nm, float(init[i]) - K0)
        out.append(f"    D{num[nm]} = '{nm}', T = {t:.2f}, C = {net.C[i]:.4g};")
    out.append("$CONDUCTORS")
    for lk in net.conductors:
        out.append(f"    GL({num[lk.a]}, {num[lk.b]}) = {lk.value:.6g};    # {lk.label}")
    for lk in net.radiative:
        out.append(f"    GR({num[lk.a]}, {num[lk.b]}) = {lk.value:.6g};    # {lk.label}, (eps A)_eff m2")
    out.append("# external surfaces (node, area m2, alpha, eps, normal or wing side)")
    for s in net.surfaces:
        where = s.normal if s.normal is not None else f"wing {s.wing} {s.side}"
        out.append(f"#   {s.node}: A {s.area:.4g}, alpha {s.alpha:.4f}, eps {s.eps:.4f}, {where}")
    for h in net.heaters.values():
        out.append(f"# heater {h.name} on {h.node}: {h.power:g} W, ON {h.on - K0:+.1f} C, OFF {h.off - K0:+.1f} C")
    out.append("$ENDMODEL")
    return "\n".join(out) + "\n"


__all__ = ["esatan_text"]
