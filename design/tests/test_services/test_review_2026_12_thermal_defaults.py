"""Thermal defaults (owner ruling 9 of 15 December 2026; findings M-06, M-07, M-08 of 15e):
a new design takes the measured board-to-structure conductance with a warning; an existing study
keeps its numbers."""
from __future__ import annotations

import inspect

import pytest

from spacecdf_common.physics import thermal_defaults as td
from spacecdf_server.services import thermal_network as tn


class _Study:
    def __init__(self, choice=None):
        self.margin_policy = {} if choice is None else {td.STUDY_KEY: choice}


def test_profile_selection(monkeypatch):
    monkeypatch.delenv(td.ENV, raising=False)
    assert td.profile_of() == td.LEGACY and td.profile_of(_Study()) == td.LEGACY       # existing study
    assert td.profile_of(_Study("measured")) == td.MEASURED                             # new design
    assert td.profile_of(_Study("measured"), explicit="legacy") == td.LEGACY
    assert td.profile_of({"margin_policy": {td.STUDY_KEY: "measured"}}) == td.MEASURED
    assert td.profile_of(_Study("nonsense")) == td.LEGACY
    monkeypatch.setenv(td.ENV, "measured")
    assert td.profile_of(_Study()) == td.MEASURED and td.profile_of(_Study("legacy")) == td.LEGACY


def test_values_and_the_warning_text():
    assert td.MEASURED_W_K == 0.05 and td.MEASURED_RANGE_W_K == (0.05, 0.30) and td.HANDBOOK_W_K == 1.04
    for key, legacy in td.LEGACY_W_K.items():
        assert td.board_to_structure_w_k(key, td.LEGACY) == legacy
        assert td.board_to_structure_w_k(key, td.MEASURED) == 0.05
    assert td.LEGACY_W_K == {"thermal_network.chassis_eps": 2.5, "thermal_network.chassis_obc": 2.0,
                             "thermal_model.stack_mount": 0.3, "physics_closure.joint": 0.5,
                             "physics_closure.interface": 0.5}
    w = td.warning(td.MEASURED)
    for part in ("0.05 W/K", "0.05 to 0.3 W/K", "1.04 W/K", "not measured"):
        assert part in w["en"], part
    for part in ("0,05 W/K", "0,05 à 0,3 W/K", "1,04 W/K", "non mesurée"):
        assert part in w["fr"], part
    legacy = td.warning(td.LEGACY, 0.5)
    assert "0.5 W/K" in legacy["en"] and "1.04 W/K" in legacy["en"] and "0,5 W/K" in legacy["fr"]
    assert td.warning(td.LEGACY) is None
    d = td.describe(td.MEASURED)
    assert d["value_w_k"] == 0.05 and d["measured"] is False and d["handbook_w_k"] == 1.04 and d["source"]


def _g(links, a, b):
    return next(l.conductance_w_k for l in links if {l.node_a_id, l.node_b_id} == {a, b})


def test_default_network_keeps_its_numbers_unless_measured_is_asked(monkeypatch):
    monkeypatch.delenv(td.ENV, raising=False)
    old = tn.default_6u_cubesat_conductances()
    assert (_g(old, "chassis", "eps"), _g(old, "chassis", "obc")) == (2.5, 2.0)
    assert [l.conductance_w_k for l in old] == [0.8, 3.0, 2.5, 4.0, 2.0, 0.5, 0.3, 0.03]
    new = tn.default_6u_cubesat_conductances("measured")
    assert (_g(new, "chassis", "eps"), _g(new, "chassis", "obc")) == (0.05, 0.05)
    assert [l.conductance_w_k for l in new] == [0.8, 3.0, 0.05, 4.0, 0.05, 0.5, 0.3, 0.03]   # only the two boards


def test_default_network_result_states_the_values(monkeypatch):
    monkeypatch.delenv(td.ENV, raising=False)
    legacy = tn.analyze_thermal_network(run_transient=False)
    assert legacy["thermal_defaults"]["profile"] == "legacy"
    assert not [w for w in legacy["steady_state"]["warnings"] if "not measured" in w]
    new = tn.analyze_thermal_network(run_transient=False, thermal_defaults="measured")
    assert new["thermal_defaults"]["profile"] == "measured" and new["thermal_defaults"]["value_w_k"] == 0.05
    assert any("1.04 W/K" in w and "0.05" in w for w in new["steady_state"]["warnings"])
    assert new["thermal_defaults"]["warning"]["fr"]
    # the boards run hotter on the measured joint: the change is real, not cosmetic
    assert new["steady_state"]["node_temps"]["obc"] > legacy["steady_state"]["node_temps"]["obc"] + 5.0
    # a caller that gives its own links gets no default block
    own = tn.analyze_thermal_network(nodes=tn.default_6u_cubesat_nodes(),
                                     conductances=tn.default_6u_cubesat_conductances(), run_transient=False)
    assert "thermal_defaults" not in own
    assert own["steady_state"]["node_temps"] == legacy["steady_state"]["node_temps"]


def test_the_study_models_read_the_study_choice():
    from spacecdf_server.services import physics_closure as pc
    from spacecdf_server.services import thermal_model as tm
    assert pc.JOINT_CONDUCTANCE_W_K == 0.5 and pc.INTERFACE_CONDUCTANCE_W_K == 0.5      # legacy constants kept
    src = inspect.getsource(pc)
    assert 'board_to_structure_w_k("physics_closure.joint", td_profile)' in src
    assert "link(chassis_id, n.element_id, joint_w_k)" in src and "or interface_w_k" in src
    msrc = inspect.getsource(tm.proposed_nodes)
    assert 'board_to_structure_w_k("thermal_model.stack_mount", profile)' in msrc
    assert '"conductive", 0.3,' not in msrc
    note = tm.thermal_defaults_note("no-such-study")
    assert note["profile"] == "legacy" and note["value_w_k"] == 0.3 and "0.3 W/K" in note["warning"]["en"]


def test_create_study_request_accepts_the_choice():
    from spacecdf_server.routers.studies import CreateStudyRequest
    assert CreateStudyRequest.model_fields["thermal_defaults"].default is None
