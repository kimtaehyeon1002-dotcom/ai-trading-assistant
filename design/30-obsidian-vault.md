# 30. 옵시디언 데이터센터(TH_DATA) — 재정비 3단계

> 상태: **초안 v2(2026-12-15)**. v1(기록장)을 사용자 요청으로 확장 — "옵시디언을 데이터센터화".
> 관련: design/29(데이터 소스·보안), TH_DATA/README.md(vault 계약 — 본 문서 확정 시 갱신 대상).

---

## 1. 한 줄 정의

**시장·거시·종목 데이터의 원본은 전부 TH_DATA에 산다.** 수집 봇은 vault에 쌓기만 하고, 사이트·옵시디언·AI는
vault에서 꺼내 쓴다. 자산(잔고)만 예외로 이 저장소의 암호화 파이프라인에 남는다(§7).

```
 외부 소스 ──► 수집 봇(Actions) ──► ┌──────── TH_DATA = 데이터센터 ─────────┐
 (design/29)    검증·중복 제거       │ ① 원천 데이터  70_Data/*.csv (누적)    │
                                     │ ② 카탈로그     70_Data/_catalog/*.md   │
                                     │ ③ 대상 노트    60_Market/** (최신값)    │
                                     │ ④ 기록         10_Journal/** (날짜별)   │
                                     │ ⑤ 사람의 생각  00·20·30·40 (사용자)     │
                                     │ ⑥ 관제         00_Home · 50_Ops/상태판  │
                                     └───┬──────────────┬──────────────┬──────┘
                                         ▼              ▼              ▼
                                  옵시디언 앱      사이트 빌드      AI 분석
                                  (표·차트·그래프)  (환율·금리로     (vault 전체를
                                                   채권·외화 평가)   맥락으로 읽음)
```

**현재 vault 실측(2026-12-15):** 노트 약 160개, 마지막 커밋 2026-08-15(봇 정지 이후 멈춤).
플러그인은 calendar·excalidraw·git·kanban·style-settings·tasks·table-editor·templater —
**Dataview가 없어** 봇이 노트에 넣은 Dataview 표가 지금 렌더되지 않는다. `50_Ops/loop/`는 폐기한 점검
루프의 잔재(제거 대상).

---

## 2. 층 구조

### ① 원천 데이터 — `70_Data/` (봇 전용, 누적만)

한 데이터셋 = 한 폴더, 연도별 CSV. **행 추가만** 하고 같은 키(날짜·대상)는 덮어써 멱등을 보장한다.

```
70_Data/
├─ fx/            usdkrw.csv · jpykrw.csv · eurkrw.csv · eurusd.csv        date,value,source
├─ yields/        kr_2y · kr_10y · us_2y · us_10y · jp_2y · jp_10y · de_2y · de_10y
├─ indices/       kospi · kosdaq · sp500 · nasdaq · sox · nikkei · dax · night_futures
├─ macro/         cpi_us · pce · unemployment · nfp · base_rate_kr · ...   date,value,released_at
├─ prices/        {티커}.csv — 워치리스트·보유 종목 일봉(종가·거래량)
├─ fundamentals/  {티커}.csv — 분기 재무(DART·EDGAR)
├─ news/          YYYY-MM.jsonl — 기사 색인(제목·출처·링크·분류·종목·중요도) — 본문은 저장 안 함
├─ events/        calendar.csv — 지표 발표·실적·FOMC 일정
└─ _catalog/      데이터셋마다 노트 1개(②)
```

CSV인 이유: git diff가 행 단위로 읽히고, 옵시디언·파이썬·엑셀 어디서나 열린다. 규모 추정 — 일간 시계열 30개 ×
연 250행 ≈ 연 0.5MB, 뉴스 색인 월 1~2MB. 연도별 분할로 파일당 크기를 묶는다.

### ② 카탈로그 — `70_Data/_catalog/{데이터셋}.md` (봇 갱신)

```yaml
---
type: dataset
id: yields/us_10y
source: 미 재무부 Daily Treasury Par Yield Curve
license: 공개(미 정부 저작물)
cadence: 영업일 1회
columns: [date, value, source]
first: 2026-12-15
last: 2026-12-15
rows: 1
status: ok            # ok | stale | failed — 마지막 실행 기준
---
```

"이 숫자가 어디서 왔고 언제 갱신됐나"에 노트 하나로 답한다. 라이선스 칸이 design/29의 공공누리 4유형
같은 제약을 기록하는 자리다.

### ③ 대상 노트 — `60_Market/` (봇 전용)

대상 하나 = 노트 하나. **frontmatter = 최신 스냅샷**, 본문 = 차트 + 링크. Bases 표의 행이 된다.

```
60_Market/
├─ 통화/   USDKRW.md · JPYKRW.md · EURKRW.md
├─ 금리/   한국10년.md · 미국10년.md · ...
├─ 지수/   KOSPI.md · S&P500.md · ...
├─ 지표/   미국CPI.md · ...
└─ 종목/   삼성전자.md · ...  (워치리스트·보유·매매 이력 종목만)
```

```yaml
---
type: market-entity
kind: yield
id: us_10y
name: 미국 10년 국채
last: 4.86
change_1d: -0.03
change_1w: 0.11
asof: 2026-12-12
data: "[[70_Data/_catalog/yields-us_10y]]"
memo: "[[20_Memory/macro/미국10년]]"   # 사용자 메모와 양방향 연결
---
```

봇 노트와 사용자 메모를 **파일 단위로 나눈다**(봇: `60_Market/`, 사람: `20_Memory/`). 한 파일을 둘이 같이 쓰지
않으므로 git 충돌이 원천적으로 없다.

### ④ 기록 — `10_Journal/` (봇 전용)

| 폴더 | 내용 |
|---|---|
| `daily/YYYY-MM-DD.md` | 그날 시장 한 장 — 환율·금리·지수 표(①에서 읽어 렌더), 뉴스 TOP 5, 일정. 기존 morning·news 통합 |
| `weekly/YYYY-Www.md` | 주간 변화표 + 그 주 뉴스 TOP |
| `trades/YYYY-MM-DD.md` | 체결 기록(현행 유지) |

### ⑤ 사람의 생각 — 기존 사용자 폴더 유지

`00_Watchlist/`(관심 종목 = 봇 수집 대상 목록) · `20_Memory/`(종목·테마·거시 메모) · `30_Insights/`(원칙·전략) ·
`40_Review/`(복기). 봇은 빈 틀만 만들고 내용은 건드리지 않는다(현행 계약).

### ⑥ 관제 — `00_Home.md` · `50_Ops/상태판.md`

- `00_Home.md`: vault 첫 화면. Bases 표 4개(통화·금리·지수·관심 종목 최신값) + 오늘 daily 링크.
- `50_Ops/상태판.md`: 봇이 실행마다 다시 쓰는 단일 노트 — 데이터셋별 마지막 갱신·행 수·실패 원인 표.
  **자가 점검 루프가 아니다**(판단·재시도·자동 수정 없음). 카탈로그 status를 모아 보여 주기만 한다.

---

## 3. 조회·시각화

| 도구 | 쓰는 곳 | 비고 |
|---|---|---|
| **Bases**(옵시디언 코어) | ③ 대상 노트 표 — 정렬·필터·수식 | 플러그인 설치 불필요. 노트 속성만 읽는다 |
| **Dataview**(커뮤니티) | ①의 CSV를 읽어 표·추이 (`dv.io.csv`) | **설치 필요** — 기존 스텁의 Dataview 표도 이걸로 살아난다 |
| Charts 계열 플러그인 | 금리·환율 선 차트 | 선택 — 없으면 표로 대체 |
| 그래프 뷰 | 종목↔테마↔뉴스↔매매 연결 | 링크만 잘 걸면 공짜 |

CSV 차트가 무거우면 봇이 차트용 요약(최근 60일)만 노트 본문 표로 같이 써 준다 — 플러그인 없이도 읽힌다.

---

## 4. 소비자

1. **옵시디언(사람)** — PC·휴대폰. obsidian-git으로 자동 pull.
2. **사이트 빌드** — 자산 평가에 쓰는 환율·금리를 vault ①에서 읽는다(design/29 §3~4). 수집과 평가가 분리되어
   소스가 죽어도 마지막 정상값 + 기준일로 평가할 수 있다.
3. **AI** — vault 로컬 클론을 Claude 등에 통째로 맥락으로 준다. 주 1회 "이번 주 정리"를 `10_Journal/weekly/`에
   쓰는 작업(선택). 구조화된 frontmatter·CSV라 AI가 숫자를 지어내지 않고 인용할 수 있다.

---

## 5. 수집 흐름(클라우드)

```
Actions(이 저장소, 하루 2회 + 뉴스는 더 자주)
  1. TH_DATA checkout (TH_DATA_TOKEN — 그 저장소 contents 쓰기만)
  2. collectors → validators     (design/29 소스, 실패한 데이터셋만 건너뜀)
  3. 70_Data CSV에 upsert         (키: date[+대상]) — 같은 값이면 diff 없음
  4. 카탈로그·대상 노트·daily·상태판 재생성
  5. TH_DATA에 커밋·push          (충돌 시 rebase 재시도 — 봇 전용 폴더만 쓰므로 실충돌 없음)
  6. 자산 빌드가 필요하면 같은 checkout에서 환율·금리를 읽는다
```

---

## 6. 사이트에서 정리되는 것

시장 페이지 6개(모닝·뉴스·매크로·종목·재무·기술분석)와 생성기·템플릿·JS는 은퇴 — 데이터는 vault가 갖고,
보는 곳은 옵시디언이다. collectors·validators·calculators는 데이터센터 수집에 그대로 재사용한다.

**별건(사용자 결정 대기):** 공개 매매일지 페이지가 건별 금액·손익을 평문 공개 중 → ① 암호화 ② 금액 제거
③ 사이트에서 빼고 vault만.

---

## 7. 경계 — 데이터센터에 넣지 않는 것

TH_DATA는 비공개지만 **평문**이다(토큰이 새면 전부 읽힌다).

| 넣는다 | 넣지 않는다 |
|---|---|
| 시장·거시·종목·뉴스 색인·일정 | 계좌 잔고·총자산·계좌번호·보유 수량 전체 |
| 체결 건별 기록(현행 유지) | 키·비밀번호·토큰 |
| 공공데이터(라이선스는 카탈로그에 명기) | 뉴스 본문 전문(저작권 — 제목·링크·요약만) |

검사: vault 쓰기 코드에 잔고·계좌 필드가 섞이면 실패하는 테스트(design/29 S1과 같은 방식).

---

## 8. 단계

| 단계 | 내용 | 확인 방법 |
|---|---|---|
| 30-A | `70_Data` 저장 계층(CSV upsert·연도 분할) + 카탈로그 + 상태판 — 환율 4·금리 8부터 | 임시 vault에 2회 실행 → 두 번째 diff 0 |
| 30-B | `60_Market` 대상 노트 + `00_Home` Bases 표 | 옵시디언에서 실제로 열어 확인(렌더) |
| 30-C | `daily`·`weekly` 통합 기록, 구 morning/news 생성 중지(파일은 보존) | |
| 30-D | 지수·거시·종목 가격·재무·뉴스 색인·일정 데이터셋 이전 | |
| 30-E | 사이트 시장 페이지 은퇴, 워크플로를 "데이터센터 수집" 하나로 통합, 자산 빌드가 vault 환율·금리 사용 | |
| 30-F | (선택) 주간 AI 정리 | |

정리: `50_Ops/loop/` 삭제, Dataview 설치(사용자 — 옵시디언 앱에서), TH_DATA/README.md 계약 갱신.
