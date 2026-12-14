"""The timetable controller's decisions: which VMs should run, and what to do about it.

Pure functions with the time passed in, so the tests run them with a fake clock. The same file
is deployed in the Cloud Run function (``deploy/gcp/controller/``, copied there by
``c2o schedule deploy``), used by ``c2o schedule show`` and by the welcome page's "the platform
stops at ..." warnings.

Rules (workflow §7.3-7.4, CLASS_REGISTRY.md §6):

* every slot needs the ground VM (design, tools, mission control); a ``sim`` slot also needs the
  simulator VM, and the voice VM when ``sim.voice`` is on;
* slots less than ``MERGE`` (30 min) apart are one window; a window starts ``LEAD`` (15 min)
  before its first slot and ends ``GRACE`` (10 min) after its last;
* overrides in ``control``: ``up`` (``c2o up``: on until a time), ``down`` (``c2o down``: off
  until a time, wins over everything), ``extend`` (the admin page's "30 more minutes"),
  ``paused`` (the controller does nothing);
* a VM that is due to stop while an instructor has marked a simulator session running is held
  for up to ``HOLD_MAX`` (60 min) after its planned stop, with a warning for the instructor page;
* each run compares the wanted state with the actual state and corrects only the difference.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from html import escape

from . import tz

LEAD = timedelta(minutes=15)
GRACE = timedelta(minutes=10)
MERGE = timedelta(minutes=30)
HOLD_MAX = timedelta(minutes=60)
WARN_BEFORE = timedelta(minutes=15)
SESSION_MAX_AGE = timedelta(hours=8)
VMS = ("ground", "sim", "voice")
ON_STATES = ("RUNNING", "PROVISIONING", "STAGING", "REPAIRING")
OFF_STATES = ("TERMINATED", "STOPPED", "SUSPENDED")


def needs(slot: dict) -> set[str]:
    out = {"ground"}
    if slot.get("kind") == "sim":
        out.add("sim")
        if (slot.get("sim") or {}).get("voice", True):
            out.add("voice")
    return out


def windows(placed, vm: str) -> list[tuple[datetime, datetime]]:
    """Run windows for one VM: slots merged when less than MERGE apart, LEAD and GRACE added."""
    utc = timezone.utc                    # arithmetic in UTC: no wall-clock surprises at DST
    iv = sorted((p.start.astimezone(utc), p.end.astimezone(utc)) for p in placed
                if vm in needs(p.slot) and not p.slot.get("draft"))
    merged: list[list[datetime]] = []
    for s, e in iv:
        if merged and s - merged[-1][1] <= MERGE:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return [(s - LEAD, e + GRACE) for s, e in merged]


def _until(entry: dict | None) -> datetime | None:
    if not entry or not entry.get("until"):
        return None
    try:
        return tz.parse(entry["until"])
    except ValueError:
        return None


def _session_running(control: dict, at: datetime) -> bool:
    s = control.get("session") or {}
    if not s.get("running"):
        return False
    try:
        return at - tz.parse(s.get("at")) < SESSION_MAX_AGE
    except (TypeError, ValueError):
        return False


def wanted_at(placed, at: datetime, control: dict, *, sim_mode: str = "cloud", voice: bool = True) -> dict[str, bool]:
    """The wanted state of each VM at one moment, before the running-session hold."""
    want = {vm: any(s <= at < e for s, e in windows(placed, vm)) for vm in VMS}
    ext, up, down = control.get("extend"), control.get("up"), control.get("down")
    if _until(ext) and at < _until(ext):
        for vm in ext.get("vms") or VMS:
            if vm in want:
                want[vm] = True
    if _until(up) and at < _until(up):
        want["ground"] = True
        want["voice"] = True
        if up.get("sim"):
            want["sim"] = True
    if sim_mode != "cloud":
        want["sim"] = False
    if not voice:
        want["voice"] = False
    if want["sim"] or want["voice"]:
        want["ground"] = True
    if _until(down) and at < _until(down):
        for vm in down.get("vms") or VMS:
            if vm in want:
                want[vm] = False
        if want["sim"] or want["voice"]:
            want["ground"] = True
    return want


def merge_control(portal: dict | None, override: dict | None) -> dict:
    """The controller's view of the overrides: the admin page's ``control.json`` (extend,
    session) and the owner's ``override.json`` from ``c2o up/down/schedule pause`` (up, down,
    paused). Two files, so neither writer overwrites the other."""
    out = {k: v for k, v in (portal or {}).items() if k in ("extend", "session")}
    out.update({k: v for k, v in (override or {}).items() if k in ("up", "down", "paused")})
    return out


def _change_points(placed, at: datetime, control: dict, horizon: timedelta) -> list[datetime]:
    pts = set()
    for vm in VMS:
        for s, e in windows(placed, vm):
            pts.update((s, e))
    for k in ("extend", "up", "down"):
        u = _until(control.get(k))
        if u:
            pts.add(u)
    return sorted(p for p in pts if at < p <= at + horizon)


def plan(placed, at: datetime, control: dict, *, sim_mode: str = "cloud", voice: bool = True,
         horizon: timedelta = timedelta(days=40)) -> dict:
    """Now and the next changes: ``{"wanted": {...}, "next_change": {"at", "wanted"} | None,
    "ground_off_at": datetime | None, "next_on_at": datetime | None}``."""
    now_w = wanted_at(placed, at, control, sim_mode=sim_mode, voice=voice)
    next_change = None
    ground_off = next_on = None
    for p in _change_points(placed, at, control, horizon):
        w = wanted_at(placed, p, control, sim_mode=sim_mode, voice=voice)
        if next_change is None and w != now_w:
            next_change = {"at": p, "wanted": w}
        if now_w["ground"] and ground_off is None and not w["ground"]:
            ground_off = p
        if not now_w["ground"] and next_on is None and w["ground"]:
            next_on = p
        if next_change and (ground_off or not now_w["ground"]) and (next_on or now_w["ground"]):
            break
    return {"wanted": now_w, "next_change": next_change, "ground_off_at": ground_off, "next_on_at": next_on}


def _planned_off(placed, at: datetime, vm: str, control: dict) -> datetime | None:
    """When ``vm`` was last due to stop at or before ``at`` (the end of its latest window, or
    the end of an override that kept it on)."""
    ends = [e for s, e in windows(placed, vm) if e <= at]
    for k in ("extend", "up"):
        u = _until(control.get(k))
        if u and u <= at:
            ends.append(u)
    return max(ends) if ends else None


def decide(placed, at: datetime, control: dict, actual: dict[str, str], *, sim_mode: str = "cloud",
           voice: bool = True) -> dict:
    """One controller run. ``actual``: {vm: Compute Engine status or "NONE"}.

    Returns ``{"at", "paused", "wanted", "actual", "actions": [[vm, "start"|"stop"]],
    "warnings": [{code, vm, at?, until?}], "next_change", "reason"}``."""
    control = control or {}
    p = plan(placed, at, control, sim_mode=sim_mode, voice=voice)
    want = dict(p["wanted"])
    warnings = []
    down_on = (_until(control.get("down")) is not None and at < _until(control.get("down"))
               and not (control.get("down") or {}).get("vms"))
    if not down_on and _session_running(control, at):
        for vm in VMS:
            if want[vm] or actual.get(vm) not in ON_STATES:
                continue
            off = _planned_off(placed, at, vm, control)
            if off is None:
                continue
            if at < off + HOLD_MAX:
                want[vm] = True
                warnings.append({"code": "held-session", "vm": vm, "until": tz.utc_iso(off + HOLD_MAX)})
            else:
                warnings.append({"code": "hold-expired", "vm": vm})
        if want["sim"] or want["voice"]:
            want["ground"] = True
    actions = []
    if not control.get("paused"):
        for vm in VMS:
            st = actual.get(vm, "NONE")
            if st == "NONE":
                continue
            if want[vm] and st in OFF_STATES:
                actions.append([vm, "start"])
            elif not want[vm] and st in ON_STATES:
                actions.append([vm, "stop"])
    for vm in VMS:
        if want[vm] and actual.get(vm) in ON_STATES:
            off = p["ground_off_at"] if vm == "ground" else None
            nc = p["next_change"]
            if nc and not nc["wanted"][vm]:
                off = nc["at"]
            if off is not None and off - at <= WARN_BEFORE and not any(w["vm"] == vm for w in warnings):
                warnings.append({"code": "stopping-soon", "vm": vm, "at": tz.utc_iso(off)})
    nc = p["next_change"]
    reason = ("paused" if control.get("paused") else "down" if down_on
              else "timetable" if any(p["wanted"].values()) or not any(want.values()) else "hold")
    return {
        "at": tz.utc_iso(at), "paused": bool(control.get("paused")), "wanted": {k: "on" if v else "off" for k, v in want.items()},
        "actual": dict(actual), "actions": actions, "warnings": warnings, "reason": reason,
        "next_change": ({"at": tz.utc_iso(nc["at"]), "wanted": {k: "on" if v else "off" for k, v in nc["wanted"].items()}}
                        if nc else None),
        "next_on": tz.utc_iso(p["next_on_at"]) if p["next_on_at"] else None,
    }


# ── costs ──────────────────────────────────────────────────────────────

#: List prices in USD, Toronto (deploy/gcp/README §12 and "Voice loops", retrieved 2026-10-30/11-02).
RATES = {"ground": 0.0738 + 0.0014, "sim": 0.0738 + 0.0014, "voice": 0.0184 + 0.005}
#: Billed whether the VMs run or not, USD a month: LB rules 18.25, Cloud Armor 7, NAT IP 3.65,
#: disks 2 x 30 GB + 10 GB 7.70, voice IP reserved while stopped ~7.30, public site ~0.30.
FIXED_USD_MONTH = 18.25 + 7.0 + 3.65 + 7.70 + 7.30 + 0.30
USD_CAD = 1.39


def hours(placed, vm: str, start: datetime | None = None, end: datetime | None = None) -> float:
    tot = 0.0
    for s, e in windows(placed, vm):
        s2, e2 = max(s, start) if start else s, min(e, end) if end else e
        if e2 > s2:
            tot += (e2 - s2).total_seconds() / 3600
    return tot


def cost_estimate(placed, *, sim_mode: str = "cloud", voice: bool = True) -> dict:
    """VM hours and a rough cost per calendar month of the timetable, in CAD."""
    if not placed:
        return {"months": [], "total_cad": 0.0, "fixed_cad_month": round(FIXED_USD_MONTH * USD_CAD, 2)}
    first = min(p.start for p in placed).date().replace(day=1)
    last = max(p.end for p in placed).date()
    months, d = [], first
    while d <= last:
        nd = (d.replace(day=28) + timedelta(days=4)).replace(day=1)
        a = datetime(d.year, d.month, 1, tzinfo=timezone.utc)
        b = datetime(nd.year, nd.month, 1, tzinfo=timezone.utc)
        h = {vm: hours(placed, vm, a, b) for vm in VMS}
        if sim_mode != "cloud":
            h["sim"] = 0.0
        if not voice:
            h["voice"] = 0.0
        vm_usd = sum(h[vm] * RATES[vm] for vm in VMS)
        months.append({"month": d.strftime("%Y-%m"), "hours": {k: round(v, 1) for k, v in h.items()},
                       "vms_cad": round(vm_usd * USD_CAD, 2),
                       "total_cad": round((vm_usd + FIXED_USD_MONTH) * USD_CAD, 2)})
        d = nd
    return {"months": months, "total_cad": round(sum(m["total_cad"] for m in months), 2),
            "fixed_cad_month": round(FIXED_USD_MONTH * USD_CAD, 2),
            "always_on_vms_cad_month": round(sum(RATES.values()) * 730 * USD_CAD, 2)}


# ── the "asleep" page ─────────────────────────────────────────────────

_DAYS_EN = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
_DAYS_FR = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")
_MONTHS_EN = ("January", "February", "March", "April", "May", "June", "July", "August", "September",
              "October", "November", "December")
_MONTHS_FR = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
              "octobre", "novembre", "décembre")
KIND_TEXT = {"class": ("class", "cours"), "open-lab": ("open lab", "atelier libre"),
             "sim": ("simulator session", "séance au simulateur")}


def when_text(start: datetime, end: datetime, lang: str) -> str:
    if lang == "fr":
        return (f"{_DAYS_FR[start.weekday()]} {start.day}{'er' if start.day == 1 else ''} "
                f"{_MONTHS_FR[start.month - 1]}, de {start:%H} h {start:%M} à {end:%H} h {end:%M} (heure de Toronto)")
    return (f"{_DAYS_EN[start.weekday()]} {start.day} {_MONTHS_EN[start.month - 1]}, "
            f"{start:%H:%M} to {end:%H:%M} (Toronto time)")


ASLEEP_CSS = """body{font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;background:#0f1115;color:#e8eaed}
main{max-width:40rem;margin:0 auto;padding:3rem 1.25rem}
h1{font-size:1.5rem;margin:0 0 1rem}section+section{margin-top:2.5rem;padding-top:2rem;border-top:1px solid #3a3f4b}
a{color:#8ab4f8}p{margin:.5rem 0}.next{font-weight:600}.staff{font-size:.875rem;margin-top:1.25rem}
@media (prefers-color-scheme:light){body{background:#fff;color:#1b1d22}a{color:#1a56c4}section+section{border-color:#c9ccd3}}
"""


def asleep_html(next_slot: tuple[datetime, datetime, str] | None, *, site: str, contact: str,
                wake_url: str | None = None) -> str:
    """The plain page shown on the signed-in hosts while every VM is off. No script, no inline
    style (the site's Content-Security-Policy), English then French."""
    e = escape
    parts = []
    for lang in ("en", "fr"):
        if lang == "en":
            h, intro = "The platform is asleep", "The design tool, the engineering tools and the simulator run only during timetabled sessions."
            nxt = (f'<p>Next session: <span class="next">{e(when_text(next_slot[0], next_slot[1], "en"))}</span>, '
                   f'{e(KIND_TEXT.get(next_slot[2], ("session",))[0])}. Try again then.</p>' if next_slot
                   else "<p>No session is planned at the moment.</p>")
            more = (f'<p>The open material (books, documentation, videos and the worked example) is at '
                    f'<a href="https://{e(site)}/">{e(site)}</a>.</p>'
                    f'<p>To use the platform outside a session, contact Franz Newland at '
                    f'<a href="mailto:{e(contact)}">{e(contact)}</a>.</p>')
        else:
            h, intro = "La plateforme est en veille", "L’outil de conception, les outils d’ingénierie et le simulateur ne fonctionnent que pendant les séances prévues au planning."
            nxt = (f'<p>Prochaine séance : <span class="next">{e(when_text(next_slot[0], next_slot[1], "fr"))}</span>, '
                   f'{e(KIND_TEXT.get(next_slot[2], ("", "séance"))[1])}. Revenez à ce moment-là.</p>' if next_slot
                   else "<p>Aucune séance n’est prévue pour le moment.</p>")
            more = (f'<p>Le matériel ouvert (livres, documentation, vidéos et exemple traité) est sur '
                    f'<a href="https://{e(site)}/">{e(site)}</a>.</p>'
                    f'<p>Pour utiliser la plateforme en dehors d’une séance, écrivez à Franz Newland : '
                    f'<a href="mailto:{e(contact)}">{e(contact)}</a>.</p>')
        if wake_url:   # sign-in and a named account are needed past this link (the wake page)
            more += (f'<p class="staff"><a href="{e(wake_url)}">'
                     f'{"Course staff: start the platform" if lang == "en" else "Équipe du cours : démarrer la plateforme"}</a></p>')
        parts.append(f'<section lang="{lang}"><h1>{h}</h1><p>{intro}</p>{nxt}{more}</section>')
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex\"><title>C2O: asleep / en veille</title>"
            "<link rel=\"stylesheet\" href=\"/asleep/asleep.css\"></head>"
            f"<body><main>{''.join(parts)}</main></body></html>\n")


def next_public_slot(placed, at: datetime) -> tuple[datetime, datetime, str] | None:
    """The next slot open to students (not instructor preparation), for the asleep page."""
    for p in placed:
        if p.start > at and p.slot.get("audience") != "instructors" and not p.slot.get("draft"):
            return p.start, p.end, p.slot.get("kind", "class")
    return None


def term_days(placed) -> tuple[date, date] | None:
    if not placed:
        return None
    return min(p.start for p in placed).date(), max(p.end for p in placed).date()
