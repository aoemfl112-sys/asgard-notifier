"""관심 키워드 매칭."""
from sources.base import Post


def find_matched_keywords(post: Post, keywords: list[str]) -> list[str]:
    """제목에 들어있는 관심 키워드 목록 (대소문자/띄어쓰기 무시)."""
    normalized_title = post.title.replace(" ", "").lower()
    return [k for k in keywords if k.replace(" ", "").lower() in normalized_title]
