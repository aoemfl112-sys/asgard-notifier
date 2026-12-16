"""디시인사이드 마이너 갤러리 말머리별 목록 수집기."""
from bs4 import BeautifulSoup

from .base import Post, fetch_text

SOURCE_NAME = "디시 갤러리"
BASE_URL = "https://gall.dcinside.com"


def list_url(gallery_id: str, head_id: int) -> str:
    return f"{BASE_URL}/mgallery/board/lists/?id={gallery_id}&search_head={head_id}"


def view_url(gallery_id: str, post_no: str) -> str:
    return f"{BASE_URL}/mgallery/board/view/?id={gallery_id}&no={post_no}"


def parse_list(html: str, gallery_id: str, head_name: str, is_official: bool = False) -> list[Post]:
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
        posts.append(
            Post(
                source=SOURCE_NAME,
                post_id=post_no,
                title=link.get_text(strip=True),
                url=view_url(gallery_id, post_no),
                category=head_name,
                is_official=is_official,
            )
        )
    return posts


def collect(gallery_id: str, head_id: int, head_name: str, is_official: bool = False) -> list[Post]:
    html = fetch_text(list_url(gallery_id, head_id))
    return parse_list(html, gallery_id, head_name, is_official)
