"""Netlist writer, reader, BOM, connectivity checks and the SKiDL route."""
import pytest

from pcb_testutil import EXAMPLES, has_skidl
from c2o_pcb import netlist as N
from c2o_pcb.cases import CaseError, run_case


def _small():
    return N.board_from_spec("t", [
        {"ref": "R1", "value": "10k", "footprint": "R:R", "pins": {1: "A", 2: "B"}},
        {"ref": "R2", "value": "10k", "footprint": "R:R", "pins": {1: "A", 2: "B"}},
        {"ref": "U1", "value": "X", "footprint": "U:U", "pins": {1: "A", 10: "B", 11: "NC"}}])


def test_write_read_round_trip():
    b = _small()
    assert N.read_netlist(N.kicad_netlist(b)) == b.connectivity()
    assert b.check() == []
    assert N.bom_rows(b)[0]["refs"] == "R1 R2"


def test_checks_find_errors():
    b = N.board_from_spec("t", [{"ref": "R1", "value": "1", "footprint": "x", "pins": {1: "A", 2: None}},
                                {"ref": "R1", "value": "1", "footprint": "x", "pins": {1: "A", 2: "Z"}}])
    codes = {f["code"] for f in b.check(power_nets=["VBUS"])}
    assert {"duplicate_ref", "unconnected_pin", "single_node_net", "power_net_missing"} <= codes


def test_for_each_expansion():
    parts = N.expand([{"for_each": [{"n": 1, "net": "A"}, {"n": 2, "net": "B"}], "ref": "R{n}",
                       "pins": {1: "{net}", 2: "GND"}}])
    assert [p["ref"] for p in parts] == ["R1", "R2"] and parts[1]["pins"][1] == "B"


@pytest.mark.skipif(not has_skidl(), reason="SKiDL (optional extra) not installed")
def test_skidl_route():
    r = run_case(EXAMPLES / "pdm_board.yaml")
    b = r._board
    assert N.read_netlist(N.via_skidl(b)) == b.connectivity()


def test_pdm_board_example():
    r = run_case(EXAMPLES / "pdm_board.yaml")
    assert r.passed and r.data["findings"] == []
    assert r.data["parts"] == 74 and r.data["nets"] == 60
    comp = {c["dcl"]: (c["dcl_qty"], c["board_qty"]) for c in r.data.get("dcl_comparison", [])}
    if comp:      # the D4 DCL file is read when the books are present
        assert comp["U9-U17"] == (9, 9) and comp["C1-C20"] == (20, 20) and comp["R1-R40"] == (40, 23)
    assert "U19" in r.files["PDM-A.net"] and "INA901-SP" in r.files["PDM-A_bom.csv"]


def test_unknown_part_key(tmp_path):
    p = tmp_path / "b.yaml"
    p.write_text("schema: c2o.pcb.board/1\nparts:\n  - {ref: R1, value: 1, colour: red, pins: {1: A}}\n",
                 encoding="utf-8")
    with pytest.raises(CaseError, match="unknown keys"):
        run_case(p)
