"""수집한 글을 검색 페이지용 파일(docs/posts.json)에 계속 쌓아둔다.

검색 페이지(docs/index.html)가 이 파일을 읽어서 브라우저에서 바로 검색한다.
"""
import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sources.base import Post

logger = logging.getLogger(__name__)

ARCHIVE_FILE = Path(__file__).parent / "docs" / "posts.json"
MAX_ARCHIVE_POSTS = 5000  # 페이지가 너무 무거워지지 않도록 최근 글만 보관
KST = timezone(timedelta(hours=9))


def load_archive(path: Path = ARCHIVE_FILE) -> list[dict]:
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        logger.warning("보관 파일을 읽지 못해 새로 시작합니다: %s", error)
        return []


def post_to_record(post: Post, seen_at: str) -> dict:
    return {
        "key": post.unique_key,
        "source": post.source,
        "category": post.category,
        "title": post.title,
        "url": post.url,
        "official": post.is_official,
        "seen_at": seen_at,  # 처음 수집한 시각 (한국 시간)
    }


def merge_posts(records: list[dict], posts: list[Post], now: datetime | None = None) -> tuple[list[dict], int]:
    """새 글만 추가하고, 이미 있는 글은 제목이 바뀌었으면 제목만 갱신한다.

    반환: (갱신된 기록 목록, 새로 추가된 개수)
    """
    seen_at = (now or datetime.now(KST)).strftime("%Y-%m-%d %H:%M")
    by_key = {record["key"]: record for record in records}
    added = 0
    for post in posts:
        existing = by_key.get(post.unique_key)
        if existing is None:
            record = post_to_record(post, seen_at)
            records.append(record)
            by_key[post.unique_key] = record
            added += 1
        elif existing["title"] != post.title:
            existing["title"] = post.title  # 예: "(수정)"이 붙은 공지
    # 최신 글이 앞에 오도록 정렬 (같은 시각이면 글 번호 큰 순)
    records.sort(key=lambda r: (r["seen_at"], int(r["key"].rsplit(":", 1)[1])), reverse=True)
    return records[:MAX_ARCHIVE_POSTS], added


def update_archive(posts: list[Post], path: Path = ARCHIVE_FILE) -> int:
    records, added = merge_posts(load_archive(path), posts)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(records, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return added
