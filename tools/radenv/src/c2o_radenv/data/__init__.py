"""Shipped data tables with SHA-256 checksums (TOOL_MAP principle 9).

``MANIFEST.yaml`` (schema ``c2o.data_manifest/1``, the c2o_core layout) lists
every table: file, columns, source, licence, sha256, and for generated tables
the generator. :func:`table` refuses a file whose checksum does not match.
Nothing is fetched at run time. :func:`refresh` regenerates a generated table
on explicit request (``c2o-radenv data refresh NAME``); the IRBEM-generated
tables need the optional ``irbem`` extra.

c2o_core.data only reads its own manifest, so this module repeats its small
loader for the tool's own directory (noted for c2o_core in the README).
"""
from __future__ import annotations

import csv
import hashlib
import importlib
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import yaml

DATA_DIR = Path(__file__).resolve().parent
MANIFEST = DATA_DIR / "MANIFEST.yaml"


class ChecksumError(RuntimeError):
    pass


def sha256_file(path: str | Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def manifest() -> dict:
    doc = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    if doc.get("schema") != "c2o.data_manifest/1":
        raise ValueError("MANIFEST.yaml must start with schema: c2o.data_manifest/1")
    return doc.get("tables") or {}


def entry(name: str) -> dict:
    m = manifest()
    if name not in m:
        raise KeyError(f"no shipped table {name!r}; known: {sorted(m)}")
    return m[name]


def path_of(name: str) -> Path:
    return DATA_DIR / entry(name)["file"]


def verify(name: str) -> bool:
    return sha256_file(path_of(name)) == entry(name)["sha256"]


def verify_all() -> dict[str, bool]:
    return {n: verify(n) for n in manifest()}


def _checked(name: str) -> Path:
    p = path_of(name)
    got = sha256_file(p)
    if got != entry(name)["sha256"]:
        raise ChecksumError(f"{name}: sha256 {got} does not match MANIFEST.yaml")
    return p


@lru_cache(maxsize=None)
def table(name: str) -> np.ndarray:
    """Numeric CSV table (``#`` comments) after the SHA-256 check."""
    return np.loadtxt(_checked(name), delimiter=",", comments="#", ndmin=2)


@lru_cache(maxsize=None)
def yaml_doc(name: str) -> dict:
    return yaml.safe_load(_checked(name).read_text(encoding="utf-8"))


def columns(name: str) -> list[str]:
    return list(entry(name).get("columns", []))


def refresh(name: str) -> str:
    """Regenerate a generated table and return its new SHA-256 (manifest not edited)."""
    e = entry(name)
    gen = e.get("generator")
    if not gen:
        raise ValueError(f"{name} is source data, not generated; refresh it by hand from {e.get('source')}")
    mod, _, attr = gen.partition(":")
    getattr(importlib.import_module(mod), attr)(DATA_DIR / e["file"])
    table.cache_clear()
    return sha256_file(DATA_DIR / e["file"])


# ---------------------------------------------------------------- NIST STAR conversion
_NUM = re.compile(r"\d\.\d{3}E[+-]\d{2}")


def nist_star_rows(html: str) -> list[list[float]]:
    """Rows of a NIST PSTAR/ESTAR/ASTAR HTML text output (first column x.xxxE+xx)."""
    out = []
    for line in html.replace("<br>", "\n").splitlines():
        parts = line.split()
        if len(parts) >= 5 and _NUM.fullmatch(parts[0]):
            try:
                out.append([float(p) for p in parts])
            except ValueError:
                pass
    return out


def nist_xray_rows(html: str) -> list[list[float]]:
    """(E MeV, mu/rho, mu_en/rho) rows of a NIST X-ray attenuation table (edges dropped)."""
    nums = re.findall(r"\d\.\d+E[-+]\d\d", re.sub(r"<[^>]*>", " ", html))
    a = [float(x) for x in nums]
    rows = [a[i:i + 3] for i in range(0, len(a) // 3 * 3, 3)]
    out, last = [], -1.0
    for r in rows:
        if r[0] > last:
            out.append(r)
            last = r[0]
    return out


def convert_nist(src_dir: str | Path, out_dir: str | Path = DATA_DIR) -> list[Path]:
    """Developer step: NIST web-program HTML outputs -> CSV tables in data/.

    ``src_dir`` holds files named ``pstar_013.html`` (program_material-id), as
    cached by books/D3-space-environment/analysis/data/nist/.
    """
    src_dir, out_dir = Path(src_dir), Path(out_dir)
    heads = {"pstar": "T_MeV,S_el,S_nuc,S_tot,R_csda_g_cm2,R_proj_g_cm2,detour",
             "astar": "T_MeV,S_el,S_nuc,S_tot,R_csda_g_cm2,R_proj_g_cm2,detour",
             "estar": "T_MeV,S_col,S_rad,S_tot,R_csda_g_cm2,rad_yield,density_effect"}
    written = []
    for p in sorted(src_dir.glob("*star_*.html")):
        prog, mid = p.stem.split("_")
        rows = nist_star_rows(p.read_text(encoding="utf-8", errors="replace"))
        out = out_dir / f"nist_{prog}_{mid}.csv"
        with out.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# NIST {prog.upper()} material {mid}; stopping powers MeV cm2/g; converted from "
                     f"the NIST web program output {p.name}\n# {heads[prog]}\n")
            w = csv.writer(fh, lineterminator="\n")
            for r in rows:
                w.writerow([f"{x:.4g}" for x in r])
        written.append(out)
    for p in sorted(src_dir.glob("xray_z*.html")):
        rows = nist_xray_rows(p.read_text(encoding="utf-8", errors="replace"))
        out = out_dir / f"nist_{p.stem}.csv"
        with out.open("w", encoding="utf-8", newline="\n") as fh:
            fh.write(f"# NIST X-ray mass attenuation / energy-absorption, {p.stem}; converted from {p.name}\n"
                     "# E_MeV,mu_rho_cm2_g,mu_en_rho_cm2_g\n")
            for r in rows:
                fh.write(f"{r[0]:.5E},{r[1]:.4g},{r[2]:.4g}\n")
        written.append(out)
    return written


# ---------------------------------------------------------------- generated (IRBEM) tables
def generate_eosat1_trapped(path: Path) -> None:
    """AP-8/AE-8 orbit averages for the EOSAT-1 TLE (needs the irbem extra)."""
    from ..irbem import eosat1_trapped_table
    eosat1_trapped_table(path)


def generate_eosat1_lshell(path: Path) -> None:
    from ..irbem import eosat1_lshell_table
    eosat1_lshell_table(path)


def generate_eosat1_shieldose2(path: Path) -> None:
    from ..irbem import eosat1_shieldose2_table
    eosat1_shieldose2_table(path)
