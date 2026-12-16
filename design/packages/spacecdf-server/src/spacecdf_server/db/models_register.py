"""The parameter register's own table (December 2026, docs/plan_2026-12/PARAMETER_REGISTER.md).

The register reuses what the study already holds: values come from the roll-up, the key numbers,
the mission definition and the analysis context; ownership from ``configs/seats.yaml``; requests
for change are ``pending_changes`` rows of kind ``register``; decisions go to ``decision_log``.
Two things had no home:

* the value of a parameter nothing in SpaceCDF holds (drag coefficient, launch load factors …);
* the history of a value over time, computed roll-ups included.

``RegisterSampleRow`` (``register_samples``) is both: an append-only log with one row each time
a registered value changes, and one marker row per parameter each time a baseline is saved. The
current value of a typed parameter is its latest value row.

Study-owned (``study_id``), so the project file carries it (``services/project_file.py``).
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Index, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .models import Base, _utcnow


class RegisterSampleRow(Base):
    """One recorded value of a registered parameter, or a baseline marker of it."""
    __tablename__ = "register_samples"
    __table_args__ = (Index("ix_register_samples_study_key_ts", "study_id", "key", "ts"),)

    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    study_id: Mapped[str] = mapped_column(String(32), index=True)
    key: Mapped[str] = mapped_column(String(64))
    ts: Mapped[datetime] = mapped_column(DateTime, default=_utcnow, index=True)
    #: per-parameter count of values so far (1 = the first value recorded); a marker keeps the
    #: version of the value it marks
    version: Mapped[int] = mapped_column(Integer, default=1)
    #: false: a value; true: a baseline marker (the value did not change, a baseline froze it)
    marker: Mapped[bool] = mapped_column(Boolean, default=False)
    value_num: Mapped[float | None] = mapped_column(Float, nullable=True)
    value_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    unit: Mapped[str] = mapped_column(String(24), default="")
    #: where the value came from (rollup, mission definition, typed …)
    source: Mapped[str] = mapped_column(String(48), default="")
    #: initial | recompute | direct | request | override | baseline | backfill | seed
    cause: Mapped[str] = mapped_column(String(16), default="recompute")
    actor_id: Mapped[str] = mapped_column(String(255), default="")
    actor_name: Mapped[str] = mapped_column(String(255), default="")
    seat: Mapped[str] = mapped_column(String(40), default="")
    request_id: Mapped[str] = mapped_column(String(32), default="", index=True)   # pending_changes.id
    gate: Mapped[str] = mapped_column(String(32), default="")
    baseline_id: Mapped[str] = mapped_column(String(32), default="")              # gate_baselines.id
    note: Mapped[str] = mapped_column(Text, default="")
    data_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_utcnow)
