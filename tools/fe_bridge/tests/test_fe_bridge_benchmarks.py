"""Every benchmark file passes (or is skipped when Gmsh/CalculiX are absent); method status."""

from fe_bridge_testutil import BENCH
from c2o_fe_bridge import validation


def test_all_benchmarks_pass():
    outs = validation.outcomes()
    assert len(outs) == len(list(BENCH.glob("*.yaml"))) >= 15
    failed = [(o.case.id, o.result.value, o.case.expected) for o in outs if o.result is not None and not o.passed]
    assert not failed


def test_every_family_has_a_published_benchmark(fe):
    import pytest
    if any(o.skipped for o in validation.outcomes()):
        pytest.skip("a benchmark was not run: " + "; ".join(o.skipped for o in validation.outcomes() if o.skipped))
    for fam in validation.FAMILIES:
        published = [o for o in validation.outcomes() if validation.family(o.case) == fam and o.case.status == "V"]
        assert published, fam
        assert validation.status(fam) == validation.VALIDATED


def test_benchmark_citations_complete():
    for o in validation.outcomes():
        c = o.case
        assert c.citation and c.date_checked and c.status in ("V", "C", "closed form", "consistency"), c.id
        if c.status in ("V", "C"):
            assert c.url.startswith("https://"), c.id
        assert validation.family(c) in validation.FAMILIES, c.id
