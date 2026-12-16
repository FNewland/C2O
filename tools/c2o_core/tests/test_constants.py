"""Constants: values, sources, and agreement with SpaceCDF (MIT) by parsing its files as text.

The GPL simulator's Python files are not read (TOOL_MAP principle 8; only its YAML).
"""
import math
import re

import pytest

from c2o_core import constants as c


def test_every_constant_has_a_source_and_unit():
    tab = c.table()
    assert len(tab) >= 15
    for k in tab:
        assert k.source and k.unit and k.name


def test_exact_si_values():
    assert c.C_LIGHT == 299792458.0
    assert c.K_BOLTZMANN == 1.380649e-23
    assert c.H_PLANCK == 6.62607015e-34
    assert c.G0 == 9.80665
    assert c.AU == 149597870700.0


def test_sigma_from_defining_constants():
    # sigma = 2 pi^5 k^4 / (15 h^3 c^2): independent route to the CODATA 2018 value
    sigma = 2 * math.pi ** 5 * c.K_BOLTZMANN ** 4 / (15 * c.H_PLANCK ** 3 * c.C_LIGHT ** 2)
    assert sigma == pytest.approx(c.SIGMA_SB, rel=1e-9)


def test_geodesy():
    assert c.MU_EARTH == 3.986004418e14
    assert c.R_EARTH_EQ == 6378137.0
    assert 1 / c.F_EARTH == pytest.approx(298.257223563)
    assert c.R_EARTH_POLAR == pytest.approx(6356752.314245, abs=1e-3)   # WGS-84 b
    # IUGG R1 = (2a + b)/3
    assert (2 * c.R_EARTH_EQ + c.R_EARTH_POLAR) / 3 == pytest.approx(c.R_EARTH_MEAN, abs=0.1)
    # J_n = -sqrt(2n+1) Cbar_n0 from the EGM96 normalised coefficients
    assert c.J2 == pytest.approx(math.sqrt(5) * 4.84165371736e-4, rel=1e-8)
    assert c.J3 == pytest.approx(-math.sqrt(7) * 9.57254173792e-7, rel=1e-8)
    assert c.J4 == pytest.approx(-3 * 5.39873863789e-7, rel=1e-8)


def test_sso_node_rate_is_09856_deg_per_day():
    assert math.degrees(c.SSO_NODE_RATE) * 86400 == pytest.approx(0.985647, abs=1e-6)


def test_solar_constant():
    assert c.SOLAR_CONSTANT_1AU == 1361.0
    assert "IAU 2015" in c.SOLAR_CONSTANT_1AU.source


def _num(path, name):
    text = path.read_text(encoding="utf-8")
    m = re.search(rf"^{name}\s*=\s*([0-9.eE+-]+)", text, re.M)
    assert m, f"{name} not found in {path}"
    return float(m.group(1))


def test_agrees_with_spacecdf(repo):
    phys = repo / "design/packages/spacecdf-common/src/spacecdf_common/physics"
    srv = repo / "design/packages/spacecdf-server/src/spacecdf_server/services"
    if not phys.is_dir():
        pytest.skip("SpaceCDF not in this checkout")
    assert _num(phys / "orbit.py", "MU_EARTH") == c.MU_EARTH
    assert _num(phys / "orbit.py", "C_LIGHT") == c.C_LIGHT
    assert _num(phys / "orbit.py", "AU_KM") * 1e3 == c.AU
    assert _num(phys / "thermal.py", "STEFAN_BOLTZMANN") == c.SIGMA_SB
    assert _num(srv / "ground_scheduler.py", "J2") == c.J2
    # since December 2026 SpaceCDF has one Earth radius (physics/constants.py, WGS-84 a) and the
    # scheduler takes it from there instead of writing the number again
    shared = re.search(r"^R_EARTH_KM\s*(?::\s*float)?\s*=\s*([0-9.eE+-]+)", (phys / "constants.py").read_text(encoding="utf-8"), re.M)
    assert shared and float(shared.group(1)) * 1e3 == c.R_EARTH_EQ
    assert re.search(r"^J2_RE\s*=\s*_RE_SHARED_KM\b", (srv / "ground_scheduler.py").read_text(encoding="utf-8"), re.M)
    assert _num(srv / "ground_scheduler.py", "J2_MU") * 1e9 == pytest.approx(c.MU_EARTH, rel=1e-15)
    # SpaceCDF physics/orbit.py rounds J2 to 1.08263e-3 (difference 3e-9, documented)
    assert _num(phys / "orbit.py", "J2") == pytest.approx(c.J2, abs=5e-9)


def test_eosat1_yaml_earth_radius_is_mean_radius(cfg):
    # orbit.yaml earth_radius_km 6371.0 is the rounded mean radius, not WGS-84 a
    v = cfg.get("orbit.yaml:earth_radius_km")
    assert v.v == pytest.approx(c.R_EARTH_MEAN, abs=10.0)
