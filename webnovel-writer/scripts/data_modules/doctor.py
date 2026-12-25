#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import importlib.util
import json
import platform
import sqlite3
import sys
from pathlib import Path
from typing import Any

from .config import DataModulesConfig
from .project_phase import (
    INIT_REQUIRED_DIRS,
    INIT_REQUIRED_FILES,
    PHASE_INIT_READY,
    PHASE_INIT_SCAFFOLDED,
    PHASE_NO_PROJECT,
    ProjectPhaseSnapshot,
    contract_files_for_chapter,
    resolve_project_phase,
)
from .projection_log import (
    latest_projection_run,
    projection_log_path,
    projection_run_failed,
    projection_run_pending,
)
from .story_runtime_health import build_story_runtime_health


SCHEMA_VERSION = "webnovel-doctor/v1"
CHECK_OK = "ok"
CHECK_WARNING = "warning"
CHECK_ERROR = "error"
CHECK_SKIPPED = "skipped"


def _check(
    check_id: str,
    *,
    status: str,
    severity: str,
    message: str,
    path: str = "",
    expected: str = "",
    actual: str = "",
    impact: str = "",
    repair: str = "",
) -> dict[str, Any]:
    return {
        "id": check_id,
        "status": status,
        "severity": severity,
        "message": message,
        "path": path,
        "expected": expected,
        "actual": actual,
        "impact": impact,
        "repair": repair,
    }


def _rel(project_root: Path, path: Path) -> str:
    try:
        return str(path.relative_to(project_root))
    except ValueError:
        return str(path)


def _read_json(path: Path) -> tuple[dict[str, Any], str]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}, "missing"
    except json.JSONDecodeError as exc:
        return {}, f"invalid json: {exc}"
    except OSError as exc:
        return {}, f"read error: {exc}"
    if not isinstance(payload, dict):
        return {}, "json root is not object"
    return payload, ""


def _expected_profile(snapshot: ProjectPhaseSnapshot) -> dict[str, Any]:
    expected_files = list(INIT_REQUIRED_FILES)
    expected_dirs = list(INIT_REQUIRED_DIRS)
    if snapshot.phase not in {PHASE_NO_PROJECT, PHASE_INIT_SCAFFOLDED, PHASE_INIT_READY}:
        expected_files.extend(snapshot.missing_contract_files)
    if snapshot.target_chapter > 0 and snapshot.phase not in {PHASE_NO_PROJECT, PHASE_INIT_SCAFFOLDED, PHASE_INIT_READY}:
        expected_files.extend(
            str(path.relative_to(Path(snapshot.project_root)))
            for path in contract_files_for_chapter(Path(snapshot.project_root), snapshot.target_chapter).values()
        )
    return {
        "phase": snapshot.phase,
        "target_chapter": snapshot.target_chapter,
        "files": sorted(set(expected_files)),
        "dirs": sorted(set(expected_dirs)),
    }


def _preflight_checks(preflight_report: dict[str, Any] | None) -> list[dict[str, Any]]:
    if not preflight_report:
        return []
    checks: list[dict[str, Any]] = []
    for item in preflight_report.get("checks") or []:
        if not isinstance(item, dict):
            continue
        ok = bool(item.get("ok"))
        name = str(item.get("name") or "unknown")
        checks.append(
            _check(
                f"preflight.{name}",
                status=CHECK_OK if ok else CHECK_ERROR,
                severity="info" if ok else "blocker",
                message=f"preflight {name} {'ok' if ok else 'failed'}",
                path=str(item.get("path") or ""),
                actual=str(item.get("error") or ""),
                impact="" if ok else "CLI thống nhất hoặc trình phân giải dự án có thể không khả dụng.",
                repair=(
                    "" if ok
                    else str(item.get("error")) if name == "project_layout"
                    else "Sửa đường dẫn hoặc vấn đề project_root do preflight báo ra trước."
                ),
            )
        )
    return checks


def _file_checks(project_root: Path, snapshot: ProjectPhaseSnapshot) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    for rel in INIT_REQUIRED_DIRS:
        path = project_root / rel
        exists = path.is_dir()
        checks.append(
            _check(
                f"file.dir.{rel}",
                status=CHECK_OK if exists else CHECK_ERROR,
                severity="info" if exists else "blocker",
                message=f"required directory {rel}",
                path=str(path),
                expected="directory exists",
                actual="exists" if exists else "missing",
                impact="" if exists else "Khung dự án chưa đầy đủ; các bước viết, sao lưu hoặc báo cáo về sau có thể ghi thất bại.",
                repair="" if exists else "Chạy lại /webnovel-init, hoặc tự tạo thư mục này rồi chạy lại doctor.",
            )
        )
    for rel in INIT_REQUIRED_FILES:
        path = project_root / rel
        exists = path.is_file()
        checks.append(
            _check(
                f"file.required.{rel}",
                status=CHECK_OK if exists else CHECK_ERROR,
                severity="info" if exists else "blocker",
                message=f"required file {rel}",
                path=str(path),
                expected="file exists",
                actual="exists" if exists else "missing",
                impact="" if exists else "Thiếu tệp khởi tạo dự án; nhận diện giai đoạn hiện tại và quy trình sau sẽ thiếu tin cậy.",
                repair="" if exists else "Dùng /webnovel-init để bổ sung khung dự án, hoặc tạo đủ tệp theo mẫu trong init_project.py.",
            )
        )

    if snapshot.phase not in {PHASE_NO_PROJECT, PHASE_INIT_SCAFFOLDED, PHASE_INIT_READY} and snapshot.target_chapter > 0:
        for name, path in contract_files_for_chapter(project_root, snapshot.target_chapter).items():
            exists = path.is_file()
            checks.append(
                _check(
                    f"file.contract.{name}",
                    status=CHECK_OK if exists else CHECK_ERROR,
                    severity="info" if exists else "blocker",
                    message=f"story contract {name}",
                    path=str(path),
                    expected="file exists",
                    actual="exists" if exists else "missing",
                    impact="" if exists else "Ngữ cảnh viết chương thiếu contract mạch chính, dễ viết lệch theo state hoặc dàn ý cũ.",
                    repair="" if exists else "Chạy webnovel.py story-system ... --persist --emit-runtime-contracts --chapter N.",
                )
            )
    return checks


def _json_checks(project_root: Path) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    json_files = [
        project_root / ".webnovel" / "state.json",
        project_root / ".story-system" / "MASTER_SETTING.json",
    ]
    for path in json_files:
        if not path.exists():
            checks.append(
                _check(
                    f"json.{_rel(project_root, path)}",
                    status=CHECK_SKIPPED,
                    severity="info",
                    message=f"{_rel(project_root, path)} not present",
                    path=str(path),
                    expected="valid JSON object when present",
                    actual="missing",
                )
            )
            continue
        payload, error = _read_json(path)
        checks.append(
            _check(
                f"json.{_rel(project_root, path)}",
                status=CHECK_OK if not error else CHECK_ERROR,
                severity="info" if not error else "blocker",
                message=f"{_rel(project_root, path)} json parse",
                path=str(path),
                expected="valid JSON object",
                actual="ok" if not error else error,
                impact="" if not error else "Không đọc được JSON sẽ làm CLI, dashboard hoặc bước suy luận trạng thái thất bại.",
                repair="" if not error else "Sửa định dạng JSON bằng UTF-8; nếu cần hãy khôi phục từ git/backup.",
            )
        )
        if path.name == "state.json" and not error:
            for key in ("project_info", "progress"):
                checks.append(
                    _check(
                        f"json.state.{key}",
                        status=CHECK_OK if isinstance(payload.get(key), dict) else CHECK_WARNING,
                        severity="info" if isinstance(payload.get(key), dict) else "warning",
                        message=f"state.json contains {key}",
                        path=str(path),
                        expected="object field",
                        actual=type(payload.get(key)).__name__,
                        impact="" if isinstance(payload.get(key), dict) else "Dự án cũ hoặc state sửa tay có thể thiếu trường runtime.",
                        repair="" if isinstance(payload.get(key), dict) else "Chạy webnovel.py init vào cùng thư mục để bổ sung tăng dần schema.",
                    )
                )
    return checks


def _sqlite_table_count(path: Path, table: str) -> tuple[bool, int, str]:
    if not path.is_file():
        return False, 0, "missing"
    try:
        with sqlite3.connect(str(path)) as conn:
            row = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
                (table,),
            ).fetchone()
            if not row:
                return False, 0, "table_missing"
            count_row = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()
            return True, int(count_row[0] or 0) if count_row else 0, ""
    except sqlite3.Error as exc:
        return False, 0, str(exc)


def _sqlite_checks(project_root: Path) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    cfg = DataModulesConfig.from_project_root(project_root)
    for db_path, table, check_id, impact in (
        (cfg.index_db, "chapters", "sqlite.index_db.chapters", "Truy vấn, đồ thị quan hệ và thống kê chương trên dashboard sẽ bị hạ cấp."),
        (cfg.vector_db, "vectors", "sqlite.vector_db.vectors", "Truy hồi vector RAG không khả dụng, sẽ hạ cấp về từ khóa hoặc rỗng."),
    ):
        exists = db_path.is_file()
        table_ok, count, error = _sqlite_table_count(db_path, table)
        if not exists:
            checks.append(
                _check(
                    check_id,
                    status=CHECK_WARNING,
                    severity="warning",
                    message=f"{db_path.name} missing",
                    path=str(db_path),
                    expected=f"sqlite db with {table} table",
                    actual="missing",
                    impact=impact,
                    repair="Chạy lệnh index/rag tương ứng để tạo cơ sở dữ liệu; nếu vừa init xong có thể tạm bỏ qua.",
                )
            )
            continue
        checks.append(
            _check(
                check_id,
                status=CHECK_OK if table_ok else CHECK_WARNING,
                severity="info" if table_ok else "warning",
                message=f"{db_path.name}.{table}",
                path=str(db_path),
                expected=f"{table} table readable",
                actual=f"rows={count}" if table_ok else error,
                impact="" if table_ok else impact,
                repair="" if table_ok else "Chạy lại lệnh dựng index/RAG; nếu sqlite bị hỏng, hãy khôi phục từ bản sao lưu.",
            )
        )
    return checks


def _rag_checks(project_root: Path) -> list[dict[str, Any]]:
    cfg = DataModulesConfig.from_project_root(project_root)
    checks: list[dict[str, Any]] = []
    for key, present, base_url, model in (
        ("embed", bool(str(cfg.embed_api_key or "").strip()), cfg.embed_base_url, cfg.embed_model),
        ("rerank", bool(str(cfg.rerank_api_key or "").strip()), cfg.rerank_base_url, cfg.rerank_model),
    ):
        checks.append(
            _check(
                f"rag.{key}.api_key",
                status=CHECK_OK if present else CHECK_WARNING,
                severity="info" if present else "warning",
                message=f"{key} api key configured",
                expected="api key present in env or .env",
                actual=f"present; model={model}; base_url={base_url}" if present else f"missing; model={model}; base_url={base_url}",
                impact="" if present else "Các lệnh gọi liên quan tới RAG sẽ không khả dụng hoặc bị hạ cấp.",
                repair="" if present else "Sao chép .env.example thành .env và điền API key tương ứng; không commit key thật lên kho lưu trữ.",
            )
        )
    return checks


def _projection_log_checks(project_root: Path, snapshot: ProjectPhaseSnapshot) -> list[dict[str, Any]]:
    log_path = projection_log_path(project_root)
    latest_commit = snapshot.latest_commit
    if latest_commit is None:
        return [
            _check(
                "projection_log.present",
                status=CHECK_SKIPPED,
                severity="info",
                message="no commit yet; projection log not required",
                path=str(log_path),
                expected="projection log after first commit",
                actual="no commit",
            )
        ]
    if not log_path.is_file():
        return [
            _check(
                "projection_log.present",
                status=CHECK_WARNING,
                severity="warning",
                message="projection log missing for project with commits",
                path=str(log_path),
                expected="projection_log.jsonl exists after projection run",
                actual="missing",
                impact="Không thể định vị lịch sử projection run từ nhật ký thực thi độc lập; vẫn đọc tương thích projection_status trong commit.",
                repair="Các lượt chapter-commit sau sẽ tự động ghi song song projection_log; dự án cũ có thể tạm bỏ qua.",
            )
        ]
    latest = latest_projection_run(project_root, chapter=latest_commit.chapter)
    if not latest:
        return [
            _check(
                "projection_log.latest_run",
                status=CHECK_WARNING,
                severity="warning",
                message="projection log has no run for latest commit",
                path=str(log_path),
                expected=f"run for chapter {latest_commit.chapter}",
                actual="missing",
                impact="Không xem được lịch sử chạy projection của commit mới nhất.",
                repair="Lệnh projection retry/replay sau đó sẽ bổ sung; hiện vẫn tương thích với projection_status trong commit.",
            )
        ]
    failed = projection_run_failed(latest)
    pending = projection_run_pending(latest)
    status_ok = not failed and not pending
    return [
        _check(
            "projection_log.latest_run",
            status=CHECK_OK if status_ok else CHECK_ERROR,
            severity="info" if status_ok else "blocker",
            message="latest projection log run",
            path=str(log_path),
            expected="latest run status done/skipped",
            actual=f"chapter={latest.get('chapter')} status={latest.get('status')}",
            impact="Bước chiếu read-model bị lỗi hoặc chưa hoàn tất, cần chạy bù." if not status_ok else "",
            repair="Xem trường writers trong projection_log.jsonl, sửa lỗi rồi chạy bù projection retry/replay." if not status_ok else "",
        )
    ]


def _python_checks() -> list[dict[str, Any]]:
    checks = [
        _check(
            "python.version",
            status=CHECK_OK if sys.version_info >= (3, 10) else CHECK_ERROR,
            severity="info" if sys.version_info >= (3, 10) else "blocker",
            message="python version",
            expected=">= 3.10",
            actual=platform.python_version(),
            impact="" if sys.version_info >= (3, 10) else "Runtime phụ thuộc cú pháp và hành vi thư viện của Python 3.10+.",
            repair="" if sys.version_info >= (3, 10) else "Chuyển sang dùng Python 3.10 trở lên.",
        )
    ]
    for module_name in ("aiohttp", "filelock", "pydantic"):
        found = importlib.util.find_spec(module_name) is not None
        checks.append(
            _check(
                f"python.import.{module_name}",
                status=CHECK_OK if found else CHECK_ERROR,
                severity="info" if found else "blocker",
                message=f"import {module_name}",
                expected="module importable",
                actual="present" if found else "missing",
                impact="" if found else "Các module dữ liệu cốt lõi có thể không chạy được.",
                repair="" if found else "Chạy python -m pip install -r scripts/requirements.txt.",
            )
        )
    for module_name in ("fastapi", "uvicorn", "watchdog"):
        found = importlib.util.find_spec(module_name) is not None
        checks.append(
            _check(
                f"python.import.dashboard.{module_name}",
                status=CHECK_OK if found else CHECK_WARNING,
                severity="info" if found else "warning",
                message=f"import {module_name}",
                expected="module importable for dashboard",
                actual="present" if found else "missing",
                impact="" if found else "Server Dashboard có thể không khởi động được.",
                repair="" if found else "Chạy python -m pip install -r dashboard/requirements.txt.",
            )
        )
    return checks


def _dashboard_checks(plugin_root: Path | None = None) -> list[dict[str, Any]]:
    if plugin_root is None:
        plugin_root = Path(__file__).resolve().parents[2]
    dashboard_root = plugin_root / "dashboard"
    dist = dashboard_root / "frontend" / "dist"
    package_json = dashboard_root / "frontend" / "package.json"
    requirements = dashboard_root / "requirements.txt"
    checks: list[dict[str, Any]] = []
    for check_id, path, expected in (
        ("dashboard.root", dashboard_root, "directory exists"),
        ("dashboard.frontend.dist", dist, "built frontend dist exists"),
        ("dashboard.frontend.package_json", package_json, "package.json exists"),
        ("dashboard.requirements", requirements, "requirements.txt exists"),
    ):
        exists = path.is_dir() if expected.startswith("directory") or path == dist else path.is_file()
        checks.append(
            _check(
                check_id,
                status=CHECK_OK if exists else CHECK_WARNING,
                severity="info" if exists else "warning",
                message=check_id,
                path=str(path),
                expected=expected,
                actual="exists" if exists else "missing",
                impact="" if exists else "Có thể không mở được Dashboard hoặc gói phát hành bị thiếu build frontend.",
                repair="" if exists else "Cài đặt và build frontend theo tài liệu dashboard, hoặc kiểm tra gói phát hành có sót thư mục dist hay không.",
            )
        )
    return checks


def build_doctor_report(
    project_root: str | Path | None,
    *,
    chapter: int | None = None,
    deep: bool = False,
    preflight_report: dict[str, Any] | None = None,
) -> dict[str, Any]:
    snapshot = resolve_project_phase(project_root, chapter=chapter)
    checks: list[dict[str, Any]] = []
    checks.extend(_preflight_checks(preflight_report))

    if snapshot.phase == PHASE_NO_PROJECT or not snapshot.project_root:
        checks.append(
            _check(
                "project.root",
                status=CHECK_ERROR,
                severity="blocker",
                message="project root not resolved",
                path=str(project_root or ""),
                expected=".webnovel/state.json",
                actual="missing",
                impact="Không thể xác định trạng thái dự án và không thể chạy an toàn quy trình viết truyện.",
                repair="Chạy /webnovel-init trước, hoặc chạy webnovel.py use <project_root> để gắn dự án có sẵn.",
            )
        )
    else:
        root = Path(snapshot.project_root)
        checks.extend(_file_checks(root, snapshot))
        checks.extend(_json_checks(root))
        try:
            runtime_health = build_story_runtime_health(root, chapter=chapter)
        except Exception as exc:
            runtime_health = {"error": str(exc)}
            checks.append(
                _check(
                    "story_runtime.health",
                    status=CHECK_WARNING,
                    severity="warning",
                    message="story runtime health failed",
                    actual=str(exc),
                    impact="Không lấy được tóm tắt sức khỏe mạch chính Story System.",
                    repair="Kiểm tra các contract trong .story-system và commit JSON xem có đọc được không.",
                )
            )
        else:
            checks.append(
                _check(
                    "story_runtime.health",
                    status=CHECK_OK if runtime_health.get("mainline_ready") else CHECK_WARNING,
                    severity="info" if runtime_health.get("mainline_ready") else "warning",
                    message="story runtime health",
                    expected="mainline_ready true when writing stage",
                    actual=json.dumps(runtime_health, ensure_ascii=False),
                    impact="" if runtime_health.get("mainline_ready") else "Chương hiện tại có thể sẽ phải dùng fallback source.",
                    repair="" if runtime_health.get("mainline_ready") else "Bổ sung contract Story System và accepted commit trước khi viết.",
                )
            )
        checks.extend(_sqlite_checks(root))
        checks.extend(_projection_log_checks(root, snapshot))
        checks.extend(_rag_checks(root))

    checks.extend(_python_checks())
    if deep:
        checks.extend(_dashboard_checks())

    blocking = [item for item in checks if item["severity"] == "blocker" and item["status"] == CHECK_ERROR]
    warnings = [item for item in checks if item["status"] == CHECK_WARNING]
    recommended_actions = [item["repair"] for item in checks if item.get("repair")]
    return {
        "schema_version": SCHEMA_VERSION,
        "ok": not blocking,
        "project_root": snapshot.project_root,
        "mode": "deep" if deep else "standard",
        "phase": snapshot.phase,
        "expected_profile": _expected_profile(snapshot),
        "blocking_count": len(blocking),
        "warning_count": len(warnings),
        "checks": checks,
        "recommended_actions": list(dict.fromkeys(recommended_actions)),
    }


def format_doctor_report(report: dict[str, Any], output_format: str = "text") -> str:
    if output_format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2)
    status = "OK" if report.get("ok") else "ERROR"
    lines = [
        f"{status} webnovel-doctor",
        f"project_root: {report.get('project_root') or '(chưa phân giải)'}",
        f"phase: {report.get('phase')}",
        f"blocking: {report.get('blocking_count')} warnings: {report.get('warning_count')}",
    ]
    for item in report.get("checks") or []:
        if item.get("status") == CHECK_OK:
            continue
        lines.append(f"{str(item.get('status')).upper()} {item.get('id')}: {item.get('message')}")
        if item.get("path"):
            lines.append(f"  path: {item.get('path')}")
        if item.get("actual"):
            lines.append(f"  actual: {item.get('actual')}")
        if item.get("impact"):
            lines.append(f"  impact: {item.get('impact')}")
        if item.get("repair"):
            lines.append(f"  repair: {item.get('repair')}")
    actions = report.get("recommended_actions") or []
    if actions:
        lines.append("recommended_actions:")
        lines.extend(f"- {action}" for action in actions[:8])
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run read-only webnovel project doctor")
    parser.add_argument("--project-root", default="", help="Thư mục gốc dự án truyện")
    parser.add_argument("--chapter", type=int, default=None, help="Số chương mục tiêu")
    parser.add_argument("--deep", action="store_true", help="Bao gồm các kiểm tra sâu như dashboard")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    report = build_doctor_report(args.project_root or None, chapter=args.chapter, deep=args.deep)
    print(format_doctor_report(report, args.format))
    raise SystemExit(0 if report.get("ok") else 1)


if __name__ == "__main__":
    main()
