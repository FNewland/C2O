"""deploy/gcp/c2o: batch import (signature, slips, no password on screen or command line),
class sync, the timetable controller's overrides and plan, setup/teardown dry runs, all against
stub gcloud and curl (the harness of test_content/test_gcp_admin_cli.py)."""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import pytest

from c2o_registry import batches, fixture

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("_gcp_cli_harness", ROOT / "sim/tests/test_content/test_gcp_admin_cli.py")
H = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = H
spec.loader.exec_module(H)

KEY = "K" * 48
EXTRA = r'''
bk = st.setdefault("bucket", {})
if pos[:2] == ["storage", "cat"]:
    name = pos[2].split("/", 3)[3]
    if name in bk:
        out(bk[name])
    out("", 1)
if pos[:2] == ["storage", "cp"]:
    name = pos[3].split("/", 3)[3]
    bk[name] = open(pos[2]).read(); save(); entry["bucket_put"] = name; out()
if pos[:2] == ["storage", "buckets"] and pos[2] == "describe":
    out("b" if st.get("controller", True) else "", 0 if st.get("controller", True) else 1)
if pos[:4] == ["secrets", "versions", "access", "latest"]:
    out(st.get("batch_key", ""), 0 if st.get("batch_key") else 1)
if pos[:3] == ["compute", "scp"] or (pos[:2] == ["compute", "scp"]):
    n = len([f for f in os.listdir(d) if f.startswith("scp-")])
    open(os.path.join(d, "scp-%d" % n), "w").write(open(pos[2]).read()); out()
if pos[:3] == ["scheduler", "jobs", "describe"]:
    out("ENABLED")
if pos[:2] == ["compute", "ssh"] and "registry-export" in (opt("--command") or ""):
    sys.stdin.read()
    out(json.dumps({"c2o_registry": 1, "kind": "timetable", "rev": 9, "slots": []}))
'''
STUB = H.GCLOUD_STUB.replace('if pos[:3] == ["config", "get-value", "account"]:', EXTRA + '\nif pos[:3] == ["config", "get-value", "account"]:', 1)


class Env(H.Env):
    def __init__(self, tmp, **state):
        super().__init__(tmp, **state)
        (self.dir / "gcloud").write_text(STUB)
        st = self.state()
        st.setdefault("batch_key", KEY)
        st.setdefault("bucket", {"timetable.json": json.dumps({"c2o_registry": 1, "kind": "timetable", "rev": 3,
                                                               "time_zone": "America/Toronto",
                                                               "slots": fixture.build_fixture(examples=False)["timetable"]["slots"]})})
        self.state_file.write_text(json.dumps(st))


@pytest.fixture
def env(tmp_path):
    return Env(tmp_path)


def _batch(tmp: Path, accounts, key=KEY.encode(), **over) -> Path:
    b = {"c2o_registry": 1, "kind": "batch", "id": "b-20270105-1458-3f2a", "class": fixture.CLASS_ID,
         "domain": "c2o.live", "made_at": "2027-01-05T14:58:00Z", "made_by": "acct#1", "accounts": accounts, **over}
    f = tmp / "c2o-b-20270105-1458-3f2a.json"
    f.write_text(json.dumps(batches.sign(b, key), ensure_ascii=False))
    return f


ACCTS = [{"account": "amelie.tremblay@c2o.live", "given": "Amélie", "family": "Tremblay", "lang": "fr", "role": "student"},
         {"account": "jdoe@c2o.live", "given": "Jane", "family": "Doe", "lang": "en", "role": "student"},
         {"account": "prof@c2o.live", "given": "Pat", "family": "Prof", "lang": "en", "role": "student"}]


def test_batch_dry_run_then_apply_prints_no_password_and_changes_no_existing_account(env, tmp_path):
    f = _batch(tmp_path, ACCTS)
    r = env.run("users", "import", str(f))
    out = H._out(r)
    assert r.returncode == 0, out
    assert "signature checked" in out and "create   amelie.tremblay@c2o.live" in out
    assert "not changed" in out                              # prof stays an instructor
    r = env.run("users", "import", str(f), "--apply", "--yes", stdin="\n")
    out = H._out(r)
    assert r.returncode == 0, out
    assert "slip(s) to print" in out and "Sheet deleted." in out and "temporary password" not in out
    created = [c for c in env.log("curl.log") if c["method"] == "POST" and c["url"].endswith("/users")]
    assert len(created) == 1 and created[0]["body"]["primaryEmail"] == "amelie.tremblay@c2o.live"
    pw = created[0]["body"]["password"]
    assert pw not in out
    for argv in env.gcloud():
        assert pw not in " ".join(argv)
    for c in env.log("curl.log"):
        assert pw not in " ".join(c["argv"])
    assert "prof@c2o.live" in env.state()["groups"]["c2o-instructors@c2o.live"]
    assert "prof@c2o.live" not in env.state()["groups"]["c2o-students@c2o.live"]
    snaps = sorted(p for p in env.dir.iterdir() if p.name.startswith("scp-"))
    snap = json.loads(snaps[-1].read_text())                  # class sync: the account states, no names
    assert snap["kind"] == "accounts" and "amelie.tremblay@c2o.live" in snap["accounts"]
    assert "Amélie" not in snaps[-1].read_text() and pw not in snaps[-1].read_text()
    assert not list(tmp_path.glob("c2o.*/c2o-account-slips.html"))


def test_students_ou_is_used_when_set(env, tmp_path):
    env.set_env("STUDENTS_OU=/Students")
    f = _batch(tmp_path, ACCTS[:1])
    r = env.run("users", "import", str(f), "--apply", "--yes", stdin="\n")
    assert r.returncode == 0, H._out(r)
    body = [c for c in env.log("curl.log") if c["method"] == "POST" and c["url"].endswith("/users")][0]["body"]
    assert body["orgUnitPath"] == "/Students"


def test_tampered_unsigned_or_instructor_batches_are_refused(env, tmp_path):
    f = _batch(tmp_path, ACCTS[:1])
    d = json.loads(f.read_text()); d["accounts"][0]["account"] = "boss@c2o.live"; f.write_text(json.dumps(d))
    r = env.run("users", "import", str(f), "--apply", "--yes")
    assert r.returncode != 0 and "signature does not match" in H._out(r)
    f = _batch(tmp_path, [dict(ACCTS[0], role="instructor")])
    assert "only makes student accounts" in H._out(env.run("users", "import", str(f)))
    f = _batch(tmp_path, ACCTS[:1], key=None)
    assert "not signed" in H._out(env.run("users", "import", str(f)))
    assert env.log("curl.log") == [] or all(c["method"] == "GET" for c in env.log("curl.log"))


def test_over_the_cap_stops_a_batch(tmp_path):
    users = [{"primaryEmail": f"u{i}@c2o.live", "name": {"fullName": "U"}, "isEnrolledIn2Sv": True,
              "suspended": False, "lastLoginTime": "1970-01-01T00:00:00.000Z"} for i in range(50)]
    e = Env(tmp_path, users=users)
    f = _batch(tmp_path, ACCTS[:1])
    r = e.run("users", "import", str(f), "--apply", "--yes")
    assert r.returncode != 0 and "--over-cap" in H._out(r)


def test_up_and_down_tell_the_controller(env):
    r = env.run("up", "--for", "90m", "--no-wait")
    assert r.returncode == 0, H._out(r)
    ovr = json.loads(env.state()["bucket"]["override.json"])
    assert ovr["up"]["sim"] is True and "down" not in ovr
    r = env.run("down", "--sim")
    assert r.returncode == 0, H._out(r)
    ovr = json.loads(env.state()["bucket"]["override.json"])
    assert ovr["down"]["vms"] == ["sim"] and "up" not in ovr
    r = env.run("schedule", "pause", "--yes")
    assert json.loads(env.state()["bucket"]["override.json"])["paused"] is True
    env.run("schedule", "resume")
    assert "paused" not in json.loads(env.state()["bucket"]["override.json"])


def test_schedule_show_prints_the_plan_and_the_cost(env):
    r = env.run("schedule", "show")
    out = H._out(r)
    assert r.returncode == 0, out
    assert "Timetable: 22 slots" in out and "Cost estimate" in out and "Scheduler job c2o-controller-tick: ENABLED" in out
    assert "The controller has not reported yet" in out


def test_schedule_sync_copies_the_timetable_from_the_ground_vm(env):
    r = env.run("schedule", "sync")
    assert r.returncode == 0, H._out(r)
    assert json.loads(env.state()["bucket"]["timetable.json"])["rev"] == 9


def test_help_lists_the_new_commands(env):
    out = env.run("help").stdout
    assert "c2o class sync" in out and "c2o schedule show" in out and len(out.splitlines()) <= 34
    assert "c2o users policy" in env.run("users", "--help").stdout
    assert "c2o schedule tick" in env.run("schedule", "--help").stdout


# ── setup.sh and teardown.sh against the public-site test's stub ──────

def _site_harness():
    sp = importlib.util.spec_from_file_location("_site_deploy_harness", ROOT / "deploy/public_site/tests/test_deploy_site.py")
    m = importlib.util.module_from_spec(sp)
    sys.modules[sp.name] = m
    sp.loader.exec_module(m)
    return m


def test_setup_creates_a_narrow_controller_and_the_asleep_fallback(tmp_path):
    import os
    import stat
    import yaml
    S = _site_harness()
    bin_dir = tmp_path / "bin"; bin_dir.mkdir()
    stub = tmp_path / "stub"; stub.mkdir()
    g = bin_dir / "gcloud"; g.write_text(S.STUB); g.chmod(g.stat().st_mode | stat.S_IEXEC)
    cenv = tmp_path / "c2o.env"
    cenv.write_text((ROOT / "deploy/gcp/c2o.env.example").read_text().replace("PROJECT=c2o-live-prod", "PROJECT=c2o-test"))
    e = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}", STUB_DIR=str(stub), C2O_ENV=str(cenv), TMPDIR=str(tmp_path))
    r = S.run(["bash", str(ROOT / "deploy/gcp/setup.sh")], e)
    assert r.returncode == 0, r.stderr[-2000:]
    cs = S.calls(stub)
    dep = next(c for c in cs if c[:2] == ["functions", "deploy"])
    assert "--no-allow-unauthenticated" in dep and "--region=northamerica-northeast2" in dep
    assert "--run-service-account=c2o-controller@c2o-test.iam.gserviceaccount.com" in dep
    role = next(c for c in cs if c[:3] == ["iam", "roles", "create"])
    perms = next(a for a in role if a.startswith("--permissions=")).split("=", 1)[1].split(",")
    assert set(perms) == {"compute.instances.get", "compute.instances.list", "compute.instances.start",
                          "compute.instances.stop", "compute.instances.resume", "compute.zoneOperations.get"}
    job = next(c for c in cs if c[:4] == ["scheduler", "jobs", "create", "http"])
    assert "--schedule=*/5 * * * *" in job and "--location=northamerica-northeast2" in job
    assert any(a.startswith("--oidc-service-account-email=c2o-controller@") for a in job)
    site_grant = [c for c in cs if c[:3] == ["storage", "buckets", "add-iam-policy-binding"]
                  and "gs://c2o-test-site" in c and any("c2o-controller" in a for a in c)]
    assert site_grant and any("objects/asleep/" in a for a in site_grant[0])
    assert any(c[:3] == ["storage", "buckets", "create"] and "gs://c2o-test-control" in c and "--public-access-prevention" in c
               for c in cs)
    md = " ".join(" ".join(c) for c in cs if c[:3] == ["compute", "instances", "add-metadata"])
    assert "c2o-iap-audience-portal=/projects/123456789012/global/backendServices/4242" in md and "c2o-control-bucket=c2o-test-control" in md
    um = yaml.safe_load((stub / "c2o-urlmap.yaml").read_text())
    pol = um["defaultCustomErrorResponsePolicy"]
    assert pol["errorService"].endswith("/backendBuckets/c2o-be-site")
    assert pol["errorResponseRules"][0]["path"] == "/asleep/index.html"
    r = S.run(["bash", str(ROOT / "deploy/gcp/teardown.sh")], dict(e, STUB_HAVE="bucket"), input="c2o-test\n")
    assert r.returncode == 0, r.stderr[-2000:]


# ── c2o breakpoints build|check (the course start points on the simulator VM) ──

def _bp_ssh(env):
    out = []
    for e in env.log("gcloud.log"):
        a = e["argv"]
        cmd = next((x for x in a if x.startswith("--command=")), "")
        if a[:2] == ["compute", "ssh"] and "breakpoints" in cmd:
            out.append((a[2], cmd))
    return out


def test_breakpoints_build_runs_on_the_simulator_vm_outside_class(env):
    r = env.run("breakpoints", "build")
    assert r.returncode == 0, H._out(r)
    calls = _bp_ssh(env)
    assert [vm for vm, _ in calls] == ["c2o-sim-vm"] and 'sudo bash "$t" breakpoints ensure' in calls[0][1]
    r = env.run("breakpoints", "check")
    assert r.returncode == 0 and 'breakpoints check' in _bp_ssh(env)[-1][1]
    assert env.run("breakpoints", "nonsense").returncode != 0
    assert "c2o breakpoints build" in env.run("breakpoints", "--help").stdout


def test_breakpoints_build_is_refused_during_a_slot_unless_forced(tmp_path):
    from datetime import datetime, timedelta, timezone
    now = datetime.now(timezone.utc).astimezone(__import__("zoneinfo").ZoneInfo("America/Toronto"))
    slot = {"id": "now-slot", "date": now.date().isoformat(), "start": (now - timedelta(minutes=5)).strftime("%H:%M"),
            "end": "23:59", "kind": "class", "class": fixture.CLASS_ID, "audience": "class", "runs": ["design"],
            "title": {"en": "Now", "fr": "Maintenant"}}
    if slot["start"] >= slot["end"] or now.hour == 0:
        pytest.skip("too close to midnight in Toronto for a same-day slot")
    env = Env(tmp_path, bucket={"timetable.json": json.dumps({"c2o_registry": 1, "kind": "timetable", "rev": 1,
                                                              "time_zone": "America/Toronto", "slots": [slot]})})
    r = env.run("breakpoints", "build")
    assert r.returncode != 0 and "now-slot" in H._out(r) and _bp_ssh(env) == []
    r = env.run("breakpoints", "build", "--force")
    assert r.returncode == 0, H._out(r)
    assert len(_bp_ssh(env)) == 1


def test_breakpoints_need_the_simulator_vm_running(tmp_path):
    env = Env(tmp_path, vms={"c2o-ground-vm": "RUNNING", "c2o-sim-vm": "TERMINATED"})
    r = env.run("breakpoints", "build")
    assert r.returncode != 0 and "c2o up --sim=cloud --for 1h" in H._out(r) and _bp_ssh(env) == []


def test_vm_bootstrap_builds_inside_the_sim_container_and_restarts_it():
    text = (ROOT / "deploy/gcp/vm-bootstrap.sh").read_text()
    body = text.split("breakpoints() {", 1)[1].split("\n}\n", 1)[0]
    assert "compose run --rm --no-deps -T " in body and 'python tools/make_course_breakpoints.py "--$mode"' in body
    # the image leaves tests/ out, and the builder needs the acceptance fly-through (failed on the VM, 12 Dec 2026)
    assert ':/opt/smo/tests/test_acceptance:ro" sim' in body and "test_leop_commissioning_flythrough.py" in body
    assert "compose restart sim" in body and '[ "$ROLE" = sim ]' in body
