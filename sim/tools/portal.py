#!/usr/bin/env python3
"""portal.py: the C2O welcome page (port 8090).

https://app.c2o.live shows this page (since 2026-12-06; the apex c2o.live is the
public site, deploy/public_site, open without sign-in). C2O is "from Concept to
Orbit": the page follows a mission through its lifecycle (Design ->
Detailed design -> Build -> Test -> Launch -> Operate -> Review) and lists
each stage's tools as cards with a one-line purpose, an icon and a live
status checked on the server: SpaceCDF, the engineering tools of the tools
host (``https://tools.<domain>/<tool>``, shown "coming soon" while that host
or that tool is not up), the operations screens, then the course videos,
the drafts for review and the instructor screens. Above them: a mission
strip (simulator link, spacecraft mode, next pass) for instructors and the
signed-in account. It is a launcher, not a console: it reads, never commands.
The stage and tool lists live in portal_catalog.py, the icons and the hero
picture in portal_icons.py; docs/plan_2026-12/portal_redesign/ has the design
notes and screenshots.

Addresses
  * cloud (``SMO_PORTAL_DOMAIN=c2o.live``): ``https://<name>.c2o.live``;
  * local (no domain): ``http://<the host this page was opened on>:<port>``,
    the ports of ``sim/start.sh`` (MCS 9090, planner 9091, instructor 8080,
    tools 8092-8097, SpaceCDF 8000 or the 5173 dev server, engineering
    tools host 8100).

Status probes (server side, short timeouts, cached ``CACHE_S``; the page
renders at once and polls ``/api/status``). Where a probe goes:
  * ground services: ``127.0.0.1:<port>`` (in Docker the portal shares the
    GSG's network namespace, like the MCS; ``SMO_PORTAL_GROUND_HOST`` when
    start.sh binds the suite to one address);
  * instructor tools: ``SMO_PORTAL_SIM_HOST`` (default ``10.20.0.11``, the
    cloud simulator VM, when a domain is set; else ``127.0.0.1``);
  * per-service override: ``SMO_PORTAL_PROBE="design=spacecdf:8000,..."``;
  * local port override: ``SMO_PORTAL_PORTS="sim=18080,..."`` (start.sh
    passes the instructor console's real port).

Mission strip: the link from the GSG ``/link-status`` (or "simulator on this
machine" when the instructor port is the simulator itself); spacecraft mode
from the MCS ``/api/state`` (TM ``obdh.mode`` 0x0300 only, never the
simulator's truth); next pass from the MCS contact schedule. Signed-in
account: the IAP header ``X-Goog-Authenticated-User-Email``.

Usage::

    python tools/portal.py                       # port 8090, local links
    SMO_PORTAL_DOMAIN=c2o.live python tools/portal.py --host 0.0.0.0
"""
from __future__ import annotations

import argparse
import asyncio
import html
import json
import logging
import math
import os
import sys
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

REPO = Path(__file__).resolve().parents[1]
if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
_COMMON_SRC = REPO / "packages" / "smo-common" / "src"
if _COMMON_SRC.is_dir() and str(_COMMON_SRC) not in sys.path:
    sys.path.insert(0, str(_COMMON_SRC))

try:
    import aiohttp
    from aiohttp import web
except ImportError:
    print("ERROR: aiohttp required. Install: pip install aiohttp")
    raise SystemExit(1)

#: A connect timeout means "not there"; a read timeout means "busy starting".
_CONNECT_TIMEOUT = getattr(aiohttp, "ConnectionTimeoutError", ())

DEFAULT_PORT = 8090
#: Probe results are shared by every viewer for this long (seconds).
CACHE_S = 5.0
#: Per-probe timeouts (seconds): a dead host must not hold the page's poll.
CONNECT_TIMEOUT_S = 1.0
TOTAL_TIMEOUT_S = 2.0
DEFAULT_SIM_HOST_CLOUD = "10.20.0.11"
IAP_USER_HEADER = "X-Goog-Authenticated-User-Email"
#: Who to ask for access (the owner's decision of 2026-12-06); SMO_CONTACT_EMAIL overrides it.
CONTACT_EMAIL = os.environ.get("SMO_CONTACT_EMAIL", "").strip() or "franz.newland@gmail.com"
#: TM obdh.mode (0x0300) enumeration; same table as ui/state.js SC_MODES.
SC_MODES = ["NOMINAL", "SAFE", "EMERGENCY", "SCIENCE"]
#: MCS ages are SIM seconds; older than this the mode is shown as stale.
MODE_STALE_S = 60.0


def T(s: str) -> str:
    """Marks an English UI string for the tools catalog (the page translates
    it in the browser through data-i18n; the server always writes English)."""
    return s


#: The contact line wherever an account meets something it has no role for.
CONTACT_TEXT = T("To use the tools, the design tool or the simulator, contact Franz Newland at")


def contact_line() -> str:
    e = html.escape
    return (f'<p class="pt-contact"><span {_DYN_I18N_ATTR}>{e(CONTACT_TEXT)}</span> '
            f'<a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a>.</p>')


_DYN_I18N_ATTR = "data-i18n"


# ── The screens ───────────────────────────────────────────────────────

from portal_catalog import (
    ENG_TOOL_KEYS,
    SERVICE_ICONS,
    STAGE_CONTEXT,
    STAGES,
    tools_for,
)


@dataclass(frozen=True)
class Service:
    key: str            # also the cloud host label: <key>.<domain>
    section: str        # a lifecycle stage (portal_catalog.STAGES) or "instructor"
    name: str
    purpose: str
    ports: tuple[int, ...]   # local ports, first is preferred
    where: str = "ground"    # ground | sim (instructor tools on the sim VM)
    instructors_only: bool = False


SERVICES: tuple[Service, ...] = (
    Service("ops", "operate", T("Mission control"),
            T("Watch EOSAT-1 telemetry and send telecommands during a pass."), (9090,)),
    Service("plan", "operate", T("Mission planner"),
            T("Plan passes, imaging and downlinks, and build the command schedule."), (9091,)),
    Service("design", "design", T("SpaceCDF"),
            T("Design a CubeSat mission as a team: requirements, budgets and trades."),
            (8000, 5173)),
    #: The engineering tools host (tools/, built separately): one probe for
    #: all of ENG_TOOLS, each at https://tools.<domain>/<tool>.
    Service("tools", "detailed", T("Engineering tools"),
            T("The home of the detailed design, build, test and review tools."), (8100,)),
    Service("radio", "operate", T("Radio view"),
            T("Follow the RF link: carrier, bit and frame lock, error rates."), (8094,)),
    Service("tm", "operate", T("Delayed telemetry"),
            T("Decode and plot the housekeeping dumped during a pass."), (8092,)),
    Service("orbit", "operate", T("Orbit tools"),
            T("Turn a TLE or state vector into the orbit-update telecommands."), (8093,)),
    Service("wall", "operate", T("Wall display"),
            T("The planner's wall screen, read-only and open without sign-in, for room screens and VR headsets."),
            (8099,)),
    Service("docs", "operate", T("Documentation"),
            T("Mission manual, procedures and command reference."), (8095,)),
    Service("sim", "instructor", T("Instructor console"),
            T("Run the simulator: scenarios, failures, time and speed."), (8080,),
            instructors_only=True),
    Service("scenarios", "instructor", T("Scenario generator"),
            T("Write a new training scenario from failures and timings."), (8096,),
            where="sim", instructors_only=True),
    Service("adcs", "instructor", T("ADCS failure viewer"),
            T("Explore attitude-failure cases before running them in class."), (8097,),
            where="sim", instructors_only=True),
)

#: (key, title, subtitle) of every block on the page, in page order: the
#: seven lifecycle stages, then learning material, then the instructor screens.
SECTIONS: tuple[tuple[str, str, str], ...] = tuple(
    (s.key, s.title, s.sub) for s in STAGES) + (
    ("learn", T("Learn"), T("Videos and books that go with the tools")),
    ("instructor", T("Instructor screens"), T("Instructors only")),
)


# ── Configuration ─────────────────────────────────────────────────────

def _pairs(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for item in (text or "").split(","):
        k, sep, v = item.strip().partition("=")
        if sep and k.strip() and v.strip():
            out[k.strip()] = v.strip()
    return out


@dataclass
class Config:
    domain: str = ""                     # "" = local links
    sim_host: str = "127.0.0.1"          # where the instructor tools run
    ground_host: str = "127.0.0.1"       # where the ground services run
    ports: dict[str, tuple[int, ...]] = field(default_factory=dict)
    probe: dict[str, str] = field(default_factory=dict)   # key -> host:port

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> Config:
        env = dict(os.environ if env is None else env)
        domain = env.get("SMO_PORTAL_DOMAIN", "").strip().strip(".").lower()
        if domain.startswith("@"):        # an unrendered template value
            domain = ""
        sim_host = env.get("SMO_PORTAL_SIM_HOST", "").strip() or (
            DEFAULT_SIM_HOST_CLOUD if domain else "127.0.0.1")
        ports: dict[str, tuple[int, ...]] = {}
        for k, v in _pairs(env.get("SMO_PORTAL_PORTS", "")).items():
            try:
                ports[k] = tuple(int(p) for p in v.split("/") if p)
            except ValueError:
                logger.warning("SMO_PORTAL_PORTS: ignoring %s=%s", k, v)
        ground_host = env.get("SMO_PORTAL_GROUND_HOST", "").strip() or "127.0.0.1"
        return cls(domain=domain, sim_host=sim_host, ground_host=ground_host, ports=ports,
                   probe=_pairs(env.get("SMO_PORTAL_PROBE", "")))

    def local_ports(self, svc: Service) -> tuple[int, ...]:
        return self.ports.get(svc.key) or svc.ports

    def targets(self, svc: Service) -> list[tuple[str, int]]:
        """host:port pairs to probe, in order of preference."""
        if svc.key in self.probe:
            host, _, port = self.probe[svc.key].rpartition(":")
            try:
                return [(host or "127.0.0.1", int(port))]
            except ValueError:
                pass
        host = self.sim_host if svc.where == "sim" else self.ground_host
        return [(host, p) for p in self.local_ports(svc)]

    def link(self, svc: Service, request_host: str | None, port: int | None = None) -> str:
        if self.domain:
            return f"https://{svc.key}.{self.domain}/"
        host = request_host or "localhost"
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"                     # IPv6 literal
        return f"http://{host}:{port or self.local_ports(svc)[0]}/"

    def tool_link(self, tool: str, request_host: str | None, port: int | None = None) -> str:
        """An engineering tool on the tools host: ``https://tools.<domain>/<tool>``,
        locally ``http://<host>:8100/<tool>``."""
        hub = next(s for s in SERVICES if s.key == "tools")
        return self.link(hub, request_host, port).rstrip("/") + "/" + tool


def display_address(url: str) -> str:
    """``https://ops.c2o.live/`` -> ``ops.c2o.live``."""
    return url.split("://", 1)[-1].rstrip("/")


def iap_user(headers) -> str | None:
    """The IAP-asserted account, without the ``accounts.google.com:`` prefix.
    Only the load balancer sets this header; locally it is absent."""
    raw = (headers.get(IAP_USER_HEADER) or "").strip()
    if not raw:
        return None
    user = raw.split(":", 1)[1] if ":" in raw else raw
    return user[:254] or None


# ── Probes ────────────────────────────────────────────────────────────

class Prober:
    """All probes for one status snapshot, shared by every viewer for CACHE_S."""

    def __init__(self, cfg: Config):
        self.cfg = cfg
        self._cache: tuple[float, dict] | None = None
        self._lock = asyncio.Lock()
        self._session: aiohttp.ClientSession | None = None

    def cached(self) -> dict | None:
        if self._cache and time.monotonic() - self._cache[0] < CACHE_S:
            return self._cache[1]
        return None

    async def snapshot(self) -> dict:
        hit = self.cached()
        if hit is not None:
            return hit
        async with self._lock:
            hit = self.cached()
            if hit is not None:
                return hit
            snap = await self._collect()
            self._cache = (time.monotonic(), snap)
            return snap

    async def close(self) -> None:
        if self._session is not None:
            await self._session.close()
            self._session = None

    def _sess(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=TOTAL_TIMEOUT_S,
                                              sock_connect=CONNECT_TIMEOUT_S),
                headers={"User-Agent": "c2o-portal"})
        return self._session

    async def http(self, host: str, port: int, path: str) -> tuple[str, int | None, object]:
        """-> ("up"|"starting"|"down", status, parsed JSON or None)."""
        url = f"http://{host}:{port}{path}"
        try:
            async with self._sess().get(url, allow_redirects=False) as r:
                body = None
                if "json" in (r.headers.get("Content-Type") or ""):
                    try:
                        body = await r.json(content_type=None)
                    except (ValueError, aiohttp.ClientError):
                        body = None
                return ("starting" if r.status >= 500 else "up"), r.status, body
        except _CONNECT_TIMEOUT:
            return "down", None, None        # nothing answers at that address
        except TimeoutError:
            return "starting", None, None    # connected, but no answer yet
        except (aiohttp.ClientError, OSError):
            return "down", None, None

    async def _service(self, svc: Service) -> dict:
        best = None
        for host, port in self.cfg.targets(svc):
            state, _, _ = await self.http(host, port, "/")
            if state == "up":
                return {"state": "up", "port": port}
            if best is None or (state == "starting" and best["state"] == "down"):
                best = {"state": state, "port": port}
        return best or {"state": "down", "port": None}

    async def _collect(self) -> dict:
        svc_results = await asyncio.gather(*(self._service(s) for s in SERVICES))
        services = {s.key: r for s, r in zip(SERVICES, svc_results)}
        if services["tools"]["state"] == "up":
            avail = await self._tools_index()
            if avail is not None:
                services["tools"] = {**services["tools"], "available": avail}
        link, mode, nxt = await asyncio.gather(self._link(), self._mode(), self._pass())
        # The instructor console goes through the GSG: with no simulator on
        # the link it cannot open, whatever its port says.
        if link.get("state") == "DOWN" and services["sim"]["state"] != "down":
            services["sim"] = {**services["sim"], "state": "starting",
                               "reason": "no-simulator"}
        return {
            "checked_at": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "services": services, "link": link, "mode": mode, "pass": nxt,
        }

    async def _tools_index(self) -> list[str] | None:
        """Which engineering tools the tools host serves, if it says so at
        ``/api/tools`` (a JSON list of names, or ``{"tools": [...]}``, where a
        name may also be ``{"key"|"name": ...}``). None: the host gives no
        list, and the page treats every tool as available."""
        host, port = self._first("tools")
        state, _, body = await self.http(host, port, "/api/tools")
        if state != "up":
            return None
        items = body.get("tools") if isinstance(body, dict) else body
        if not isinstance(items, list):
            return None
        names = set()
        for it in items:
            if isinstance(it, dict):
                it = it.get("key") or it.get("name")
            if isinstance(it, str) and it in ENG_TOOL_KEYS:
                names.add(it)
        return sorted(names)

    def _first(self, key: str) -> tuple[str, int]:
        svc = next(s for s in SERVICES if s.key == key)
        return self.cfg.targets(svc)[0]

    async def _link(self) -> dict:
        host, port = self._first("sim")
        state, _, body = await self.http(host, port, "/link-status")
        if state == "up" and isinstance(body, dict) and "state" in body:
            s = str(body.get("state", "")).upper()
            return {"state": s if s in ("UP", "DEGRADED", "DOWN") else "DOWN",
                    "rtt_s": body.get("rtt") if isinstance(body.get("rtt"), (int, float)) else None}
        if state == "up":
            # 404 from a simulator (start.sh "all" profile): no space link,
            # the simulator itself is on this port.
            st2, _, _ = await self.http(host, port, "/api/state")
            if st2 == "up":
                return {"state": "DIRECT"}
        return {"state": "UNREACHABLE"}

    async def _mode(self) -> dict | None:
        host, port = self._first("ops")
        state, _, st = await self.http(host, port, "/api/state")
        if state != "up" or not isinstance(st, dict):
            return None
        return mode_from_state(st)

    async def _pass(self) -> dict | None:
        host, port = self._first("ops")
        state, _, d = await self.http(host, port, "/api/displays/contact-schedule")
        if state != "up" or not isinstance(d, dict):
            return None
        return pass_from_schedule(d)


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def mode_from_state(st: dict) -> dict:
    """Spacecraft mode from GROUND telemetry only (ui/state.js modeState,
    without the training-truth fallback): TM 0x0300, else obdh.mode."""
    params = st.get("params") if isinstance(st.get("params"), dict) else {}
    code, source = None, None
    if _finite(params.get("0x0300")):
        code, source = int(params["0x0300"]), "TM obdh.mode 0x0300"
    elif isinstance(st.get("obdh"), dict) and _finite(st["obdh"].get("mode")):
        code, source = int(st["obdh"]["mode"]), "TM obdh.mode"
    if code is None:
        return {"mode": None, "source": None, "age_s": None, "stale": False}
    mode = SC_MODES[code] if 0 <= code < len(SC_MODES) else f"MODE_{code}"
    age = st.get("last_frame_age_s")
    age = float(age) if _finite(age) else None
    stale = bool(st.get("stale")) or (age is not None and age > MODE_STALE_S)
    return {"mode": mode, "source": source, "age_s": age, "stale": stale}


def pass_from_schedule(d: dict) -> dict | None:
    cur = d.get("current_contact_status")
    if not isinstance(cur, dict):
        return None
    station = str(cur.get("ground_station") or "")[:60]
    if cur.get("in_contact"):
        t = cur.get("time_to_los")
        return {"in_contact": True, "station": station,
                "seconds": float(t) if _finite(t) else None}
    t = cur.get("time_to_aos")
    if not _finite(t):
        return {"in_contact": False, "station": "", "seconds": None}
    return {"in_contact": False, "station": station, "seconds": float(t)}


# ── Page ──────────────────────────────────────────────────────────────

PAGE_CSS = """
/* ── portal (tools/portal.py) ── tokens only ───────────────────────── */
/* Stage colours: the categorical tokens (graphics only, >= 3:1 on every
   surface in both themes; tests/test_common/test_portal.py checks them with
   tools/check_contrast.py). Text never takes a stage colour. */
.st-design{ --st:var(--cat-2); } .st-detailed{ --st:var(--cat-1); }
.st-build{ --st:var(--cat-4); } .st-test{ --st:var(--cat-3); }
.st-launch{ --st:var(--cat-6); } .st-operate{ --st:var(--cat-7); }
.st-review{ --st:var(--cat-5); } .st-learn{ --st:var(--cat-8); }
.st-instructor{ --st:var(--tx3); }

.pt-main{ max-width:1240px; margin:0 auto; padding:var(--sp-5) var(--sp-5) var(--sp-6); }
.pt-ic{ width:22px; height:22px; fill:none; stroke:currentColor; stroke-width:1.6;
  stroke-linecap:round; stroke-linejoin:round; flex:0 0 auto; }

/* Mission strip (instructors): one line of readouts, hairlines only. */
.pt-band{ background:var(--s1); border-bottom:1px solid var(--line); }
.pt-strip{ display:grid; grid-template-columns:repeat(3,minmax(0,1fr)); max-width:1240px; margin:0 auto; }
.pt-cell{ padding:var(--sp-3) var(--sp-5); min-width:0; border-right:1px solid var(--line); }
.pt-cell:last-child{ border-right:0; }
.pt-cell dt{ font-size:var(--fs-label); color:var(--tx3); margin-bottom:2px; }
.pt-cell dd{ display:flex; align-items:baseline; flex-wrap:wrap; gap:var(--sp-2);
  font-size:var(--fs-value); line-height:var(--lh-value,1.2); color:var(--val); min-height:20px; }
.pt-cell .src{ font-size:var(--fs-label); color:var(--tx3); }
.pt-cell .v{ font-family:var(--mono); font-weight:500; }
.pt-cell .v.is-stale{ color:var(--tx3); font-style:italic; font-weight:400; }
.pt-cell .ok{ color:var(--ok); }
.pt-cell .is-caution{ color:var(--warn); }
.pt-cell .quiet{ color:var(--tx2); }
.pt-cell svg{ width:11px; height:11px; align-self:center; flex:0 0 auto; }

/* Hero: what C2O is, three ways in, and a picture of the lifecycle as an
   orbit (decorative: the list below carries the order). */
.pt-hero{ display:grid; grid-template-columns:minmax(0,1.25fr) minmax(0,1fr); gap:var(--sp-5);
  align-items:center; padding:var(--sp-3) 0 var(--sp-6); border-bottom:1px solid var(--line);
  margin-bottom:var(--sp-6); }
.pt-eyebrow{ display:flex; align-items:center; flex-wrap:wrap; gap:var(--sp-2);
  font-size:var(--fs-label); color:var(--tx2); margin-bottom:var(--sp-3); }
.pt-c2o{ font-family:var(--mono); font-weight:500; letter-spacing:.08em; color:var(--val);
  border:1px solid var(--line-2); border-radius:var(--radius); padding:1px 6px; }
/* The one display size on any C2O screen: this page's hero heading. */
.pt-hero-h{ font-size:calc(var(--fs-title) * 1.5); line-height:1.15; font-weight:600;
  letter-spacing:-.015em; color:var(--val); max-width:20ch; margin-bottom:var(--sp-3); }
.pt-hero-p{ font-size:var(--fs-value); color:var(--tx2); max-width:60ch; margin-bottom:var(--sp-3); }
.pt-hero-p b,.pt-hero-p .num{ color:var(--tx); font-weight:600; }
.pt-where{ font-size:var(--fs-label); color:var(--tx3); max-width:60ch; }
.pt-where .num{ color:var(--tx2); }
.pt-actions{ list-style:none; display:flex; flex-wrap:wrap; gap:var(--sp-2); margin-top:var(--sp-4); }
.pt-act{ display:inline-flex; align-items:center; gap:var(--sp-2); min-height:40px;
  padding:0 var(--sp-4); border:1px solid var(--line-2); border-radius:var(--radius);
  color:var(--tx); text-decoration:none; font-weight:500; background:var(--s1);
  transition:border-color var(--motion) var(--ease), background-color var(--motion) var(--ease); }
.pt-act .pt-ic{ width:18px; height:18px; color:var(--tx2); }
.pt-act:hover{ border-color:var(--accent); background:var(--s2); }
.pt-act.is-primary{ background:var(--accent); border-color:var(--accent); color:var(--on-accent); }
.pt-act.is-primary .pt-ic{ color:var(--on-accent); }
.pt-act.is-primary:hover{ filter:brightness(1.08); }
.pt-hero-art{ display:flex; justify-content:center; }
.pt-hero-pic{ width:100%; max-width:440px; height:auto; overflow:visible; }
.pt-hero-stars circle{ fill:var(--tx3); opacity:.7; }
.pt-hero-earth{ fill:var(--s2); stroke:var(--line-2); stroke-width:1.5; }
.pt-hero-lat{ fill:none; stroke:var(--line-2); stroke-width:1; }
.pt-hero-orbit{ fill:none; stroke:var(--tx3); stroke-width:1.2; stroke-dasharray:3 5; }
.pt-hero-sat rect{ fill:var(--s1); stroke:var(--val); stroke-width:1.4; }
.pt-hero-sat path{ fill:none; stroke:var(--val); stroke-width:1.4; stroke-linecap:round; }
.pt-hero-dot{ fill:var(--st); stroke:var(--bg); stroke-width:2.5; }
.pt-hero-num{ font-family:var(--mono); font-size:10px; font-weight:500; text-anchor:middle;
  fill:var(--bg); }

/* Section headings (lifecycle, learn, instructor). */
.pt-sec-h{ font-size:var(--fs-title); font-weight:600; color:var(--tx); letter-spacing:-.01em; }
.pt-sec-sub{ font-size:var(--fs-body); color:var(--tx2); max-width:70ch; margin:var(--sp-1) 0 var(--sp-4); }

/* The lifecycle at a glance: an ordered list of stage links; the arrows
   between them are decorative (aria-hidden). */
.pt-flow-wrap{ margin-bottom:var(--sp-6); }
.pt-flow{ list-style:none; display:flex; flex-wrap:wrap; align-items:center; gap:var(--sp-2) 0; }
.pt-flow>li{ display:flex; align-items:center; }
.pt-flow a{ display:inline-flex; align-items:center; gap:var(--sp-2); min-height:44px;
  padding:var(--sp-2) var(--sp-3) var(--sp-2) var(--sp-2); background:var(--s1);
  border:1px solid var(--line-2); border-bottom:3px solid var(--st); border-radius:var(--radius-lg);
  color:var(--tx); text-decoration:none; font-weight:500;
  transition:background-color var(--motion) var(--ease), border-color var(--motion) var(--ease); }
.pt-flow a:hover{ background:var(--s2); border-color:var(--st); }
.pt-flow a .pt-ic{ color:var(--st); width:20px; height:20px; }
.pt-flow-n{ font-family:var(--mono); font-size:var(--fs-label); color:var(--tx2); min-width:1.6em;
  height:1.6em; display:inline-grid; place-items:center; border:1px solid var(--line-2);
  border-radius:999px; }
.pt-flow .pt-sep{ width:28px; height:16px; color:var(--tx3); margin:0 var(--sp-1); flex:0 0 auto;
  fill:none; stroke:currentColor; stroke-width:1.6; stroke-linecap:round; stroke-linejoin:round; }
.pt-loop{ display:flex; align-items:center; gap:var(--sp-2); margin-top:var(--sp-3);
  font-size:var(--fs-label); color:var(--tx2); }
.pt-loop .pt-ic{ width:18px; height:18px; color:var(--tx3); }
.pt-also{ margin-top:var(--sp-2); font-size:var(--fs-label); color:var(--tx3); }
.pt-also a{ margin-left:var(--sp-2); }

/* The stages: an ordered list; each stage has a numbered node on a rail
   that runs down to the next stage (rail and node are decorative). */
.pt-stages{ list-style:none; }
.pt-stage{ position:relative; padding:0 0 var(--sp-6) 60px; }
.pt-stage::before{ content:""; position:absolute; left:19px; top:44px; bottom:4px; width:2px;
  border-radius:1px; background:var(--st); opacity:.55; }
.pt-stage:last-child::before{ bottom:var(--sp-6); }
.pt-node{ position:absolute; left:0; top:0; width:40px; height:40px; display:grid; place-items:center;
  border:2px solid var(--st); border-radius:999px; background:var(--bg); color:var(--st); }
.pt-node .pt-ic{ width:20px; height:20px; }
.pt-stage-h{ display:flex; align-items:baseline; flex-wrap:wrap; gap:var(--sp-1) var(--sp-3);
  min-height:40px; padding-top:6px; }
.pt-stage-h h2{ font-size:var(--fs-title); font-weight:600; color:var(--tx); letter-spacing:-.01em; }
.pt-stage-n{ font-family:var(--mono); font-size:var(--fs-label); color:var(--tx3); }
.pt-stage-sub{ font-size:var(--fs-label); color:var(--tx3); }
.pt-goal{ font-size:var(--fs-body); color:var(--tx2); max-width:72ch; margin:var(--sp-1) 0 var(--sp-4); }
.pt-handoff{ display:flex; align-items:flex-start; gap:var(--sp-2); margin-top:var(--sp-3);
  font-size:var(--fs-label); color:var(--tx2); max-width:72ch; }
.pt-handoff .pt-ic{ width:16px; height:16px; color:var(--st); margin-top:1px; }

/* Tool cards. The whole card is the link; when a screen cannot be used the
   card loses its href (no longer a link) and says why. */
.pt-grid{ list-style:none; display:grid; gap:var(--sp-3);
  grid-template-columns:repeat(auto-fill, minmax(min(100%, 272px), 1fr)); }
.pt-grid>li{ display:flex; min-width:0; }
.pt-tile{ position:relative; flex:1 1 auto; min-width:0; display:grid;
  grid-template-columns:auto minmax(0,1fr) auto; grid-template-areas:"ic tx go" "ic st st";
  column-gap:var(--sp-3); row-gap:var(--sp-2); align-items:start; padding:var(--sp-3);
  background:var(--s1); border:1px solid var(--line); border-radius:var(--radius-lg);
  color:inherit; text-decoration:none;
  transition:border-color var(--motion) var(--ease), background-color var(--motion) var(--ease),
             transform var(--motion) var(--ease); }
a.pt-tile[href]:hover{ border-color:var(--st); background:var(--s2); }
@media (prefers-reduced-motion:no-preference){
  a.pt-tile[href]:hover{ transform:translateY(-1px); }
}
.pt-tile-ic{ grid-area:ic; width:40px; height:40px; display:grid; place-items:center;
  border-radius:var(--radius-lg); color:var(--st); background:var(--s2);
  border:1px solid var(--line-2); }
.pt-tile-tx{ grid-area:tx; display:flex; flex-direction:column; gap:2px; min-width:0; }
.pt-name{ font-size:var(--fs-value); font-weight:600; color:var(--val); overflow-wrap:anywhere; }
.pt-purpose{ font-size:var(--fs-body); color:var(--tx2); overflow-wrap:break-word; }
.pt-go{ grid-area:go; color:var(--tx3); align-self:center; }
.pt-go .pt-ic{ width:18px; height:18px; }
a.pt-tile[href]:hover .pt-go{ color:var(--st); }
.pt-tile:focus-visible{ border-color:var(--accent); }
.pt-state{ grid-area:st; font-size:var(--fs-label); color:var(--tx2); }
.pt-state:empty{ display:none; }
.pt-up{ display:inline-flex; align-items:center; gap:6px; font-size:var(--fs-label); color:var(--tx2); }
.pt-up .g{ color:var(--ok); display:inline-flex; }
.pt-up svg{ width:10px; height:10px; }
.pt-soon{ display:inline-flex; align-items:center; gap:6px; min-height:20px; padding:0 var(--sp-2);
  border:1px dashed var(--line-2); border-radius:999px; color:var(--tx2); font-size:var(--fs-label); }
.pt-tag{ display:inline-flex; align-items:center; gap:4px; font-size:var(--fs-label); color:var(--tx2); }
.pt-tag .pt-ic{ width:14px; height:14px; }
/* The one main way into a stage (SpaceCDF, mission control). */
.pt-tile.is-primary{ background:var(--accent-wash); border-color:var(--accent); }
a.pt-tile.is-primary[href]:hover{ background:var(--accent-wash); border-color:var(--accent); }
.pt-tile.is-primary .pt-tile-ic{ background:var(--s1); }
/* Not usable now (down, or a tool that is not on the tools host yet). */
.pt-tile:not([href]){ border-style:dashed; cursor:default; }
.pt-tile:not([href]) .pt-go{ display:none; }
.pt-tile.is-down .pt-tile-ic{ color:var(--tx3); }
.pt-tile.is-down .pt-name,.pt-tile.is-down .pt-purpose{ color:var(--tx3); }
.pt-tile.is-down{ background:transparent; }
.pt-tile.is-primary:not([href]){ background:transparent; border-color:var(--line-2); }

/* Learn and instructor blocks. */
.pt-block{ position:relative; padding:var(--sp-5) 0 var(--sp-5); border-top:1px solid var(--line); }
.pt-block-h{ display:flex; align-items:center; gap:var(--sp-3); margin-bottom:var(--sp-1); }
.pt-block-h .pt-ic{ color:var(--st); }
.pt-lock{ display:flex; align-items:center; gap:var(--sp-3); padding:var(--sp-3) var(--sp-4);
  border:1px dashed var(--line-2); border-radius:var(--radius-lg); color:var(--tx2);
  font-size:var(--fs-body); max-width:80ch; }
.pt-lock .pt-ic{ color:var(--tx3); }
.pt-lock h2{ font-size:var(--fs-value); font-weight:600; color:var(--tx2); white-space:nowrap; }

.pt-contact{ font-size:var(--fs-body); color:var(--tx2); max-width:80ch; margin-top:var(--sp-3); }
.pt-foot{ font-size:var(--fs-label); color:var(--tx3); max-width:80ch; margin-top:var(--sp-4); }
.pt-user{ font-size:var(--fs-label); color:var(--tx2); white-space:nowrap; }
.pt-user b{ font-weight:500; color:var(--tx); font-family:var(--mono); }
.pt-user a{ margin-left:var(--sp-3); }

/* Text given in both languages (the class administration tile): the page's lang shows one. */
html:not([lang="fr"]) .pt-fr, html[lang="fr"] .pt-en{ display:none; }

/* In-page jumps land below the sticky title bar. */
[id^="stage-"],#learn,#instructor{ scroll-margin-top:72px; }

@media (max-width:960px){
  .pt-hero{ grid-template-columns:1fr; }
  .pt-hero-art{ order:-1; }
  .pt-hero-pic{ max-width:360px; }
}
@media (max-width:720px){
  .pt-main{ padding:var(--sp-4) var(--sp-4) var(--sp-5); }
  .pt-hero{ padding-top:var(--sp-2); margin-bottom:var(--sp-5); }
  .pt-hero-h{ font-size:calc(var(--fs-title) * 1.2); }
  .pt-hero-pic{ max-width:280px; }
  .pt-strip{ grid-template-columns:1fr; }
  .pt-cell{ border-right:0; border-bottom:1px solid var(--line); padding:var(--sp-2) var(--sp-4);
    display:flex; justify-content:space-between; gap:var(--sp-3); align-items:baseline; }
  .pt-cell:last-child{ border-bottom:0; }
  .pt-cell dt{ margin:0; flex:0 0 auto; }
  .pt-cell dd{ justify-content:flex-end; text-align:right; }
  .pt-user{ white-space:normal; }
  .pt-stage{ padding-left:44px; }
  .pt-stage::before{ left:15px; top:36px; }
  .pt-node{ width:32px; height:32px; }
  .pt-node .pt-ic{ width:16px; height:16px; }
  .pt-stage-h{ min-height:32px; padding-top:2px; }
  .pt-flow .pt-sep{ width:16px; margin:0 2px; }
  .pt-lock{ flex-wrap:wrap; }
}
@media (max-width:420px){
  .pt-actions{ flex-direction:column; }
  .pt-actions>li{ display:flex; }
  .pt-act{ flex:1 1 auto; justify-content:center; }
}
"""

#: Theme: ?theme= > stored c2o.theme > the OS setting (light/dark).
_PREFERS = """<script>
(function(){try{var m=window.matchMedia&&matchMedia("(prefers-color-scheme: light)").matches;
document.documentElement.setAttribute("data-default-theme",m?"light":"dark");}catch(e){}})();
</script>"""


#: Strings from SERVICES/STAGES/ENG_TOOLS are marked with T(); written
#: through this name, their data-i18n spans are not read as catalog keys
#: themselves (tests/test_common/test_tool_pages.py).
_DYN_I18N = "data-i18n"
#: Stage titles: the catalogue key is "<title>_stage".
_STAGE_I18N = f'data-i18n data-i18n-context="{STAGE_CONTEXT}"'


def _status_cell(attr: str, key: str) -> str:
    # Empty until the first probe: a student sees nothing unless the screen
    # can't be used right now; an instructor also sees "available".
    return f'<span class="pt-state" {attr}="{key}"></span>'


def _tile(*, tid: str, href: str, icon: str, name: str, purpose: str, status: str = "",
          primary: bool = False, extra_cls: str = "", data: str = "", tag: str = "") -> str:
    """One card. The whole card is the link (SCREEN_REVIEW §1: no address
    line, no port). ``status`` is the live status slot, ``tag`` a fixed note
    (for example "Instructors only")."""
    from portal_icons import use
    e = html.escape
    cls = "pt-tile" + (" is-primary" if primary else "") + (f" {extra_cls}" if extra_cls else "")
    return (f'<li><a class="{cls}" id="{e(tid)}" href="{e(href)}" data-href="{e(href)}"{data}>'
            f'<span class="pt-tile-ic">{use(icon)}</span>'
            f'<span class="pt-tile-tx"><span class="pt-name" {_DYN_I18N}>{e(name)}</span>'
            f'<span class="pt-purpose" {_DYN_I18N}>{e(purpose)}</span>{tag}</span>'
            f'<span class="pt-go">{use("arrow")}</span>'
            f'{status}</a></li>')


def _service_tile(svc: Service, url: str, *, primary: bool = False) -> str:
    tag = ""
    if svc.instructors_only:
        from portal_icons import use
        tag = (f'<span class="pt-tag">{use("lock")}'
               '<span data-i18n>Instructors only</span></span>')
    return _tile(tid=f"row-{svc.key}", href=url, icon=SERVICE_ICONS.get(svc.key, "tools"),
                 name=svc.name, purpose=svc.purpose, primary=primary,
                 status=_status_cell("data-key", svc.key),
                 data=f' data-key="{html.escape(svc.key)}"', tag=tag)


def _tool_tile(tool, url: str) -> str:
    return _tile(tid=f"tool-{tool.key}", href=url, icon=tool.icon, name=tool.name,
                 purpose=tool.purpose, status=_status_cell("data-tool", tool.key),
                 data=f' data-tool="{html.escape(tool.key)}"')


def _admin_tile() -> str:
    """The class administration (sim/tools/c2o_registry/admin.py), instructors only. Its text is
    in both languages here (the registry keeps its strings with itself); the page's lang
    attribute, which the language switch updates, shows one."""
    from portal_icons import use
    def two(en: str, fr: str) -> str:
        return f'<span class="pt-en" lang="en">{html.escape(en)}</span><span class="pt-fr" lang="fr">{html.escape(fr)}</span>'
    return ('<li><a class="pt-tile" id="row-admin" href="/admin" data-href="/admin">'
            f'<span class="pt-tile-ic">{use("lock")}</span>'
            '<span class="pt-tile-tx"><span class="pt-name">'
            + two("Class administration", "Administration des classes") + '</span><span class="pt-purpose">'
            + two("Class lists and accounts, design roles and operations teams, missions, the timetable "
                  "and when the simulator runs.",
                  "Listes de classe et comptes, rôles de conception et équipes d’exploitation, missions, "
                  "planning et heures de fonctionnement du simulateur.")
            + f'</span></span><span class="pt-go">{use("arrow")}</span></a></li>')


def visible_services(instructor: bool) -> tuple[Service, ...]:
    """The screens this viewer may see: instructor tools only for an
    instructor (SCREEN_REVIEW #17); a student does not learn they exist."""
    return tuple(s for s in SERVICES if instructor or not s.instructors_only)


def _flow_nav() -> str:
    """The lifecycle at a glance: an ordered list of in-page links."""
    from portal_icons import use
    e = html.escape
    sep = ('<svg class="pt-sep" aria-hidden="true" focusable="false" viewBox="0 0 28 16">'
           '<path d="M2 8h22M19 3l5 5-5 5"/></svg>')
    items = []
    for n, st in enumerate(STAGES, 1):
        items.append(
            f'<li class="st-{st.key}"><a href="#stage-{st.key}">'
            f'<span class="pt-flow-n" aria-hidden="true">{n}</span>{use(st.icon)}'
            f'<span {_STAGE_I18N}>{e(st.title)}</span></a>'
            + (sep if n < len(STAGES) else "") + '</li>')
    return (
        '<nav class="pt-flow-wrap" aria-labelledby="h-flow">'
        '<h2 class="pt-sec-h" id="h-flow" data-i18n>Mission lifecycle</h2>'
        '<p class="pt-sec-sub" data-i18n>From the first concept to a spacecraft in orbit, and back '
        'to the next concept. Choose a stage to go to its tools.</p>'
        f'<ol class="pt-flow">{"".join(items)}</ol>'
        f'<p class="pt-loop">{use("loopback")}<span data-i18n>Review feeds the next mission '
        'concept, and the cycle starts again.</span></p>'
        '</nav>')


def build_page(cfg: Config, *, request_host: str | None, user: str | None,
               lang: str = "en", instructor: bool = True) -> str:
    import draft_library
    import tool_frame
    from portal_icons import hero_picture, sprite, use
    e = html.escape
    shown = visible_services(instructor)
    by_key = {s.key: s for s in shown}

    # ── the seven lifecycle stages
    stages = []
    for n, st in enumerate(STAGES, 1):
        tiles = []
        for s in shown:
            if s.section == st.key:
                tiles.append(_service_tile(s, cfg.link(s, request_host),
                                           primary=s.key in ("design", "ops")))
        for tool in tools_for(st.key):
            tiles.append(_tool_tile(tool, cfg.tool_link(tool.key, request_host)))
        stages.append(
            f'<li class="pt-stage st-{st.key}" id="stage-{st.key}">'
            f'<section aria-labelledby="h-{st.key}">'
            f'<span class="pt-node" aria-hidden="true">{use(st.icon)}</span>'
            f'<header class="pt-stage-h"><span class="pt-stage-n" aria-hidden="true">{n:02d}</span>'
            f'<h2 id="h-{st.key}" {_STAGE_I18N}>{e(st.title)}</h2>'
            f'<p class="pt-stage-sub" {_DYN_I18N}>{e(st.sub)}</p></header>'
            f'<p class="pt-goal" {_DYN_I18N}>{e(st.goal)}</p>'
            f'<ul class="pt-grid">{"".join(tiles)}</ul>'
            f'<p class="pt-handoff">{use("arrow" if n < len(STAGES) else "loopback")}'
            f'<span {_DYN_I18N}>{e(st.handoff)}</span></p>'
            '</section></li>')

    # ── learning material: videos for everyone, drafts for instructors and
    #    the named reviewers (SMO_DRAFT_REVIEWERS) only
    may_review = instructor or (user or "").lower() in draft_library.reviewers()
    learn_tiles = [_tile(tid="row-videos", href="/videos", icon="play",
                         name=T("Course videos"),
                         purpose=T("Short walkthroughs of each tool, with questions for your workbook."))]
    # the worked example on the tools host: EOSAT-1 taken through every tool, read only
    learn_tiles.append(_tile(
        tid="row-worked-example", href=cfg.tool_link("missions", request_host), icon="tools",
        name=T("Worked example"),
        purpose=T("EOSAT-1 taken through every engineering tool in order. Load it into your workspace or compare your own case with it.")))
    if may_review:
        learn_tiles.append(_tile(
            tid="row-drafts", href="/drafts", icon="drafts", name=T("Drafts for review"),
            purpose=T("First drafts of the open textbooks, for the author and reviewers.")))
    learn = (
        '<section class="pt-block st-learn" id="learn" aria-labelledby="h-learn">'
        f'<div class="pt-block-h">{use("book")}'
        '<h2 class="pt-sec-h" id="h-learn" data-i18n>Learn</h2></div>'
        '<p class="pt-sec-sub" data-i18n>Videos and books that go with the tools</p>'
        f'<ul class="pt-grid">{"".join(learn_tiles)}</ul></section>')

    # ── instructor screens: listed for instructors; a student sees only that
    #    they exist (SCREEN_REVIEW #17), not what they are or where they live
    instr = [s for s in shown if s.section == "instructor"]
    if instr:
        instr_html = (
            '<section class="pt-block st-instructor" id="instructor" aria-labelledby="h-instructor">'
            f'<div class="pt-block-h">{use("lock")}'
            '<h2 class="pt-sec-h" id="h-instructor" data-i18n>Instructor screens</h2></div>'
            '<p class="pt-sec-sub" data-i18n>Instructors only. Run the simulator and prepare '
            'the training scenarios.</p>'
            '<ul class="pt-grid">'
            + _admin_tile()
            + "".join(_service_tile(s, cfg.link(s, request_host)) for s in instr)
            + '</ul></section>')
    else:
        instr_html = (
            '<section class="pt-block st-instructor" id="instructor" aria-labelledby="h-instructor">'
            f'<div class="pt-lock is-locked">{use("lock")}'
            '<h2 id="h-instructor" data-i18n>Instructor screens</h2>'
            '<p data-i18n>For the instructor running the session. Ask them if you need something '
            'changed in the simulation.</p></div>' + contact_line() + '</section>')

    if user:
        who = (f'<span class="pt-user"><span data-i18n>Signed in as</span> <b>{e(user)}</b>'
               '<a href="/?gcp-iap-mode=CLEAR_LOGIN_COOKIE" data-i18n>Sign out</a></span>')
    else:
        who = ""
    bar = tool_frame.bar('<span data-i18n>Welcome to C2O</span>',
                         meta_html='<span data-i18n>Spacecraft design and operations training</span>',
                         logbook="portal")
    # The account sits in the bar's status slot (server-rendered, not live).
    bar = bar.replace('aria-live="polite"></span>', f'aria-live="polite">{who}</span>', 1)
    strip = (
        '<section class="pt-band" aria-labelledby="h-mission"><h2 class="ds-sr" id="h-mission" data-i18n>Mission status</h2>'
        '<dl class="pt-strip">'
        '<div class="pt-cell"><dt data-i18n>Simulator link</dt>'
        '<dd id="m-link"><span class="quiet" data-i18n>Checking…</span></dd></div>'
        '<div class="pt-cell"><dt data-i18n>Spacecraft mode</dt>'
        '<dd id="m-mode"><span class="quiet" data-i18n>Checking…</span></dd></div>'
        '<div class="pt-cell"><dt data-i18n>Next pass</dt>'
        '<dd id="m-pass"><span class="quiet" data-i18n>Checking…</span></dd></div>'
        '</dl></section>')
    where = (f'<p class="pt-where"><span data-i18n>Each screen has its own address under</span> '
             f'<b class="num">{e(cfg.domain)}</b><span data-i18n>; sign in once with your C2O account.</span></p>'
             if cfg.domain else '')
    hero = (
        '<section class="pt-hero" aria-labelledby="h-hero">'
        '<div class="pt-hero-text">'
        '<p class="pt-eyebrow"><span class="pt-c2o">C2O</span>'
        '<span data-i18n>from Concept to Orbit</span></p>'
        '<h2 class="pt-hero-h" id="h-hero" data-i18n>Take a CubeSat mission from concept to orbit</h2>'
        '<p class="pt-hero-p" data-i18n>Design the mission as a team, analyse it in detail, build and '
        'test it, launch it, then fly it from a training mission control. Every tool on this page '
        'works on the same spacecraft, EOSAT-1.</p>'
        f'{where}'
        '<ul class="pt-actions">'
        f'<li><a class="pt-act is-primary" href="#stage-design">{use("concept")}'
        '<span data-i18n>Start with the concept</span></a></li>'
        f'<li><a class="pt-act" href="#stage-operate">{use("ops")}'
        '<span data-i18n>Fly EOSAT-1</span></a></li>'
        f'<li><a class="pt-act" href="/videos">{use("play")}'
        '<span data-i18n>Course videos</span></a></li>'
        '</ul></div>'
        f'<div class="pt-hero-art">{hero_picture(tuple(s.key for s in STAGES))}</div>'
        '</section>')
    boot = json.dumps({"domain": cfg.domain, "instructor": bool(instructor),
                       "has_tools": "tools" in by_key}).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="{e(lang)}"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>C2O</title>
{_PREFERS}
{tool_frame.head(extra_css=PAGE_CSS)}
</head><body>
{sprite()}
<a class="ds-skip" href="#content" data-i18n>Skip to content</a>
{bar}
{strip if instructor else ""}
<main id="content" class="pt-main">
<section class="pt-block pt-class" id="pt-class" aria-labelledby="h-class" hidden></section>
{hero}
{_flow_nav()}
<ol class="pt-stages" aria-labelledby="h-flow">{"".join(stages)}</ol>
{learn}
{instr_html}
<p class="pt-foot" id="foot"></p>
</main>
<script id="pt-boot" type="application/json">{boot}</script>
{tool_frame.SCRIPT}
{PAGE_JS}
<script type="module" src="/class/panel.js"></script>
</body></html>"""


PAGE_JS = """<script type="module">
import { glyph, esc } from "/static/shared/components.js";
import I18n from "/static/shared/i18n.js";
const T = (s, v) => I18n.tText(s, v);
const $ = (id) => document.getElementById(id);
let last = null, failed = false;

function dur(s) {
  if (s === null || s === undefined || !isFinite(s)) return "";
  s = Math.max(0, Math.round(s));
  if (s < 60) return T("{{n}} s", { n: s });
  const m = Math.round(s / 60);
  if (m < 60) return T("{{n}} min", { n: m });
  return T("{{h}} h {{m}} min", { h: Math.floor(m / 60), m: m % 60 });
}
const BOOT = JSON.parse((document.getElementById("pt-boot") || {}).textContent || "{}");
const SOON = () => `<span class="pt-soon">${esc(T("Coming soon"))}</span>`;
function serviceCell(key, r) {
  if (!r) return "";
  if (key === "tools" && r.state === "down") return SOON();
  if (r.state === "up") {
    // Calm when nominal: students see nothing, instructors a quiet tick.
    return BOOT.instructor ? `<span class="pt-up"><span class="g">${glyph("ack")}</span>${esc(T("Available"))}</span>` : "";
  }
  if (r.state === "starting") {
    const why = r.reason === "no-simulator" ? T("No simulator connected") : T("Starting up, try again in a minute");
    return `<span class="pt-up">${glyph("stale")}<span>${esc(why)}</span></span>`;
  }
  return `<span class="pt-up">${glyph("off")}<span>${esc(T("Not available right now"))}</span></span>`;
}
// An engineering tool follows the tools host: "soon" until the host is up
// and (when the host lists its tools at /api/tools) until it lists this one.
function toolState(tool, hub) {
  if (!hub || hub.state === "down") return "soon";
  if (hub.state === "starting") return "starting";
  if (Array.isArray(hub.available) && !hub.available.includes(tool)) return "soon";
  return "up";
}
function toolCell(st) {
  if (st === "soon") return SOON();
  if (st === "starting") return `<span class="pt-up">${glyph("stale")}<span>${esc(T("Starting up, try again in a minute"))}</span></span>`;
  return "";
}
// A card that cannot be used now is not a link: no href, so it is neither
// clickable nor in the tab order, and its status text says why.
function setUsable(a, usable, down) {
  if (!a) return;
  if (usable) { if (!a.hasAttribute("href")) a.setAttribute("href", a.dataset.href); }
  else a.removeAttribute("href");
  a.classList.toggle("is-down", !!down);
}
function linkCell(l) {
  const s = (l || {}).state;
  if (s === "UP") return `<span class="ok">${glyph("ack")}</span><span>${esc(T("Connected"))}</span>`;
  if (s === "DEGRADED") return `<span class="is-caution">${glyph("warn-up")}</span><span class="is-caution">${esc(T("Degraded"))}</span><span class="src">${esc(T("telemetry may lag"))}</span>`;
  if (s === "DIRECT") return `<span class="ok">${glyph("ack")}</span><span>${esc(T("Simulator on this computer"))}</span>`;
  if (s === "DOWN") return `${glyph("off")}<span class="quiet">${esc(T("No simulator connected"))}</span>`;
  return `${glyph("off")}<span class="quiet">${esc(T("Gateway not reachable"))}</span>`;
}
function modeCell(m) {
  if (!m) return `<span class="ds-chip is-nodata"><span>${esc(T("no data"))}</span></span><span class="src">${esc(T("mission control not running"))}</span>`;
  if (!m.mode) return `<span class="ds-chip is-nodata"><span>${esc(T("no data"))}</span></span><span class="src">${esc(T("not downlinked yet"))}</span>`;
  const bad = m.mode === "SAFE" || m.mode === "EMERGENCY";
  if (m.stale) {
    const age = m.age_s === null || m.age_s === undefined ? "" : `<span class="ds-age">${esc(dur(m.age_s))}</span>`;
    return `<span class="v is-stale">${esc(m.mode)}</span>${age}<span class="src">${esc(T("last telemetry"))}</span>`;
  }
  const g = bad ? `<span class="is-caution">${glyph("warn-up")}</span>` : "";
  const age = m.age_s === null || m.age_s === undefined ? "" : ", " + esc(dur(m.age_s));
  return `${g}<span class="v${bad ? " is-caution" : ""}">${esc(m.mode)}</span><span class="src">${esc(T("telemetry"))}${age}</span>`;
}
function passCell(p) {
  if (!p) return `<span class="ds-chip is-nodata"><span>${esc(T("no data"))}</span></span><span class="src">${esc(T("mission control not running"))}</span>`;
  if (p.in_contact) return `<span class="v">${esc(p.station || "")}</span><span>${esc(T("in contact, LOS in {{t}}", { t: dur(p.seconds) }))}</span>`;
  if (p.seconds === null || p.seconds === undefined) return `<span class="quiet">${esc(T("No pass scheduled"))}</span>`;
  return `<span class="v">${esc(p.station || "")}</span><span>${esc(T("AOS in {{t}}", { t: dur(p.seconds) }))}</span>`;
}
function paint() {
  const d = last || {};
  const sv = d.services || {};
  document.querySelectorAll(".pt-state[data-key]").forEach((el) => {
    const r = sv[el.dataset.key];
    el.innerHTML = last ? serviceCell(el.dataset.key, r) : "";
    const down = !!last && !!r && r.state === "down";
    setUsable(el.closest(".pt-tile"), !down, down && el.dataset.key !== "tools");
  });
  document.querySelectorAll(".pt-state[data-tool]").forEach((el) => {
    if (!last) { el.innerHTML = ""; return; }
    const st = toolState(el.dataset.tool, sv.tools);
    el.innerHTML = toolCell(st);
    setUsable(el.closest(".pt-tile"), st !== "soon", false);
  });
  if (last && $("m-link")) {
    $("m-link").innerHTML = linkCell(d.link);
    $("m-mode").innerHTML = modeCell(d.mode);
    $("m-pass").innerHTML = passCell(d.pass);
  }
  if (last) {
    // No wall-clock stamp beside sim-time readouts (SCREEN_REVIEW §1).
    $("foot").textContent = failed
      ? T("This page lost contact with its server; the status shown may be out of date.")
      : (BOOT.instructor ? T("Status refreshed every few seconds.") : "");
  }
  // A local SpaceCDF may answer on the dev port instead of 8000.
  if (!BOOT.domain && sv.design && sv.design.port) {
    const a = $("row-design");
    if (a && a.dataset.href) {
      const u = new URL(a.dataset.href); u.port = String(sv.design.port);
      a.dataset.href = u.toString();
      if (a.hasAttribute("href")) a.href = a.dataset.href;
    }
  }
}
async function poll() {
  try {
    const r = await fetch("/api/status", { cache: "no-store" });
    if (!r.ok) throw new Error(String(r.status));
    last = await r.json(); failed = false;
  } catch (e) { failed = true; }
  paint();
}
let timer = null;
function schedule() {
  clearInterval(timer);
  if (document.visibilityState === "visible") timer = setInterval(poll, 10000);
}
document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible") poll(); schedule(); });
window.addEventListener("smo:i18nready", paint);
window.addEventListener("smo:langchange", paint);
poll(); schedule();
</script>"""


# ── App ───────────────────────────────────────────────────────────────

def status_for(snap: dict, *, instructor: bool, local: bool) -> dict:
    """The status feed as one viewer may see it. A student never receives
    the instructor tools' entries (the feed, not only the page, SCREEN_REVIEW
    #17), and nobody receives port numbers or the server's wall-clock stamp,
    except the local SpaceCDF port the page needs to find a dev server."""
    keep = {s.key for s in visible_services(instructor)}
    services = {}
    for k, v in (snap.get("services") or {}).items():
        if k not in keep:
            continue
        v = {kk: vv for kk, vv in v.items() if kk != "port"}
        if k == "design" and local and (snap["services"][k] or {}).get("port"):
            v["port"] = snap["services"][k]["port"]
        services[k] = v
    out = {k: v for k, v in snap.items() if k not in ("services", "checked_at")}
    out["services"] = services
    return out


def _request_host(request) -> str | None:
    return request.url.host or None


def create_app(cfg: Config | None = None, prober: Prober | None = None) -> web.Application:
    from smo_common.web.http import setup_tool_app, tool_html_response
    cfg = cfg or Config.from_env()
    app = setup_tool_app(web.Application())
    prober = prober or Prober(cfg)
    # Participant logbook (LOGBOOK_SPEC.md): the welcome page has the button
    # too, so a participant can download before leaving.
    from smo_common.logbook import register_logbook_routes
    register_logbook_routes(app, tool="portal")

    def _instructor(request) -> bool:
        from smo_common.web.identity import is_instructor
        return is_instructor(request.headers, behind_iap=bool(cfg.domain))

    async def index(request):
        lang = (request.query.get("lang") or "en").strip().lower()[:2]
        page = build_page(cfg, request_host=_request_host(request),
                          user=iap_user(request.headers), lang="fr" if lang == "fr" else "en",
                          instructor=_instructor(request))
        return tool_html_response(page, app)

    async def status(request):
        return web.json_response(status_for(await prober.snapshot(),
                                             instructor=_instructor(request),
                                             local=not cfg.domain),
                                 headers={"Cache-Control": "no-store"})

    async def healthz(request):
        return web.json_response({"ok": True})

    async def _close(_app):
        await prober.close()

    import video_library
    video_library.register(app, is_instructor=_instructor, user_of=lambda r: iap_user(r.headers))
    import draft_library
    draft_library.register(app, is_instructor=_instructor, user_of=lambda r: iap_user(r.headers))
    _register_registry(app, cfg, prober)

    app.router.add_get("/", index)
    app.router.add_get("/api/status", status)
    app.router.add_get("/healthz", healthz)
    app.on_cleanup.append(_close)
    return app


def _register_registry(app: web.Application, cfg: Config, prober: Prober) -> None:
    """The class registry (sim/tools/c2o_registry, docs/plan_2027-01/CLASS_REGISTRY.md): its API
    under /api/registry, the instructors' admin pages under /admin, and its background agent
    (cloud default on; SMO_REGISTRY_AGENT=0/1 overrides)."""
    from c2o_registry import admin as reg_admin
    from c2o_registry import agent as reg_agent
    from c2o_registry import api as reg_api
    from c2o_registry import views as reg_views

    async def link_state() -> str:
        return str(((await prober.snapshot()).get("link") or {}).get("state") or "UNREACHABLE")

    reg = reg_api.from_env(domain=cfg.domain, link_state=link_state)
    reg_api.register(app, reg)
    ops = next(s for s in SERVICES if s.key == "ops")
    sim_svc = next(s for s in SERVICES if s.key == "sim")

    def ops_links(request) -> dict:
        host = request.url.host
        out = {s.key: cfg.link(s, host) for s in SERVICES
               if s.key in ("design", "ops", "plan", "tools", "tm", "orbit", "radio")}
        out.update(seats=cfg.link(ops, host) + "seats", crew=cfg.link(sim_svc, host))
        return out
    reg_admin.register(app, contact=CONTACT_EMAIL, links=ops_links)
    reg_views.register(app, contact=CONTACT_EMAIL, links=ops_links)
    want = os.environ.get("SMO_REGISTRY_AGENT", "").strip()
    if reg.store.read_only or want == "0" or (not cfg.domain and want != "1"):
        return
    sim = next(s for s in SERVICES if s.key == "sim")
    host, port = cfg.targets(sim)[0]
    http = reg_agent.Http(lambda: aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)))
    ag = reg_agent.Agent(reg.store, http=http, link_state=link_state, sim_base=f"http://{host}:{port}",
                         sim_host=f"sim.{cfg.domain}" if cfg.domain else None,
                         bucket=os.environ.get("SMO_REGISTRY_CONTROL_BUCKET", "").strip() or None)
    reg.agent = ag                       # the instructor view (/teach) drives the simulator through it

    key = web.AppKey("c2o_registry_agent", asyncio.Task)

    async def _start(_app):
        _app[key] = asyncio.create_task(ag.run())

    async def _stop(_app):
        t = _app.get(key)
        if t:
            t.cancel()
        await http.close()
    app.on_startup.append(_start)
    app.on_cleanup.append(_stop)


def main():
    ap = argparse.ArgumentParser(description="C2O welcome page")
    ap.add_argument("--port", type=int, default=int(os.environ.get("SMO_PORTAL_PORT", DEFAULT_PORT)))
    ap.add_argument("--host", default=os.environ.get("SMO_BIND", "127.0.0.1"))
    args = ap.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [portal] %(message)s")
    cfg = Config.from_env()
    logger.info("Welcome page on %s:%d (%s links)", args.host, args.port,
                cfg.domain or "local")
    web.run_app(create_app(cfg), host=args.host, port=args.port, print=None)


if __name__ == "__main__":
    main()
