#!/usr/bin/env python3
"""The Python side of ``c2o users import BATCH.json``, ``c2o class sync`` and ``c2o schedule``.

Standard library only (it runs on the owner's Mac with the system python3). The schedule
commands import ``sim/tools/c2o_registry`` from this checkout, so the Mac computes exactly what
the controller computes.

    registry_cli.py batch-to-csv BATCH KEYFILE DOMAIN OUT.csv OUT.langs [--unsigned]
    registry_cli.py sheet PASSWORDS.tsv LANGS HOST_APP OUT.html
    registry_cli.py snapshot DIR CAP DOMAIN OUT.json
    registry_cli.py override up|down|pause|resume  CURRENT.json TIMETABLE.json [--for 3h] [--sim] [--vms sim]
    registry_cli.py show TIMETABLE.json STATUS.json OVERRIDE.json CONTROL.json [--sim-mode cloud] [--voice yes]
    registry_cli.py busy TIMETABLE.json [--within 45m]   exit 3 if a slot is on now or starts within the time
"""
from __future__ import annotations

import base64
import csv
import glob
import hashlib
import hmac
import html
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "sim" / "tools"))


def die(msg: str, code: int = 2):
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(code)


# ── batches ───────────────────────────────────────────────────────────
def canonical(batch: dict) -> bytes:
    """Must match sim/tools/c2o_registry/batches.py canonical()."""
    body = {k: v for k, v in batch.items() if k != "sig"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def check_batch(batch: dict, key: bytes | None, domain: str, *, unsigned_ok: bool = False) -> list[dict]:
    if not isinstance(batch, dict) or batch.get("c2o_registry") != 1 or batch.get("kind") != "batch":
        die("This is not a C2O account batch (made on the admin page, Accounts).")
    sig = str(batch.get("sig") or "")
    if sig == "unsigned" or not key:
        if not unsigned_ok:
            die("The batch is not signed (or no key was found). Download it again from the admin page, "
                "or add --unsigned if you made it yourself on a laptop.")
    else:
        mac = hmac.new(key, canonical(batch), hashlib.sha256).digest()
        want = "hmac-sha256:" + base64.urlsafe_b64encode(mac).decode().rstrip("=")
        if not hmac.compare_digest(sig, want):
            die("The batch's signature does not match: it was changed after the admin page made it, "
                "or it comes from another deployment. Nothing was done.")
    if batch.get("domain") != domain:
        die(f"The batch is for {batch.get('domain')!r}, this deployment is {domain!r}.")
    out, seen = [], set()
    for a in batch.get("accounts") or []:
        acct = str(a.get("account") or "").lower()
        local, _, dom = acct.partition("@")
        if dom != domain or not re.fullmatch(r"[a-z0-9](?:[a-z0-9.-]{0,62}[a-z0-9])?", local) or ".." in local:
            die(f"Refused: {acct!r} is not a valid @{domain} account name.")
        if a.get("role") != "student":
            die(f"Refused: {acct} asks for the role {a.get('role')!r}; a batch only makes student accounts.")
        if set(a) - {"account", "given", "family", "lang", "role"}:
            die(f"Refused: {acct} carries unexpected fields.")
        given, family = str(a.get("given") or "").strip(), str(a.get("family") or "").strip()
        if not given or not family or any(c in given + family for c in "\t\n\r"):
            die(f"Refused: {acct} needs a given and a family name without tabs or line breaks.")
        if acct in seen:
            die(f"Refused: {acct} is in the batch twice.")
        seen.add(acct)
        out.append({"account": acct, "given": given[:60], "family": family[:60],
                    "lang": "fr" if a.get("lang") == "fr" else "en"})
    if not out:
        die("The batch is empty.")
    return out


def cmd_batch_to_csv(a: list[str]) -> None:
    batch_f, key_f, domain, out_csv, out_langs = a[:5]
    unsigned_ok = "--unsigned" in a
    key = Path(key_f).read_text(encoding="utf-8").strip().encode() if key_f != "-" and Path(key_f).is_file() else b""
    batch = json.loads(Path(batch_f).read_text(encoding="utf-8"))
    rows = check_batch(batch, key if len(key) >= 32 else None, domain, unsigned_ok=unsigned_ok)
    for f in (out_csv, out_langs):
        fd = os.open(f, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        os.close(fd)
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["email", "first", "last", "role"])
        for r in rows:
            w.writerow([r["account"], r["given"], r["family"], "student"])
    with open(out_langs, "w", encoding="utf-8") as fh:
        for r in rows:
            fh.write(f"{r['account']}\t{r['lang']}\n")
    print(f"{batch.get('id')}\t{batch.get('class')}\t{len(rows)}")


# ── the hand-out sheet ────────────────────────────────────────────────
SLIP = {
    "en": {"h": "Your C2O account", "acct": "Account", "pw": "First password",
           "steps": ["Open {app} and sign in with the account and the first password.",
                     "Choose your own password (Google asks at once).",
                     "Set up 2-step verification: an authenticator app or a passkey. Text messages are not accepted.",
                     "Print or save your backup codes (Google account, Security, 2-Step Verification)."],
           "keep": "This slip is the only copy of the first password. It stops working once you choose your own."},
    "fr": {"h": "Votre compte C2O", "acct": "Compte", "pw": "Premier mot de passe",
           "steps": ["Ouvrez {app} et connectez-vous avec le compte et le premier mot de passe.",
                     "Choisissez votre propre mot de passe (Google le demande tout de suite).",
                     "Configurez la validation en deux étapes : une application d’authentification ou une clé d’accès. Les SMS ne sont pas acceptés.",
                     "Imprimez ou enregistrez vos codes de secours (compte Google, Sécurité, Validation en deux étapes)."],
           "keep": "Ce coupon est le seul exemplaire du premier mot de passe. Il cesse de fonctionner dès que vous choisissez le vôtre."},
}
# Two slips to a Letter page, with a dashed border to cut along.
SHEET_CSS = """@page{size:letter;margin:9mm 12mm}body{font:10pt/1.25 system-ui,-apple-system,"Segoe UI",sans-serif;color:#000;margin:0}
.slip{border:1px dashed #555;padding:5mm 7mm;margin:0 0 4mm;height:118mm;box-sizing:border-box;overflow:hidden;break-inside:avoid;page-break-inside:avoid}
h2{font-size:12pt;margin:0 0 1.5mm}p{margin:0 0 1.5mm}.kv{display:grid;grid-template-columns:auto 1fr;gap:.6mm 4mm;margin:0 0 2mm}
.kv dt{font-weight:600}.kv dd{margin:0;font-family:ui-monospace,Menlo,Consolas,monospace;font-size:11.5pt}
ol{margin:0 0 1.5mm 5mm;padding:0}.other{border-top:1px solid #aaa;margin-top:2.5mm;padding-top:2mm;font-size:9pt}
.other h2{font-size:10pt}.other .kv dd{font-size:10.5pt}.keep{font-size:8.5pt;margin:1.5mm 0 0}.name{font-weight:600}
@media screen{body{max-width:190mm;margin:10mm auto}}"""


def _slip_part(lang: str, name: str, acct: str, pw: str, app: str, *, main: bool) -> str:
    s, e = SLIP[lang], html.escape
    steps = "".join(f"<li>{e(x.format(app=app))}</li>" for x in s["steps"])
    cls = "" if main else ' class="other"'
    return (f'<div lang="{lang}"{cls}><h2>{e(name)}</h2><p>{e(s["h"])}</p>'
            f'<dl class="kv"><dt>{e(s["acct"])}</dt><dd>{e(acct)}</dd><dt>{e(s["pw"])}</dt><dd>{e(pw)}</dd></dl>'
            f'<ol>{steps}</ol><p class="keep">{e(s["keep"])}</p></div>')


def cmd_sheet(a: list[str]) -> None:
    tsv, langs_f, host_app, out = a[:4]
    langs = dict(line.rstrip("\n").split("\t", 1) for line in open(langs_f, encoding="utf-8") if "\t" in line)
    slips = []
    for line in open(tsv, encoding="utf-8"):
        parts = line.rstrip("\n").split("\t")
        if len(parts) != 4:
            continue
        acct, given, family, pw = parts
        lang = langs.get(acct, "en")
        other = "en" if lang == "fr" else "fr"
        name = f"{given} {family}"
        app = f"https://{host_app}"
        slips.append(f'<section class="slip">{_slip_part(lang, name, acct, pw, app, main=True)}'
                     f'{_slip_part(other, name, acct, pw, app, main=False)}</section>')
    doc = ("<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"robots\" content=\"noindex\">"
           "<title>C2O accounts / comptes C2O</title><style>" + SHEET_CSS + "</style></head><body>"
           + "".join(slips) + "</body></html>")
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(doc)
    print(len(slips))


# ── directory snapshot for the registry ───────────────────────────────
def _pages(d: str, prefix: str, key: str) -> list:
    out = []
    for f in sorted(glob.glob(os.path.join(d, prefix + ".*")), key=lambda p: int(p.rsplit(".", 1)[1])):
        out += json.load(open(f)).get(key, [])
    return out


def cmd_snapshot(a: list[str]) -> None:
    d, cap, domain, out = a[:4]
    users = _pages(d, "users", "users")
    stu = {m.get("email", "").lower() for m in _pages(d, "stu", "members")}
    ins = {m.get("email", "").lower() for m in _pages(d, "ins", "members")}
    accts = {}
    for u in users:
        e = str(u.get("primaryEmail", "")).lower()
        if not e.endswith("@" + domain):
            continue
        last = u.get("lastLoginTime") or None
        if last and last.startswith("1970"):
            last = None
        accts[e] = {"suspended": bool(u.get("suspended")), "twosv": bool(u.get("isEnrolledIn2Sv")),
                    "twosv_enforced": bool(u.get("isEnforcedIn2Sv")), "created": u.get("creationTime"),
                    "last_login": last, "admin": bool(u.get("isAdmin")),
                    "group": "instructor" if e in ins else ("student" if e in stu else None)}
    doc = {"c2o_registry": 1, "kind": "accounts",
           "read_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "cap": int(cap), "count": len(accts), "accounts": accts}
    fd = os.open(out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1)
    print(f"{len(accts)}\t{sum(1 for v in accts.values() if v['twosv'])}\t{sum(1 for v in accts.values() if v['suspended'])}")


# ── schedule overrides and the plan ───────────────────────────────────
def _dur(s: str) -> timedelta:
    m = re.fullmatch(r"(\d+)\s*([hm]?)", s.strip().lower())
    if not m:
        die(f"--for {s!r}: a duration like 3h or 90m")
    n = int(m.group(1))
    return timedelta(minutes=n) if m.group(2) == "m" else timedelta(hours=n)


def _load(f: str) -> dict:
    try:
        return json.loads(Path(f).read_text(encoding="utf-8")) or {}
    except (OSError, ValueError):
        return {}


def cmd_override(a: list[str]) -> None:
    from c2o_registry import controller, timetable, tz
    what, cur_f, tt_f = a[:3]
    opts = a[3:]
    cur = {k: v for k, v in _load(cur_f).items() if k in ("up", "down", "paused")}
    tt = _load(tt_f)
    now = tz.now_utc()
    by = os.environ.get("C2O_BY", "c2o")
    dur = _dur(opts[opts.index("--for") + 1]) if "--for" in opts else None
    if what == "up":
        cur.pop("down", None)
        cur["up"] = {"until": tz.utc_iso(now + (dur or timedelta(hours=3))), "sim": "--sim" in opts, "by": by}
    elif what == "down":
        cur.pop("up", None)
        if dur is not None:
            until = now + dur
        else:
            ps = timetable.placed(tt.get("slots") or [], tz.zone(tt.get("time_zone")))
            p = controller.plan(ps, now, controller.merge_control({}, {}))
            # off until the current window would have ended; the next slot starts as planned
            until = p["ground_off_at"] or (now + timedelta(minutes=10))
        entry = {"until": tz.utc_iso(until), "by": by}
        if "--vms" in opts:
            entry["vms"] = opts[opts.index("--vms") + 1].split(",")
        cur["down"] = entry
    elif what == "pause":
        cur["paused"] = True
    elif what == "resume":
        cur.pop("paused", None)
    else:
        die("override: up, down, pause or resume")
    print(json.dumps({"c2o_registry": 1, "kind": "override", **cur}))


def cmd_show(a: list[str]) -> None:
    from c2o_registry import controller, timetable, tz
    tt, status, ovr, ctl = (_load(f) for f in a[:4])
    sim_mode = a[a.index("--sim-mode") + 1] if "--sim-mode" in a else "cloud"
    voice = (a[a.index("--voice") + 1] if "--voice" in a else "yes") == "yes"
    zone = tz.zone(tt.get("time_zone"))
    ps = timetable.placed(tt.get("slots") or [], zone)
    now = tz.now_utc()
    control = controller.merge_control(ctl, ovr)
    p = controller.plan(ps, now, control, sim_mode=sim_mode, voice=voice)
    loc = lambda d: d.astimezone(zone).strftime("%a %d %b %H:%M")  # noqa: E731
    print(f"    Timetable: {len(ps)} slots (revision {tt.get('rev', '?')}), times in {tt.get('time_zone') or tz.DEFAULT_TZ}")
    print("    Wanted now: " + ", ".join(f"{k} {'on' if v else 'off'}" for k, v in p["wanted"].items()))
    for k in ("up", "down", "extend"):
        if control.get(k):
            print(f"    Override {k}: until {loc(tz.parse(control[k]['until']))}"
                  + (f" ({', '.join(control[k]['vms'])})" if control[k].get("vms") else ""))
    if control.get("paused"):
        print("    PAUSED: the controller starts and stops nothing (c2o schedule resume)")
    if status:
        print(f"    Controller last ran {loc(tz.parse(status['at']))}; saw "
              + ", ".join(f"{k} {v}" for k, v in (status.get("actual") or {}).items()))
        for w in status.get("warnings") or []:
            print(f"    ! {w.get('vm')}: {w.get('code')} {w.get('until') or w.get('at') or w.get('detail') or ''}")
    else:
        print("    The controller has not reported yet (c2o schedule deploy, then wait 5 minutes).")
    print("    Next windows (VMs start 15 min before a slot, stop 10 min after the last slot of a run):")
    shown = 0
    for s, e in controller.windows(ps, "ground"):
        if e < now:
            continue
        sims = [w for w in controller.windows(ps, "sim") if w[0] < e and w[1] > s]
        print(f"      {loc(s)} to {e.astimezone(zone):%H:%M}" + ("   with the simulator" if sims and sim_mode == "cloud" else ""))
        shown += 1
        if shown >= 8:
            break
    if not shown:
        print("      none")
    c = controller.cost_estimate(ps, sim_mode=sim_mode, voice=voice)
    print("    Cost estimate (CAD, rough list prices; fixed costs about CAD %.0f a month):" % c["fixed_cad_month"])
    for m in c["months"]:
        h = m["hours"]
        print(f"      {m['month']}: VMs {h['ground']:.0f} h ground, {h['sim']:.0f} h simulator, {h['voice']:.0f} h voice"
              f" = CAD {m['vms_cad']:.2f}; with fixed costs CAD {m['total_cad']:.2f}")
    if c["months"]:
        print(f"      Whole timetable: CAD {c['total_cad']:.2f}. Around the clock the VMs alone would add about "
              f"CAD {c['always_on_vms_cad_month']:.0f} a month.")


def cmd_busy(a: list[str]) -> None:
    """``c2o breakpoints build`` takes the simulator VM's CPUs for about 25 minutes: refuse when a
    slot (not a draft) is on now or starts within ``--within`` (default 45 minutes)."""
    from c2o_registry import timetable, tz
    tt = _load(a[0]) if a else {}
    within = _dur(a[a.index("--within") + 1]) if "--within" in a else timedelta(minutes=45)
    zone = tz.zone(tt.get("time_zone"))
    now = tz.now_utc()
    for p in timetable.placed(tt.get("slots") or [], zone, drafts=False):
        if p.start <= now + within and p.end > now:
            when = p.start.astimezone(zone).strftime("%a %d %b %H:%M")
            title = (p.slot.get("title") or {}).get("en") or p.id
            print(f"{p.id} ({title}) at {when}")
            sys.exit(3)
    print("free")


def main() -> None:
    if len(sys.argv) < 2:
        die(__doc__)
    cmd, args = sys.argv[1], sys.argv[2:]
    {"batch-to-csv": cmd_batch_to_csv, "sheet": cmd_sheet, "snapshot": cmd_snapshot,
     "override": cmd_override, "show": cmd_show, "busy": cmd_busy}.get(cmd, lambda _a: die(__doc__))(args)


if __name__ == "__main__":
    main()
