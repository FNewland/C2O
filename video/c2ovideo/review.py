"""Narration review data: EN and FR side by side, sentence audio, risky tokens.

The welcome page shows it to instructors at /videos/<id>/review, plays every
sentence, and saves a note per step and language. ``python -m c2ovideo
reviews`` prints the open notes so the storyboard can be fixed and re-rendered.
"""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

from . import LANGS, lexicon, tts
from .storyboard import Storyboard, tr


def build(sb: Storyboard, clips: dict[str, dict[str, list[tts.Clip]]], out: Path) -> Path:
    """``clips[lang][step_id]``; writes ``out/review/`` (review.json + mp3 per sentence)."""
    rd = out / "review"
    # A one-language build (--lang en, LANG_ONLY=en) keeps the other language's review as it was:
    # the French narration is reviewed first, and an English re-render must not erase it.
    kept: dict = {}
    if rd.exists():
        missing = [l for l in LANGS if l not in clips]
        if missing and (rd / "review.json").exists():
            old = json.loads((rd / "review.json").read_text(encoding="utf-8"))
            kept = {(r["id"], l): r[l] for r in old.get("steps", []) for l in missing if l in r}
            keep = rd.parent / "review.keep"
            shutil.rmtree(keep, ignore_errors=True)
            keep.mkdir()
            for l in missing:
                for f in rd.glob(f"*.{l}.*.mp3"):
                    shutil.copy2(f, keep / f.name)
            shutil.rmtree(rd)
            keep.rename(rd)
        else:
            shutil.rmtree(rd)
    rd.mkdir(parents=True, exist_ok=True)
    steps = []
    for st in sb.steps:
        row = {"id": st.id}
        for lang in LANGS:
            if lang not in clips and (st.id, lang) in kept:
                row[lang] = kept[(st.id, lang)]
                continue
            sent = []
            for i, c in enumerate(clips.get(lang, {}).get(st.id, [])):
                name = f"{st.id}.{lang}.{i}.mp3"
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(c.path), "-b:a", "64k", str(rd / name)], check=True)
                sent.append({"text": c.text, "spoken": c.spoken, "audio": name, "seconds": round(c.seconds, 2)})
            row[lang] = {"title": tr(st.title, lang), "say": tr(st.say, lang), "sentences": sent,
                         "unknown": lexicon.unknown_tokens(tr(st.say, lang), lang)}
            if st.question:
                q = st.question
                row[lang]["question"] = {"type": q["type"], "text": tr(q["text"], lang),
                                         "options": [tr(o["text"], lang) for o in q.get("options", [])]}
        steps.append(row)
    data = {"id": sb.id, "title": {l: tr(sb.title, l) for l in LANGS}, "steps": steps,
            "voices": {l: {k: v for k, v in tts.engine_for(l).items()} for l in LANGS}}
    (rd / "review.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    return rd
