"""Account batches: what the admin page hands to ``c2o users import`` on the owner's computer.

The ground VM holds no Google admin credential (CLASS_REGISTRY.md §3.4, deploy/gcp/README
"Class accounts"). It prepares a list of accounts to create; the owner downloads it, and
``c2o users import BATCH.json`` creates the accounts from his computer with his own admin
sign-in, after a dry run. The batch is signed with HMAC-SHA256 (key: Secret Manager
``c2o-registry-batch-key``, given to the welcome page as ``SMO_REGISTRY_BATCH_KEY``), so the
command can tell a batch made by the admin page from a file edited afterwards. It holds names
(Google needs them) and no contact address and no password.

The same canonical form is computed by the Python inside ``deploy/gcp/c2o`` (a test checks that
the two agree).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets

from . import tz

PREFIX = "hmac-sha256:"


def key() -> bytes | None:
    k = os.environ.get("SMO_REGISTRY_BATCH_KEY", "").strip()
    return k.encode() if len(k) >= 32 else None


def canonical(batch: dict) -> bytes:
    body = {k: v for k, v in batch.items() if k != "sig"}
    return json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sign(batch: dict, k: bytes | None) -> dict:
    out = dict(batch)
    if k is None:
        out["sig"] = "unsigned"
        return out
    mac = hmac.new(k, canonical(out), hashlib.sha256).digest()
    out["sig"] = PREFIX + base64.urlsafe_b64encode(mac).decode().rstrip("=")
    return out


def verify(batch: dict, k: bytes) -> bool:
    sig = str(batch.get("sig") or "")
    if not sig.startswith(PREFIX):
        return False
    mac = hmac.new(k, canonical(batch), hashlib.sha256).digest()
    want = PREFIX + base64.urlsafe_b64encode(mac).decode().rstrip("=")
    return hmac.compare_digest(sig, want)


def new_id(now=None) -> str:
    now = now or tz.now_utc()
    return f"b-{now:%Y%m%d-%H%M}-{secrets.token_hex(2)}"


def build(cls: dict, people: list[dict], *, domain: str, made_by: str, now=None) -> dict:
    now = now or tz.now_utc()
    return {
        "c2o_registry": 1, "kind": "batch", "id": new_id(now), "class": cls["id"], "domain": domain,
        "made_at": tz.utc_iso(now), "made_by": made_by,
        "accounts": [{"account": p["account"], "given": p["given"], "family": p["family"],
                      "lang": p.get("lang", "en"), "role": "student"} for p in people],
    }
