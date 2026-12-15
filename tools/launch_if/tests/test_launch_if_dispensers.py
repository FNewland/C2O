"""Dispenser data files: checksums, schema, rules with clause and status; the code holds no limits."""
import re

import pytest

from launch_if_testutil import PKG
from c2o_launch_if.datafiles import verify_all
from c2o_launch_if.dispensers import DispenserError, Dispenser, find_rule, load_dispenser, shipped


def test_checksums():
    assert all(verify_all().values()), verify_all()


def test_shipped_files_and_rules():
    assert set(shipped()) == {"cds-14.1", "exopod-nova", "jssod", "lsp-317", "nrcsd"}
    cds = load_dispenser("cds-14.1")
    r = cds.mass_limit("6U")
    assert (r.value, r.status) == (12.0, "V") and "Table 1" in r.cite()
    assert cds.rule("timer_counts_as_inhibit").cite().endswith("[TO CONFIRM]")
    assert load_dispenser("jssod").mass_limit("6U").value == pytest.approx(7.98)
    lsp = load_dispenser("lsp-317")
    assert find_rule("deploy_delay_min_s", [lsp, cds]).source == "cds-14.1"
    assert find_rule("rf_delay_min_s", [lsp, cds]).source == "lsp-317"


def test_bad_files(tmp_path):
    with pytest.raises(DispenserError, match="schema"):
        Dispenser({"schema": "x"})
    with pytest.raises(DispenserError, match="unknown rules"):
        Dispenser({"schema": "c2o.launch_if.dispenser/1", "id": "u", "rules": {"colour": {"value": 1, "clause": "c"}}})
    with pytest.raises(DispenserError, match="needs value and clause"):
        Dispenser({"schema": "c2o.launch_if.dispenser/1", "id": "u", "slots": {"6U": {"mass_max_kg": 12}}})
    p = tmp_path / "icd.yaml"
    p.write_text("schema: c2o.launch_if.dispenser/1\nid: my-icd\nslots:\n  6U:\n"
                 "    mass_max_kg: {value: 13.5, clause: 'ICD 3.1', status: V}\n", encoding="utf-8")
    assert load_dispenser(str(p)).mass_limit("6U").value == 13.5
    with pytest.raises(DispenserError, match="unknown dispenser"):
        load_dispenser("nope")


def test_code_holds_no_limits():
    """No dispenser number appears as a literal in the source (TOOL_MAP T19 validation)."""
    src = "\n".join(p.read_text(encoding="utf-8") for p in (PKG / "src" / "c2o_launch_if").glob("*.py")
                    if p.name not in ("benchfns.py",))
    for lit in ("12.00", "365.9", "340.5", "226.3", "39.5", "2700", "1800", "6.8", "10.2", "10.8", "1.33"):
        assert not re.search(rf"(?<![\w.]){re.escape(lit)}(?![\w])", src), lit


def test_jssod_w6u_limits_rev_e():
    """JX-ESPC-101133-E clause 2.1.5(1): one W6U mass limit per permitted length (owner ruling 12,
    15 December 2026). The 6.8 kg of the earlier file is in no revision read."""
    j = load_dispenser("jssod")
    assert "W6U" not in j.slots
    for slot, mass, z in (("W6U-340", 10.2, 340.5), ("W6U-366", 10.8, 366.0)):
        r = j.mass_limit(slot)
        assert (r.value, r.status) == (mass, "V") and "2.1.5(1)" in r.clause
        assert j.slot(slot, "envelope_mm").value == {"x": 100.0, "y": 226.3, "z": z}
    assert "JX-ESPC-101133-E" in j.document
    # both figures are the ballistic-number limit of 2.1.5(2) written as a mass (research file 14)
    bn = j.rule("ballistic_number_max_kg_m2").value
    for slot, mass in (("W6U-340", 10.2), ("W6U-366", 10.8)):
        e = j.slot(slot, "envelope_mm").value
        x, y, z = (e[a] / 1e3 for a in "xyz")
        area = (x * y + y * z + z * x) / 3
        assert mass <= bn * 2 * area < mass + 0.1


@pytest.mark.parametrize("disp,slot,mass,cg,length", [
    ("cds-14.1", "1U", 2.0, (20.0, 20.0, 20.0), 113.5),
    ("cds-14.1", "1.5U", 3.0, (20.0, 20.0, 30.0), 170.2),
    ("cds-14.1", "2U", 4.0, (20.0, 20.0, 45.0), 227.0),
    ("cds-14.1", "3U", 6.0, (20.0, 20.0, 70.0), 340.5),
    ("cds-14.1", "12U", 24.0, (45.0, 45.0, 70.0), 366.0),
    ("exopod-nova", "1U", 2.5, (20.0, 20.0, 20.0), 113.5),
    ("exopod-nova", "2U", 4.5, (20.0, 20.0, 45.0), 227.0),
    ("exopod-nova", "3U", 7.0, (20.0, 20.0, 70.0), 340.5),
])
def test_small_slots(disp, slot, mass, cg, length):
    """1U to 3U rows (research files 03 and 14): mass, CG box and length, each with a status."""
    d = load_dispenser(disp)
    assert d.mass_limit(slot).value == mass
    box = d.slot(slot, "cg_box_mm")
    assert tuple(box.value[a] for a in "xyz") == cg
    if disp == "cds-14.1":
        assert d.slot(slot, "envelope_mm").value["z"] == length
        assert box.status == "C" and box.cite().endswith("[TO CONFIRM]")
    else:
        r = d.slot(slot, "rail_length_mm")
        assert (r.value, r.tol, r.status) == (length, 0.5, "C") and box.guideline


def test_cds_lengths_read_on_the_drawings():
    cds = load_dispenser("cds-14.1")
    for slot, z in (("3U", 340.5), ("6U", 366.0), ("12U", 366.0)):
        r = cds.slot(slot, "envelope_mm")
        assert (r.value["z"], r.status) == (z, "V")
    assert cds.rule("deployable_inhibits_min").value == 3


def test_nrcsd_small_slots_and_ground_leg_rule():
    n = load_dispenser("nrcsd")
    assert [n.mass_limit(s).value for s in ("1U", "2U", "3U")] == [2.4, 3.6, 4.8]
    assert n.rule("ground_leg_inhibits_min").value == 1
    assert all(n.slot(s, "mass_max_kg").status == "C" for s in n.slots)
