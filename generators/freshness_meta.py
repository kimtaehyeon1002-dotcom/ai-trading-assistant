"""실행 기록(runlog.json) 누적 + docs/data/meta/freshness.json 발행.

runlog.json은 CI와 데스크톱이 같이 쓰는 **누적 원장**이다 — 이전 발행본과 이번 실행 기록
(utils.runlog)을 병합해 저장하고, 그 결과에서 Settings ④(데이터 갱신 안내)의 단일 fetch 소스인
freshness.json을 파생한다. 종전에는 AI Office 생성기가 runlog 저장을 맡았으나 2026-12 자가점검
루프·AI Office 제거로 이 모듈이 이어받았다(위치도 docs/ai-office/ → docs/data/meta/).
반드시 build.py 공통 마무리 단계의 마지막 워커 기록 이후에 호출해야 정확하다.
"""
from __future__ import annotations

from pathlib import Path

from config.freshness import CADENCE_MIN
from config.settings import DOCS_DIR
from utils import runlog
from utils.dates import now_kst
from utils.jsonio import load_json, save_json

RUNLOG_PATH = DOCS_DIR / "data" / "meta" / "runlog.json"
FRESHNESS_PATH = DOCS_DIR / "data" / "meta" / "freshness.json"


def persist_runlog(path: Path | None = None) -> dict[str, dict]:
    """이전 runlog.json과 이번 실행 기록을 병합·저장하고 병합된 워커 기록을 반환한다."""
    path = path or RUNLOG_PATH
    prev = load_json(path, default={}) or {}
    prev_workers = prev.get("workers", {}) if isinstance(prev, dict) else {}
    merged = {**prev_workers, **runlog.records()}
    save_json(path, {"updated_at": now_kst().isoformat(), "workers": merged})
    return merged


def generate() -> None:
    workers = persist_runlog()
    sources = {
        name: {
            "status": rec.get("status"),
            "last_built": rec.get("last_run"),
            "expected_T_min": CADENCE_MIN.get(name),
            "items": rec.get("items"),
            "duration_ms": rec.get("duration_ms"),
        }
        for name, rec in workers.items()
        if isinstance(rec, dict)
    }
    save_json(FRESHNESS_PATH, {"generated_at": now_kst().isoformat(), "sources": sources})
