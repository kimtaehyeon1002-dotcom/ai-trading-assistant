"""키 레지스트리 계약 — design/29 §7. 키 목록이 한 곳(config/secrets_registry.py)에만 있게 한다."""
from __future__ import annotations

import re
import sys
from pathlib import Path

from config import secrets_registry as reg

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import keys  # noqa: E402

_SENTINEL = "SENTINEL-VALUE-9f3a"


def test_every_workflow_secret_is_registered():
    used = set()
    for p in (ROOT / ".github").rglob("*.yml"):
        used |= set(re.findall(r"secrets\.([A-Z0-9_]+)", p.read_text(encoding="utf-8")))
    used.discard("GITHUB_TOKEN")
    missing = used - set(reg.BY_NAME)
    assert not missing, f"워크플로가 쓰는데 레지스트리에 없는 키: {sorted(missing)}"
    planned_but_used = {n for n in used if reg.BY_NAME[n].status == "planned"}
    assert not planned_but_used, f"이미 쓰이는데 [예정]으로 표시된 키: {sorted(planned_but_used)}"


def test_every_env_read_in_code_is_registered_or_config():
    pat = re.compile(r"""(?:getenv|environ\.get)\(\s*['"]([A-Z0-9_]+)['"]|environ\[\s*['"]([A-Z0-9_]+)['"]""")
    used = set()
    for p in ROOT.rglob("*.py"):
        if any(part in (".venv", "venv", "tests", ".claude") for part in p.parts):
            continue
        for a, b in pat.findall(p.read_text(encoding="utf-8")):
            used.add(a or b)
    unknown = used - set(reg.BY_NAME) - reg.CONFIG_VARS
    assert not unknown, f"레지스트리·설정 목록 어디에도 없는 환경변수: {sorted(unknown)}"


def test_env_example_is_generated_from_registry():
    assert (ROOT / ".env.example").read_text(encoding="utf-8") == reg.render_env_example(), \
        ".env.example이 레지스트리와 다르다 — python scripts/keys.py template > .env.example"


def test_registry_fields_are_valid():
    names = [s.name for s in reg.SECRETS]
    assert len(names) == len(set(names))
    for s in reg.SECRETS:
        assert s.scope in ("ci", "local", "both"), s.name
        assert s.status in ("active", "planned"), s.name


def test_validators_never_echo_the_value():
    for s in reg.SECRETS:
        if s.check:
            msg = s.check(_SENTINEL) or ""
            assert _SENTINEL not in msg, s.name


def test_status_and_push_preview_never_print_values():
    env = {s.name: _SENTINEL for s in reg.SECRETS}
    text = "\n".join(keys.cmd_status(env, gh_names={"KIS_APP_KEY"}))
    text += "\n".join(v for _, v in keys.plan_push(env))
    assert _SENTINEL not in text


def test_apply_push_sends_value_via_stdin_not_argv():
    calls = []

    class R:
        returncode = 0
        stderr = ""

    def fake_run(args, **kw):
        calls.append((args, kw.get("input")))
        return R()

    env = {"ECOS_API_KEY": _SENTINEL}
    plan = [("ECOS_API_KEY", "등록"), ("FRED_API_KEY", "비어 있음(건너뜀)")]
    out = keys.apply_push(env, plan, "owner/repo", runner=fake_run)
    assert len(calls) == 1
    args, stdin = calls[0]
    assert _SENTINEL not in " ".join(args) and stdin == _SENTINEL
    assert out == ["ECOS_API_KEY: 등록됨"]


def test_push_preview_flags_bad_formats_and_skips_empty():
    env = {"KIS_ACCOUNT_ISA": "123", "BOND_HOLDINGS": "{not json", "ECOS_API_KEY": "x"}
    plan = dict(keys.plan_push(env))
    assert plan["KIS_ACCOUNT_ISA"].startswith("형식 오류")
    assert plan["BOND_HOLDINGS"].startswith("형식 오류")
    assert plan["ECOS_API_KEY"] == "등록"
    assert plan["FRED_API_KEY"].startswith("비어 있음")
