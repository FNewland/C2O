import math
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from c2o_core import eosat1

PKG = Path(__file__).resolve().parents[1]
EXAMPLE_EXT = PKG / "examples" / "eosat1" / "eosat1_extensions.example.yaml"


def test_required_values(cfg):
    o = cfg.orbit
    assert o.alt_mean_m == 513000.0
    assert math.degrees(o.inc_rad) == pytest.approx(97.39, abs=1e-12)
    p = cfg.prop
    assert p.dry_mass_kg == 12.0
    # iodine thruster since 2026-12 (docs/compliance/EOSAT1_IODINE_BASELINE.md)
    assert p.propellant_kg == pytest.approx(0.378)
    assert p.wet_mass_kg == pytest.approx(12.378)
    assert p.thrust_n == pytest.approx(0.8e-3) and p.isp_s == 1165.0
    assert p.isp_bol_s == p.isp_eol_s == p.isp_s
    assert cfg.mass_properties.mass_kg == 12.0


def test_value_provenance_and_units(cfg):
    v = cfg.get("orbit.yaml:altitude_km")
    assert (v.v, v.unit, v.raw, v.raw_unit, v.tag) == (513000.0, "m", 513.0, "km", "config")
    assert v.source.file == "orbit.yaml" and v.source.key == "altitude_km"
    assert len(v.source.blob_sha) == 40
    b = cfg.get("subsystems/eps.yaml:battery.capacity_wh")
    assert b.v == 360000.0 and b.unit == "J" and b.raw == 100.0
    t = cfg.get("subsystems/payload.yaml:fpa_cooler_target_c")
    assert t.v == pytest.approx(258.15) and t.unit == "K"
    i = cfg.get("subsystems/aocs.yaml:mass_properties.inertia_kgm2")
    assert i.v[0][0] == 0.180
    st = cfg.get("orbit.yaml:ground_stations.Svalbard.lat_deg")
    assert st.raw == 78.2297
    assert cfg.get("orbit.yaml:ground_stations[0].name").raw == "Iqaluit"
    db = cfg.get("subsystems/ttc.yaml:eirp_dbw")
    assert db.v == 3.0 and db.unit == ""          # decibel names are not converted


def test_blob_sha_matches_git(cfg, repo):
    if shutil.which("git") is None:
        pytest.skip("git not available")
    path = cfg.root / "orbit.yaml"
    r = subprocess.run(["git", "hash-object", str(path)], capture_output=True, text=True)
    if r.returncode != 0:
        pytest.skip("git hash-object failed")
    assert cfg.get("orbit.yaml:altitude_km").source.blob_sha == r.stdout.strip()


def test_unknown_keys_refused(cfg):
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.get("orbit.yaml:altitude_kilometres")
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.get("nonexistent.yaml:x")
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.get("../../README.md:x")
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.get("orbit.yaml")                       # no key path


def test_typed_views(cfg):
    o = cfg.orbit
    assert len(o.stations) == 5 and o.stations[0].name == "Iqaluit"
    assert o.mean_motion_rev_day == 15.24
    assert math.degrees(o.raan_rad) == pytest.approx(120.0)
    assert o.epoch.isoformat().startswith("2026-08-20T12:00:00")
    assert 9.5 < o.ltan_h < 10.5                    # orbit.yaml: LTAN ~10:00
    assert o.sources["alt_mean_m"].key == "altitude_km"
    assert cfg.eps.battery_capacity_j == 360000.0
    assert cfg.eps.panel_areas_m2["wing_py_area"] == 0.120
    net = cfg.tcs_network
    assert len(net.nodes) == 16
    caps = {n.name: n.capacitance_j_per_k for n in net.nodes}
    assert caps["structure"] == pytest.approx(3.2 * 896)
    assert caps["prop"] == 600.0      # iodine thruster body (2026-12)
    assert cfg.geometry.bus_size_m == (0.100, 0.226, 0.366)
    pl = cfg.payload
    assert pl.pixels_across_track == 8192 and pl.focal_length_m == pytest.approx(0.0845)
    assert cfg.ttc.dl_freq_hz == 2.2e9


def test_numbers_json(cfg):
    if cfg.numbers_path is None:
        pytest.skip("O1 numbers.json not found")
    v = cfg.number("Inclination (declared)")
    assert v.v == 97.39 and v.tag == "numbers.json"


def test_consistency_has_no_errors(cfg):
    findings = cfg.check_consistency()
    errors = [f for f in findings if f.severity == "error"]
    assert errors == [], errors
    assert any(f.code == "payload-swath" and "273" in f.message for f in findings)


def test_extension_overlay(repo):
    cfg = eosat1.load(repo / "sim/configs/eosat1", numbers=None, extensions=[EXAMPLE_EXT])
    v = cfg.extension("struct.first_lateral_frequency_hz")
    assert v.tag == "[EXTENSION]" and v.v == 100.0 and v.unit == "Hz"
    assert "EXAMPLE" in v.source.file
    assert cfg.get("ext:struct.first_lateral_frequency_hz") is v
    with pytest.raises(eosat1.ConfigKeyError):
        cfg.extension("not.defined")


def test_extension_conflicts(repo, tmp_path):
    a = tmp_path / "a.yaml"
    b = tmp_path / "b.yaml"
    a.write_text("schema: c2o.eosat1_extensions/1\nvolume: S1\nextensions:\n"
                 "  - {key: x.f_hz, value: 90, reason: r}\n")
    b.write_text("schema: c2o.eosat1_extensions/1\nvolume: S2\nextensions:\n"
                 "  - {key: x.f_hz, value: 95, reason: r}\n")
    root = repo / "sim/configs/eosat1"
    with pytest.raises(eosat1.ExtensionError):
        eosat1.load(root, numbers=None, extensions=[a, b])
    c = tmp_path / "c.yaml"
    c.write_text("schema: c2o.eosat1_extensions/1\nextensions:\n"
                 "  - {key: 'orbit.yaml:altitude_km', value: 450, reason: r}\n")
    with pytest.raises(eosat1.ExtensionError):   # may not override a config value
        eosat1.load(root, numbers=None, extensions=[c])
    d = tmp_path / "d.yaml"
    d.write_text("schema: c2o.eosat1_extensions/1\nextensions:\n  - {key: k, value: 1}\n")
    with pytest.raises(eosat1.ExtensionError):   # reason is mandatory
        eosat1.load(root, numbers=None, extensions=[d])


def test_loader_never_writes(repo):
    root = repo / "sim/configs/eosat1"
    before = {p: (p.stat().st_mtime_ns, p.stat().st_size) for p in root.rglob("*") if p.is_file()}
    cfg = eosat1.load(root)
    cfg.check_consistency()
    _ = (cfg.orbit, cfg.prop, cfg.eps, cfg.tcs_network, cfg.geometry, cfg.payload, cfg.ttc)
    after = {p: (p.stat().st_mtime_ns, p.stat().st_size) for p in root.rglob("*") if p.is_file()}
    assert before == after


def test_no_sim_code_imported():
    import c2o_core.cli, c2o_core.orbit, c2o_core.plotting, c2o_core.casefile  # noqa: F401
    assert not [m for m in sys.modules if m.startswith("smo_")]
    src = PKG / "src" / "c2o_core"
    for f in src.rglob("*.py"):
        text = f.read_text(encoding="utf-8")
        assert "import smo_" not in text and "from smo_" not in text, f
