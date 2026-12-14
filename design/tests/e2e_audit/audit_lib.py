"""Shared helpers for the browser audit of SpaceCDF (December 2026).

A ``Recorder`` attached to a page collects what a student would trip on: console errors and
warnings, uncaught errors, failed requests, 4xx/5xx answers, and raw JSON or a stack trace in
the visible text. The walk scripts in this folder use it; each prints what it found.

Run against a local server, for example (from design/):

    PYTHONPATH=packages/spacecdf-server/src:... uvicorn spacecdf_server.app:app --port 8102
    python3 tests/e2e_audit/walk_panels.py --base http://127.0.0.1:8102
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from playwright.sync_api import Page

RAW = re.compile(r'\{"(error|detail|code|current_state|your_version)"|Traceback \(most recent|\[object Object\]|undefined|NaN')


@dataclass
class Recorder:
    label: str
    console: list[str] = field(default_factory=list)
    page_errors: list[str] = field(default_factory=list)
    failed: list[str] = field(default_factory=list)
    http: list[str] = field(default_factory=list)
    raw: list[str] = field(default_factory=list)
    step: str = "start"

    def attach(self, pg: Page) -> "Recorder":
        pg.on("console", lambda m: self.console.append(f"[{self.step}] {m.type}: {m.text[:240]}")
              if m.type in ("error", "warning") else None)
        pg.on("pageerror", lambda e: self.page_errors.append(f"[{self.step}] {str(e)[:300]}"))
        pg.on("requestfailed", lambda r: self.failed.append(f"[{self.step}] {r.method} {r.url} {r.failure}")
              if "/api/" in r.url else None)

        def on_resp(r):
            if r.status >= 400 and "/api/" in r.url:
                try:
                    body = r.text()[:200]
                except Exception:  # noqa: BLE001 - body gone
                    body = ""
                self.http.append(f"[{self.step}] {r.status} {r.request.method} {r.url.split('/api/', 1)[-1]} {body}")
        pg.on("response", on_resp)
        return self

    def scan(self, pg: Page, where: str = "") -> None:
        """Look for raw JSON, stack traces, NaN or 'undefined' in the visible text."""
        try:
            txt = pg.inner_text("body")
        except Exception:  # noqa: BLE001 - navigation in progress
            return
        for m in RAW.finditer(txt):
            a = max(0, m.start() - 80)
            self.raw.append(f"[{where or self.step}] ...{txt[a:m.end() + 80]!r}")

    def report(self) -> str:
        out = [f"== {self.label}"]
        for name in ("page_errors", "console", "failed", "http", "raw"):
            xs = getattr(self, name)
            if xs:
                out.append(f"-- {name} ({len(xs)})")
                seen = set()
                for x in xs:
                    if x in seen:
                        continue
                    seen.add(x)
                    out.append("   " + x)
        return "\n".join(out)


def api(pg: Page, method: str, path: str, body=None):
    """Call the API from inside the page (same headers as the app: seat and name)."""
    return pg.evaluate(
        """async ([m, p, b]) => { const r = await fetch(p, {method: m, headers: b ? {'Content-Type': 'application/json'} : undefined,
             body: b ? JSON.stringify(b) : undefined}); let d = null; try { d = await r.json() } catch (e) {} return [r.status, d] }""",
        [method, path, body])


def join(pg: Page, base: str, name: str) -> None:
    pg.goto(base)
    pg.fill("input.c2o-input", name)
    pg.click("button[type=submit]")
    pg.wait_for_timeout(800)


def lang(pg: Page, code: str) -> None:
    btn = pg.locator(".c2o-lang__item", has_text=code.upper()).first
    if btn.count():
        btn.dispatch_event("click")
        pg.wait_for_timeout(300)
