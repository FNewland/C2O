"""Command line: ``python -m c2ovideo <command>`` (run from ``video/``).

    fetch-models               download the Kokoro voice model (once, ~120 MB)
    fetch-h5p                  download the H5P runtime libraries (once, ~4 MB)
    list                       storyboards, weeks, ties
    validate [ID ...]          schema, worksheet ties, UI strings resolvable in FR
    build-all [ID ...]         rebuild only videos whose inputs changed (--dry-run, --force, --publish)
    narrate ID [--lang en,fr]  synthesise narration only (prints timings)
    build ID [--lang en,fr]    narrate → capture → assemble → H5P → review
         [--tts silence]       dry run without the voice model
         [--url app=http://…]  where the tools run (default: see capture.DEFAULT_URLS)
         [--publish]           and copy into the welcome page's video folder
    publish ID [--dir DIR]     copy a built video into SMO_VIDEO_DIR
    catalog [--dir DIR]        re-sort the published videos into the term order (course_order.yaml)
    langs [ID ...] [--held]    both languages built and published? (exit 1 when a package is missing)
    draft ID ... | --all       storyboard drafts: silent H5P packages of title cards, no tools (out/_drafts)
    check ID [--lang ..]       speech-recognition check of the narration (optional)
    reviews                    print reviewers' notes saved on the welcome page
    stack setup sim|spacecdf   create sim/.venv or design/.venv (once, needs Python 3.11+)
    stack up|down spacecdf|sim|viz  run the tools on capture ports
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

from . import LANGS, acronyms, assemble, h5p, review, storyboard, tts, uitext, worksheets
from .storyboard import ROOT, tr

OUT = Path(os.environ.get("C2O_VIDEO_OUT", ROOT / "out"))


def _langs(s: str | None) -> list[str]:
    ls = [x.strip() for x in (s or ",".join(LANGS)).split(",") if x.strip()]
    for l in ls:
        if l not in LANGS:
            raise SystemExit(f"unknown language {l}")
    return ls


def _urls(pairs: list[str] | None) -> dict:
    out = {}
    for k, v in os.environ.items():
        if k.startswith("C2O_VIDEO_URL_"):
            out[k[len("C2O_VIDEO_URL_"):].lower()] = v
    for p in pairs or []:
        k, _, v = p.partition("=")
        out[k] = v
    return out


def narrate(sb, lang: str, backend: str | None = None) -> dict[str, list[tts.Clip]]:
    return {st.id: tts.say(tr(st.say, lang), lang, backend) for st in sb.steps}


def _ui_strings(obj, app: str, found: list):
    if isinstance(obj, dict):
        a = obj.get("app", app)
        for key in ("name", "label", "text", "placeholder", "has_text"):
            v = obj.get(key)
            if isinstance(v, str) and ("role" in obj or key != "text" or "target" not in obj):
                found.append((a, v))
        for k, v in obj.items():
            if k in ("api", "python", "js", "storage"):
                continue                      # data for the server, not on-screen text
            if k == "goto" and isinstance(v, dict):
                a = v.get("app", a)
            _ui_strings(v, a, found)
    elif isinstance(obj, list):
        for v in obj:
            _ui_strings(v, app, found)


def validate(sb) -> list[str]:
    problems = []
    for t in (sb.ties.get("worksheets") or []) + (sb.ties.get("decisions") or []):
        try:
            worksheets.resolve(t)
        except KeyError as e:
            problems.append(str(e))
    for st in sb.steps:
        if st.question and st.question.get("worksheet"):
            try:
                worksheets.resolve(st.question["worksheet"])
            except KeyError as e:
                problems.append(f"{st.id}: {e}")
    found: list = []
    app0 = next(iter(sb.apps), "spacecdf")
    _ui_strings([{"do": s.do} for s in sb.steps] + sb.setup, app0, found)
    for app, s in found:
        if app in uitext.CATALOGS and "${" not in s:
            try:
                uitext.ui(app, s, "fr")
            except KeyError as e:
                problems.append(f"FR: {e}")
    return sorted(set(problems))


def _need_running(sb, overrides: dict) -> None:
    """Stop early, with the fix, when a tool the storyboard films is not running."""
    import urllib.request
    from . import capture
    urls = dict(capture.DEFAULT_URLS, **overrides)
    which = {"spacecdf": "spacecdf", "viz": "viz"}
    for app in sb.apps:
        url = urls.get(app)
        if not url:
            continue
        try:
            urllib.request.urlopen(url, timeout=5)
            continue
        except Exception:
            pass
        stack_name = which.get(app, "sim")
        # SpaceCDF and the explainer server run on throw-away state: start them.
        if stack_name in ("spacecdf", "viz") and not overrides.get(app):
            from . import stack
            print(f"{app} is not running at {url}: starting it (python -m c2ovideo stack up {stack_name})")
            stack.run("up", stack_name)
            try:
                urllib.request.urlopen(url, timeout=10)
                continue
            except Exception:
                pass
        raise SystemExit(f"{app} is not running at {url}.\n"
                         f"Start it first:  python -m c2ovideo stack up {stack_name}")


def cmd_build(a) -> int:
    from . import capture
    sb = storyboard.load(a.id)
    probs = validate(sb)
    if probs and not a.force:
        print("\n".join(f"  ✗ {p}" for p in probs))
        print("fix the storyboard (or --force)")
        return 2
    media = OUT / sb.slug
    media.mkdir(parents=True, exist_ok=True)
    all_clips: dict = {}
    for lang in _langs(a.lang):
        t = time.time()
        clips = narrate(sb, lang, a.tts)
        all_clips[lang] = clips
        secs = {k: tts.total_seconds(v) for k, v in clips.items()}
        print(f"[{lang}] narration {sum(secs.values()):.1f} s in {time.time() - t:.0f} s")
        take = media / f"take-{lang}"
        if not a.reuse_capture or not (take / "cues.json").exists():
            fresh = sb.raw.get("fresh_stack")
            if fresh:
                # every take starts from a just-started stack: same alarms,
                # same command history, same sim clock, in both languages
                from . import stack
                stack.run("down", fresh)
                if stack.run("up", fresh) != 0:
                    raise SystemExit(f"the {fresh} stack did not come up (see out/_stack/*.log)")
            _need_running(sb, _urls(a.url))
            t = time.time()
            res = capture.capture(sb, lang, secs, take, _urls(a.url), headful=a.headful)
            print(f"[{lang}] capture {res['cues'][-1]['end']:.1f} s, {len(res['frames'])} frames in {time.time() - t:.0f} s")
            for w in res["warnings"][:15]:
                print(f"   ! {w}")
        meta = assemble.build(sb, lang, take, clips, media)
        print(f"[{lang}] video {meta['duration']:.1f} s, {len(meta['chapters'])} chapters, {len(meta['questions'])} questions")
        for w in meta["warnings"]:
            if w.startswith("narration"):
                print(f"   ! {w}")
        info = h5p.build(sb, lang, media, meta)
        bad = {k: v for k, v in info["libraries"].items() if v not in ("MIT", "pd", None, "unspecified")}
        print(f"[{lang}] {info['package']}" + (f"  (non-MIT libraries: {bad})" if bad else ""))
    review.build(sb, all_clips, media)
    if not a.lang:
        from . import fingerprint
        fingerprint.save(sb, fingerprint.compute(sb), list(_langs(None)))
    if a.publish:
        from . import publish
        target = publish.publish(sb, media)
        print("published →", target)
        kept = [l for l in publish.built_langs(sb, target) if l not in _langs(a.lang)]
        if kept:
            print(f"   kept as previously published: {', '.join(kept)} (this build made {a.lang} only)")
    print("done:", media)
    return 0


def preflight() -> list[str]:
    """What a build needs from this Python environment, checked before anything runs."""
    import importlib.util
    import sys
    problems = []
    venv = ROOT / ".venv"
    if venv.exists() and not str(sys.prefix).startswith(str(venv.resolve())):
        problems.append(f"this is not the video environment ({sys.prefix}); run:\n"
                        f"    conda deactivate   # if a conda env is active\n"
                        f"    source {venv}/bin/activate")
    backends = {tts.engine_for(l)["backend"] for l in LANGS}
    if "kokoro" in backends and importlib.util.find_spec("kokoro_onnx") is None:
        problems.append("kokoro_onnx is not installed here (pip install -r requirements.txt in the video environment)")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            exe = pw.chromium.executable_path
        if not Path(exe).exists():
            problems.append(f"Playwright's browser is missing ({exe}); run:  python -m playwright install chromium")
    except ImportError:
        problems.append("playwright is not installed here (pip install -r requirements.txt)")
    except Exception as e:                 # a broken install still deserves one clear line
        problems.append(f"Playwright cannot start: {e}")
    return problems


def cmd_build_all(a) -> int:
    """Rebuild every storyboard whose inputs changed since its last build here."""
    import shutil
    from . import fingerprint
    langs = list(_langs(None))
    want = set(a.ids or [])
    todo, report = [], []
    for sb in storyboard.all_storyboards():
        if want and sb.id not in want:
            continue
        hold = sb.raw.get("hold")
        if hold and sb.id not in want:
            report.append((sb.id, "held", str(hold).splitlines()[0][:80]))
            continue
        need, why = (True, "forced") if a.force else fingerprint.status(sb, langs)
        report.append((sb.id, "build" if need else "skip", why))
        if need:
            todo.append(sb)
    for vid, what, why in report:
        print(f"  {vid:12} {what:5}  {why}")
    if a.dry_run or not todo:
        print(f"{len(todo)} to build" + (" (dry run)" if a.dry_run else ""))
        return 0
    probs = preflight()
    if probs:
        print("\ncannot build here:")
        for p in probs:
            print("  ✗ " + p)
        return 2
    failed = []
    for i, sb in enumerate(todo, 1):
        print(f"\n=== [{i}/{len(todo)}] {sb.id}")
        args = argparse.Namespace(id=sb.id, lang=None, tts=None, url=[], publish=a.publish, headful=False,
                                  reuse_capture=False, force=False)
        try:
            rc = cmd_build(args)
        except (SystemExit, Exception) as e:   # keep going: one bad take must not stop the night
            print(f"FAILED {sb.id}: {e}")
            rc = 1
        if rc:
            failed.append(sb.id)
        if not a.keep_frames:                   # ~0.5–1 GB per language per video
            for take in (OUT / sb.slug).glob("take-*/frames"):
                shutil.rmtree(take, ignore_errors=True)
    print(f"\nbuilt {len(todo) - len(failed)} of {len(todo)}" + (f"; failed: {', '.join(failed)}" if failed else ""))
    return 1 if failed else 0


def cmd_langs(a) -> int:
    """Every storyboard: is each language built (out/) and published (catalogue)? Held videos are
    listed apart and do not fail the check unless --held is given."""
    from . import publish
    sbs = [storyboard.load(i) for i in a.ids] if a.ids else storyboard.all_storyboards()
    cat_f = publish.video_dir() / "catalog.json"
    cat = json.loads(cat_f.read_text(encoding="utf-8")) if cat_f.exists() else {"videos": []}
    listed = {v["id"]: sorted((v.get("langs") or {}).keys()) for v in cat.get("videos", [])}
    bad = 0
    print(f"{'video':12} {'out/':8} {'published':10}  (catalogue: {cat_f})")
    for sb in sbs:
        held = bool(sb.raw.get("hold"))
        built = publish.built_langs(sb, OUT / sb.slug)
        pub = listed.get(sb.id, [])
        miss = [f"{l} not built" for l in LANGS if l not in built] + [f"{l} not published" for l in LANGS if l not in pub]
        flag = "ok" if not miss else ("held: " if held else "MISSING: ") + ", ".join(miss)
        if miss and (a.held or not held):
            bad += 1
        print(f"{sb.id:12} {','.join(built) or '-':8} {','.join(pub) or '-':10}  {flag}")
    print(f"{bad} video(s) missing a language" + ("" if a.held else " (held videos not counted; --held to count them)"))
    return 1 if bad else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="c2ovideo", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("fetch-models")
    sub.add_parser("fetch-h5p")
    sub.add_parser("list")
    v = sub.add_parser("validate"); v.add_argument("ids", nargs="*")
    n = sub.add_parser("narrate"); n.add_argument("id"); n.add_argument("--lang"); n.add_argument("--tts")
    b = sub.add_parser("build")
    b.add_argument("id"); b.add_argument("--lang"); b.add_argument("--tts"); b.add_argument("--url", action="append")
    b.add_argument("--publish", action="store_true"); b.add_argument("--headful", action="store_true")
    b.add_argument("--reuse-capture", action="store_true", help="re-assemble from the last capture (narration unchanged)")
    b.add_argument("--force", action="store_true")
    ba = sub.add_parser("build-all", help="rebuild every video whose inputs changed")
    ba.add_argument("ids", nargs="*", help="only these (a held video named here is built)")
    ba.add_argument("--dry-run", action="store_true", help="list what would be built, and why")
    ba.add_argument("--force", action="store_true", help="rebuild even if up to date")
    ba.add_argument("--publish", action="store_true")
    ba.add_argument("--keep-frames", action="store_true", help="keep captured frames (needed for --reuse-capture)")
    p = sub.add_parser("publish"); p.add_argument("id"); p.add_argument("--dir")
    cg = sub.add_parser("catalog"); cg.add_argument("--dir")
    c = sub.add_parser("check"); c.add_argument("id"); c.add_argument("--lang"); c.add_argument("--model", default="small")
    sub.add_parser("reviews")
    rt = sub.add_parser("retake", help="voice one sentence again with another seed (accent or delivery slipped)")
    rt.add_argument("id"); rt.add_argument("match", help="words from the sentence, as written in the storyboard")
    rt.add_argument("--lang", default="en")
    lg = sub.add_parser("langs", help="are both languages built and published?")
    lg.add_argument("ids", nargs="*"); lg.add_argument("--held", action="store_true", help="count held videos too")
    dr = sub.add_parser("draft", help="silent draft H5P packages from the storyboard alone")
    dr.add_argument("ids", nargs="*"); dr.add_argument("--all", action="store_true", help="every storyboard written for winter 2027")
    dr.add_argument("--lang")
    r = sub.add_parser("repack", help="rewrite built .h5p packages with the current library set")
    r.add_argument("ids", nargs="*")
    s = sub.add_parser("stack"); s.add_argument("action", choices=["setup", "up", "down", "status"]); s.add_argument("which", nargs="?", default="spacecdf")
    a = ap.parse_args(argv)

    if a.cmd == "fetch-models":
        print(tts.fetch_models())
    elif a.cmd == "fetch-h5p":
        print(h5p.fetch_libraries(force=True))
    elif a.cmd == "list":
        for sb in storyboard.all_storyboards():
            ties = ", ".join((sb.ties.get("worksheets") or []) + (sb.ties.get("decisions") or []))
            print(f"{sb.id:14} wk{sb.week or '-':>2}  {tr(sb.title, 'en')}  [{ties}]")
    elif a.cmd == "validate":
        sbs = [storyboard.load(i) for i in a.ids] if a.ids else storyboard.all_storyboards()
        bad = 0
        for sb in sbs:
            probs = validate(sb)
            print(f"{sb.id}: {'ok' if not probs else str(len(probs)) + ' problem(s)'}")
            for pr in probs:
                print("   ✗", pr)
            for w in acronyms.lint(sb):
                print("   ! acronym:", w)
            bad += len(probs)
        if not a.ids:
            from . import order
            for pr in order.problems(sbs):
                print("   ✗ order:", pr)
                bad += 1
        return 1 if bad else 0
    elif a.cmd == "catalog":
        from . import publish
        print(publish.resort(Path(a.dir) if a.dir else None))
    elif a.cmd == "narrate":
        sb = storyboard.load(a.id)
        for lang in _langs(a.lang):
            clips = narrate(sb, lang, a.tts)
            for st in sb.steps:
                cs = clips[st.id]
                print(f"[{lang}] {st.id:14} {tts.total_seconds(cs):5.1f} s  {len(cs)} sentence(s)")
            print(f"[{lang}] total {sum(tts.total_seconds(c) for c in clips.values()):.1f} s")
    elif a.cmd == "build-all":
        return cmd_build_all(a)
    elif a.cmd == "build":
        return cmd_build(a)
    elif a.cmd == "publish":
        from . import publish
        sb = storyboard.load(a.id)
        print(publish.publish(sb, OUT / sb.slug, Path(a.dir) if a.dir else None))
    elif a.cmd == "check":
        from . import check
        return check.run(storyboard.load(a.id), _langs(a.lang), a.model)
    elif a.cmd == "langs":
        return cmd_langs(a)
    elif a.cmd == "draft":
        from . import draft
        ids = a.ids or ([sb.id for sb in storyboard.all_storyboards() if sb.raw.get("new_id")] if a.all else [])
        if not ids:
            raise SystemExit("name the videos, or --all for every winter 2027 storyboard")
        for vid in ids:
            sb = storyboard.load(vid)
            for lang in _langs(a.lang):
                print(f"{sb.id} [{lang}] draft → {draft.build(sb, lang)}")
    elif a.cmd == "retake":
        sb = storyboard.load(a.id)
        want = " ".join(a.match.lower().split())
        hits = [sent for st in sb.steps for sent in tts.sentences(tr(st.say, a.lang)) if want in " ".join(sent.lower().split())]
        if len(hits) != 1:
            print(f"{len(hits)} sentences of {a.id} ({a.lang}) contain these words; give more of the sentence:")
            for h in hits[:8]:
                print("  " + h)
            return 1
        n = tts.set_retake(a.lang, hits[0])
        print(f"take {n}: {hits[0]}\nNow: python -m c2ovideo build {a.id} --lang {a.lang}   (only this sentence is voiced again)")
    elif a.cmd == "reviews":
        from . import publish
        d = publish.video_dir() / "_review"
        for f in sorted(d.glob("*.json")) if d.exists() else []:
            notes = json.loads(f.read_text(encoding="utf-8"))
            for n in notes.get("notes", []):
                if n.get("status", "open") == "open":
                    print(f"{f.stem} {n.get('step')} [{n.get('lang')}] {n.get('by', '?')}: {n.get('text')}")
    elif a.cmd == "repack":
        sbs = [storyboard.load(i) for i in a.ids] if a.ids else storyboard.all_storyboards()
        for sb in sbs:
            for pkg in sorted((OUT / sb.slug).glob(f"{sb.slug}.*.h5p")):
                print(f"{pkg.name}: {len(h5p.repack(pkg))} libraries")
    elif a.cmd == "stack":
        from . import stack
        return stack.run(a.action, a.which)
    return 0


if __name__ == "__main__":
    sys.exit(main())
