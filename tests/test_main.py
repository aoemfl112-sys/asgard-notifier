from main import find_new_posts
from sources.base import Post


def make_post(post_id, source="디시 갤러리"):
    return Post(source=source, post_id=post_id, title=f"글{post_id}", url=f"https://example.com/{post_id}")


def test_only_unsent_posts_are_returned_oldest_first():
    posts = [make_post("30"), make_post("10"), make_post("20")]
    new_posts = find_new_posts(posts, {"디시 갤러리:20"})
    assert [p.post_id for p in new_posts] == ["10", "30"]


def test_duplicate_posts_are_sent_once():
    posts = [make_post("10"), make_post("10")]
    assert len(find_new_posts(posts, set())) == 1


def test_same_id_from_different_source_is_not_duplicate():
    posts = [make_post("10"), make_post("10", source="네이버 블로그")]
    assert len(find_new_posts(posts, set())) == 2
