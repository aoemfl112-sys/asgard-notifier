"""모든 수집기가 공통으로 쓰는 글 정보 구조와 HTTP 헬퍼."""
from dataclasses import dataclass
import logging

import requests

logger = logging.getLogger(__name__)

# 일반 브라우저처럼 보이도록 하는 User-Agent (일부 사이트는 기본 UA를 차단함)
BROWSER_USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
)
REQUEST_TIMEOUT_SECONDS = 20


@dataclass(frozen=True)
class Post:
    source: str      # 출처 표시용 이름 (예: "넥슨 공지")
    post_id: str     # 출처 안에서 고유한 글 번호 (중복 알림 방지에 사용)
    title: str
    url: str
    category: str = ""   # 말머리/분류 (예: "점검", "공식정보")
    is_official: bool = False  # 공식 출처 여부 (커뮤니티 글과 구분 표시용)

    @property
    def unique_key(self) -> str:
        """출처까지 포함한 전역 고유 키."""
        return f"{self.source}:{self.post_id}"


def fetch_text(url: str) -> str:
    """일반 HTTP GET으로 페이지 본문을 가져온다. 실패하면 예외를 그대로 올린다."""
    response = requests.get(
        url,
        headers={"User-Agent": BROWSER_USER_AGENT},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    response.encoding = response.encoding or "utf-8"
    return response.text
