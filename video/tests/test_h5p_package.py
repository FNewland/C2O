"""A failed build must not leave a broken package behind, and a broken package must count as unbuilt."""
import json
import zipfile

import pytest

from c2ovideo import h5p, storyboard


def _pkg(path, lang="fr", video=b"x" * 10):
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("h5p.json", json.dumps({"language": lang}))
        z.writestr("content/content.json", json.dumps(
            {"interactiveVideo": {"video": {"files": [{"path": f"videos/v.{lang}.mp4"}]}}}))
        if video is not None:
            z.writestr(f"content/videos/v.{lang}.mp4", video)
    return path


def test_check_package(tmp_path):
    assert h5p.check_package(_pkg(tmp_path / "a.h5p"), "fr") == ""
    assert "language" in h5p.check_package(_pkg(tmp_path / "b.h5p", lang="en"), "fr")
    assert "no video" in h5p.check_package(_pkg(tmp_path / "c.h5p", video=None), "fr")
    assert "no video" in h5p.check_package(_pkg(tmp_path / "d.h5p", video=b""), "fr")
    (tmp_path / "e.h5p").write_bytes(b"")
    assert "not a readable" in h5p.check_package(tmp_path / "e.h5p", "fr")


@pytest.mark.skipif(not h5p.TEMPLATE.exists(), reason="H5P libraries not downloaded (python -m c2ovideo fetch-h5p)")
def test_failed_build_keeps_the_previous_package(tmp_path):
    sb = storyboard.load("V-DES-02")
    qs = [s for s in sb.steps if s.question]
    meta = {"chapters": [{"start": 0, "title": "a"}], "duration": 60.0,
            "questions": [{"step": s.id, "time": 5.0 + i} for i, s in enumerate(qs)]}
    stem = f"{sb.slug}.fr"
    for ext in ("mp4", "vtt", "poster.jpg"):
        (tmp_path / f"{stem}.{ext}").write_bytes(b"data")
    h5p.build(sb, "fr", tmp_path, meta)
    pkg = tmp_path / f"{stem}.h5p"
    good = pkg.read_bytes()
    assert h5p.check_package(pkg, "fr") == ""
    (tmp_path / f"{stem}.poster.jpg").unlink()          # the next build fails half-way
    with pytest.raises(FileNotFoundError):
        h5p.build(sb, "fr", tmp_path, meta)
    assert pkg.read_bytes() == good                       # the French package is still the good one
    assert not (tmp_path / f"{stem}.h5p.part").exists()
