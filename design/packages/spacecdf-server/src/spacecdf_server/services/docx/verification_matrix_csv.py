"""The verification matrix (CSV) for a review pack. Review-pack hook ``hook:verification_matrix_csv``
(``routers/exports/packs._hook``; winter 2027, docs/plan_2027-01/SPACECDF_VERIFICATION.md).
Returns None when the study has no verification entry yet, so the pack lists it as missing."""
from __future__ import annotations

from typing import Any


async def pack_docx(sx: Any, *, gate: str = "", lang: str = "en") -> bytes | None:
    from ...db import verification_repo
    from ...routers.verification import matrix_bytes
    if not [e for e in await verification_repo.list_by_study(sx.study_id) if e.get("origin") == "person"]:
        return None
    data, _name = await matrix_bytes(sx.study_id, "csv", lang if lang in ("en", "fr") else "en")
    return data
