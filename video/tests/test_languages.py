"""Both languages, everywhere: every storyboard builds an English and a French H5P package with
non-empty content in the right language, and a one-language build never drops the other
language from the published folder, the catalogue or the review page.

Background (winter 2027, WP3): French H5P content went missing on the course site after the
November update. The packages and the publish step are checked here; the Moodle side is
checked by design/moodle/tests. Findings: docs/plan_2027-01/H5P_FR_FINDINGS.md.
"""
from __future__ import annotations

import json
import re
import zipfile

import pytest

from c2ovideo import LANGS, h5p, publish, review, storyboard
from c2ovideo.storyboard import tr

ALL = storyboard.all_storyboards()
FR_WORDS = re.compile(r"\b(le|la|les|des|du|une|et|est|vous|pour|dans|avec|sur|qui|que)\b", re.I)
EN_WORDS = re.compile(r"\b(the|and|is|you|for|with|on|of|to|that|this|in)\b", re.I)


def _bilingual_maps(obj, path=""):
    if isinstance(obj, dict):
        if "en" in obj and set(obj) <= {"en", "fr", "t"}:
            yield path, obj
            return
        for k, v in obj.items():
            yield from _bilingual_maps(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from _bilingual_maps(v, f"{path}[{i}]")


@pytest.mark.parametrize("sb", ALL, ids=lambda s: s.id)
def test_every_text_has_a_french_version(sb):
    """Not only the fields the loader insists on: option feedback, intros and typed text too
    (``tr`` silently falls back to English when French is missing)."""
    missing = [p for p, m in _bilingual_maps(sb.raw) if not (isinstance(m.get("fr"), str) and m["fr"].strip())]
    assert not missing, missing


@pytest.mark.parametrize("sb", ALL, ids=lambda s: s.id)
def test_narration_is_in_the_right_language(sb):
    """Catches a French field holding English (or the two swapped), step by step."""
    for st in sb.steps:
        en, fr = tr(st.say, "en"), tr(st.say, "fr")
        assert en.strip() != fr.strip(), f"{st.id}: French narration identical to English"
        assert len(FR_WORDS.findall(fr)) > len(EN_WORDS.findall(fr)), f"{st.id}: French narration does not read as French"
        assert len(EN_WORDS.findall(en)) > len(FR_WORDS.findall(en)), f"{st.id}: English narration does not read as English"
        if st.question:
            assert tr(st.question["text"], "en") != tr(st.question["text"], "fr"), f"{st.id}: question not translated"


needs_libs = pytest.mark.skipif(not h5p.TEMPLATE.exists(), reason="H5P libraries not downloaded (python -m c2ovideo fetch-h5p)")


def _meta(sb):
    qs = [s for s in sb.steps if s.question]
    return {"chapters": [{"start": 3.2, "title": "x"}], "duration": 120.0,
            "questions": [{"step": s.id, "time": 10.0 + i} for i, s in enumerate(qs)]}


@needs_libs
@pytest.mark.parametrize("sb", ALL, ids=lambda s: s.id)
def test_h5p_content_in_each_language(sb):
    for lang in LANGS:
        c = h5p.content(sb, lang, _meta(sb), "videos/v.mp4", "videos/v.vtt", "images/p.jpg")
        hj = h5p.h5p_json(sb, lang, [])
        iv = c["interactiveVideo"]
        assert hj["language"] == hj["defaultLanguage"] == lang
        assert hj["title"] == tr(sb.title, lang) and hj["title"].strip()
        assert iv["video"]["startScreenOptions"]["title"] == tr(sb.title, lang)
        assert iv["video"]["textTracks"]["videoTrack"][0]["srcLang"] == lang
        acts = iv["assets"]["interactions"]
        assert len(acts) == sum(1 for s in sb.steps if s.question)
        for act, st in zip(acts, [s for s in sb.steps if s.question]):
            body = json.dumps(act["action"]["params"], ensure_ascii=False)
            text = tr(st.question["text"], lang)
            assert text.split()[0] in body, f"{st.id} [{lang}]: question text missing from the package"
            assert act["action"]["metadata"]["title"] == tr(st.title, lang)
        if lang == "fr":
            assert c["l10n"]["mute"] == "Couper le son"
            for kind in ("multichoice", "truefalse"):
                for act in acts:
                    if act["libraryTitle"] == h5p.LIBS[kind][3]:
                        body = json.dumps(act["action"]["params"])
                        assert '"Check"' not in body and '"Retry"' not in body, f"{sb.id}: English buttons in a French question"


@needs_libs
@pytest.mark.parametrize("vid", ["V-CRS-02", "V-SCDF-01", "V-CNSL-04"])
def test_package_builds_in_both_languages(tmp_path, vid):
    sb = storyboard.load(vid)
    for lang in LANGS:
        stem = f"{sb.slug}.{lang}"
        (tmp_path / f"{stem}.mp4").write_bytes(b"\0" * 64)
        (tmp_path / f"{stem}.vtt").write_text("WEBVTT\n\n", encoding="utf-8")
        (tmp_path / f"{stem}.poster.jpg").write_bytes(b"\xff\xd8\xff")
        h5p.build(sb, lang, tmp_path, _meta(sb))
        pkg = tmp_path / f"{stem}.h5p"
        assert h5p.check_package(pkg, lang) == ""
        with zipfile.ZipFile(pkg) as z:
            c = json.loads(z.read("content/content.json"))
        assert c["interactiveVideo"]["video"]["startScreenOptions"]["title"] == tr(sb.title, lang)


# ---------------------------------------------------------------- publish and review keep both languages
def _fake_build(folder, sb, lang, tag="new"):
    folder.mkdir(parents=True, exist_ok=True)
    stem = f"{sb.slug}.{lang}"
    with zipfile.ZipFile(folder / f"{stem}.h5p", "w") as z:
        z.writestr("h5p.json", json.dumps({"language": lang}))
        z.writestr("content/content.json", json.dumps({"interactiveVideo": {"video": {"files": [{"path": f"videos/{stem}.mp4"}]}}}))
        z.writestr(f"content/videos/{stem}.mp4", tag.encode() * 8)
    for ext in ("mp4", "vtt", "chapters.vtt", "poster.jpg", "transcript.md"):
        (folder / f"{stem}.{ext}").write_text(tag, encoding="utf-8")
    (folder / f"{stem}.json").write_text(json.dumps({"duration": 60.0, "chapters": [], "questions": []}), encoding="utf-8")


def test_an_english_only_publish_keeps_the_french_video(tmp_path, monkeypatch):
    monkeypatch.setattr(h5p, "export_libraries", lambda dst: [])
    sb = storyboard.load("V-CRS-02")
    full, dest = tmp_path / "full", tmp_path / "site"
    _fake_build(full, sb, "en", "old")
    _fake_build(full, sb, "fr", "old")
    publish.publish(sb, full, dest)
    en_only = tmp_path / "en_only"
    _fake_build(en_only, sb, "en", "new")                  # a LANG_ONLY=en run on a clean out/
    target = publish.publish(sb, en_only, dest)
    assert publish.built_langs(sb, target) == ["en", "fr"]
    assert (target / f"{sb.slug}.en.mp4").read_text() == "new"
    assert (target / f"{sb.slug}.fr.mp4").read_text() == "old"
    cat = json.loads((dest / "catalog.json").read_text(encoding="utf-8"))
    entry = next(v for v in cat["videos"] if v["id"] == sb.id)
    assert sorted(entry["langs"]) == ["en", "fr"]          # the catalogue lists both languages


def test_a_broken_package_is_not_counted_as_built(tmp_path):
    sb = storyboard.load("V-CRS-02")
    _fake_build(tmp_path, sb, "en")
    _fake_build(tmp_path, sb, "fr")
    (tmp_path / f"{sb.slug}.fr.h5p").write_bytes(b"")
    assert publish.built_langs(sb, tmp_path) == ["en"]


def test_an_english_only_build_keeps_the_french_review(tmp_path, monkeypatch):
    sb = storyboard.load("V-CRS-02")
    rd = tmp_path / "review"
    rd.mkdir()
    old = {"id": sb.id, "steps": [{"id": st.id, "en": {"say": "old"}, "fr": {"say": "ancien", "sentences": [{"audio": f"{st.id}.fr.0.mp3"}]}}
                                  for st in sb.steps]}
    (rd / "review.json").write_text(json.dumps(old), encoding="utf-8")
    (rd / f"{sb.steps[0].id}.fr.0.mp3").write_bytes(b"mp3")
    (rd / f"{sb.steps[0].id}.en.0.mp3").write_bytes(b"mp3")
    monkeypatch.setattr(review.tts, "engine_for", lambda lang: {"backend": "silence"})
    review.build(sb, {"en": {}}, tmp_path)
    data = json.loads((rd / "review.json").read_text(encoding="utf-8"))
    assert all(r["fr"]["say"] == "ancien" for r in data["steps"])
    assert (rd / f"{sb.steps[0].id}.fr.0.mp3").exists()
    assert not (rd / f"{sb.steps[0].id}.en.0.mp3").exists()   # English is rebuilt (here: no sentences)
