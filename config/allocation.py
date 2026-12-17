"""자산배분 단일 소스(design/32) — 코어·위성 비율, 코어 목표 비중, 리밸런싱·안전장치 값.

값만 둔다(로직 없음). 비중을 바꾸려면 이 파일만 고친다. 계산(이탈 판정·주문안)은 추후
calculators/에, 실제 주문은 비공개 실행 저장소(design/30 §2 ③)에 둔다 — 이 공개 저장소에는
주문 코드를 두지 않는다(design/30 P5, tests/test_security_guards.py).

비중 단위는 전부 %(합 100), 밴드는 %p.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

# 계좌 역할 키 — repositories/asset_repository.py의 "role"과 같은 이름을 쓴다.
ACCOUNT_ROLES = frozenset({"kiwoom", "kis_isa", "kis_foreign", "bybit"})


# ── 코어·위성 ──────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Bucket:
    name: str
    weight: float                   # 총자산 대비 %
    accounts: tuple[str, ...]       # 이 바구니에 속한 계좌 역할
    managed_by: str                 # "algorithm"(자동 리밸런싱) | "human"(직접 매매)


CORE = Bucket("core", 70, ("kis_isa",), "algorithm")
SATELLITE = Bucket("satellite", 30, ("kiwoom", "kis_foreign", "bybit"), "human")
BUCKETS = (CORE, SATELLITE)

# 코어·위성 비율이 목표에서 이만큼(%p) 벗어나면 알림만 보낸다. 계좌 간 이체는 관리자가 직접.
BUCKET_ALERT_BAND_PP = 10.0


# ── 코어 목표 비중 (성장형) ────────────────────────────────────────────────
@dataclass(frozen=True)
class Sleeve:
    key: str
    label: str
    weight: float                   # 코어 대비 %
    instrument: Optional[str] = None  # 국내 상장 ETF 종목코드 — 미정(상세 작업 때 확정)


CORE_SLEEVES: tuple[Sleeve, ...] = (
    Sleeve("us_equity", "미국 주식 ETF", 40),
    Sleeve("kr_equity", "한국 주식 ETF", 20),
    Sleeve("bond", "채권 ETF", 20),
    Sleeve("gold", "금 ETF", 10),
    Sleeve("cash", "현금·파킹형", 10),
)


# ── 리밸런싱 규칙 ──────────────────────────────────────────────────────────
@dataclass(frozen=True)
class RebalanceRule:
    check: str = "monthly"          # 월 1회 점검
    band_pp: float = 5.0            # 목표 대비 ±5%p 넘게 벗어난 슬리브만 조정
    prefer_deposit: bool = True     # 월 적립금(50~150만 원)으로 모자란 쪽을 먼저 채우고, 매도는 보조


REBALANCE = RebalanceRule()


# ── 안전장치(킬스위치) ─────────────────────────────────────────────────────
@dataclass(frozen=True)
class Safety:
    max_order_pct_of_total: float = 10.0   # 1회 주문 ≤ 총자산의 10%
    halt_on_daily_drop_pct: float = -5.0   # 하루 총자산 -5% 이하이면 자동 정지 + 알림
    halt_on_data_anomaly: bool = True      # 잔고·시세 검증 실패 시 자동 정지 + 알림
    stop_file: str = "50_Ops/STOP"         # TH_DATA에 이 파일이 있으면 모든 주문 중단(design/30 §5)


SAFETY = Safety()


# ── 도입 단계 ──────────────────────────────────────────────────────────────
@dataclass(frozen=True)
class Rollout:
    paper_weeks: int = 4             # KIS 모의투자로 4주 무사고 후 실거래
    live_prenotice_runs: int = 2     # 실거래 첫 2회는 사전 알림
    prenotice_minutes: int = 30      # 알림 후 30분 안에 취소 가능


ROLLOUT = Rollout()


# ── 위성 감시(자동 주문 없음) ──────────────────────────────────────────────
# 바이비트 선물·레버리지는 관리자가 직접 매매한다. 시스템은 포지션·청산가·위험노출을 기록하고
# 한도를 넘으면 알림만 보낸다. 한도 값은 상세 작업 때 정한다(None = 아직 미정, 알림 꺼짐).
BYBIT_MAX_EFFECTIVE_LEVERAGE: Optional[float] = None
BYBIT_LIQUIDATION_DISTANCE_ALERT_PCT: Optional[float] = None
