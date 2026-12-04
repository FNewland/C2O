"""Benchmark files (published open cases, closed forms, program runs, D3 consistency)."""
import pytest

from c2o_core import bench

from radenv_testutil import BENCH

FILES = sorted(BENCH.glob("*.yaml"))


@pytest.mark.parametrize("path", FILES, ids=lambda p: p.stem)
def test_benchmark_file(path):
    r = bench.Benchmark.from_yaml(path).run()
    assert r.passed, f"{r.case.id}: {r.value} vs {r.case.expected}"


def test_every_method_has_a_benchmark_or_is_labelled():
    from c2o_radenv.cases import METHOD_STATUS
    ids = " ".join(bench.Benchmark.from_yaml(p).method + " " + p.stem for p in FILES)
    published = {"range_energy": "nist", "let_charge": "let-charge", "esp": "ecss_esp", "cutoff": "stormer",
                 "dose_csda_protons": "shieldose2"}
    for m, (status, _) in METHOD_STATUS.items():
        if status == "validated":
            assert published[m].replace("-", "_") in ids.replace("-", "_"), m
        else:
            assert status in ("engineering estimate", "reference code"), m
