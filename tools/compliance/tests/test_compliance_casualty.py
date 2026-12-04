"""Casualty area and expectation: geometry, energy, SpaceCDF screen as a second route."""
import math

import pytest

from c2o_compliance import casualty as cas


def test_cauchy_areas():
    a, _ = cas.mean_projected_area("sphere", radius=0.1)
    assert a == pytest.approx(math.pi * 0.01)
    a, geo = cas.mean_projected_area("sphere", mass=4 / 3 * math.pi * 1e-3 * 2700, density=2700)
    assert geo["radius_m"] == pytest.approx(0.1) and a == pytest.approx(math.pi * 0.01)
    a, _ = cas.mean_projected_area("box", edges=(0.2, 0.2, 0.2))
    assert a == pytest.approx(1.5 * 0.04)
    a, geo = cas.mean_projected_area("disc", mass=1e-9, density=7900, radius=0.05)
    assert a == pytest.approx(math.pi * 0.05 ** 2 / 2, rel=1e-6)          # thin disc: S/4 = pi r^2 / 2
    a, _ = cas.mean_projected_area("cylinder", radius=0.01, length=0.1)
    assert a == pytest.approx((2 * math.pi * 1e-4 + 2 * math.pi * 0.01 * 0.1) / 4)
    with pytest.raises(ValueError):
        cas.mean_projected_area("cone", radius=1)


def test_impact_energy_identity():
    m, a = 0.1, 0.00183
    v, ke = cas.impact_energy(m, a)
    assert ke == pytest.approx(m * m * cas.G0 / (1.225 * a), rel=1e-12)
    assert round(ke, 1) == 43.7                                            # L2 Chapter 8 flywheels


def test_casualty_area_and_expectation():
    frags = [cas.Fragment("a", 1.0, 0.01, n=2), cas.Fragment("light", 1e-4, 0.01)]
    dca, rows = cas.casualty_area(frags)
    assert rows[1]["counted"] is False
    assert dca == pytest.approx(2 * (0.6 + 0.1) ** 2)
    assert cas.casualty_expectation(dca, 16.0) == pytest.approx(dca * 16e-6)
    assert cas.fragment_casualty_area(0.0) == pytest.approx(0.36)
    # given impact energy (imported from a tool) overrides the terminal-speed estimate
    f = cas.Fragment("x", 1.0, 0.01, impact_energy_j=10.0)
    assert f.evaluate()["counted"] is False


def test_population_models(spacecdf_ok):
    d, _ = cas.population_density("world_mean")
    assert round(d, 2) == 16.08
    assert cas.population_density("spacecdf_band", 97.39)[0] == 14.0     # retrograde: 180 - 97.39 = 82.6 deg
    assert cas.population_density("spacecdf_band", 28.5)[0] == 25.0
    assert cas.population_density(12.5)[0] == 12.5
    with pytest.raises(ValueError):
        cas.population_density("moon")


def test_spacecdf_fragment_agrees(spacecdf_ok):
    """SpaceCDF's reentry_casualty is separate code; for its fragment the tool gives the same numbers."""
    out = cas.spacecdf_screen([{"name": "titanium tank", "mass_kg": 0.5, "quantity": 1}], 97.39)
    fr = [f for f in out["fragments"] if f["counted"]]
    assert fr, "SpaceCDF's rules should keep a titanium tank"
    f = fr[0]
    mine = cas.Fragment("t", f["piece_mass_kg"], f["piece_area_m2"], n=f["pieces"]).evaluate()
    assert mine["impact_energy_j"] == pytest.approx(f["impact_energy_j"], rel=2e-3)
    assert mine["casualty_area_m2"] == pytest.approx(f["dca_m2"], rel=1e-3)
    assert cas.casualty_expectation(out["dca_m2"], out["population_density_km2"]) == \
        pytest.approx(out["casualty_expectation"], rel=1e-3)
