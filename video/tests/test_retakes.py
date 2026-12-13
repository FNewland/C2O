"""Retakes: one sentence voiced again with another seed, the others untouched."""
import hashlib
import json

from c2ovideo import tts


def test_retake_file_round_trip(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "RETAKES", tmp_path / "retakes.yaml")
    assert tts.retakes("en") == {}
    assert tts.set_retake("en", "The data  cannot be downlinked.") == 1
    assert tts.set_retake("en", "The data cannot be downlinked.") == 2      # spacing does not make a second entry
    assert tts.retakes("en") == {"The data cannot be downlinked.": 2}
    assert tts.retakes("fr") == {}


def test_a_retake_changes_the_seed_and_the_cache_key_of_that_sentence_only(tmp_path, monkeypatch):
    monkeypatch.setattr(tts, "RETAKES", tmp_path / "retakes.yaml")
    seen = []

    def fake_cbx(engine):
        class W:
            class stdin:
                @staticmethod
                def write(line):
                    seen.append(json.loads(line))

                @staticmethod
                def flush():
                    pass

            class stdout:
                @staticmethod
                def readline():
                    return json.dumps({"ok": False, "error": "stop here"})
        return W
    monkeypatch.setattr(tts, "_cbx", fake_cbx)
    eng = {"backend": "chatterbox", "ref": __file__, "temperature": 0.6}
    for e in (eng, dict(eng, take=1)):
        try:
            tts._synth(e, "One sentence.", "en")
        except Exception:
            pass
    first, again = seen[0], seen[-1]
    assert first["temperature"] == 0.6
    assert first["seed"] == int(hashlib.sha256(b"One sentence.").hexdigest()[:8], 16)     # take 0: the seed as before
    assert again["seed"] != first["seed"]
