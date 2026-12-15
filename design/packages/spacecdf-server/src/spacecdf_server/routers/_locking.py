"""Optimistic locking: one rule and one answer for every write that takes a ``version``.

The rule (API audit 2026-12-14, docs/plan_2027-01/SPACECDF_API_AUDIT_2026-12-14.md):

* ``version`` is optional. A write without it applies to the object as it is now (last writer
  wins); a write with it is checked.
* A stale write that asks for what is already so (a second click on Accept, two people accepting
  the same suggestion) answers 200 with the current object and changes nothing.
* A stale write that would change something answers 409 with :func:`conflict`'s detail::

      {"error": "version_conflict", "code": "version_conflict",
       "message": {"en": ..., "fr": ...},
       "your_version": 3, "current_version": 4, "current_state": {...}}

  plus route extras (``last_change`` on elements). ``detail.error`` is the code the frontend reads;
  ``detail.code`` is there for the readers that look for ``code``.
* The check and the change run under one per-object lock (:func:`object_lock`), so two requests
  with the same version cannot both pass the check while the first is still awaiting its save.
"""
from __future__ import annotations

import asyncio
import contextvars
import weakref
from typing import Any, Iterable

from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder

MESSAGE = {
    "en": "Someone changed this a moment ago. It has been reloaded: check the new value, then make your change again.",
    "fr": "Quelqu’un vient de modifier cet élément. Il a été rechargé : vérifiez la nouvelle valeur, puis refaites votre modification.",
}

_locks: "weakref.WeakValueDictionary[str, asyncio.Lock]" = weakref.WeakValueDictionary()

#: set when a stale write was answered 200 because what it asked for is already so. The
#: ``UnchangedMarker`` middleware turns it into the response header ``X-C2O-Unchanged: 1``, which
#: tells a client that the 200 changed nothing (the logbook's "you just changed" note skips it).
_unchanged: contextvars.ContextVar[bool] = contextvars.ContextVar("c2o_unchanged", default=False)
UNCHANGED_HEADER = "x-c2o-unchanged"


class UnchangedMarker:
    """ASGI middleware, innermost in the stack so it runs in the task of the route."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        token = _unchanged.set(False)

        async def send_marked(message):
            if message["type"] == "http.response.start" and _unchanged.get():
                message = {**message, "headers": [*message.get("headers", []), (UNCHANGED_HEADER.encode(), b"1")]}
            await send(message)
        try:
            await self.app(scope, receive, send_marked)
        finally:
            _unchanged.reset(token)


def object_lock(kind: str, object_id: str) -> asyncio.Lock:
    """The lock of one object (``kind`` names the table, so ids of two tables never share one)."""
    key = f"{kind}:{object_id}"
    lock = _locks.get(key)
    if lock is None:
        lock = asyncio.Lock()
        _locks[key] = lock
    return lock


def parse_version(raw: Any) -> int | None:
    """``version`` from a free-form body: None when absent, else an int (422 when it is not one)."""
    if raw is None:
        return None
    if isinstance(raw, bool):
        raise HTTPException(422, {"error": "bad_input", "code": "bad_input", "message": "version must be an integer"})
    try:
        return int(raw)
    except (TypeError, ValueError):
        raise HTTPException(422, {"error": "bad_input", "code": "bad_input",
                                  "message": "version must be an integer"}) from None


def is_stale(asked: int | None, current: Any, default: int = 1) -> bool:
    if asked is None:
        return False
    try:
        cur = int(current if current is not None else default)
    except (TypeError, ValueError):
        cur = default
    return int(asked) != cur


def _already_true(current: dict, asked: dict, *, merge_keys: Iterable[str] = (),
                 aliases: dict[str, str] | None = None) -> bool:
    """Whether every field the request asks for already holds on ``current``.

    ``merge_keys`` name object fields the route merges (``properties``, ``data``): a key sent as
    None there means "remove it". An empty request is never "already true"."""
    asked = {k: v for k, v in asked.items() if k != "version"}
    if not asked:
        return False
    merge = set(merge_keys)
    for key, val in asked.items():
        key = (aliases or {}).get(key, key)
        if key in merge:
            cur = current.get(key) or {}
            if not isinstance(val, dict) or not isinstance(cur, dict):
                return False
            for k, v in val.items():
                if (k in cur) if v is None else (cur.get(k) != v):
                    return False
        elif current.get(key) != val:
            return False
    return True


def already_true(current: dict, asked: dict, *, merge_keys: Iterable[str] = (),
                 aliases: dict[str, str] | None = None) -> bool:
    """:func:`_already_true`, and the request is marked as having changed nothing when it holds."""
    same = _already_true(current, asked, merge_keys=merge_keys, aliases=aliases)
    if same:
        _unchanged.set(True)
    return same


def conflict(your_version: Any, current_version: Any, current_state: Any, **extra: Any) -> HTTPException:
    return HTTPException(409, {"error": "version_conflict", "code": "version_conflict", "message": MESSAGE,
                               "your_version": your_version, "current_version": current_version,
                               "current_state": jsonable_encoder(current_state), **extra})
