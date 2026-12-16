from datetime import datetime

from archive import merge_posts
from kakao import build_message_text, build_template
from keywords import find_matched_keywords
from sources.base import Post


def make_post(post_id, title="제목", source="디시 갤러리"):
    return Post(source=source, post_id=post_id, title=title, url=f"https://example.com/{post_id}")


def test_merge_adds_only_new_posts_and_updates_changed_title():
    records, added = merge_posts([], [make_post("1"), make_post("2")], datetime(2026, 12, 1, 10, 0))
    assert added == 2
    records, added = merge_posts(records, [make_post("2", title="(수정) 제목"), make_post("3")], datetime(2026, 12, 2, 10, 0))
    assert added == 1
    assert len(records) == 3
    assert records[0]["key"] == "디시 갤러리:3"  # 최신 글이 맨 앞
    assert {r["key"]: r["title"] for r in records}["디시 갤러리:2"] == "(수정) 제목"
    assert {r["key"]: r["seen_at"] for r in records}["디시 갤러리:2"] == "2026-12-01 10:00"  # 처음 본 시각 유지


def test_keyword_match_ignores_spaces_and_case():
    post = make_post("1", title="[정기 점검] 12/17 안내 및 Rune 보상")
    assert find_matched_keywords(post, ["정기점검", "rune", "쿠폰"]) == ["정기점검", "rune"]


def test_message_shows_star_for_keywords():
    text = build_message_text(make_post("1"), ["점검"])
    assert text.startswith("⭐ 점검\n")


def test_search_button_added_only_when_url_set():
    assert "buttons" not in build_template(make_post("1"))
    template = build_template(make_post("1"), [], "https://example.com/search")
    assert [b["title"] for b in template["buttons"]] == ["글 보기", "검색하기"]
