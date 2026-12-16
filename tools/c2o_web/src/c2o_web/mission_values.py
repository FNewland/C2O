"""Mission values on the tools host: the SpaceCDF parameter register, imported by the person.

SpaceCDF is the design authority for the system-level values (total mass, orbit altitude,
mission life …) and exports them as one file, "mission values" (``c2o_core.register``,
docs/plan_2026-12/PARAMETER_REGISTER.md). The person downloads it from their study's Parameter
register page and loads it here; it is kept in their own workspace (``ws/<h>/register.json``)
like a case, private to them, purged with the workspace. This server never calls SpaceCDF: the
two services share the sign-in, not a channel, and a study is exported only to its team.

A case takes a value from the register with ``{register: <key>}`` in place of a typed number.
Before a run the runner replaces each reference by the register value in the copy the tool
reads (:func:`resolve_for_run`), records what the run used in its ``status.json`` and adds the
provenance rows to ``seeded_from``. The saved case keeps the reference, so the next run takes
the value the register has then.

    GET    /api/register                                   what is loaded (study, version, date)
    PUT    /api/register                 {text}            load an export (JSON or YAML)
    DELETE /api/register
    GET    /api/tools/{tool}/cases/{name}/register         the case against the register:
                                                           references, typed values that differ,
                                                           values that moved since the last run
    POST   /api/tools/{tool}/cases/{name}/register  {paths?}   replace the typed value of the
                                                           bound fields by the register reference
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import yaml
from aiohttp import web

from . import workspace as ws_mod

FILE = "register.json"


def _core():
    try:
        from c2o_core import register as reg
    except ImportError as exc:  # c2o_core is installed beside c2o_web (Dockerfile)
        raise ws_mod.WorkspaceError("err.register_unavailable") from exc
    return reg


def path_of(ws: ws_mod.Workspace) -> Path:
    return ws.root / FILE


def load(ws: ws_mod.Workspace):
    """The person's register, or None when they have loaded none (or it no longer reads)."""
    p = path_of(ws)
    if not p.is_file() or p.is_symlink():
        return None
    reg = _core()
    try:
        return reg.loads(p.read_text(encoding="utf-8"), "mission values")
    except (OSError, reg.RegisterError):
        return None


def store(ws: ws_mod.Workspace, text: str, quota_mb: int):
    """Check and keep an export. Returns the loaded register. WorkspaceError when refused."""
    reg = _core()
    try:
        r = reg.loads(text, "mission values")
    except reg.RegisterError as exc:
        raise ws_mod.WorkspaceError(exc.key, detail=str(exc)[:300]) from None
    data = json.dumps(r.doc, ensure_ascii=False).encode("utf-8")
    ws.check_quota(quota_mb, len(data))
    ws.root.mkdir(parents=True, exist_ok=True)
    tmp = ws.root / (FILE + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, path_of(ws))
    ws.touch()
    return r


def delete(ws: ws_mod.Workspace) -> bool:
    p = path_of(ws)
    if p.is_file():
        p.unlink()
        ws.touch()
        return True
    return False


def resolve_for_run(ws: ws_mod.Workspace, doc):
    """``(the case as the tool reads it, meta)`` for a run. ``meta`` is empty when the case takes
    nothing from the register; else ``{"register": {study, version, exported_at, used},
    "rows": [seeded_from rows]}``. WorkspaceError (a catalogue key) when the case has references
    and no register is loaded, or a referenced value is unknown: the run is refused, never run
    on a guess."""
    try:
        from c2o_core import register as reg
    except ImportError:
        return doc, {}
    if not isinstance(doc, dict) or not reg.has_refs(doc):
        return doc, {}
    r = load(ws)
    try:
        out, rows = reg.substitute(doc, r)
    except reg.RegisterError as exc:
        raise ws_mod.WorkspaceError(exc.key, detail=str(exc)[:300], **{k: v for k, v in exc.kw.items()
                                                                     if k in ("where", "key_name")}) from None
    keys = [k for _p, k in reg.find_refs(doc)]
    return out, {"register": {**r.summary(), "used": r.used(keys)}, "rows": rows}


def last_used(ws: ws_mod.Workspace, tool: str, name: str) -> dict | None:
    """What the newest finished run of this case took from the register, or None. (Run ids start
    with the second they were made in, so two runs of one second are ordered by their own
    ``created`` time, not by id.)"""
    done = [st for st in ws.list_runs(tool)
            if st.get("source") == "case" and st.get("case") == name and st.get("state") == "done"]
    if not done:
        return None
    st = max(done, key=lambda s: (float(s.get("created") or 0), str(s.get("id"))))
    reg_meta = st.get("register") if isinstance(st.get("register"), dict) else {}
    return {"run": st.get("id"), "finished": st.get("finished"), "used": reg_meta.get("used"),
            "version": reg_meta.get("version")}


def check_case(ws: ws_mod.Workspace, tool: str, name: str) -> dict:
    reg = _core()
    doc = yaml.safe_load(ws.read_case(tool, name))
    if not isinstance(doc, dict):
        raise ws_mod.WorkspaceError("err.not_mapping")
    last = last_used(ws, tool, name)
    out = reg.check(doc, load(ws), (last or {}).get("used"))
    out["name"] = name
    out["last_run"] = ({"id": last["run"], "finished": last["finished"], "register_version": last["version"]}
                       if last else None)
    out["bound"] = len(reg.BINDINGS.get(doc.get("schema") or "") or {})
    return out


# ---------------------------------------------------------------------- API
def _summary(r) -> dict:
    if r is None:
        return {"loaded": False}
    return {"loaded": True, **r.summary(),
            "values": {k: {"value": e.value, "unit": e.unit, "status": e.status, "version": e.version, "name": e.name}
                       for k, e in r.entries.items()}}


def add_routes(app, person, ws_of, tool_of, body_json, json_error) -> None:
    async def get_register(request):
        p = await person(request)
        return web.json_response(_summary(load(ws_of(request, p))))

    async def put_register(request):
        p = await person(request)
        data = await body_json(request)
        text = data.get("text")
        if not isinstance(text, str) or not text.strip():
            return json_error(request, 400, "err.json")
        r = store(ws_of(request, p), text, request.app["cfg"].user_quota_mb)
        return web.json_response(_summary(r))

    async def delete_register(request):
        p = await person(request)
        return web.json_response({"deleted": delete(ws_of(request, p))})

    async def case_check(request):
        p = await person(request)
        t = tool_of(request)
        name = ws_mod.normal_case_name(request.match_info["name"])
        return web.json_response(check_case(ws_of(request, p), t.key, name))

    async def case_use(request):
        p = await person(request)
        t = tool_of(request)
        w = ws_of(request, p)
        name = ws_mod.normal_case_name(request.match_info["name"])
        data = await body_json(request)
        paths = data.get("paths")
        if paths is not None and not (isinstance(paths, list) and all(isinstance(x, str) for x in paths)):
            return json_error(request, 400, "err.json")
        reg = _core()
        doc = yaml.safe_load(w.read_case(t.key, name))
        if not isinstance(doc, dict):
            return json_error(request, 400, "err.not_mapping")
        new, changed = reg.use_register(doc, paths)
        if changed:
            w.write_case(t.key, name, yaml.safe_dump(new, sort_keys=False, allow_unicode=True, width=100,
                                                     default_flow_style=None), request.app["cfg"].user_quota_mb)
        return web.json_response({"changed": changed, **check_case(w, t.key, name)})

    r = app.router
    r.add_get("/api/register", get_register)
    r.add_put("/api/register", put_register)
    r.add_delete("/api/register", delete_register)
    r.add_get("/api/tools/{tool}/cases/{name}/register", case_check)
    r.add_post("/api/tools/{tool}/cases/{name}/register", case_use)
