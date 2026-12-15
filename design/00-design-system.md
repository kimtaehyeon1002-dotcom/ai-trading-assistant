# 00. 디자인 시스템 — 쿨 블랙 · 오키드 · 패널

> 상태: **확정(2026-12-15)**. 2026-12 방향 재설정(자산관리 중심)에 따라 종전 보라 HUD 디자인 시스템을 대체한다
> (종전 문서는 git 히스토리). 이 문서가 화면 규칙의 정본이고, 값의 정본은 `design/system/tokens.json`이다.
>
> | 파일 | 내용 |
> |---|---|
> | `design/system/tokens.json` | 토큰 원본(색·타입·간격·모서리·레이아웃·그림자) |
> | `design/system/tokens.css` | 위에서 생성한 CSS 변수 — 사이트 `static/css/tokens.css`가 같은 이름을 쓴다 |
> | `design/system/components.css` | 컴포넌트 클래스(`ds-*`) 기준 구현 |
> | `design/system/asset-home.html` | 자산 홈 기준 시안 — 브라우저로 직접 연다 |

개인 자산관리 대시보드(정적 사이트 · GitHub Pages)의 화면 규칙. 쿨 블랙 위에 선으로 나뉜 패널을 놓고, 13px 기준의 촘촘한 밀도로 숫자를 읽게 한다. 강조색은 오키드 하나다. 기준 조합은 `AssetHome` 시안을 본다.

## 1. 원칙

1. **숫자가 주인공이다.** 금액·비율·금리는 무채색(`text-primary`)과 `tabular-nums`로 쓴다. 색은 등락에만 붙는다.
2. **카드가 아니라 패널이다.** 화면을 1px 틈으로 나눈다. 떠 있는 상자, 그림자, 둥근 모서리, 외곽선을 쓰지 않는다.
3. **색은 하나만 강조한다.** 오키드는 화면당 세 곳(브랜드 마크, 활성 탭 밑줄, 주요 버튼 하나)에만 쓴다. 나머지 색은 등락, 상태 점, 통화 점이다.
4. **조용한 표시가 기본이다.** 상태는 점과 문구, 등락은 글자색, 구분 칩은 무채색이다. 배지, 알약, 외곽선으로 시선을 끌지 않는다.
5. **모르는 값은 모른다고 쓴다.** 수집 실패는 0이 아니라 "—"와 ⚠ 문구로 표시한다. 낡은 값은 `text-tertiary`로 덜 보이게 한다.
6. **금액은 보호 대상이다.** 금액 요소에는 모두 `ds-amount`를 달아 `AmountMask`가 가릴 수 있게 한다.

## 2. 글과 말투

- 한국어, 짧은 명사형·평서형으로 쓴다. 예: "잔고는 체결 시점에만 바뀝니다", "데이터 없음", "수집 실패", "전일 종가".
- 버튼은 동사로 끝낸다: "자산 동기화", "내보내기", "금액 가리기".
- 영문은 통화 코드, 지표 약어, 종목 심볼에만 쓴다. 이모지를 쓰지 않는다. 기호는 ⚠와 ◆(브랜드 마크)만 쓴다.
- 시각은 `MM-DD HH:mm` KST로 쓴다. 환산값에는 사용한 환율과 시각을 함께 적는다.
- 통화 기호는 금액 앞에 붙인다(₩ $ ¥ €). 원화와 엔은 소수 없이, 달러와 유로는 소수 둘째 자리까지 쓴다.
- 음수는 유니코드 마이너스(−)로 쓴다. 하이픈(-)을 쓰지 않는다.

## 3. 색 — 쿨 블랙 위 5층

기준점은 쿨 블랙(`surface-base` `#060709`, OKLCH 색상각 265°, 채도 0.005)이다. 면, 선, 글자 같은 모든 무채색이 이 색상각을 공유한다.

| 층 | 토큰 | 맡는 일 | 면적 |
|---|---|---|---|
| 바탕 | `surface-*` `border-*` `text-*` | 면, 선, 글자 전부 | 거의 전부 |
| 강조 | `brand-primary` 오키드 `#d381d8` | 브랜드 마크, 활성 탭 밑줄 2px, 주요 버튼 하나 | 3% 이하 |
| 보조 | `support-platinum` `#ccd1da` | 포커스 링, 선택 표시 | 점과 선만 |
| 신호 | `market-*` `status-*` | 등락 글자색, 상태 점 | 데이터 값에만 |
| 데이터 | `currency-*` `chart-series-*` | 통화 점, 배분 막대, 차트 | 차트·목록 안에서만 |

### 바탕
- 면은 `surface-sunken`(L10) → `surface-base`(L13, 페이지와 패널 사이 틈) → `surface-card`(L16, 패널) → `surface-card-hover`(L19, 행 hover) → `surface-elevated`(L22, 버튼 채움·선택 칸)로 쌓는다.
- 글자는 `text-primary`(값·제목, 14:1) → `text-secondary`(라벨, 8:1) → `text-tertiary`(헤더·시각, 4.9:1)의 세 단계다.
- 위계는 색이 아니라 크기·굵기·명도로 만든다.

### 강조 — 오키드
- 쿨 블랙과 같은 차가운 쪽(색상각 325°)의 마젠타다. 빨강 계열 신호와는 40° 이상 떨어져 있어 등락과 헷갈리지 않는다.
- 쓰는 곳은 세 곳뿐이다: `ds-brand` 마름모, `ds-tab[aria-selected]` 밑줄, `ds-btn--primary` 채움(화면당 하나).
- 오키드 채움 위 글자는 `on-brand`(쿨 블랙, 6:1)다. 글자, 제목, 아이콘, 배경, 테두리를 오키드로 칠하지 않는다.

### 보조 — 플래티넘
- 포커스 링(`focus-ring-color`, 1px)과 선택 행 틴트(`surface-selected`, 5%)에만 쓴다.

### 신호
- 등락은 한국 관습을 따른다. 상승은 `market-up`(빨강)과 + 부호, 하락은 `market-down`(파랑)과 − 부호, 보합은 `market-flat`이다. **글자색으로만** 쓰고 배경을 채우지 않는다.
- 상태는 6px 점과 문구로 쓴다: `status-success`(최신), `status-warning`(지연), `status-info`(안내). 오류는 ⚠와 `status-danger` 문구로 쓴다. `status-danger`는 상승 빨강과 색상각이 12°밖에 차이 나지 않아 ⚠ 표시가 필수다.

### 데이터 — 통화 4색
- `currency-krw` 슬레이트(265°, 기준 통화라 바탕과 같은 색상각), `currency-usd` 청록(195°), `currency-jpy` 세이지(140°), `currency-eur` 샌드(85°)다.
- 네 색 모두 명도 76, 채도 0.07로 낮춰 강조색과 경쟁하지 않게 했다. 오키드와 빨강 영역(300°~40°)은 피했다.
- `chart-series-1~4`는 통화색과 같다. 색만으로 읽게 두지 말고 항상 통화 코드를 함께 쓴다.
- **통화가 아닌 범주(계좌·종목)는 통화색을 쓰지 않는다.** `chart-neutral-1~4`(무채 4단계, 비중 큰 순)를 쓰고 5개째부터는 `chart-series-other`로 묶는다. 통화색을 빌리면 "키움 = 엔화"처럼 잘못 읽힌다.

## 4. 레이아웃과 밀도

- 화면은 `TopBar`(44px)와 그 아래 패널 격자(`ds-grid`, 틈 1px)로 구성한다. 페이지 여백 없이 가장자리까지 채운다. 최대 폭은 `layout-content-max` 1440px다.
- 패널 헤더는 36px(`layout-panel-head`), 표와 목록의 행은 32px(`layout-row-height`), 패널 본문 안쪽 여백은 `space-3`(12px)이다.
- 표에는 행 구분선을 넣지 않는다. 헤더 밑줄 하나와 hover 배경만 쓴다. 숫자 열은 오른쪽으로 정렬한다.
- 패널 안에 패널이나 카드를 넣지 않는다. 같은 패널 안의 구획은 여백으로 나눈다.
- 좁은 화면(<900px)에서는 패널을 한 열로 쌓는다. 표는 가로 스크롤하고 종목 열을 고정한다.

## 5. 타이포그래피

- 글은 Pretendard Variable(`--font-sans`), 종목코드·ISIN은 JetBrains Mono(`--font-mono`)로 쓴다.
- 기준 크기는 `body` 13px/20px다. 패널 제목 `h3`는 13px 600, 표 헤더·라벨·시각은 11px(`overline`, `caption`)이다.
- 숫자는 `num-display`(32px 600, 총자산 하나), `num-lg`(20px, 합계), `num-md`(13px, 표), `num-sm`(11px)로 쓴다. 모두 `ds-num`을 붙여 고정폭 숫자로 쓴다.
- 굵기는 400·500·600만 쓴다. 700과 기울임은 쓰지 않는다.

## 6. 컨트롤

- 버튼에는 외곽선이 없다. 기본 버튼은 `surface-elevated` 채움, 보조 동작은 `ghost`, 주요 동작은 오키드 채움(화면당 하나)이다. 높이 28px, 모서리 4px다.
- 탭은 글자와 밑줄로만 쓴다. 비활성 탭은 `text-tertiary`, 활성 탭은 `text-primary`에 오키드 밑줄 2px다.
- 세그먼트(표시 통화)는 선택 칸만 `surface-elevated`로 채운다.

## 7. 모서리·그림자·모션

- 패널은 모서리가 0이다. 떠 있는 면(드롭다운·모달·툴팁)은 `radius-card` 6px, 컨트롤은 `radius-control` 4px, 구분 칩은 `radius-inner` 2px다.
- 그림자는 떠 있는 면에만 `shadow-pop`을 쓴다.
- 전환은 120ms ease만 쓴다. 숫자 카운트업, 펄스, 반복 애니메이션, 글로우, 그라디언트, 네온을 쓰지 않는다.

## 8. 아이콘

- 아이콘 폰트나 이미지는 쓰지 않는다. 기호는 ⚠(오류)와 ◆(브랜드 마크, `ds-brand`)만 쓴다.
- 통화는 6px 색 점과 코드 글자로 나타낸다. 로고는 아직 없으므로 서비스 이름 "자산관리"를 글자로 쓴다.

## 9. 채권 표시

- 보유 채권 행에는 이름 옆에 **쿠폰·만기**를, 채권 ETF는 **YTM**을 반드시 적는다.
- 국채 금리(`BondYields`)는 한국·미국·일본·독일의 2년·10년을 `%` 소수 셋째 자리로 쓰고, 변동은 bp 정수로 쓴다.

## 10. 토큰 전체

### 10-1. 색 (단일 테마 `black`)

| 토큰 | 값 | 용도 |
|---|---|---|
| `surface-sunken` | `#030304` | [바탕] 가장 깊은 면 — 입력창 안쪽, 차트 영역. |
| `surface-base` | `#060709` | [바탕] 페이지 배경이자 패널 사이 1px 틈의 색. 쿨 블랙(OKLCH H265) — 모든 무채색의 기준점. |
| `surface-card` | `#0c0d10` | [바탕] 패널 배경. 패널은 떠 있지 않고 화면을 나눈다 — 그림자·둥근 모서리 없음. |
| `surface-card-hover` | `#121417` | [바탕] 표 행·목록 항목 hover. |
| `surface-elevated` | `#191b1e` | [바탕] 버튼 기본 채움, 세그먼트 선택 칸, 드롭다운·툴팁. |
| `surface-selected` | `rgba(204, 209, 218, 0.05)` | [보조] 선택된 행 배경 — 플래티넘 5% 틴트. |
| `border-subtle` | `#1d1f23` | [바탕] 헤어라인 — 패널 사이 구분선, 패널 헤더 밑줄. 장식용(대비 기준 면제). |
| `border-default` | `#2e3036` | [바탕] 버튼 hover 채움, 입력창 외곽. |
| `border-strong` | `#71747c` | [바탕] 의미 있는 외곽(체크박스·포커스 없는 활성 입력) — 3.7:1. |
| `text-primary` | `#e9ebef` | [바탕] 값·숫자·패널 제목 — 모든 면 위 14:1. |
| `text-secondary` | `#adb1b9` | [바탕] 라벨·종목 부제·보합 — 8:1. |
| `text-tertiary` | `#858992` | [바탕] 표 헤더·캡션·시각·비활성 탭 — 4.9:1. |
| `text-disabled` | `#4a4d53` | [바탕] 비활성 글자 전용(대비 면제). |
| `text-inverse` | `#060709` | [바탕] 밝은 채움 위 글자. |
| `brand-primary` | `#d381d8` | [강조] 오키드 — 화면당 주요 버튼 하나, 활성 탭 밑줄 2px, 선택 표시점. 그 외 금지. 면적 상한 3%. |
| `brand-primary-hover` | `#e19ae5` | [강조] 주요 버튼 hover. |
| `brand-primary-pressed` | `#bf6fc4` | [강조] 주요 버튼 눌림. |
| `on-brand` | `#060709` | [강조] 오키드 채움 위 글자 — 쿨 블랙, 6:1 이상. |
| `support-platinum` | `#ccd1da` | [보조] 플래티넘 — 포커스 링, 선택 상태 표시, 아이콘 활성. 유일한 보조색. |
| `market-up` | `#f35863` | [신호] 상승(한국 관습 빨강) — 숫자 글자색으로만, 배경 채움 금지. ▲/부호 병기. |
| `market-down` | `#4a9cf1` | [신호] 하락(파랑) — 숫자 글자색으로만. ▼/부호 병기. |
| `market-flat` | `{text-secondary}` | [신호] 보합 — text-secondary. |
| `status-success` | `#5bc99e` | [신호] 최신 — 6px 점 + 문구. |
| `status-warning` | `#eaa350` | [신호] 지연 — 6px 점 + 문구. |
| `status-danger` | `#e95079` | [신호] 오류 — ⚠ + 문구 필수(상승 빨강과 색상각 12° 차). |
| `status-info` | `#7cbbdb` | [신호] 안내 — 6px 점 + 문구. |
| `currency-krw` | `#9bb1de` | [데이터] 원화 — 슬레이트(H265, 바탕과 같은 색상각 = 기준 통화). |
| `currency-usd` | `#7abfbf` | [데이터] 달러 — 청록(H195). |
| `currency-jpy` | `#9abd92` | [데이터] 엔화 — 세이지(H140). |
| `currency-eur` | `#c6ae7e` | [데이터] 유로 — 샌드(H85). 네 색 모두 명도 76·채도 0.07로 낮춰 강조색과 경쟁하지 않는다. |
| `chart-series-1` | `{currency-krw}` | [데이터] = KRW |
| `chart-series-2` | `{currency-usd}` | [데이터] = USD |
| `chart-series-3` | `{currency-jpy}` | [데이터] = JPY |
| `chart-series-4` | `{currency-eur}` | [데이터] = EUR |
| `chart-neutral-1` | `{text-primary}` | [데이터] 통화가 아닌 범주(계좌·종목) 1순위 — 무채. |
| `chart-neutral-2` | `{text-secondary}` | [데이터] 범주 2순위. |
| `chart-neutral-3` | `{text-tertiary}` | [데이터] 범주 3순위. |
| `chart-neutral-4` | `{border-strong}` | [데이터] 범주 4순위. 5개 이상은 chart-series-other로 묶는다. |
| `chart-series-other` | `#7d8086` | [데이터] 기타 — 라벨 병기. |
| `focus-ring-color` | `{support-platinum}` | [보조] 키보드 포커스 = 플래티넘 1px 실선 + 1px 간격. |
| `overlay-scrim` | `rgba(3, 3, 4, 0.8)` | [바탕] 모달 뒤 암막. |
| `skeleton-base` | `#191b1e` | [바탕] 로딩 스켈레톤. |
| `skeleton-highlight` | `#24262b` | [바탕] 로딩 하이라이트. |

### 10-2. 글꼴

| 변수 | 스택 |
|---|---|
| `--font-sans` | "Pretendard Variable", Pretendard, -apple-system, "Apple SD Gothic Neo", "Segoe UI", sans-serif |
| `--font-mono` | "JetBrains Mono", "SFMono-Regular", Consolas, monospace |

### 10-3. 타입 스케일

| 스타일 | 묶음 | 크기 | 행간 | 굵기 | 자간 | 용도 |
|---|---|---|---|---|---|---|
| `display` | 글 | 24px | 32px | 600 | — | 페이지 제목 — 거의 쓰지 않는다. 패널 화면에는 제목 대신 탭. |
| `h1` | 글 | 17px | 24px | 600 | — | 모달·빈 화면 제목. |
| `h3` | 글 | 13px | 20px | 600 | — | 패널 제목(패널 헤더 36px 안). |
| `body` | 글 | 13px | 20px | 400 | — | 기본 글자 — 표 셀, 목록, 설명. 이 시스템의 기준 크기. |
| `caption` | 글 | 11px | 16px | 400 | — | 시각·출처·단위. |
| `overline` | 글 | 11px | 16px | 500 | 0.06em | 표 헤더·라벨. 영문은 대문자 + 자간 0.06em, 한글은 자간 0. |
| `num-display` | 숫자 | 32px | 40px | 600 | -0.02em | 총자산 하나만. |
| `num-lg` | 숫자 | 20px | 28px | 600 | — | 계좌·통화 합계. |
| `num-md` | 숫자 | 13px | 20px | 500 | — | 표의 금액·수익률 — 본문과 같은 크기, tabular. |
| `num-sm` | 숫자 | 11px | 16px | 500 | — | 보조 수치. |
| `code` | 코드 | 12px | 16px | 400 | — | 종목코드·ISIN. |

### 10-4. 간격·모서리·레이아웃·그림자

| 토큰 | 값 | 용도 |
|---|---|---|
| `space-1` | `4px` | 아이콘-글자 간격. |
| `space-2` | `8px` | 배지 안쪽, 인라인 요소 사이. |
| `space-3` | `12px` | 표 셀 세로 패딩, 카드 안 줄 간격. |
| `space-4` | `16px` | 컨트롤 안쪽 가로 패딩. |
| `space-5` | `20px` | 카드 안쪽 패딩(모바일). |
| `space-6` | `24px` | 카드 안쪽 패딩(데스크톱), 카드 사이 간격. |
| `space-8` | `32px` | 섹션 사이. |
| `space-10` | `40px` | 페이지 좌우 여백(데스크톱). |
| `space-12` | `48px` | 큰 섹션 사이. |
| `space-16` | `64px` | 페이지 상단 여백. |
| `radius-card` | `6px` | 떠 있는 면(드롭다운·모달·툴팁)에만. 패널은 0. |
| `radius-control` | `4px` | 버튼·입력창·세그먼트 칸. |
| `radius-inner` | `2px` | 구분 칩(주식·채권). |
| `radius-badge` | `999px` | 상태 점·통화 점(원형). |
| `layout-header-height` | `44px` | 상단 바. |
| `layout-panel-head` | `36px` | 패널 헤더 높이. |
| `layout-row-height` | `32px` | 표·목록 행 높이. |
| `layout-content-max` | `1440px` | 화면 최대 폭 — 넓은 화면은 패널이 늘어난다. |
| `shadow-pop` | `0 8px 24px rgba(0, 0, 0, 0.55)` | 드롭다운·모달에만. 패널에는 없음. |

## 11. 대비 검증 결과 (WCAG 2)

- 글자: `text-primary` 14.5:1, `text-secondary` 8.0:1, `text-tertiary` 4.9:1 (`surface-base`·`card`·`card-hover`·`elevated` 중 최소값).
- 강조·신호·데이터 글자색은 모두 4.8:1 이상이고, `on-brand`는 오키드 채움 3종 위에서 6.0:1 이상이다.
- `border-strong`은 3.7:1이다. `border-subtle`과 `border-default`는 장식용이라 대비 기준을 적용하지 않는다.
- 의도적 근접: `status-danger`와 `market-up`은 색상각이 12°밖에 차이 나지 않는다. 그래서 오류에는 ⚠ 표시를 필수로 붙인다.

## 12. 컴포넌트

### 12-1. TopBar

클래스: `ds-bar · ds-brand · ds-tabs/ds-tab · ds-spacer`

화면 맨 위 44px 바다. 왼쪽부터 브랜드 표시, 페이지 탭, 오른쪽에 전역 설정(표시 통화, 금액 가리기)을 둔다.

- 현재 페이지는 `ds-tab[aria-selected=true]`로 표시한다. 글자 `text-primary`에 오키드 밑줄 2px이다. 탭 글자 자체는 색으로 칠하지 않는다.
- 브랜드 마크는 오키드 마름모(8px) 하나다. 이 화면에서 오키드가 쓰이는 몇 안 되는 곳이다.
- 바 안에는 주요 버튼(오키드 채움)을 두지 않는다.
### 12-2. Panel

클래스: `ds-grid · ds-panel · ds-panel__head/__title/__meta/__body`

패널은 화면을 나누는 기본 단위다. 떠 있는 카드가 아니다. 그림자, 둥근 모서리, 외곽선을 쓰지 않는다.

- 패널끼리는 `ds-grid`의 1px 틈(`border-subtle`)으로 구분한다. 틈이 곧 구분선이다.
- 헤더는 36px(`layout-panel-head`)이고, 제목은 `h3` 13px 600으로 쓴다. 오른쪽에는 시각·필터 같은 메타를 `caption`으로 둔다.
- 본문 안쪽 여백은 `space-3`(12px)이다. 패널 안에 패널이나 카드를 다시 넣지 않는다.
- 소비자가 주는 것: 제목, 선택적 메타, 본문.
### 12-3. StatValue

클래스: `ds-stat · ds-stat__value(--lg) · ds-stat__sub · ds-label`

화면의 주인공 숫자 하나다. 라벨은 `ds-label`, 값은 `num-display` 32px 600(화면에 하나), 그 아래 등락과 기준 시각을 붙인다.

- 값은 무채색(`text-primary`)이고, 색은 등락 글자에만 붙는다.
- 환산값은 사용한 환율과 시각을 `caption`으로 함께 적는다.
- 수집 실패면 0이 아니라 "—"와 `FreshnessBadge` error로 표시한다.
### 12-4. ChangeValue

클래스: `ds-change--up/--down/--flat`

등락은 숫자의 **글자색으로만** 표시한다. 배경 알약이나 배지는 쓰지 않는다.

- 상승은 `market-up`(빨강)과 + 부호, 하락은 `market-down`(파랑)과 − 부호(유니코드 마이너스), 보합은 `market-flat`이다.
- 부호가 색과 함께 방향을 전달하므로 ▲▼는 생략해도 된다. 단, 색각 대비가 필요한 화면에서는 붙인다.
- 금리 변동은 bp로 쓴다.
### 12-5. FreshnessBadge

클래스: `ds-status--fresh/--delayed/--stale/--closed/--error`

데이터 옆 신선도 표시다. 외곽선 배지 대신 6px 점과 11px 문구로 조용하게 쓴다.

- 상태는 최신(`status-success`), 지연(`status-warning`), 오래됨(`text-tertiary`), 장 마감(`text-secondary`), 오류(⚠ + `status-danger`)다.
- 주로 패널 헤더 오른쪽 메타 자리에 둔다.
### 12-6. CurrencySwitch

클래스: `ds-seg · ds-seg__opt[aria-pressed]`

자산 화면 전체의 표시 통화를 바꾸는 글자 세그먼트다. 상단 바 오른쪽에 둔다.

- 선택 칸은 `surface-elevated` 채움에 `text-primary`, 나머지는 `text-tertiary`다. 색 점을 넣지 않는다(통화색은 차트와 목록에서만).
- 환산은 데이터 계층이 하고, 선택은 기기에 저장한다.
### 12-7. Button

클래스: `ds-btn · --primary · --ghost`

버튼에는 외곽선이 없다. 높이 28px, `radius-control` 4px, 글자 13px 500이다.

- 기본 버튼은 `surface-elevated` 채움이고, hover 때 `border-default`가 된다.
- 주요 버튼(오키드 채움, 글자 `on-brand`)은 **화면 전체에 하나**만 둔다.
- 보조 동작은 `ghost`(투명 → hover 때 채움)로 쓴다.
### 12-8. HoldingsTable

클래스: `ds-table · ds-table__name/__sub · ds-kind · ds-ccy--krw/usd/jpy/eur · is-num`

보유 자산 목록이다. 행 높이 32px이고, 행 사이 구분선 없이 hover 배경으로만 행을 짚는다.

- 이름 옆 부제(`ds-table__sub`)에 계좌·코드를 적는다. **채권은 쿠폰·만기를, 채권 ETF는 YTM을 반드시** 적는다.
- 숫자 열은 오른쪽 정렬이고 `tabular-nums`다. 금액은 원래 통화로 쓴다. 표시 통화 환산은 합계에서만 한다.
- 구분 칩(`ds-kind`)은 무채색이다. 자산군을 색으로 구분하지 않는다.
### 12-9. AllocationBar

클래스: `ds-alloc__bar/__seg/__list/__row/__pct/__amt`

비율을 6px 한 줄 막대와 목록으로 보여 준다. 도넛 차트는 쓰지 않는다.

- 계열색은 `currency-*`(채도 낮은 슬레이트·청록·세이지·샌드)이고, 조각 사이는 1px 틈이다.
- 목록에는 통화 코드, 비율(`text-primary`), 금액(`text-tertiary`)을 쓴다. 색만으로 읽게 두지 않는다.
- (의도적 추가) 4통화 범위용이다.
### 12-10. BondYields

클래스: `ds-table(국가·2년·10년·변동)`

한국·미국·일본·독일 국채 2년·10년 금리다. 보유 채권의 맥락을 보여 준다.

- 금리는 `%` 소수 셋째 자리, 변동은 bp 정수로 `ChangeValue` 글자색을 쓴다.
- 금리 상승을 빨강으로 칠하는 것은 "값이 올랐다"는 뜻이지 좋고 나쁨이 아니다. 해석 문구는 붙이지 않는다.
- (의도적 추가) 2026-12 채권 범위 확장용이다.
### 12-11. AmountMask

클래스: `ds-amount · ds-masked(컨테이너) · kbd`

화면 공유나 외부에서 금액만 가린다. 기존 사이트 기능을 이어받았다.

- 금액 요소에는 `ds-amount`를 붙이고, 상위 요소에 `ds-masked`를 토글한다. 비율과 등락은 가리지 않는다.
- 열람 가림일 뿐 보안이 아니다. 실제 보호는 암호문 발행이 맡는다.
### 12-12. AssetHome

클래스: `위 전부 조합 — design/system/asset-home.html`

자산 홈을 이 시스템의 부품으로 조합한 기준 시안이다. 새 화면을 만들 때 이 밀도와 배치를 기준으로 삼는다.

- 상단 바: 브랜드, 탭, 신선도, 표시 통화, 금액 가리기, 주요 버튼(화면에 하나뿐인 오키드 채움)을 둔다.
- 1행: 총자산(2/4), 계좌 목록(1/4), 통화별 배분(1/4)
- 2행: 보유 자산 표(3/4), 국채 금리(1/4)
- 모든 패널은 1px 틈으로 붙어 있다. 오키드는 브랜드 마크, 활성 탭 밑줄, 주요 버튼 세 곳에만 쓰고, 나머지 색은 등락과 통화 점뿐이다.
- 예시 숫자는 설명용 가상값이다.
