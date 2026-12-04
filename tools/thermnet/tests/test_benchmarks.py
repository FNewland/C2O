"""Every benchmark file passes; the method status table follows them."""
import pytest

from c2o_core import bench

from thermnet_paths import BENCH
from c2o_thermnet import methods


@pytest.mark.parametrize("path", sorted(BENCH.glob("*.yaml")), ids=lambda p: p.stem)
def test_benchmark_file(path, repo):
    b = bench.Benchmark.from_yaml(path)
    assert b.id == path.stem
    r = b.run()
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"
    assert b.citation and b.status in ("V", "C", "closed form", "consistency")
    if b.status == "V":
        assert b.url.startswith("http")


def test_every_listed_benchmark_exists():
    ids = {p.stem for p in BENCH.glob("*.yaml")}
    for m, need in methods.METHODS.items():
        assert set(need) <= ids, m


def test_method_status(repo):
    assert methods.status("viewfactor.closed_form").startswith("validated")
    assert methods.status("transient.implicit").startswith("validated")
    assert methods.status("mli.lockheed") == "engineering estimate"     # no published value reproduced
    assert methods.status("no.such.method") == "engineering estimate"
