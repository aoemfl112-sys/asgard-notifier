"""디시인사이드 마이너 갤러리 말머리별 목록 수집기."""
from bs4 import BeautifulSoup

from .base import Post, fetch_text

SOURCE_NAME = "디시 갤러리"
BASE_URL = "https://gall.dcinside.com"


def list_url(gallery_id: str, head_id: int | None = None) -> str:
    """head_id가 없으면 전체 글 목록."""
    url = f"{BASE_URL}/mgallery/board/lists/?id={gallery_id}"
    return url if head_id is None else f"{url}&search_head={head_id}"


def view_url(gallery_id: str, post_no: str) -> str:
    return f"{BASE_URL}/mgallery/board/view/?id={gallery_id}&no={post_no}"


def parse_list(html: str, gallery_id: str, head_name: str | None, is_official: bool = False) -> list[Post]:
    """head_name이 None이면 각 글의 말머리를 목록에서 그대로 읽는다."""
    soup = BeautifulSoup(html, "html.parser")
    posts = []
    # 실제 글 행만 선택 (설문/광고 행은 us-post 클래스가 없음)
    for row in soup.select("tr.ub-content.us-post"):
        post_no = row.get("data-no", "")
        # 상단 고정 공지(icon_notice)는 매번 보이므로 제외
        if not post_no.isdigit() or row.get("data-type") == "icon_notice":
            continue
        link = row.select_one("td.gall_tit a")
        if link is None:
            continue
        if head_name is None:
            subject_cell = row.select_one("td.gall_subject")
            category = subject_cell.get_text(strip=True) if subject_cell else ""
        else:
            category = head_name
        posts.append(
            Post(
                source=SOURCE_NAME,
                post_id=post_no,
                title=link.get_text(strip=True),
                url=view_url(gallery_id, post_no),
                category=category,
                is_official=is_official,
            )
        )
    return posts


def collect(gallery_id: str, head_id: int, head_name: str, is_official: bool = False) -> list[Post]:
    html = fetch_text(list_url(gallery_id, head_id))
    return parse_list(html, gallery_id, head_name, is_official)


def title_has_keyword(title: str, keywords: list[str]) -> bool:
    """띄어쓰기를 무시하고 제목에 키워드가 하나라도 있는지."""
    normalized = title.replace(" ", "")
    return any(k.replace(" ", "") in normalized for k in keywords)


def collect_keyword_posts(gallery_id: str, keywords: list[str]) -> list[Post]:
    """전체 글 목록에서 공지성 키워드가 제목에 있는 글만 고른다."""
    posts = parse_list(fetch_text(list_url(gallery_id)), gallery_id, None)
    return [p for p in posts if title_has_keyword(p.title, keywords)]
