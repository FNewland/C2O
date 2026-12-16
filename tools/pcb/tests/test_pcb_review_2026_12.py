"""Changes of the 15 December 2026 review: I2C, UART and SPI (with CAN and RS-422) bus types on
a board case, and the optional GenCube bridge (backbone pins, stack pins, stack check)."""
import importlib.util
import json
from pathlib import Path

import pytest
import yaml

from c2o_pcb import cli, netlist as N
from c2o_pcb.cases import run_case
from pcb_testutil import EXAMPLES

PARTS = [
    {"ref": "U1", "value": "MCU", "footprint": "U:U",
     "pins": {1: "SDA_A", 2: "SCL_A", 3: "DBG_TX", 4: "DBG_RX", 5: "SCK", 6: "MOSI", 7: "MISO", 8: "CS_FLASH"}},
    {"ref": "U2", "value": "FLASH", "footprint": "U:U", "pins": {1: "SCK", 2: "MOSI", 3: "MISO", 4: "CS_FLASH"}},
    {"ref": "J1", "value": "HDR", "footprint": "J:J", "pins": {1: "SDA_A", 2: "SCL_A", 3: "DBG_TX", 4: "DBG_RX"}},
]


def test_bus_type_rows():
    t = N.bus_types()
    assert t["i2c"]["roles"] == ["SDA", "SCL"] and t["uart"]["roles"] == ["TX", "RX"]
    assert t["spi"]["roles"] == ["SCLK", "MOSI", "MISO"] and t["spi"]["repeated_roles"] == ["CS"]
    assert {"can", "rs422"} <= set(t)


def test_bus_check_on_a_board():
    board = N.board_from_spec("t", PARTS)
    good = [{"name": "I2C-A", "type": "i2c", "nets": {"SDA": "SDA_A", "SCL": "SCL_A"}},
            {"name": "debug", "type": "uart", "nets": {"TX": "DBG_TX", "RX": "DBG_RX"}},
            {"name": "flash", "type": "spi", "nets": {"SCLK": "SCK", "MOSI": "MOSI", "MISO": "MISO", "CS": "CS_FLASH"}}]
    assert N.check_buses(board, good) == []
    bad = [{"name": "I2C-B", "type": "i2c", "nets": {"SDA": "SDA_B"}},
           {"name": "x", "type": "onewire", "nets": {}},
           {"name": "flash", "type": "spi", "nets": {"SCLK": "SCK", "MOSI": "MOSI", "MISO": "MISO"}},
           {"name": "debug", "type": "uart", "nets": {"TX": "DBG_TX", "RX": "DBG_RX", "DTR": "DBG_TX"}}]
    codes = sorted(f["code"] for f in N.check_buses(board, bad))
    assert codes == ["bus_net", "bus_role", "bus_role_missing", "bus_role_missing", "bus_type"]


def test_board_case_with_buses(tmp_path):
    case = {"schema": "c2o.pcb.board/1", "name": "t", "parts": PARTS,
            "buses": [{"name": "I2C-A", "type": "i2c", "nets": {"SDA": "SDA_A", "SCL": "SCL_A"}}]}
    p = tmp_path / "b.yaml"
    p.write_text(yaml.safe_dump(case), encoding="utf-8")
    assert run_case(p).passed
    case["buses"][0]["nets"]["SCL"] = "NOPE"
    p.write_text(yaml.safe_dump(case), encoding="utf-8")
    res = run_case(p)
    assert not res.passed and any(f["code"] == "bus_net" for f in res.data["findings"])


def test_eosat1_board_unchanged(repo):
    res = run_case(EXAMPLES / "pdm_board.yaml")
    assert res.passed and not any(f["code"].startswith("bus_") for f in res.data["findings"])


HAVE = importlib.util.find_spec("gencube") is not None


@pytest.mark.skipif(not HAVE, reason="gencube.core not installed")
def test_stack_command(capsys, monkeypatch):
    import gencube
    from c2o_core import parts
    root = Path(gencube.__file__).resolve().parents[2]
    mission = root / "examples" / "mission_3u.yaml"
    if not mission.is_file():
        pytest.skip("GenCube examples not beside the installed package")
    monkeypatch.delenv("C2O_NO_GENCUBE", raising=False)
    monkeypatch.setenv("GENCUBE_CATALOGUE", str(root))
    monkeypatch.setenv("GENCUBE_PRIVATE", str(root.parent / "no-private-store"))
    parts._reset()
    assert cli.main(["stack", "--mission", str(mission), "--format", "json"]) == 0
    doc = json.loads(capsys.readouterr().out)
    bb = doc["backbone"]
    assert bb["profile"] == "GC-A" and bb["pin_current_max_a"] == 2.0 and bb["pin_current_status"] == "C"
    assert bb["rails"]["VBAT"]["min_v"] == 6.0 and bb["pins"]
    # the 5 V rail is reported as the installed GenCube profile states it: open while the profile
    # sets no limits (core of early December 2026), the profile's own range once it does
    prof = yaml.safe_load((root / "data" / "profiles" / "gc-a.yaml").read_text(encoding="utf-8"))
    def _rail(node):
        if isinstance(node, dict):
            r = node.get("rails")
            if isinstance(r, dict) and isinstance(r.get("P5V"), dict):
                return r["P5V"]
            for v in node.values():
                found = _rail(v)
                if found is not None:
                    return found
        return None
    raw = _rail(prof)
    if raw is not None and raw.get("min") is None and raw.get("max") is None:
        raw = None
    p5v = None if raw is None else type("V", (), {"min": raw.get("min"), "max": raw.get("max")})
    if p5v is None or (p5v.min is None and p5v.max is None):
        assert bb["rails"]["P5V"] == {"min_v": None, "max_v": None, "status": "open"}
    else:
        assert (bb["rails"]["P5V"]["min_v"], bb["rails"]["P5V"]["max_v"]) == (p5v.min, p5v.max)
        assert bb["rails"]["P5V"]["status"] != "open"
    main = doc["stacks"]["main"]
    assert [b["designator"] for b in main["boards"]] == ["eps", "obc", "radio", "mtq"]
    obc = main["boards"][1]
    assert obc["pins"]["H1-1"]["function"] == "CAN_A_L" and isinstance(obc["differs_from_backbone"], list)
    assert main["check"]["findings"]


def test_stack_command_without_gencube(capsys, monkeypatch, tmp_path):
    from c2o_core import parts
    monkeypatch.setenv("C2O_NO_GENCUBE", "1")
    parts._reset()
    try:
        assert cli.main(["stack", "--mission", str(tmp_path / "m.yaml")]) == 2
        assert "GenCube is not installed" in capsys.readouterr().err
    finally:
        monkeypatch.delenv("C2O_NO_GENCUBE")
        parts._reset()


def test_obc_edge_temperature_is_the_configured_red_high_limit(repo):
    """Review finding X-01: the board case holds a copy of an OBC hot limit; it must equal the
    configuration's value (mcs/limits.yaml, parameter 0x0406)."""
    lim = yaml.safe_load((repo / "sim/configs/eosat1/mcs/limits.yaml").read_text(encoding="utf-8"))
    rows = [r for r in _rows(lim) if r.get("param_id") == 0x0406]
    assert len(rows) == 1
    case = yaml.safe_load((EXAMPLES / "obc_thermal.yaml").read_text(encoding="utf-8"))
    assert case["board"]["edge_temperature"] == f"{rows[0]['red_high']:g} degC"


def _rows(node):
    if isinstance(node, dict):
        if "param_id" in node:
            yield node
        for v in node.values():
            yield from _rows(v)
    elif isinstance(node, list):
        for v in node:
            yield from _rows(v)
