"""사이드바·헤더 메뉴 단일 소스(design/22 §4-2).

v2 셸(base_v2.html·nav.html 매크로)이 이 목록을 소비한다. v1 셸(templates/base.html)은
Phase 9까지 동결 대상이라 이 시점에는 여전히 하드코딩 5링크를 그대로 유지하며 이 모듈을
소비하지 않는다 — "동결"과 "nav 단일 소스 신설"은 서로 다른 시점의 작업이다(design/20 Phase 1·9).
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class NavItem:
    key: str  # active 매칭 키
    label: str
    href: str  # root 기준 상대경로(예: "/index.html")
    icon: str = ""  # 20x20 아이콘 식별자(스프라이트/이모지 등은 구현 시 결정)
    locked: bool = False  # True면 사이드바에 자물쇠 표기(Asset/Portfolio)


# 2026-12 방향 재설정(자산관리 중심, design/00-design-system.md): 상단 탭은 자산·포트폴리오·
# 매매일지 세 개 + 설정이다. 시장 정보 페이지(Morning·Macro·News·Stock·Financials·TA)는 내비에서
# 내렸다 — 해당 정보는 옵시디언(TH_DATA) 자동 기록으로 옮기는 중이며(재정비 3단계), 그때까지
# 페이지 자체는 기존 URL에 남는다.
#
# Asset·Portfolio는 같은 패스프레이즈 게이트 뒤에 있고(design/08 §1 세션 공유) 같은 암호문을 읽는다.
# locked=True는 게이트 표시용이다(탭 자체는 일반 탭과 같은 줄에 둔다).
MAIN_ITEMS: tuple[NavItem, ...] = (
    NavItem("asset", "자산", "/asset/index.html", icon="◆", locked=True),
    NavItem("portfolio", "포트폴리오", "/portfolio/index.html", icon="◇", locked=True),
    NavItem("trades", "매매일지", "/trades/index.html", icon="▤"),
)
LOCKED_ITEMS: tuple[NavItem, ...] = ()

# Private 안에서 오가는 두 화면 — 페이지 내부 서브탭이 소비한다.
PRIVATE_VIEWS: tuple[NavItem, ...] = (
    NavItem("asset", "자산", "/asset/index.html", icon="◆", locked=True),
    NavItem("portfolio", "포트폴리오", "/portfolio/index.html", icon="◇", locked=True),
)

# 하단 영역(design/00 §6-5)
SETTINGS_ITEM = NavItem("settings", "설정", "/settings/index.html", icon="⚙")

# 첫 화면(docs/index.html) — 자산 페이지로 넘기기만 한다. 어떤 섹션도 활성이 아니다.
LAUNCHER_KEY = "launcher"


def context(active: str) -> dict:
    """base_v2/nav.html 렌더에 그대로 주입하는 컨텍스트. active와 일치하는 항목만 표시측이 강조."""
    return {
        "active": active,
        "main_items": MAIN_ITEMS,
        "locked_items": LOCKED_ITEMS,
        "private_views": PRIVATE_VIEWS,
        "settings_item": SETTINGS_ITEM,
    }
