"""Course hold on the shared logbook purge (SMO_LOGBOOK_KEEP_UNTIL, winter 2027).

The ops tools and SpaceCDF purge the same files; both must honour the hold, or
the stricter purge deletes a Monday logbook before Thursday's 23:59 deadline."""
from __future__ import annotations

import os
import time
from datetime import datetime, timedelta, timezone

from smo_common.logbook.store import LogbookStore, keep_until

P = "ana.example@c2o.live"


def _idle_file(tmp_path, hours=75.5):
    st = LogbookStore(tmp_path / "lb")
    st.add(P, {"kind": "decision", "text": "AOS go", "tool": "mcs"})
    old = time.time() - hours * 3600          # Monday 20:30 to Thursday 23:59
    os.utime(st.path_for(P), (old, old))
    return st


def test_without_hold_the_48_hour_rule_deletes_before_thursday(tmp_path, monkeypatch):
    monkeypatch.delenv("SMO_LOGBOOK_KEEP_UNTIL", raising=False)
    st = _idle_file(tmp_path)
    assert st.purge()["files_deleted"] == 1


def test_empty_value_is_unset(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "")
    assert keep_until() is None
    assert _idle_file(tmp_path).purge()["files_deleted"] == 1


def test_hold_keeps_everything_until_the_date(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2099-05-14")
    st = _idle_file(tmp_path, hours=24 * 30)
    old = datetime.now(timezone.utc) - timedelta(days=20)
    st.add(P, {"kind": "thought", "text": "old entry", "tool": "mcs"}, now=old)
    stats = st.purge()
    assert stats["files_deleted"] == 0 and stats["entries_dropped"] == 0
    assert st.path_for(P).exists() and len(st.entries(P)) == 2
    s = st.summary(P)
    assert s["expires_at"].startswith("2099-05-1")      # hold + 48 h, stated to the person


def test_after_the_hold_the_normal_rule_applies(tmp_path, monkeypatch):
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2020-05-14")
    assert _idle_file(tmp_path).purge()["files_deleted"] == 1


def test_date_is_end_of_day_toronto_and_garbage_ignored(monkeypatch):
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "2027-05-14")
    assert keep_until() == datetime(2027, 5, 15, 3, 59, 59, tzinfo=timezone.utc)
    monkeypatch.setenv("SMO_LOGBOOK_KEEP_UNTIL", "soon")
    assert keep_until() is None


def test_compose_passes_the_variable_to_every_logbook_service():
    from pathlib import Path
    txt = (Path(__file__).resolve().parents[2] / "docker" / "compose.yaml").read_text()
    block = txt.split("x-logbook-env: &logbook-env", 1)[1].split("\n\n", 1)[0]
    assert "SMO_LOGBOOK_KEEP_UNTIL: ${SMO_LOGBOOK_KEEP_UNTIL:-}" in block
