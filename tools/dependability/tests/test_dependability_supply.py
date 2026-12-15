"""Unit supply range against the bus range (finding DP-03, X-15; owner rulings 1 and 2 of
15 December 2026): a design-review finding, never a failed check."""
from pathlib import Path

import pytest
import yaml

from c2o_dependability import cli
from c2o_dependability.cases import CaseError, run_case

PKG = Path(__file__).resolve().parents[1]
CASE = PKG / "examples" / "eosat1" / "eosat1_supply_ranges.yaml"


def test_eosat1_reports_the_thruster_and_the_transceiver(repo):
    eps = yaml.safe_load((repo / "sim/configs/eosat1/subsystems/eps.yaml").read_text(encoding="utf-8"))
    res = run_case(CASE)
    assert res.passed                                               # findings do not fail the example
    assert res.data["bus"]["min_v"] == eps["battery"]["soc_0_v"] == 24.0
    assert res.data["bus"]["max_v"] == eps["battery"]["soc_100_v"] == 33.6
    assert res.data["summary"] == {"inside": 0, "finding": 2, "open": 0}
    units = {u["unit"]: u for u in res.data["units"]}
    for name in ("S-band transceiver (reference part)", "Iodine thruster unit (NPT30-I2 class)"):
        assert units[name]["verdict"] == "finding"
        assert units[name]["bus_above_max_v"] == pytest.approx(5.6) and units[name]["bus_below_min_v"] == 0
    assert len(res.data["findings"]) == 2 and "no fix is proposed" in res.data["findings"][0]["text"]
    assert all(c.passed for c in res.checks) and len(res.checks) == 2     # the two expect rows only


def test_inside_below_and_open(tmp_path):
    p = tmp_path / "c.yaml"
    p.write_text("""schema: c2o.dependability.supply/1
bus: {min: "6 V", max: "8.4 V"}
units:
  - {name: wide, input: {min: "5 V", max: "12 V"}}
  - {name: narrow, input: {min: "7 V", max: "9 V"}}
  - {name: unknown}
""", encoding="utf-8")
    res = run_case(p)
    v = {u["unit"]: u for u in res.data["units"]}
    assert v["wide"]["verdict"] == "inside" and v["unknown"]["verdict"] == "open"
    assert v["narrow"]["verdict"] == "finding" and v["narrow"]["bus_below_min_v"] == pytest.approx(1.0)
    assert res.passed and res.data["summary"] == {"inside": 1, "finding": 1, "open": 1}
    p.write_text("schema: c2o.dependability.supply/1\nbus: {min: \"9 V\", max: \"8 V\"}\n", encoding="utf-8")
    with pytest.raises(CaseError, match="min is above max"):
        run_case(p)


def test_cli_and_french(capsys):
    assert cli.main(["supply", "--input", str(CASE), "--lang", "fr"]) == 0
    out = capsys.readouterr().out
    assert "constat de revue de conception" in out and "5.6 V au-dessus du maximum de 28 V" in out


def test_part_reference_without_gencube(tmp_path, monkeypatch):
    from c2o_core import parts
    p = tmp_path / "c.yaml"
    p.write_text("schema: c2o.dependability.supply/1\nmission: m.yaml\nbus: {min: \"6 V\", max: \"8.4 V\"}\n"
                 "units: [{part: radio}]\n", encoding="utf-8")
    monkeypatch.setenv("C2O_NO_GENCUBE", "1")
    parts._reset()
    try:
        with pytest.raises(CaseError, match="GenCube is not installed"):
            run_case(p)
    finally:
        monkeypatch.delenv("C2O_NO_GENCUBE")
        parts._reset()
