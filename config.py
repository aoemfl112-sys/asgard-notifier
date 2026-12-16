"""수집 대상 설정. 출처를 추가/제거할 때는 이 파일만 고치면 된다."""

NAVER_BLOG_IDS = ["rsvprzdz"]  # 엘더로드의 아스가르드 연구소

DC_GALLERY_ID = "asgardnexon"
# 받을 말머리: (말머리 번호, 표시 이름, 공식 공지 여부)
# 공식정보 말머리는 넥슨 공식 공지를 옮겨온 글이라 '공식'으로 표시한다
DC_HEADS = [
    (110, "공식정보", True),
    (120, "이벤트", False),
    (10, "공략", False),
]

# 관심 키워드: 제목에 들어있으면 알림 앞에 ⭐ 표시
WATCH_KEYWORDS = ["점검", "보상", "쿠폰", "룬"]
# True로 바꾸면 관심 키워드가 들어간 글만 카톡으로 보낸다 (나머지는 검색 페이지에만 쌓임)
ONLY_KEYWORD_POSTS = False

# 검색 페이지 주소. 비워두면 알림에 '검색하기' 버튼을 달지 않는다
SEARCH_PAGE_URL = "https://aoemfl112-sys.github.io/asgard-notifier/"
