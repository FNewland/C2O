"""BOM structure, imports and mass roll-up (two routes plus the configuration as a third)."""
import pytest
import yaml

from c2o_mfg.bom import load_bom
from c2o_mfg.cases import run_bom
from c2o_mfg.importers import expand_refs, read_kicad_csv
from c2o_mfg.io import SchemaError
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml

BOM = EXAMPLES / "eosat1_bom_pfm.yaml"


def test_eosat1_mass_three_routes(repo):
    bom = load_bom(BOM)
    tree, memo, _ = bom.mass_tree()
    assert tree == pytest.approx(bom.mass_flat(), abs=1e-12)
    assert tree == pytest.approx(12.0, abs=1e-9)
    # third route: the configuration read directly as YAML (V1 ch01 bookkeeping, D2 X-01)
    cfg = repo / "sim" / "configs" / "eosat1" / "subsystems"
    nodes = {n["name"]: n for n in yaml.safe_load((cfg / "tcs.yaml").read_text())["network"]["nodes"]}
    node_sum = sum(n["mass_kg"] for n in nodes.values() if "mass_kg" in n) + 0.6 + 0.82
    assert node_sum == pytest.approx(10.90, abs=1e-9)     # 0.82 kg iodine unit dry (prop.yaml, tcs.yaml)
    assert tree - memo["EO1-1990"] == pytest.approx(node_sum, abs=1e-9)
    dry = yaml.safe_load((cfg / "prop.yaml").read_text())["sc_dry_mass_kg"]
    assert tree == pytest.approx(dry, abs=1e-9)
    # the AOCS assembly sums to its tcs.yaml node (4 wheels + remainder)
    assert memo["EO1-1400"] == pytest.approx(nodes["aocs"]["mass_kg"], abs=1e-12)
    assert memo["EO1-1100"] + memo["EO1-1190"] - sum(nodes[f"panel_{k}"]["mass_kg"]
                                                     for k in ("px", "mx", "py", "my", "pz", "mz")) \
        == pytest.approx(nodes["structure"]["mass_kg"], abs=1e-9)


def test_eosat1_bom_case_and_cidl():
    res = run_bom(BOM)
    assert res.passed
    assert res.data["cost_point"] == pytest.approx(944.0)          # D2 X-06 hardware lines
    cis = {r["ci"] for r in res.data["cidl"]}
    assert {"1000-PFM", "1230-PFM", "1810-PFM", "1190-PFM", "1140-PFM"} <= cis
    codes = {f["code"] for f in res.data["findings"]}
    assert "no-mass" in codes and not any(f["level"] == "error" for f in res.data["findings"])


def test_explode_and_where_used():
    bom = load_bom(BOM)
    leaves = bom.leaves()
    assert leaves["EO1-1410-001"] == 4 and leaves["EO1-1470-001"] == 6
    assert leaves["EO1-1190-CT24"] == 168                       # two contacts per wire, 84 wires
    assert bom.where_used("EO1-1210-001") == [("EO1-1200", 2.0)]
    # extended quantities: product of quantities along each path
    rows = bom.explode()
    assert all(r["qty_ext"] > 0 for r in rows) and rows[0]["pn"] == "EO1-1000"


def test_harness_import_matches_hand_sum():
    bom = load_bom(BOM)
    wl = yaml.safe_load((EXAMPLES / "eosat1_harness.yaml").read_text())
    by_type = {}
    for w in wl["wires"]:
        by_type[w["type"]] = by_type.get(w["type"], 0) + float(w["length"].split()[0])
    lines = {ln.pn: ln.qty for ln in bom.children("EO1-1190")}
    for t, L in by_type.items():
        assert lines[wl["wire_types"][t]["pn"]] == pytest.approx(L * 1.10)
    assert sum(1 for c in wl["connectors"]) == sum(q for pn, q in lines.items() if "MDM" in pn)


def test_kicad_csv_ranges_dnp_and_grouping():
    assert expand_refs("R1-R3, R7") == ["R1", "R2", "R3", "R7"]
    rows = read_kicad_csv(EXAMPLES / "eosat1_switch_board_kicad_bom.csv")
    assert sum(len(r["refs"]) for r in rows) == 9
    bom = load_bom(BOM)
    kids = {ln.pn: ln for ln in bom.children("EO1-1140")}
    assert "EO1-1140-EO1-SW-SNAP-SPDT" in kids and kids["EO1-1140-EO1-SW-SNAP-SPDT"].refdes == ["SW1", "SW2", "SW3"]
    assert not any("100N" in pn for pn in kids)                 # C1 is DNP
    assert bom.mass_tree()[1]["EO1-1140"] == pytest.approx(0.01963, abs=1e-12)


def test_structural_errors(tmp_path):
    d = copy_examples(tmp_path)
    b = d / "eosat1_bom_pfm.yaml"
    edit_yaml(b, lambda doc: doc["structure"].update({"EO1-1210-001": [{"pn": "EO1-1200", "qty": 1}]}))
    res = run_bom(b)
    assert not res.passed and "cycle" in res.checks[0].detail.lower()
    edit_yaml(b, lambda doc: doc["structure"].pop("EO1-1210-001"))
    edit_yaml(b, lambda doc: doc["structure"]["EO1-1300"].append({"pn": "EO1-9999", "qty": 1}))
    res = run_bom(b)
    assert not res.passed and "EO1-9999" in res.checks[0].detail


def test_allocation_fails_when_mass_grows(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_bom_pfm.yaml", lambda doc: doc["structure"]["EO1-1200"].append({"pn": "EO1-1230-001", "qty": 1}))
    res = run_bom(d / "eosat1_bom_pfm.yaml")
    chk = [c for c in res.checks if c.name.key == "mfg.check.mass_allocation"][0]
    assert not chk.passed and res.data["mass_margin_kg"] == pytest.approx(-0.6)


def test_schema_rules(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / "eosat1_bom_pfm.yaml", lambda doc: doc.update({"colour": "blue"}))
    with pytest.raises(SchemaError):
        load_bom(d / "eosat1_bom_pfm.yaml")
    d2 = copy_examples(tmp_path / "b")
    edit_yaml(d2 / "eosat1_parts.yaml", lambda doc: doc["parts"][2].update({"mass": 2.98}))
    with pytest.raises(Exception, match="unit"):
        load_bom(d2 / "eosat1_bom_pfm.yaml")


def test_pcb_tool_bom_csv_format(tmp_path):
    """The C2O pcb tool writes refs,qty,value,footprint,part,manufacturer,dcl (space-separated refs)."""
    from c2o_mfg.importers import _group_rows
    p = tmp_path / "board_bom.csv"
    p.write_text("refs,qty,value,footprint,part,manufacturer,dcl\n"
                 "R1 R2 R4,3,10k,R_0603,RC0603,Yageo,\nU1,1,LDO,SOT-23-5,TPS7A,TI,EEE-01\n", encoding="utf-8")
    parts, lines = _group_rows(read_kicad_csv(p), {"parent": "B", "pn_field": "part"}, "pcb")
    assert {ln.pn: (ln.qty, ln.refdes) for ln in lines} == {"B-RC0603": (3, ["R1", "R2", "R4"]),
                                                          "B-TPS7A": (1, ["U1"])}
    assert {pt.supplier for pt in parts} == {"Yageo", "TI"}
