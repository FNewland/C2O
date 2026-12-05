"""EOSAT-1 loader additions and suffix fixes of 2026-12-04."""
import math

import pytest

from c2o_core import eosat1


def test_c2o_core_suffix_fixes(cfg):
    v = cfg.get("subsystems/eps.yaml:array_losses.temp_coeff_per_c")
    assert v.v == pytest.approx(-0.002) and v.unit == "1/K"      # was 273.148 K
    v = cfg.get("subsystems/aocs.yaml:magnetorquers.desaturation.gain_per_s")
    assert v.v == pytest.approx(0.002) and v.unit == "1/s"       # was labelled s
    v = cfg.get("subsystems/aocs.yaml:reaction_wheels.max_speed_rpm")
    assert v.v == pytest.approx(5500 * 2 * math.pi / 60) and v.unit == "rad/s"
    v = cfg.get("subsystems/aocs.yaml:sensors.star_tracker.nea_cross_arcsec")
    assert v.v == pytest.approx(math.radians(6.0 / 3600)) and v.raw == 6.0
    v = cfg.get("subsystems/aocs.yaml:sensors.gyro.max_rate_dps")
    assert v.v == pytest.approx(math.radians(400.0)) and v.unit == "rad/s"
    v = cfg.get("subsystems/aocs.yaml:sensors.gyro.tempco_dps_per_k")
    assert v.unit == "rad/s/K"                                    # was read as kelvin
    v = cfg.get("subsystems/tcs.yaml:network.nodes.battery.capacitance_j_per_k")
    assert v.v == 540.0 and v.unit == "J/K"                       # raised UnitError
    v = cfg.get("subsystems/tcs.yaml:zones.fpa.capacitance_j_per_c")
    assert v.v == 100.0 and v.unit == "J/K"                       # was 373.15 K
    assert cfg.get("subsystems/tcs.yaml:network.stowed_wing_contact_w_per_k").unit == "W/K"
    assert cfg.get("simulation.yaml:tcs.environment.solar_flux_w_m2").unit == "W/m2"
    # only the denominator of "<x>_per_min" would match: returned as written
    v = cfg.get("subsystems/tcs.yaml:event_thresholds.thermal_runaway_rate_deg_per_min")
    assert v.v == 2.0 and v.unit == "" and v.raw_unit is None


def test_c2o_core_suffix_unit_table():
    assert eosat1.suffix_unit("temp_coeff_per_c") == ("1/K", "1/K")
    assert eosat1.suffix_unit("x_per_s") == ("1/s", "1/s")
    assert eosat1.suffix_unit("rate_deg_per_min") is None
    assert eosat1.suffix_unit("hk_background_mb_per_hour") is None
    assert eosat1.suffix_unit("initial_c") == ("degC", "K")       # unchanged
    assert eosat1.suffix_unit("image_size_mb") == ("MB", "bit")   # unchanged (decimal)


def test_c2o_core_data_volume_mib(cfg):
    ref = "subsystems/payload.yaml:image_size_mb"
    dec = cfg.get(ref)
    assert dec.v == pytest.approx(dec.raw * 8e6)                  # get(): decimal MB, as before
    mib = cfg.get_data_volume(ref)
    assert mib.v == pytest.approx(mib.raw * 8 * 2 ** 20) and mib.raw_unit == "MiB"
    assert cfg.get_data_volume(ref, binary=False).v == pytest.approx(dec.v)
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.get_data_volume("orbit.yaml:altitude_km")


def test_c2o_core_file_sha_and_provenance(cfg):
    sha = cfg.file_sha("orbit.yaml")
    assert sha == eosat1.git_blob_sha((cfg.root / "orbit.yaml").read_bytes())
    assert cfg.get("orbit.yaml:altitude_km").source.blob_sha == sha
    p = cfg.provenance("subsystems/tcs.yaml:network.nodes.battery.capacitance_j_per_k")
    assert p.file == "subsystems/tcs.yaml" and p.blob_sha == cfg.file_sha("subsystems/tcs.yaml")
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.file_sha("no_such.yaml")


def test_c2o_core_orbit_radius_and_period(cfg):
    o = cfg.orbit
    assert o.earth_radius_m == pytest.approx(6371.0e3)
    assert o.sources["earth_radius_m"].key == "earth_radius_km"
    assert o.period_s == pytest.approx(86400.0 / o.mean_motion_rev_day)
    # second route: two-body period at the TLE semi-major axis
    from c2o_core import orbit as ob
    a = ob.semi_major_axis_from_mean_motion(2 * math.pi * o.mean_motion_rev_day / 86400.0)
    assert ob.period(a) == pytest.approx(o.period_s, rel=1e-12)
    assert 94.0 < o.period_s / 60 < 95.0


def test_c2o_core_battery_view(cfg):
    b = cfg.eps.battery
    assert b.capacity_j == pytest.approx(100.0 * 3600) == cfg.eps.battery_capacity_j
    assert b.voltage_nom_v == 28.8 and b.soc_100_v == 33.6 and b.soc_0_v == 24.0
    assert b.internal_r_ohm == 0.05 and b.charge_efficiency == 0.94
    assert b.cv_taper_start == pytest.approx(0.90)
    assert b.capacity_ah == pytest.approx(100.0 / 28.8)
    # linear OCV midpoint is the nominal voltage (eps.yaml comment)
    assert (b.soc_0_v + b.soc_100_v) / 2 == pytest.approx(b.voltage_nom_v)
    assert b.sources["capacity_j"].key == "battery.capacity_wh"


def test_c2o_core_tcs_heaters_and_coatings(cfg):
    net = cfg.tcs_network
    assert net.heaters == {"battery": "battery", "obc": "obc", "thruster": "thruster"}  # unchanged
    hs = {h.name: h for h in net.heater_specs}
    assert hs["battery"].power_w == 8.0 and hs["battery"].node == "battery"
    assert hs["battery"].on_k == pytest.approx(278.15) and hs["battery"].off_k == pytest.approx(283.15)
    assert hs["obc"].on_k == pytest.approx(263.15) and hs["thruster"].off_k == pytest.approx(368.15)  # iodine reservoir 95 C
    assert len(net.surface_specs) == len(net.surfaces) == 10
    px = net.surface_specs[0]
    assert px.node == "panel_px" and px.normal == (1.0, 0.0, 0.0) and px.array_face == "px"
    assert px.alpha == pytest.approx(0.73 * 0.91 + 0.27 * 0.17)
    assert px.epsilon == pytest.approx(0.73 * 0.85 + 0.27 * 0.92)
    for s in net.surface_specs:
        assert s.fraction_sum == pytest.approx(1.0)
    back = [s for s in net.surface_specs if s.side == "back"][0]
    assert back.alpha == 0.75 and back.normal is None and back.wing == "py"
