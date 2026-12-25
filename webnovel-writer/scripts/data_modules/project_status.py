#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .project_phase import (
    PHASE_CHAPTER_CONTRACT_READY,
    PHASE_CHAPTER_COMMITTED,
    PHASE_DRAFT_IN_PROGRESS,
    PHASE_INIT_READY,
    PHASE_INIT_SCAFFOLDED,
    PHASE_NO_PROJECT,
    PHASE_PLAN_IN_PROGRESS,
    PHASE_PROJECTION_FAILED,
    PHASE_READY_TO_COMMIT,
    ProjectPhaseSnapshot,
    resolve_project_phase,
)


SCHEMA_VERSION = "webnovel-project-status/v1"


def _project_title(project_root: Path) -> str:
    state_path = project_root / ".webnovel" / "state.json"
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except Exception:
        return ""
    if not isinstance(state, dict):
        return ""
    project_info = state.get("project_info") if isinstance(state.get("project_info"), dict) else {}
    project = state.get("project") if isinstance(state.get("project"), dict) else {}
    return str(project_info.get("title") or project.get("title") or "").strip()


def next_action_for_phase(snapshot: ProjectPhaseSnapshot) -> str:
    phase = snapshot.phase
    target = snapshot.target_chapter
    if phase == PHASE_NO_PROJECT:
        return "Chạy /webnovel-init để tạo dự án mới, hoặc webnovel.py use <thư mục truyện> để chọn dự án có sẵn"
    if phase == PHASE_INIT_SCAFFOLDED:
        return "Chạy webnovel.py doctor --format text rồi bổ sung các tệp khởi tạo còn thiếu"
    if phase == PHASE_INIT_READY:
        return "Chạy /webnovel-plan để lập dàn ý, hoặc làm mới hợp đồng Story System"
    if phase == PHASE_PLAN_IN_PROGRESS:
        return f"Hoàn thành dàn ý và tạo hợp đồng cho chương {target}"
    if phase == PHASE_CHAPTER_CONTRACT_READY:
        return f"Chạy /webnovel-write {target}"
    if phase == PHASE_DRAFT_IN_PROGRESS:
        return f"Hoàn tất thẩm định và trích xuất dữ kiện cho chương {target}"
    if phase == PHASE_READY_TO_COMMIT:
        return f"Chạy webnovel.py chapter-commit --chapter {target}"
    if phase == PHASE_CHAPTER_COMMITTED:
        return f"Viết tiếp chương {snapshot.latest_accepted_chapter + 1}"
    if phase == PHASE_PROJECTION_FAILED:
        return "Kiểm tra projection_log / projection_status rồi chạy bù projection bị lỗi hoặc còn chờ"
    return "Chạy webnovel.py doctor --format text"


def build_project_status(project_root: str | Path | None, chapter: int | None = None) -> dict[str, Any]:
    snapshot = resolve_project_phase(project_root, chapter=chapter)
    root = Path(snapshot.project_root) if snapshot.project_root else None
    return {
        "schema_version": SCHEMA_VERSION,
        "project_root": snapshot.project_root,
        "project": _project_title(root) if root else "",
        "latest_accepted_chapter": snapshot.latest_accepted_chapter,
        "target_chapter": snapshot.target_chapter,
        "phase": snapshot.phase,
        "blocking": list(snapshot.blocking),
        "warnings": list(snapshot.warnings),
        "next_action": next_action_for_phase(snapshot),
        "evidence": snapshot.to_dict(),
    }


def format_project_status(report: dict[str, Any], output_format: str = "summary") -> str:
    if output_format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2)

    project = report.get("project") or "(chưa đặt tên dự án)"
    root = report.get("project_root") or "(chưa phân giải)"
    lines = [
        f"project: {project}",
        f"root: {root}",
        f"phase: {report.get('phase')}",
        f"latest_accepted_chapter: {report.get('latest_accepted_chapter')}",
        f"target_chapter: {report.get('target_chapter')}",
        f"next_action: {report.get('next_action')}",
    ]
    blocking = report.get("blocking") or []
    warnings = report.get("warnings") or []
    if blocking:
        lines.append("blocking:")
        lines.extend(f"- {item}" for item in blocking)
    if warnings:
        lines.append("warnings:")
        lines.extend(f"- {item}" for item in warnings)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build short machine-readable webnovel project status")
    parser.add_argument("--project-root", default="", help="Thư mục gốc dự án truyện")
    parser.add_argument("--chapter", type=int, default=None, help="Số chương mục tiêu")
    parser.add_argument("--format", choices=["summary", "json"], default="summary")
    args = parser.parse_args()

    report = build_project_status(args.project_root or None, chapter=args.chapter)
    print(format_project_status(report, args.format))
    raise SystemExit(0)


if __name__ == "__main__":
    main()
