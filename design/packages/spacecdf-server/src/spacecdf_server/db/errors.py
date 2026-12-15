"""A failed database write fails the request (owner ruling 2026-12-14: "Please make the request
fail visibly").

Before this, ``db/element_repo.py`` and its sibling repositories logged a write error and
returned: the route answered 200 with the change held in the in-memory cache only, and the change
was gone at the next restart (API audit 2026-12-14, N3 and fault 10). Now a repository raises
:class:`PersistenceError`; the application answers 503 with the structured detail of
:func:`detail` (the shape of ``routers/_locking.py``: ``error``, ``code``, ``message`` in English
and French), and the repository first puts the cache back to what the database holds, so the
cache is never ahead of the database.

The one exception is the explicit memory-only mode (``SPACECDF_MEMORY_ONLY=1``, for a demo or a
test without a database): there a failed write is logged and the cached change stands, as it
always did, because there is no database to agree with.
"""
from __future__ import annotations

import os
from typing import Any

ERROR_CODE = "database_write_failed"
MESSAGE = {
    "en": "Your change was not saved: the server could not write to its database. Nothing was changed. "
          "Wait a moment and try again; if it happens again, tell your instructor.",
    "fr": "Votre modification n’a pas été enregistrée : le serveur n’a pas pu écrire dans sa base de données. "
          "Rien n’a été modifié. Attendez un instant puis réessayez ; si cela se reproduit, prévenez votre "
          "enseignant.",
}
START_MESSAGE = (
    "SpaceCDF cannot open its database ({url}): {reason}. The server refuses to start, because every "
    "change would be kept in memory only and lost at the next restart. Check DATABASE_URL, that the "
    "folder exists and can be written, and that the disk is not full. To run without a database on "
    "purpose (a demo, nothing is kept), set SPACECDF_MEMORY_ONLY=1."
)


class PersistenceError(Exception):
    """A write did not reach the database. ``operation`` names the repository call."""

    def __init__(self, operation: str, cause: BaseException | None = None, *, synced: bool = True):
        super().__init__(f"{operation}: {type(cause).__name__ if cause else 'write failed'}")
        self.operation = operation
        self.cause = cause
        #: False when the cache could not be put back to the database's state either
        self.synced = synced


class DatabaseUnavailableAtStartup(RuntimeError):
    """The database could not be opened at start-up and memory-only mode was not asked for."""


def memory_only() -> bool:
    """True when the operator asked for a server without a database (demo, some tests)."""
    return os.environ.get("SPACECDF_MEMORY_ONLY", "").strip().lower() in ("1", "true", "yes", "on")


def detail(exc: PersistenceError | None = None) -> dict[str, Any]:
    """The ``detail`` of the 503 answer."""
    return {"error": ERROR_CODE, "code": ERROR_CODE, "message": dict(MESSAGE),
            "operation": getattr(exc, "operation", None), "retry": True,
            "cache_in_step": bool(getattr(exc, "synced", True))}


__all__ = ["DatabaseUnavailableAtStartup", "ERROR_CODE", "MESSAGE", "PersistenceError", "START_MESSAGE",
           "detail", "memory_only"]
