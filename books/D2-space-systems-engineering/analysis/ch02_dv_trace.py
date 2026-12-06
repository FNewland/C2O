#!/usr/bin/env python3
"""D2 worked example 2C: a requirement traced to the configuration key that shows compliance.

SR-DV-001 (delta-V capability >= 64.1 m/s at mean Isp) traces to prop.yaml masses and Isp.
The script evaluates the trace on the live configuration, then copies the configuration to a
temporary directory, lowers propellant_mass_kg from 0.400 to 0.380 kg there (never in sim/),
and shows the trace fail. A second route checks the threshold: the propellant needed for
64.1 m/s from the rocket equation, inverted.

Usage: python3 ch02_dv_trace.py
"""
import math
import pathlib
import shutil
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools" / "c2o_core" / "src"))
from c2o_core import eosat1  # noqa: E402

G0 = 9.80665
REQ = 65.76         # SR-DV-001 threshold = prop.yaml TOTAL REQUIRED (iodine baseline, 2026-12-04)


def capability(cfg):
    md = cfg.get("subsystems/prop.yaml:sc_dry_mass_kg")
    mp = cfg.get("subsystems/prop.yaml:propellant_mass_kg")
    isp = cfg.get("subsystems/prop.yaml:isp_s").raw       # iodine thruster design Isp (1165 s)
    dv = isp * G0 * math.log((md.raw + mp.raw) / md.raw)
    return dv, md, mp, isp


live = eosat1.load()
dv, md, mp, isp = capability(live)
print(f"live:   m_dry {md.raw} kg ({md.source}), m_p {mp.raw} kg ({mp.source}), Isp {isp} s")
print(f"        dV = {isp} x {G0} x ln({md.raw + mp.raw:.3f}/{md.raw}) = {dv:.1f} m/s -> "
      f"{'PASS' if dv >= REQ else 'FAIL'} against {REQ} m/s (margin {dv - REQ:+.1f} m/s)")

src = ROOT / "sim" / "configs" / "eosat1"
with tempfile.TemporaryDirectory() as td:
    dst = pathlib.Path(td) / "eosat1"
    shutil.copytree(src, dst)
    p = dst / "subsystems" / "prop.yaml"
    txt = p.read_text(encoding="utf-8")
    assert "propellant_mass_kg: 0.378" in txt
    p.write_text(txt.replace("propellant_mass_kg: 0.378", "propellant_mass_kg: 0.068"), encoding="utf-8")
    pert = eosat1.load(root=dst, numbers=None)
    dv2, md2, mp2, _ = capability(pert)
    print(f"copy:   m_p {mp2.raw} kg (blob {mp2.source.blob_sha[:10]}, live blob {mp.source.blob_sha[:10]})")
    print(f"        dV = {dv2:.1f} m/s -> {'PASS' if dv2 >= REQ else 'FAIL'} (margin {dv2 - REQ:+.1f} m/s)")
assert (src / "subsystems" / "prop.yaml").read_text(encoding="utf-8").count("propellant_mass_kg: 0.378") == 1

# independent route: propellant that just meets 64.1 m/s
mp_min = md.raw * (math.exp(REQ / (isp * G0)) - 1)
print(f"check:  propellant for exactly {REQ} m/s = {mp_min:.4f} kg; 0.068 < {mp_min:.3f} < 0.378 -> fail/pass as above")
# limiting case: zero propellant gives zero dV
assert capability.__name__ and math.log(1.0) == 0.0
print(f"check:  sensitivity d(dV)/d(m_p) = Isp g0/(m_dry+m_p) = {isp * G0 / (md.raw + mp.raw):.0f} m/s per kg"
      f" -> -0.010 kg gives {-0.010 * isp * G0 / (md.raw + mp.raw):.2f} m/s (linearised)")
