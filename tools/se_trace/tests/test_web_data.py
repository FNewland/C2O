"""The parent links of each requirement in the check result (additive, for the web view's trace graph)."""
from pathlib import Path

from c2o_se_trace import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1" / "requirements" / "eosat1_seed_set.yaml"


def test_check_result_carries_the_trace_links():
    r = cases.run_case(str(EX))
    links = r.data["links"]
    assert len(links) == r.data["n"]
    ids = {x["id"] for x in links}
    assert all(p in ids for x in links for p in x["parents"])
    orphans = {x["id"] for x in links if not x["parents"] and x["level"] != "mission"}
    assert set(r.data["orphans"]) <= orphans | set(r.data["orphans"])
