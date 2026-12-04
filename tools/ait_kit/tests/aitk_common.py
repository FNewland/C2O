"""Paths and helpers shared by the ait_kit tests (imported by name; not a conftest import)."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PKG = HERE.parent
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG.parent / "c2o_core" / "src"))

from c2o_core import eosat1  # noqa: E402

REPO = eosat1.find_repo_root(HERE)
EXAMPLES = PKG / "examples" / "eosat1"
BENCH = PKG / "benchmarks"
V1 = REPO / "books" / "V1-assembly-integration-test" if REPO else None
PROCS = REPO / "sim" / "configs" / "eosat1" / "procedures" if REPO else None

# Second route for the simulator cross-check. It runs in a SEPARATE Python process
# (c2o_core.external.run_external): the GPL simulator code is never imported by an
# MIT module or by this test process (TOOL_MAP principle 8).
SIM_SCRIPT = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from smo_common.procedures.schema import markdown_steps, validate_steps
job = json.load(open("job.json", encoding="utf-8"))
out = {"validate": {}, "markdown": {}}
for name, steps in job.get("validate", {}).items():
    out["validate"][name] = validate_steps(steps)
for name, path in job.get("markdown", {}).items():
    steps, problems = markdown_steps(open(path, encoding="utf-8").read())
    out["markdown"][name] = {"command": sum(s["type"] == "command" for s in steps),
                             "go_nogo": sum(s["type"] == "go_nogo" for s in steps),
                             "tlm_check": sum(s["type"] == "tlm_check" for s in steps),
                             "problems": len(problems)}
json.dump(out, open("out.json", "w", encoding="utf-8"))
'''


def run_sim(job: dict) -> dict:
    """Run the simulator's validator and Markdown adapter as an external program."""
    from c2o_core.external import run_external
    src = REPO / "sim" / "packages" / "smo-common" / "src"
    res = run_external([sys.executable, "-I", "-B", "sim_check.py", str(src)],
                       inputs={"sim_check.py": SIM_SCRIPT, "job.json": json.dumps(job)}, timeout=300)
    assert res.ok, res.stderr
    return json.loads(res.files["out.json"].read_text(encoding="utf-8"))


def line_scan(text: str) -> dict:
    """Independent count of a card: plain string tests, no regular expressions.

    Steps are '### Step' lines inside '## Procedure Steps'; TC and Verify lines are
    counted when they start with '**TC:**' / '**Verify:**' (after an optional list marker)
    while inside the steps section."""
    steps = tc = ver = gng = 0
    inside = False
    for line in text.splitlines():
        if line.startswith("## ") :
            inside = line[3:].strip().lower().startswith("procedure steps")
            continue
        if not inside:
            continue
        s = line.lstrip()
        for marker in ("- ", "* ", "+ ", "> "):
            if s.startswith(marker):
                s = s[len(marker):].lstrip()
        if line.startswith("### Step"):
            steps += 1
        elif s.startswith("**TC:**"):
            tc += 1
        elif s.startswith("**Verify:**"):
            ver += 1
        elif s.startswith("**GO/NO-GO:**") or s.startswith("**GO/NOGO:**"):
            gng += 1
    return {"steps": steps, "tc": tc, "verify": ver, "gonogo": gng}
