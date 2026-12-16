"""이미 알림을 보낸 글 기록 (중복 알림 방지).

GitHub Actions가 실행할 때마다 이 파일을 저장소에 커밋해서 다음 실행에 이어 쓴다.
"""
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

STATE_FILE = Path(__file__).parent / "state" / "sent_ids.json"
MAX_KEEP = 3000  # 파일이 무한히 커지지 않도록 최근 기록만 보관


def load_sent_keys(path: Path = STATE_FILE) -> list[str] | None:
    """보낸 글 키 목록. 파일이 없으면 None (= 첫 실행)."""
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError) as error:
        # 파일이 깨졌으면 첫 실행처럼 처리해서 알림 폭탄을 막는다
        logger.warning("기록 파일을 읽지 못해 새로 시작합니다: %s", error)
        return None


def save_sent_keys(keys: list[str], path: Path = STATE_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(keys[-MAX_KEEP:], ensure_ascii=False, indent=0), encoding="utf-8")
