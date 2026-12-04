"""Published g_rms values (GEVS, SpaceX RPUG), closed forms, and the benchmark files."""
import math

import numpy as np
import pytest

from c2o_core import bench

from testlevels_testutil import BENCH
from c2o_testlevels.psd import PSD, grms_breakpoints, grms_flat, grms_plateau
from c2o_testlevels.vibration import generalized, workmanship


@pytest.mark.parametrize("path", sorted(BENCH.glob("*.yaml")), ids=lambda p: p.stem)
def test_benchmark_file(path):
    r = bench.Benchmark.from_yaml(path).run()
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"


def test_gevs_tables_from_standard_file():
    assert round(workmanship().grms(), 1) == 6.8             # Table 2.4-4
    assert round(generalized("qualification").grms(), 1) == 14.1   # Table 2.4-3
    assert round(generalized("acceptance").grms(), 1) == 10.0
    # GEVS writes its qual/acceptance gap as x2 on the ASD: exactly sqrt 2 in g_rms
    assert generalized("qualification").grms() / generalized("acceptance").grms() == pytest.approx(math.sqrt(2))


def test_gevs_mass_attenuation_not_silently_applied():
    with pytest.raises(NotImplementedError):
        generalized("qualification", mass_kg=40.0)


def test_spacex_mpe(spx):
    assert spx.grms() == pytest.approx(5.57, abs=0.005)
    assert spx.grms() == pytest.approx(spx.grms_numeric(), rel=1e-8)
    # segment table sums to the total (books/S1 WE 2.2 hand calculation)
    assert sum(r["mean_square_g2"] for r in spx.segment_table()) == pytest.approx(spx.grms() ** 2)
    # n = -2 hand check of the 925-2000 Hz segment (S1 WE 2.2): within 0.5 %
    seg5 = spx.segment_table()[4]["mean_square_g2"]
    assert seg5 == pytest.approx(0.03 * 925 * (1 - 925 / 2000), rel=5e-3)


def test_flat_and_sloped_closed_forms():
    assert grms_breakpoints([20, 2000], [0.04, 0.04]) == pytest.approx(grms_flat(0.04, 20, 2000))
    # S1 Ch. 2 problem 2: 0.02 flat 20-1000 Hz, -6 dB/oct to 2000 Hz
    p = PSD.from_slopes(20, 0.02, [(1000, None, 0.02), (2000, -6.0, None)])
    n = -6.0 / (10 * math.log10(2))
    exact = math.sqrt(0.02 * 980 + 0.02 * 1000 / (n + 1) * (2 ** (n + 1) - 1))
    assert p.grms() == pytest.approx(exact, rel=1e-12)


def test_displacement_and_velocity_closed_form_flat():
    p, f1, f2, g0 = 0.04, 20.0, 2000.0, 9.80665
    d = math.sqrt(p * g0 ** 2 / (2 * math.pi) ** 4 * (f1 ** -3 - f2 ** -3) / 3)   # books/V1 ch04
    v = math.sqrt(p * g0 ** 2 / (2 * math.pi) ** 2 * (1 / f1 - 1 / f2))
    psd = PSD.flat(p, f1, f2)
    assert psd.displacement_rms() == pytest.approx(d, rel=1e-12)
    assert psd.velocity_rms() == pytest.approx(v, rel=1e-12)


def test_plateau_and_breakpoint_routes_agree():
    a = grms_plateau(80, 0.04, 500, 20, 2000, 3.0, -3.0)
    b = grms_breakpoints([20, 80, 500, 2000], [0.01, 0.04, 0.04, 0.01])
    assert a == pytest.approx(b, rel=2e-3)
