"""SpaceCDF seats (redesign WP9): identity → seat → permissions, per study.

    config.py      configs/seats.yaml: seats, team-size presets, ownership
    identity.py    IAP e-mail or laptop name → Person; instructor list from the environment
    store.py       team documents, presence, audit trail, pending changes (DB write-through)
    service.py     claiming, handover, active seat, write rules (rulings 4 and 5)
    changes.py     direct edits vs pending changes; applying an accepted change
    guard.py       middleware: frozen studies, seatless / Observer / Customer writes
    router.py      /api/seats/*, /api/studies/{id}/team/*
    instructor.py  /api/instructor/*: class board, interventions, timeline export
    export.py      timeline CSV / Markdown
    roles.py       roles in the room separate from people (WP6, winter 2027); roles_router.py its API
    registry.py    class registry client (ARCHITECTURE §3), stand-alone fallback when none is set
    proposals.py   proposals written by a person (parameter, requirement or choice), comments, review
    decision_log.py  the study decision log (person, role, level) and its weekly export
"""
from .guard import SeatGuard
from .instructor import router as instructor_router
from .router import router
from . import decisions_router as _decisions_router
from . import proposals_router as _proposals_router
from . import roles_router as _roles_router
from . import snapshot as _snapshot

router.include_router(_roles_router.router)
router.include_router(_proposals_router.router)
router.include_router(_decisions_router.router)
router.include_router(_snapshot.router)

__all__ = ["SeatGuard", "router", "instructor_router"]
