"""새 글을 찾아 카카오톡으로 알림을 보낸다. GitHub Actions가 주기적으로 실행한다.

동작 순서
1. 모든 출처에서 글 목록 수집
2. 검색 페이지용 보관 파일(docs/posts.json)에 추가
3. 기록에 없는 새 글만 골라냄 (첫 실행이면 보내지 않고 기록만 함)
4. 카카오 토큰 갱신 후 새 글을 오래된 순으로 전송 (관심 키워드는 ⭐ 표시)
5. 보낸 글을 기록에 저장
"""
import logging
import os
import sys
from pathlib import Path

import archive
import config
import kakao
import state
import switches
from collect import collect_all
from keywords import find_matched_keywords
from sources.base import Post

logger = logging.getLogger("main")

MAX_SEND_PER_RUN = 10  # 한 번에 너무 많은 알림이 가지 않도록 제한


def find_new_posts(posts: list[Post], sent_keys: set[str]) -> list[Post]:
    """기록에 없는 글만 남기고, 같은 글이 여러 번 나오면 하나만 남긴다."""
    new_posts = []
    seen = set(sent_keys)
    for post in posts:
        if post.unique_key in seen:
            continue
        seen.add(post.unique_key)
        new_posts.append(post)
    # 글 번호가 작을수록 오래된 글 → 오래된 순으로 보낸다
    new_posts.sort(key=lambda p: int(p.post_id))
    return new_posts


def save_new_refresh_token(token: str) -> None:
    """갱신된 리프레시 토큰을 파일로 넘겨 워크플로가 GitHub Secret을 업데이트하게 한다."""
    output_path = os.environ.get("NEW_REFRESH_TOKEN_FILE")
    if not output_path:
        logger.warning("리프레시 토큰이 갱신됐지만 저장할 경로가 없습니다.")
        return
    Path(output_path).write_text(token, encoding="utf-8")
    logger.info("리프레시 토큰이 갱신되어 Secret 업데이트를 요청합니다.")


def send_test_message() -> int:
    """수동 점검용: 가장 최근 공식 글 1건을 카톡으로 보낸다 (기록은 바꾸지 않음)."""
    posts, _ = collect_all()
    official = [p for p in posts if p.is_official] or posts
    latest = max(official, key=lambda p: int(p.post_id))
    rest_api_key, refresh_token, client_secret = kakao.load_credentials_from_env()
    token_result = kakao.refresh_access_token(rest_api_key, refresh_token, client_secret)
    if token_result.new_refresh_token:
        save_new_refresh_token(token_result.new_refresh_token)
    kakao.send_to_me(
        token_result.access_token,
        latest,
        find_matched_keywords(latest, config.WATCH_KEYWORDS),
        config.SEARCH_PAGE_URL,
    )
    logger.info("테스트 전송 완료: %s", latest.title)
    return 0


def run() -> int:
    posts, failed_jobs = collect_all()
    try:
        added = archive.update_archive(posts)
        logger.info("검색 페이지 보관함에 %d건 추가", added)
    except OSError as error:  # 보관 실패가 알림을 막지 않도록
        logger.warning("보관 파일 저장 실패: %s", error)
    sent_keys = state.load_sent_keys()

    if sent_keys is None:
        # 첫 실행: 지금 있는 글은 모두 '이미 본 글'로 기록만 한다
        state.save_sent_keys([p.unique_key for p in posts])
        logger.info("첫 실행: 기존 글 %d건을 기록했습니다. 다음 실행부터 새 글을 알립니다.", len(posts))
        return 0

    new_posts = find_new_posts(posts, set(sent_keys))
    # 꺼둔 알림 종류(및 키워드 전용 모드에서 키워드 없는 글)는 알림 없이 기록만 한다
    muted = [p for p in new_posts if not switches.should_notify(p)]
    if config.ONLY_KEYWORD_POSTS:
        muted += [
            p for p in new_posts
            if p not in muted and not find_matched_keywords(p, config.WATCH_KEYWORDS)
        ]
    if muted:
        sent_keys.extend(p.unique_key for p in muted)
        new_posts = [p for p in new_posts if p not in muted]
        logger.info("알림이 꺼진 종류라 %d건은 기록만 했습니다.", len(muted))
        if not new_posts:
            state.save_sent_keys(sent_keys)
            return 0
    logger.info("새 글 %d건 (수집 실패 출처: %s)", len(new_posts), ", ".join(failed_jobs) or "없음")
    if not new_posts:
        return 0

    rest_api_key, refresh_token, client_secret = kakao.load_credentials_from_env()
    token_result = kakao.refresh_access_token(rest_api_key, refresh_token, client_secret)
    if token_result.new_refresh_token:
        save_new_refresh_token(token_result.new_refresh_token)

    to_send = new_posts[:MAX_SEND_PER_RUN]
    skipped = new_posts[MAX_SEND_PER_RUN:]
    for post in to_send:
        try:
            kakao.send_to_me(
                token_result.access_token,
                post,
                find_matched_keywords(post, config.WATCH_KEYWORDS),
                config.SEARCH_PAGE_URL,
            )
            sent_keys.append(post.unique_key)
            logger.info("전송: %s", post.title)
        except kakao.KakaoError as error:
            # 실패한 글은 기록하지 않아 다음 실행에 다시 시도한다
            logger.error("전송 실패 (%s): %s", post.title, error)
    # 한도를 넘은 글은 알림 없이 기록만 (밀린 글이 계속 쌓이지 않도록)
    sent_keys.extend(p.unique_key for p in skipped)
    if skipped:
        logger.info("한도 초과로 %d건은 알림 없이 기록만 했습니다.", len(skipped))

    state.save_sent_keys(sent_keys)
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        sys.exit(send_test_message() if os.environ.get("SEND_TEST") == "true" else run())
    except kakao.KakaoError as error:
        logger.error("카카오 오류: %s", error)
        sys.exit(1)
