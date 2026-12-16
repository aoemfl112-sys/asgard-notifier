"""네이버 블로그 RSS 수집기."""
import re
import xml.etree.ElementTree as ElementTree

from .base import Post, fetch_text

SOURCE_NAME = "네이버 블로그"


def rss_url(blog_id: str) -> str:
    return f"https://rss.blog.naver.com/{blog_id}.xml"


def parse_rss(xml_text: str) -> list[Post]:
    root = ElementTree.fromstring(xml_text)
    posts = []
    for item in root.iter("item"):
        link = (item.findtext("link") or "").strip()
        # 링크 끝의 숫자가 글 번호 (예: https://blog.naver.com/rsvprzdz/224000000000?fromRss=true)
        match = re.search(r"/(\d+)(?:\?|$)", link)
        if not match:
            continue
        posts.append(
            Post(
                source=SOURCE_NAME,
                post_id=match.group(1),
                title=(item.findtext("title") or "").strip(),
                url=link.split("?")[0],
                category=(item.findtext("category") or "").strip(),
            )
        )
    return posts


def collect(blog_id: str) -> list[Post]:
    return parse_rss(fetch_text(rss_url(blog_id)))
