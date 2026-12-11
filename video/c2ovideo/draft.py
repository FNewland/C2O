"""Storyboard drafts: a silent H5P package per language, built from the storyboard alone.

A draft needs no tool, no voice and no screen capture: each step becomes a still card (the
step title, the narration as written, and what the final take will show on screen), timed as
the narrator would read it, with captions, chapters and the step's question in place. It lets
the owner and the Moodle package check the French and English packages, the questions and the
captions before the real render, and it is what exists of a video whose screens wait on
another work package.

Drafts are marked DRAFT / BROUILLON in their title and on every frame, and are written to
``out/_drafts/<slug>/``, never to ``out/<slug>/``: the Moodle manifest and ``publish`` read only
the real builds, so a draft cannot reach students by accident.

    python -m c2ovideo draft V-CRS-02 V-SCDF-25      # both languages
    python -m c2ovideo draft --all --lang fr         # every winter 2027 storyboard, French only
"""

from __future__ import annotations

import asyncio
import dataclasses
import html
import json
import subprocess
from pathlib import Path

from . import assemble, captions, cards, h5p, tts, worksheets
from .storyboard import Storyboard, tr

W, H = 1280, 720
FPS = 5
MARK = {"en": "DRAFT · not for students", "fr": "BROUILLON · pas pour les étudiants"}
SCREEN = {"en": "On screen in the final video:", "fr": "À l’écran dans la vidéo finale :"}
WAITS = {"en": "Screens wait on {wp}", "fr": "Écrans en attente de {wp}"}


def out_dir(sb: Storyboard) -> Path:
    from .__main__ import OUT
    return OUT / "_drafts" / sb.slug


def sentence_seconds(text: str, lang: str) -> float:
    """What the silent backend would give: the same estimate the pipeline's dry runs use."""
    return 0.35 + max(1, len(text.split())) / (2.5 if lang == "en" else 2.6)


def timeline(sb: Storyboard, lang: str) -> tuple[list[dict], list[captions.Placed], float]:
    """Per step: start, narration start, end (seconds from the start of the video, title card
    included); the placed sentences for the captions; the total length."""
    t = assemble.TITLE_S
    steps, placed = [], []
    for st in sb.steps:
        start = t
        t += 0.8                                            # a beat before the voice
        for sent in tts.sentences(tr(st.say, lang)):
            d = sentence_seconds(sent, lang)
            placed.append(captions.Placed(step=st.id, text=sent, start=t, seconds=d, path=None))
            t += d + tts.GAP_S
        t += st.hold
        steps.append({"id": st.id, "start": round(start, 2), "end": round(t, 2)})
    return steps, placed, t + assemble.END_S


def _card(sb: Storyboard, lang: str, st, n: int, cap: str) -> str:
    waits = sb.raw.get("waits_on") or []
    foot = WAITS[lang].format(wp=", ".join(waits)) if waits else ""
    return (f"<div class=card style='justify-content:flex-start;padding-top:56px'>"
            f"<div class=k>{html.escape(MARK[lang])} · {html.escape(sb.id)} · {n}/{len(sb.steps)}</div>"
            f"<h1 style='font-size:44px;margin:16px 0 14px'>{html.escape(tr(st.title, lang))}</h1>"
            f"<p style='font-size:22px;max-width:none'>{html.escape(tr(st.say, lang))}</p>"
            f"<p style='font-size:17px;margin-top:22px;color:#ffd27a;max-width:none'><b>{html.escape(SCREEN[lang])}</b> "
            f"{html.escape(cap)}</p>"
            f"<div class=foot><span>{html.escape(foot)}</span><span>{cards.L[lang]['course']}</span></div></div>")


async def _shoot(pages: list[tuple[str, Path]]) -> None:
    from playwright.async_api import async_playwright
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={"width": W, "height": H})
        for body, out in pages:
            tmp = out.with_suffix(".html")
            tmp.write_text(cards._page(body, W, H), encoding="utf-8")
            await pg.goto(tmp.as_uri())
            await pg.wait_for_timeout(150)
            await pg.screenshot(path=str(out), type="jpeg", quality=88)
            tmp.unlink()
        await b.close()


def build(sb: Storyboard, lang: str) -> Path:
    """Write ``out/_drafts/<slug>/<slug>.<lang>.h5p`` (and its mp4, vtt, poster); return the package."""
    d = out_dir(sb)
    frames = d / f"frames-{lang}"
    frames.mkdir(parents=True, exist_ok=True)
    capture = {str(s.get("id")): str(s.get("capture") or "") for s in sb.raw.get("steps") or []}
    marked = dataclasses.replace(sb, title={l: f"{'DRAFT' if l == 'en' else 'BROUILLON'} · {tr(sb.title, l)}" for l in ("en", "fr")})
    steps, placed, total = timeline(sb, lang)
    pages = [(cards.title_html(marked, lang), frames / "0000.jpg")]
    pages += [(_card(sb, lang, st, i, capture.get(st.id, "")), frames / f"{i:04d}.jpg") for i, st in enumerate(sb.steps, 1)]
    pages.append((cards.end_html(sb, lang, worksheets.end_card_ties(sb, lang)), frames / "9999.jpg"))
    asyncio.run(_shoot(pages))
    # stills → video, with a silent track (players and Moodle expect audio)
    concat = frames / "list.ffconcat"
    lines = ["ffconcat version 1.0", f"file '{(frames / '0000.jpg').as_posix()}'", f"duration {assemble.TITLE_S:.3f}"]
    for i, s in enumerate(steps, 1):
        lines += [f"file '{(frames / f'{i:04d}.jpg').as_posix()}'", f"duration {s['end'] - s['start']:.3f}"]
    lines += [f"file '{(frames / '9999.jpg').as_posix()}'", f"duration {assemble.END_S:.3f}", f"file '{(frames / '9999.jpg').as_posix()}'"]
    concat.write_text("\n".join(lines) + "\n", encoding="utf-8")
    stem = f"{sb.slug}.{lang}"
    mp4 = d / f"{stem}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-vf", f"fps={FPS},format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-tune", "stillimage",
                    "-c:a", "aac", "-b:a", "32k", "-t", f"{total:.3f}", "-shortest",
                    "-metadata", f"title={tr(marked.title, lang)}", "-movflags", "+faststart", str(mp4)], check=True)
    (d / f"{stem}.vtt").write_text(captions.vtt(placed, lang), encoding="utf-8")
    chap = [(s["start"], s["end"], tr(st.title, lang)) for s, st in zip(steps, sb.steps)]
    (d / f"{stem}.chapters.vtt").write_text(captions.chapters(chap), encoding="utf-8")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(frames / "0001.jpg"), "-q:v", "4",
                    str(d / f"{stem}.poster.jpg")], check=True)
    meta = {"id": sb.id, "lang": lang, "duration": round(total, 2), "offset": assemble.TITLE_S, "draft": True,
            "chapters": [{"start": a, "title": t} for a, _, t in chap],
            "questions": [{"step": st.id, "time": round(s["end"] - 0.15, 2)} for s, st in zip(steps, sb.steps) if st.question],
            "warnings": []}
    (d / f"{stem}.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False), encoding="utf-8")
    info = h5p.build(marked, lang, d, meta)
    for f in frames.glob("*"):
        f.unlink()
    frames.rmdir()
    return d / info["package"]
