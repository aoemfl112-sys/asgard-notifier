from kakao import TEXT_LIMIT, build_message_text, build_template
from sources.base import Post


def make_post(**overrides):
    values = dict(source="디시 갤러리", post_id="1", title="제목", url="https://example.com/1", category="공식정보")
    values.update(overrides)
    return Post(**values)


def test_message_marks_official_and_community():
    assert build_message_text(make_post(is_official=True)).startswith("📢 공식")
    assert build_message_text(make_post()).startswith("💬 커뮤니티")


def test_message_is_truncated_to_kakao_limit():
    text = build_message_text(make_post(title="가" * 500))
    assert len(text) == TEXT_LIMIT
    assert text.endswith("…")


def test_template_links_to_post():
    template = build_template(make_post())
    assert template["object_type"] == "text"
    assert template["link"]["web_url"] == "https://example.com/1"
