"""Travellers: inspection rules (D4 Ch. 1 and 13, PA-05)."""
import pytest

from c2o_mfg.cases import run_traveller
from c2o_mfg.io import SchemaError
from c2o_mfg.traveller import load_traveller
from mfg_testutil import EXAMPLES, copy_examples, edit_yaml

H = "eosat1_traveller_harness.yaml"


def test_examples_complete():
    t = load_traveller(EXAMPLES / H)
    assert t.complete and not t.violations()
    c = t.counts()
    assert c == {"steps": 10, "MIP": 4, "KIP": 4, "closed": 10, "open": 0, "failed": 0}
    assert t.hours == pytest.approx(sum(s.time_h for s in t.steps)) == pytest.approx(54.25)
    assert run_traveller(EXAMPLES / "eosat1_traveller_switch_board.yaml").passed


@pytest.mark.parametrize("edit,needle", [
    (lambda d: d["steps"][4]["record"].update({"inspector": "A. Tremblay"}), "also the operator"),
    (lambda d: d["steps"][4]["record"].update({"inspector": ""}), "without an inspector"),
    (lambda d: d["steps"][2]["record"].update({"result": "open"}), "while hold point 30"),
    (lambda d: d["steps"][3]["record"].update({"result": "fail"}), "without an NCR"),
    (lambda d: d["steps"][7]["record"].update({"result": "done"}), "record pass or fail"),
])
def test_violations(tmp_path, edit, needle):
    d = copy_examples(tmp_path)
    edit_yaml(d / H, edit)
    res = run_traveller(d / H)
    assert not res.passed and needle in res.checks[0].detail


def test_open_traveller_is_incomplete_but_legal(tmp_path):
    d = copy_examples(tmp_path)

    def reopen(doc):
        for s in doc["steps"][7:]:
            s["record"] = {}
    edit_yaml(d / H, reopen)
    t = load_traveller(d / H)
    assert not t.complete and not t.violations()


def test_step_order_and_keys(tmp_path):
    d = copy_examples(tmp_path)
    edit_yaml(d / H, lambda doc: doc["steps"][1].update({"n": 5}))
    with pytest.raises(SchemaError, match="increase"):
        load_traveller(d / H)
    edit_yaml(d / H, lambda doc: doc["steps"][1].update({"n": 20, "inspection": "QIP"}))
    with pytest.raises(SchemaError):
        load_traveller(d / H)
