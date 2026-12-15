"""키 연결 도구 — 목록은 config/secrets_registry.py 하나에서 나온다(design/29 §7).

    python scripts/keys.py status            로컬(.env)·GitHub Secrets 등록 현황
    python scripts/keys.py template          .env 양식 출력(> .env.example)
    python scripts/keys.py push [--env F]    .env 값을 GitHub Secrets로 — 미리보기
    python scripts/keys.py push --apply      실제 등록(gh CLI 로그인 필요)

규칙: **값은 어떤 경로로도 출력하지 않는다.** gh에는 값을 명령줄 인자가 아니라 표준입력으로
넘긴다(인자는 프로세스 목록에 보인다).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from config.secrets_registry import SECRETS, render_env_example, validate  # noqa: E402


def read_env_file(path: Path) -> dict[str, str]:
    """config/settings._load_dotenv와 같은 규칙(KEY=VALUE, 줄 첫 글자 # 주석, 감싼 따옴표 제거)."""
    out: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return out
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        out[k.strip()] = v
    return out


def _repo() -> str | None:
    try:
        url = subprocess.run(["git", "-C", str(ROOT), "remote", "get-url", "origin"],
                             capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None
    tail = url.split("github.com")[-1].lstrip(":/")
    return tail[:-4] if tail.endswith(".git") else tail


def github_secret_names(repo: str | None) -> set[str] | None:
    """등록된 시크릿 **이름**만(값은 GitHub도 돌려주지 않는다). gh가 없거나 실패하면 None."""
    if not repo:
        return None
    try:
        r = subprocess.run(["gh", "secret", "list", "--repo", repo, "--json", "name"],
                           capture_output=True, text=True, check=True)
        return {x["name"] for x in json.loads(r.stdout or "[]")}
    except (OSError, subprocess.CalledProcessError, json.JSONDecodeError):
        return None


def _pad(text: str, width: int) -> str:
    """한글은 터미널에서 두 칸을 차지한다 — 표시 폭 기준으로 채운다."""
    import unicodedata
    w = sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in text)
    return text + " " * max(0, width - w)


def cmd_status(env: dict[str, str], gh_names: set[str] | None) -> list[str]:
    rows = [f"{_pad('이름', 22)}| {_pad('상태', 7)}| {_pad('로컬 .env', 10)}| {_pad('GitHub', 10)}| 메모",
            "-" * 22 + "|" + "-" * 8 + "|" + "-" * 11 + "|" + "-" * 11 + "|------"]
    missing_required = 0
    for s in SECRETS:
        v = env.get(s.name, "")
        need_local = s.scope in ("local", "both")
        need_ci = s.scope in ("ci", "both")
        local = ("있음" if v else "비어 있음") if need_local else "—"
        if not need_ci:
            remote = "—"
        elif gh_names is None:
            remote = "확인 불가"
        else:
            remote = "등록" if s.name in gh_names else "없음"
        note = validate(s.name, v) or ""
        if s.optional:
            note = ("선택 · " + note) if note else "선택"
        status = "예정" if s.status == "planned" else "사용 중"
        if s.status == "active" and not s.optional and (
                (need_local and not v and s.scope == "local") or (need_ci and remote == "없음")):
            missing_required += 1
        rows.append(f"{_pad(s.name, 22)}| {_pad(status, 7)}| {_pad(local, 10)}| {_pad(remote, 10)}| {note}")
    rows.append("")
    rows.append(f"사용 중 필수 키 중 GitHub 미등록: {missing_required}개"
                + ("" if gh_names is not None else " (gh 미로그인 — GitHub 열은 확인 불가)"))
    return rows


def plan_push(env: dict[str, str]) -> list[tuple[str, str]]:
    """[(이름, 판정)] — 판정: 등록 | 비어 있음(건너뜀) | 형식 오류: … | 로컬 전용(건너뜀)."""
    plan = []
    for s in SECRETS:
        v = env.get(s.name, "")
        if s.scope == "local":
            plan.append((s.name, "로컬 전용(건너뜀)"))
        elif not v:
            plan.append((s.name, "비어 있음(건너뜀)"))
        elif (problem := validate(s.name, v)) and s.name != "ASSET_PASSPHRASE":
            plan.append((s.name, f"형식 오류(건너뜀): {problem}"))
        else:
            # 비밀번호 길이는 권고라 막지 않고 경고만 붙인다.
            plan.append((s.name, "등록" + (f" — 경고: {problem}" if problem else "")))
    return plan


def apply_push(env: dict[str, str], plan: list[tuple[str, str]], repo: str, runner=subprocess.run) -> list[str]:
    out = []
    for name, verdict in plan:
        if not verdict.startswith("등록"):
            continue
        r = runner(["gh", "secret", "set", name, "--repo", repo],
                   input=env[name], text=True, capture_output=True)
        out.append(f"{name}: {'등록됨' if r.returncode == 0 else '실패 — ' + (r.stderr or '').strip()[:120]}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="키 연결 도구(값은 출력하지 않는다)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("template")
    p = sub.add_parser("push")
    p.add_argument("--env", default=str(ROOT / ".env"), help="값을 읽을 파일(기본 .env)")
    p.add_argument("--apply", action="store_true", help="실제로 GitHub Secrets에 등록")
    a = ap.parse_args(argv)

    if a.cmd == "template":
        sys.stdout.write(render_env_example())
        return 0
    if a.cmd == "status":
        env = read_env_file(ROOT / ".env")
        print("\n".join(cmd_status(env, github_secret_names(_repo()))))
        return 0

    env = read_env_file(Path(a.env))
    plan = plan_push(env)
    for name, verdict in plan:
        print(f"{name:<25} {verdict}")
    n = sum(v.startswith("등록") for _, v in plan)
    repo = _repo()
    if not a.apply:
        print(f"\n미리보기 — 등록 대상 {n}개 → {repo}. 실제 등록은 --apply")
        return 0
    if not repo:
        print("origin 원격을 찾지 못했다 — 중단")
        return 1
    print("\n".join(apply_push(env, plan, repo)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
