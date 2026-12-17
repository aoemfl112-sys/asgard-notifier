from sources.base import Post
from switches import notification_group, should_notify


def make_post(source="디시 갤러리", category="공식정보"):
    return Post(source=source, post_id="1", title="t", url="u", category=category)


def test_groups():
    assert notification_group(make_post()) == "공식정보"
    assert notification_group(make_post(source="네이버 블로그", category="아스가르드 정보")) == "블로그"
    assert notification_group(make_post(category="일반")) == "키워드글"


def test_default_is_on():
    assert should_notify(make_post(), {})


def test_master_switch_off():
    assert not should_notify(make_post(), {"NOTIFY_ENABLED": "off"})
    assert not should_notify(make_post(), {"NOTIFY_ENABLED": "끔"})


def test_mute_specific_groups():
    env = {"NOTIFY_OFF": "공략, 블로그"}
    assert should_notify(make_post(), env)
    assert not should_notify(make_post(category="공략"), env)
    assert not should_notify(make_post(source="네이버 블로그", category="x"), env)
