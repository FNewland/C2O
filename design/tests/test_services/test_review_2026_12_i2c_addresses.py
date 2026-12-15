"""I2C addresses come from the part, never from its role (finding P-04 of 15e, December 2026)."""
from __future__ import annotations

from spacecdf_server.services import electrical_rules as er
from spacecdf_server.services.electrical_kb import part_i2c_addresses

CFG = er.load_config()


def _el(eid, name, kb=None, **extra):
    return {"id": eid, "name": name, "element_type": "component", "kb_component_id": kb, **extra}


ELS = {e["id"]: e for e in [
    _el("obc", "OBC", "obc-isis-iobc"),
    _el("trx", "UHF transceiver", "txr-isis-trxvu"),                 # real addresses 0x60 / 0x61
    _el("sun", "Sun sensor", "ss-solarmems-nanossoc-d60"),            # real address 0x60: a true clash
    _el("mtq", "Magnetorquer board", "mtq-isis-imtq"),                # real address 0x10
    _el("eps", "EPS", "eps-gom-nanopow-p31us"),                       # record holds no address
    _el("own", "Team sensor", None, performance={"i2c_address": "0x29"}),
    _el("cst", "Custom board", None),
]}


def _plan(proto, ids, existing=None):
    out = {"nodes": {}}
    members = [("obc", "master", None, None)] + [(i, "node", f"if-{i}", None) for i in ids]
    er._plan_nodes("s1", "bus1", proto, members, None, ELS, CFG, existing or {}, out)
    return {n["element_id"]: n for n in out["nodes"].values()}


def _checks(nodes, proto="I2C"):
    rows = {"rails": [], "lines": [], "ports": [],
            "buses": [{"id": "bus1", "name": f"{proto}-A", "protocol": proto, "status": "suggested"}],
            "nodes": [{**n, "status": "suggested"} for n in nodes.values()]}
    return er.run_checks(list(ELS.values()), [], rows, CFG)


def test_real_addresses_are_read_from_element_kb_and_gencube():
    assert part_i2c_addresses(ELS["own"]) == ([0x29], "element")
    from spacecdf_server.services.rule_inputs import kb_component
    assert part_i2c_addresses(ELS["trx"], kb_component(ELS["trx"])) == ([0x60, 0x61], "kb")
    assert part_i2c_addresses(ELS["eps"], kb_component(ELS["eps"])) == ([], "")
    assert part_i2c_addresses({}, {"i2c_address": ["0x2B", "bad", 300]}) == ([0x2B], "kb")


def test_i2c_nodes_take_the_parts_address_or_stay_unknown():
    nodes = _plan("I2C", ["trx", "mtq", "eps", "own", "cst"])
    assert nodes["trx"]["address"] == 0x60 and nodes["mtq"]["address"] == 0x10 and nodes["own"]["address"] == 0x29
    assert nodes["eps"]["address"] is None and nodes["cst"]["address"] is None     # nothing invented by role
    assert nodes["obc"]["address"] is None and nodes["obc"]["role"] == "master"
    # the role plan would have given the EPS 0x10 and the custom board a block address
    assert 0x10 not in (nodes["eps"]["address"], nodes["cst"]["address"])


def test_can_keeps_the_address_plan():
    nodes = _plan("CAN", ["eps", "cst"])
    assert nodes["obc"]["address"] == 1 and nodes["eps"]["address"] is not None and nodes["cst"]["address"] is not None
    assert len({n["address"] for n in nodes.values()}) == 3


def test_a_typed_or_accepted_address_is_kept_and_an_old_proposal_is_not():
    nid = er.det_id("nodes", "s1", "bus1", "eps")
    typed = _plan("I2C", ["eps"], {nid: {"address": 0x2A, "edited": True, "status": "suggested"}})
    assert typed["eps"]["address"] == 0x2A
    accepted = _plan("I2C", ["eps"], {nid: {"address": 0x2A, "status": "accepted"}})
    assert accepted["eps"]["address"] == 0x2A
    old = _plan("I2C", ["eps"], {nid: {"address": 0x10, "status": "suggested"}})
    assert old["eps"]["address"] is None


def test_unknown_address_is_reported_and_is_not_a_pass():
    found = _checks(_plan("I2C", ["mtq", "eps", "cst"]))
    unknown = [f for f in found if f["id"].startswith("DATA-ADDR-UNKNOWN")]
    assert {f["element_ids"][0] for f in unknown} == {"eps", "cst"}
    assert all(f["severity"] == "caution" and f["values"]["status"] == "address unknown: define or upload"
               for f in unknown)
    assert "address unknown: define it" in unknown[0]["message"]["en"]
    assert "adresse I2C inconnue" in unknown[0]["message"]["fr"]
    bus = [f for f in found if f["id"] == "DATA-ADDR-NOT-CHECKED:bus1"]
    assert len(bus) == 1 and bus[0]["values"] == {"unknown": 2, "devices": 3, "status": "not checked"}
    assert not [f for f in found if f["id"].startswith("DATA-ADDR-UNKNOWN") and "obc" in f["element_ids"]]
    # all addresses known: no unknown finding, no bus caveat
    clean = _checks(_plan("I2C", ["mtq", "own"]))
    assert not [f for f in clean if f["id"].startswith(("DATA-ADDR-UNKNOWN", "DATA-ADDR-NOT-CHECKED", "DATA-ADDR-DUP"))]


def test_a_real_clash_between_two_parts_is_found():
    found = _checks(_plan("I2C", ["trx", "sun", "mtq"]))
    dup = [f for f in found if f["id"].startswith("DATA-ADDR-DUP")]
    assert {e for f in dup for e in f["element_ids"]} == {"trx", "sun"}
    assert all(f["values"]["address"] == 0x60 for f in dup)


def test_the_second_address_of_a_part_is_checked_too():
    nodes = _plan("I2C", ["trx", "own"])
    nodes["own"]["address"] = 0x61                   # the transmitter half of the radio
    dup = [f for f in _checks(nodes) if f["id"].startswith("DATA-ADDR-DUP")]
    assert {e for f in dup for e in f["element_ids"]} == {"trx", "own"} and dup[0]["values"]["address"] == 0x61


def test_can_buses_get_no_unknown_address_finding():
    nodes = _plan("CAN", ["eps"])
    nodes["eps"]["address"] = None
    assert not [f for f in _checks(nodes, "CAN") if "UNKNOWN" in f["id"] or "NOT-CHECKED" in f["id"]]
