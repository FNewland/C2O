"""pcb: the stack-up cross-section; other kinds use the generic view."""
from __future__ import annotations

from ._generic import with_generic
from ._h import K, get, num, panel


def adapt(r):
    panels = []
    layers = get(r, "data", "layers")
    if r.get("kind") == "stackup" and isinstance(layers, list) and layers:
        panels.append(panel("stackup", "pc-stackup", K("viz.pc.stack_title", n=get(r, "data", "name", default="")),
                            say=K("viz.pc.stack_say", t=num(get(r, "data", "thickness_mm")),
                                  n=sum(1 for x in layers if x.get("type") == "copper")),
                            layers=[{"name": str(x.get("name", "")), "kind": str(x.get("type", "")),
                                     "um": num(x.get("thickness_um")), "role": str(x.get("role") or x.get("material") or ""),
                                     "net": str(x.get("net") or "")} for x in layers]))
    out = with_generic(r, panels)
    if panels:
        out["panels"] = [p for p in out["panels"] if p["id"] != "gen-table-1"]
    return out
