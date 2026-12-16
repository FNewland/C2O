"""C2O timetable controller: a Cloud Run function called every 5 minutes by Cloud Scheduler.

It keeps the VMs in step with the timetable (README "Timetable controller"):

1. reads ``timetable.json`` and ``control.json`` (written by the welcome page on the ground VM)
   and ``override.json`` (written by ``c2o up``, ``c2o down``, ``c2o schedule pause``) from the
   control bucket in Toronto;
2. asks Compute Engine for the state of the ground, simulator and voice VMs;
3. decides with ``c2o_registry.controller.decide`` (the same code the tests run with a fake
   clock) and starts or stops only what differs;
4. writes ``status.json`` to the control bucket, and the "asleep" page (``asleep/index.html``)
   into the public site's bucket, which the load balancer shows on the signed-in hosts while
   their VMs are off.

Everything it needs comes from environment variables set at deploy time (common.sh
``deploy_controller``). It uses only the standard library and the metadata server's token.
``c2o_registry/`` is copied next to this file when it is deployed.

The same function serves the wake page (README "Wake page"): ``https://app.<domain>/wake``,
reached only through the load balancer and Google sign-in (IAP), for the accounts named in
``C2O_WAKE_USERS``. It writes the same ``override.json`` entry as ``c2o up --for`` and runs the
controller at once, so the platform can be started from a browser while every VM is off.

Local use (no Google): ``python3 main.py --dry-run --timetable t.json [--control c.json]
[--actual ground=RUNNING,sim=TERMINATED] [--now 2027-03-22T21:40:00Z]`` prints the decision.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
import sys
import time
from datetime import timedelta
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Deployed, this file sits at /workspace/main.py with c2o_registry/ beside it: HERE has too few
# parents for the repository layout, so that candidate is only tried when it exists.
_repo_tools = [HERE.parents[2] / "sim" / "tools"] if len(HERE.parents) > 2 else []
for cand in (HERE, *_repo_tools):
    if (cand / "c2o_registry").is_dir() and str(cand) not in sys.path:
        sys.path.insert(0, str(cand))
        break

from c2o_registry import controller, timetable, tz  # noqa: E402

MD = "http://metadata.google.internal/computeMetadata/v1"
VERSION = 1


def cfg_from_env(env=None) -> dict:
    env = os.environ if env is None else env
    return {
        "project": env.get("C2O_PROJECT", ""), "zone": env.get("C2O_ZONE", ""),
        "vms": {"ground": env.get("C2O_VM_GROUND", "c2o-ground-vm"), "sim": env.get("C2O_VM_SIM", "c2o-sim-vm"),
                "voice": env.get("C2O_VM_VOICE", "c2o-voice-vm")},
        "control_bucket": env.get("C2O_CONTROL_BUCKET", ""), "site_bucket": env.get("C2O_SITE_BUCKET", ""),
        "sim_mode": env.get("C2O_SIM_MODE", "cloud"), "voice": env.get("C2O_VOICE", "yes") == "yes",
        "domain": env.get("C2O_DOMAIN", "c2o.live"), "contact": env.get("C2O_CONTACT", "franz.newland@gmail.com"),
        # The wake page: off unless all three are set (setup.sh sets them when WAKE_USERS is not empty).
        "wake_users": [u.strip().lower() for u in env.get("C2O_WAKE_USERS", "").replace(";", " ").split() if u.strip()],
        "wake_audience": env.get("C2O_WAKE_AUDIENCE", ""), "wake_origin": env.get("C2O_WAKE_ORIGIN", ""),
    }


class GoogleIO:
    """Compute Engine and Cloud Storage over REST with the function's own service account."""

    def __init__(self, cfg: dict):
        self.cfg = cfg
        self._tok = None

    def _token(self) -> str:
        if self._tok is None:
            req = urllib.request.Request(f"{MD}/instance/service-accounts/default/token",
                                         headers={"Metadata-Flavor": "Google"})
            with urllib.request.urlopen(req, timeout=10) as r:
                self._tok = json.load(r)["access_token"]
        return self._tok

    def _call(self, method: str, url: str, data: bytes | None = None, ctype: str = "application/json",
              extra: dict | None = None):
        h = {"Authorization": f"Bearer {self._token()}", **(extra or {})}
        if data is not None:
            h["Content-Type"] = ctype
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def _inst(self, name: str) -> str:
        c = self.cfg
        return (f"https://compute.googleapis.com/compute/v1/projects/{c['project']}/zones/{c['zone']}"
                f"/instances/{urllib.parse.quote(name)}")

    def status(self, name: str) -> str:
        st, b = self._call("GET", self._inst(name) + "?fields=status")
        if st == 404:
            return "NONE"
        if st != 200:
            raise RuntimeError(f"instances.get {name}: HTTP {st}")
        return json.loads(b).get("status", "UNKNOWN")

    def act(self, name: str, what: str, current: str) -> None:
        verb = "resume" if (what == "start" and current == "SUSPENDED") else what
        st, b = self._call("POST", self._inst(name) + f"/{verb}", b"")
        if st not in (200, 201):
            raise RuntimeError(f"instances.{verb} {name}: HTTP {st} {b[:200]!r}")

    def read(self, bucket: str, name: str) -> dict | None:
        st, b = self._call("GET", f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/"
                                  f"{urllib.parse.quote(name, safe='')}?alt=media")
        if st == 404:
            return None
        if st != 200:
            raise RuntimeError(f"read gs://{bucket}/{name}: HTTP {st}")
        return json.loads(b)

    def write(self, bucket: str, name: str, data: bytes, ctype: str, cache: str = "no-store") -> None:
        url = (f"https://storage.googleapis.com/upload/storage/v1/b/{bucket}/o?uploadType=media&name="
               f"{urllib.parse.quote(name, safe='')}")
        st, b = self._call("POST", url, data, ctype)
        if st not in (200, 201):
            raise RuntimeError(f"write gs://{bucket}/{name}: HTTP {st}")
        meta = json.dumps({"cacheControl": cache}).encode()
        self._call("PATCH", f"https://storage.googleapis.com/storage/v1/b/{bucket}/o/{urllib.parse.quote(name, safe='')}",
                   meta, "application/json")


def run_once(io, now, cfg: dict, *, dry_run: bool = False) -> dict:
    """One controller run. ``io``: status(name), act(name, what, current), read(bucket, name),
    write(bucket, name, bytes, content_type, cache)."""
    warnings = []
    cb = cfg["control_bucket"]
    tt = ctl = ovr = prev = None
    # Each file is read on its own. When one of the three that decide what runs cannot be read
    # (a storage error, a timeout, a damaged file), this run stops nothing: before 2026-12-16 a
    # single failed read left the timetable and every override empty, so the run saw "nothing
    # wanted" and stopped whatever was on. Starts still happen from what could be read.
    hold = False
    got = {}
    for fname in ("timetable.json", "control.json", "override.json", "status.json"):
        try:
            got[fname] = io.read(cb, fname)
        except Exception as e:  # noqa: BLE001
            got[fname] = None
            hold = hold or fname != "status.json"
            warnings.append({"code": "bucket-unreadable", "vm": "-", "detail": f"{fname}: {e}"[:200]})
    tt, ctl, ovr, prev = (got[f] for f in ("timetable.json", "control.json", "override.json", "status.json"))
    for fname, doc in (("timetable.json", tt), ("control.json", ctl), ("override.json", ovr)):
        if doc is not None and not isinstance(doc, dict):
            hold = True
            warnings.append({"code": "bucket-unreadable", "vm": "-", "detail": f"{fname}: not a JSON object"})
    tt, ctl, ovr = (d if isinstance(d, dict) else None for d in (tt, ctl, ovr))
    prev = prev if isinstance(prev, dict) else None
    tt = tt or {"slots": [], "time_zone": tz.DEFAULT_TZ}
    try:
        placed = timetable.placed(tt.get("slots") or [], tz.zone(tt.get("time_zone")))
    except Exception as e:  # noqa: BLE001 -- a bad file must not stop the VMs being managed
        placed = []
        hold = True
        warnings.append({"code": "bad-timetable", "vm": "-", "detail": str(e)[:200]})
    control = controller.merge_control(ctl, ovr)
    actual = {}
    for vm, name in cfg["vms"].items():
        try:
            actual[vm] = io.status(name)
        except Exception as e:  # noqa: BLE001
            actual[vm] = "UNKNOWN"
            warnings.append({"code": "status-failed", "vm": vm, "detail": str(e)[:200]})
    d = controller.decide(placed, now, control, actual, sim_mode=cfg["sim_mode"], voice=cfg["voice"])
    done = []
    for vm, what in d["actions"]:
        if hold and what == "stop":
            done.append([vm, what, "held"])
            warnings.append({"code": "stop-held", "vm": vm, "detail": "the timetable or an override could not be read"})
            continue
        if dry_run:
            done.append([vm, what, "dry-run"])
            continue
        try:
            io.act(cfg["vms"][vm], what, actual.get(vm, ""))
            done.append([vm, what, "ok"])
        except Exception as e:  # noqa: BLE001
            done.append([vm, what, "failed"])
            warnings.append({"code": f"{what}-failed", "vm": vm, "detail": str(e)[:200]})
    asleep_hash = (prev or {}).get("asleep_hash")
    if cfg.get("site_bucket") and not dry_run:
        page = controller.asleep_html(controller.next_public_slot(placed, now), site=cfg["domain"],
                                      contact=cfg["contact"], wake_url=wake_url(cfg)).encode()
        h = hashlib.sha256(page).hexdigest()[:16]
        if h != asleep_hash:
            try:
                io.write(cfg["site_bucket"], "asleep/index.html", page, "text/html; charset=utf-8", "no-cache")
                io.write(cfg["site_bucket"], "asleep/asleep.css", controller.ASLEEP_CSS.encode(),
                         "text/css; charset=utf-8", "public, max-age=3600")
                asleep_hash = h
            except Exception as e:  # noqa: BLE001
                warnings.append({"code": "asleep-page-failed", "vm": "-", "detail": str(e)[:200]})
    status = {**d, "c2o_registry": 1, "kind": "controller_status", "version": VERSION, "done": done,
              "warnings": d["warnings"] + warnings, "asleep_hash": asleep_hash,
              "slots": len(placed), "timetable_rev": tt.get("rev")}
    if not dry_run:
        try:
            io.write(cb, "status.json", json.dumps(status, ensure_ascii=False).encode(), "application/json")
        except Exception:  # noqa: BLE001
            pass
    return status


# ── the wake page ─────────────────────────────────────────────────────
IAP_KEYS_URL = "https://www.gstatic.com/iap/verify/public_key-jwk"
IAP_ISSUER = "https://cloud.google.com/iap"
WAKE_HOURS = (1, 3)
_iap_keys: dict = {"at": 0.0, "keys": {}}


def wake_enabled(cfg: dict) -> bool:
    return bool(cfg.get("wake_users") and cfg.get("wake_audience") and cfg.get("wake_origin"))


def wake_url(cfg: dict) -> str | None:
    return f"{cfg['wake_origin']}/wake" if wake_enabled(cfg) else None


def _b64(part: str) -> bytes:
    return base64.urlsafe_b64decode(part + "=" * (-len(part) % 4))


def iap_keys(max_age: float = 3600.0) -> dict:
    """Google's public keys for IAP's signed header, by key id (cached for an hour)."""
    if time.time() - _iap_keys["at"] > max_age or not _iap_keys["keys"]:
        with urllib.request.urlopen(IAP_KEYS_URL, timeout=10) as r:
            _iap_keys.update(at=time.time(), keys={k["kid"]: k for k in json.load(r).get("keys", [])})
    return _iap_keys["keys"]


def iap_email(token: str, audience: str, keys: dict, now: float | None = None) -> str:
    """The signed-in e-mail address from IAP's header (X-Goog-IAP-JWT-Assertion), after checking
    its ES256 signature, audience, issuer and times. Raises ValueError when anything is wrong."""
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import encode_dss_signature

    try:
        h64, p64, s64 = token.split(".")
        head, claims, sig = json.loads(_b64(h64)), json.loads(_b64(p64)), _b64(s64)
    except (ValueError, AttributeError) as e:
        raise ValueError("not a signed header") from e
    jwk = keys.get(head.get("kid"))
    if head.get("alg") != "ES256" or not jwk or jwk.get("crv") != "P-256" or len(sig) != 64:
        raise ValueError("unknown key or algorithm")
    pub = ec.EllipticCurvePublicNumbers(int.from_bytes(_b64(jwk["x"]), "big"), int.from_bytes(_b64(jwk["y"]), "big"),
                                        ec.SECP256R1()).public_key()
    der = encode_dss_signature(int.from_bytes(sig[:32], "big"), int.from_bytes(sig[32:], "big"))
    try:
        pub.verify(der, f"{h64}.{p64}".encode(), ec.ECDSA(hashes.SHA256()))
    except InvalidSignature as e:
        raise ValueError("bad signature") from e
    now = time.time() if now is None else now
    if claims.get("aud") != audience or claims.get("iss") != IAP_ISSUER:
        raise ValueError("wrong audience or issuer")
    if not (float(claims.get("iat", 0)) - 60 <= now <= float(claims.get("exp", 0)) + 60):
        raise ValueError("expired")
    email = str(claims.get("email", "")).strip().lower()
    if not email:
        raise ValueError("no e-mail address")
    return email


def wake_override(cur: dict | None, now, *, hours: int, sim: bool, by: str) -> dict:
    """override.json after "wake for N hours": what ``c2o up --for Nh [--sim]`` writes."""
    out = {k: v for k, v in (cur or {}).items() if k in ("up", "down", "paused")}
    out.pop("down", None)
    out["up"] = {"until": tz.utc_iso(now + timedelta(hours=hours)), "sim": bool(sim), "by": by}
    return {"c2o_registry": 1, "kind": "override", **out}


def wake_release(cur: dict | None) -> dict:
    """override.json after "back to the timetable": the wake is dropped, nothing else changes."""
    out = {k: v for k, v in (cur or {}).items() if k in ("down", "paused")}
    return {"c2o_registry": 1, "kind": "override", **out}


WAKE_CSS = """body{font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;margin:0;background:#0f1115;color:#e8eaed}
main{max-width:42rem;margin:0 auto;padding:2.5rem 1.25rem}h1{font-size:1.5rem;margin:0 0 1rem}h2{font-size:1.1rem;margin:2rem 0 .5rem}
table{border-collapse:collapse}td,th{padding:.25rem 1rem .25rem 0;text-align:left}a{color:#8ab4f8}
button{font:inherit;padding:.55rem 1rem;margin:.25rem .5rem .25rem 0;border-radius:6px;border:1px solid #8ab4f8;background:#1a2b4a;color:#e8eaed;cursor:pointer}
button.quiet{background:transparent;border-color:#5f6673}label{display:block;margin:.5rem 0}.note{color:#aab0bb}.msg{padding:.5rem .75rem;border-left:3px solid #8ab4f8;background:#161a22}
@media (prefers-color-scheme:light){body{background:#fff;color:#1b1d22}a{color:#1a56c4}button{background:#e8f0fe;color:#1b1d22;border-color:#1a56c4}
button.quiet{background:transparent;border-color:#8a8f99}.note{color:#555b66}.msg{background:#f2f5fa;border-color:#1a56c4}}
"""
_VM_NAMES = {"ground": "Welcome page, mission control, SpaceCDF and the tools", "sim": "Simulator", "voice": "Voice loops"}
_STATE = {"RUNNING": "on", "PROVISIONING": "starting", "STAGING": "starting", "STOPPING": "stopping",
          "SUSPENDING": "stopping", "TERMINATED": "off", "STOPPED": "off", "SUSPENDED": "off", "NONE": "not created"}


def wake_html(cfg: dict, email: str, now, *, actual: dict, override: dict | None, tt: dict | None,
              message: str = "") -> str:
    e = html.escape
    zone = tz.zone((tt or {}).get("time_zone"))

    def local(t) -> str:
        return t.astimezone(zone).strftime("%H:%M on %A %-d %B")

    rows = "".join(f"<tr><th scope=\"row\">{e(_VM_NAMES[vm])}</th><td>{e(_STATE.get(actual.get(vm, ''), 'unknown'))}</td></tr>"
                   for vm in controller.VMS if vm != "voice" or cfg["voice"])
    up = (override or {}).get("up") or {}
    until = None
    try:
        until = tz.parse(up["until"]) if up.get("until") else None
    except ValueError:
        pass
    if until and now < until:
        held = (f"<p>Kept awake until <strong>{e(local(until))}</strong>"
                f"{', with the simulator' if up.get('sim') else ''}. After that the timetable decides.</p>"
                "<form method=\"post\" action=\"/wake\"><button class=\"quiet\" name=\"do\" value=\"release\">"
                "Back to the timetable now</button></form>")
    else:
        held = "<p>No wake is in force: the timetable decides what runs.</p>"
    nxt = None
    try:
        nxt = controller.next_public_slot(timetable.placed((tt or {}).get("slots") or [], zone), now)
    except Exception:  # noqa: BLE001 -- a bad timetable must not hide the buttons
        pass
    nxt_p = (f"<p class=\"note\">Next timetabled session: {e(controller.when_text(nxt[0], nxt[1], 'en'))}.</p>" if nxt else
             "<p class=\"note\">No timetabled session is planned.</p>")
    paused = ("<p class=\"msg\">The timetable is paused (c2o schedule pause): nothing starts or stops until "
              "<code>c2o schedule resume</code>, and the buttons below have no effect.</p>" if (override or {}).get("paused") else "")
    buttons = "".join(f"<button name=\"hours\" value=\"{h}\">Wake for {h} hour{'s' if h > 1 else ''}</button>" for h in WAKE_HOURS)
    sim_box = ("<label><input type=\"checkbox\" name=\"sim\" value=\"1\"> Start the simulator as well "
               "(needed to build or check breakpoints and to practise a session)</label>" if cfg["sim_mode"] == "cloud" else "")
    msg = f"<p class=\"msg\" role=\"status\">{e(message)}</p>" if message else ""
    app = e(cfg["wake_origin"])
    return ("<!DOCTYPE html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
            "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
            "<meta name=\"robots\" content=\"noindex\"><title>C2O: wake the platform</title>"
            f"<style>{WAKE_CSS}</style></head><body><main><h1>Wake the platform</h1>{msg}{paused}"
            f"<table>{rows}</table>{held}{nxt_p}"
            f"<h2>Start it now</h2><form method=\"post\" action=\"/wake\"><input type=\"hidden\" name=\"do\" value=\"up\">"
            f"{sim_box}{buttons}</form>"
            "<p class=\"note\">The pages answer three to five minutes after a wake. It ends by itself at the time shown; "
            "a timetabled session that is running then carries on.</p>"
            f"<h2>Once it is awake</h2><p><a href=\"{app}/admin\">Today</a> · <a href=\"{app}/teach\">Instructor view</a> · "
            f"<a href=\"{app}/wake\">Refresh this page</a></p>"
            f"<p class=\"note\">Signed in as {e(email)}.</p></main></body></html>\n")


def _resp(body: str, code: int = 200, ctype: str = "text/html; charset=utf-8", extra: dict | None = None):
    return (body, code, {"Content-Type": ctype, "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                         "X-Frame-Options": "DENY", "Referrer-Policy": "same-origin", **(extra or {})})


def wake(request, cfg: dict, io, now, keys=None):
    """GET /wake shows the page; POST /wake wakes (do=up, hours=1|3, sim=1) or releases (do=release).
    Only an address in C2O_WAKE_USERS, proven by IAP's signed header, gets past the first lines."""
    if not wake_enabled(cfg):
        return _resp("Not found\n", 404, "text/plain; charset=utf-8")
    try:
        email = iap_email(request.headers.get("X-Goog-IAP-JWT-Assertion", ""), cfg["wake_audience"],
                          iap_keys() if keys is None else keys)
    except Exception:  # noqa: BLE001 -- whatever is wrong with the header, the answer is the same
        return _resp("Sign in through the load balancer\n", 403, "text/plain; charset=utf-8")
    if email not in cfg["wake_users"]:
        return _resp("This account may not wake the platform\n", 403, "text/plain; charset=utf-8")
    cb = cfg["control_bucket"]
    message = ""
    if request.method == "POST":
        # A form on another site cannot do this with the owner's sign-in cookie.
        if request.headers.get("Origin", "") != cfg["wake_origin"]:
            return _resp("Use the buttons on the wake page\n", 403, "text/plain; charset=utf-8")
        form = request.form
        cur = io.read(cb, "override.json")
        if form.get("do") == "release":
            new = wake_release(cur)
        elif form.get("do") == "up" and form.get("hours") in {str(h) for h in WAKE_HOURS}:
            new = wake_override(cur, now, hours=int(form["hours"]), sim=form.get("sim") == "1" and cfg["sim_mode"] == "cloud",
                                by=f"wake-page:{email}")
        else:
            return _resp("Unknown request\n", 400, "text/plain; charset=utf-8")
        io.write(cb, "override.json", json.dumps(new).encode(), "application/json")
        run_once(io, now, cfg)                      # start (or stop) now, not at the next five-minute run
        return _resp("", 303, extra={"Location": "/wake?done=" + ("release" if form.get("do") == "release" else "up")})
    elif request.method != "GET":
        return _resp("Method not allowed\n", 405, "text/plain; charset=utf-8")
    done = request.args.get("done", "")
    if done == "up":
        message = "Wake recorded. The machines are starting; the pages answer in three to five minutes."
    elif done == "release":
        message = "The wake is dropped. Anything the timetable does not want now is stopping."
    actual = {}
    for vm, name in cfg["vms"].items():
        try:
            actual[vm] = io.status(name)
        except Exception:  # noqa: BLE001
            actual[vm] = "UNKNOWN"
    ovr = tt = None
    try:
        ovr, tt = io.read(cb, "override.json"), io.read(cb, "timetable.json")
    except Exception:  # noqa: BLE001
        message = message or "The control bucket could not be read; the states below may be out of date."
    return _resp(wake_html(cfg, email, now, actual=actual, override=ovr, tt=tt, message=message))


def tick(request=None):
    """The HTTP entry point (Cloud Run functions, functions-framework): Cloud Scheduler's call
    every five minutes, and the wake page under /wake."""
    cfg = cfg_from_env()
    path = getattr(request, "path", "/") or "/"
    if path == "/wake" or path.startswith("/wake/"):
        return wake(request, cfg, GoogleIO(cfg), tz.now_utc())
    status = run_once(GoogleIO(cfg), tz.now_utc(), cfg)
    body = json.dumps({k: status[k] for k in ("at", "wanted", "actual", "done", "warnings", "reason")})
    return (body, 200, {"Content-Type": "application/json", "Cache-Control": "no-store"})


class FileIO:
    """Local dry runs: the bucket is a folder, the VM states are given."""

    def __init__(self, files: dict[str, dict | None], actual: dict[str, str], cfg: dict):
        self.files, self.cfg = files, cfg
        self.by_name = {cfg["vms"][k]: v for k, v in actual.items()}

    def status(self, name):
        return self.by_name.get(name, "NONE")

    def act(self, name, what, current):
        pass

    def read(self, bucket, name):
        return self.files.get(name)

    def write(self, *a, **k):
        pass


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="C2O timetable controller, one dry run")
    ap.add_argument("--dry-run", action="store_true", required=True)
    ap.add_argument("--timetable", required=True)
    ap.add_argument("--control")
    ap.add_argument("--override")
    ap.add_argument("--actual", default="ground=TERMINATED,sim=TERMINATED,voice=TERMINATED")
    ap.add_argument("--now")
    a = ap.parse_args(argv)
    cfg = cfg_from_env()
    cfg["control_bucket"] = "local"
    files = {"timetable.json": json.loads(Path(a.timetable).read_text(encoding="utf-8"))}
    for k, f in (("control.json", a.control), ("override.json", a.override)):
        if f:
            files[k] = json.loads(Path(f).read_text(encoding="utf-8"))
    actual = dict(kv.split("=", 1) for kv in a.actual.split(",") if "=" in kv)
    now = tz.parse(a.now) if a.now else tz.now_utc()
    print(json.dumps(run_once(FileIO(files, actual, cfg), now, cfg, dry_run=True), indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
