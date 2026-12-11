"""The video page follows the 12-week term: every storyboard is placed once, in its own week."""
import pytest

from c2ovideo import order, storyboard


def test_every_storyboard_is_placed_once_in_its_week():
    assert order.problems(storyboard.all_storyboards()) == []


def test_catalogue_is_sorted_into_term_order():
    cat = {"videos": [{"id": "V-OPS-10", "week": 5}, {"id": "V-SCDF-24", "week": 4}, {"id": "V-DES-01", "week": 1},
                      {"id": "V-OPS-01", "week": 2}]}
    order.sort_catalog(cat)
    assert [v["id"] for v in cat["videos"]] == ["V-DES-01", "V-SCDF-24", "V-OPS-01", "V-OPS-10"]
    assert [v["week"] for v in cat["videos"]] == [order.place(v["id"])[0] for v in cat["videos"]]
    assert cat["weeks"][0]["week"] == 1 and cat["weeks"][0]["title"]["fr"]


def test_operations_come_after_the_design_videos():
    last_design = max(order.place(sb.id)[0] for sb in storyboard.all_storyboards() if sb.id.startswith(("V-DES", "V-SCDF")))
    first_ops = min(order.place(sb.id)[0] for sb in storyboard.all_storyboards() if sb.id.startswith("V-OPS"))
    assert first_ops >= last_design


WP1 = storyboard.REPO / "design/docs/orbit_north/winter2027/course_order_winter2027.yaml"


@pytest.mark.skipif(not WP1.exists(), reason="WP1's winter 2027 course order is not in this checkout")
def test_course_order_matches_the_winter_2027_schedule():
    """The video page and WP1's schedule (which the Moodle build reads) put every video in the same
    week. WP1 still names the new videos NEW-…; new_video_ids.yaml translates them."""
    import yaml
    wp1 = yaml.safe_load(WP1.read_text(encoding="utf-8"))
    theirs = {int(w["week"]): sorted(order.pipeline_id(v) for v in w.get("videos") or []) for w in wp1["weeks"]}
    ours = {int(w["week"]): sorted(v for v in w.get("videos") or []) for w in
            yaml.safe_load(order.FILE.read_text(encoding="utf-8"))["weeks"]}
    assert ours == theirs


def test_twelve_weeks_pdr_in_six_operations_from_seven():
    ws = order.weeks()
    assert [w["week"] for w in ws] == list(range(1, 13))
    assert all(w["title"].get("en") and w["title"].get("fr") for w in ws)
    assert order.place("V-CRS-03")[0] < 6 <= order.place("V-SCDF-24")[0]      # PDR brief before week 6
    assert order.place("V-OPS-14")[0] == 7 and order.place("V-OPS-01")[0] == 7


def test_every_new_video_has_its_storyboard_and_week():
    ids = order.new_ids()
    assert len(ids) == 28 and len({e["id"] for e in ids.values()}) == 28
    for new, e in ids.items():
        sb = storyboard.load(e["id"])
        assert sb.raw.get("new_id") == new, (e["id"], new)
        assert order.place(e["id"])[0] == e["week"] == sb.week, (e["id"], new)
        assert bool(sb.raw.get("hold")) == bool(e["waits_on"]), f"{e['id']}: held exactly when it waits on another package"
