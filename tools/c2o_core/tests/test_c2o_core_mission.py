"""Worked-example mission packages (c2o_core.mission): loader, manifest, schema errors."""
from pathlib import Path

import pytest
import yaml

from c2o_core import mission

APPROVAL = {"schema": "c2o.context.approval/1", "id": "APR-0001", "ci": "1600-TH-CASES", "version": 1,
            "decision": "approved", "proposed_by": "c2o-seed",
            "decided_by": [{"role": "author", "at": "2026-12-04T15:00:00Z"}],
            "rationale": "Bounds the 513 km orbit.", "content_sha": ""}


def make_package(base: Path, pid: str = "demo") -> Path:
    root = base / pid
    (root / "cases" / "alpha").mkdir(parents=True)
    (root / "cases" / "beta").mkdir(parents=True)
    (root / "runs" / "alpha" / "1733338920-9c41e0aa12bf" / "out").mkdir(parents=True)
    (root / "cases" / "alpha" / "a.yaml").write_text("schema: c2o.alpha.thing/1\nx: 3\n", encoding="utf-8")
    (root / "cases" / "beta" / "b.yaml").write_text("schema: c2o.beta.thing/1\ny: 9\n", encoding="utf-8")
    (root / "runs" / "alpha" / "1733338920-9c41e0aa12bf" / "out" / "NUMBERS.md").write_text(
        "| Label | Value | Unit |\n|---|---|---|\n| y | 9 | - |\n", encoding="utf-8")
    doc = {"schema": "c2o.mission/1", "id": pid, "version": 1,
           "title": {"en": "Demo", "fr": "Démo"}, "description": {"en": "A demo.", "fr": "Une démo."},
           "thread": [
               {"id": "alpha-1", "tool": "alpha", "stage": "subsystems", "phase": "B",
                "cases": ["cases/alpha/a.yaml"], "seeded_from": [{"source": "eosat1", "output": "orbit"}],
                "approval": dict(APPROVAL),
                "runs": [{"id": "1733338920-9c41e0aa12bf", "case": "cases/alpha/a.yaml",
                          "dir": "runs/alpha/1733338920-9c41e0aa12bf", "show": ["NUMBERS.md"]}]},
               {"id": "beta-1", "tool": "beta", "cases": ["cases/beta/b.yaml"],
                "seeded_from": [{"step": "alpha-1", "output": "y", "value": 9, "into": "y"}],
                "approval": dict(APPROVAL, id="APR-0002")},
           ]}
    (root / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    mission.write_manifest(root)
    return root


def _edit(root, fn):
    doc = yaml.safe_load((root / "mission.yaml").read_text(encoding="utf-8"))
    fn(doc)
    (root / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")


def _codes(root):
    m, problems = mission.check(root)
    assert m is None
    return {p["code"] for p in problems}


def test_valid_package_loads(tmp_path):
    root = make_package(tmp_path)
    m = mission.load(root)
    assert m.id == "demo" and m.version == 1 and m.tools == ["alpha", "beta"]
    assert [s.id for s in m.thread] == ["alpha-1", "beta-1"]
    assert m.step("beta-1").upstream == ["alpha-1"] and m.downstream("alpha-1") == ["beta-1"]
    assert m.steps_for("alpha")[0].runs[0].show == ["NUMBERS.md"]
    assert m.text("cases/alpha/a.yaml").startswith("schema:")
    assert set(m.manifest) == {"cases/alpha/a.yaml", "cases/beta/b.yaml",
                               "runs/alpha/1733338920-9c41e0aa12bf/out/NUMBERS.md"}
    with pytest.raises(KeyError):
        m.path("mission.yaml")
    assert mission.discover(tmp_path) == {"demo": root}


def test_absent_base_is_empty(tmp_path):
    assert mission.discover(tmp_path / "missions") == {}
    assert mission.discover(None) == {}
    (tmp_path / "_fixture").mkdir()
    (tmp_path / "_fixture" / "mission.yaml").write_text("x: 1\n")
    assert mission.discover(tmp_path) == {}


def test_changed_file_fails_the_hash_check(tmp_path):
    root = make_package(tmp_path)
    (root / "cases" / "alpha" / "a.yaml").write_text("schema: c2o.alpha.thing/1\nx: 4\n", encoding="utf-8")
    m, problems = mission.check(root)
    assert m is None
    assert {"code": "manifest.hash", "where": "cases/alpha/a.yaml",
            "detail": "SHA-256 differs from the manifest"} in problems
    # the approval's content_sha still names the old file, so only the hash check is skipped here
    _m, problems = mission.check(root, verify_hashes=False)
    assert "manifest.hash" not in {p["code"] for p in problems}


def test_missing_and_unlisted_files(tmp_path):
    root = make_package(tmp_path)
    (root / "cases" / "beta" / "b.yaml").unlink()
    (root / "extra.txt").write_text("x")
    codes = _codes(root)
    assert {"file.missing", "file.unlisted"} <= codes


def test_links_are_refused(tmp_path):
    root = make_package(tmp_path)
    (root / "cases" / "link.yaml").symlink_to(root / "cases" / "alpha" / "a.yaml")
    assert "file.link" in _codes(root)


@pytest.mark.parametrize("change, code", [
    (lambda d: d.update(schema="c2o.mission/2"), "mission.schema"),
    (lambda d: d.update(id="other"), "mission.id"),
    (lambda d: d.update(id="../x"), "mission.id"),
    (lambda d: d.update(title={"en": "only English"}), "mission.field"),
    (lambda d: d.update(version="1"), "mission.field"),
    (lambda d: d.update(thread=[]), "thread.missing"),
    (lambda d: d["thread"][1].update(id="alpha-1"), "thread.duplicate"),
    (lambda d: d["thread"][0].update(tool="Bad Tool"), "thread.tool"),
    (lambda d: d["thread"][0].update(phase="G"), "thread.phase"),
    (lambda d: d["thread"][0].update(cases=["../../etc/passwd.yaml"]), "file.path"),
    (lambda d: d["thread"][0].update(cases=["/etc/passwd.yaml"]), "file.path"),
    (lambda d: d["thread"][0].update(cases=["cases/alpha/none.yaml"]), "file.missing"),
    (lambda d: d["thread"][0].update(seeded_from=[{"step": "beta-1"}]), "thread.seed_order"),
    (lambda d: d["thread"][0].update(seeded_from=[{"source": "rumour"}]), "thread.seeded_from"),
    (lambda d: d["thread"][0]["runs"][0].update(id="12"), "thread.run"),
    (lambda d: d["thread"][0]["runs"][0].update(show=["nothing.md"]), "file.missing"),
    (lambda d: d["thread"][0].pop("approval"), "approval.missing"),
    (lambda d: d["thread"][0]["approval"].update(decision="maybe"), "approval.decision"),
    (lambda d: d["thread"][0]["approval"].update(schema="x"), "approval.schema"),
    (lambda d: d["thread"][0]["approval"].update(decided_by=[]), "approval.decided_by"),
    (lambda d: d["thread"][0]["approval"].update(content_sha="0" * 64), "approval.content_sha"),
    (lambda d: d["thread"][0]["approval"].update(evidence=[{"run": "1733338920-000000000000"}]),
     "approval.evidence"),
    (lambda d: d["manifest"].update({"cases/alpha/a.yaml": "abc"}), "manifest.sha"),
    (lambda d: d.pop("manifest"), "manifest.missing"),
])
def test_schema_errors(tmp_path, change, code):
    root = make_package(tmp_path)
    _edit(root, change)
    assert code in _codes(root)


def test_unparsable_and_missing_mission_yaml(tmp_path):
    root = make_package(tmp_path)
    (root / "mission.yaml").write_text("schema: [unclosed\n")
    assert _codes(root) == {"mission.yaml"}
    (root / "mission.yaml").unlink()
    assert _codes(root) == {"mission.missing"}
    with pytest.raises(mission.MissionError) as exc:
        mission.load(root)
    assert exc.value.problems[0]["code"] == "mission.missing"


def test_approval_as_a_file(tmp_path):
    root = make_package(tmp_path)
    (root / "approvals").mkdir()
    man = mission.build_manifest(root)
    rec = dict(APPROVAL, content_sha=mission.content_sha(man, ["cases/beta/b.yaml"]))
    (root / "approvals" / "APR-0002.yaml").write_text(yaml.safe_dump(rec), encoding="utf-8")
    _edit(root, lambda d: d["thread"][1].update(approval="approvals/APR-0002.yaml"))
    mission.write_manifest(root)
    m = mission.load(root)
    st = m.step("beta-1")
    assert st.approval_file == "approvals/APR-0002.yaml" and st.approval["decision"] == "approved"


def test_content_sha_is_order_free():
    man = {"a.yaml": "1" * 64, "b.yaml": "2" * 64}
    assert mission.content_sha(man, ["a.yaml", "b.yaml"]) == mission.content_sha(man, ["b.yaml", "a.yaml"])
    assert mission.content_sha(man, ["a.yaml"]) != mission.content_sha(man, ["b.yaml"])


ACTION = {"id": "A-01", "owner": "Thermal seat", "due": "CDR",
          "text": {"en": "Add a survival heater.", "fr": "Ajouter un réchauffeur de survie."}}


def test_step_notes_and_actions_load(tmp_path):
    root = make_package(tmp_path)

    def add(doc):
        doc["thread"][0]["notes"] = {"en": "Run outside the sandbox.", "fr": "Exécuté hors du bac à sable."}
        doc["thread"][0]["approval"]["actions"] = [dict(ACTION), dict(ACTION, id="A-02", assigned=True,
                                                                     merges=["A-03"], text="Plain text.")]
    _edit(root, add)
    mission.write_manifest(root)
    m = mission.load(root)
    assert m.step("alpha-1").notes["fr"].startswith("Exécuté")
    assert [a["id"] for a in m.step("alpha-1").approval["actions"]] == ["A-01", "A-02"]
    assert m.step("beta-1").notes == {}


@pytest.mark.parametrize("bad", [
    {"due": "soon"},                       # not a review gate
    {"owner": ""},
    {"text": {"en": "only English"}},
    {"colour": "red"},                     # unknown key
])
def test_bad_actions_are_refused(tmp_path, bad):
    root = make_package(tmp_path)
    _edit(root, lambda doc: doc["thread"][0]["approval"].__setitem__("actions", [dict(ACTION, **bad)]))
    mission.write_manifest(root)
    assert "approval.actions" in _codes(root)


def test_action_ids_unique_across_the_package(tmp_path):
    root = make_package(tmp_path)

    def add(doc):
        doc["thread"][0]["approval"]["actions"] = [dict(ACTION)]
        doc["thread"][1]["approval"]["actions"] = [dict(ACTION)]
    _edit(root, add)
    mission.write_manifest(root)
    assert "approval.actions" in _codes(root)


def test_notes_must_be_bilingual(tmp_path):
    root = make_package(tmp_path)
    _edit(root, lambda doc: doc["thread"][0].__setitem__("notes", {"en": "English only"}))
    mission.write_manifest(root)
    assert "thread.notes" in _codes(root)
