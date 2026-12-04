"""Every EOSAT-1 number listed in examples/eosat1/d3_reference_numbers.yaml is reproduced."""
import pytest

from c2o_radenv import validation

ITEMS = validation.reference_numbers()


@pytest.mark.parametrize("item", ITEMS, ids=[f"{i['id']}:{i['label'][:40]}" for i in ITEMS])
def test_d3_number(item):
    got, ok, rel = validation.check_reference(item)
    assert ok, f"{item['label']}: tool {got:.6g} vs book {item['value']} ({100*rel:.3f} %)"


def test_examples_all_run_and_pass():
    from radenv_testutil import EXAMPLES, case
    for p in sorted(EXAMPLES.glob("eosat1_*.yaml")):
        r = case(p.name)
        assert r.passed, (p.name, [c.name() for c in r.checks if not c.passed])
        assert r.rows, p.name
