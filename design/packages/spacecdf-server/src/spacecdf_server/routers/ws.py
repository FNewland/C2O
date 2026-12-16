"""SpaceCDF — WebSocket Router for Real-Time Collaboration.

Engineers connect via WebSocket with their position_id. They can:
- Send parameter edits (scoped to their position's owned parameters)
- Send equipment selections
- Request re-convergence
- Receive real-time updates when ANY position changes a parameter

Protocol (JSON messages):

Client → Server:
  {"type": "parameter_edit", "parameter_id": "power.battery_capacity_wh",
   "new_value": 77.0, "rationale": "Selected NanoPower BPX",
   "equipment_id": "bat-gom-nanopow-bpx"}
  {"type": "request_convergence"}
  {"type": "ping"}

Server → Client:
  {"type": "parameter_update", "updates": {...}, "edited_by": "power_engineer"}
  {"type": "convergence_complete", "changed_params": [...], "time_ms": 4.5}
  {"type": "participant_joined", "position_id": "aocs_engineer", "name": "..."}
  {"type": "participant_left", "position_id": "aocs_engineer"}
  {"type": "conflict_update", "conflicts": [...]}
  {"type": "error", "message": "..."}
  {"type": "edit_rejected", "parameter_id": "...", "reason": "Not in your scope"}
  {"type": "pong"}
"""
from __future__ import annotations

import os
import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from ..services.session_manager import get_session_manager
from ..db.write_queue import get_persistence_failures

logger = logging.getLogger(__name__)

router = APIRouter()

# Active WebSocket connections: session_id -> {position_id: WebSocket}
_connections: dict[str, dict[str, WebSocket]] = {}


# ─── Edit Lock System for Level Workbench ───

@dataclass
class EditLock:
    element_id: str
    held_by: str  # display name
    study_id: str
    acquired_at: float
    last_heartbeat: float
    held_by_id: str = ""  # identity of the holder (see _identity); "" = legacy name match


# study_id → {element_id → EditLock}
_edit_locks: dict[str, dict[str, EditLock]] = {}
# study_id → [display_name] — all contributors who ever connected
_study_contributors: dict[str, list[str]] = {}
# study_id → {connection id → WebSocket}. Keyed by CONNECTION, not display name (WP0,
# walkthrough §4: two people typing the same name collapsed into one entry, and when one
# left the other vanished from everyone's list).
_study_connections: dict[str, dict[str, Any]] = {}
# study_id → {connection id → {"id": identity, "name": display name}}
_study_members: dict[str, dict[str, dict[str, str]]] = {}


def _identity(websocket: WebSocket, client_id: str, conn_id: str) -> str:
    """Who is behind a connection: the IAP email when the proxy sends it, else the browser's
    client id (localStorage), else the connection itself. Never the typed display name."""
    raw = ""
    try:
        raw = websocket.headers.get("x-goog-authenticated-user-email", "") or ""
    except Exception:  # noqa: BLE001
        raw = ""
    email = raw.split(":", 1)[-1].strip().lower() if raw else ""
    if email:
        return f"iap:{email}"
    cid = "".join(ch for ch in (client_id or "") if ch.isalnum() or ch in "-_")[:64]
    return f"client:{cid}" if cid else f"conn:{conn_id}"


def _study_users(study_id: str) -> list[dict[str, Any]]:
    """One entry per identity (several tabs of one person count once)."""
    seen: dict[str, dict[str, Any]] = {}
    for m in _study_members.get(study_id, {}).values():
        u = seen.setdefault(m["id"], {"id": m["id"], "name": m["name"], "connections": 0})
        u["connections"] += 1
    return list(seen.values())

# Background task handle
_heartbeat_task: asyncio.Task | None = None


#: Longest a broadcast waits for one browser (API audit 2026-12-14). The write that triggered the
#: broadcast awaits it: before, one stalled connection held every writer of the study, and a
#: closed one stayed in the list and failed on every later broadcast.
#: Ten seconds: the server's own event loop can stall for several seconds while a class works
#: at once (API audit: up to 4.2 s in a burst of 1,500 requests), and a browser that is merely
#: waiting for the server must not be taken for a stalled one.
SEND_TIMEOUT_S = float(os.environ.get("SPACECDF_WS_SEND_TIMEOUT", "10"))


async def _close_dropped(ws: Any) -> None:
    """Close a connection that was dropped from a study, so its browser sees the close and
    reconnects. Left open it would stay connected and receive nothing more, with no sign of it."""
    try:
        await asyncio.wait_for(ws.close(code=1013), 2.0)   # 1013: try again later
    except Exception:  # noqa: BLE001 — already closed or broken
        pass


async def _broadcast_study(study_id: str, message: dict, exclude: str | None = None) -> None:
    """Broadcast to all connected users in a study, optionally excluding one. Sends go out
    together; a connection that fails or does not take the message in time is dropped."""
    try:   # parameter register: a design change may have moved a computed value (sampled a moment later)
        from ..services.parameter_register import note_mutation
        note_mutation(study_id, message.get("type"))
    except Exception:  # noqa: BLE001 — never into the broadcast
        logger.debug("register: mutation note failed", exc_info=True)
    conns = _study_connections.get(study_id, {})
    targets = [(cid, ws) for cid, ws in list(conns.items()) if cid != exclude]   # cid = connection id
    logger.debug("Broadcasting %s to study %s (%d connections)", message.get("type"), study_id, len(targets))
    if not targets:
        return

    async def one(ws: Any) -> bool:
        try:
            await asyncio.wait_for(ws.send_json(message), SEND_TIMEOUT_S)
            return True
        except Exception:  # noqa: BLE001 — closed, broken or too slow
            return False

    results = await asyncio.gather(*(one(ws) for _, ws in targets))
    for (cid, ws), ok in zip(targets, results):
        if not ok and conns.get(cid) is ws:
            conns.pop(cid, None)
            _study_members.get(study_id, {}).pop(cid, None)
            logger.warning("study %s: dropped a websocket connection that did not take a message", study_id)
            asyncio.get_running_loop().create_task(_close_dropped(ws))   # not awaited: the writer goes on


async def _heartbeat_checker() -> None:
    """Background task: expire locks whose heartbeat is older than 30 seconds."""
    while True:
        await asyncio.sleep(10)
        now = time.time()
        for study_id, locks in list(_edit_locks.items()):
            for eid, lock in list(locks.items()):
                if now - lock.last_heartbeat > 30:
                    del locks[eid]
                    await _broadcast_study(study_id, {
                        "type": "lock_expired",
                        "element_id": eid,
                        "was_held_by": lock.held_by,
                        "was_held_by_id": lock.held_by_id,
                    })


def start_heartbeat_checker() -> None:
    """Start the background heartbeat checker (call once at app startup)."""
    global _heartbeat_task
    if _heartbeat_task is None or _heartbeat_task.done():
        _heartbeat_task = asyncio.ensure_future(_heartbeat_checker())


async def _broadcast(session_id: str, message: dict, exclude_position: str | None = None) -> None:
    """Broadcast a message to all connected positions in a session."""
    connections = _connections.get(session_id, {})
    dead = []
    for pos_id, ws in connections.items():
        if pos_id == exclude_position:
            continue
        try:
            await ws.send_json(message)
        except Exception:
            dead.append(pos_id)
    for pos_id in dead:
        connections.pop(pos_id, None)


async def _send(ws: WebSocket, message: dict) -> None:
    """Send a message to a single WebSocket."""
    try:
        await ws.send_json(message)
    except Exception:
        pass


@router.websocket("/ws/session/{session_id}")
async def websocket_session(
    websocket: WebSocket,
    session_id: str,
    position_id: str = Query(default=""),
    position_ids: str = Query(default=""),
    display_name: str = Query(default=""),
):
    """WebSocket endpoint for real-time concurrent design collaboration.

    Connect: ws://host/ws/session/{session_id}?position_id=power_engineer&display_name=Alice
    Multi-role: ws://host/ws/session/{session_id}?position_ids=systems_engineer,power_engineer&display_name=Alice
    """
    mgr = get_session_manager()
    session = mgr.get_session(session_id)
    if not session:
        await websocket.close(code=4004, reason="Session not found")
        return

    # Parse position list: prefer position_ids (comma-separated), fallback to position_id
    if position_ids:
        positions = [p.strip() for p in position_ids.split(",") if p.strip()]
    elif position_id:
        positions = [position_id]
    else:
        await websocket.close(code=4003, reason="No position specified")
        return

    # Primary position for backward compatibility
    position_id = positions[0]

    await websocket.accept()

    # Register connection for each claimed position
    if session_id not in _connections:
        _connections[session_id] = {}
    for pid in positions:
        _connections[session_id][pid] = websocket

    # Join session for each position
    for pid in positions:
        participant = mgr.join_session(session_id, pid, display_name)
        if not participant:
            logger.warning("Could not join session %s as %s", session_id, pid)

    # Notify others
    await _broadcast(session_id, {
        "type": "participant_joined",
        "position_id": position_id,
        "positions": positions,
        "display_name": display_name or position_id,
        "active_positions": session.active_positions,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }, exclude_position=position_id)

    # Send initial state to the joining client
    state = mgr.get_session_state(session_id)
    if state:
        params_snapshot = {}
        for pid, p in state.parameters.items():
            params_snapshot[pid] = {
                "value": p.value, "unit": p.unit, "domain": p.domain,
                "source": p.source.value, "confidence": p.confidence,
                "equipment_id": p.equipment_id, "updated_by": p.updated_by,
            }
        await _send(websocket, {
            "type": "state_snapshot",
            "parameters": params_snapshot,
            "session_state": session.state.value,
            "active_positions": session.active_positions,
            "convergence_count": session.convergence_count,
        })

    # Message loop
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await _send(websocket, {"type": "error", "message": "Invalid JSON"})
                continue

            msg_type = msg.get("type")

            if msg_type == "ping":
                await _send(websocket, {"type": "pong"})

            elif msg_type == "parameter_edit":
                param_id = msg.get("parameter_id")
                new_value = msg.get("new_value")
                rationale = msg.get("rationale", "")
                equipment_id = msg.get("equipment_id")
                edit_type = msg.get("edit_type", "override")

                if not param_id or new_value is None:
                    await _send(websocket, {"type": "error", "message": "Missing parameter_id or new_value"})
                    continue

                # Check scope
                if not mgr.can_edit(position_id, param_id):
                    await _send(websocket, {
                        "type": "edit_rejected",
                        "parameter_id": param_id,
                        "reason": f"Parameter '{param_id}' is not in {position_id}'s scope",
                    })
                    continue

                # Apply edit — try each claimed position until one has scope
                edit = None
                for try_pos in positions:
                    edit = await mgr.apply_edit(
                        session_id, try_pos, param_id, new_value,
                        rationale=rationale, edit_type=edit_type, equipment_id=equipment_id,
                    )
                    if edit:
                        break

                if edit:
                    # Broadcast to all positions
                    await _broadcast(session_id, {
                        "type": "parameter_update",
                        "parameter_id": param_id,
                        "new_value": new_value,
                        "old_value": edit.old_value,
                        "edited_by": position_id,
                        "display_name": display_name or position_id,
                        "rationale": rationale,
                        "equipment_id": equipment_id,
                        "timestamp": edit.timestamp.isoformat(),
                    })

                    # Auto-trigger convergence after edit
                    convergence_result = await mgr.run_convergence(session_id)

                    # Broadcast convergence results
                    await _broadcast(session_id, {
                        "type": "convergence_complete",
                        "changed_params": convergence_result.get("changed_params", []),
                        "agents_executed": convergence_result.get("agents_executed", []),
                        "cascade_rounds": convergence_result.get("cascade_rounds", 0),
                        "time_ms": convergence_result.get("total_time_ms", 0),
                        "triggered_by": position_id,
                    })

                    # Send updated state to all
                    updated_state = mgr.get_session_state(session_id)
                    if updated_state:
                        # Only send changed parameters
                        updates = {}
                        for cid in convergence_result.get("changed_params", []):
                            p = updated_state.get_param(cid)
                            if p:
                                updates[cid] = {
                                    "value": p.value, "unit": p.unit, "domain": p.domain,
                                    "source": p.source.value, "confidence": p.confidence,
                                }
                        if updates:
                            await _broadcast(session_id, {
                                "type": "state_update",
                                "updates": updates,
                                "convergence_count": session.convergence_count,
                            })

                    # SCDF-035/105: Surface persistence failures if any
                    failures = get_persistence_failures()
                    if failures:
                        for failure in failures:
                            await _broadcast(session_id, failure)

            elif msg_type == "request_convergence":
                convergence_result = await mgr.run_convergence(session_id)
                await _broadcast(session_id, {
                    "type": "convergence_complete",
                    "changed_params": convergence_result.get("changed_params", []),
                    "agents_executed": convergence_result.get("agents_executed", []),
                    "cascade_rounds": convergence_result.get("cascade_rounds", 0),
                    "time_ms": convergence_result.get("total_time_ms", 0),
                    "triggered_by": position_id,
                })

            # ─── Element mutations go through REST (API audit 2026-12-14) ───
            # These messages changed the element cache only: nothing reached the database (lost at
            # the next restart), the seat guard and the version check never ran, and the client
            # chose the study. No browser sends them; they are refused.
            elif msg_type in ("element_create", "element_update", "element_delete"):
                await _send(websocket, {"type": "error", "code": "use_rest",
                                        "message": f"{msg_type}: use the /api/elements routes"})

            elif msg_type == "interface_create":
                # Persisted and announced on the study WebSocket like the REST path
                # (before Nov 2026 this was cache-only and lost on restart).
                from spacecdf_common.models.interface_types import canonical_interface_type
                from .elements import _elements, store_interface
                iface_data = dict(msg.get("interface") or {})
                itype = canonical_interface_type(iface_data.get("type") or iface_data.get("interface_type"))
                if not itype or iface_data.get("from_element_id") not in _elements \
                        or iface_data.get("to_element_id") not in _elements:
                    await _send(websocket, {"type": "error", "message": "interface_create: unknown type or element"})
                    continue
                iface_data.pop("id", None)
                iface = {**iface_data, "study_id": msg.get("study_id") or iface_data.get("study_id", ""),
                         "interface_type": itype, "origin": "user", "status": "accepted",
                         "criticality": iface_data.get("criticality") or "standard"}
                iface = await store_interface(iface)
                await _broadcast(session_id, {
                    "type": "interface_created", "interface": iface,
                    "actor": position_id, "timestamp": datetime.now(timezone.utc).isoformat(),
                })

            else:
                await _send(websocket, {"type": "error", "message": f"Unknown message type: {msg_type}"})

    except WebSocketDisconnect:
        logger.info("Position %s disconnected from session %s", position_id, session_id)
    except Exception as e:
        logger.error("WebSocket error for %s in %s: %s", position_id, session_id, e)
    finally:
        # Cleanup — remove all claimed positions for this connection
        conns = _connections.get(session_id, {})
        for pid in positions:
            conns.pop(pid, None)
            mgr.leave_session(session_id, pid)

        # Notify others
        await _broadcast(session_id, {
            "type": "participant_left",
            "position_id": position_id,
            "positions": positions,
            "active_positions": session.active_positions,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })


# ─── Level Workbench: study-scoped WebSocket with edit locking ───

@router.websocket("/ws/study/{study_id}")
async def study_websocket(
    websocket: WebSocket,
    study_id: str,
    name: str = Query("Anonymous"),
    client_id: str = Query(""),
) -> None:
    """WebSocket for the Level Workbench — collaborative editing with element locking.

    Connect: ws://host/ws/study/{study_id}?client_id=<per-browser id>, then send
    ``{"type": "hello", "name": "Alice"}``. The name is no longer put in the URL, which the
    access log records; ``?name=`` is still accepted from an older client.

    Presence and locks are keyed by identity (IAP email, else ``client_id``, else the
    connection), never by the display name: two people may share a name.

    Client → Server:
      {"type": "lock_request", "element_id": "..."}
      {"type": "lock_release", "element_id": "..."}
      {"type": "heartbeat"}
      {"type": "element_created/updated/deleted", ...}

    Server → Client:
      {"type": "welcome", "you": {"id": "...", "name": "..."}}
      {"type": "users_update", "users": [{"id", "name", "connections"}]}
      {"type": "locks_state", "locks": [{"element_id", "held_by", "held_by_id"}]}
      {"type": "element_locked", "element_id": "...", "held_by": "...", "held_by_id": "..."}
      {"type": "lock_denied", "element_id": "...", "held_by": "...", "held_by_id": "..."}
      {"type": "lock_released", "element_id": "...", "released_by": "...", "released_by_id": "..."}
      {"type": "lock_expired", "element_id": "...", "was_held_by": "...", "was_held_by_id": "..."}
    """
    import uuid as _uuid
    await websocket.accept()

    # Ensure heartbeat checker is running
    start_heartbeat_checker()

    conn_id = _uuid.uuid4().hex
    me = _identity(websocket, client_id, conn_id)
    name = (name or "Anonymous").strip()[:80] or "Anonymous"

    # Register connection
    _study_connections.setdefault(study_id, {})[conn_id] = websocket
    _study_members.setdefault(study_id, {})[conn_id] = {"id": me, "name": name}

    # Track contributor (a client that sends its name in "hello" is added when the name arrives)
    if study_id not in _study_contributors:
        _study_contributors[study_id] = []
    if name != "Anonymous" and name not in _study_contributors[study_id]:
        _study_contributors[study_id].append(name)

    await _send(websocket, {"type": "welcome", "you": {"id": me, "name": name}})
    # Broadcast updated user list
    users = _study_users(study_id)
    logger.info("Study %s: a connection joined (%d connected)", study_id, len(users))   # no names in logs
    await _broadcast_study(study_id, {
        "type": "users_update",
        "users": users,
    })

    def mine(lock: EditLock) -> bool:
        return lock.held_by_id == me if lock.held_by_id else lock.held_by == name

    # Send current lock state to the new connection (as array for frontend)
    locks_list = [
        {"element_id": lock.element_id, "held_by": lock.held_by, "held_by_id": lock.held_by_id}
        for lock in _edit_locks.get(study_id, {}).values()
    ]
    await _send(websocket, {"type": "locks_state", "locks": locks_list})

    # Message loop
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await _send(websocket, {"type": "error", "message": "Invalid JSON"})
                continue

            msg_type = msg.get("type")

            if msg_type == "hello":
                # The typed name comes in the first message, not in the URL: uvicorn's access log
                # records the URL of every socket, and a name in its query landed in the log (API
                # audit 2026-12-14). ``?name=`` is still read for a client that sends it.
                new_name = str(msg.get("name") or "").strip()[:80]
                if new_name and new_name != name:
                    name = new_name
                    _study_members.setdefault(study_id, {})[conn_id] = {"id": me, "name": name}
                    if name not in _study_contributors.setdefault(study_id, []):
                        _study_contributors[study_id].append(name)
                    await _send(websocket, {"type": "welcome", "you": {"id": me, "name": name}})
                    await _broadcast_study(study_id, {"type": "users_update", "users": _study_users(study_id)})
                continue

            if msg_type == "lock_request":
                eid = msg.get("element_id")
                if not eid:
                    await _send(websocket, {"type": "error", "message": "Missing element_id"})
                    continue

                study_locks = _edit_locks.setdefault(study_id, {})
                existing = study_locks.get(eid)

                if existing and not mine(existing):
                    # Locked by someone else
                    await _send(websocket, {
                        "type": "lock_denied",
                        "element_id": eid,
                        "held_by": existing.held_by,
                        "held_by_id": existing.held_by_id,
                    })
                else:
                    # Grant lock (or re-grant to same user)
                    now = time.time()
                    study_locks[eid] = EditLock(
                        element_id=eid,
                        held_by=name,
                        study_id=study_id,
                        acquired_at=now,
                        last_heartbeat=now,
                        held_by_id=me,
                    )
                    await _broadcast_study(study_id, {
                        "type": "element_locked",
                        "element_id": eid,
                        "held_by": name,
                        "held_by_id": me,
                    })

            elif msg_type == "lock_release":
                eid = msg.get("element_id")
                if not eid:
                    continue
                study_locks = _edit_locks.get(study_id, {})
                existing = study_locks.get(eid)
                if existing and mine(existing):
                    del study_locks[eid]
                    await _broadcast_study(study_id, {
                        "type": "lock_released",
                        "element_id": eid,
                        "released_by": name,
                        "released_by_id": me,
                    })

            elif msg_type == "heartbeat":
                # Update last_heartbeat on all locks held by this user
                for eid, lock in _edit_locks.get(study_id, {}).items():
                    if mine(lock):
                        lock.last_heartbeat = time.time()

            elif msg_type in ("element_created", "element_updated", "element_deleted"):
                # Relay to all OTHER connections in this study
                await _broadcast_study(study_id, msg, exclude=conn_id)

            else:
                await _send(websocket, {"type": "error", "message": f"Unknown message type: {msg_type}"})

    except WebSocketDisconnect:
        logger.info("Study %s: a connection closed", study_id)
    except Exception as e:
        logger.error("Study WebSocket error in %s: %s", study_id, e)
    finally:
        # Remove connection
        _study_connections.get(study_id, {}).pop(conn_id, None)
        _study_members.get(study_id, {}).pop(conn_id, None)
        still_here = any(m["id"] == me for m in _study_members.get(study_id, {}).values())

        # Release the locks of this identity when its last connection closes
        if not still_here:
            study_locks = _edit_locks.get(study_id, {})
            released_eids = [eid for eid, lock in study_locks.items() if mine(lock)]
            for eid in released_eids:
                del study_locks[eid]
                await _broadcast_study(study_id, {
                    "type": "lock_released",
                    "element_id": eid,
                    "released_by": name,
                    "released_by_id": me,
                })

        # Broadcast updated user list
        users = _study_users(study_id)
        logger.info("Study %s: %d still connected", study_id, len(users))
        await _broadcast_study(study_id, {
            "type": "users_update",
            "users": users,
        })


@router.get("/ws/study/{study_id}/contributors")
async def get_contributors(study_id: str) -> dict:
    """Return all users who have ever connected to this study's WebSocket."""
    return {
        "study_id": study_id,
        "contributors": _study_contributors.get(study_id, []),
    }
