"""알림 켜기/끄기 스위치.

GitHub 저장소의 Actions 변수(Settings > Secrets and variables > Actions > Variables)로 조절한다.
  NOTIFY_ENABLED : "off"면 모든 카톡 알림을 끈다 (기본: 켜짐)
  NOTIFY_OFF     : 끌 알림 종류를 쉼표로 나열 (예: "공략,블로그")
                   종류: 공식정보, 이벤트, 공략, 블로그, 키워드글
알림을 끈 동안의 글도 검색 페이지에는 계속 쌓이고, 다시 켰을 때 밀린 알림이 한꺼번에 오지 않는다.
"""
import os

from sources.base import Post

ALL_GROUPS = ("공식정보", "이벤트", "공략", "블로그", "키워드글")
OFF_WORDS = {"off", "false", "0", "끔", "꺼짐", "no"}


def notification_group(post: Post) -> str:
    """글이 어떤 알림 종류에 속하는지."""
    if post.source == "네이버 블로그":
        return "블로그"
    if post.category in ("공식정보", "이벤트", "공략"):
        return post.category
    # 디시 전체 글 중 공지성 키워드로 걸러진 글
    return "키워드글"


def is_all_notifications_on(env: dict | None = None) -> bool:
    value = (env if env is not None else os.environ).get("NOTIFY_ENABLED", "")
    return value.strip().lower() not in OFF_WORDS


def muted_groups(env: dict | None = None) -> set[str]:
    raw = (env if env is not None else os.environ).get("NOTIFY_OFF", "")
    return {item.strip() for item in raw.replace("，", ",").split(",") if item.strip()}


def should_notify(post: Post, env: dict | None = None) -> bool:
    if not is_all_notifications_on(env):
        return False
    return notification_group(post) not in muted_groups(env)
