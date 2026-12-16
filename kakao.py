"""카카오톡 '나에게 보내기' 전송 모듈.

필요한 환경변수 (GitHub Secrets에 저장):
  KAKAO_REST_API_KEY   카카오 앱의 REST API 키
  KAKAO_REFRESH_TOKEN  최초 1회 로그인으로 받은 리프레시 토큰
  KAKAO_CLIENT_SECRET  (선택) 앱에서 Client Secret을 켠 경우에만

토큰 값은 절대 로그에 남기지 않는다.
"""
import json
import logging
import os
from dataclasses import dataclass

import requests

from sources.base import Post

logger = logging.getLogger(__name__)

TOKEN_URL = "https://kauth.kakao.com/oauth/token"
MEMO_SEND_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/send"
REQUEST_TIMEOUT_SECONDS = 15
TEXT_LIMIT = 200  # 카카오 텍스트 템플릿 최대 글자 수


class KakaoError(Exception):
    """카카오 API 호출 실패."""


@dataclass
class TokenRefreshResult:
    access_token: str
    # 리프레시 토큰 만료가 1개월 미만으로 남았을 때만 새 값이 온다
    new_refresh_token: str | None


def refresh_access_token(rest_api_key: str, refresh_token: str, client_secret: str = "") -> TokenRefreshResult:
    data = {
        "grant_type": "refresh_token",
        "client_id": rest_api_key,
        "refresh_token": refresh_token,
    }
    if client_secret:
        data["client_secret"] = client_secret
    response = requests.post(TOKEN_URL, data=data, timeout=REQUEST_TIMEOUT_SECONDS)
    if response.status_code != 200:
        # 응답 본문에는 토큰이 없으므로 에러 코드만 남긴다
        raise KakaoError(f"토큰 갱신 실패 (HTTP {response.status_code}): {_error_summary(response)}")
    body = response.json()
    return TokenRefreshResult(
        access_token=body["access_token"],
        new_refresh_token=body.get("refresh_token"),
    )


def _error_summary(response: requests.Response) -> str:
    try:
        body = response.json()
    except ValueError:
        return response.text[:200]
    return f"{body.get('error') or body.get('code')} {body.get('error_description') or body.get('msg')}"


def build_message_text(post: Post, matched_keywords: list[str] | None = None) -> str:
    """알림 본문을 만든다. 공식 글은 앞에 표시를 붙여 커뮤니티 글과 구분한다."""
    badge = "📢 공식" if post.is_official else "💬 커뮤니티"
    star = f"⭐ {', '.join(matched_keywords)}\n" if matched_keywords else ""
    category = f"[{post.category}] " if post.category else ""
    text = f"{star}{badge} | {post.source}\n{category}{post.title}"
    if len(text) > TEXT_LIMIT:
        text = text[: TEXT_LIMIT - 1] + "…"
    return text


def build_template(post: Post, matched_keywords: list[str] | None = None, search_page_url: str = "") -> dict:
    post_link = {"web_url": post.url, "mobile_web_url": post.url}
    template = {
        "object_type": "text",
        "text": build_message_text(post, matched_keywords),
        "link": post_link,
        "button_title": "글 보기",
    }
    if search_page_url:
        # 버튼 2개: 글 보기 + 검색하기
        search_link = {"web_url": search_page_url, "mobile_web_url": search_page_url}
        template["buttons"] = [
            {"title": "글 보기", "link": post_link},
            {"title": "검색하기", "link": search_link},
        ]
    return template


def send_to_me(
    access_token: str,
    post: Post,
    matched_keywords: list[str] | None = None,
    search_page_url: str = "",
) -> None:
    response = requests.post(
        MEMO_SEND_URL,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
        },
        data={"template_object": json.dumps(build_template(post, matched_keywords, search_page_url), ensure_ascii=False)},
        timeout=REQUEST_TIMEOUT_SECONDS,
    )
    if response.status_code != 200 or response.json().get("result_code") != 0:
        raise KakaoError(f"메시지 전송 실패 (HTTP {response.status_code}): {_error_summary(response)}")


def load_credentials_from_env() -> tuple[str, str, str]:
    rest_api_key = os.environ.get("KAKAO_REST_API_KEY", "").strip()
    refresh_token = os.environ.get("KAKAO_REFRESH_TOKEN", "").strip()
    client_secret = os.environ.get("KAKAO_CLIENT_SECRET", "").strip()
    if not rest_api_key or not refresh_token:
        raise KakaoError("KAKAO_REST_API_KEY 또는 KAKAO_REFRESH_TOKEN 환경변수가 없습니다.")
    return rest_api_key, refresh_token, client_secret
