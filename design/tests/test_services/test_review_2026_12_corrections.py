"""Corrections of the December 2026 review (findings M-01, M-03, M-13, A-01 of 15e)."""
from __future__ import annotations

import asyncio

import pytest

from spacecdf_common.agents.base import DesignState
from spacecdf_common.models.cubesat_standards import CDS_SPECS, PC104_STANDARD
from spacecdf_common.physics.disposal import ISED_RULES
from spacecdf_kb.loader import KnowledgeBase


# --- M-03: the licence brief prints the length the CDS table holds ---------------------------

def test_licence_dimensions_come_from_the_form_factor_table():
    from spacecdf_server.services.licensing_docs import _dims
    assert CDS_SPECS["6U"]["dimensions_mm"][2] == 366.0
    assert _dims("6U") == "10 x 22.63 x 36.6 cm"
    assert _dims("12U") == "22.63 x 22.63 x 36.6 cm"
    assert _dims("3U") == "10 x 10 x 34.05 cm"
    assert "34.05" not in _dims("6U") and "34.05" not in _dims("12U")
    assert _dims("not a size") == ""


# --- M-01: the stack connector is described by the GC-A common pins --------------------------

def test_stack_connector_description_has_no_isa_bus_and_no_12v_rail():
    text = repr(PC104_STANDARD)
    assert "ISA" not in text and "12V" not in text and "12 V" not in text
    assert set(PC104_STANDARD["description"]) == {"en", "fr"}
    pins = PC104_STANDARD["common_pins"]
    assert len(pins) == 16
    assert pins["H2-45"] == pins["H2-46"] == "VBAT"
    assert pins["H1-41"] == "I2C_A_SDA" and pins["H1-43"] == "I2C_A_SCL"
    assert [k for k, v in pins.items() if v == "GND"] == ["H2-29", "H2-30", "H2-31", "H2-32"]
    assert PC104_STANDARD["board_dimensions_mm"] == [90.17, 95.89]


def test_stack_connector_common_pins_match_the_gencube_profile():
    gencube = pytest.importorskip("gencube.core")
    from pathlib import Path
    import yaml
    root = Path(gencube.__file__).resolve()
    profile = next((p / "data" / "profiles" / "gc-a.yaml" for p in root.parents
                    if (p / "data" / "profiles" / "gc-a.yaml").is_file()), None)
    if profile is None:
        pytest.skip("GC-A profile file not found beside the gencube package")
    data = yaml.safe_load(profile.read_text(encoding="utf-8"))
    assert {k: v["function"] for k, v in data["pins"].items()} == PC104_STANDARD["common_pins"]


# --- M-13: natural decay follows the ISED rule (600 km, five years) --------------------------

def _params(domain: str, **values):
    from spacecdf_common.models.parameter import ParameterValue
    return {k: ParameterValue(id=k, name=k, value=v, domain=domain) for k, v in values.items()}


def _run_propulsion(alt_km: float):
    from spacecdf_agents.tier1.propulsion import PropulsionAgent
    state = DesignState(parameters=_params("orbit", **{"orbit.altitude_km": alt_km,
                                                        "orbit.delta_v_total_ms": 40.0,
                                                        "mass.dry_mass_estimate_kg": 10.0}),
                        requirements={"spacecraft_class": "nano"})
    return asyncio.run(PropulsionAgent().execute(state))


def _value(result, path):
    return result.parameters[path].value


def test_natural_decay_only_at_or_below_the_ised_apogee_limit():
    assert ISED_RULES["apogee_without_propulsion_max_km"] == 600.0
    assert ISED_RULES["disposal_max_years"] == 5.0
    low = _run_propulsion(550.0)
    assert _value(low, "propulsion.type") == "none"
    assert "25-year" not in low.rationale and "600" in low.rationale and "5" in low.rationale
    assert "to be confirmed" in low.rationale
    at_limit = _run_propulsion(600.0)
    assert _value(at_limit, "propulsion.type") == "none"
    high = _run_propulsion(650.0)
    assert _value(high, "propulsion.type") != "none"
    assert _value(high, "propulsion.delta_v_total_ms") > 0


# --- A-01: the agents' KB lookup exists and returns a record ---------------------------------

def test_knowledge_base_get_component_by_file_and_by_category():
    kb = KnowledgeBase()
    rec = kb.get_component("thrusters", "thr-gom-nanoprop3u")
    assert isinstance(rec, dict) and rec["id"] == "thr-gom-nanoprop3u"
    assert kb.get_component("thruster", "thr-gom-nanoprop3u")["id"] == "thr-gom-nanoprop3u"
    assert kb.get_component(None, "thr-gom-nanoprop3u")["id"] == "thr-gom-nanoprop3u"
    assert kb.get_component("thrusters", "no-such-part") is None
    rec["mass_kg"] = -1
    assert kb.get_component("thrusters", "thr-gom-nanoprop3u")["mass_kg"] != -1


@pytest.mark.parametrize("module, cls, category, path, part", [
    ("propulsion", "PropulsionAgent", "thrusters", "propulsion.thruster.equipment_id", "thr-gom-nanoprop3u"),
    ("aocs", "AOCSAgent", "reaction_wheels", "aocs.reaction_wheel.equipment_id", "rw-cubespace-cubewheel-small"),
    ("link", "LinkAgent", "transponders", "link.transponder.equipment_id", "txr-isis-trxvu"),
    ("power", "PowerAgent", "batteries", "power.battery.equipment_id", "bat-gom-nanopow-bp4"),
])
def test_agent_kb_lookup_returns_a_dict(module, cls, category, path, part):
    import importlib
    mod = importlib.import_module(f"spacecdf_agents.tier1.{module}")
    agent = next(getattr(mod, n) for n in dir(mod) if n.lower() == cls.lower())()

    class _State(DesignState):
        # DesignState.get returns numbers only, so a text equipment id never reaches the lookup
        # through it (listed for the owner). The lookup itself is what this test covers.
        def get(self, param_id, default=None):
            return part if param_id == path else super().get(param_id, default)

    state = _State(knowledge_base=KnowledgeBase())
    rec = agent._resolve_from_kb(state, category, path)
    assert isinstance(rec, dict) and rec["id"] == part
