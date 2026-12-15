"""Phase 4 Dashboard(/) 치환 — 자산 평문 선차단·Hero 결측 생략·헤더 회귀(design/20 Phase 4).

카드 구조·자산 평문 검사는 실제 네트워크(yfinance/RSS)를 타는 generate()가 아니라 합성
컨텍스트로 템플릿을 직접 렌더링해 검증한다(다른 테스트와 동일하게 빠르고 결정적으로 유지 —
실데이터 파이프라인 자체의 정확성은 test_market_phase3.py 등에서 이미 별도로 검증됨).
"""
from __future__ import annotations

import re

from datetime import date

from config.nav import context as nav_context
from generators.base import render
from generators.dashboard_v2.generate import _headline, _schedule_meta, _schedule_rows
from models.market import Quote
from models.news import NewsArticle

_ASSET_LEAK_RE = re.compile(r"[0-9]{3}[,0-9]*원|총자산|목표금액")

# 평일 영업일 고정 기준(2026-07-21 화). 테스트가 "실행한 날"에 따라 결과가 바뀌면
# 주말에 돌릴 때만 깨지는 테스트가 된다 — 일정 로직은 반드시 명시 날짜로 검증한다.
_WEEKDAY = date(2026, 7, 21)


def _sample_context():
    q = Quote(symbol="sp500", name="S&P500", price=7492.0, change_pct=0.46)
    kosdaq_n = Quote(symbol="kosdaq_night", name="코스닥150 야간선물", price=1356.0, change_pct=1.7)
    news = NewsArticle(title="샘플 기사", link="https://example.com/1", categories=["breaking"])
    return {
        "root": ".",
        "nav": nav_context(active="morning"),
        "generated_at": "2026-07-21 09:00 KST",
        "headline": "미국 3대 지수 상승 마감 · 코스피 ▲ 0.50%",
        "market": {"sp500": q, "nasdaq": q, "dow": q, "kospi": q, "kosdaq": q,
                   "kospi_night": None, "kosdaq_night": kosdaq_n, "usdkrw": q, "vix": q},
        "kr_tiles": [("kospi", q), ("kosdaq", q), ("kospi_night", None),
                     ("kosdaq_night", kosdaq_n), ("usdkrw", q)],
        "us_tiles": [("sp500", q), ("nasdaq", q), ("dow", q), ("vix", q)],
        "top_news": [news],
        "recent_news": [(news, "속보")],
        "schedule": _schedule_rows(_WEEKDAY),
        "schedule_meta": _schedule_meta(_WEEKDAY),
    }


def _q(price, change_pct):
    return Quote(symbol="x", name="x", price=price, change_pct=change_pct)


# ---------- Hero 헤드라인 조립(사실 기반, 해석 없음) ----------

def test_headline_all_us_up_and_kospi_direction():
    market = {"sp500": _q(100, 1.0), "nasdaq": _q(100, 0.5), "dow": _q(100, 0.2), "kospi": _q(2600, -0.8)}
    h = _headline(market)
    assert h == "미국 3대 지수 상승 마감 · 코스피 ▼ 0.80%"


def test_headline_mixed_us_direction():
    market = {"sp500": _q(100, 1.0), "nasdaq": _q(100, -0.5), "dow": _q(100, 0.2)}
    assert _headline(market) == "미국 3대 지수 혼조 마감"


def test_headline_all_us_down():
    market = {"sp500": _q(100, -1.0), "nasdaq": _q(100, -0.5), "dow": _q(100, -0.2)}
    assert _headline(market) == "미국 3대 지수 하락 마감"


def test_headline_omitted_when_no_data():
    """DoD 3 — 데이터 결측 시 문장 행 자체를 생략한다(빈 문장 렌더 금지)."""
    assert _headline({}) is None
    assert _headline({"sp500": None, "nasdaq": None, "dow": None, "kospi": None}) is None


def test_headline_kospi_only_no_us_data():
    market = {"kospi": _q(2600, 0.5)}
    assert _headline(market) == "코스피 ▲ 0.50%"


# ---------- 오늘 일정(세션 룰 기반, 정렬) ----------

def test_schedule_rows_sorted_by_time_and_covers_kr_sessions():
    rows = _schedule_rows(_WEEKDAY)
    times = [r["time"] for r in rows]
    assert times == sorted(times)
    labels = {r["label"] for r in rows}
    assert "국내 증시 개장" in labels
    assert "국내 증시 마감" in labels
    assert "야간선물 세션 개시" in labels
    assert "야간선물 세션 마감" in labels


def test_schedule_omits_regular_session_on_saturday():
    """토요일에 "09:00 국내 증시 개장"을 찍던 실측 결함(2026-08-15)의 회귀 방지.

    금요일 18:00에 열린 야간 세션은 토요일 05:00에 실제로 끝나므로 그 행만 남는다.
    """
    rows = _schedule_rows(date(2026, 8, 15))  # 토요일
    labels = [r["label"] for r in rows]
    assert labels == ["야간선물 세션 마감"]


def test_schedule_empty_on_sunday():
    """일요일은 전일(토)도 휴장이라 야간 마감조차 없다 — 빈 일정이 정답이다."""
    assert _schedule_rows(date(2026, 8, 16)) == []


def test_schedule_omits_regular_session_on_fixed_holiday():
    """등재된 법정공휴일(광복절 08-15)은 평일이어도 정규장 행을 만들지 않는다."""
    holiday = date(2025, 8, 15)  # 금요일 + 광복절
    assert holiday.weekday() < 5
    assert [r["label"] for r in _schedule_rows(holiday)] == ["야간선물 세션 마감"]


def test_schedule_meta_reports_closed_reason_and_next_open():
    meta = _schedule_meta(date(2026, 8, 15))  # 토요일
    assert meta["closed"] is True
    assert meta["reason"] == "주말"
    assert meta["next_open"].startswith("08/17")  # 월요일


def test_schedule_meta_silent_on_trading_day():
    meta = _schedule_meta(_WEEKDAY)
    assert meta["closed"] is False
    assert meta["next_open"] is None


# ---------- 자산 평문 선차단(DoD 2) — 템플릿 렌더 산출물 검사 ----------

def test_rendered_dashboard_has_zero_asset_leak_patterns(tmp_path):
    out = render("pages/dashboard_v2.html", _sample_context(), tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")
    matches = _ASSET_LEAK_RE.findall(html)
    assert matches == [], f"자산 평문/역산 가능 패턴 발견: {matches}"


def test_rendered_dashboard_is_v2_shell_with_exactly_five_cards(tmp_path):
    out = render("pages/dashboard_v2.html", _sample_context(), tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")
    assert 'class="v2-drawer"' in html
    # 2026-12 재정비: Morning은 내비에서 내렸으므로(config/nav.py) 활성 탭 표시가 없는 것이 맞다.
    assert 'aria-current="page"' not in html
    for card_id in ("dash-hero", "dash-kr", "dash-us", "dash-news", "dash-schedule"):
        assert f'id="{card_id}"' in html, f"{card_id} 카드 누락"
    # design/01 §3-1 "정확히 5개" 계약 — opt-in 카드(관심종목 등)는 없어야 한다
    assert html.count('class="v2-card ') == 5


# ---------- 야간선물 표시면(design/23 P3) ----------

def test_kr_tile_keys_include_both_night_futures():
    """수집·저장되는 야간선물 2종은 반드시 표시 대상에 포함된다.

    모닝 dated 페이지 은퇴 후 대시보드가 유일한 표시면이라, 여기서 키가 빠지면
    데이터가 정상 수집돼도 사이트 어디에도 나타나지 않는다(실제 결함 이력).
    """
    from generators.dashboard_v2.generate import _KR_TILE_KEYS
    assert "kospi_night" in _KR_TILE_KEYS
    assert "kosdaq_night" in _KR_TILE_KEYS


def test_rendered_dashboard_shows_kosdaq_night(tmp_path):
    out = render("pages/dashboard_v2.html", _sample_context(), tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")
    assert "코스닥150 야간선물" in html


def test_rendered_tiles_show_as_of(tmp_path):
    """타일마다 기준 시각이 상시 표기된다(design/23 P5) — 배지에 마우스를 올리지 않아도 보인다."""
    ctx = _sample_context()
    ctx["kr_tiles"] = [("kospi", Quote(symbol="kospi", name="KOSPI", price=7096.9,
                                       change_pct=4.4, as_of="07-24 06:30"))]
    out = render("pages/dashboard_v2.html", ctx, tmp_path / "index.html")
    assert "07-24 06:30" in out.read_text(encoding="utf-8")


def test_rendered_tile_flags_degraded_quality(tmp_path):
    """두 소스가 어긋난 값은 숫자를 지우지 않되 화면에 불일치를 알린다."""
    ctx = _sample_context()
    ctx["kr_tiles"] = [("kospi", Quote(symbol="kospi", name="KOSPI", price=7096.9,
                                       change_pct=4.4, as_of="07-24 06:30",
                                       quality="degraded"))]
    html = render("pages/dashboard_v2.html", ctx, tmp_path / "index.html").read_text(encoding="utf-8")
    assert "소스 불일치" in html
    assert "7,096.9" in html or "7,097" in html  # 값 자체는 유지


def test_rendered_tile_omits_warning_when_verified(tmp_path):
    ctx = _sample_context()
    ctx["kr_tiles"] = [("kospi", Quote(symbol="kospi", name="KOSPI", price=7096.9,
                                       change_pct=4.4, as_of="07-24 06:30",
                                       quality="verified"))]
    html = render("pages/dashboard_v2.html", ctx, tmp_path / "index.html").read_text(encoding="utf-8")
    assert "소스 불일치" not in html


def test_rendered_dashboard_updown_script_loaded(tmp_path):
    out = render("pages/dashboard_v2.html", _sample_context(), tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")
    assert "static/js/updown.js" in html


def test_rendered_dashboard_omits_headline_row_when_none(tmp_path):
    ctx = _sample_context()
    ctx["headline"] = None
    out = render("pages/dashboard_v2.html", ctx, tmp_path / "index.html")
    html = out.read_text(encoding="utf-8")
    assert "v2-hero-headline" not in html


# ---------- news_categories.primary_label 우선순위 ----------

def test_primary_label_priority_breaking_over_macro():
    a = NewsArticle(title="t", link="l", categories=["kr_market", "macro", "breaking"])
    from calculators.news_categories import primary_label
    assert primary_label(a) == "속보"


def test_primary_label_macro_over_market():
    a = NewsArticle(title="t", link="l", categories=["kr_market", "macro"])
    from calculators.news_categories import primary_label
    assert primary_label(a) == "거시경제"


def test_primary_label_fallback_when_no_known_category():
    a = NewsArticle(title="t", link="l", categories=["ai"])
    from calculators.news_categories import primary_label
    assert primary_label(a) == "기타"
