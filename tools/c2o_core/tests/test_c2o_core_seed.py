"""c2o_core.seed: paths, reading a run, applying seeds, provenance rows."""
import json

import pytest
import yaml

from c2o_core import seed
from c2o_core.seed import Seed, SeedError


def _run(tmp_path, scalars=None, result=None, numbers=None):
    d = tmp_path / "run"
    (d / "out").mkdir(parents=True)
    (d / "web_result.json").write_text(json.dumps({"passed": True, "scalars": scalars or {},
                                                   "result": result or {}}), encoding="utf-8")
    if numbers:
        (d / "out" / "NUMBERS.md").write_text(numbers, encoding="utf-8")
    return d


def test_paths_read_and_write():
    doc = {"a": {"b": [1, {"c": 2}]}, "units": [{"name": "battery", "t": [0, 45]}, {"name": "obc", "t": [1, 2]}]}
    assert seed.get_path(doc, "a.b[1].c") == 2
    assert seed.get_path(doc, "units[name=obc].t[0]") == 1
    assert seed.get_path({"tid": {"3yr_0.95, 2.5 mm Al": {"dose_rad": 6821.0}}},
                         'tid["3yr_0.95, 2.5 mm Al"].dose_rad') == 6821.0
    seed.set_path(doc, "units[name=battery].t[1]", 31.5)
    seed.set_path(doc, "drag.rho", "5.5e-13 kg/m3")          # creates the mapping
    assert doc["units"][0]["t"] == [0, 31.5] and doc["drag"] == {"rho": "5.5e-13 kg/m3"}
    with pytest.raises(SeedError):
        seed.get_path(doc, "units[name=imager].t")
    with pytest.raises(SeedError):
        seed.set_path(doc, "a.b[7]", 1)
    with pytest.raises(SeedError):
        seed.parse_path("a..[")


def test_read_output_order_scalars_numbers_result(tmp_path):
    numbers = ("| Label | Value | Unit | Tool | Inputs |\n|---|---|---|---|---|\n"
               "| rho at 513 km | 5.536e-13 | kg/m3 | orbenv 0.1.0 | abc |\n")
    d = _run(tmp_path, scalars={"rho": 6e-13}, result={"nodes": [{"name": "battery", "hot": 31.2}]},
             numbers=numbers)
    assert seed.read_output(d, "rho") == (6e-13, None)
    assert seed.read_output(d, "rho at 513 km") == (5.536e-13, "kg/m3")
    assert seed.read_output(d, "nodes[name=battery].hot") == (31.2, None)
    assert seed.read_output(d, "result.nodes[0].hot") == (31.2, None)
    with pytest.raises(SeedError) as exc:
        seed.read_output(d, "nothing")
    assert "scalars: rho" in str(exc.value)


def test_seed_case_writes_values_and_provenance(tmp_path):
    d = _run(tmp_path, scalars={"rho_kg_m3": 5.5364e-13, "t_hot_k": 304.35})
    template = {"schema": "c2o.x.y/1", "title": "t", "drag": {"rho": "1 kg/m3"}, "units": [{"name": "battery"}],
                "seeded_from": [{"tool": "old"}]}
    seeds = [Seed(into="drag.rho", step="orbenv-density", output="rho_kg_m3", unit="kg/m3", digits=4, quantity=True),
             Seed(into="units[name=battery].hot_c", step="orbenv-density", output="t_hot_k", offset=-273.15, digits=3,
                  unit="degC"),
             Seed(into="margin_pct", source="standard", output="ECSS-E-ST-10-03C 4.4", value=5)]
    doc, rows = seed.seed_case(template, seeds, {"orbenv-density": d},
                               {"orbenv-density": ("orbenv", "eosat1_density.yaml")}, context={"phase": "B", "x": 1})
    assert template["drag"]["rho"] == "1 kg/m3"                       # template untouched
    assert seed.seed_case({"schema": "s/1", "severity": {1: "minor", 4: "catastrophic"}}, [])[0]["severity"][4] \
        == "catastrophic"                                             # integer keys survive the copy
    assert doc["drag"]["rho"] == "5.536e-13 kg/m3" and doc["units"][0]["hot_c"] == 31.2 and doc["margin_pct"] == 5
    assert doc["context"] == {"phase": "B"}
    assert doc["seeded_from"][0] == {"tool": "orbenv", "case": "eosat1_density.yaml", "output": "rho_kg_m3",
                                     "value": 5.536e-13, "unit": "kg/m3", "into": "drag.rho"}
    assert doc["seeded_from"][2]["tool"] == "standard"
    assert seed.mission_rows(rows)[0] == {"step": "orbenv-density", "output": "rho_kg_m3", "value": 5.536e-13,
                                          "unit": "kg/m3", "into": "drag.rho"}
    assert seed.mission_rows(rows)[2] == {"source": "standard", "output": "ECSS-E-ST-10-03C 4.4", "value": 5,
                                          "into": "margin_pct"}
    assert seed.strip_meta(doc).keys() == {"schema", "title", "drag", "units", "margin_pct"}
    text = seed.dump_case(doc)
    assert text.startswith("schema: c2o.x.y/1\ntitle: t\n") and yaml.safe_load(text) == doc


def test_seed_errors():
    with pytest.raises(SeedError):
        Seed(into="a", output="b")                                   # neither step nor source
    with pytest.raises(SeedError):
        Seed(into="a", output="b", source="wikipedia", value=1)
    with pytest.raises(SeedError):
        Seed.from_dict({"into": "a", "output": "b", "step": "s", "colour": "red"})
    with pytest.raises(SeedError):
        seed.apply({}, [Seed(into="a", output="b", step="missing")], {})
    with pytest.raises(SeedError):                                   # scaling a text value
        seed.apply({}, [Seed(into="a", output="b", source="author", value="x", scale=2.0)])


def test_sig_and_transform():
    assert seed.sig(0.00123456, 3) == 0.00123 and seed.sig(0, 3) == 0
    doc = {}
    rows = seed.apply(doc, [Seed(into="power", source="eosat1", output="simulation.yaml:eps.line_power_w.prop",
                                 value=82.0, unit="W", transform=lambda v: {"eosat1": "simulation.yaml:x", "unit": "W"})])
    assert doc["power"] == {"eosat1": "simulation.yaml:x", "unit": "W"}      # the case holds the reference
    assert rows[0]["value"] == 82.0                                          # the row holds the value


def test_seed_from_a_named_case_of_a_step(tmp_path):
    a = _run(tmp_path / "a", scalars={"x": 1.0})
    b = _run(tmp_path / "b", scalars={"x": 2.0})
    doc = {}
    rows = seed.apply(doc, [Seed(into="v", step="s1", case="second.yaml", output="x")],
                      {"s1": a, "s1/second.yaml": b}, {"s1": ("tool", "first.yaml")})
    assert doc == {"v": 2.0} and rows[0]["case"] == "second.yaml" and rows[0]["tool"] == "tool"
    with pytest.raises(SeedError):
        seed.apply({}, [Seed(into="v", step="s1", case="third.yaml", output="x")], {"s1": a})
