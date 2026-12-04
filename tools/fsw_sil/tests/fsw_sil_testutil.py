"""Paths and helpers shared by the fsw_sil tests (imported by name, never ``from conftest``)."""
import json
import os
import shutil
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
PATCH = PKG / "sim_patch" / "0001-external-obsw-bridge.patch"
SIM = REPO / "sim" if REPO else None


def sim_ok() -> tuple[bool, str]:
    from c2o_fsw_sil.harness import sim_available
    return sim_available(SIM)


# Second route for packet octets: the simulator's own builders, run in a SEPARATE Python
# process (c2o_core.external.run_external, python -I -B). The GPL code is never imported by
# an MIT module or by this test process (TOOL_MAP principle 8).
SIM_BUILDERS = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from smo_common.protocol.ecss_packet import build_tc_packet, crc16_ccitt
from smo_common.telemetry.tm_builder import TMBuilder
job = json.load(open("job.json", encoding="utf-8"))
out = {}
for name, tc in job.get("tc", {}).items():
    out[name] = build_tc_packet(tc["apid"], tc["service"], tc["subtype"], bytes.fromhex(tc["data_hex"]),
                                seq_count=tc["seq"]).hex()
for name, h in job.get("hk", {}).items():
    b = TMBuilder(apid=h["apid"], time_source=lambda: h["obt"])
    b._seq_count = h["seq"] - 1
    struct_ = [(int(p), f, s) for p, f, s in h["structure"]]
    out[name] = b.build_hk_packet(h["sid"], {int(k): v for k, v in h["values"].items()},
                                  hk_structure=struct_).hex()
for name, s in job.get("s1", {}).items():
    b = TMBuilder(apid=1, time_source=lambda: s["obt"])
    b._seq_count = s["seq"] - 1
    fn = {"1": b.build_verification_acceptance, "7": b.build_verification_completion}[str(s["subtype"])]
    out[name] = fn(s["tc_apid"], s["tc_seq"]).hex()
for name, s in job.get("s1f", {}).items():
    b = TMBuilder(apid=1, time_source=lambda: s["obt"])
    b._seq_count = s["seq"] - 1
    fn = {"2": b.build_verification_failure, "8": b.build_execution_failure}[str(s["subtype"])]
    out[name] = fn(s["tc_apid"], s["tc_seq"], s["code"], s["reason"]).hex()
for name, s in job.get("p20", {}).items():
    b = TMBuilder(apid=1, time_source=lambda: s["obt"])
    b._seq_count = s["seq"] - 1
    out[name] = b.build_param_value_report(s["pid"], s["value"]).hex()
for name, s in job.get("s17", {}).items():
    b = TMBuilder(apid=1, time_source=lambda: s["obt"])
    b._seq_count = s["seq"] - 1
    out[name] = b.build_connection_test_report().hex()
for name, d in job.get("crc", {}).items():
    out[name] = crc16_ccitt(bytes.fromhex(d))
json.dump(out, open("out.json", "w"))
'''


def run_sim_builders(job: dict) -> dict:
    """Run the simulator's packet builders in a separate process; return their output."""
    from c2o_core.external import run_external
    common = SIM / "packages" / "smo-common" / "src"
    r = run_external([sys.executable, "-I", "-B", "builders.py", str(common)],
                     inputs={"builders.py": SIM_BUILDERS, "job.json": json.dumps(job)},
                     timeout=120, version_args=None,
                     env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    if not r.ok:
        raise RuntimeError(r.stderr[-2000:])
    return json.loads((r.workdir / "out.json").read_text())


def patched_sim_tree(tmp: Path) -> Path | None:
    """A copy of sim/ (packages and configs only) with the proposed patch applied, or None."""
    env = os.environ.get("C2O_FSW_SIL_PATCHED_SIM")
    if env:
        return Path(env)
    if shutil.which("patch") is None or SIM is None:
        return None
    dst = tmp / "sim"
    (dst / "packages").mkdir(parents=True)
    ign = shutil.ignore_patterns("__pycache__", "*.pyc")
    for p in ("smo-common", "smo-simulator"):
        shutil.copytree(SIM / "packages" / p, dst / "packages" / p, ignore=ign)
    shutil.copytree(SIM / "configs", dst / "configs", ignore=ign)
    import subprocess
    r = subprocess.run(["patch", "-p1", "-i", str(PATCH)], cwd=dst, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"patch does not apply to this sim/: {r.stdout}{r.stderr}")
    return dst
