"""Readers for flux tables produced by the user's own ORDEM, MASTER or MEM runs.

Neither model can be redistributed (NASA software usage agreement; ESA licence
through the Space Debris User Portal), so the tool only reads output files.

* ORDEM 3.1 ``SIZEFLUX_SC.OUT``: 12 header lines, then columns size (m), flux
  (#/m^2/yr, cross-sectional area flux), -sigma, +sigma (Vavrin et al., ORDEM 3.1
  Software User Guide, 2019, section 3.2.1.1 and Figure 3-1).
* ORDEM 3.1 ``BFLY_SC.OUT``: 12 header lines, a column header ``Az 1 Az 2 >10um
  >100um >1mm >1cm >10cm >1m``, two lines of column minima and maxima, then
  azimuth bins (deg, positive to starboard of the velocity vector) and the flux
  per threshold in #/m^2/yr/deg (section 3.2.1.3 and Figure 3-3).
* Any other model (MASTER-8, MEM 3, a spreadsheet export): a whitespace or comma
  separated table with ``#`` comments; the case file names the diameter and flux
  columns and their units. MASTER-8 output layouts were not available to check
  in this pass, so no MASTER-specific reader is offered.

The readers were written from the user-guide figures, not from a file produced
by ORDEM: test fixtures in ``tests/data`` are synthetic files in that layout.
"""
from __future__ import annotations

import math
import re
from pathlib import Path

import numpy as np

from ._core import YEAR_S, units
from .debris import DirectionalTable, FluxTable

_NUM = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")
_THR = re.compile(r"^>\s*([0-9.]+)\s*(um|µm|mm|cm|m)$")


class ImportFormatError(ValueError):
    pass


def _numeric_rows(lines):
    for ln in lines:
        parts = ln.replace(",", " ").split()
        if parts and all(_NUM.match(p) for p in parts):
            yield [float(p) for p in parts]


def read_ordem_sizeflux(path: str | Path) -> FluxTable:
    """ORDEM 3.1 SIZEFLUX_SC.OUT -> stream-normal FluxTable (m, m^-2 s^-1)."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    head = "\n".join(lines[:12])
    if "ORDEM" not in head or not any("Size" in ln for ln in lines[:14]):
        raise ImportFormatError(f"{path}: not an ORDEM SIZEFLUX_SC.OUT file (no ORDEM / Size header)")
    rows = [r for r in _numeric_rows(lines[12:]) if len(r) >= 2]
    if len(rows) < 2:
        raise ImportFormatError(f"{path}: fewer than two data rows")
    a = np.array([r[:4] + [math.nan] * (4 - len(r[:4])) for r in rows])
    meta = {"header": lines[:3], "file": str(path)}
    return FluxTable(a[:, 0], a[:, 1] / YEAR_S, "stream_normal", f"ORDEM 3.1 SIZEFLUX_SC.OUT ({Path(path).name})",
                     a[:, 2] / YEAR_S, a[:, 3] / YEAR_S, meta)


def _threshold_m(label: str) -> float:
    m = _THR.match(label.strip())
    if not m:
        raise ImportFormatError(f"cannot read size threshold {label!r}")
    return units.parse(f"{m.group(1)} {m.group(2)}", "length")


def read_ordem_bfly(path: str | Path) -> DirectionalTable:
    """ORDEM 3.1 BFLY_SC.OUT -> DirectionalTable (flux per m^2 per s per rad)."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    hdr_i = next((i for i, ln in enumerate(lines) if ln.strip().startswith("Az")), None)
    if hdr_i is None or "ORDEM" not in "\n".join(lines[:3]):
        raise ImportFormatError(f"{path}: not an ORDEM BFLY_SC.OUT file (no ORDEM / Az header)")
    labels = re.findall(r">\s*[0-9.]+\s*(?:um|µm|mm|cm|m)\b", lines[hdr_i])
    if not labels:
        raise ImportFormatError(f"{path}: no size-threshold columns in the header")
    thr = np.array([_threshold_m(x.replace(" ", "")) for x in labels])
    rows = [r for r in _numeric_rows(lines[hdr_i + 1:]) if len(r) == 2 + len(thr)]
    if not rows:
        raise ImportFormatError(f"{path}: no azimuth rows")
    a = np.array(rows)
    per_rad = 180.0 / math.pi / YEAR_S
    order = np.argsort(thr)
    return DirectionalTable(np.radians(a[:, 0]), np.radians(a[:, 1]), thr[order], a[:, 2:][:, order] * per_rad,
                            f"ORDEM 3.1 BFLY_SC.OUT ({Path(path).name})", {"header": lines[:3], "file": str(path)})


def read_table(path: str | Path, diameter_col: int = 0, flux_col: int = 1, diameter_unit: str = "m",
               flux_per: str = "yr", kind: str = "stream_normal", source: str = "") -> FluxTable:
    """Generic cumulative-flux table: ``#`` comments, numeric rows, columns chosen by index.

    ``flux_per``: the time unit of the flux column (``yr``, ``d``, ``s``); the area
    unit must be m^2. ``kind``: ``stream_normal`` or ``tumbling``."""
    lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
    rows = [r for r in _numeric_rows(ln for ln in lines if not ln.lstrip().startswith("#"))
            if len(r) > max(diameter_col, flux_col)]
    if len(rows) < 2:
        raise ImportFormatError(f"{path}: fewer than two numeric rows")
    a = np.array([[r[diameter_col], r[flux_col]] for r in rows])
    order = np.argsort(a[:, 0])
    d = a[order, 0] * units.parse(f"1 {diameter_unit}", "length")
    f = a[order, 1] / units.parse(f"1 {flux_per}", "time")
    return FluxTable(d, f, kind, source or f"table {Path(path).name}")


def write_sizeflux_like(path: str | Path, table: FluxTable, title: str = "SYNTHETIC") -> Path:
    """Write a FluxTable in the SIZEFLUX_SC.OUT layout (used to make test fixtures)."""
    out = [f"ORDEM 3.1  -  {title} (not produced by ORDEM)", "Debris Flux (#/m^2/yr)",
           " synthetic fixture", "*", "*", "*", "*", "*", "*", "*", " Size (m)   Flux       -Sigma     +Sigma",
           " --------   --------   --------   --------"]
    for d, f in zip(table.d_m, np.asarray(table.stream_normal(table.d_m)) * YEAR_S):
        out.append(f" {d:.2E}   {f:.2E}   {0.0:.2E}   {0.0:.2E}")
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")
    return Path(path)
