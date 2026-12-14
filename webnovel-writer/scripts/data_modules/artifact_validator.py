#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .chapter_commit_schema import (
    DisambiguationResult,
    ExtractionResult,
    FulfillmentResult,
    ReviewResult,
)


SCHEMA_VERSION = "webnovel-artifact-validator/v1"

ERROR_SCHEMA = "schema_error"
ERROR_MISSING = "missing_artifact"
ERROR_BLOCKING_REVIEW = "blocking_review"
ERROR_MISSED_OUTLINE_NODE = "missed_outline_node"
ERROR_PENDING_DISAMBIGUATION = "pending_disambiguation"
ERROR_PROJECTION_FAILURE = "projection_failure"
ERROR_PROJECTION_INCOMPLETE = "projection_incomplete"

REQUIRED_PROJECTION_WRITERS = ("state", "index", "summary", "memory", "vector")
OK_PROJECTION_STATUSES = {"done", "skipped"}

ARTIFACT_SCHEMAS = {
    "review_result": ReviewResult,
    "fulfillment_result": FulfillmentResult,
    "disambiguation_result": DisambiguationResult,
    "extraction_result": ExtractionResult,
}


def _issue(
    issue_type: str,
    *,
    message: str,
    severity: str = "blocker",
    path: str = "",
    field: str = "",
    impact: str = "",
    repair: str = "",
) -> dict[str, str]:
    return {
        "type": issue_type,
        "severity": severity,
        "message": message,
        "path": path,
        "field": field,
        "impact": impact,
        "repair": repair,
    }


def _empty_report(artifact: str, path: str = "") -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact": artifact,
        "path": path,
        "ok": True,
        "errors": [],
        "warnings": [],
        "payload": None,
    }


def _read_json_artifact(path: str | Path) -> tuple[Any, dict[str, Any] | None]:
    artifact_path = Path(path)
    if not artifact_path.is_file():
        return None, _issue(
            ERROR_MISSING,
            message=f"artifact missing: {artifact_path}",
            path=str(artifact_path),
            impact="Artifact trước khi lưu chưa đầy đủ, không thể tạo chapter commit đáng tin cậy.",
            repair="Chạy lại reviewer/data-agent, hoặc bổ sung tệp JSON này theo đúng schema.",
        )
    try:
        return json.loads(artifact_path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError as exc:
        return None, _issue(
            ERROR_SCHEMA,
            message=f"invalid JSON: {exc}",
            path=str(artifact_path),
            impact="Runtime không đọc được artifact.",
            repair="Sửa lỗi định dạng JSON và đảm bảo tệp dùng mã hóa UTF-8.",
        )
    except OSError as exc:
        return None, _issue(
            ERROR_SCHEMA,
            message=f"artifact read failed: {exc}",
            path=str(artifact_path),
            impact="Runtime không đọc được artifact.",
            repair="Kiểm tra quyền đọc tệp và đường dẫn có đúng không.",
        )


def _schema_error_message(exc: Exception) -> str:
    if isinstance(exc, ValidationError):
        return "; ".join(str(error.get("msg") or "") for error in exc.errors()) or str(exc)
    return str(exc)


def _policy_issues(artifact: str, payload: dict[str, Any], path: str) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    if artifact == "review_result":
        blocking_count = int(payload.get("blocking_count") or 0)
        if blocking_count > 0:
            issues.append(
                _issue(
                    ERROR_BLOCKING_REVIEW,
                    message=f"review_result has {blocking_count} blocking issue(s)",
                    path=path,
                    field="blocking_count",
                    impact="Khi còn vấn đề thẩm định mức gây chặn thì chưa thể chuyển sang bước lưu.",
                    repair="Sửa trước các blocking issue theo vị trí chỉ định, hoặc đợi bạn xác nhận quyết định xử lý rồi mới đi tiếp.",
                )
            )
    elif artifact == "fulfillment_result":
        missed = payload.get("missed_nodes") or []
        if missed:
            issues.append(
                _issue(
                    ERROR_MISSED_OUTLINE_NODE,
                    message=f"fulfillment_result missed {len(missed)} planned node(s)",
                    path=path,
                    field="missed_nodes",
                    impact="Nút bắt buộc trong dàn ý chưa được phủ; lưu ngay sẽ đóng băng chương lệch hướng thành dữ kiện chính thức.",
                    repair="Viết bổ sung các nút còn thiếu, hoặc sửa kế hoạch chương sau khi bạn quyết định.",
                )
            )
    elif artifact == "disambiguation_result":
        pending = payload.get("pending") or []
        if pending:
            issues.append(
                _issue(
                    ERROR_PENDING_DISAMBIGUATION,
                    message=f"disambiguation_result has {len(pending)} pending item(s)",
                    path=path,
                    field="pending",
                    impact="Thực thể chưa khử nhập nhằng sẽ làm nhiễm bẩn dữ liệu chiếu của nhân vật, quan hệ và sự kiện.",
                    repair="Xác nhận thủ công các mục pending, hoặc loại bỏ thực thể độ tin cậy thấp khỏi extraction.",
                )
            )
    return issues


def validate_artifact_payload(artifact: str, payload: Any, *, path: str = "") -> dict[str, Any]:
    if artifact not in ARTIFACT_SCHEMAS:
        raise ValueError(f"unknown artifact: {artifact}")

    report = _empty_report(artifact, path)
    schema = ARTIFACT_SCHEMAS[artifact]
    try:
        model = schema.model_validate(payload)
    except Exception as exc:
        report["errors"].append(
            _issue(
                ERROR_SCHEMA,
                message=_schema_error_message(exc),
                path=path,
                impact="Cấu trúc trường của artifact không khớp với schema chuẩn của chapter commit.",
                repair="Sửa theo yêu cầu trường cấp cao nhất của chapter_commit_schema.py, không bọc thêm lớp ngoài fulfillment/disambiguation/extraction.",
            )
        )
        report["ok"] = False
        return report

    normalized = model.model_dump()
    report["payload"] = normalized
    report["errors"].extend(_policy_issues(artifact, normalized, path))
    report["ok"] = not any(item.get("severity") == "blocker" for item in report["errors"])
    return report


def validate_artifact_file(artifact: str, path: str | Path) -> dict[str, Any]:
    report = _empty_report(artifact, str(path))
    payload, error = _read_json_artifact(path)
    if error:
        report["errors"].append(error)
        report["ok"] = False
        return report
    return validate_artifact_payload(artifact, payload, path=str(path))


def validate_review_result(path: str | Path) -> dict[str, Any]:
    return validate_artifact_file("review_result", path)


def validate_fulfillment_result(path: str | Path) -> dict[str, Any]:
    return validate_artifact_file("fulfillment_result", path)


def validate_disambiguation_result(path: str | Path) -> dict[str, Any]:
    return validate_artifact_file("disambiguation_result", path)


def validate_extraction_result(path: str | Path) -> dict[str, Any]:
    return validate_artifact_file("extraction_result", path)


def merge_reports(reports: list[dict[str, Any]], *, artifact: str = "chapter_commit_inputs") -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    payloads: dict[str, Any] = {}
    for report in reports:
        errors.extend(report.get("errors") or [])
        warnings.extend(report.get("warnings") or [])
        if report.get("payload") is not None:
            payloads[str(report.get("artifact"))] = report.get("payload")
    return {
        "schema_version": SCHEMA_VERSION,
        "artifact": artifact,
        "ok": not any(item.get("severity") == "blocker" for item in errors),
        "errors": errors,
        "warnings": warnings,
        "payloads": payloads,
        "reports": reports,
    }


def validate_commit_artifact_files(
    *,
    review_result: str | Path,
    fulfillment_result: str | Path,
    disambiguation_result: str | Path,
    extraction_result: str | Path,
) -> dict[str, Any]:
    return merge_reports(
        [
            validate_review_result(review_result),
            validate_fulfillment_result(fulfillment_result),
            validate_disambiguation_result(disambiguation_result),
            validate_extraction_result(extraction_result),
        ]
    )


def validate_chapter_commit(path: str | Path) -> dict[str, Any]:
    commit_path = Path(path)
    report = _empty_report("chapter_commit", str(commit_path))
    payload, error = _read_json_artifact(commit_path)
    if error:
        report["errors"].append(error)
        report["ok"] = False
        return report
    if not isinstance(payload, dict):
        report["errors"].append(
            _issue(
                ERROR_SCHEMA,
                message="chapter_commit must be a JSON object",
                path=str(commit_path),
                impact="Không thể đọc tệp commit như chuỗi dữ kiện chính.",
                repair="Khôi phục commit từ bản sao lưu, hoặc chạy lại chapter-commit.",
            )
        )
        report["ok"] = False
        return report

    nested_reports = []
    for artifact in ARTIFACT_SCHEMAS:
        if artifact not in payload:
            report["errors"].append(
                _issue(
                    ERROR_SCHEMA,
                    message=f"chapter_commit missing {artifact}",
                    path=str(commit_path),
                    field=artifact,
                    impact="Tệp commit thiếu bản chụp artifact đã nộp.",
                    repair="Chạy lại chapter-commit để tạo commit đầy đủ.",
                )
            )
            continue
        nested_reports.append(validate_artifact_payload(artifact, payload.get(artifact), path=str(commit_path)))

    projection_status = payload.get("projection_status") or {}
    if not isinstance(projection_status, dict):
        projection_status = {}
    for writer in REQUIRED_PROJECTION_WRITERS:
        status = str(projection_status.get(writer) or "").strip()
        if not status:
            report["errors"].append(
                _issue(
                    ERROR_PROJECTION_INCOMPLETE,
                    message=f"projection {writer} status missing",
                    path=str(commit_path),
                    field=f"projection_status.{writer}",
                    impact="Bước postcommit bắt buộc xác nhận cả 5 trạng thái projection: state/index/summary/memory/vector.",
                    repair="Chạy lại chapter-commit hoặc chạy bù projections retry/replay.",
                )
            )
        elif status.startswith("failed:"):
            report["errors"].append(
                _issue(
                    ERROR_PROJECTION_FAILURE,
                    message=f"projection {writer} failed: {status}",
                    path=str(commit_path),
                    field=f"projection_status.{writer}",
                    impact="Dữ kiện chương đã được tạo, nhưng read-model projection chưa đầy đủ.",
                    repair="Khắc phục nguyên nhân lỗi rồi chạy bù projection retry/replay.",
                )
            )
        elif status not in OK_PROJECTION_STATUSES:
            report["errors"].append(
                _issue(
                    ERROR_PROJECTION_INCOMPLETE,
                    message=f"projection {writer} status is {status}",
                    path=str(commit_path),
                    field=f"projection_status.{writer}",
                    impact="Bước postcommit chỉ chấp nhận trạng thái projection là done hoặc skipped.",
                    repair="Đợi projection hoàn tất hoặc chạy bù projections retry/replay.",
                )
            )

    merged = merge_reports(nested_reports, artifact="chapter_commit_nested")
    report["errors"].extend(merged["errors"])
    report["warnings"].extend(merged["warnings"])
    report["payload"] = payload
    report["ok"] = not any(item.get("severity") == "blocker" for item in report["errors"])
    return report
