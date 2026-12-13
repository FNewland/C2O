"""Course breakpoints (tools/make_course_breakpoints.py, configs/eosat1/course_breakpoints.yaml).

Fast tier: the manifest is buildable and checkable as written (ids, hooks, leads, EN/FR
text, check operators, parameter names), the stamps change when they must and only then,
and the comparison operators mean what the manifest says. Slow tier: the first course
breakpoint is built from a cold engine on a real pass and holds its own check in a fresh
simulator, mission control's decoder included.

Also pinned here, because the real-pass breakpoints found them (2026-12-11):
* the first command of a pass, sent after the auto-TX hold has lapsed, gets its S1.1;
* the estimator's divergence watchdog recovers from a run-away gyro bias estimate.
"""
from __future__ import annotations

import copy
import importlib.util
import json
import math
import struct
from datetime import timedelta
from pathlib import Path

import numpy as np
import pytest
import yaml

SIM = Path(__file__).resolve().parents[1]
TOOL = SIM / "tools" / "make_course_breakpoints.py"
CONFIG_DIR = SIM / "configs" / "eosat1"


@pytest.fixture(scope="module")
def mcb():
    spec = importlib.util.spec_from_file_location("make_course_breakpoints", TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def manifest(mcb):
    return mcb.load_manifest()


# ── the manifest ───────────────────────────────────────────────────────────────────

def test_manifest_validates(manifest):
    assert manifest["manifest_version"] >= 1
    assert len(manifest["breakpoints"]) >= 12


def test_ids_are_prefixed_unique_and_safe_filenames(manifest):
    ids = [bp["id"] for bp in manifest["breakpoints"]]
    assert len(ids) == len(set(ids))
    for i in ids:
        assert i.startswith("crs-")
        # the registry's breakpoint-name rule and the engine's filename sanitiser
        assert all(c.isalnum() or c in "-_." for c in i)


def test_every_week_7_to_11_has_its_start_points(manifest):
    weeks = {w for bp in manifest["breakpoints"] for w in bp.get("weeks", [])}
    assert {7, 8, 9, 10, 11} <= weeks


def test_check_names_are_telemetry_parameters(mcb, manifest):
    pid = mcb.param_ids()
    for bp in manifest["breakpoints"]:
        for group in ("params", "mcs"):
            for name in (bp["check"].get(group) or {}):
                assert name in pid, f"{bp['id']}: {name} is not in telemetry/parameters.yaml"


def test_mcs_checks_name_parameters_mission_control_decodes(mcb, manifest):
    """A mission-control claim must name a parameter that some HK structure carries."""
    from smo_common.config.loader import load_hk_structures
    carried = {p.param_id for h in load_hk_structures(CONFIG_DIR) for p in h.parameters}
    pid = mcb.param_ids()
    for bp in manifest["breakpoints"]:
        for name in (bp["check"].get("mcs") or {}):
            assert pid[name] in carried, f"{bp['id']}: {name} is in no HK structure"


def test_cards_named_exist(manifest):
    idx = yaml.safe_load((CONFIG_DIR / "procedures" / "procedure_index.yaml").read_text(encoding="utf-8"))
    known = {p["id"] for v in idx.values() if isinstance(v, list) for p in v if isinstance(p, dict) and "id" in p}
    for bp in manifest["breakpoints"]:
        for c in bp.get("cards", []):
            assert c in known, f"{bp['id']}: unknown card {c}"
        hook = bp["hook"]
        if isinstance(hook, dict):
            assert hook["before_card"] in known


def test_french_differs_from_english(manifest):
    for bp in manifest["breakpoints"]:
        for k in ("title", "description"):
            assert bp[k]["fr"].strip() != bp[k]["en"].strip(), f"{bp['id']}: {k} not translated"


def test_public_text_names_no_failure_for_the_graded_weeks(manifest):
    """The repository is public: the week 10-11 start points describe the routine day only."""
    words = ("fail", "panne", "anomal", "contingen", "défaillance", "inject")
    for bp in manifest["breakpoints"]:
        if set(bp.get("weeks", [])) & {10, 11}:
            text = " ".join([bp["title"]["en"], bp["title"]["fr"], bp["description"]["en"],
                             bp["description"]["fr"]]).lower()
            assert not any(w in text for w in words), bp["id"]


@pytest.mark.parametrize("breakage,message", [
    (lambda d: d["breakpoints"][0].update(id="leop-01"), "bad id"),
    (lambda d: d["breakpoints"][1].update(id=d["breakpoints"][0]["id"]), "duplicate"),
    (lambda d: d["breakpoints"][0].update(hook="sometime"), "unknown hook"),
    (lambda d: d["breakpoints"][1].update(hook={"before_card": "NOM-001"}), "LEOP or COM"),
    (lambda d: d["breakpoints"][1].update(hook=d["breakpoints"][0]["hook"]), "two breakpoints on one hook"),
    (lambda d: d["breakpoints"][0].update(lead_s=5), "lead_s"),
    (lambda d: d["breakpoints"][0]["title"].pop("fr"), "en and fr"),
    (lambda d: d["breakpoints"][0]["check"].update(next_aos_s=[10, 20]), "outside its own"),
    (lambda d: d["breakpoints"][0]["check"]["params"].update({"eps.bat_soc": ["~", 3]}), "op in"),
    (lambda d: d["breakpoints"][0].update(sunlit_s=-1), "sunlit_s"),
])
def test_validation_rejects(mcb, manifest, breakage, message):
    doc = copy.deepcopy(manifest)
    breakage(doc)
    with pytest.raises(ValueError, match=message):
        mcb.validate_manifest(doc)


# ── stamps and comparisons ─────────────────────────────────────────────────────────

def test_config_hash_is_stable_and_follows_state_files(mcb, tmp_path):
    import shutil
    cfg = tmp_path / "eosat1"
    shutil.copytree(CONFIG_DIR, cfg, ignore=shutil.ignore_patterns("__pycache__"))
    h0 = mcb.config_hash(cfg)
    assert h0 == mcb.config_hash(cfg)
    # prose in a text-only folder or in the manifest's titles: no rebuild
    man = cfg / "course_breakpoints.yaml"
    doc = yaml.safe_load(man.read_text(encoding="utf-8"))
    doc["breakpoints"][0]["title"]["en"] += " (edited)"
    man.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    assert mcb.config_hash(cfg) == h0
    (cfg / "scenarios" / "zz_new.yaml").write_text("name: x\n", encoding="utf-8")
    assert mcb.config_hash(cfg) == h0
    # a recipe field of the manifest: rebuild
    doc["breakpoints"][0]["lead_s"] = 310
    man.write_text(yaml.safe_dump(doc, allow_unicode=True), encoding="utf-8")
    h1 = mcb.config_hash(cfg)
    assert h1 != h0
    # a state-relevant configuration file: rebuild
    sim_yaml = cfg / "simulation.yaml"
    sim_yaml.write_text(sim_yaml.read_text(encoding="utf-8") + "\n# touched\n", encoding="utf-8")
    assert mcb.config_hash(cfg) != h1


@pytest.mark.parametrize("v,op,want,ok", [
    (3, "==", 3, True), (3.0000001, "==", 3, True), (2, "==", 3, False),
    (2, "!=", 3, True), (5, ">=", 5, True), (4.9, ">=", 5, False),
    (5, "<=", 5, True), (4, "in", [2, 4], True), (3, "in", [2, 4], False), (None, ">=", 0, False),
])
def test_comparisons(mcb, v, op, want, ok):
    assert mcb._cmp(v, op, want) is ok


def test_check_refuses_a_library_built_for_another_configuration(mcb, manifest, tmp_path, capsys):
    out = tmp_path / "workspace" / "breakpoints"
    out.mkdir(parents=True)
    st = mcb.stamp(manifest)
    st["config_hash"] = "0" * 16
    (out / mcb.STAMP_NAME).write_text(json.dumps(st), encoding="utf-8")
    assert mcb.run_check(out, manifest, log=print) == 2
    assert "CONFIGURATION CHANGED" in capsys.readouterr().out
    assert not mcb.is_current(out, manifest)


def test_check_without_a_build_fails(mcb, manifest, tmp_path):
    assert mcb.run_check(tmp_path, manifest, log=lambda *_: None) == 1


# ── the two defects the real-pass build found ─────────────────────────────────────

@pytest.fixture()
def engine(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_DUMP_DIR", str(tmp_path / "dumps"))
    monkeypatch.chdir(tmp_path)          # no persisted breakpoints from the working tree
    from smo_simulator.engine import SimulationEngine
    return SimulationEngine(CONFIG_DIR, speed=1.0)


def _drain(eng):
    from smo_common.protocol.ecss_packet import decommutate_packet
    out = []
    while not eng.tm_queue.empty():
        p = decommutate_packet(eng.tm_queue.get_nowait())
        if p and p.secondary:
            out.append(p)
    return out


def test_first_command_of_a_real_pass_gets_its_acceptance(engine):
    """Application booted, beacon off, ttc_tx line cold after the 300 s auto-TX hold, real
    pass (no override): the S1.1 of the command that re-energises the transmitter reaches
    the ground with its S1.7."""
    from smo_common.protocol.ecss_packet import build_tc_packet
    eng = engine
    eng._override_passes = False
    seq = [0]

    def tc(svc, sub, data=b""):
        _drain(eng)
        eng._dispatch_tc(build_tc_packet(apid=100, service=svc, subtype=sub, data=data, seq_count=seq[0]))
        seq[0] += 1
        return _drain(eng)

    wins = eng.orbit.contact_windows(duration_s=4 * 3600, step_s=10)
    from datetime import datetime
    aos = datetime.fromisoformat(wins[0]["aos"])
    while eng._sim_time < aos + timedelta(seconds=30):
        eng._tick_once(1.0)
    tc(8, 1, bytes([55]))                           # OBC_BOOT_APP from the boot loader
    for _ in range(20):
        eng._tick_once(1.0)
    assert int(eng.params.get(0x0311)) == 1
    tc(8, 1, bytes([70, 0]))                        # beacon off: S-band only from here
    for _ in range(320):                            # the auto-TX hold lapses
        eng._tick_once(1.0)
    assert eng.subsystems["eps"]._state.power_lines["ttc_tx"] is False
    if not eng.uplink_active:                       # past this contact: use the next one
        nxt = next(datetime.fromisoformat(w["aos"]) for w in eng.orbit.contact_windows(duration_s=4 * 3600, step_s=10))
        while eng._sim_time < nxt + timedelta(seconds=30):
            eng._tick_once(1.0)
        if eng.subsystems["eps"]._state.power_lines["ttc_tx"]:
            pytest.skip("transmitter still held on at this AOS")
    pk = tc(17, 1)                                  # first command of the pass
    subs = {p.secondary.subtype for p in pk if p.secondary.service == 1}
    assert 1 in subs, f"no S1.1 for the first command of the pass (got S1.{sorted(subs)})"


def _estimator_cls():
    import smo_simulator.models.aocs_estimator as m
    for name in dir(m):
        obj = getattr(m, name)
        if isinstance(obj, type) and hasattr(obj, "update_st") and hasattr(obj, "init_from_quat"):
            return obj
    raise AssertionError("no estimator class with update_st/init_from_quat")


def test_reinitialisation_drops_a_bias_outside_the_prior():
    cls = _estimator_cls()
    est = cls.__new__(cls)
    est.b = np.array([0.014, 0.0, -0.015])          # ~1.2 deg/s, the run-away seen
    est.init_from_quat([0, 0, 0, 1], math.radians(0.01))
    assert np.allclose(est.b, 0.0)
    est.b = np.array([math.radians(0.02), 0.0, 0.0])  # inside the prior: kept
    est.init_from_quat([0, 0, 0, 1], math.radians(0.01))
    assert est.b[0] == pytest.approx(math.radians(0.02))


# ── a real build (slow) ────────────────────────────────────────────────────────────

@pytest.mark.slow
def test_first_pass_breakpoint_builds_and_holds_in_a_fresh_simulator(mcb, manifest, tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_DUMP_DIR", str(tmp_path / "dumps"))
    out = tmp_path / "workspace" / "breakpoints"
    first = manifest["breakpoints"][0]["id"]
    files = mcb.build(out, manifest, only=first, log=lambda *_: None)
    assert [f.stem for f in files] == [first]
    state = json.loads(files[0].read_text(encoding="utf-8"))
    assert state["course"]["config_hash"] == mcb.config_hash()
    assert state["engine"]["override_passes"] is False
    # check exactly this one, as --check does
    one = dict(manifest, breakpoints=manifest["breakpoints"][:1])
    mcb.write_stamp(out, one, [first])
    lines = []
    assert mcb.run_check(out, one, log=lines.append) == 0, "\n".join(lines)
    assert any(line.startswith("ok   " + first) for line in lines)
