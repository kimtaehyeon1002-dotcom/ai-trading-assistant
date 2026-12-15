"""보안 가드 — design/29 §7 (공개 저장소 전제).

T4: 이 저장소는 **조회 전용**이다. 증권사·거래소 키가 CI 시크릿으로 들어가 있으므로 코드에 주문·출금
    경로가 생기는 순간 키 유출의 피해가 "잔고 노출"에서 "자산 이동"으로 커진다. 그 경로가 소스에
    들어오지 못하게 막는다.
T2: 저장소가 공개라 GitHub Actions 로그도 공개다. 자산 경로의 로그 호출은 **값을 싣지 않는다** —
    계좌·종목 라벨과 상태 문구만 남긴다.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 주문·정정·취소·출금 경로(KIS·키움 REST·키움 OCX·BYBIT). 문서 주석에서 언급하는 것은 허용하지
# 않는다 — 의도를 설명할 일이 있으면 이 테스트 파일에 적는다.
_FORBIDDEN = re.compile(
    r"/trading/order|order-cash|order-rvsecncl|/domestic-bond/v1/trading/(buy|sell)"
    r"|/api/dostk/ordr|SendOrder|/v5/order/|/v5/asset/withdraw|/v5/asset/transfer"
)
_SCAN_DIRS = ("collectors", "repositories", "generators", "calculators", "validators",
              "utils", "app", "scripts", "config", "static/js")


def _sources():
    for d in _SCAN_DIRS:
        for p in (ROOT / d).rglob("*"):
            if p.suffix in (".py", ".js") and p.is_file():
                yield p
    yield ROOT / "build.py"


def test_no_order_or_withdraw_endpoints_in_source():
    hits = []
    for p in _sources():
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if _FORBIDDEN.search(line):
                hits.append(f"{p.relative_to(ROOT)}:{i}: {line.strip()}")
    assert hits == [], "주문·출금 경로 발견(조회 전용 저장소):\n" + "\n".join(hits)


# 자산 값을 다루는 모듈 — 여기의 로그 호출은 값 인자를 갖지 않는다.
_ASSET_MODULES = (
    "repositories/asset_repository.py",
    "repositories/asset_snapshot_repository.py",
    "generators/asset/generate.py",
    "generators/portfolio/generate.py",
    "collectors/kis_collector.py",
    "collectors/bybit_collector.py",
    "collectors/kiwoom_collector.py",
    "utils/crypto.py",
)
_VALUE_WORDS = re.compile(
    r"krw|usd|amount|balance|total|pnl|principal|value|price|qty|quantity|equity|deposit"
    r"|reported|computed|ratio|payload|passphrase|secret|token", re.I)
_LOG_METHODS = {"debug", "info", "warning", "error", "exception", "critical"}


def _log_calls(tree):
    for node in ast.walk(tree):
        if (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                and node.func.attr in _LOG_METHODS
                and isinstance(node.func.value, ast.Name) and node.func.value.id in ("log", "logger")):
            yield node


def _is_presence_check(e) -> bool:
    return (isinstance(e, ast.Compare) and len(e.ops) == 1 and isinstance(e.ops[0], (ast.Is, ast.IsNot))
            and isinstance(e.comparators[0], ast.Constant) and e.comparators[0].value is None)


def test_asset_path_logs_carry_no_values():
    hits = []
    for rel in _ASSET_MODULES:
        path = ROOT / rel
        src = path.read_text(encoding="utf-8")
        for call in _log_calls(ast.parse(src)):
            exprs = list(call.args[1:]) + [k.value for k in call.keywords]
            if call.args and isinstance(call.args[0], ast.JoinedStr):  # f-string 안의 식
                exprs += [v.value for v in call.args[0].values if isinstance(v, ast.FormattedValue)]
            for e in exprs:
                if _is_presence_check(e):  # "확보 여부"(참·거짓)만 찍는 것은 허용
                    continue
                seg = ast.get_source_segment(src, e) or ""
                if _VALUE_WORDS.search(seg):
                    hits.append(f"{rel}:{call.lineno}: {seg}")
    assert hits == [], "자산 경로 로그에 값 인자(공개 Actions 로그로 샌다):\n" + "\n".join(hits)


# ---------- T5: CSP — 인라인 스크립트는 해시로 허용된 것만 ----------

def test_csp_hash_matches_rendered_inline_scripts(monkeypatch, tmp_path):
    import base64
    import hashlib

    from generators import skeleton_v2

    monkeypatch.setattr(skeleton_v2, "DOCS_DIR", tmp_path)
    html = skeleton_v2.generate().read_text(encoding="utf-8")
    csp = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', html)
    assert csp, "base_v2.html에 CSP 메타가 없다"
    assert "script-src 'self'" in csp.group(1) and "'unsafe-inline'" not in csp.group(1)
    for body in re.findall(r"<script>(.*?)</script>", html, re.S):
        h = "sha256-" + base64.b64encode(hashlib.sha256(body.encode("utf-8")).digest()).decode()
        assert h in csp.group(1), f"인라인 스크립트 해시가 CSP에 없다(부트 스니펫을 바꿨다면 해시 갱신): {h}"


def test_page_templates_have_no_inline_scripts():
    """페이지 템플릿의 인라인 <script>는 CSP에 막힌다 — 외부 파일 + data-* 속성으로 넘긴다."""
    hits = []
    for p in (ROOT / "templates").rglob("*.html"):
        if p.name == "base_v2.html":
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", line):
                hits.append(f"{p.relative_to(ROOT)}:{i}")
    assert hits == [], "인라인 스크립트: " + ", ".join(hits)


def test_external_stylesheets_have_sri():
    text = (ROOT / "templates" / "base_v2.html").read_text(encoding="utf-8")
    for tag in re.findall(r"<link[^>]+https://[^>]+>", text, re.S):
        if 'rel="stylesheet"' in tag:
            assert "integrity=" in tag and 'crossorigin="anonymous"' in tag, tag


# ---------- S5: 외부 액션은 커밋 해시로 고정 ----------

def test_external_actions_pinned_to_commit_sha():
    """태그(@v4)는 움직인다 — 액션 저장소가 털리면 태그가 악성 커밋을 가리킬 수 있고, 그 액션은
    자산·증권사 시크릿을 받는 잡에서 돈다. 외부 액션은 40자리 커밋 해시로만 참조한다."""
    hits = []
    for p in (ROOT / ".github").rglob("*.yml"):
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            m = re.search(r"uses:\s*([^\s#]+)", line)
            if not m or m.group(1).startswith("./"):
                continue
            if not re.search(r"@[0-9a-f]{40}$", m.group(1)):
                hits.append(f"{p.relative_to(ROOT)}:{i}: {m.group(1)}")
    assert hits == [], "커밋 고정 안 된 외부 액션:\n" + "\n".join(hits)
