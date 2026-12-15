"""c2o_core.parts: the optional bridge to gencube.core, and the general reference forms of
case files ({config:}, {part:}, {profile:}, {mission:} beside {eosat1:}).

Tests that need GenCube skip when it is not installed; the tests of the degraded behaviour run
in both situations (they hide GenCube with ``C2O_NO_GENCUBE``).
"""
import importlib.util
import shutil
import sys
from pathlib import Path

import pytest
import yaml

from c2o_core import casefile, eosat1, i18n, mission as c2o_mission, parts, seed

HAVE = importlib.util.find_spec("gencube") is not None
needs_gencube = pytest.mark.skipif(not HAVE, reason="gencube.core not installed")

PART = """schema: gencube.part/1
id: test.radio
identity: {vendor: Test, model: Radio}
category: uhf_radio
provenance:
  source: {title: "Test data sheet", rev: "A"}
  confidence: extracted
stack: {type: PC104-H1H2, pins: {H1-1: {function: CAN_A_L, vendor_name: CANL}}}
connectors:
  J1:
    type: "wire-to-board, 4 way"
    pins:
      "1": {function: P5V, vendor_name: VIN, direction: in}
      "2": {function: GND, vendor_name: GND}
ports:
  can: {port_class: P3, connector: stack}
power:
  supplies:
    - {name: VIN, voltage: {min: 11, max: 28, unit: V}, current_max: {value: 0.5, unit: A}}
  loads:
    receive: {value: 1.5, unit: W, confidence: confirmed}
buses:
  - {type: can, instance: A}
mechanical:
  mass: {value: 250, unit: g, confidence: confirmed}
  size_mm: {value: [90.17, 95.89, 12.0], unit: mm}
thermal:
  operating: {min: -20, max: 60, unit: degC}
  thermal_class: T0
grounding: {grounding_class: rc_tied}
export_control: {status: none_known}
completeness:
  pins: {status: partial, needs_upload: [{item: stack_pin_table, vendor_document: "Radio ICD", how_to_obtain: vendor_request}]}
  electrical_limits: {status: complete}
"""

MISSION = """schema: gencube.mission/1
id: test-3u
identity: {name: "Test 3U"}
size: "3U"
profile: GC-A
orbit:
  type: sso
  altitude_km: {value: 500, unit: km, confidence: assumed}
parts:
  - {designator: radio, part: test.radio, stack: main, position: 1}
"""


@pytest.fixture()
def gc(tmp_path, monkeypatch):
    """A small GenCube data root (the pinned profiles and one test part), a private store with one
    overlaid value, and a mission file."""
    if not HAVE:
        pytest.skip("gencube.core not installed")
    import gencube
    src = Path(gencube.__file__).resolve().parents[2]
    if not (src / "data" / "profiles").is_dir():
        pytest.skip("GenCube data folder not beside the installed package")
    root = tmp_path / "root"
    shutil.copytree(src / "data", root / "data")
    (root / "catalogue" / "parts").mkdir(parents=True)
    (root / "catalogue" / "parts" / "test.radio.yaml").write_text(PART, encoding="utf-8")
    private = tmp_path / "private"
    (private / "parts").mkdir(parents=True)
    (private / "parts" / "test.radio.yaml").write_text(
        "schema: gencube.part/1\nid: test.radio\n"
        "power: {loads: {transmit: {value: 9.0, unit: W, confidence: confirmed}}}\n", encoding="utf-8")
    mfile = tmp_path / "mission.yaml"
    mfile.write_text(MISSION, encoding="utf-8")
    monkeypatch.setenv("GENCUBE_CATALOGUE", str(root))
    monkeypatch.setenv("GENCUBE_PRIVATE", str(private))
    monkeypatch.delenv("C2O_NO_GENCUBE", raising=False)
    parts._reset()
    parts._mission_cached.cache_clear()
    return parts.load_mission(mfile), mfile


# ------------------------------------------------------------------ with GenCube
@needs_gencube
def test_part_values_carry_si_raw_provenance_and_confidence(gc):
    m, mfile = gc
    radio = m.parts["radio"]
    mass = radio.mass
    assert (mass.v, mass.unit, mass.raw, mass.raw_unit) == (0.25, "kg", 250, "g")
    assert mass.tag == "[CATALOGUE confirmed]" and mass.status == "V" and not mass.to_confirm
    assert mass.source.key == "mechanical.mass" and mass.source.file.endswith("test.radio.yaml")
    assert mass.source.blob_sha == eosat1.git_blob_sha(Path(mass.source.file).read_bytes())
    hot = radio.get("thermal.operating.max")
    assert hot.v == pytest.approx(333.15) and hot.raw == 60 and hot.raw_unit == "degC"
    assert hot.tag == "[CATALOGUE extracted]" and hot.status == "C" and hot.to_confirm
    assert hot.document == "Test data sheet, A"
    lo, hi = radio.supply_range()
    assert (lo.v, hi.v) == (11.0, 28.0) and radio.supply("VIN").name == "VIN"
    assert radio.get("power.supplies.VIN.voltage.max").v == 28.0          # by name as well as [0]
    assert radio.size.v == pytest.approx([0.09017, 0.09589, 0.012])
    assert radio.get("mechanical.size_mm[2]").v == pytest.approx(0.012)
    assert (radio.thermal_class, radio.grounding_class, radio.export_status) == ("T0", "rc_tied", "none_known")
    assert radio.pins("stack")["H1-1"]["function"] == "CAN_A_L"
    assert radio.pins("J1")["1"]["vendor_name"] == "VIN" and set(radio.ports) == {"can"}
    assert radio.buses[0].type.value == "can"


@needs_gencube
def test_private_value_is_used_and_marked(gc):
    m, _ = gc
    tx = m.parts["radio"].get("power.loads.transmit")
    assert tx.v == 9.0 and tx.private and tx.tag == "[PRIVATE confirmed]"
    text = parts.describe(tx)
    assert "9.0" not in text and "private tier" in text and "power.loads.transmit" in text
    rx = m.parts["radio"].get("power.loads.receive")
    assert not rx.private and "1.5" in parts.describe(rx)


@needs_gencube
def test_missing_value_is_open_and_names_the_upload(gc):
    m, _ = gc
    radio = m.parts["radio"]
    assert radio.find("thermal.survival.max") is None
    assert radio.find("power.outputs[0].current_limit") is None
    with pytest.raises(parts.PartValueMissing) as err:
        radio.get("mechanical.height_above_mm")
    assert "stays open" in str(err.value) and "Radio ICD" in str(err.value)
    needs = radio.completeness(["pins", "electrical_limits", "grounding"])
    assert [(n["group"], n["status"]) for n in needs] == [("pins", "partial"), ("grounding", "missing")]
    assert needs[0]["vendor_document"] == "Radio ICD" and needs[0]["how_to_obtain"] == "vendor_request"
    assert m.completeness(["pins"])[0]["designator"] == "radio"
    with pytest.raises(parts.PartsError, match="no 'colour'"):
        radio.get("mechanical.colour")
    with pytest.raises(parts.PartsError, match="unknown data group"):
        radio.completeness(["colour"])


@needs_gencube
def test_resolve_the_three_forms(gc):
    m, _ = gc
    assert parts.resolve({"part": "radio#mechanical.mass"}, m).v == 0.25
    alt = parts.resolve({"mission": "orbit.altitude_km"}, m)
    assert alt.v == 500e3 and alt.tag == "[CATALOGUE assumed]" and alt.source.file.endswith("mission.yaml")
    vmax = parts.resolve({"profile": "electrical.rails.VBAT.max"}, m)
    assert vmax.v == pytest.approx(8.4) and vmax.source.file.endswith("gc-a.yaml")
    assert parts.resolve("part:radio#thermal.operating.min", m).raw == -20
    assert [x.v for x in m.profile.rail("VBAT")] == [6.0, 8.4]
    for bad, msg in (({"part": "radio"}, "<designator>#<path>"), ({"part": "nope#mechanical.mass"}, "no designator"),
                     ({"colour": "x"}, "not a part")):
        with pytest.raises(parts.PartsError, match=msg):
            parts.resolve(bad, m)


@needs_gencube
def test_stack_and_stack_check(gc):
    m, _ = gc
    assert [p.designator for p in m.stack()] == ["radio"]
    result = m.stack_check()
    rows = parts.stack_findings(result, "fr")
    assert isinstance(rows, list) and all({"severity", "code", "text"} <= set(r) for r in rows)


CASE = """schema: c2o.test.case/1
mass: {part: "radio#mechanical.mass"}
altitude: {mission: "orbit.altitude_km"}
bus_max: {profile: "electrical.rails.VBAT.max"}
typed: "3 kg"
mission: {name: a block that only looks like a reference}
"""


@needs_gencube
def test_case_file_reference_forms(gc, tmp_path, monkeypatch):
    m, mfile = gc
    p = tmp_path / "case.yaml"
    p.write_text(CASE, encoding="utf-8")
    case = casefile.read_case(p, "c2o.test.case/1", mission=m)
    assert case["mass"] == 0.25 and case["altitude"] == 500e3 and case["bus_max"] == pytest.approx(8.4)
    assert case["mission"] == {"name": "a block that only looks like a reference"}
    assert case.q("mass", "mass") == 0.25 and case.q("typed", "mass") == 3.0
    assert "[CATALOGUE confirmed]" in case.provenance["mass"]
    assert case.refs["mass"].status == "V" and case.refs["altitude"].status == "C"
    # the mission may also come from the environment
    monkeypatch.setenv("C2O_MISSION", str(mfile))
    assert casefile.load_case(p, "c2o.test.case/1")["mass"] == 0.25
    monkeypatch.delenv("C2O_MISSION")
    with pytest.raises(casefile.CaseError, match="needs a GenCube mission file"):
        casefile.load_case(p, "c2o.test.case/1")
    p.write_text("schema: c2o.test.case/1\nmass: {part: \"radio#mechanical.height_above_mm\"}\n",
                 encoding="utf-8")
    with pytest.raises(casefile.CaseError, match="stays open"):
        casefile.load_case(p, "c2o.test.case/1", mission=m)


# ------------------------------------------------------------------ without GenCube
@pytest.fixture()
def no_gencube(monkeypatch):
    monkeypatch.setenv("C2O_NO_GENCUBE", "1")
    parts._reset()
    yield
    monkeypatch.delenv("C2O_NO_GENCUBE", raising=False)
    parts._reset()


def test_clear_message_when_gencube_is_not_installed(no_gencube, tmp_path):
    assert parts.available() is False
    for call in (parts.load_catalogue, lambda: parts.load_mission(tmp_path / "m.yaml"),
                 lambda: parts.resolve({"part": "eps#mechanical.mass"})):
        with pytest.raises(parts.PartsUnavailable) as err:
            call()
        assert "GenCube is not installed" in str(err.value) and "pip install" in str(err.value)
    p = tmp_path / "case.yaml"
    p.write_text("schema: c2o.test.case/1\nmass: {part: \"eps#mechanical.mass\"}\n", encoding="utf-8")
    with pytest.raises(casefile.CaseError, match="GenCube is not installed"):
        casefile.load_case(p, "c2o.test.case/1")


def test_import_error_is_reported_the_same_way(monkeypatch):
    monkeypatch.delenv("C2O_NO_GENCUBE", raising=False)
    monkeypatch.setitem(sys.modules, "gencube", None)          # makes "import gencube" fail
    monkeypatch.setitem(sys.modules, "gencube.core", None)
    parts._reset()
    try:
        with pytest.raises(parts.PartsUnavailable, match="GenCube is not installed"):
            parts.load_catalogue()
    finally:
        parts._reset()


def test_existing_cases_run_without_gencube(no_gencube, cfg, tmp_path):
    """{eosat1: ...} and its general spelling {config: ...} need no GenCube."""
    p = tmp_path / "case.yaml"
    p.write_text("schema: c2o.test.case/1\na: {eosat1: \"orbit.yaml:altitude_km\"}\n"
                 "b: {config: \"orbit.yaml:altitude_km\"}\nc: {config: orbit.altitude_km}\n", encoding="utf-8")
    case = casefile.read_case(p, "c2o.test.case/1", eosat1=cfg)
    assert case["a"] == case["b"] == case["c"] == cfg.get("orbit.yaml:altitude_km").v
    assert case.is_ref("b")
    assert casefile.is_ref({"config": "x"}) and casefile.has_ref([{"part": "a#b"}])
    assert not casefile.is_ref({"mission": {"name": "x"}}) and not casefile.is_ref({"config": 3})
    assert casefile.is_ref({"eosat1": "orbit.yaml:altitude_km"})
    with pytest.raises(casefile.CaseError, match="EOSAT-1 but no config"):
        casefile.load_case(p, "c2o.test.case/1")
    p.write_text("schema: c2o.test.case/1\nb: {config: orbit.altitude_km}\n", encoding="utf-8")
    with pytest.raises(casefile.CaseError, match="mission configuration"):
        casefile.load_case(p, "c2o.test.case/1")


def test_config_root_variable(monkeypatch, repo):
    root = repo / "sim" / "configs" / "eosat1"
    monkeypatch.delenv("C2O_EOSAT1", raising=False)
    monkeypatch.setenv("C2O_CONFIG", str(root))
    assert eosat1.default_root() == root
    monkeypatch.setenv("C2O_EOSAT1", "/somewhere/else")        # the older name wins when both are set
    assert str(eosat1.default_root()) == "/somewhere/else"


def test_seed_source_kinds_and_french_catalogue():
    for kind in ("catalogue", "mission"):
        assert kind in seed.SOURCE_KINDS and kind in c2o_mission.SOURCE_KINDS
        seed.Seed(into="a.b", output="x", source=kind, value=1)
    st = i18n.status()["fr"]
    assert "cli.data.ok" not in st["missing"] and "cli.data.bad" not in st["missing"]
