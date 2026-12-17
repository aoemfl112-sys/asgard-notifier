# 아스가르드 새 글 카카오톡 알림

5분마다 아래 출처의 새 글을 확인해 카카오톡 "나에게 보내기"로 알려줍니다.

- 디시 아스가르드 마이너 갤러리: 공식정보(📢 공식으로 표시), 이벤트, 공략 말머리
- 네이버 블로그: 엘더로드의 아스가르드 연구소

알림 켜기/끄기: 저장소 Settings > Secrets and variables > Actions > Variables 에서 `NOTIFY_ENABLED`(on/off)와 `NOTIFY_OFF`(예: `공략,블로그`)로 조절합니다. 종류: 공식정보, 이벤트, 공략, 블로그, 키워드글.

관심 키워드(`config.py`의 `WATCH_KEYWORDS`)가 제목에 있으면 알림 앞에 ⭐가 붙고, 수집한 글은 `docs/` 검색 페이지에서 찾아볼 수 있습니다.

출처는 `config.py`에서 바꿀 수 있습니다.

## 필요한 GitHub Secrets

| 이름 | 내용 |
|---|---|
| `KAKAO_REST_API_KEY` | 카카오 앱 REST API 키 |
| `KAKAO_CLIENT_SECRET` | 카카오 앱 클라이언트 시크릿 |
| `GH_PAT` | 이 저장소의 Secrets 쓰기 권한이 있는 GitHub 토큰 (카카오 토큰 자동 갱신용) |
| `KAKAO_REFRESH_TOKEN` | 'Kakao 최초 설정' 워크플로가 자동으로 넣음 |

## 테스트

```
pip install -r requirements.txt pytest
python -m pytest -q
```
