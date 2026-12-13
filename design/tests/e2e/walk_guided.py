#!/usr/bin/env python3
"""Guided use (WP7, winter 2027): walk the tool as a student and take the screenshots.

    weeks 1 and 2 as a Customer (need, alternatives, create the mission; needs; record; close a task)
    week 2 as Mission analysis (inputs confirmed, the orbit trade on a chosen subset)
    weeks 3 and 4 as Power (task list, analysis with purpose/inputs/outputs, gate, second option, coverage)

Needs a running SpaceCDF (server and front end) and Playwright with Chromium:

    cd design && uvicorn spacecdf_server.app:app --port 8000 &        # an empty data folder is best
    cd design/frontend && npm run dev &
    python3 design/tests/e2e/walk_guided.py --base http://localhost:5173 --out docs/plan_2027-01/spacecdf_guided

Every step asserts what the student should see; the script stops at the first step that fails.
Screenshots: <out>/<nn>_<step>_<lang>_<width>.png (EN and FR, 1366 and 1024 wide, light; two in dark).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from playwright.sync_api import Page, expect, sync_playwright

NEED = "Fire officers need the night's detections before the 07:00 briefing"


class Walk:
    def __init__(self, page: Page, out: Path, base: str):
        self.pg, self.out, self.base, self.n = page, out, base, 0
        self.errors: list[str] = []
        page.on("pageerror", lambda e: self.errors.append(str(e)[:300]))

    def shot(self, name: str, *, langs=("en", "fr"), widths=(1366, 1024), theme: str | None = None) -> None:
        """The same state in both languages and both widths."""
        self.n += 1
        pg = self.pg
        for lang in langs:
            self.lang(lang)
            for w in widths:
                pg.set_viewport_size({"width": w, "height": 768})
                pg.wait_for_timeout(350)
                suffix = f"_{theme}" if theme else ""
                pg.screenshot(path=str(self.out / f"{self.n:02d}_{name}_{lang}_{w}{suffix}.png"))
        pg.set_viewport_size({"width": 1366, "height": 768})
        self.lang("en")

    def lang(self, lang: str) -> None:
        btn = self.pg.locator(".c2o-lang__item", has_text=lang.upper()).first
        if btn.count():
            btn.dispatch_event("click")          # also when a dialog is open over the app bar
            self.pg.wait_for_timeout(250)

    def fetch(self, method: str, path: str, body=None):
        return self.pg.evaluate(
            """async ([m, p, b]) => { let r; for (let i = 0; ; i++) { try { r = await fetch(p, {method: m, headers: b ? {'Content-Type': 'application/json'} : undefined,
                 body: b ? JSON.stringify(b) : undefined}); break } catch (e) { if (i >= 2) throw e; await new Promise(x => setTimeout(x, 1500)) } } let d = null; try { d = await r.json() } catch (e) {} return [r.status, d] }""",
            [method, path, body])

    def role(self, label: str) -> None:
        self.pg.select_option("[data-testid=active-seat]", label=label)
        self.pg.wait_for_timeout(1800)

    def claim(self, name: str) -> None:
        """Take a role in the Roles drawer."""
        pg = self.pg
        pg.get_by_role("button", name="Seats", exact=True).or_(pg.get_by_role("button", name="Roles", exact=True)).first.click()
        pg.wait_for_timeout(500)
        pg.evaluate("""n => { const h = [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim() === n)[0];
            let c = h; while (c && !c.querySelector('button')) c = c.parentElement; c.querySelector('button').click() }""", name)
        pg.wait_for_timeout(900)
        pg.locator("button[aria-label=Close]").first.click()
        pg.wait_for_timeout(300)

    def week(self, n: int) -> None:
        self.pg.select_option("[data-testid=guide-week]", str(n))
        self.pg.wait_for_timeout(700)

    def pick(self, title: str) -> None:
        self.pg.locator(".c2o-outline__row", has_text=title).first.click()
        self.pg.wait_for_timeout(500)

    def current(self) -> str:
        return self.pg.locator("[data-testid=guide-current]").get_attribute("data-task") or ""


def run(base: str, out: Path) -> int:
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={"width": 1366, "height": 768})
        pg = ctx.new_page()
        pg.set_default_timeout(8000)
        w = Walk(pg, out, base)

        # ── week 1: need, alternatives, create the mission ───────────────────
        pg.goto(base)
        pg.fill("input.c2o-input", "Ana Testperson")
        pg.click("button[type=submit]")
        pg.get_by_role("button", name="Create New Mission").click()
        pg.fill("input >> nth=0", "Guided walk")
        pg.fill("textarea >> nth=0", "Fire agencies in the north learn of new fires hours late; nothing affordable observes above 48N every day.")
        pg.fill("textarea >> nth=1", "Fire season May to October; duty officers read the detections each morning.")
        pg.click("text=Next →")
        pg.fill('[aria-label="Stakeholder 1: name / organisation"]', "Fire agency")
        pg.fill('[aria-label="Stakeholder 1: key need"]', "Detections each morning")
        pg.fill('[aria-label="Objective 1"]', "Detect fires larger than 1 ha above 48N")
        pg.fill('[aria-label="Objective 1: how to measure"]', "90 % of fires of 1 ha or more detected within 6 h")
        pg.click("text=+ Add objective")
        pg.fill('[aria-label="Objective 2"]', "Map the ice edge each week")
        pg.fill('[aria-label="Objective 2: how to measure"]', "edge position within 500 m")
        # the logbook is there from the first screen: strip or panel, with the step's decisions on "Now"
        if pg.locator("[data-testid=logbook-strip]").count():
            pg.click("[data-testid=logbook-strip]")
        expect(pg.locator("[data-testid=logbook-now]")).to_be_visible()
        expect(pg.locator("[data-testid=logbook-now]")).to_contain_text("stakeholders")
        w.shot("week1_wizard_stakeholders_logbook_now")
        pg.click("text=Next →")
        pg.locator("button.c2o-choice-card", has_text="New dedicated CubeSat").first.click()
        pg.locator("textarea").first.fill("Existing sensors pass too rarely in the afternoon; a dedicated spacecraft gives control of the overpass time.")
        pg.click("text=Next →")
        pg.locator("button", has_text="Single Spacecraft").first.click()
        w.shot("week1_create_mission", widths=(1366,))
        pg.get_by_role("button", name="Create Mission & Start Design").click()
        pg.wait_for_selector("[data-testid=guide-rail]", timeout=20000)
        pg.wait_for_timeout(1500)
        if pg.locator("button[aria-label=Close]").count():
            pg.locator("button[aria-label=Close]").first.click()
        sid = pg.evaluate("localStorage.getItem('scdf.study')")
        assert sid, "no study id"

        # ── week 2 as Customer ───────────────────────────────────────────────
        expect(pg.locator("[data-testid=guide-rail]")).to_contain_text("Take a role")
        w.shot("week2_no_role_yet", widths=(1366,), langs=("en",))
        w.claim("Customer")
        w.week(2)
        assert w.current() == "w2.needs", w.current()
        rail = pg.locator("[data-testid=guide-rail]")
        expect(rail).to_contain_text("Write the needs of your stakeholder group")
        expect(rail).to_contain_text("Done when")
        # only the tabs of the task are shown
        tabs = pg.locator("#act-panel").locator("xpath=..").locator("[role=tab]").all_inner_texts()
        assert [t.strip().split("\n")[0] for t in tabs] == ["Requirements", "Traceability"], tabs
        # Run Analysis waits for inputs
        expect(pg.locator("[data-testid=run-analysis]")).to_have_attribute("aria-disabled", "true")
        w.shot("week2_customer_first_task")
        pg.click("[data-testid=guide-open]")
        pg.wait_for_timeout(700)
        # help: keyboard
        pg.keyboard.press("Alt+h")
        pg.wait_for_timeout(400)
        expect(rail).to_contain_text("What to weigh")
        expect(rail).to_contain_text("Northern Fire and Ice")
        w.shot("week2_customer_help_open")
        pg.keyboard.press("Alt+h")
        # a need, as the Customer (stakeholder level)
        st, _ = w.fetch("POST", "/api/requirements/", {"study_id": sid, "level": "stakeholder", "code": "SN-01", "text": NEED,
                                                      "rationale": "9 mornings out of 10 in the fire season", "source_ref": "Fire agency"})
        assert st in (200, 201), st
        pg.reload()
        pg.wait_for_selector("[data-testid=guide-current]")
        pg.wait_for_timeout(1500)
        assert w.current() == "w2.needs.review", w.current()            # the needs exist: the next task opened
        # quick capture in the always-open logbook
        if pg.locator("[data-testid=logbook-strip]").count():
            pg.click("[data-testid=logbook-strip]")
        pg.fill("[data-testid=now-what]", "Morning detections are a must-have need")
        pg.fill("[data-testid=now-alts]", "Detections within 2 h at any time of day")
        pg.fill("[data-testid=now-why]", "The agency plans crews at the 07:00 briefing; a faster product in the afternoon changes no decision of theirs.")
        pg.keyboard.press("Control+Enter")
        expect(pg.locator("[data-testid=logbook-now]")).to_contain_text("Morning detections are a must-have need")
        w.shot("week2_logbook_quick_decision")
        # closing a task with no decision recorded asks for one
        pg.click("[data-testid=guide-close]")
        expect(rail).to_contain_text("You have no decision recorded")
        w.shot("week2_close_task_asks_for_decision", widths=(1366,))
        rail.locator("textarea").fill("The ranking was agreed in class; the decision record is written by the team leader.")
        rail.get_by_role("button", name="Close the task").click()
        pg.wait_for_timeout(800)
        assert w.current() == "w2.requirements", w.current()

        # ── week 2 as Team leader, then Mission analysis ─────────────────────
        w.claim("Team leader")
        w.claim("Mission analysis & ops")
        w.role("Team leader")                       # lands on the gate checklist (V&V); go to the mission level
        pg.locator(".c2o-appbar__levels [role=tab]").first.click()
        pg.check("[data-testid=show-everything]")
        pg.click("#act-tab-analyses")
        pg.locator(".c2o-an__name", has_text="Design loop").click()
        brief = pg.locator("[data-testid=brief-design_loop]")
        expect(brief).to_contain_text("What it is for")
        expect(brief).to_contain_text("What it reads")
        expect(brief).to_contain_text("nobody has confirmed it")
        expect(pg.locator("[data-testid=run-design_loop]")).to_contain_text("Inputs needed")
        w.shot("analyses_purpose_inputs_outputs_gate_closed")
        pg.click("[data-testid='confirm-mission.lifetime']")
        pg.wait_for_timeout(500)
        expect(brief.locator("[data-input='mission.lifetime']")).to_have_attribute("data-state", "defined")
        # the payload performance: take the offered default, which is logged
        pg.locator(".c2o-an__name", has_text="Physics").click()
        pg.click("[data-testid='default-payload.performance']")
        expect(pg.get_by_role("dialog").or_(pg.get_by_role("alertdialog"))).to_contain_text("default accepted")
        w.shot("analyses_accept_default_is_logged", widths=(1366,))
        pg.get_by_role("button", name="Accept and log").click()
        pg.wait_for_timeout(1200)
        st, lb = w.fetch("GET", "/api/logbook")
        assert any("Default accepted" in e["text"] for e in lb["entries"]), "the accepted default is not in the logbook"
        st, asm = w.fetch("GET", f"/api/studies/{sid}/assumptions")
        assert any(a["source"] == "default accepted" for a in asm["items"]), "the accepted default is not in the assumption register"
        st, tl = w.fetch("GET", f"/api/studies/{sid}/team/decisions?scope=me")
        assert "Default accepted" in str(tl), "the accepted default is not in the team decision log"
        pg.uncheck("[data-testid=show-everything]")

        w.role("Mission analysis & ops")
        w.pick("Trade the operational orbit")
        assert w.current() == "w2.orbit", w.current()
        pg.click("[data-testid=guide-open]")
        pg.wait_for_timeout(800)
        pg.get_by_role("button", name="Evaluate Orbit Options").click()
        pg.wait_for_selector("[data-testid=pick-k0]", timeout=15000)
        expect(pg.locator("[data-testid=make-trade-orbit]")).to_have_attribute("aria-disabled", "true")      # nothing is ticked for the team
        for k in ("k0", "k3", "k6"):
            pg.check(f"[data-testid=pick-{k}]")
        expect(pg.locator("[data-testid=trade-pick-orbit]")).to_contain_text("3 chosen to compare")
        pg.locator("[data-testid=trade-pick-orbit]").scroll_into_view_if_needed()
        w.shot("orbit_trade_subset_chosen")
        pg.click("[data-testid=make-trade-orbit]")
        pg.wait_for_timeout(1500)
        st, trades = w.fetch("GET", f"/api/studies/{sid}/trades")
        orbit = [t for t in trades["items"] if "orbit tool" in t["state"].get("note", "")][-1]
        assert orbit["state"]["options"] == ["A", "B", "C"], orbit["state"]["options"]
        # the decision record shows the trade's own three options
        pg.locator("[data-testid=trade-pick-orbit]").scroll_into_view_if_needed()
        pg.click("[data-testid=record-orbit]")
        pg.wait_for_timeout(1200)
        lbtext = pg.locator("#c2o-logbook").inner_text()
        assert lbtext.count("A · ") == 1 and "C · " in lbtext and "D · " not in lbtext, "the decision does not show the trade's three options"
        w.shot("orbit_decision_same_three_options")
        pg.locator("#c2o-logbook").get_by_role("button", name="Cancel").click()
        pg.locator("#c2o-logbook [role=tab]", has_text="Now").or_(pg.locator("#c2o-logbook [role=tab]", has_text="Maintenant")).first.click()

        # ── weeks 3 and 4 as Power ───────────────────────────────────────────
        w.claim("Power")
        w.role("Team leader")
        w.week(3)
        # Mission analysis confirms the orbit; the modes default is accepted (owner roles)
        w.role("Mission analysis & ops")
        pg.check("[data-testid=show-everything]")
        pg.click("#act-tab-analyses")
        pg.locator(".c2o-an__name", has_text="Mission simulation").click()
        pg.click("[data-testid=confirm-orbit]")
        pg.click("[data-testid=default-modes]")
        pg.get_by_role("button", name="Accept and log").click()
        pg.wait_for_timeout(1000)
        pg.uncheck("[data-testid=show-everything]")
        w.role("Power")
        assert w.current() == "w3.read:power_engineer", w.current()
        expect(rail).to_contain_text("power subsystem")
        w.shot("week3_power_first_task")
        w.pick("Size it, then compare a second option")
        pg.click("[data-testid=guide-open]")
        pg.wait_for_timeout(1200)
        sim = pg.locator("[data-testid=brief-mission_simulation]")
        expect(sim).to_be_visible()
        expect(pg.locator("[data-testid=run-mission_simulation]")).to_contain_text("Inputs needed")        # Power has not confirmed its numbers
        w.shot("week3_power_analysis_waits_for_power_numbers")
        # the block starts with no mass and no power: Power enters its own estimate, then confirms it
        expect(sim.locator("[data-input='budget.power']")).to_have_attribute("data-state", "missing")
        st, els0 = w.fetch("GET", f"/api/studies/{sid}/elements")
        eps0 = next(e for e in els0 if e.get("subsystem_domain") in ("power", "eps") and e["element_type"] == "subsystem")
        assert eps0["mass_kg"] is None and eps0["power_avg_w"] is None, "the starting tree carries numbers"
        st, _ = w.fetch("PATCH", f"/api/elements/{eps0['id']}", {"mass_kg": 0.75, "power_avg_w": 0.6, "version": eps0["version"]})
        assert st == 200, (st, _)
        pg.wait_for_timeout(1500)
        pg.click("[data-testid='confirm-budget.power']")
        pg.wait_for_timeout(700)
        expect(pg.locator("[data-testid=run-mission_simulation]")).to_have_text("Run")
        pg.click("[data-testid=run-mission_simulation]")
        pg.wait_for_timeout(4000)
        expect(pg.locator("#act-panel")).to_contain_text("min SoC")
        w.shot("week3_power_analysis_ran_on_defined_inputs")
        pg.click("[data-testid=second-option-mission_simulation]")
        dlg = pg.get_by_role("dialog").or_(pg.get_by_role("alertdialog"))
        dlg.locator("input").fill("Larger battery")
        dlg.get_by_role("button", name="OK").click()
        pg.wait_for_timeout(1500)
        expect(sim).to_contain_text("Larger battery")
        expect(pg.locator("[data-testid=to-trade-mission_simulation]")).to_be_visible()
        w.shot("week3_power_second_option")
        # iteration: the orbit changes after the sizing; the task asks to be checked again
        w.role("Mission analysis & ops")            # the owner of the orbit changes it
        st, _ = w.fetch("PATCH", f"/api/studies/{sid}/mission", {"orbit": {"orbit_type": "sso", "altitude_km": 590, "auto_inclination": True}})
        assert st == 200, (st, _)
        w.role("Power")
        pg.reload()
        pg.wait_for_selector("[data-testid=guide-current]")
        pg.wait_for_timeout(2000)
        cur = pg.locator("[data-testid=guide-current]")
        expect(cur).to_contain_text("check again")
        expect(cur).to_contain_text("Operational orbit")
        w.shot("iteration_orbit_changed_check_again")

        # week 4: coverage of every element
        st, els = w.fetch("GET", f"/api/studies/{sid}/elements")
        eps = next(e for e in els if e.get("subsystem_domain") in ("power", "eps") and e["element_type"] == "subsystem")
        for name, mass, power in (("Battery pack", 0.26, 0.1), ("Solar array wings", 0.45, None)):
            st, _ = w.fetch("POST", f"/api/elements/?study_id={sid}", {"study_id": sid, "parent_id": eps["id"], "name": name, "element_type": "equipment",
                                                      "segment": "space", "subsystem_domain": "power", "mass_kg": mass, "power_avg_w": power})
            assert st in (200, 201), (st, _)
        w.role("Team leader")
        w.week(4)
        w.role("Power")
        w.pick("Look at every part of your subsystem")
        cov = pg.locator("[data-testid=coverage]")
        expect(cov).to_contain_text("Battery pack")
        cov.locator("select").nth(0).select_option("sized")
        cov.locator("select").nth(1).select_option("open")
        cov.locator("input[type=date]").fill("2027-02-08")
        cov.get_by_role("button", name="Save").click()
        pg.wait_for_timeout(800)
        st, g = w.fetch("GET", f"/api/guide/{sid}")
        assert sorted(v["state"] for v in g["parts"].values()) == ["open", "sized"], g["parts"]
        expect(pg.locator("[data-testid=guide-current]")).to_contain_text("2/2")
        cov.scroll_into_view_if_needed()
        w.shot("week4_coverage_sized_decided_open")

        # week 5: what is unsettled between subsystems, in one list
        w.role("Team leader")
        w.week(5)
        w.pick("Bring the conflicts between subsystems to the table")
        board = pg.locator("[data-testid=conflict-board]")
        expect(board).to_contain_text("Changed after it was confirmed")
        board.scroll_into_view_if_needed()
        w.shot("week5_conflict_board")

        # dark theme, and the two side panels as strips
        pg.locator(".c2o-theme-toggle").click()
        pg.wait_for_timeout(300)
        w.shot("dark_theme", theme="dark", widths=(1366,))
        pg.locator(".c2o-theme-toggle").click()
        pg.click("[data-testid=logbook-collapse]")
        pg.get_by_role("button", name="Collapse the task list to a strip").click()
        expect(pg.locator("[data-testid=logbook-strip]")).to_be_visible()
        w.shot("both_panels_as_strips", widths=(1024,), langs=("en",))

        print(f"walk finished: {w.n} states, study {sid}; page errors: {len(w.errors)}")
        for e in w.errors[:5]:
            print("  page error:", e)
        browser.close()
        return 1 if w.errors else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", default="http://localhost:5173")
    ap.add_argument("--out", default="docs/plan_2027-01/spacecdf_guided")
    a = ap.parse_args()
    sys.exit(run(a.base, Path(a.out)))
