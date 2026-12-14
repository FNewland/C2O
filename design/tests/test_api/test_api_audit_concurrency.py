"""API audit 2026-12-14: a class on one study at once (in-process, asyncio).

``CLASS`` clients (fixture people) write interleaved: elements, edits of one shared element with
the version each read, requirements (unique ids, then one code claimed by all), accept-all on
suggested links, budget allocations, logbook entries, proposals, seat claims and releases, and
analysis runs. Afterwards: no 5xx, no duplicated rows, the caches equal the database after a
reload, every edit is either applied or refused (no lost update), and the event loop kept
answering. The numbers are printed (``-s``) for the audit report.
"""
from __future__ import annotations

import asyncio
import statistics
import time

import pytest

CLASS = int(__import__("os").environ.get("AUDIT_CLASS", "30"))
PROF = {"X-Goog-Authenticated-User-Email": "accounts.google.com:prof@school.example", "X-C2O-Name": "Prof"}


def person(i: int) -> dict:
    return {"X-Goog-Authenticated-User-Email": f"accounts.google.com:student{i:02d}@school.example",
            "X-C2O-Name": f"Student {i:02d}"}


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    from spacecdf_server.seats import store
    monkeypatch.setenv("SPACECDF_INSTRUCTORS", "prof@school.example")
    monkeypatch.delenv("SMO_INSTRUCTORS", raising=False)
    monkeypatch.setenv("SMO_LOGBOOK_DIR", str(tmp_path / "logbook"))
    monkeypatch.setenv("SPACECDF_DATA_DIR", str(tmp_path / "data"))
    store.reset_memory()
    yield
    store.reset_memory()


class Meter:
    """Status counts, latencies, and the longest the event loop went without a tick."""

    def __init__(self):
        self.status: dict[int, int] = {}
        self.lat: list[float] = []
        self.max_gap = 0.0
        self._stop = False

    async def call(self, coro):
        t = time.perf_counter()
        r = await coro
        self.lat.append(time.perf_counter() - t)
        self.status[r.status_code] = self.status.get(r.status_code, 0) + 1
        return r

    async def ticker(self):
        last = time.perf_counter()
        while not self._stop:
            await asyncio.sleep(0.01)
            now = time.perf_counter()
            self.max_gap = max(self.max_gap, now - last - 0.01)
            last = now

    def phase(self, name: str, report: list[str]) -> None:
        report.append(f"  loop stall during {name}: {self.max_gap * 1000:.0f}ms")
        self.worst = max(getattr(self, "worst", 0.0), self.max_gap)
        self.max_gap = 0.0

    def summary(self) -> str:
        p95 = sorted(self.lat)[int(0.95 * (len(self.lat) - 1))] if self.lat else 0
        return (f"requests={len(self.lat)} status={dict(sorted(self.status.items()))} "
                f"median={statistics.median(self.lat) * 1000:.0f}ms p95={p95 * 1000:.0f}ms "
                f"max={max(self.lat) * 1000:.0f}ms loop_max_stall={max(self.max_gap, getattr(self, 'worst', 0.0)) * 1000:.0f}ms")


async def test_a_class_on_one_study(client, study_obj, study):
    from sqlalchemy import func, select
    from spacecdf_server.db.engine import get_session_factory
    from spacecdf_server.db.models import DesignElementRow, RequirementRow
    from spacecdf_server.routers import elements, requirements

    m = Meter()
    tick = asyncio.create_task(m.ticker())
    report: list[str] = []

    tree = (await client.post(f"/api/studies/{study}/product-tree/default", json={})).json()
    assert tree.get("created"), tree
    sc = next(e for e in elements._elements.values() if e["study_id"] == study and e["element_type"] == "system")

    # 1. everyone adds two blocks at once
    rs = await asyncio.gather(*[m.call(client.post(f"/api/elements/?study_id={study}", json={
        "name": f"Unit {i}-{k}", "element_type": "subsystem", "parent_id": sc["id"], "subsystem_domain": "power"}))
        for i in range(CLASS) for k in range(2)])
    assert all(r.status_code == 200 for r in rs), [r.text for r in rs if r.status_code != 200][:3]
    made = {r.json()["id"] for r in rs}
    assert len(made) == 2 * CLASS

    # 2. everyone edits one shared block with the version they read
    target = rs[0].json()
    edits = await asyncio.gather(*[m.call(client.patch(f"/api/elements/{target['id']}", json={
        "version": target["version"], "description": f"from {i}"})) for i in range(CLASS)])
    ok = [e for e in edits if e.status_code == 200]
    conflicts = [e for e in edits if e.status_code == 409]
    assert len(ok) == 1 and len(conflicts) == CLASS - 1, sorted(e.status_code for e in edits)
    now = elements._elements[target["id"]]
    assert now["version"] == target["version"] + 1 and now["description"] == ok[0].json()["description"]
    m.phase("elements and shared edit", report)
    report.append(f"shared edit: {len(ok)} applied, {len(conflicts)} conflicts, 0 lost")

    # 3. requirements: unique ids at once, then one code claimed by everyone
    rs = await asyncio.gather(*[m.call(client.post("/api/requirements/", json={
        "id": f"REQ-C{i:03d}", "study_id": study, "level": "system", "text": f"Requirement {i}"}))
        for i in range(CLASS)])
    assert all(r.status_code == 200 for r in rs), [r.text for r in rs if r.status_code != 200][:3]
    rs = await asyncio.gather(*[m.call(client.post("/api/requirements/", json={
        "study_id": study, "level": "system", "code": "SYS-RACE", "text": f"Race {i}"})) for i in range(CLASS)])
    won = [r for r in rs if r.status_code == 200]
    assert len(won) == 1 and all(r.status_code == 409 for r in rs if r.status_code != 200), \
        sorted(r.status_code for r in rs)
    m.phase("requirements", report)
    report.append(f"same code by {CLASS}: {len(won)} created, {CLASS - len(won)} refused 409")

    # 4. accept-all on suggested links, everyone at once (the panel sends one PATCH per link)
    ids = sorted(made)
    for a, b in zip(ids[0:20:2], ids[1:20:2]):
        r = await client.post(f"/api/interfaces/?study_id={study}", json={
            "name": "", "interface_type": "power", "from_element_id": a, "to_element_id": b,
            "status": "suggested", "origin": "rule:test"})
        assert r.status_code == 200, r.text
    links = [i for i in elements._interfaces.values() if i["study_id"] == study and i["status"] == "suggested"]
    snap = [(i["id"], i["version"]) for i in links]
    rs = await asyncio.gather(*[m.call(client.patch(f"/api/interfaces/{iid}", json={"version": v, "status": "accepted"}))
                                for _ in range(CLASS) for iid, v in snap])
    assert all(r.status_code == 200 for r in rs), sorted({r.status_code for r in rs})
    assert all(elements._interfaces[iid]["status"] == "accepted" and elements._interfaces[iid]["version"] == v + 1
               for iid, v in snap)
    m.phase("accept-all", report)
    report.append(f"accept-all: {len(snap)} links x {CLASS} people = {len(rs)} PATCH, all 200, one version step each")

    # 5. allocations, logbook entries, analysis runs, interleaved
    sub = next(e for e in elements._elements.values() if e["study_id"] == study and e["element_type"] == "subsystem")
    jobs = []
    for i in range(CLASS):
        jobs.append(client.post(f"/api/elements/{sub['id']}/allocations", json={"budget_type": "power",
                                                                               "allocation_value": float(i)}))
        jobs.append(client.post("/api/logbook/entries", headers=person(i), json={
            "kind": "thought", "tool": "design", "text": f"note {i}", "context": {"study_id": study}}))
        if i % 6 == 0:
            jobs.append(client.post(f"/api/studies/{study}/analyses/vv/run"))
    t0 = time.perf_counter()
    rs = await asyncio.gather(*[m.call(j) for j in jobs])
    mixed_s = time.perf_counter() - t0
    assert all(r.status_code < 500 for r in rs), [r.text for r in rs if r.status_code >= 500][:3]
    allocs = [a for a in elements._budget_allocations if a["element_id"] == sub["id"] and a["budget_type"] == "power"]
    assert len(allocs) == 1, f"one allocation per element and kind, found {len(allocs)}"
    m.phase("mixed burst", report)
    report.append(f"mixed burst: {len(jobs)} requests in {mixed_s:.1f}s, allocations kept 1 row")

    # 6. a seat study: everyone claims, half release, all at once
    sid2 = "study-seats"
    from spacecdf_common.models.study import Study
    from spacecdf_server.db.models import StudyRow
    from spacecdf_server.routers.studies import get_study_store
    async with get_session_factory()() as s:
        s.add(StudyRow(id=sid2, name="Seats", meta_json={}))
        await s.commit()
    get_study_store()[sid2] = Study(id=sid2, name="Seats")
    assert (await client.post(f"/api/studies/{sid2}/team/preset", json={"team_size": "9"}, headers=PROF)).status_code == 200
    roles = ["power_engineer", "thermal_engineer", "aocs_engineer", "comms_engineer", "structures_engineer", "team_leader"]
    rs = await asyncio.gather(*[m.call(client.post(f"/api/studies/{sid2}/team/claim", headers=person(i),
                                                   json={"seats": [roles[i % len(roles)]]})) for i in range(CLASS)])
    claimed = sum(r.status_code == 200 for r in rs)
    rs2 = await asyncio.gather(*[m.call(client.post(f"/api/studies/{sid2}/team/release", headers=person(i),
                                                    json={"seat": roles[i % len(roles)]})) for i in range(0, CLASS, 2)])
    assert all(r.status_code < 500 for r in [*rs, *rs2])
    team = (await client.get(f"/api/studies/{sid2}/team", headers=PROF)).json()
    holders = [h["person_id"] for s in team["seats"] for h in s.get("holders") or []]
    assert len(holders) == len(set(holders)), "a person holds a seat once"
    assert len(holders) == claimed - sum(r.status_code == 200 for r in rs2), (len(holders), claimed)
    m.phase("seats", report)
    report.append(f"seats: {claimed} claims, {sum(r.status_code == 200 for r in rs2)} releases, {len(holders)} held, no duplicates")

    # 7. restart: drop the caches, reload from the database, compare
    before_el = {k: dict(v) for k, v in elements._elements.items() if v["study_id"] == study}
    before_req = {k: dict(v) for k, v in requirements._requirements.items() if v.get("study_id") == study}
    elements._elements.clear()
    elements._interfaces.clear()
    requirements.reset_requirement_cache()
    await elements.init_element_cache()
    await requirements.init_requirement_cache()
    after_el = {k: v for k, v in elements._elements.items() if v["study_id"] == study}
    after_req = {k: v for k, v in requirements._requirements.items() if v.get("study_id") == study}
    assert set(after_el) == set(before_el) and set(after_req) == set(before_req)
    keys = ("name", "version", "description", "parent_id", "element_type")
    def same(a, b):
        return (a if a not in (None, "") else None) == (b if b not in (None, "") else None)   # "" is stored for None
    diff = [k for k in before_el if not all(same(before_el[k].get(f), after_el[k].get(f)) for f in keys)]
    assert not diff, [(k, f, before_el[k].get(f), after_el[k].get(f)) for k in diff[:3] for f in keys
                      if not same(before_el[k].get(f), after_el[k].get(f))]
    async with get_session_factory()() as s:
        n_el = (await s.execute(select(func.count()).select_from(DesignElementRow)
                                .where(DesignElementRow.study_id == study))).scalar()
        n_req = (await s.execute(select(func.count()).select_from(RequirementRow)
                                 .where(RequirementRow.study_id == study))).scalar()
    assert n_el == len(before_el) and n_req == len(before_req)
    report.append(f"restart: {len(after_el)} elements and {len(after_req)} requirements identical to the cache")

    m._stop = True
    await tick
    assert not any(code >= 500 for code in m.status), m.status
    print("\n".join(["", "CONCURRENCY " + m.summary(), *report]))


async def test_parallel_analysis_runs_publish_every_parameter(client, study_obj, study, caplog):
    """Two people pressing Run at once: before, both created the parameter definitions and the
    loser's run dropped them (UNIQUE constraint failed: parameter_definitions.name)."""
    import logging
    from tests.test_api.conftest import make_element
    await make_element(client, study, "Mission", "mission")
    caplog.set_level(logging.ERROR, logger="spacecdf_server.services.analysis_results")
    rs = await asyncio.gather(*[client.post(f"/api/studies/{study}/analyses/vv/run") for _ in range(6)])
    assert all(r.status_code == 200 for r in rs), [r.text for r in rs if r.status_code != 200][:2]
    failed = [r.getMessage() for r in caplog.records if r.getMessage().startswith("publish: parameter")]
    assert not failed, failed[:3]


async def test_restart_reloads_links_allocations_team_and_study(client, study_obj, study):
    """Drop every cache the routers keep and load them again from the database: what a second
    browser reads after a server restart is what the first one saved."""
    from spacecdf_server.routers import elements, studies
    from spacecdf_server.seats import store
    tree = (await client.post(f"/api/studies/{study}/product-tree/default", json={})).json()
    assert tree.get("created")
    sc = next(e for e in elements._elements.values() if e["study_id"] == study and e["element_type"] == "system")
    a = (await client.post(f"/api/elements/?study_id={study}", json={"name": "EPS", "element_type": "subsystem",
                                                                    "parent_id": sc["id"], "subsystem_domain": "power"})).json()
    b = (await client.post(f"/api/elements/?study_id={study}", json={"name": "OBC", "element_type": "subsystem",
                                                                    "parent_id": sc["id"], "subsystem_domain": "obdh"})).json()
    i = (await client.post(f"/api/interfaces/?study_id={study}", json={"name": "pwr", "interface_type": "power",
                                                                      "from_element_id": a["id"], "to_element_id": b["id"]})).json()
    i = (await client.patch(f"/api/interfaces/{i['id']}", json={"version": i["version"], "status": "accepted",
                                                               "properties": {"voltage_v": 5}})).json()
    r = await client.post(f"/api/elements/{a['id']}/allocations", json={"budget_type": "power", "allocation_value": 7.5})
    assert r.status_code == 200, r.text
    assert (await client.post(f"/api/studies/{study}/team/preset", json={"team_size": "9"}, headers=PROF)).status_code == 200
    assert (await client.post(f"/api/studies/{study}/team/claim", json={"seats": ["power_engineer"]},
                              headers=person(1))).status_code == 200
    team_before = (await client.get(f"/api/studies/{study}/team", headers=PROF)).json()

    iface_before = dict(elements._interfaces[i["id"]])
    alloc_before = [dict(x) for x in elements._budget_allocations if x["element_id"] == a["id"]]
    elements._elements.clear()
    elements._interfaces.clear()
    elements._budget_allocations.clear()
    studies.get_study_store().clear()
    store.reset_memory()
    await elements.init_element_cache()
    await studies.init_study_cache()

    after = elements._interfaces[i["id"]]
    for k in ("status", "version", "properties", "from_element_id", "to_element_id", "interface_type"):
        assert after.get(k) == iface_before.get(k), (k, iface_before.get(k), after.get(k))
    alloc_after = [x for x in elements._budget_allocations if x["element_id"] == a["id"]]
    assert [(x["budget_type"], x["allocation_value"]) for x in alloc_after] == \
        [(x["budget_type"], x["allocation_value"]) for x in alloc_before]
    assert study in studies.get_study_store()
    team_after = (await client.get(f"/api/studies/{study}/team", headers=PROF)).json()
    held = lambda t: sorted((s["id"], h["person_id"]) for s in t["seats"] for h in s.get("holders") or [])  # noqa: E731
    assert held(team_after) == held(team_before) and held(team_after)
