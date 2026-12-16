"""Mission values (c2o_core.register): reading the SpaceCDF register export, resolving
{register: key} references in a case, and the flags a case gets against a register (a typed value
that differs, a register value that moved since the last run)."""
import json
from pathlib import Path

import pytest
import yaml

from c2o_core import casefile, cli, register as reg, seed

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
WORKED = TOOLS / "missions" / "eosat1" / "cases"
DESIGN_LIST = TOOLS.parent / "design" / "configs" / "parameter_register.yaml"


def export(**over):
    p = {
        "orbit.altitude_km": {"value": 513.0, "unit": "km", "status": "baselined", "version": 1,
                              "changed_at": "2026-09-14T15:00:00+00:00", "name": {"en": "Orbit altitude", "fr": "Altitude de l'orbite"}},
        "orbit.inclination_deg": {"value": 97.39, "unit": "deg", "status": "working", "version": 2},
        "mass.with_system_margin_kg": {"value": 6.219, "unit": "kg", "status": "working", "version": 6},
        "aero.drag_coefficient": {"value": 2.2, "unit": "", "status": "working", "version": 1},
        "aero.drag_area_m2": {"value": None, "unit": "m2", "status": "unknown", "version": 0},
        "launch.axial_load_g": {"value": 8.5, "unit": "g", "status": "working", "version": 1},
        "geometry.form_factor": {"value": "6U", "unit": "", "status": "working", "version": 1},
        "mission.design_lifetime_years": {"value": 3.0, "unit": "yr", "status": "working", "version": 1},
        "data.demand_mb_per_day": {"value": 2000.0, "unit": "MB/day", "status": "working", "version": 1},
    }
    p.update(over)
    return {"schema": reg.SCHEMA, "study": {"id": "3f2a91c0", "name": "EOSAT-1"},
            "exported_at": "2026-12-16T15:07:27+00:00", "version": 57, "parameters": p}


CASE = {
    "schema": "c2o.orbenv.lifetime/1", "title": "decay",
    "spacecdf": {"mass": {"register": "mass.with_system_margin_kg"}, "area": "0.07235 m2", "cd": 2.4},
    "closed_form": {"altitude": {"register": "orbit.altitude_km"}},
    "seeded_from": [{"tool": "orbenv", "case": "x.yaml", "output": "rho", "value": 1e-13, "into": "drag.rho"}],
}


def test_load_json_and_yaml_and_refusals(tmp_path):
    r = reg.loads(json.dumps(export()))
    assert r.study == {"id": "3f2a91c0", "name": "EOSAT-1"} and r.version == 57
    assert r.summary()["parameters"] == 9 and r.summary()["known"] == 8
    assert reg.loads(yaml.safe_dump(export())).get("orbit.altitude_km").value == 513.0
    p = tmp_path / "mv.yaml"
    p.write_text(yaml.safe_dump(export()), encoding="utf-8")
    assert reg.load(p).get("orbit.altitude_km").status == "baselined"
    for bad, key in ((dict(export(), schema="c2o.other/1"), "err.register_schema"),
                     (dict(export(), parameters={}), "err.register_bad"),
                     (export(**{"x": {"value": [1, 2], "unit": ""}}), "err.register_bad"),
                     (export(**{"x": {"value": True, "unit": ""}}), "err.register_bad"),
                     (export(**{"x": {"unit": "kg"}}), "err.register_bad")):
        with pytest.raises(reg.RegisterError) as e:
            reg.loads(json.dumps(bad))
        assert e.value.key == key
    with pytest.raises(reg.RegisterError):
        reg.loads("{not json")
    with pytest.raises(reg.RegisterError) as e:
        reg.loads("x" * (reg.MAX_BYTES + 1))
    assert e.value.key == "err.register_too_big"
    with pytest.raises(reg.RegisterError) as e:
        reg.load(tmp_path / "absent.json")
    assert e.value.key == "err.register_missing"


def test_a_value_is_written_as_a_tool_reads_it():
    r = reg.Register(export())
    assert r.get("orbit.altitude_km").written() == "513 km" and r.get("orbit.altitude_km").si() == 513000.0
    assert r.get("orbit.inclination_deg").written() == "97.39 deg"
    assert r.get("mass.with_system_margin_kg").written() == "6.219 kg"
    assert r.get("aero.drag_coefficient").written() == 2.2             # no unit: a number
    assert r.get("launch.axial_load_g").written() == 8.5               # a load factor is a number, never "8.5 g"
    assert r.get("launch.axial_load_g").si() == 8.5
    assert r.get("geometry.form_factor").written() == "6U"
    assert r.get("mission.design_lifetime_years").si() == pytest.approx(3 * 365.25 * 86400)
    with pytest.raises(reg.RegisterError) as e:                        # unknown is unknown, never zero
        r.get("aero.drag_area_m2").written()
    assert e.value.key == "err.register_unknown"
    with pytest.raises(reg.RegisterError) as e:
        r.get("data.demand_mb_per_day").si()
    assert e.value.key == "err.register_unit"
    with pytest.raises(reg.RegisterError) as e:
        r.get("no.such")
    assert e.value.key == "err.register_no_key"
    # the quantities are the ones the case reader takes
    assert casefile.quantity("513 km", "513 km", "length", "altitude") == 513000.0
    assert casefile.quantity(r.get("mass.with_system_margin_kg").written(), r.get("mass.with_system_margin_kg").written(),
                             "mass", "mass") == pytest.approx(6.219)


def test_substitute_resolves_references_and_keeps_provenance():
    r = reg.Register(export())
    assert reg.find_refs(CASE) == [("spacecdf.mass", "mass.with_system_margin_kg"), ("closed_form.altitude", "orbit.altitude_km")]
    out, rows = reg.substitute(CASE, r)
    assert out["spacecdf"] == {"mass": "6.219 kg", "area": "0.07235 m2", "cd": 2.4}
    assert out["closed_form"]["altitude"] == "513 km"
    assert CASE["spacecdf"]["mass"] == {"register": "mass.with_system_margin_kg"}        # the case is not changed
    assert rows == [
        {"tool": "spacecdf", "output": "register: mass.with_system_margin_kg", "value": 6.219, "into": "spacecdf.mass",
         "version": 6, "unit": "kg", "case": "EOSAT-1"},
        {"tool": "spacecdf", "output": "register: orbit.altitude_km", "value": 513.0, "into": "closed_form.altitude",
         "version": 1, "unit": "km", "case": "EOSAT-1"}]
    assert "spacecdf" in seed.SOURCE_KINDS
    plain = {"schema": "c2o.x/1", "a": "1 kg"}
    assert reg.substitute(plain, None) == (plain, [])                   # no reference: nothing to do, no register needed
    with pytest.raises(reg.RegisterError) as e:
        reg.substitute(CASE, None)
    assert e.value.key == "err.register_missing"
    bad = {"schema": "c2o.x/1", "aero": {"area": {"register": "aero.drag_area_m2"}}}
    with pytest.raises(reg.RegisterError) as e:
        reg.substitute(bad, r)
    assert e.value.key == "err.register_unknown" and "aero.area" in str(e.value)
    with pytest.raises(reg.RegisterError) as e:
        reg.substitute({"schema": "c2o.x/1", "a": {"register": "nope"}}, r)
    assert e.value.key == "err.register_no_key"
    # a block that only happens to be named "register" is not a reference
    assert not reg.is_ref({"register": {"clock": "80 MHz"}}) and reg.find_refs({"register": {"clock": "80 MHz"}}) == []


def test_check_flags_typed_values_that_differ():
    r = reg.Register(export(**{"aero.drag_area_m2": {"value": 0.07235, "unit": "m2", "status": "working", "version": 1}}))
    res = reg.check(CASE, r)
    assert res["follows"] == 2 and res["problems"] == 0
    assert [(x["path"], x["value"], x["version"], x["status"]) for x in res["references"]] == \
        [("spacecdf.mass", 6.219, 6, "working"), ("closed_form.altitude", 513.0, 1, "baselined")]
    typed = {x["path"]: x for x in res["typed"]}
    assert set(typed) == {"spacecdf.area", "spacecdf.cd"}                # the mass follows the register: not listed
    assert typed["spacecdf.area"]["differs"] is False                    # typed, and the same as the register
    assert typed["spacecdf.cd"]["differs"] is True and typed["spacecdf.cd"]["register_value"] == 2.2
    assert typed["spacecdf.cd"]["typed"] == 2.4 and res["differs"] == 1
    # units are converted before comparing; a typed value in another unit is not a difference
    doc = {"schema": "c2o.dvbud.budget/1", "orbit": {"altitude": "513000 m"}}
    assert reg.check(doc, r)["typed"][0]["differs"] is False
    doc["orbit"]["altitude"] = "514 km"
    assert reg.check(doc, r)["typed"][0]["differs"] is True
    # what cannot be compared is not called a difference
    doc["orbit"]["altitude"] = {"eosat1": "orbit.yaml:altitude_km"}
    row = reg.check(doc, r)["typed"][0]
    assert row["differs"] is None and row["other_reference"] == "eosat1"
    unknown = reg.Register(export())
    area = next(x for x in reg.check(CASE, unknown)["typed"] if x["path"] == "spacecdf.area")
    assert area["differs"] is None and area["register_value"] is None    # no register value yet
    none = reg.check(CASE, None)
    assert none["register"] is None and all(x["problem"] == "no_register" for x in none["references"])
    ref_unknown = reg.check({"schema": "c2o.x/1", "a": {"register": "aero.drag_area_m2"}, "b": {"register": "zz"}}, unknown)
    assert [x["problem"] for x in ref_unknown["references"]] == ["unknown", "no_key"] and ref_unknown["problems"] == 2


def test_check_flags_a_register_that_moved_since_the_last_run():
    then = reg.Register(export())
    used = then.used(k for _p, k in reg.find_refs(CASE))
    assert used == {"mass.with_system_margin_kg": {"value": 6.219, "unit": "kg", "version": 6},
                    "orbit.altitude_km": {"value": 513.0, "unit": "km", "version": 1}}
    assert reg.check(CASE, then, used)["stale"] == []
    now = reg.Register(export(**{"mass.with_system_margin_kg": {"value": 6.9, "unit": "kg", "status": "working", "version": 7},
                                 "orbit.inclination_deg": {"value": 98.0, "unit": "deg", "status": "working", "version": 3}}))
    stale = reg.check(CASE, now, used)["stale"]
    assert [(x["key"], x["was"], x["now"], x["unit"]) for x in stale] == [("mass.with_system_margin_kg", 6.219, 6.9, "kg")]
    assert reg.check(CASE, now)["stale"] == []                           # never run: nothing to be stale against


def test_use_register_replaces_typed_values_of_bound_fields():
    doc = {"schema": "c2o.orbenv.lifetime/1", "spacecdf": {"mass": "12.378 kg", "area": "0.07235 m2", "cd": 2.2},
           "other": {"mass": "1 kg"}}
    out, changed = reg.use_register(doc)
    assert changed == ["spacecdf.mass", "spacecdf.area", "spacecdf.cd"]
    assert out["spacecdf"] == {"mass": {"register": "mass.with_system_margin_kg"}, "area": {"register": "aero.drag_area_m2"},
                               "cd": {"register": "aero.drag_coefficient"}}
    assert out["other"] == {"mass": "1 kg"} and doc["spacecdf"]["mass"] == "12.378 kg"
    out, changed = reg.use_register(doc, ["spacecdf.cd"])
    assert changed == ["spacecdf.cd"] and out["spacecdf"]["mass"] == "12.378 kg"
    kept = {"schema": "c2o.dvbud.budget/1", "orbit": {"altitude": {"eosat1": "orbit.yaml:altitude_km"}}}
    assert reg.use_register(kept) == (kept, [])                          # another reference is left alone
    assert reg.use_register({"schema": "c2o.unknown/1", "a": 1})[1] == []


def test_bindings_name_fields_of_the_worked_example_and_register_keys():
    """Every bound path exists in a worked-example case of its schema, and every key it names is
    in the SpaceCDF register list."""
    if not WORKED.is_dir():
        pytest.skip("the worked example package is not in this checkout")
    by_schema: dict[str, list[dict]] = {}
    for p in sorted(WORKED.glob("*/*.yaml")):
        doc = yaml.safe_load(p.read_text(encoding="utf-8"))
        if isinstance(doc, dict) and isinstance(doc.get("schema"), str):
            by_schema.setdefault(doc["schema"], []).append(doc)
    for schema, paths in reg.BINDINGS.items():
        assert schema in by_schema, f"no worked-example case of {schema}"
        for path in paths:
            found = False
            for doc in by_schema[schema]:
                try:
                    seed.get_path(doc, path)
                    found = True
                except seed.SeedError:
                    pass
            assert found, f"{schema}: no case has {path}"
    if DESIGN_LIST.is_file():
        entries = {e["key"]: e for e in yaml.safe_load(DESIGN_LIST.read_text(encoding="utf-8"))["parameters"]}
        readers: dict[str, set[str]] = {}
        for schema, paths in reg.BINDINGS.items():
            for key in paths.values():
                assert key in entries, key
                readers.setdefault(key, set()).add(schema.split(".")[1])
        # the list SpaceCDF shows ("read by") is exactly the tools that have a bound field
        assert {k: sorted(e["tools"]) for k, e in entries.items() if e["tools"]} == {k: sorted(v) for k, v in readers.items()}


def test_resolved_case_is_read_by_the_case_loader(tmp_path):
    r = reg.Register(export())
    doc = {"schema": "c2o.test.case/1", "altitude": {"register": "orbit.altitude_km"}, "cd": {"register": "aero.drag_coefficient"},
           "life": {"register": "mission.design_lifetime_years"}}
    out, _rows = reg.substitute(doc, r)
    p = tmp_path / "c.yaml"
    p.write_text(yaml.safe_dump(out), encoding="utf-8")
    case = casefile.read_case(p, "c2o.test.case/1")
    assert case.q("altitude", "length") == 513000.0 and case.q("cd", "dimensionless") == 2.2
    assert case.q("life", "time") == pytest.approx(3 * 365.25 * 86400)


def test_cli_resolve_and_check(tmp_path, capsys):
    mv = tmp_path / "mission_values.json"
    mv.write_text(json.dumps(export()), encoding="utf-8")
    case = tmp_path / "case.yaml"
    case.write_text(yaml.safe_dump(CASE, sort_keys=False), encoding="utf-8")
    assert cli.main(["register", "resolve", str(case), "--register", str(mv)]) == 0
    out = yaml.safe_load(capsys.readouterr().out)
    assert out["spacecdf"]["mass"] == "6.219 kg" and out["closed_form"]["altitude"] == "513 km"
    assert [r["tool"] for r in out["seeded_from"]] == ["orbenv", "spacecdf", "spacecdf"]
    assert casefile.without_meta(out)["schema"] == "c2o.orbenv.lifetime/1"
    assert cli.main(["register", "check", str(case), "--register", str(mv)]) == 1       # the typed cd differs
    res = yaml.safe_load(capsys.readouterr().out)
    assert res["differs"] == 1 and res["follows"] == 2
    assert cli.main(["register", "resolve", str(case), "--register", str(tmp_path / "absent.json")]) == 2
    assert "absent.json" in capsys.readouterr().err
