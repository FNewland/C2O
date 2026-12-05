"""A small worked-example package for the c2o_web tests (the fake tool's square case)."""
import base64
import json
from pathlib import Path

import yaml

from c2o_core import mission

RUN = "1733338920-9c41e0aa12bf"
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
CASE = "schema: c2o.webfake.square/1\ntitle: Example square\nx: 3\nlimit: 100\n"


def make_package(base: Path, pid: str = "demo") -> Path:
    root = Path(base) / pid
    (root / "cases" / "webfake").mkdir(parents=True)
    (root / "cases" / "webfake" / "ex_square.yaml").write_text(CASE, encoding="utf-8")
    (root / "cases" / "elsewhere").mkdir(parents=True)
    (root / "cases" / "elsewhere" / "up.yaml").write_text("schema: c2o.elsewhere.up/1\nz: 1\n", encoding="utf-8")
    out = root / "runs" / "webfake" / RUN / "out"
    out.mkdir(parents=True)
    (out / "square_result.md").write_text("# Example square\n\n## Checks\n\n- **pass** y below 100: y = 9\n",
                                          encoding="utf-8")
    (out / "NUMBERS.md").write_text("| Label | Value | Unit |\n|---|---|---|\n| y | 9.0 | m |\n", encoding="utf-8")
    (out / "webfake_square.png").write_bytes(PNG)
    (out.parent / "status.json").write_text(json.dumps({"state": "done", "tool": "webfake", "source": "example",
                                                        "case": "ex_square.yaml", "lang": "fr"}), encoding="utf-8")
    (out.parent / "web_result.json").write_text(json.dumps({
        "exit_code": 0, "passed": True, "title": "Example square", "kind": "square",
        "checks": [{"name": "y below 100", "passed": True, "detail": "y = 9"}], "scalars": {"y": 9.0}}),
        encoding="utf-8")
    appr = {"schema": "c2o.context.approval/1", "id": "APR-0001", "ci": "1600-TH-CASES", "version": 1,
            "baseline": "AB-1", "decision": "approved", "proposed_by": "c2o-seed",
            "decided_by": [{"role": "author", "at": "2026-12-04T15:00:00Z"}],
            "evidence": [{"tool": "webfake", "run": RUN}], "rationale": "Square of the seeded value.",
            "content_sha": ""}
    doc = {"schema": "c2o.mission/1", "id": pid, "version": 1, "spacecraft": "EOSAT-1",
           "title": {"en": "Demo mission", "fr": "Mission de démonstration"},
           "description": {"en": "A two-step demo.", "fr": "Une démo en deux étapes."},
           "thread": [
               {"id": "up", "tool": "elsewhere", "stage": "design", "phase": "A",
                "cases": ["cases/elsewhere/up.yaml"], "seeded_from": [{"source": "eosat1", "output": "orbit"}],
                "approval": dict(appr, id="APR-0000", evidence=[])},
               {"id": "square", "tool": "webfake", "stage": "subsystems", "phase": "B",
                "title": {"en": "Square the seed", "fr": "Carré de la valeur reprise"},
                "cases": ["cases/webfake/ex_square.yaml"],
                "seeded_from": [{"step": "up", "output": "z", "value": 3, "unit": "m", "into": "x"}],
                "approval": appr,
                "runs": [{"id": RUN, "case": "cases/webfake/ex_square.yaml", "dir": f"runs/webfake/{RUN}"}]},
           ]}
    (root / "mission.yaml").write_text(yaml.safe_dump(doc, sort_keys=False, allow_unicode=True), encoding="utf-8")
    mission.write_manifest(root)
    mission.load(root)
    return root
