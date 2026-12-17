"""모든 출처에서 최신 글 목록을 모은다.

한 출처가 실패해도 나머지 출처는 계속 수집하도록 출처별로 예외를 처리한다.
실행: python collect.py  (수집 결과를 화면에 출력)
"""
import logging
from typing import Callable

import config
from sources import dcinside, naver_blog
from sources.base import Post

logger = logging.getLogger("collect")


def build_jobs() -> list[tuple[str, Callable[[], list[Post]]]]:
    """(작업 이름, 수집 함수) 목록을 설정에서 만든다."""
    jobs = []
    for blog_id in config.NAVER_BLOG_IDS:
        jobs.append((f"네이버 블로그 {blog_id}", lambda b=blog_id: naver_blog.collect(b)))
    for head_id, head_name, is_official in config.DC_HEADS:
        jobs.append(
            (
                f"디시 {head_name}",
                lambda h=head_id, n=head_name, o=is_official: dcinside.collect(
                    config.DC_GALLERY_ID, h, n, o
                ),
            )
        )
    jobs.append(
        (
            "디시 전체(키워드)",
            lambda: dcinside.collect_keyword_posts(config.DC_GALLERY_ID, config.DC_ALL_POSTS_KEYWORDS),
        )
    )
    return jobs


def collect_all() -> tuple[list[Post], list[str]]:
    """모든 출처를 수집해 (글 목록, 실패한 작업 이름 목록)을 돌려준다."""
    all_posts: list[Post] = []
    failed_jobs: list[str] = []
    for job_name, job in build_jobs():
        try:
            posts = job()
            logger.info("%s: %d건 수집", job_name, len(posts))
            all_posts.extend(posts)
        except Exception as error:  # 한 출처의 실패가 전체를 멈추지 않도록
            logger.warning("%s 수집 실패: %s", job_name, error)
            failed_jobs.append(job_name)
    return all_posts, failed_jobs


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    posts, failed = collect_all()
    for post in posts:
        print(f"[{post.source}/{post.category}] {post.title} - {post.url}")
    if failed:
        print("실패:", ", ".join(failed))
