"""Minimal readers for the fabrication files kicad-cli writes (independent check).

``read_gerber`` understands the subset of RS-274X (Gerber X2) that KiCad emits for copper and
outline layers: ``%FS`` coordinate format, ``%MO`` units, ``%ADD`` circle/rectangle/obround
apertures, ``Dnn`` aperture selection, ``D01`` draw, ``D02`` move, ``D03`` flash and the
``%TO.N`` net attribute. It returns, per net, the widths of the round apertures used to draw
and the drawn length, so a test can confirm that the board KiCad plotted carries the track
widths the tool asked for. ``read_excellon`` returns the drill tools and hit counts.
Regions, arcs (G02/G03) and step-and-repeat are counted but not measured.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field


@dataclass
class GerberSummary:
    units: str
    apertures: dict[str, tuple[str, list[float]]]
    draws: dict[str, dict[float, float]] = field(default_factory=dict)   # net -> {width_m: length_m}
    flashes: dict[str, int] = field(default_factory=dict)
    file_function: str = ""
    extent_m: tuple[float, float, float, float] | None = None

    def widths(self, net: str) -> list[float]:
        return sorted(self.draws.get(net, {}))


def read_gerber(text: str) -> GerberSummary:
    fmt = re.search(r"%FSLAX(\d)(\d)Y(\d)(\d)\*%", text)
    if not fmt:
        raise ValueError("no %FSLA format statement")
    dec = int(fmt.group(2))
    unit = "mm" if "%MOMM*%" in text else "in"
    scale = (1e-3 if unit == "mm" else 25.4e-3) / 10 ** dec
    aps: dict[str, tuple[str, list[float]]] = {}
    for m in re.finditer(r"%ADD(\d+)([A-Za-z]+),([^*]*)\*%", text):
        mods = [float(x) * (1e-3 if unit == "mm" else 25.4e-3) for x in m.group(3).split("X") if x]
        aps["D" + m.group(1)] = (m.group(2), mods)
    ff = re.search(r"%TF\.FileFunction,([^*]*)\*%", text)
    s = GerberSummary(unit, aps, file_function=ff.group(1) if ff else "")
    cur_ap, net = None, ""
    x = y = 0.0
    xs, ys = [], []
    body = re.sub(r"%[^%]*%", lambda m: m.group(0) if m.group(0).startswith("%TO") or
                  m.group(0).startswith("%TD") else "", text)
    for tok in re.findall(r"%TO\.N,([^*]*)\*%|(%TD[^%]*%)|([^%*\n]+)\*", body):
        if tok[0]:
            net = tok[0].split(",")[0]
            continue
        if tok[1]:
            net = ""
            continue
        cmd = tok[2].strip()
        if re.fullmatch(r"(G54)?D(\d{2,})", cmd) and int(re.findall(r"D(\d+)", cmd)[0]) >= 10:
            cur_ap = "D" + re.findall(r"D(\d+)", cmd)[0]
            continue
        m = re.fullmatch(r"(?:G0?1)?(?:X([+-]?\d+))?(?:Y([+-]?\d+))?D0?([123])", cmd)
        if not m:
            continue
        nx = int(m.group(1)) * scale if m.group(1) is not None else x
        ny = int(m.group(2)) * scale if m.group(2) is not None else y
        op = m.group(3)
        if op == "1" and cur_ap and aps[cur_ap][0] == "C":
            wdt = round(aps[cur_ap][1][0], 9)
            d = s.draws.setdefault(net, {})
            d[wdt] = d.get(wdt, 0.0) + math.hypot(nx - x, ny - y)
        elif op == "3":
            s.flashes[net] = s.flashes.get(net, 0) + 1
        x, y = nx, ny
        xs.append(x); ys.append(y)
    if xs:
        s.extent_m = (min(xs), min(ys), max(xs), max(ys))
    return s


def read_excellon(text: str) -> dict[float, int]:
    """{drill diameter m: number of hits} of an Excellon file."""
    unit = 1e-3 if ("METRIC" in text or "M71" in text) else 25.4e-3
    tools: dict[str, float] = {}
    for m in re.finditer(r"^T(\d+)C([\d.]+)", text, re.M):
        tools["T" + m.group(1)] = float(m.group(2)) * unit
    hits: dict[float, int] = {}
    cur = None
    in_body = False
    for line in text.splitlines():
        line = line.strip()
        if line == "%":
            in_body = True
            continue
        if not in_body:
            continue
        m = re.fullmatch(r"T(\d+)", line)
        if m:
            cur = tools.get("T" + m.group(1))
            continue
        if cur is not None and line.startswith("X"):
            hits[round(cur, 9)] = hits.get(round(cur, 9), 0) + 1
    return hits
