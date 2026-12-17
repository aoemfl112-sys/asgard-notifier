"""저장해 둔 실제 페이지로 파서가 글 목록을 제대로 뽑는지 확인한다."""
from pathlib import Path

from sources import dcinside, naver_blog

FIXTURES = Path(__file__).parent / "fixtures"


def test_naver_rss_parses_posts():
    posts = naver_blog.parse_rss((FIXTURES / "naver_rss.xml").read_text(encoding="utf-8"))
    assert len(posts) > 0
    first = posts[0]
    assert first.post_id.isdigit()
    assert first.url.startswith("https://blog.naver.com/rsvprzdz/")
    assert "?" not in first.url
    assert first.title


def test_dc_list_excludes_pinned_notice_and_parses_rows():
    html = (FIXTURES / "dc_list.html").read_text(encoding="utf-8")
    posts = dcinside.parse_list(html, "asgardnexon", "공식정보")
    assert len(posts) > 0
    assert all(p.post_id.isdigit() for p in posts)
    assert "58996" not in {p.post_id for p in posts}  # 상단 고정 공지 제외
    assert posts[0].url == f"https://gall.dcinside.com/mgallery/board/view/?id=asgardnexon&no={posts[0].post_id}"
    assert all(p.category == "공식정보" for p in posts)


def test_unique_key_includes_source():
    html = (FIXTURES / "dc_list.html").read_text(encoding="utf-8")
    post = dcinside.parse_list(html, "asgardnexon", "공식정보")[0]
    assert post.unique_key == f"디시 갤러리:{post.post_id}"


def test_dc_all_list_reads_category_and_filters_keywords():
    html = (FIXTURES / "dc_all.html").read_text(encoding="utf-8")
    posts = dcinside.parse_list(html, "asgardnexon", None)
    assert any(p.category == "일반" for p in posts)
    assert dcinside.title_has_keyword("[정기 점검] 12/17 안내", ["[정기점검]"])
    assert not dcinside.title_has_keyword("이벤트 맵도 유저가 돈내고 여는 갓겜", ["[이벤트]", "이벤트 안내"])
