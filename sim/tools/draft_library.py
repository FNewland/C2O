"""Draft books for review on the welcome page (c2o.live/drafts).

The open space book series' first drafts are published here for the people reviewing them: the
instructors and the accounts in ``SMO_DRAFT_REVIEWERS``. Students never see the link, and every
route, the files included, answers 403 to anyone else.

* ``/drafts``                          the volumes, in strand order, with cover, status and links
* ``/drafts/<ID>``                     one volume: the PDF beside the review notes
* ``/api/drafts/<ID>/notes``           GET the notes, POST a note (page, kind, text)
* ``/api/drafts/<ID>/notes/<n>``       POST {"status": "open"|"done"|"wontfix"} (instructors)
* ``/api/drafts/notes.csv``            every note of every volume, for the author (instructors)
* ``/media/drafts/<ID>/<file>``        the files listed in the catalogue, nothing else

The folder ``SMO_DRAFTS_DIR`` (default ``workspace/drafts``) is made by
``books/kit/publish_drafts.py`` and shipped with ``c2o drafts push``. It holds ``catalog.json`` and
one folder per volume. Review notes live in ``SMO_DRAFT_REVIEW_DIR`` (default
``workspace/draft-review``), one JSON file per volume, and survive a new push.
"""

from __future__ import annotations

import csv
import io
import json
import os
import re
import threading
from datetime import datetime, timezone
from pathlib import Path

from aiohttp import web

REPO = Path(__file__).resolve().parents[1]
VID_RE = re.compile(r"^[A-Z][0-9]{1,2}$")
FILE_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,120}$")
KINDS = ("correction", "question", "ruling", "style", "other")
STATUSES = ("open", "done", "wontfix")
_lock = threading.Lock()


def T(s: str) -> str:
    """Marks an English UI string for the tools catalogue (translated in the browser)."""
    return s


def drafts_dir() -> Path:
    return Path(os.environ.get("SMO_DRAFTS_DIR", REPO / "workspace" / "drafts"))


def review_dir() -> Path:
    return Path(os.environ.get("SMO_DRAFT_REVIEW_DIR", REPO / "workspace" / "draft-review"))


def reviewers() -> set[str]:
    # comma or space separated (vm-bootstrap.sh writes the space form)
    return {x.lower() for x in re.split(r"[,;\s]+", os.environ.get("SMO_DRAFT_REVIEWERS", "")) if x}


def catalog() -> dict:
    try:
        return json.loads((drafts_dir() / "catalog.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"volumes": []}


def find(vid: str) -> dict | None:
    if not VID_RE.match(vid or ""):
        return None
    for v in catalog().get("volumes", []):
        if v.get("id") == vid:
            return v
    return None


PAGE_CSS = """
.dl-main{max-width:1180px;margin:0 auto;padding:24px 20px 64px}
.dl-intro{color:var(--ink-2);max-width:78ch;margin:4px 0 18px}
.dl-strand{margin:26px 0 10px;font-size:var(--fs-md,15px);font-weight:600;color:var(--ink-2)}
.dl-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:16px}
.dl-card{background:var(--surface-1);border:1px solid var(--line-1);border-radius:10px;overflow:hidden;display:grid;grid-template-columns:110px 1fr}
.dl-card img{width:110px;height:166px;object-fit:cover;display:block;background:#05060f}
.dl-body{padding:10px 12px 12px;display:flex;flex-direction:column;gap:6px}
.dl-body h3{margin:0;font-size:1rem;line-height:1.3}
.dl-body p{margin:0;color:var(--ink-2);font-size:.88rem}
.dl-meta{color:var(--ink-3);font-size:.82rem}
.dl-acts{display:flex;flex-wrap:wrap;gap:6px;margin-top:auto}
.dl-empty{padding:28px;border:1px dashed var(--line-2);border-radius:10px;color:var(--ink-2)}
.dv-main{max-width:1500px;margin:0 auto;padding:14px 16px 40px;display:grid;grid-template-columns:minmax(0,1fr) 360px;gap:18px}
@media (max-width:1000px){.dv-main{grid-template-columns:1fr}}
.dv-pdf{width:100%;height:calc(100vh - 120px);min-height:520px;border:1px solid var(--line-1);border-radius:8px;background:#fff}
.dv-side section{background:var(--surface-1);border:1px solid var(--line-1);border-radius:10px;padding:12px 14px;margin-bottom:14px}
.dv-side h2{font-size:.95rem;margin:0 0 8px}
.dv-side form{display:grid;gap:8px}
.dv-side textarea{width:100%;min-height:90px}
.dv-row{display:flex;gap:8px}
.dv-row>*{flex:1}
.dv-note{border-top:1px solid var(--line-1);padding:8px 0;font-size:.88rem}
.dv-note .h{color:var(--ink-3);font-size:.8rem}
.dv-note.is-done{opacity:.6}
.dv-fine{font-size:.82rem;color:var(--ink-3)}
"""


def _shell(title_html: str, body: str, boot: dict, js: str, *, lang: str) -> str:
    """The welcome page's tool frame (same bar, styles and language switch as /videos)."""
    import html
    import tool_frame
    bar = tool_frame.bar(title_html, meta_html='<a href="/" data-i18n>Welcome page</a>', logbook="portal")
    data = json.dumps(boot, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="{html.escape(lang)}"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1.0">
<meta name="robots" content="noindex,nofollow">
<title>C2O</title>
{tool_frame.head(extra_css=PAGE_CSS)}
</head><body>
<a class="ds-skip" href="#content" data-i18n>Skip to content</a>
{bar}
{body}
<script id="vl-boot" type="application/json">{data}</script>
{tool_frame.SCRIPT}
{js}
</body></html>"""


LIBRARY_JS = """<script type="module">
import { esc } from "/static/shared/components.js";
import I18n from "/static/shared/i18n.js";
const T = (s, v) => I18n.tText(s, v);
const B = JSON.parse(document.getElementById("vl-boot").textContent);
const STRANDS = { D: "Design and systems", S: "Spacecraft subsystems", P: "Payloads",
                  V: "Verification and launch", O: "Operations", L: "Law and sustainability" };
function card(v) {
  const base = `/media/drafts/${v.id}/`;
  let acts = `<a class="ds-btn is-primary" href="/drafts/${v.id}">${esc(T("Read and comment"))}</a>`
    + `<a class="ds-btn" href="${base}${esc(v.pdf)}" download>${esc(T("PDF"))}</a>`;
  if (v.review) acts += `<a class="ds-btn" href="${base}${esc(v.review)}" download>${esc(T("Review log"))}</a>`;
  const n = (B.counts || {})[v.id] || 0;
  return `<article class="dl-card"><img src="${base}${esc(v.cover)}" alt="${esc(v.id)} ${esc(v.title)}" loading="lazy">`
    + `<div class="dl-body"><h3>${esc(v.id)} · ${esc(v.title)}</h3><p>${esc(v.subtitle || "")}</p>`
    + `<p class="dl-meta">${esc(T("{{n}} pages", { n: v.pages }))} · ${esc(T("{{n}} open notes", { n }))}</p>`
    + `<div class="dl-acts">${acts}</div></div></article>`;
}
function paint() {
  const vols = B.volumes || [];
  const el = document.getElementById("dl-list");
  if (!vols.length) { el.innerHTML = `<p class="dl-empty">${esc(T("No drafts have been published yet."))}</p>`; return; }
  let out = "";
  for (const s of Object.keys(STRANDS)) {
    const vs = vols.filter((v) => v.id[0] === s);
    if (!vs.length) continue;
    out += `<h2 class="dl-strand">${esc(s)} · ${esc(T(STRANDS[s]))}</h2><div class="dl-grid">${vs.map(card).join("")}</div>`;
  }
  el.innerHTML = out;
}
I18n.ready.then(paint, paint);
I18n.onLangChange(paint);
</script>"""

VOLUME_JS = """<script type="module">
import { esc } from "/static/shared/components.js";
import I18n from "/static/shared/i18n.js";
const T = (s, v) => I18n.tText(s, v);
const B = JSON.parse(document.getElementById("vl-boot").textContent);
let N = { notes: [] };
const KINDS = { correction: "Correction", question: "Question", ruling: "Needs a ruling", style: "Style", other: "Other" };
async function load() {
  const r = await fetch(`/api/drafts/${B.id}/notes`, { credentials: "same-origin" });
  if (r.ok) N = await r.json();
  paint();
}
function paint() {
  const list = document.getElementById("dv-notes");
  const notes = (N.notes || []).map((n, i) => ({ ...n, i })).reverse();
  if (!notes.length) { list.innerHTML = `<p class="dv-fine">${esc(T("No notes yet."))}</p>`; return; }
  list.innerHTML = notes.map((n) => {
    let st = "";
    if (B.instructor) {
      st = `<select data-st="${n.i}" aria-label="${esc(T("Status"))}">`
        + ["open", "done", "wontfix"].map((s) => `<option value="${s}"${n.status === s ? " selected" : ""}>${esc(T(s === "open" ? "Open" : s === "done" ? "Done" : "Will not change"))}</option>`).join("")
        + `</select>`;
    } else {
      st = esc(T(n.status === "open" ? "Open" : n.status === "done" ? "Done" : "Will not change"));
    }
    return `<div class="dv-note${n.status !== "open" ? " is-done" : ""}"><div class="h">${esc(T("p. {{p}}", { p: n.page || "?" }))} · ${esc(T(KINDS[n.kind] || "Other"))} · ${esc(n.by)} · ${esc(n.ts.slice(0, 10))} · ${st}</div>`
      + `<div>${esc(n.text)}</div></div>`;
  }).join("");
}
document.getElementById("dv-form").addEventListener("submit", async (ev) => {
  ev.preventDefault();
  const f = ev.target;
  const text = (f.text.value || "").trim();
  if (!text) return;
  const r = await fetch(`/api/drafts/${B.id}/notes`, { method: "POST", credentials: "same-origin",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ page: f.page.value, kind: f.kind.value, text }) });
  if (r.ok) { N = await r.json(); f.text.value = ""; paint(); }
  document.getElementById("dv-status").textContent = r.ok ? T("Note saved.") : T("The note was not saved.");
});
document.getElementById("dv-notes").addEventListener("change", async (ev) => {
  const s = ev.target.closest("select[data-st]");
  if (!s) return;
  const r = await fetch(`/api/drafts/${B.id}/notes/${s.dataset.st}`, { method: "POST", credentials: "same-origin",
    headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status: s.value }) });
  if (r.ok) { N = await r.json(); paint(); }
});
I18n.ready.then(load, load);
I18n.onLangChange(paint);
</script>"""


def library_page(*, lang: str, instructor: bool) -> str:
    cat = catalog()
    counts = {v["id"]: sum(1 for n in read_notes(v["id"]).get("notes", []) if n.get("status") == "open")
              for v in cat.get("volumes", [])}
    export = ('<p class="dl-intro"><a href="/api/drafts/notes.csv" download data-i18n>Download every note (CSV)</a></p>'
              if instructor else "")
    body = ('<main id="content" class="dl-main">'
            '<h1 data-i18n>Drafts for review</h1>'
            '<p class="dl-intro" data-i18n>First drafts of the open space book series, for the author, co-authors and '
            'reviewers only. Read a volume beside its notes, and leave a note against a page: a correction, a '
            'question, or a design-review finding that needs a ruling. Please do not share these files.</p>'
            f'{export}<div id="dl-list"></div></main>')
    boot = {"volumes": cat.get("volumes", []), "counts": counts, "instructor": instructor,
            "built": cat.get("built", "")}
    return _shell('<span data-i18n>Drafts for review</span>', body, boot, LIBRARY_JS, lang=lang)


def volume_page(v: dict, *, lang: str, instructor: bool) -> str:
    import html
    e = html.escape
    base = f'/media/drafts/{v["id"]}/'
    kinds = "".join(f'<option value="{k}" data-i18n>{e(lbl)}</option>' for k, lbl in
                    (("correction", "Correction"), ("question", "Question"), ("ruling", "Needs a ruling"),
                     ("style", "Style"), ("other", "Other")))
    review = (f'<li><a href="{base}{e(v["review"])}" download data-i18n>Review log (REVIEW.md)</a></li>'
              if v.get("review") else "")
    body = (f'<main id="content" class="dv-main"><div>'
            f'<h1 style="margin:0 0 8px">{e(v["id"])} · {e(v["title"])}</h1>'
            f'<iframe class="dv-pdf" src="{base}{e(v["pdf"])}#view=FitH" title="{e(v["title"])}"></iframe></div>'
            '<aside class="dv-side">'
            '<section><h2 data-i18n>Add a note</h2>'
            '<form id="dv-form"><div class="dv-row">'
            '<label><span data-i18n>Page</span><br><input name="page" inputmode="numeric" size="5" maxlength="12"></label>'
            f'<label><span data-i18n>Kind</span><br><select name="kind">{kinds}</select></label></div>'
            '<label><span data-i18n>Note</span><br><textarea name="text" maxlength="4000" required></textarea></label>'
            '<button class="ds-btn is-primary" type="submit" data-i18n>Save note</button>'
            '<p class="dv-fine" id="dv-status" role="status" aria-live="polite"></p>'
            '<p class="dv-fine" data-i18n>Give the page number printed at the foot of the page. Notes are kept with '
            'your account name for the author.</p></form></section>'
            '<section><h2 data-i18n>Notes</h2><div id="dv-notes"></div></section>'
            '<section><h2 data-i18n>Files</h2><ul>'
            f'<li><a href="{base}{e(v["pdf"])}" download data-i18n>E-book PDF</a></li>{review}</ul>'
            '<p><a href="/drafts" data-i18n>All drafts</a></p></section></aside></main>')
    boot = {"id": v["id"], "instructor": instructor}
    return _shell(f'<span data-i18n>Drafts for review</span> · {e(v["id"])}', body, boot, VOLUME_JS, lang=lang)


# ------------------------------------------------------------------ notes
def _notes_file(vid: str) -> Path:
    return review_dir() / f"{vid}.json"


def read_notes(vid: str) -> dict:
    try:
        return json.loads(_notes_file(vid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"notes": []}


def _write(vid: str, data: dict) -> None:
    f = _notes_file(vid)
    f.parent.mkdir(parents=True, exist_ok=True)
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    tmp.replace(f)


def add_note(vid: str, page: str, kind: str, text: str, by: str) -> dict:
    with _lock:
        data = read_notes(vid)
        data["notes"].append({"page": re.sub(r"[^0-9A-Za-z.\-–, ]", "", page)[:12],
                              "kind": kind if kind in KINDS else "other", "text": text[:4000], "by": by[:120],
                              "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "status": "open"})
        data["notes"] = data["notes"][-2000:]
        _write(vid, data)
        return data


def set_status(vid: str, idx: int, status: str) -> dict | None:
    with _lock:
        data = read_notes(vid)
        if not 0 <= idx < len(data["notes"]) or status not in STATUSES:
            return None
        data["notes"][idx]["status"] = status
        _write(vid, data)
        return data


def notes_csv() -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["volume", "page", "kind", "status", "by", "date", "note"])
    for v in catalog().get("volumes", []):
        for n in read_notes(v["id"]).get("notes", []):
            w.writerow([v["id"], n.get("page", ""), n.get("kind", ""), n.get("status", ""), n.get("by", ""),
                        n.get("ts", ""), n.get("text", "")])
    return buf.getvalue()


# ------------------------------------------------------------------ routes
def register(app: web.Application, *, is_instructor, user_of) -> None:
    """Add the draft routes to the welcome page. ``is_instructor(request)`` and ``user_of(request)``
    come from the portal (IAP identity)."""
    from smo_common.web.http import tool_html_response

    def _lang(request) -> str:
        return "fr" if (request.query.get("lang") or "").lower().startswith("fr") else "en"

    def _need_reviewer(request) -> None:
        if not is_reviewer(request, is_instructor, user_of):
            raise web.HTTPForbidden(text="The drafts are for the author and the reviewers. To use the "
                                           "tools, the design tool or the simulator, contact Franz Newland "
                                           "at franz.newland@gmail.com.")

    def _vol(request) -> dict:
        v = find(request.match_info["vid"])
        if v is None:
            raise web.HTTPNotFound()
        return v

    nostore = {"Cache-Control": "no-store"}

    async def library(request):
        _need_reviewer(request)
        r = tool_html_response(library_page(lang=_lang(request), instructor=is_instructor(request)), app)
        r.headers.update(nostore)
        return r

    async def volume(request):
        _need_reviewer(request)
        r = tool_html_response(volume_page(_vol(request), lang=_lang(request), instructor=is_instructor(request)), app)
        r.headers.update(nostore)
        return r

    async def notes_get(request):
        _need_reviewer(request)
        return web.json_response(read_notes(_vol(request)["id"]), headers=nostore)

    async def notes_post(request):
        _need_reviewer(request)
        v = _vol(request)
        try:
            body = await request.json()
        except ValueError:
            raise web.HTTPBadRequest(text="JSON body expected")
        text = str(body.get("text") or "").strip()
        if not text:
            raise web.HTTPBadRequest(text="text is required")
        return web.json_response(add_note(v["id"], str(body.get("page") or ""), str(body.get("kind") or "other"),
                                          text, user_of(request) or "local"), headers=nostore)

    async def note_status(request):
        if not is_instructor(request):
            raise web.HTTPForbidden(text="Only the instructors close notes.")
        v = _vol(request)
        try:
            body = await request.json()
            idx = int(request.match_info["n"])
        except ValueError:
            raise web.HTTPBadRequest()
        data = set_status(v["id"], idx, str(body.get("status") or ""))
        if data is None:
            raise web.HTTPBadRequest(text="unknown note or status")
        return web.json_response(data, headers=nostore)

    async def export(request):
        if not is_instructor(request):
            raise web.HTTPForbidden()
        return web.Response(text=notes_csv(), content_type="text/csv", charset="utf-8",
                            headers={**nostore, "Content-Disposition": 'attachment; filename="draft-notes.csv"'})

    async def media(request):
        _need_reviewer(request)
        v = _vol(request)
        name = request.match_info["name"]
        if not FILE_RE.match(name) or name not in {v.get("pdf"), v.get("cover"), v.get("review")}:
            raise web.HTTPNotFound()
        root = (drafts_dir() / v["id"]).resolve()
        f = (root / name).resolve()
        if f.parent != root or not f.is_file():
            raise web.HTTPNotFound()
        return web.FileResponse(f, headers={"Cache-Control": "private, max-age=300",
                                            "X-Content-Type-Options": "nosniff"})

    app.router.add_get("/drafts", library)
    app.router.add_get("/drafts/{vid}", volume)
    app.router.add_get("/api/drafts/notes.csv", export)
    app.router.add_get("/api/drafts/{vid}/notes", notes_get)
    app.router.add_post("/api/drafts/{vid}/notes", notes_post)
    app.router.add_post("/api/drafts/{vid}/notes/{n}", note_status)
    app.router.add_get("/media/drafts/{vid}/{name}", media)


def is_reviewer(request, is_instructor, user_of) -> bool:
    if is_instructor(request):
        return True
    u = (user_of(request) or "").lower()
    return bool(u) and u in reviewers()
