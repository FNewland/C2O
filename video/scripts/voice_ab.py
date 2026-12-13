"""Compare English narration settings and reference recordings for the cloned voice, by ear.

    python3 video/scripts/voice_ab.py --ref ~/Desktop/take1.wav --ref ~/Desktop/take2.wav --ref ~/Desktop/take3.wav
    python3 video/scripts/voice_ab.py                  # the current reference only, new settings
    python3 video/scripts/voice_ab.py --quick ...      # three sentences instead of ten

Writes one WAV per variant and sentence to video/out/voice_ab/ and a page, index.html, that
plays them side by side with the sentence text. Open the page, listen for the vowels that
slip (data, path, pass, can't, last, after, water, battery, schedule), and pick the variant
that stays British on every sentence. The script prints what to put in voices.yaml (en:)
and how to install the chosen recording. Nothing is cached, so the main narration cache is
untouched.

What matters in a reference recording (Chatterbox 0.1.x): the model listens to the first 6
seconds for the delivery and accent and the first 10 seconds for the timbre; anything after
that is ignored. So a take must start with speech at once, and its opening seconds must carry
the accent wanted.

Settings (English-only model throughout; the multilingual model was the one that sounded
Australian in November):
  C   exaggeration 0.35, cfg 0.6, temperature 0.8   (what the videos use now)
  E   exaggeration 0.35, cfg 0.6, temperature 0.6   (steadier: fewer sentences that wander)
  F   exaggeration 0.30, cfg 0.7, temperature 0.5   (steadiest, follows the recording closely; can sound flat)
  G   exaggeration 0.25, cfg 0.5, temperature 0.6   (calm delivery, default pacing)
  H   exaggeration 0.25, cfg 0.9, temperature 0.4   (holds hardest to the recording's own accent; may sound stiff)
"""
from __future__ import annotations

import argparse
import hashlib
import html
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from c2ovideo import tts  # noqa: E402

SENTENCES = [
    "The operator then commands fine pointing, and the attitude error falls below one tenth of a degree.",
    "Before the pass, the team checks the battery state of charge and the temperature of the payload.",
    "Lake ice and open water look very different at short-wave infrared wavelengths, which is why the second camera matters.",
    "The data cannot be downlinked until the last pass of the day, after the antenna has been deployed.",
    "Ask the flight director first; the schedule can't change halfway through a contact.",
    "Start with the mass budget, then add a margin of ten per cent and compare the total with the launch limit.",
    "A new orbit was chosen because the path over northern Canada gave four more passes a day.",
    "Write down what you decided, who was in the room, and the number that settled it.",
    # short vowels, where a New Zealand colouring shows first (ten, set, check, six, this, back)
    "Set the limit to ten, check the next seven entries, and send the rest back.",
    "This is the sixth pass; the pen plot is fixed, and the dish is still tracking.",
]
SETTINGS = {
    "C_now_0.35_0.6_t0.8": dict(exaggeration=0.35, cfg_weight=0.6, temperature=0.8),
    "E_0.35_0.6_t0.6": dict(exaggeration=0.35, cfg_weight=0.6, temperature=0.6),
    "F_0.30_0.7_t0.5": dict(exaggeration=0.30, cfg_weight=0.7, temperature=0.5),
    "G_0.25_0.5_t0.6": dict(exaggeration=0.25, cfg_weight=0.5, temperature=0.6),
    "H_0.25_0.9_t0.4": dict(exaggeration=0.25, cfg_weight=0.9, temperature=0.4),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref", type=Path, action="append", default=[],
                    help="a new English reference recording (repeat for several takes)")
    ap.add_argument("--no-current", action="store_true", help="leave out the reference in use now")
    ap.add_argument("--quick", action="store_true", help="three sentences only")
    ap.add_argument("--fresh", action="store_true", help="voice every clip again")
    ap.add_argument("--out", type=Path, default=HERE / "out" / "voice_ab")
    a = ap.parse_args()
    base = tts.engine_for("en", None)
    if base.get("backend") != "chatterbox":
        raise SystemExit("voices.yaml en: is not a chatterbox voice")
    refs: dict[str, str] = {}
    if not a.no_current:
        refs["current"] = str(tts._ref_path(base))
    for i, r in enumerate(a.ref, 1):
        p = r.expanduser().resolve()
        if not p.is_file():
            raise SystemExit(f"no such recording: {p}")
        refs[f"take{i}"] = str(p)
    if not refs:
        raise SystemExit("nothing to compare: give --ref, or drop --no-current")
    sents = SENTENCES[:3] if a.quick else SENTENCES
    a.out.mkdir(parents=True, exist_ok=True)
    rows = []
    total = len(refs) * len(SETTINGS) * len(sents)
    done = 0
    for rname, ref in refs.items():
        for sname, st in SETTINGS.items():
            # the recording's content is part of the clip name, so clips of an earlier take are never reused
            name = f"{rname}-{hashlib.sha256(Path(ref).read_bytes()).hexdigest()[:8]}__{sname}"
            files = []
            for i, s in enumerate(sents, 1):
                eng = dict(base, model="english", ref=ref, **st)
                f = a.out / f"{name}__s{i}.wav"
                # a clip already made is kept, so a run that stopped carries on where it was
                if a.fresh or not f.exists() or f.stat().st_size < 2000:
                    tts.write_wav(f, tts._trim(tts._synth(eng, s, "en")))
                files.append(f.name)
                done += 1
                print(f"\r{done}/{total} {name} sentence {i}   ", end="", flush=True)
            rows.append((rname, sname, st, files))
    print()
    cells = "".join(f"<th scope='col'>{i}. {html.escape(s)}</th>" for i, s in enumerate(sents, 1))
    body = ""
    for rname, sname, st, files in rows:
        label = f"{rname}: {sname.split('_')[0]} (exaggeration {st['exaggeration']}, cfg {st['cfg_weight']}, temperature {st['temperature']})"
        body += f"<tr><th scope='row'>{html.escape(label)}</th>" + "".join(
            f"<td><audio controls preload='none' src='{html.escape(f)}'></audio></td>" for f in files) + "</tr>\n"
    page = ("<!doctype html><html lang='en'><meta charset='utf-8'><title>Voice comparison</title>"
            "<style>body{font:15px system-ui;margin:1.5rem}table{border-collapse:collapse}"
            "th,td{border:1px solid #bbb;padding:.4rem;vertical-align:top;text-align:left}"
            "thead th{font-weight:400;max-width:15rem;min-width:13rem}audio{width:13rem}</style>"
            "<h1>Voice comparison (English)</h1><p>Each row is one recording with one group of settings. "
            "Listen across a row: the right row sounds like you, and British, on every sentence.</p>"
            f"<table><thead><tr><th scope='col'>Recording and settings</th>{cells}</tr></thead><tbody>{body}</tbody></table>"
            "<h2>Recordings compared</h2><ul>"
            + "".join(f"<li>{html.escape(k)}: {html.escape(v)}</li>" for k, v in refs.items()) + "</ul></html>")
    (a.out / "index.html").write_text(page, encoding="utf-8")
    print(f"\nOpen and listen:  open {a.out / 'index.html'}")
    print("\nThen, for the row you choose:")
    print("  1. recording: cp <that take>.wav ~/.cache/c2o-video/voices/franz_en.wav   (not needed for 'current')")
    print("  2. settings, in video/voices.yaml under en:  exaggeration, cfg_weight and temperature of that row")
    print("  3. one video to confirm:  python -m c2ovideo build V-CRS-02 --lang en")
    print("A sentence that still slips afterwards:  python -m c2ovideo retake V-CRS-02 \"words from it\"")


if __name__ == "__main__":
    main()
