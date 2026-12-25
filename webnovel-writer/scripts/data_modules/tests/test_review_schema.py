#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử schema thẩm định"""
import json

import pytest
from data_modules.review_schema import (
    ReviewIssue,
    ReviewResult,
    append_ai_flavor_anti_patterns,
    parse_review_output,
)


def test_review_issue_blocking_defaults():
    """severity critical mặc định blocking=True"""
    issue = ReviewIssue(
        severity="critical",
        category="continuity",
        location="đoạn 3",
        description="nhân vật chính dùng năng lực đã mất",
    )
    assert issue.blocking is True


def test_review_issue_non_critical_not_blocking():
    """Không phải critical thì mặc định blocking=False"""
    issue = ReviewIssue(
        severity="high",
        category="setting",
        location="đoạn 7",
        description="dòng thời gian mâu thuẫn",
    )
    assert issue.blocking is False


def test_review_result_counts():
    """blocking_count được tính tự động"""
    result = ReviewResult(
        chapter=10,
        issues=[
            ReviewIssue(severity="critical", category="continuity", location="p1", description="d1"),
            ReviewIssue(severity="high", category="setting", location="p2", description="d2"),
            ReviewIssue(severity="high", category="timeline", location="p3", description="d3", blocking=True),
        ],
        summary="Thử nghiệm",
    )
    assert result.blocking_count == 2
    assert result.issues_count == 3
    assert result.has_blocking is True


def test_review_result_no_issues():
    result = ReviewResult(chapter=10, issues=[], summary="không có vấn đề")
    assert result.blocking_count == 0
    assert result.has_blocking is False


def test_review_result_to_dict_roundtrip():
    result = ReviewResult(
        chapter=10,
        issues=[
            ReviewIssue(severity="medium", category="ai_flavor", location="p5", description="AInặng mùi AI",
                        evidence="'ổn định tâm thần'xuất hiện 3 lần", fix_hint="thay bằng miêu tả động tác cụ thể"),
        ],
        summary="1vấn đề giọng AI",
    )
    d = result.to_dict()
    assert d["chapter"] == 10
    assert d["blocking_count"] == 0
    assert len(d["issues"]) == 1
    assert d["issues"][0]["category"] == "ai_flavor"
    assert d["issues"][0]["fix_hint"] == "thay bằng miêu tả động tác cụ thể"


def test_parse_review_output_from_dict():
    raw = {
        "issues": [
            {"severity": "critical", "category": "continuity", "location": "p1",
             "description":"mâu thuẫn","evidence":"bằng chứng","fix_hint":"sửa"},
        ],
        "summary":"1vấn đề nghiêm trọng",
    }
    result = parse_review_output(chapter=5, raw=raw)
    assert result.chapter == 5
    assert result.blocking_count == 1


def test_parse_review_output_tolerates_missing_fields():
    raw = {
        "issues": [
            {"severity":"low","description":"vấn đề nhỏ"},
        ],
        "summary":"nhẹ",
    }
    result = parse_review_output(chapter=1, raw=raw)
    assert result.issues[0].category == "other"
    assert result.issues[0].location == ""


def test_review_result_to_metrics_dict():
    result = ReviewResult(
        chapter=10,
        issues=[
            ReviewIssue(severity="critical", category="continuity", location="p1", description="d1"),
            ReviewIssue(severity="high", category="ai_flavor", location="p2", description="d2"),
        ],
        summary="Thử nghiệm",
    )
    metrics = result.to_metrics_dict()
    assert metrics["chapter"] == 10
    assert metrics["start_chapter"] == 10
    assert metrics["end_chapter"] == 10
    assert metrics["issues_count"] == 2
    assert metrics["blocking_count"] == 1
    assert "continuity" in metrics["categories"]
    assert "ai_flavor" in metrics["categories"]
    assert metrics["severity_counts"]["critical"] == 1
    assert metrics["severity_counts"]["high"] == 1
    assert metrics["critical_issues"] == ["d1"]
    assert metrics["report_file"] == ""
    assert metrics["overall_score"] < 100
    assert metrics["dimension_scores"]["continuity"] < 100
    assert metrics["dimension_scores"]["ai_flavor"] < 100


def test_ai_flavor_review_issue_added_to_anti_patterns(tmp_path):
    result = ReviewResult(
        chapter=2,
        issues=[
            ReviewIssue(
                severity="medium",
                category="ai_flavor",
                evidence="Người duy nhất biết công thức lãi kép. Người duy nhất biết bí mật của cuốn sổ.",
            ),
            ReviewIssue(severity="low", category="ai_flavor", evidence="mẫu câu rủi ro thấp"),
            ReviewIssue(severity="high", category="logic", evidence="vấn đề logic"),
        ],
    )

    added = append_ai_flavor_anti_patterns(tmp_path, result)

    patterns = json.loads((tmp_path / ".story-system" / "anti_patterns.json").read_text(encoding="utf-8"))
    assert added == 1
    assert any("Người duy nhất biết" in item["text"] for item in patterns)
    assert patterns[0]["source_id"].startswith("ch0002_issue_")


def test_ai_flavor_review_feedback_dedupes_evidence(tmp_path):
    existing = tmp_path / ".story-system" / "anti_patterns.json"
    existing.parent.mkdir(parents=True)
    existing.write_text(
        json.dumps([{"text":"mảnh thứ nhất / mảnh thứ hai / mảnh thứ ba","source_table":"review_extracted"}], ensure_ascii=False),
        encoding="utf-8",
    )
    result = ReviewResult(
        chapter=3,
        issues=[
            ReviewIssue(
                severity="high",
                category="ai_flavor",
                evidence="mảnh thứ nhất / mảnh thứ hai / mảnh thứ ba",
            )
        ],
    )

    added = append_ai_flavor_anti_patterns(tmp_path, result)

    patterns = json.loads(existing.read_text(encoding="utf-8"))
    assert added == 0
    assert len(patterns) == 1
