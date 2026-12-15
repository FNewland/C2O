"""Stack pin check through the GenCube core, and the GenCube part source
(findings B-01, K-01, K-19 of 15e; December 2026)."""
from __future__ import annotations

import builtins

import pytest

from spacecdf_server.services import stack_gencube as sg

OPEN = ["spacelab.obdh2", "libre-space.satnogs-comms.v0-3", "acubesat.obc-adcs.v2-5"]   # public pin tables


def _b(name, ref=None, kb_id=None):
    return {"name": name, "element_id": name.lower().replace(" ", "-"), "kb_id": kb_id, "gencube_ref": ref}


@pytest.fixture
def no_gencube(monkeypatch):
    """Make ``import gencube`` fail, as on a machine without the pinned copy."""
    import sys
    from spacecdf_kb import sources
    real = builtins.__import__

    def fake(name, *a, **k):
        if name == "gencube" or name.startswith("gencube."):
            raise ImportError("gencube not installed (test)")
        return real(name, *a, **k)

    for mod in [m for m in sys.modules if m == "gencube" or m.startswith("gencube.")]:
        monkeypatch.delitem(sys.modules, mod)
    monkeypatch.setattr(builtins, "__import__", fake)
    sources.reset_core_source()
    yield
    sources.reset_core_source()


def test_no_stack_board_is_not_evaluated():
    r = sg.pin_check([])
    assert r["status"] == "not_evaluated" and r["state"] == "no_boards"


def test_without_gencube_the_result_is_not_checked_never_pass(no_gencube):
    r = sg.pin_check([_b("OBC", OPEN[0]), _b("Radio", OPEN[1])])
    assert r["state"] == "not_checked" and r["status"] == "warn" and r["status"] != "pass"
    assert r["detail"][0].startswith("Not checked: pin data missing")
    assert r["detail"][1].startswith("Non vérifié : données de brochage manquantes")
    assert [u["board"] for u in r["uploads"]] == ["OBC", "Radio"]


def test_kb_and_rules_still_work_without_gencube(no_gencube):
    from spacecdf_kb.loader import KnowledgeBase
    from spacecdf_kb.sources import core_status, list_components
    assert core_status()["available"] is False and "not installed" in core_status()["message"]["en"]
    assert len(KnowledgeBase().search_components(include_hidden=True)) == 251
    recs = list_components("obcs")
    assert recs and all(r["source_kind"] == "yaml" for r in recs)
    assert all(set(r["completeness"]["groups"].values()) == {"missing"} for r in recs)
    assert KnowledgeBase().get_component(None, "gencube:isispace.iobc") is None


def test_boards_without_a_link_or_without_pins_give_the_upload_list():
    pytest.importorskip("gencube.core")
    r = sg.pin_check([_b("Open OBC", OPEN[0]), _b("Unlinked board"), _b("TRXVU", "isispace.trxvu")])
    assert r["state"] == "not_checked" and r["status"] in ("warn", "fail") and r["profile"] == "GC-A"
    assert "Not checked: pin data missing for 2 of 3 stack board(s)" in r["detail"][0]
    ups = {u["board"]: u for u in r["uploads"]}
    assert set(ups) == {"Unlinked board", "TRXVU"}
    assert "no GenCube part record linked" in ups["Unlinked board"]["message"]["en"]
    assert "pin table missing in GenCube record isispace.trxvu" in ups["TRXVU"]["message"]["en"]
    assert "téléverser" in ups["TRXVU"]["message"]["fr"]
    assert r["checked"] == ["Open OBC"]


def test_kb_records_map_to_gencube_parts_through_gencube_ref():
    pytest.importorskip("gencube.core")
    assert sg.gencube_ref_of(_b("TRXVU", kb_id="txr-isis-trxvu")) == ("isispace.trxvu", {})
    assert sg.gencube_ref_of(_b("iOBC", kb_id="gencube:isispace.iobc")) == ("isispace.iobc", {})
    assert sg.gencube_ref_of({"name": "x", "gencube_ref": {"id": "a.b", "options": {"k": "v"}}}) == ("a.b", {"k": "v"})
    assert sg.gencube_ref_of(_b("Sun sensor", kb_id="ss-nss-css-01")) == (None, {})


def test_conflicting_open_boards_fail_with_findings_per_pin():
    pytest.importorskip("gencube.core")
    r = sg.pin_check([_b("OBDH", OPEN[0]), _b("COMMS", OPEN[1]), _b("ADCS OBC", OPEN[2])])
    assert r["state"] == "checked" and r["status"] == "fail" and not r["uploads"]
    assert r["checked"] == ["OBDH", "COMMS", "ADCS OBC"]
    pins = {f["pin"] for f in r["findings"] if f["severity"] == "error"}
    assert "H1-7" in pins and all(set(f["message"]) == {"en", "fr"} for f in r["findings"])
    assert {a["board"] for a in r["adapters"]} == {"OBDH", "COMMS", "ADCS OBC"}


def test_one_complete_board_never_passes_while_other_data_groups_are_missing():
    pytest.importorskip("gencube.core")
    r = sg.pin_check([_b("OBDH", OPEN[0])])
    assert r["status"] in ("warn", "fail") and r["state"] in ("checked", "checked_incomplete")
    if r["status"] == "warn":
        assert r["incomplete_groups"] or [f for f in r["findings"] if f["severity"] == "warning"]


def test_stack_builder_item_replaces_the_vendor_count():
    pytest.importorskip("gencube.core")
    import inspect
    from spacecdf_server.services import stack_builder as sb
    src = inspect.getsource(sb.run_checks)
    assert "pin_check(" in src and "one vendor" not in src and "mixed" not in src


# --- the GenCube part source ---------------------------------------------------------------------

def test_core_source_lists_parts_with_completeness_flags():
    pytest.importorskip("gencube.core")
    from spacecdf_kb.sources import GROUPS, core_source, core_status, list_components
    st = core_status()
    assert st["available"] and st["tiers"] == ["public"] and st["parts"] >= 30
    obcs = {r["id"]: r for r in list_components("obcs", source="gencube")}
    iobc = obcs["gencube:isispace.iobc"]
    assert iobc["manufacturer"] == "ISISPACE" and iobc["category"] == "obc" and iobc["source_kind"] == "gencube"
    assert iobc["gencube_ref"] == {"id": "isispace.iobc", "options": {}}
    assert set(iobc["completeness"]["groups"]) == set(GROUPS) and iobc["completeness"]["linked"]
    assert iobc["completeness"]["groups"]["pins"] == "missing" and iobc["completeness"]["needs_upload"]
    assert iobc["provenance"]["tier"] == "public"
    obdh = obcs["gencube:spacelab.obdh2"]
    assert obdh["completeness"]["groups"]["pins"] == "complete" and obdh["form_factor"] == "PC/104"
    assert {"name": "stack", "port_class": "P7", "connector": "stack"} in obdh["ports"] or obdh["ports"][0]["port_class"] == "P7"
    eps = {r["id"]: r for r in list_components("eps_boards", source="gencube")}
    assert eps["gencube:gomspace.nanopower-p31u"]["mass_kg"] == 0.1          # grams in the core, kg here
    assert core_source().get("isispace.iobc")["id"] == "gencube:isispace.iobc"


def test_existing_records_keep_working_and_linked_ones_show_core_completeness():
    pytest.importorskip("gencube.core")
    from spacecdf_kb.sources import list_components
    both = list_components("obcs")
    ids = [r["id"] for r in both]
    assert "obc-isis-iobc" in ids and "gencube:isispace.iobc" in ids
    assert ids.index("obc-isis-iobc") < ids.index("gencube:isispace.iobc")     # YAML first, ids unchanged
    linked = next(r for r in both if r["id"] == "obc-isis-iobc")
    assert linked["gencube_ref"] == "isispace.iobc" and linked["completeness"]["linked"] is True
    assert linked["mass_kg"] == 0.060                                           # its own values are untouched
    unlinked = next(r for r in both if r["id"] == "obc-unibap-ix5-100")
    assert unlinked["completeness"]["linked"] is False
    assert set(unlinked["completeness"]["groups"].values()) == {"missing"}


def test_a_team_can_select_a_gencube_part():
    pytest.importorskip("gencube.core")
    from spacecdf_server.services.kb_copy import apply_to_element, find_kb_part
    from spacecdf_server.services.rule_inputs import kb_component
    part = find_kb_part("gencube:gomspace.nanopower-p31u")
    assert part and part["id"] == "gencube:gomspace.nanopower-p31u"
    el: dict = {"id": "e1", "name": None}
    apply_to_element(el, part)
    assert el["mass_kg"] == 0.1 and el["manufacturer"] == "GomSpace"
    assert el["kb_spec"]["gencube_ref"]["id"] == "gomspace.nanopower-p31u"
    assert el["kb_spec"]["completeness"]["groups"]["pins"] == "missing"
    assert kb_component({"kb_component_id": "gencube:gomspace.nanopower-p31u"})["id"] == part["id"]
    assert find_kb_part("eps-gom-nanopow-p31us")["id"] == "eps-gom-nanopow-p31us"   # the YAML path is unchanged


def test_private_store_is_read_only_when_configured(tmp_path, monkeypatch):
    pytest.importorskip("gencube.core")
    from spacecdf_kb import sources
    monkeypatch.setenv(sources.PRIVATE_ENV, str(tmp_path / "private"))
    sources.reset_core_source()
    try:
        st = sources.core_status()
        assert st["available"] and st["tiers"] == ["public", "private"]
    finally:
        monkeypatch.delenv(sources.PRIVATE_ENV)
        sources.reset_core_source()
    assert sources.core_status()["tiers"] == ["public"]


# --- interface proposer: port classes first, string rules as the fallback -------------------------

def _unit(eid, kb=None, kb_id=None, **el):
    from spacecdf_server.services.interface_proposer import Unit
    return Unit(el={"id": eid, "name": eid, "kb_component_id": kb_id, **el}, kb=kb, role=None,
                level="component", group="sc")


def test_port_classes_drive_the_proposal_when_both_parts_carry_ports():
    from spacecdf_server.services import interface_proposer as ip
    stack = [{"name": "stack", "port_class": "P7", "connector": "stack"}]
    a, b = _unit("obc", {"ports": stack}), _unit("radio", {"ports": stack})
    props: dict = {"protocol": "I2C"}
    ip._refine_by_ports({"interface_type": "data", "refine": ["protocol"]}, a, b, props)
    assert props["port_class"] == "P7" and props["routing"] == "stack" and props["protocol"] == "I2C"
    assert props["port_from"] == "stack" and props["connector_to"] == "stack" and props["port_source"] == "ports"
    # a harness class, and a mount that the string rule had called a stack mount
    can = [{"name": "can", "port_class": "P3", "connector": "J2"}]
    c, d = _unit("wheel", {"ports": can, "form_factor": "PC/104"}), _unit("adcs", {"ports": can})
    props = {"mount_type": "PC/104 stack"}
    ip._refine_by_ports({"interface_type": "data", "refine": ["mount_type"]}, d, c, props)
    assert props["port_class"] == "P3" and props["routing"] == "harness" and props["mount_type"] == "bracket"


def test_string_rules_remain_the_fallback():
    from spacecdf_server.services import interface_proposer as ip
    stack = [{"name": "stack", "port_class": "P7", "connector": "stack"}]
    for f, t in ((_unit("a", {"ports": stack}), _unit("b", {"interfaces": ["I2C"]})),      # ports on one side
                 (_unit("a", {}), _unit("b", {})),                                          # no ports
                 (_unit("a", {"ports": stack}), _unit("b", {"ports": [{"name": "x", "port_class": "P3"}]}))):
        props = {"protocol": "CAN", "mount_type": "bracket"}
        ip._refine_by_ports({"interface_type": "data", "refine": ["protocol", "mount_type"]}, f, t, props)
        assert props == {"protocol": "CAN", "mount_type": "bracket"}
    rf = {}
    ip._refine_by_ports({"interface_type": "rf"}, _unit("a", {"ports": stack}), _unit("b", {"ports": stack}), rf)
    assert rf == {}                                                                         # P7 carries no RF link


def test_ports_are_read_from_the_gencube_record():
    pytest.importorskip("gencube.core")
    from spacecdf_server.services import interface_proposer as ip
    u = _unit("obdh", None, kb_id="gencube:spacelab.obdh2")
    assert ip.unit_ports(u) and ip.unit_ports(u)[0]["port_class"] == "P7"
    assert ip.unit_ports(_unit("x", {"gencube_ref": "isispace.trxvu"})) == []              # record has no ports yet
