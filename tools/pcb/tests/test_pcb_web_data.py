"""The power tree's connections in the result data, for the web view (additive)."""
from pathlib import Path

from c2o_pcb import cases

EX = Path(__file__).resolve().parents[1] / "examples" / "eosat1"


def test_powertree_carries_its_topology():
    r = cases.run_case(str(EX / "obc_powertree.yaml"))
    top = r.data["topology"]
    assert top["source"] == "VBUS"
    by = {e["name"]: e for e in top["elements"]}
    assert by["buck33"] == {"name": "buck33", "type": "buck", "from": "VBUS", "to": "V3V3"}
    assert by["core"]["from"] == "V1V8" and by["core"]["to"] is None
    assert r.data["budget"]["allocation_W"] == 3.0                      # existing data unchanged
