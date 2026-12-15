"""신선도 판정 문턱(행별 fresh_max/stale_min, 분) — design/21 §6-2 실측표가 수치의 단일 진실.

freshness.js는 이 값을 자체적으로 계산하지 않고 data-fresh-max-min/data-stale-min-min
속성으로 전달받아 소비한다(design/22 §5-2 계약 — 모듈 내부에 T·3T 공식을 하드코딩하지 않음).
행이 늘어날 때마다(시세·환율·야간선물 등) 이 표에 추가한다.
"""
from __future__ import annotations

# key: (fresh_max_min, stale_min_min) — DELAYED는 두 값 사이 구간
THRESHOLDS: dict[str, tuple[int, int]] = {
    # TA/재무(일봉·EOD) — design/21 §6-2: FRESH<24h, DELAYED 24~72h, STALE≥72h
    "ta_eod": (24 * 60, 72 * 60),
    # macro 지표·금리 — design/21 §6-2: FRESH≤120분, DELAYED 120~180분, STALE>180분
    "macro": (120, 180),
    # 종목 랭킹(design/21 §225 "마감 EOD 스냅샷으로 축소") — ta_eod와 동일 문턱 재사용
    "stock_ranking": (24 * 60, 72 * 60),
}

# 워커별 기대 갱신 주기(분) — Settings ④ "데이터 갱신 안내"의 expected_T_min 원천.
# 종전 config/slo.py(자가점검 루프, 2026-12 제거)에 있던 cadence_min 값을 그대로 옮겼다.
# 표에 없는 워커는 None(정책 미정)으로 정직하게 표기된다.
CADENCE_MIN: dict[str, int | None] = {
    "Vault Sync": 30,
    "Vault Journal": 30,
    "Publisher": 30,
    "News Research": 30,
    "Translator": 30,
    "Data Officer": 30,
    "Theme Analyst": 24 * 60,
    "TA Analyst": 24 * 60,
    "Macro FRED": 60,
    "Macro ECOS": 60,
    "Macro Upbit": 60,
    "Macro History": 60,
    "Stock KR Ranking": 60,
    "Stock US Ranking": 60,
    "Stock Hub 보조시세": 60,
    "FS DART corpCode": 24 * 60,
    "FS EDGAR CIK맵": 24 * 60,
    "Trade Manager": None,
    "Asset Kiwoom": 24 * 60,
    "Asset KIS 위탁": 12 * 60,
    "Asset KIS ISA": 12 * 60,
    "Asset BYBIT": 12 * 60,
    "Asset Publish": 12 * 60,
}
