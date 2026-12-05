"""TM/TC dictionaries: EOSAT-1, XTCE and F Prime readers, diff, export round trip."""
import json
import xml.etree.ElementTree as ET

import pytest
import yaml

from fsw_kit_testutil import BENCH, EXAMPLES
from c2o_fsw_kit import dictionary as dct


@pytest.fixture(scope="module")
def eos(cfg_root):
    return dct.load_eosat1(cfg_root)


@pytest.fixture(scope="module")
def xtce(cfg_root):
    return dct.load_xtce(cfg_root / "xtce" / "eosat1.xml")


def test_eosat1_reader(eos):
    assert eos.counts() == {"commands": 220, "telemetry": 459, "events": 156, "parameters": 0, "hk_sids": 11}
    c = eos.commands["AOCS_SLEW_TO"]
    assert (c.service, c.subtype, c.func_id) == (8, 1, 10)
    assert [a.type for a in c.args] == ["f32"] * 5
    assert eos.telemetry["eps.bat_voltage"].type == "u16" and eos.telemetry["eps.bat_voltage"].id == 0x0100
    assert all(len(v) == 40 for v in eos.meta.values())           # git blob SHAs of the four files


def test_we63_numbers(eos, xtce):
    d = dct.diff(eos, xtce, sections=("commands", "telemetry"))
    c, t = d.sections["commands"], d.sections["telemetry"]
    assert (len(c.matched), c.only_a, c.only_b, c.mismatches) == (220, [], [], [])
    assert (len(t.matched), t.only_a, len(t.only_b), t.mismatches) == (459, [], 13, [])
    assert all(n.startswith(("ccsds_", "pus_", "hk_")) for n in t.only_b)
    assert d.hk["without_container"] == [7, 8, 9, 11]             # S7-DR-14
    assert d.rule == "xtce" and not d.clean


def test_xtce_independent_count(cfg_root):
    """Second route for WE6.3: plain ElementTree and yaml, no tool code."""
    ns = "{http://www.omg.org/spec/XTCE/20180204}"
    root = ET.parse(cfg_root / "xtce" / "eosat1.xml").getroot()
    mc = {e.get("name") for e in root.iter(ns + "MetaCommand")}
    pars = {e.get("name") for e in root.iter(ns + "Parameter")}
    cat = {c["name"] for c in yaml.safe_load((cfg_root / "commands/tc_catalog.yaml").read_text())["commands"]}
    pl = yaml.safe_load((cfg_root / "telemetry/parameters.yaml").read_text())["parameters"]
    assert len(mc) == len(cat) == 220 and mc == cat
    assert len(pl) == 459 and len(pars) == 472  # iodine thruster: -5 retired, +6 new (2026-12)
    assert {p["name"].replace(".", "_") for p in pl} <= pars


def test_xtce_argument_types_resolved(eos, xtce):
    a = xtce.commands["AOCS_SET_MODE"].args
    assert [(x.name, x.type) for x in a] == [("mode", "u8")]      # enumerated type, 8-bit unsigned
    assert xtce.commands["AOCS_SET_MODE"].func_id == 0
    assert xtce.commands["MEM_LOAD"].args[-1].type == "var"


def test_fprime_round_trip(eos, tmp_path):
    p = dct.write_fprime(eos, tmp_path / "e.json")
    fp = dct.load_fprime(p)
    assert fp.counts()["commands"] == 220 and fp.name == "EOSAT1"
    d = dct.diff(eos, fp, compare_ids=True)
    assert d.clean and d.rule == "fprime"
    doc = json.loads(p.read_text())
    assert set(doc) >= {"metadata", "typeDefinitions", "commands", "events", "telemetryChannels", "parameters",
                        "records", "containers", "telemetryPacketSets", "constants"}
    ops = [c["opcode"] for c in doc["commands"]]
    assert len(set(ops)) == len(ops)
    # an injected difference is found
    doc["commands"][0]["formalParams"][0]["type"] = {"name": "U32", "kind": "integer", "size": 32, "signed": False}
    del doc["telemetryChannels"][0]
    (tmp_path / "bad.json").write_text(json.dumps(doc))
    d2 = dct.diff(eos, dct.load_fprime(tmp_path / "bad.json"))
    assert len(d2.sections["commands"].mismatches) == 1 and len(d2.sections["telemetry"].only_a) == 1


def test_fprime_spec_example():
    d = dct.load_fprime(BENCH / "data" / "fprime_spec_example.json")
    assert d.counts() == {"commands": 3, "telemetry": 1, "events": 1, "parameters": 1, "hk_sids": 0}
    assert d.commands["M.c1.CommandString"].opcode == 257
    assert d.commands["M.c1.CommandString"].args[0].type == "other:M.StringArray"
    assert d.telemetry["M.c1.Channel1"].type == "i32" and d.telemetry["M.c1.Channel1"].id == 260
    assert d.events["M.c1.Event1"].severity == "ACTIVITY_HI"
    assert d.parameters["M.c1.Parameter1"].id == 258
    assert d.meta["dictionarySpecVersion"] == "1.0.0"


def test_trailing_commas_and_errors(tmp_path):
    (tmp_path / "t.json").write_text('{"metadata": {"deploymentName": "x",}, "commands": [],}')
    assert dct.load_fprime(tmp_path / "t.json").name == "x"
    (tmp_path / "n.json").write_text('{"a": 1}')
    with pytest.raises(dct.DictionaryError):
        dct.load_fprime(tmp_path / "n.json")
    with pytest.raises(dct.DictionaryError):
        dct.load("csv")
    with pytest.raises(dct.DictionaryError):
        dct.load("fprime")


def test_reduced_fprime_example(eos):
    fp = dct.load_fprime(EXAMPLES / "fprime_eosat1_reduced.json")
    m = yaml.safe_load((EXAMPLES / "fprime_eosat1_map.yaml").read_text())
    d = dct.diff(eos, fp, {k: m[k] for k in ("commands", "telemetry", "events")}, scope={"mapped": True},
                 compare_ids=True)
    what = sorted(x["what"] for x in d.sections["commands"].mismatches)
    assert what == ["argument 1 name line_index vs line", "argument 5 (rate_dps) type f32 vs f64"]
    assert fp.telemetry["EOSAT1Ref.aocs.Mode"].type == "u8"          # enum representation type
    assert len(d.sections["telemetry"].mismatches) == 3             # u16 HK packing vs F32 engineering value
    # services scope
    s = dct.diff(eos, fp, scope={"services": [17]})
    assert s.sections["commands"].n_a == 1
