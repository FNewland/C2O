"""KiCad files written by the tool, and KiCad's own command line run as an external program.

KiCad is GPL-3.0: it is never imported. ``kicad-cli`` (KiCad 7 and later) is run through
``c2o_core.external.run_external``, which records the program path and version.

Files written (S-expression and JSON, read by KiCad 7 to 10; KiCad upgrades older formats):

* ``<name>.kicad_pro``  project with the net classes (track width, clearance, via) and the
  net-name patterns that assign nets to them;
* ``<name>.kicad_dru``  custom design rules: minimum track width per net class, the check
  that a routed board still carries each net's current;
* ``<name>.kicad_pcb``  a *coupon* board: the stack-up (``(setup (stackup ...))``), an outline
  and one track per net class at its required width on its layer, plus one via per class.
  Fabricators build such coupons to verify trace width and impedance; here it also lets
  ``kicad-cli`` produce real Gerber, drill and placement files for the example.

kicad-cli commands used: ``pcb export gerbers|drill|pos`` (KiCad >= 7), ``pcb drc`` and
``sch erc`` (KiCad >= 8; skipped with a note on KiCad 7). ``check_tracks`` reads any
``.kicad_pcb`` (KiCad 6-10) with the tool's own S-expression reader and compares every
track's width with its net class requirement, whatever the KiCad version.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass
from pathlib import Path

from . import sexpr
from ._core import external

KICAD_PCB_VERSION = "20221018"   # KiCad 7 board format; KiCad 8-10 read and upgrade it


@dataclass
class NetClass:
    name: str
    nets: list[str]
    width_m: float
    clearance_m: float = 0.2e-3
    via_diameter_m: float = 0.8e-3
    via_drill_m: float = 0.4e-3
    layer: str = "F.Cu"
    current_a: float = 0.0
    note: str = ""


def _mm(x: float) -> float:
    return round(x * 1e3, 4)


# ---------------------------------------------------------------- project and rules
def project_json(name: str, classes: list[NetClass]) -> str:
    cls = [{"name": "Default", "clearance": 0.2, "track_width": 0.25, "via_diameter": 0.8,
            "via_drill": 0.4, "microvia_diameter": 0.3, "microvia_drill": 0.1,
            "diff_pair_gap": 0.25, "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25,
            "wire_width": 6, "bus_width": 12, "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
            "pcb_color": "rgba(0, 0, 0, 0.000)"}]
    patterns = []
    for c in classes:
        cls.append({"name": c.name, "clearance": _mm(c.clearance_m), "track_width": _mm(c.width_m),
                    "via_diameter": _mm(c.via_diameter_m), "via_drill": _mm(c.via_drill_m),
                    "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_gap": 0.25,
                    "diff_pair_width": 0.2, "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12,
                    "line_style": 0, "schematic_color": "rgba(0, 0, 0, 0.000)",
                    "pcb_color": "rgba(0, 0, 0, 0.000)"})
        patterns += [{"netclass": c.name, "pattern": n} for n in c.nets]
    doc = {"board": {"design_settings": {"defaults": {}, "rules": {}}},
           "meta": {"filename": f"{name}.kicad_pro", "version": 1},
           "net_settings": {"classes": cls, "meta": {"version": 3}, "net_colors": None,
                            "netclass_assignments": None, "netclass_patterns": patterns},
           "text_variables": {}}
    return json.dumps(doc, indent=2) + "\n"


def rules_dru(classes: list[NetClass], header: str = "") -> str:
    out = ["(version 1)"]
    if header:
        out += [f"# {line}" for line in header.splitlines()]
    for c in classes:
        cmt = f"# {c.name}: {c.current_a:.3f} A design current on {c.layer}" + (f"; {c.note}" if c.note else "")
        out.append(cmt)
        out.append(f'(rule "{c.name} minimum track width"\n'
                   f"  (condition \"A.NetClass == '{c.name}'\")\n"
                   f"  (constraint track_width (min {_mm(c.width_m)}mm)))")
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- coupon board
def coupon_pcb(stackup, classes: list[NetClass], title: str = "c2o_pcb coupon",
               length_m: float = 40e-3, pitch_m: float = 6e-3) -> str:
    """A small board with one track and one via per net class, using the stack-up."""
    q = sexpr.q
    cu_names = stackup.kicad_layer_names()
    roles = [lay.role for lay in stackup.copper]
    layer_lines = []
    ids = [0] + list(range(1, len(cu_names) - 1)) + [31]
    for i, (nm, role) in zip(ids, zip(cu_names, roles)):
        layer_lines.append(f'    ({i} {q(nm)} {"power" if role == "plane" else "signal"})')
    layer_lines += ['    (36 "B.SilkS" user "B.Silkscreen")', '    (37 "F.SilkS" user "F.Silkscreen")',
                    '    (38 "B.Mask" user)', '    (39 "F.Mask" user)', '    (44 "Edge.Cuts" user)']
    # map tool layer names (from the stack-up file) to KiCad names
    name_map = {lay.name: k for lay, k in zip(stackup.copper, cu_names)}
    nets = sorted({n for c in classes for n in c.nets[:1]})
    net_id = {n: i + 1 for i, n in enumerate(nets)}
    w = (length_m + 20e-3)
    h = pitch_m * (len(classes) + 1) + 4e-3
    body = [f"(kicad_pcb (version {KICAD_PCB_VERSION}) (generator c2o_pcb)",
            f"  (general (thickness {stackup.thickness*1e3:.4f}))", '  (paper "A4")',
            f"  (title_block (title {q(title)}))", "  (layers", *layer_lines, "  )", "  (setup",
            stackup.kicad_stackup(), "    (pad_to_mask_clearance 0)",
            '    (pcbplotparams (layerselection 0x00010fc_ffffffff) (outputdirectory "fab/"))',
            "  )", '  (net 0 "")']
    body += [f"  (net {i} {q(n)})" for n, i in net_id.items()]
    body.append(f'  (gr_rect (start 0 0) (end {_mm(w)} {_mm(h)}) (layer "Edge.Cuts") (width 0.1))')
    for k, c in enumerate(classes):
        y = _mm((k + 1) * pitch_m + 2e-3)
        lay = name_map.get(c.layer, c.layer)
        net = c.nets[0]
        x0, x1 = 10.0, _mm(10e-3 + length_m)
        body.append(f"  (segment (start {x0} {y}) (end {x1} {y}) (width {_mm(c.width_m)}) "
                    f"(layer {q(lay)}) (net {net_id[net]}) (tstamp {uuid.uuid5(uuid.NAMESPACE_URL, c.name + 'seg')}))")
        body.append(f'  (via (at {x1} {y}) (size {_mm(c.via_diameter_m)}) (drill {_mm(c.via_drill_m)}) '
                    f'(layers "F.Cu" "B.Cu") (net {net_id[net]}) (tstamp {uuid.uuid5(uuid.NAMESPACE_URL, c.name + "via")}))')
        body.append(f'  (gr_text {q(c.name)} (at 5 {y}) (layer "F.SilkS") (tstamp {uuid.uuid5(uuid.NAMESPACE_URL, c.name + "txt")})\n'
                    "    (effects (font (size 1 1) (thickness 0.15))))")
    body.append(")")
    return "\n".join(body) + "\n"


# ---------------------------------------------------------------- reading boards
def board_tracks(text: str) -> list[dict]:
    """Tracks of a .kicad_pcb: [{net, width_m, layer, length_m}]. Net is the name; KiCad 6-8
    store a net number resolved through the board's (net n "name") table, KiCad 9-10 may store
    the name."""
    tree = sexpr.parse(text)
    names = {}
    for n in sexpr.find_all(tree, "net"):
        if len(n) >= 3:
            names[n[1]] = n[2]
    out = []
    for seg in sexpr.find_all(tree, "segment") + sexpr.find_all(tree, "arc"):
        start, end = sexpr.find(seg, "start"), sexpr.find(seg, "end")
        width = float(sexpr.find(seg, "width")[1])
        layer = sexpr.find(seg, "layer")[1]
        net = sexpr.find(seg, "net")
        nid = net[1] if net else "0"
        x0, y0, x1, y1 = float(start[1]), float(start[2]), float(end[1]), float(end[2])
        out.append({"net": names.get(nid, nid), "width_m": width * 1e-3, "layer": layer,
                    "length_m": ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 * 1e-3})
    return out


def check_tracks(text: str, classes: list[NetClass]) -> list[dict]:
    """Every track narrower than its net class's required width (a finding per net)."""
    req = {}
    for c in classes:
        for pat in c.nets:
            req[pat] = (c.width_m, c.name)

    def need(net):
        for pat, v in req.items():
            if pat == net or ("*" in pat and re.fullmatch(pat.replace("*", ".*"), net)):
                return v
        return None
    worst: dict[str, dict] = {}
    for t in board_tracks(text):
        r = need(t["net"])
        if r is None:
            continue
        if t["width_m"] < r[0] - 1e-9:
            w = worst.get(t["net"])
            if w is None or t["width_m"] < w["width_m"]:
                worst[t["net"]] = {"net": t["net"], "netclass": r[1], "width_m": t["width_m"],
                                   "required_m": r[0], "layer": t["layer"]}
    return list(worst.values())


# ---------------------------------------------------------------- kicad-cli
class KicadUnavailable(RuntimeError):
    pass


def cli_path() -> str | None:
    return external.which("kicad-cli")


def cli_version() -> tuple[int, int, int] | None:
    p = cli_path()
    if not p:
        return None
    import subprocess
    try:
        out = subprocess.run([p, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return None
    m = re.search(r"(\d+)\.(\d+)\.(\d+)", out)
    return tuple(int(x) for x in m.groups()) if m else None


def _need(major: int, what: str) -> tuple[int, int, int]:
    v = cli_version()
    if v is None:
        raise KicadUnavailable("kicad-cli not found on PATH (install KiCad 7 or later)")
    if v[0] < major:
        raise KicadUnavailable(f"{what} needs KiCad {major} or later; found {'.'.join(map(str, v))}")
    return v


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def export_fab(pcb: str | Path, out_dir: str | Path, layers: list[str] | None = None) -> dict:
    """Gerbers, Excellon drill and a CSV placement file from a .kicad_pcb (kicad-cli >= 7).

    Returns a manifest {program, version, files: {name: sha256}}. Nothing is written into the
    KiCad project; outputs go to ``out_dir``."""
    _need(7, "fabrication export")
    pcb = Path(pcb).resolve()
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    text = pcb.read_text(encoding="utf-8")
    if layers is None:
        tree = sexpr.parse(text)
        lays = sexpr.find(tree, "layers")
        layers = [x[1] for x in lays[1:] if isinstance(x, list) and len(x) > 2
                  and (x[1].endswith(".Cu") or x[1] in ("Edge.Cuts", "F.Mask", "B.Mask", "F.SilkS", "B.SilkS"))]
    runs = []
    r = external.run_external(["kicad-cli", "pcb", "export", "gerbers", "-o", str(out) + "/",
                               "--layers", ",".join(layers), str(pcb)], workdir=out)
    runs.append(r)
    r2 = external.run_external(["kicad-cli", "pcb", "export", "drill", "-o", str(out) + "/", str(pcb)],
                               workdir=out, version_args=None)
    runs.append(r2)
    pos = out / f"{pcb.stem}-pos.csv"
    r3 = external.run_external(["kicad-cli", "pcb", "export", "pos", "--format", "csv", "--units", "mm",
                                "-o", str(pos), str(pcb)], workdir=out, version_args=None)
    runs.append(r3)
    bad = [x for x in runs if not x.ok]
    if bad:
        raise RuntimeError("kicad-cli failed: " + "; ".join((x.stderr or x.stdout).strip()[:300] for x in bad))
    files = {p.name: sha256(p) for p in sorted(out.iterdir()) if p.is_file() and p.name != "manifest.json"}
    man = {"program": runs[0].program, "version": runs[0].version, "board": pcb.name,
           "board_sha256": sha256(pcb), "files": files}
    (out / "manifest.json").write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8")
    return man


def run_drc(pcb: str | Path, out_dir: str | Path) -> dict:
    """KiCad DRC report as JSON (kicad-cli >= 8)."""
    _need(8, "DRC")
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rep = out / "drc.json"
    r = external.run_external(["kicad-cli", "pcb", "drc", "--format", "json", "--severity-error",
                               "-o", str(rep), str(Path(pcb).resolve())], workdir=out)
    data = json.loads(rep.read_text(encoding="utf-8")) if rep.is_file() else {}
    return {"returncode": r.returncode, "version": r.version, "report": data}


def run_erc(sch: str | Path, out_dir: str | Path) -> dict:
    """KiCad ERC report as JSON (kicad-cli >= 8)."""
    _need(8, "ERC")
    out = Path(out_dir).resolve()
    out.mkdir(parents=True, exist_ok=True)
    rep = out / "erc.json"
    r = external.run_external(["kicad-cli", "sch", "erc", "--format", "json", "-o", str(rep),
                               str(Path(sch).resolve())], workdir=out)
    data = json.loads(rep.read_text(encoding="utf-8")) if rep.is_file() else {}
    return {"returncode": r.returncode, "version": r.version, "report": data}
