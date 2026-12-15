"""Changes of the 15 December 2026 review: I2C, UART and SPI signal types (H-03), the both-end
shield rule for CAN and RS-422 as a design-review finding (H-04), fixed pin tables (H-01),
connector families as data (H-02) and the optional GenCube bridge."""
import importlib.util
import json

import pytest
import yaml

from harness_testutil import EXAMPLES
from c2o_harness import cli, connectors as cx, data
from c2o_harness.cases import run_case

CASE = """schema: c2o.harness.case/1
title: fixed pin table test
units:
  - id: PDM
    position_m: [0.0, 0.0, 0.0]
    ground_tie: true
    connectors: [{id: J1, family: micro-d, contacts: 9}]
  - id: CAM
    position_m: [0.1, 0.0, 0.0]
    connectors:
      - id: J1
        family: micro-d
        contacts: 9
        pins: PINS
nets:
  - {id: PWR, type: power, from: PDM, to: CAM, current: "0.2 A", voltage: {min: "7 V", nom: "7.4 V", max: "8.4 V"}}
  - {id: BUS, type: i2c, bus: [PDM, CAM]}
  - {id: DBG, type: uart, from: PDM, to: CAM}
  - {id: MEM, type: spi, from: PDM, to: CAM}
rules: {standard: ecss, spare_fraction: 0.0}
"""
GOOD = ("{1: {net: PWR, role: supply, name: VIN}, 3: {net: PWR, role: return}, 6: {net: BUS, role: SDA_in}, "
        "7: {net: BUS, role: SCL_in}, 8: {net: DBG, role: TX}, 9: {net: DBG, role: RX}, 5: nc}")


def _run(tmp_path, pins):
    p = tmp_path / "case.yaml"
    p.write_text(CASE.replace("PINS", pins), encoding="utf-8")
    return run_case(p)


def test_new_signal_types_are_data():
    types = data.load("signals.yaml")["types"]
    assert types["i2c"]["roles"] == ["SDA", "SCL"] and types["i2c"]["bus"] is True
    assert types["uart"]["roles"] == ["TX", "RX"]
    assert types["spi"]["roles"] == ["SCLK", "MOSI", "MISO", "CS"]
    assert types["i2c"]["cap_bus_status"] == "C" and "to be confirmed" in types["i2c"]["source"]
    for t in ("i2c", "uart", "spi", "can", "rs422"):
        assert types[t]["source"]
    assert data.check_manifest() == []


def test_shield_rule_reports_on_eosat1_without_changing_its_checks(repo):
    """Six findings (two CAN buses, four RS-422 links) against the case's single-end rule. They
    are findings: the set of failed checks is what it was before the rule was added."""
    r = run_case(EXAMPLES / "eosat1_harness.yaml")
    shield = sorted(f["id"] for f in r.findings if f["id"].startswith("SHIELD-"))
    assert shield == ["SHIELD-CAN_A", "SHIELD-CAN_B", "SHIELD-PL_CMD", "SHIELD-PL_TLM",
                      "SHIELD-ST1_LINK", "SHIELD-ST2_LINK"]
    assert all(f["key"] == "shield_emc" and "NASA-HDBK-4001A" in f["kw"]["source"]
               for f in r.findings if f["id"].startswith("SHIELD-"))
    failed = sorted({c.key for c in r.analysis.checks if not c.passed and c.fail})
    assert failed == ["rf_loss", "trip"]                        # S8 feed loss and D4-DR-13, as before
    assert r.analysis.mass["total_kg"] == pytest.approx(0.1580, abs=5e-4)


def test_fixed_pin_table_skips_the_allocator(tmp_path):
    # the four SPI roles are not on the table: reported, with the rest taken as given
    r = _run(tmp_path, GOOD)
    al = r.harness.allocations["CAM.J1"]
    assert al.pins[1] == ("PWR", "supply") and al.pins[3] == ("PWR", "return")
    assert al.pins[6] == ("BUS", "SDA_in") and 5 not in al.pins and not al.keepout
    missing = [kw for k, kw in al.problems if k == "fixed_missing"]
    assert {(m["net"], m["role"]) for m in missing} == {("MEM", x) for x in ("SCLK", "MOSI", "MISO", "CS")}
    # the other end is allocated by the tool, as before
    assert r.harness.allocations["PDM.J1"].pins and r.harness.conn("PDM.J1").fixed is None
    wires = {(c.net, c.role): c for c in r.harness.conductors}
    assert wires[("PWR", "supply")].b == ("CAM", "J1", 1)


def test_separation_rule_is_checked_on_a_given_table(tmp_path):
    """Supply on pin 1 and return on pin 2 touch on a Micro-D 9: the table is used as given and
    the ECSS-Q-ST-30-11C 6.11.3a check fails for that connector."""
    bad = GOOD.replace("3: {net: PWR, role: return}", "6: {net: PWR, role: return}") \
              .replace("6: {net: BUS, role: SDA_in}", "3: {net: BUS, role: SDA_in}")
    assert 6 in cx.neighbours("d_type", 9, 1)
    r = _run(tmp_path, bad)
    sep = {c.kw["ref"]: c.passed for c in r.analysis.checks if c.key == "sep"}
    assert sep["CAM.J1"] is False and sep["PDM.J1"] is True
    good = _run(tmp_path, GOOD)
    assert {c.kw["ref"]: c.passed for c in good.analysis.checks if c.key == "sep"}["CAM.J1"] is True


def test_fixed_pin_table_errors(tmp_path):
    r = _run(tmp_path, '{"12": {net: PWR, role: supply}, "2": {net: PWR, role: colour}, "A": {net: PWR, role: return}}')
    keys = [k for k, _ in r.harness.allocations["CAM.J1"].problems]
    assert {"fixed_pin_range", "fixed_unknown", "fixed_pin_name", "fixed_missing"} <= set(keys)
    p = tmp_path / "case.yaml"
    p.write_text(CASE.replace("contacts: 9\n        pins: PINS", "pins: {1: {net: PWR, role: supply}}"),
                 encoding="utf-8")
    with pytest.raises(Exception, match="needs\\s+contacts"):
        run_case(p)


def test_i2c_bus_capacitance_check(tmp_path):
    r = _run(tmp_path, GOOD)
    cap = [c for c in r.analysis.checks if c.key == "cap_bus"]
    assert len(cap) == 1 and cap[0].passed and cap[0].kw["lim"] == "400"


def test_layouts_for_board_connectors():
    assert cx.neighbours("single_row", 6, 1) == {2} and cx.neighbours("single_row", 6, 3) == {2, 4}
    assert cx.neighbours("dual_row", 104, 1) == {2, 3} and cx.neighbours("dual_row", 104, 4) == {3, 2, 6}
    assert len(cx.coordinates("dual_row", 52)) == 52
    for lay, n in (("single_row", 8), ("dual_row", 52), ("d_type", 25)):
        for p in range(1, n + 1):                       # touching is symmetric
            assert all(p in cx.neighbours(lay, n, q) for q in cx.neighbours(lay, n, p))


def test_families_extended_as_data_without_invented_values(capsys):
    fams = cx.families()
    assert {"micro-d", "d-sub", "sma", "mmcx"} <= {k for k, f in fams.items() if f["usable"]}
    for name in ("pc104-header", "wire-to-board-1.25", "dual-row-1.25"):
        assert not fams[name]["usable"] and fams[name]["document_to_read"]
        with pytest.raises(cx.FamilyIncomplete, match="Read and enter them from"):
            cx.family(name)
    assert cli.main(["families"]) == 0
    out = capsys.readouterr().out
    assert "pc104-header" in out and "[TO CONFIRM]" in out


HAVE = importlib.util.find_spec("gencube") is not None


@pytest.mark.skipif(not HAVE, reason="gencube.core not installed")
def test_parts_command_reads_pins_ports_and_runs_the_stack_check(capsys, monkeypatch):
    import gencube
    from pathlib import Path
    from c2o_core import parts
    root = Path(gencube.__file__).resolve().parents[2]
    mission = root / "examples" / "mission_3u.yaml"
    if not mission.is_file():
        pytest.skip("GenCube examples not beside the installed package")
    monkeypatch.delenv("C2O_NO_GENCUBE", raising=False)
    monkeypatch.setenv("GENCUBE_CATALOGUE", str(root))
    monkeypatch.setenv("GENCUBE_PRIVATE", str(root.parent / "no-private-store"))
    parts._reset()
    assert cli.main(["parts", "--mission", str(mission), "--format", "json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    obc = next(p for p in doc["parts"] if p["designator"] == "obc")
    assert obc["connectors"]["stack"]["pins"]["H1-1"]["function"] == "CAN_A_L"
    assert obc["connectors"]["stack"]["pins_private"] == 0 and "to_upload" in obc
    check = doc["stack_check"]["main"]
    assert check["profile"] == "GC-A" and check["boards"] == ["eps", "obc", "radio", "mtq"]
    assert check["findings"] and {"severity", "code", "text"} <= set(check["findings"][0])
    from c2o_harness import gencube as gc
    skel = gc.fixed_pins(parts.load_mission(mission), "obc", "stack")
    assert skel["H1-1"] == {"net": "", "role": "", "name": "CAN1-"}


def test_parts_command_without_gencube(capsys, monkeypatch, tmp_path):
    from c2o_core import parts
    monkeypatch.setenv("C2O_NO_GENCUBE", "1")
    parts._reset()
    try:
        assert cli.main(["parts", "--mission", str(tmp_path / "m.yaml")]) == 2
        assert "GenCube is not installed" in capsys.readouterr().err
        # and the tool itself is unaffected
        assert run_case(EXAMPLES / "s3_we10_2_drop.yaml") is not None
    finally:
        monkeypatch.delenv("C2O_NO_GENCUBE")
        parts._reset()
