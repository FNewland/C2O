"""Browser check of the owner rulings of 14 December 2026 (run against a seeded server).

    python3 design/tests/e2e_audit/walk_rulings.py --base http://127.0.0.1:8104 --study <NFI S4 id> \
        --db /tmp/.../main.db --out /tmp/spacecdf_walk_rulings

What it looks at, in English and in French:

1. the activity tabs offered at mission, space segment, spacecraft, subsystem and ground station,
   the "tabs not offered here" list with its reasons, "Open it on …" and "Open it here";
2. the Blocks tab and the proposal form: no mass or power on the mission or a ground station;
3. Budget › Data (the daily closure in MB per day) and the one mass figure on the spacecraft;
4. stack approval refused without a waiver, accepted with one, and the waiver shown;
5. a database that cannot be written (another process holds its write lock): one plain sentence;
6. the project file, searched for "@" (the walk signs in with an invented address).

Prints one line per check and exits 1 when one fails. People are invented.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from playwright.sync_api import sync_playwright  # noqa: E402

from audit_lib import Recorder, api, join, lang  # noqa: E402

ADDRESS = "walk.testperson@example.org"
SPACECRAFT_TABS = {"spacecraft", "modes", "electrical", "data", "tmtc", "fdir", "aocs"}
EXPECT = {
    "mission": {"blocks", "budget", "requirements", "functions", "interfaces", "ops", "trace", "decide", "analyses",
                "licensing", "diagrams"},
    "ground": {"blocks", "budget", "requirements", "interfaces", "icd", "ops", "decide", "analyses", "licensing", "diagrams"},
}
results: list[tuple[bool, str]] = []


def check(ok: bool, what: str) -> bool:
    results.append((bool(ok), what))
    print(("  ok   " if ok else "  FAIL ") + what)
    return bool(ok)


def crumbs(els: list[dict], target: dict | None) -> list[dict]:
    by_id = {e["id"]: e for e in els}
    chain: list[dict] = []
    e = target
    while e:
        chain.insert(0, {"id": e["id"], "name": e["name"], "type": e["element_type"]})
        e = by_id.get(e.get("parent_id"))
    return chain


def go(pg, study: str, els: list[dict], target: dict | None, code: str) -> None:
    pg.evaluate("([s, c]) => localStorage.setItem('scdf.breadcrumb', JSON.stringify({study: s, crumbs: c}))",
                [study, crumbs(els, target)])
    pg.reload()
    pg.wait_for_timeout(2500)
    lang(pg, code)
    box = pg.locator("[data-testid=show-all]")
    if box.count() and box.get_attribute("aria-pressed") != "true":
        box.click()
        pg.wait_for_timeout(300)


def tab_ids(pg) -> set[str]:
    tabs = pg.locator("[id^=act-tab-]")
    return {tabs.nth(i).get_attribute("id")[8:] for i in range(tabs.count())}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://127.0.0.1:8104")
    ap.add_argument("--study", required=True)
    ap.add_argument("--db", default="", help="the server's SQLite file, to hold its write lock for check 5")
    ap.add_argument("--out", default="/tmp/spacecdf_walk_rulings")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1366, "height": 768}, accept_downloads=True, extra_http_headers={
            "X-Goog-Authenticated-User-Email": f"accounts.google.com:{ADDRESS}"})
        pg = ctx.new_page()
        r = Recorder(f"rulings {a.study}").attach(pg)
        join(pg, a.base, "Walk Testperson")
        pg.evaluate("s => localStorage.setItem('scdf.study', s)", a.study)
        _, els = api(pg, "GET", f"/api/studies/{a.study}/elements")
        pick = lambda f: next((e for e in els if f(e)), None)  # noqa: E731
        places = {
            "mission": None,
            "space segment": pick(lambda e: e["element_type"] == "segment" and e.get("segment") == "space"),
            "spacecraft": pick(lambda e: e["element_type"] == "system" and e.get("segment") == "space"),
            "subsystem": pick(lambda e: e["element_type"] == "subsystem" and e.get("segment") == "space"
                              and e.get("subsystem_domain") == "power"),
            "ground station": pick(lambda e: e["element_type"] == "system" and e.get("segment") == "ground"),
        }
        places_blocks = {**places, "ground segment": pick(lambda e: e["element_type"] == "segment" and e.get("segment") == "ground")}

        # ── 1. tabs by level and segment ─────────────────────────────────────────
        for code in ("en", "fr"):
            for name, el in places.items():
                r.step = f"tabs/{code}/{name}"
                go(pg, a.study, els, el, code)
                shown = tab_ids(pg)
                if name in ("space segment", "spacecraft", "subsystem"):
                    check(SPACECRAFT_TABS <= shown and len(shown) == 19, f"[{code}] {name}: all 19 tabs offered ({len(shown)})")
                    check(pg.locator("[data-testid=tabs-not-offered]").count() == 0, f"[{code}] {name}: no 'not offered' list")
                else:
                    key = "mission" if name == "mission" else "ground"
                    check(shown == EXPECT[key], f"[{code}] {name}: tabs are {sorted(shown)}")
                    check(not (shown & SPACECRAFT_TABS), f"[{code}] {name}: no FDIR, AOCS modes or Electrical tab")
                    btn = pg.locator("[data-testid=tabs-not-offered]")
                    check(btn.count() == 1, f"[{code}] {name}: 'tabs not offered here' is shown: {btn.inner_text() if btn.count() else ''!r}")
                    btn.click()
                    pg.wait_for_timeout(300)
                    row = pg.locator("[data-testid=tab-not-offered-fdir]")
                    text = row.inner_text() if row.count() else ""
                    want = "décrit un satellite" if code == "fr" else "describes"
                    check(want in text, f"[{code}] {name}: FDIR reason reads {text[:110]!r}")
                    pg.screenshot(path=str(out / f"tabs_{code}_{name.replace(' ', '_')}.png"))
                r.scan(pg)
        # open at the spacecraft, and open here anyway (ground station, English)
        go(pg, a.study, els, places["ground station"], "en")
        pg.click("[data-testid=tabs-not-offered]")
        pg.locator("[data-testid=tab-not-offered-fdir] button", has_text="Open it here").click()
        pg.wait_for_timeout(1200)
        check("fdir" in tab_ids(pg) and pg.locator("#act-tab-fdir[aria-selected=true]").count() == 1,
              "ground station: 'Open it here' shows the FDIR tab on this element")
        pg.screenshot(path=str(out / "tabs_open_here_fdir_ground_station.png"))
        go(pg, a.study, els, places["ground station"], "en")
        pg.click("[data-testid=tabs-not-offered]")
        pg.locator("[data-testid=tab-not-offered-aocs] button", has_text="Open it on").click()
        pg.wait_for_timeout(1500)
        crumb = pg.evaluate("() => JSON.parse(localStorage.getItem('scdf.breadcrumb') || '{}')")
        last = (crumb.get("crumbs") or [{}])[-1].get("id")
        check(last == places["spacecraft"]["id"] and pg.locator("#act-tab-aocs[aria-selected=true]").count() == 1,
              "ground station: 'Open it on <spacecraft>' goes to the spacecraft with AOCS modes open")

        # ── 2. Blocks and the proposal form: no mass or power outside the space segment ──
        for code in ("en", "fr"):
            not_here = "sans objet ici" if code == "fr" else "not here"
            for name in ("mission", "ground segment"):
                r.step = f"blocks/{code}/{name}"
                go(pg, a.study, els, places_blocks[name], code)
                pg.click("#act-tab-blocks")
                pg.wait_for_timeout(1500)
                cells = pg.locator("#act-panel .c2o-blocks__val")
                marked = pg.locator("#act-panel .c2o-blocks__val", has_text=not_here)
                check(cells.count() > 0 and marked.count() == cells.count(),
                      f"[{code}] Blocks at {name}: mass and power read {not_here!r} on every block ({marked.count()} of {cells.count()} cells)")
                pg.screenshot(path=str(out / f"blocks_{code}_{name.replace(' ', '_')}.png"))
            go(pg, a.study, els, places["spacecraft"], code)
            pg.click("#act-tab-blocks")
            pg.wait_for_timeout(1500)
            cells = pg.locator("#act-panel .c2o-blocks__val")
            marked = pg.locator("#act-panel .c2o-blocks__val", has_text=not_here)
            check(cells.count() > 0 and marked.count() == 0,
                  f"[{code}] Blocks on the spacecraft: mass and power are editable on every block ({cells.count()} cells, {marked.count()} marked)")
        _, listed = api(pg, "GET", f"/api/studies/{a.study}/elements")
        flags = {e["name"]: e.get("spacecraft_resources") for e in listed if e["element_type"] in ("mission", "segment", "system")}
        check(all(v is not None for v in flags.values()), "element list carries spacecraft_resources (server rule, no mirror needed)")
        check(not any(v for k, v in flags.items() if k.startswith("GS ") or "Ground" in k or "Launch" in k),
              "ground stations and non-space segments carry no spacecraft resources")

        # ── 3. Budget: daily data closure, one mass figure ───────────────────────
        for code in ("en", "fr"):
            r.step = f"budget/{code}"
            go(pg, a.study, els, places["spacecraft"], code)
            pg.click("#act-tab-budget")
            pg.wait_for_timeout(1500)
            limit = pg.locator("[data-testid=budget-mass-limit]").inner_text()
            margin = pg.locator("[data-testid=budget-system-margin]").inner_text()
            check("5.04" in limit and "5.04" in margin, f"[{code}] Budget › Mass quotes one figure: {limit[-70:]!r} / {margin[:120]!r}")
            pg.locator("#act-panel [role=tab]", has_text="Power" if code == "en" else "Puissance").first.click()
            pg.wait_for_timeout(1500)
            peaks = pg.locator("[data-testid=budget-sum-unit-peaks]").count()
            worst = pg.locator("[data-testid=budget-worst-mode]")
            check(peaks == 1 and worst.count() == 1, f"[{code}] Budget › Power: sum of unit peaks and {worst.inner_text() if worst.count() else ''!r}")
            pg.locator("#act-panel [role=tab]", has_text="Data" if code == "en" else "Données").first.click()
            pg.wait_for_timeout(1800)
            box = pg.locator("[data-testid=budget-data-closure]")
            text = box.inner_text() if box.count() else ""
            check(("MB/day" in text or "Mo/jour" in text) and "25.27" in text, f"[{code}] Budget › Data shows the daily closure: {' '.join(text.split())[:150]!r}")
            pg.screenshot(path=str(out / f"budget_data_{code}.png"))
            r.scan(pg)

        # ── 4. stack approval with and without a waiver ──────────────────────────
        r.step = "stack"
        st, body = api(pg, "POST", f"/api/studies/{a.study}/stack/auto-place", {})
        failed = [c["id"] for c in ((body or {}).get("proposal") or {}).get("checks", []) if c["status"] == "fail"]
        check(st == 200 and bool(failed), f"auto-place gives a proposal with failed checks {failed}")
        st, body = api(pg, "POST", f"/api/studies/{a.study}/stack/approve", {})
        check(st == 409 and (body or {}).get("detail", {}).get("error") == "fit_checks_failed", f"approve without a waiver: {st} fit_checks_failed")
        go(pg, a.study, els, places["spacecraft"], "en")
        pg.click("#act-tab-spacecraft")
        pg.wait_for_timeout(2000)
        if pg.locator("[data-testid=stack-approve-with-waiver]").count() == 0:
            for label in ("Stack", "Stack builder", "Layout"):
                t = pg.locator("#act-panel button, #act-panel [role=tab]", has_text=label)
                if t.count():
                    t.first.click()
                    pg.wait_for_timeout(1500)
                    break
        note = pg.locator("[data-testid=stack-fit-failed]")
        check(note.count() == 1, f"stack builder says which checks fail: {note.inner_text()[:120] if note.count() else ''!r}")
        pg.click("[data-testid=stack-approve-with-waiver]")
        submit = pg.locator("[data-testid=stack-waiver-form] button[type=submit]")
        check(submit.is_disabled() or submit.get_attribute("aria-disabled") == "true", "the waiver cannot be sent without a reason")
        why = "Walk check: the face items keep their catalogue envelopes until the supplier drawings arrive."
        pg.fill("#stack-waiver-reason", why)
        pg.screenshot(path=str(out / "stack_waiver_form.png"))
        submit.click()
        pg.wait_for_timeout(2500)
        shown = pg.locator("[data-testid=stack-waiver]")
        check(shown.count() == 1 and why in shown.inner_text(), f"approved with the waiver shown: {shown.inner_text()[:140] if shown.count() else ''!r}")
        pg.screenshot(path=str(out / "stack_waiver_approved.png"))
        _, stack = api(pg, "GET", f"/api/studies/{a.study}/stack")
        w = ((stack or {}).get("approved") or {}).get("waiver") or {}
        check(w.get("reason") == why and w.get("by") == "Walk Testperson" and bool(w.get("at")), f"waiver stored with who and when: {w.get('by')!r}, {w.get('at')!r}")

        # ── 6 (before 5). the project file holds no address ──────────────────────
        r.step = "export"
        text = pg.evaluate("async (s) => { const r = await fetch(`/api/studies/${s}/export`); return await r.text() }", a.study)
        (out / "project_file.json").write_text(text, encoding="utf-8")
        doc = json.loads(text)
        import re as _re
        addr = _re.findall(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+", text)
        other = text.count("@") - len(addr)
        check(ADDRESS not in text and "iap:" not in text,
              f"project file ({len(text) // 1024} kB) searched for '@': {text.count('@')} found, none a sign-in address")
        typed = sorted({m.group(1) for m in _re.finditer(r'"(\w*(?:email|mail)\w*)":"[^"]*@', text)})
        check(all(x.endswith("@example.org") for x in addr),
              f"  of these, {len(addr)} are contact addresses typed into the licensing record (fields {typed}, placeholders "
              f"at example.org) and {other} are stack tile ids of the form <element id>@<face>")
        check("Walk Testperson" in text and doc.get("privacy", {}).get("addresses") == "removed",
              f"the person is in the file by name; privacy = {doc.get('privacy')}")
        _, team = api(pg, "GET", f"/api/studies/{a.study}/team")
        check(ADDRESS in json.dumps(team), "the server itself still knows the signed-in person by address (in-app view)")

        # ── 5. a database that cannot be written ─────────────────────────────────
        if a.db:
            r.step = "db-write-failure"
            go(pg, a.study, els, places["spacecraft"], "en")
            pg.click("#act-tab-blocks")
            pg.wait_for_timeout(1200)
            stop = threading.Event()

            def hold() -> None:
                con = sqlite3.connect(a.db, timeout=5, isolation_level=None)
                con.execute("BEGIN IMMEDIATE")       # the write lock, as another writer would hold it
                stop.wait(70)
                con.execute("ROLLBACK")
                con.close()
            th = threading.Thread(target=hold, daemon=True)
            th.start()
            time.sleep(1.0)
            sub = places["subsystem"]
            _, cur = api(pg, "GET", f"/api/elements/{sub['id']}")
            t0 = time.time()
            st, body = pg.evaluate(
                """async ([id, v, d]) => { const r = await fetch(`/api/elements/${id}`, {method: 'PATCH',
                     headers: {'Content-Type': 'application/json'}, body: JSON.stringify({version: v, description: d})});
                     let j = null; try { j = await r.json() } catch (e) {} return [r.status, j] }""",
                [sub["id"], cur["version"], "walk: a change that cannot be written"])
            waited = time.time() - t0
            d = (body or {}).get("detail") or {}
            check(st == 503 and d.get("error") == "database_write_failed", f"locked database: {st} {d.get('error')} after {waited:.0f} s")
            pg.wait_for_timeout(600)
            toast = pg.locator(".c2o-toast, [role=status], [role=alert]", has_text="Your change was not saved")
            said = toast.first.inner_text() if toast.count() else ""
            check("Your change was not saved" in said and "{" not in said and "503" not in said, f"the page says it in plain words: {said[:150]!r}")
            pg.screenshot(path=str(out / "db_write_failed_toast.png"))
            stop.set()
            th.join(5)
            _, after = api(pg, "GET", f"/api/elements/{sub['id']}")
            check(after.get("description") == cur.get("description") and after["version"] == cur["version"],
                  "the element is unchanged on the server (cache in step with the database)")
            st, _ = api(pg, "PATCH", f"/api/elements/{sub['id']}", {"version": cur["version"], "description": cur.get("description") or ""})
            check(st == 200, f"once the lock is released the same kind of write goes through ({st})")

        # ── 7. the proposal form (needs a study with seats: the walk gives this one seats last) ──
        r.step = "proposal-form"
        api(pg, "POST", f"/api/studies/{a.study}/team/preset", {"team_size": "9"})
        api(pg, "POST", f"/api/studies/{a.study}/team/claim", {"seats": ["systems_engineer"]})
        for code in ("en", "fr"):
            go(pg, a.study, els, places["spacecraft"], code)
            opts: list[str] = []
            try:
                pg.get_by_role("button", name="Postes" if code == "fr" else "Seats", exact=True).first.click(timeout=5000)
                pg.wait_for_timeout(800)
                pg.locator("[role=tab], button", has_text="Propositions" if code == "fr" else "Proposals").first.click(timeout=5000)
                pg.wait_for_timeout(800)
                pg.locator("button", has_text="Rédiger une proposition" if code == "fr" else "Write a proposal").first.click(timeout=5000)
                pg.wait_for_timeout(1000)
                opts = pg.evaluate("() => Array.from(document.querySelectorAll('[data-testid=proposal-element] option')).map(o => (o.textContent || '').trim())")
            except Exception as exc:  # noqa: BLE001 - reported as a failed check below
                print(f"  (proposal form not reached: {str(exc)[:80]})")
            outside = {e["name"] for e in els if e["element_type"] == "mission" or (e.get("segment") or "space") != "space"}
            offered = sorted(outside & set(opts))
            check(len(opts) > 5 and not offered, f"[{code}] proposal form: {len(opts) - 1} blocks offered, none of the mission, ground, launch or user blocks {offered}")
            pg.screenshot(path=str(out / f"proposal_form_{code}.png"))
            pg.keyboard.press("Escape")

        browser.close()
    print(r.report())
    bad = [w for ok, w in results if not ok]
    # the 409 and the 503 above are asked for; any other server error or uncaught page error fails the walk
    stray = [h for h in r.http if " 5" in h[:60] and "db-write-failure" not in h] + r.page_errors + r.raw
    print(f"\n{len(results) - len(bad)}/{len(results)} checks passed; {len(stray)} stray error(s)")
    for s in stray:
        print("  stray:", s[:200])
    return 1 if bad or stray else 0


if __name__ == "__main__":
    sys.exit(main())
