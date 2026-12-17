"""The EOSAT-1 worked example as a seeded parameter-register history
(services/register_example.py, configs/examples/eosat1_register.yaml)."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tests.test_api.test_parameter_register import PROF, EVA, _seat_env, by_key  # noqa: F401

REPO = Path(__file__).resolve().parents[3]
WORKED = REPO / "tools" / "missions" / "eosat1" / "cases" / "spacecdf" / "eosat1_study.yaml"


def test_the_story_enters_the_worked_example_study():
    """Same template and the same product tree as the study the worked example enters in SpaceCDF."""
    from spacecdf_server.services import register_example as ex
    story = ex.load_story()
    assert story["schema"] == ex.SCHEMA
    for st in story["stages"]:
        assert st["title"]["en"] and st["title"]["fr"] and st["at"].endswith("Z")
    if not WORKED.is_file():
        pytest.skip("the worked example package is not in this checkout")
    worked = yaml.safe_load(WORKED.read_text(encoding="utf-8"))
    assert story["study"]["template"] == worked["template"]
    assert ex.product_tree(story) == worked["product_tree"]


async def test_the_example_history_is_computed_stage_by_stage(client):
    from spacecdf_server.services import parameter_register as pr
    from spacecdf_server.services import register_example as ex
    res = await ex.build(client=client)
    sid = res["study_id"]
    assert [s["id"] for s in res["stages"]][:3] == ["mission", "mdr", "structure"] and res["samples"] > 40
    view = by_key((await client.get(f"/api/studies/{sid}/register")).json())
    h = (await client.get(f"/api/studies/{sid}/register/history?keys=mass.cbe_kg,mass.limit_kg,mass.target_kg,"
                          "power.peak_w,orbit.altitude_km,aero.drag_coefficient,mass.propellant_kg")).json()
    s = {x["key"]: x["points"] for x in h["series"]}
    mass = [p["value"] for p in s["mass.cbe_kg"]]
    # one value per stage that added equipment, each heavier than the last, at the stage's date
    assert len(mass) == 6 and mass == sorted(mass) and mass[0] > 0
    assert [p["ts"][:10] for p in s["mass.cbe_kg"]] == ["2026-09-28", "2026-10-05", "2026-10-12", "2026-10-19",
                                                       "2026-11-02", "2026-11-16"]
    assert all(p["cause"] == "seed" and p["by"].endswith("(example)") for p in s["mass.cbe_kg"])
    # the last value of the history is what SpaceCDF computes for the finished study today
    assert mass[-1] == pytest.approx(view["mass.cbe_kg"]["value"])
    assert (await pr.sample(sid)) == []                              # and nothing moved since the seed
    assert [m["label"] for m in h["markers"]] == ["MDR", "SRR", "PDR"]
    assert [m["ts"][:10] for m in h["markers"]] == ["2026-09-21", "2026-10-26", "2026-12-07"]
    # the approved request: 16 kg (template) to 12 kg, by the systems engineer, under its request
    target = s["mass.target_kg"]
    assert [(p["value"], p["cause"]) for p in target] == [(16.0, "seed"), (12.0, "request")]
    assert target[1]["request_id"] and target[1]["seat"] == "systems_engineer" and target[1]["ts"][:10] == "2026-09-30"
    # the rejected request changed nothing and stays in the log
    assert [p["value"] for p in s["orbit.altitude_km"]] == [513.0]
    d = (await client.get(f"/api/studies/{sid}/register/parameters/orbit.altitude_km")).json()
    assert [(r["state"], r["proposed"], r["agreement"]["decision"]) for r in d["requests"]] == [("rejected", 550.0, "object")]
    assert d["requests"][0]["raised_at"][:10] == "2026-10-14"
    assert d["parameter"]["status"] == "baselined" and d["parameter"]["baseline"]["gate"] == "pdr"
    # typed values carry where they are from; what the worked example does not hold stays unknown
    assert [(p["value"], p["cause"]) for p in s["aero.drag_coefficient"]] == [(2.2, "seed")]
    assert "orbenv" in s["aero.drag_coefficient"][0]["note"]
    assert s["mass.propellant_kg"][0]["value"] == 0.378
    for key in ("power.bus_voltage_v", "thermal.operating_min_c", "launch.axial_load_g"):
        assert view[key]["value"] is None
    assert view["mass.cbe_kg"]["status"] == "baselined" and view["geometry.form_factor"]["value"] == "6U"
    assert view["geometry.size_z_mm"]["value"] and view["inertia.izz_kgm2"]["value"] > 0
    # the worked example's study has no operating modes: the mode-based power figures stay unknown,
    # the sum of the unit loads is known from the first powered unit
    assert s["power.peak_w"] == [] and view["power.peak_w"]["value"] is None
    hp = (await client.get(f"/api/studies/{sid}/register/history?keys=power.sum_on_w")).json()["series"][0]["points"]
    assert len(hp) >= 4 and hp[-1]["value"] == pytest.approx(view["power.sum_on_w"]["value"])
    assert hp[0]["value"] == 0.0 and hp[1]["value"] > 0             # a structure alone draws nothing: a known zero
    # reproducible: a second build gives the same history (new study, same values and dates)
    res2 = await ex.build(client=client)
    h2 = (await client.get(f"/api/studies/{res2['study_id']}/register/history?keys=mass.cbe_kg,mass.target_kg")).json()
    again = {x["key"]: [(p["ts"], p["value"]) for p in x["points"]] for x in h2["series"]}
    assert again["mass.cbe_kg"] == [(p["ts"], p["value"]) for p in s["mass.cbe_kg"]]
    assert again["mass.target_kg"] == [(p["ts"], p["value"]) for p in s["mass.target_kg"]]


async def test_only_the_instructor_creates_the_example_on_a_running_server(client):
    r = await client.post("/api/instructor/register-example", headers=EVA)
    assert r.status_code == 403


async def test_the_stored_export_is_what_the_example_gives(client):
    """configs/examples/eosat1_mission_values.json is the register export of this example, kept so that the
    tools can be compared with it (docs/plan_2026-12/PARAMETER_REGISTER.md section 7.1). It must not drift."""
    import json
    from pathlib import Path

    from spacecdf_server.services import parameter_register as pr
    from spacecdf_server.services import register_example
    stored = json.loads((Path(__file__).resolve().parents[2] / "configs" / "examples" / "eosat1_mission_values.json").read_text(encoding="utf-8"))
    res = await register_example.build()
    fresh = await pr.export(res["study_id"], slow=True, record=False)
    assert stored["schema"] == fresh["schema"] == "c2o.register.mission_values/1"
    assert set(stored["parameters"]) == set(fresh["parameters"])
    for key, new in fresh["parameters"].items():
        old = stored["parameters"][key]
        assert old["unit"] == new["unit"], key
        if isinstance(new["value"], float):
            assert old["value"] == pytest.approx(new["value"], rel=1e-6), key
        else:
            assert old["value"] == new["value"], key
