"""ORDEM 3.1 and plain-table readers; the imported route against the analytic route."""
import math

import numpy as np
import pytest

from mmod_testutil import DATA, H_D3, I_D3, S_D3, YEAR_D3, d3_env, write_synthetic_bfly
from c2o_mmod import ble, debris, importers, risk
from c2o_mmod._core import YEAR_S
from c2o_mmod.geometry import eosat1_surfaces


def _nasa(d):
    return debris.nasa90_stream_normal(d, H_D3, I_D3, YEAR_D3, S_D3)


def test_sizeflux_reader_on_user_guide_sample():
    """The first rows of ORDEM 3.1 User Guide Figure 3-1, typed in (tests/data)."""
    t = importers.read_ordem_sizeflux(DATA / "SIZEFLUX_SC_userguide_fig3-1.OUT")
    assert t.d_m[0] == pytest.approx(1.00e-5) and t.flux[0] * YEAR_S == pytest.approx(23.2)
    assert t.sigma_hi[-1] * YEAR_S == pytest.approx(0.400)
    assert t.kind == "stream_normal" and len(t.d_m) == 21


def test_bfly_reader_on_user_guide_sample():
    t = importers.read_ordem_bfly(DATA / "BFLY_SC_userguide_fig3-3.OUT")
    assert np.allclose(t.thresholds_m, [1e-5, 1e-4, 1e-3, 1e-2, 0.1, 1.0])
    assert len(t.az_lo_rad) == 16 and math.degrees(t.az_lo_rad[0]) == pytest.approx(-180)
    assert t.flux[0, 0] == pytest.approx(1.37e-4 * 180 / math.pi / YEAR_S)


def test_sizeflux_route_equals_analytic(tmp_path):
    tab = debris.FluxTable.from_nasa90(H_D3, I_D3, YEAR_D3, S_D3, d_min=1e-5, d_max=1.0, n=201)
    f = importers.write_sizeflux_like(tmp_path / "SIZEFLUX_SC.OUT", tab)
    back = importers.read_ordem_sizeflux(f)
    faces, wings, _ = eosat1_surfaces()
    wall = ble.Wall.of("al6061-t6", 1.5e-3)
    a = risk.body_risk(faces, wall, d3_env(), 2 * YEAR_S)
    b = risk.body_risk(faces, wall, d3_env(debris_model=back), 2 * YEAR_S)
    assert b.n_debris == pytest.approx(a.n_debris, rel=5e-3)          # 3-figure file values + interpolation
    assert b.n_met == pytest.approx(a.n_met, rel=1e-12)


def test_bfly_route_against_analytic(tmp_path):
    """Directional table with uniform +-90 deg azimuth: same physics as D3's assumption, but the size
    dependence is interpolated (log-log) across decade thresholds; for NASA-90 that costs 0.05 %."""
    f = write_synthetic_bfly(tmp_path / "BFLY_SC.OUT", _nasa)
    t = importers.read_ordem_bfly(f)
    assert t.total() == pytest.approx([_nasa(d) for d in t.thresholds_m], rel=1e-5)
    faces, _, _ = eosat1_surfaces()
    wall = ble.Wall.of("al6061-t6", 1.5e-3)
    a = risk.body_risk(faces, wall, d3_env(), 2 * YEAR_S)
    b = risk.body_risk(faces, wall, d3_env(debris_model=t), 2 * YEAR_S)
    assert b.faces["-X"]["debris"] == 0.0
    assert b.faces["+Y"]["debris"] == pytest.approx(b.faces["-Y"]["debris"], rel=1e-9)
    assert b.n_debris == pytest.approx(a.n_debris, rel=0.01)
    # a decade-spaced table that is an exact power law is reproduced exactly
    pl = lambda d: 1e-9 * (d / 1e-3) ** -2.5          # noqa: E731
    g = importers.read_ordem_bfly(write_synthetic_bfly(tmp_path / "pl.OUT", pl))
    tab = debris.FluxTable(np.logspace(-5, 0, 51), pl(np.logspace(-5, 0, 51)))
    c = risk.body_risk(faces, wall, d3_env(debris_model=g), 2 * YEAR_S)
    d = risk.body_risk(faces, wall, d3_env(debris_model=tab), 2 * YEAR_S)
    assert c.n_debris == pytest.approx(d.n_debris, rel=0.01)


def test_generic_table_and_errors(tmp_path):
    p = tmp_path / "master_like.txt"
    p.write_text("# diameter [cm]  total flux [1/m2/yr]\n0.01 3.0\n0.1 0.01\n1.0 4e-5\n", encoding="utf-8")
    t = importers.read_table(p, diameter_unit="cm", flux_per="yr", kind="tumbling")
    assert t.d_m[0] == pytest.approx(1e-4) and t.stream_normal(1e-3) * YEAR_S == pytest.approx(0.04)
    bad = tmp_path / "bad.OUT"
    bad.write_text("nothing here\n", encoding="utf-8")
    with pytest.raises(importers.ImportFormatError):
        importers.read_ordem_sizeflux(bad)
    with pytest.raises(importers.ImportFormatError):
        importers.read_ordem_bfly(bad)
    with pytest.raises(importers.ImportFormatError):
        importers.read_table(bad)
