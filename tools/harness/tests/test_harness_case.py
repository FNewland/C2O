"""The EOSAT-1 harness case, AIT tables, WireViz, CLI, i18n and the licence boundary."""
import ast
import json
import math
import re

import pytest
import yaml

from harness_testutil import EXAMPLES, NIST, PKG
from c2o_harness import cli, data, wire
from c2o_harness import wireviz as wv
from c2o_harness.cases import CaseError, run_case


def test_eosat1_case_fails_on_purpose_and_pins_d4_numbers(eosat1_run):
    r = eosat1_run
    assert not r.passed                                   # D4-DR-13 and the nadir feed (see README)
    ids = {f["id"] for f in r.findings}
    assert {"TRIP-PWR_payload", "RF-RF_sband_patch_nadir"} <= ids
    exp = [c for c in r.checks if c.key == "expected"]
    assert exp and all(c.passed for c in exp)
    failing = {c.kw.get("net") for c in r.checks if c.fail and not c.passed}
    assert failing == {"PWR_obc", "PWR_payload", "RF_sband_patch_nadir"}


def test_conductor_count_from_the_net_list(eosat1_run):
    """Independent count: 2 conductors per point-to-point pair net (times paralleled contacts),
    2 per segment of a daisy-chained bus, 1 per coax."""
    h = eosat1_run.harness
    raw = yaml.safe_load((EXAMPLES / "eosat1_harness.yaml").read_text(encoding="utf-8"))
    n = 9 * 2 + 3                                         # nine PDM lines, three RF feeds
    for x in raw["nets"]:
        n += 2 * (len(x["bus"]) - 1) if "bus" in x else 2
    n += sum(2 * (h.nets[k].multiplicity - 1) for k in h.nets if k.startswith("PWR_"))
    assert len(h.conductors) == n == eosat1_run.data["totals"]["conductors"]


def test_wiring_list_agrees_with_pin_allocation(eosat1_run):
    h = eosat1_run.harness
    for c in h.conductors:
        for end in (c.a, c.b):
            net, rk = h.allocations[f"{end[0]}.{end[1]}"].pins[end[2]]
            assert net == c.net and rk.split("_")[0] == c.role


def test_drop_and_conductor_mass_by_hand(eosat1_run):
    h, a = eosat1_run.harness, eosat1_run.analysis
    for name in ("PWR_fpa_cooler", "PWR_prop", "PWR5_GPS"):
        cs = [c for c in h.conductors if c.net == name]
        rp = wire.resistance_per_m(cs[0].awg, 333.15)
        n_par = len(cs) / 2                                   # supply and return paralleled alike
        assert a.nets[name].drop_V == pytest.approx(sum(c.current_A * rp * c.length_m for c in cs) / n_par,
                                                    rel=1e-12)
    cu = sum(NIST[c.awg][2] * 1e-3 * 1.03 * c.length_m for c in h.conductors if not c.coax)
    assert a.mass["conductor_kg"] == pytest.approx(cu, rel=5e-3)      # NIST Table 12 kg/km route


def test_ait_tables_counts_levels_and_continuity(eosat1_run):
    h, ait = eosat1_run.harness, eosat1_run.ait
    nc, ns = len(h.conductors), len(h.shields)
    assert ait["counts"]["continuity"] == nc + ns
    assert ait["counts"]["dwv"] == ait["counts"]["ir"] == nc + ns
    assert ait["counts"]["bond"] == len(h.units) + 1
    assert ait["counts"]["isolation"] == len(h.units) - 1 + 1
    assert ait["order"] == ["continuity", "dwv", "ir"]
    # Micro-D 600 V rms (x sqrt 2 for the dc test) < 1500 V dc; SMA 750 V rms on the two S-band
    # feeds (core and shield each); MMCX 500 V rms on the UHF feed
    assert ait["dwv_levels"] == {"849 V dc": nc + ns - 6, "1061 V dc": 4, "707 V dc": 2}
    assert ait["dwv_V"] == pytest.approx(707.0)
    assert all(r.get("flag") for r in ait["tests"] if r["kind"] == "dwv")
    w = h.conductors[0]
    row = next(r for r in ait["tests"] if r["kind"] == "continuity" and r["item"].startswith(w.id + " "))
    rnom = wire.resistance_per_m(w.awg, 293.15) * w.length_m
    assert row["expected"] == pytest.approx(rnom, abs=1e-6) and row["limit"] == pytest.approx(rnom + 0.016, abs=1e-6)


def test_spacecdf_phase_a_allocation(repo, eosat1_run):
    """SpaceCDF Phase A has no harness model, only a heritage mass fraction (5 % of dry mass
    for the 'micro' class, which SpaceCDF maps to 6U). The bottom-up estimate must fit inside it."""
    src = (repo / "design/packages/spacecdf-common/src/spacecdf_common/physics/heritage_mass.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    fr = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.AnnAssign)
              and getattr(n.target, "id", "") == "MASS_FRACTIONS")["harness"]["micro"]
    from c2o_core import eosat1
    dry = float(eosat1.load(repo / "sim/configs/eosat1").get("subsystems/aocs.yaml:mass_properties.mass_kg").v)
    alloc = fr * dry
    assert alloc == pytest.approx(0.60)
    assert eosat1_run.analysis.mass["total_kg"] < alloc


@pytest.mark.skipif(not wv.available(), reason="WireViz or Graphviz not installed")
def test_wireviz_bom_is_a_second_route_for_lengths(eosat1_run, tmp_path):
    rr = wv.run(eosat1_run.harness, tmp_path)
    assert rr.ok, rr.stderr
    assert rr.version.startswith("WireViz")
    total, n = wv.bom_wire_length((tmp_path / "harness.bom.tsv").read_text(encoding="utf-8"))
    assert total == pytest.approx(sum(c.length_m for c in eosat1_run.harness.conductors), abs=0.01)
    assert (tmp_path / "harness.svg").stat().st_size > 1000


def test_wireviz_yaml_is_plain_data(eosat1_run):
    doc = yaml.safe_load(wv.to_yaml(eosat1_run.harness))
    assert set(doc) == {"metadata", "connectors", "cables", "connections"}
    assert len(doc["connections"]) == len(eosat1_run.harness.conductors)


def _case(tmp_path, body):
    p = tmp_path / "c.yaml"
    p.write_text(body, encoding="utf-8")
    return p


SMALL = """schema: c2o.harness.case/1
title: two boxes
units:
  - {id: A, position_m: [0, 0, 0], ground_tie: true, connectors: [{id: J1, family: micro-d, classes: [power, signal]}]}
  - {id: B, position_m: [0.2, 0, 0], connectors: [{id: J1, family: micro-d, classes: [power, signal]}]}
nets:
  - {id: P, type: power, from: A, to: B, power: "20 W", voltage: {min: "24 V", max: "34 V"}, trip: "2.5 A"}
  - {id: S, type: asm, from: B, to: A}
rules: {shield_termination: single_end, wire_rating_c: 150, max_awg: {power: 28, signal: 26}}
"""


def test_small_case_gauge_trip_and_shield_finding(tmp_path):
    r = run_case(_case(tmp_path, SMALL))
    x = r.analysis.nets["P"]
    assert x.awg == 26 and x.governs == "current"           # 28 AWG has no MSFC rating
    assert any(f["id"] == "SHIELD-S" for f in r.findings)    # ECSS-E-ST-50-14C both ends vs project
    t = run_case(_case(tmp_path, SMALL.replace("max_awg:", "size_to_trip: true, max_awg:")))
    assert t.analysis.nets["P"].awg < 26 and not t.analysis.nets["P"].trip_over_derated


def test_refusals(tmp_path):
    with pytest.raises(Exception, match="unknown keys"):
        run_case(_case(tmp_path, SMALL + "colour: blue\n"))
    with pytest.raises(Exception, match="unit"):
        run_case(_case(tmp_path, SMALL.replace('power: "20 W"', "power: 20 W extra")))
    bad = "schema: c2o.harness.lines/1\nlines: []\nbus: {v_min: \"24 V\"}\nlength: 0.5\n"
    with pytest.raises(Exception):
        run_case(_case(tmp_path, bad))
    with pytest.raises(CaseError):
        run_case(_case(tmp_path, "schema: c2o.other/1\n"))


def test_cli_commands(tmp_path, capsys):
    assert cli.main(["wire", "--awg", "24", "--temp", "60 degC", "--length", "0.5 m", "--current", "0.458",
                     "--format", "json"]) == 0
    d = json.loads(capsys.readouterr().out)
    assert d["mohm_per_m"] == pytest.approx(wire.resistance_per_m(24, 333.15) * 1e3)
    assert cli.main(["derate", "--awg", "24", "--n", "18", "--rating", "150"]) == 0
    assert "1.5275" in capsys.readouterr().out
    assert cli.main(["validate"]) == 0
    assert "| pass |" in capsys.readouterr().out
    rc = cli.main(["case", "--input", str(EXAMPLES / "eosat1_harness.yaml"), "--out", str(tmp_path), "--plot"])
    assert rc == 1
    for f in ("harness_result.md", "NUMBERS.md", "icd.md", "wiring_list.md", "ait_tests.yaml", "ait_tests.md",
              "harness.yml", "harness_routing.png"):
        assert (tmp_path / f).is_file(), f
    ait = yaml.safe_load((tmp_path / "ait_tests.yaml").read_text(encoding="utf-8"))
    assert ait["schema"] == "c2o.harness.ait_tests/1"
    assert cli.main(["wirelist", "--input", str(EXAMPLES / "eosat1_harness.yaml"), "--csv",
                     str(tmp_path / "w.csv")]) == 1
    assert len((tmp_path / "w.csv").read_text(encoding="utf-8").splitlines()) == 1 + 73
    assert cli.main(["lines", "--input", str(EXAMPLES / "s3_we10_2_drop.yaml")]) == 0


def test_french_is_complete(capsys):
    en = yaml.safe_load((PKG / "src/c2o_harness/i18n/en.yaml").read_text(encoding="utf-8"))
    fr = yaml.safe_load((PKG / "src/c2o_harness/i18n/fr.yaml").read_text(encoding="utf-8"))
    assert set(en) == set(fr)
    for k in en:
        assert set(re.findall(r"{(\w+)}", en[k])) == set(re.findall(r"{(\w+)}", fr[k])), k
    cli.main(["case", "--input", str(EXAMPLES / "eosat1_harness.yaml"), "--lang", "fr"])
    out = capsys.readouterr().out
    assert "Vérifications" in out and "Affectation des broches" in out and "Checks" not in out
    cli.main(["tests", "--input", str(EXAMPLES / "eosat1_harness.yaml"), "--lang", "fr"])
    assert "tenue diélectrique" in capsys.readouterr().out


def test_licence_boundary_and_manifest():
    for path in (PKG / "src" / "c2o_harness").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"^\s*(from|import)\s+(smo_|wireviz)", text, re.M), path
    assert data.check_manifest() == []


def test_validation_document_lists_every_benchmark():
    from c2o_harness.validation_doc import document
    from c2o_core import bench
    res = bench.run(bench.load_dir(PKG / "benchmarks"))
    text = document(res)
    assert all(r.passed for r in res) and len(res) == len(list((PKG / "benchmarks").glob("*.yaml")))
    for r in res:
        assert r.case.title.split("(")[0].strip()[:30] in text
