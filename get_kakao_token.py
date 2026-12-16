"""최초 1회 설정: 카카오 로그인 코드로 리프레시 토큰을 발급받고 테스트 메시지를 보낸다.

GitHub Actions의 'Kakao 최초 설정' 워크플로에서 실행된다. 토큰은 화면에 출력하지 않고
NEW_REFRESH_TOKEN_FILE 경로에 저장해 워크플로가 GitHub Secret으로 등록하게 한다.

필요한 환경변수: KAKAO_REST_API_KEY, KAKAO_CLIENT_SECRET, KAKAO_AUTH_CODE, NEW_REFRESH_TOKEN_FILE
로그인 주소만 보고 싶으면: python get_kakao_token.py login-url <REST_API_KEY>
"""
import os
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import requests

import kakao
from sources.base import Post

REDIRECT_URI = "https://localhost"  # 카카오 앱에 등록한 Redirect URI와 같아야 함
AUTHORIZE_URL = "https://kauth.kakao.com/oauth/authorize"


def login_url(rest_api_key: str) -> str:
    query = urlencode(
        {
            "client_id": rest_api_key,
            "redirect_uri": REDIRECT_URI,
            "response_type": "code",
            "scope": "talk_message",
        }
    )
    return f"{AUTHORIZE_URL}?{query}"


def exchange_code(rest_api_key: str, client_secret: str, code: str) -> dict:
    data = {
        "grant_type": "authorization_code",
        "client_id": rest_api_key,
        "redirect_uri": REDIRECT_URI,
        "code": code,
    }
    if client_secret:
        data["client_secret"] = client_secret
    response = requests.post(kakao.TOKEN_URL, data=data, timeout=15)
    if response.status_code != 200:
        raise kakao.KakaoError(f"토큰 발급 실패 (HTTP {response.status_code}): {kakao._error_summary(response)}")
    return response.json()


def main() -> int:
    if len(sys.argv) == 3 and sys.argv[1] == "login-url":
        print(login_url(sys.argv[2]))
        return 0

    rest_api_key = os.environ.get("KAKAO_REST_API_KEY", "").strip()
    client_secret = os.environ.get("KAKAO_CLIENT_SECRET", "").strip()
    code = os.environ.get("KAKAO_AUTH_CODE", "").strip()
    output_path = os.environ.get("NEW_REFRESH_TOKEN_FILE", "")
    if not (rest_api_key and code and output_path):
        print("필요한 환경변수가 없습니다: KAKAO_REST_API_KEY, KAKAO_AUTH_CODE, NEW_REFRESH_TOKEN_FILE")
        return 1

    # 주소 전체를 붙여넣은 경우에도 code 값만 꺼낸다
    if code.startswith("http"):
        parsed = urlparse(code)
        if "kauth.kakao.com" in parsed.netloc:
            print("로그인 '전' 주소를 붙여넣으셨어요. 로그인 후 https://localhost/?code=... 로 바뀐 주소를 붙여넣어 주세요.")
            return 1
        code = parse_qs(parsed.query).get("code", [""])[0]
        if not code:
            print("주소에서 code 값을 찾지 못했습니다.")
            return 1

    try:
        tokens = exchange_code(rest_api_key, client_secret, code)
        Path(output_path).write_text(tokens["refresh_token"], encoding="utf-8")
        test_post = Post(
            source="알림 설정",
            post_id="0",
            title="아스가르드 알림이 연결되었습니다!",
            url="https://gall.dcinside.com/mgallery/board/lists/?id=asgardnexon",
            is_official=True,
        )
        kakao.send_to_me(tokens["access_token"], test_post)
    except kakao.KakaoError as error:
        print(error)
        return 1
    print("토큰 발급과 테스트 메시지 전송에 성공했습니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
