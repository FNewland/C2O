"""Dispenser data files: checksums, schema, rules with clause and status; the code holds no limits."""
import re

import pytest

from launch_if_testutil import PKG
from c2o_launch_if.datafiles import verify_all
from c2o_launch_if.dispensers import DispenserError, Dispenser, find_rule, load_dispenser, shipped


def test_checksums():
    assert all(verify_all().values()), verify_all()


def test_shipped_files_and_rules():
    assert set(shipped()) == {"cds-14.1", "exopod-nova", "jssod", "lsp-317"}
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
    for lit in ("12.00", "365.9", "340.5", "226.3", "39.5", "2700", "1800", "6.8", "1.33"):
        assert not re.search(rf"(?<![\w.]){re.escape(lit)}(?![\w])", src), lit
