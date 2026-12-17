"""키·시크릿 단일 목록(design/29 §7) — 이 저장소가 쓰는 모든 자격증명의 정본.

`.env.example`·`scripts/keys.py status|push`·테스트가 전부 이 목록에서 나온다. 새 키를 코드나
워크플로에 넣으면 여기에도 등록해야 한다(tests/test_secrets_registry.py가 강제).

scope
    ci     GitHub Secrets에만 필요(클라우드 워크플로 전용)
    local  `.env`에만 필요(데스크톱 전용)
    both   둘 다 — 클라우드 운영이 기본이고, 데스크톱에서도 같은 빌드를 돌릴 수 있게 한다
status
    active   지금 코드·워크플로가 읽는다
    planned  아직 읽는 코드가 없다 — 미리 등록해 두면 해당 단계 구현 시 바로 연결된다
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable, Optional

# 검사 결과 문구에는 **값을 절대 넣지 않는다** — 길이·형식 판정만 말한다.
Check = Callable[[str], Optional[str]]  # 문제 없으면 None, 있으면 이유


def _digits(n: int) -> Check:
    def check(v: str) -> Optional[str]:
        d = re.sub(r"\D", "", v)
        return None if len(d) == n else f"숫자 {n}자리여야 함(현재 {len(d)}자리)"
    return check


def _min_len(n: int, why: str) -> Check:
    return lambda v: None if len(v) >= n else f"{n}자 이상 권장({why}) — 현재 {len(v)}자"


def _integer(v: str) -> Optional[str]:
    return None if re.fullmatch(r"\d+", v.replace(",", "")) else "숫자만(원 단위)"


def _email_in(v: str) -> Optional[str]:
    return None if "@" in v else "연락 이메일 포함 필요(SEC 요구) — 예: 'MyApp me@example.com'"


def _bond_holdings(v: str) -> Optional[str]:
    try:
        rows = json.loads(v)
    except json.JSONDecodeError:
        return "JSON 형식이 아님"
    if not isinstance(rows, list):
        return "JSON 배열이어야 함"
    for i, r in enumerate(rows):
        missing = [k for k in ("id", "face", "buy_price") if not isinstance(r, dict) or k not in r]
        if missing:
            return f"{i}번째 항목에 {','.join(missing)} 없음"
    return None


@dataclass(frozen=True)
class Secret:
    name: str
    group: str
    purpose: str
    scope: str  # ci | local | both
    status: str = "active"  # active | planned
    issue: str = ""  # 발급처
    optional: bool = False  # 비어도 해당 기능만 꺼지고 나머지는 돈다
    check: Optional[Check] = None


SECRETS: tuple[Secret, ...] = (
    # ── 자산 암호화 ──
    Secret("ASSET_PASSPHRASE", "자산 암호화", "자산 페이지 잠금 비밀번호 = 암호화 키", "both",
           check=_min_len(20, "공개 암호문 대입 공격 대비, design/29 S2")),
    Secret("ASSET_GOAL_KRW", "자산 암호화", "목표 금액(원). 비우면 목표 달성률 패널 생략", "both",
           optional=True, check=_integer),
    # ── 한국투자증권 ──
    Secret("KIS_APP_KEY", "한국투자증권", "위탁 계좌 앱키(앱키는 발급 시 연결한 계좌에만 유효)", "both",
           issue="https://apiportal.koreainvestment.com"),
    Secret("KIS_APP_SECRET", "한국투자증권", "위탁 계좌 앱시크릿", "both"),
    Secret("KIS_ACCOUNT_FOREIGN", "한국투자증권", "위탁 계좌번호(8+2자리, 하이픈 무관)", "both",
           check=_digits(10)),
    Secret("KIS_ISA_APP_KEY", "한국투자증권", "ISA 계좌 앱키 — 비우면 위탁 앱키로 폴백", "both", optional=True),
    Secret("KIS_ISA_APP_SECRET", "한국투자증권", "ISA 계좌 앱시크릿", "both", optional=True),
    Secret("KIS_ACCOUNT_ISA", "한국투자증권", "ISA 계좌번호(8+2자리)", "both", check=_digits(10)),
    # ── 키움증권 REST (4단계) ──
    Secret("KIWOOM_APP_KEY", "키움증권", "키움 REST 앱키 — OCX(데스크톱) 대체", "both", status="planned",
           issue="https://openapi.kiwoom.com"),
    Secret("KIWOOM_SECRET_KEY", "키움증권", "키움 REST 시크릿", "both", status="planned"),
    Secret("KIWOOM_ACCOUNT", "키움증권", "키움 계좌번호", "both", status="planned", check=_digits(10)),
    # ── 거래소 ──
    Secret("BYBIT_API_KEY", "BYBIT", "HMAC 키 — **읽기 전용**으로 발급", "both",
           issue="https://www.bybit.com/app/user/api-management"),
    Secret("BYBIT_API_SECRET", "BYBIT", "HMAC 시크릿", "both"),
    # ── 공공·시장 데이터 ──
    Secret("ECOS_API_KEY", "공공데이터", "한국은행 ECOS — 환율 매매기준율·국고채 금리·기준금리", "both",
           issue="https://ecos.bok.or.kr/api"),
    Secret("FRED_API_KEY", "공공데이터", "미 연준 FRED — 거시지표", "both", optional=True,
           issue="https://fred.stlouisfed.org/docs/api/api_key.html"),
    Secret("DATA_GO_KR_API_KEY", "공공데이터", "공공데이터포털 — 금융위 채권시세·소매채권수익률·채권기본정보",
           "both", status="planned", issue="https://www.data.go.kr"),
    Secret("DART_API_KEY", "공공데이터", "금융감독원 DART — 국내 재무제표", "both", optional=True,
           issue="https://opendart.fss.or.kr"),
    Secret("EDGAR_USER_AGENT", "공공데이터", "SEC EDGAR 요청 식별자(앱 이름 + 연락 이메일)", "both",
           optional=True, check=_email_in),
    # ── 채권 수동 입력 (design/29 §7-3 ①) ──
    Secret("BOND_HOLDINGS", "채권", "장외·해외 채권 보유 목록 JSON — [{id, face, buy_price, buy_date, account}]",
           "ci", status="planned", optional=True, check=_bond_holdings),
    # ── 알림 (design/32 §5) ──
    Secret("TELEGRAM_BOT_TOKEN", "알림", "텔레그램 봇 토큰 — 리밸런싱·정지·위험·승인 요청 알림", "both",
           status="planned", issue="https://t.me/BotFather"),
    Secret("TELEGRAM_CHAT_ID", "알림", "알림 받을 텔레그램 채팅 ID(숫자)", "both", status="planned"),
    # ── 옵시디언 ──
    Secret("TH_DATA_TOKEN", "옵시디언", "TH_DATA(vault) 저장소 접근 토큰 — fine-grained, 그 저장소 contents만",
           "ci", issue="https://github.com/settings/personal-access-tokens"),
)

BY_NAME = {s.name: s for s in SECRETS}

# 자격증명이 아닌 실행 설정 — 레지스트리 대상이 아니다(테스트의 누락 검사에서 제외).
CONFIG_VARS = frozenset({
    "TZ_NAME", "TH_DATA_DIR", "SITE_TITLE", "SITE_BASE_URL", "SITE_AUTHOR", "LOG_LEVEL",
    "NIGHT_FUTURES_MAX_AGE_H", "NIGHT_FUTURES_MAX_AGE_WEEKEND_H", "NEWS_MAX_TRANSLATE_PER_RUN",
    "NEWS_MAX_PER_CATEGORY", "NEWS_FETCH_LIMIT", "CLASSIFY_SWING_MAX", "CLASSIFY_DAY_MAX",
    "BREAKING_WINDOW_MIN",
    # 1회성 이관 스크립트(migrate_notion_watchlist.py) 전용 — 운영 키가 아니다.
    "NOTION_API_KEY", "NOTION_DB_WATCHLIST", "NOTION_VERSION",
})


def validate(name: str, value: str) -> Optional[str]:
    """값 형식 검사. 반환 문구에 값은 들어가지 않는다."""
    s = BY_NAME.get(name)
    if s is None or s.check is None or not value:
        return None
    return s.check(value)


def render_env_example() -> str:
    """`.env.example` 본문 — 이 함수 결과와 파일이 다르면 테스트가 실패한다."""
    lines = [
        "# 로컬 키 양식 — `.env`로 **복사**해서 값을 채운다. `.env`는 .gitignore 대상이라 커밋되지 않는다.",
        "# 이 파일은 config/secrets_registry.py에서 생성된다: python scripts/keys.py template > .env.example",
        "#",
        "# 채운 뒤:",
        "#   python scripts/keys.py status          # 로컬·GitHub 어디에 무엇이 비었는지(값은 출력 안 함)",
        "#   python scripts/keys.py push            # GitHub Secrets 일괄 등록 미리보기",
        "#   python scripts/keys.py push --apply    # 실제 등록",
        "#",
        "# 표시: [예정]=아직 읽는 코드가 없음(미리 넣어 두면 해당 단계에서 바로 연결) · [선택]=비면 그 기능만 꺼짐",
        "#       [CI전용]=GitHub Secrets에만 필요",
    ]
    group = None
    for s in SECRETS:
        if s.group != group:
            group = s.group
            lines += ["", f"# ── {group} ──"]
        tags = "".join(t for t, on in (("[예정]", s.status == "planned"), ("[선택]", s.optional),
                                         ("[CI전용]", s.scope == "ci")) if on)
        note = f"# {tags + ' ' if tags else ''}{s.purpose}"
        if s.issue:
            note += f" · 발급: {s.issue}"
        lines += [note, f"{s.name}="]
    return "\n".join(lines) + "\n"
