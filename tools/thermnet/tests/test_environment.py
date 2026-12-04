"""Orbit heat loads: closed-form orbit averages, presets, array constant (books/S2 H1, H3; Ch. 2)."""
import math

import numpy as np
import pytest

from c2o_thermnet import benchcases as bc
from c2o_thermnet.environment import ArrayModel, Orbit, orbit_from_eosat1, orbit_loads, preset, presets

R, h = 6371e3, 513e3


def test_closed_form_orbit_averages():
    for beta in (-31.2, -20.8, 0.0, 40.0):
        b = math.radians(beta)
        assert bc.zenith_plate_sun_average(0.7, 0.1, 1361, b, h, R) == pytest.approx(
            0.7 * 1361 * 0.1 * math.cos(b) / math.pi, rel=1e-5)
        o = Orbit(h, R, 5600, b)
        side = 0.7 * 1361 * 0.1 * abs(math.sin(b)) * (1 - o.cylindrical_eclipse_fraction())
        assert bc.sun_side_plate_average(0.7, 0.1, 1361, b, h, R) == pytest.approx(side, rel=1e-3, abs=1e-12)
    assert bc.nadir_plate_ir(0.9, 0.1, 237, h, R) == pytest.approx(0.9 * 0.1 * 237 * (R / (R + h)) ** 2, rel=1e-12)


def test_eclipse_and_sunlit_fraction():
    o = Orbit(h, R, 5669.29, math.radians(-31.2), 3600)
    assert o.cylindrical_eclipse_fraction() == pytest.approx(0.3540, abs=5e-5)           # S2 H1
    assert 1 - o.lit().mean() == pytest.approx(o.cylindrical_eclipse_fraction(), abs=1 / 3600)
    o0 = Orbit(h, R, 5669.29, 0.0)
    assert o0.cylindrical_eclipse_fraction() == pytest.approx(math.asin(R / (R + h)) / math.pi)
    assert Orbit(h, R, 5669.29, math.radians(80)).cylindrical_eclipse_fraction() == 0.0
    oe = Orbit(h, R, 5669.29, 0.0, 720, eclipse_fraction=0.3222)
    assert 1 - oe.lit().mean() == pytest.approx(0.3222, abs=2 / 720)


def test_presets_and_sources():
    p = presets()
    assert (p["nominal"].S, p["nominal"].albedo, p["nominal"].olr) == (1361.0, 0.30, 237.0)
    assert (p["hot"].S, p["cold"].S) == (1414.0, 1322.0)
    assert p["tm90_hot"].olr == 244.0 and "TM-2001-211221" in p["tm90_hot"].source
    assert all(e.source for e in p.values())
    with pytest.raises(KeyError):
        preset("venus")


def test_array_constant_and_period(cfg):
    a = ArrayModel.from_eosat1(cfg)
    assert a.K == pytest.approx(291.2094, abs=1e-4)                  # S2 Ch. 2 / 3: 291.2 W/m2
    assert a.cell_areas["px"] == 0.060 and a.cell_areas["wing_py"] == pytest.approx(0.120)
    o = orbit_from_eosat1(cfg, 0.0)
    assert o.period / 60 == pytest.approx(94.49, abs=0.01) and o.r_earth == 6371e3


def test_tumble_uses_orientation_averages(net, cfg):
    o = orbit_from_eosat1(cfg, math.radians(-30.44), 360)
    L = orbit_loads(net, o, preset("cold"), "tumble")
    i = net.idx["panel_pz"]
    s = [x for x in net.surfaces if x.node == "panel_pz"][0]
    F = 0.5 * (1 - math.sqrt(1 - o.h_ratio ** 2))
    expect = (s.alpha * 1322 * s.area * 0.25 * L.lit + s.alpha * 1322 * 0.25 * F * s.area * o.albedo_cos()
              + s.eps * 218 * F * s.area)
    assert L.q_abs[:, i] == pytest.approx(expect, rel=1e-12)
    with pytest.raises(ValueError):
        orbit_loads(net, o, preset("cold"), "spin")


def test_extraction_is_the_array_power(net, cfg):
    o = orbit_from_eosat1(cfg, math.radians(-30.44), 720)
    a = ArrayModel.from_eosat1(cfg)
    L = orbit_loads(net, o, preset("nominal"), array=a)
    # the tracked wing fronts deliver K A cos(beta) in sunlight
    i = net.idx["wing_py"]
    lit = L.lit > 0
    assert L.q_el[lit, i] == pytest.approx(a.K * 0.120 * math.cos(math.radians(30.44)), rel=1e-9)
    assert L.q_el.mean(0).sum() == pytest.approx(50.1286, abs=1e-3)                     # S2 R12
