#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

from data_modules.review_author_view import build_review_author_view, render_review_author_view


def _payload(issues, *, summary=""):
    return {
        "chapter": 1,
        "review_result": {
            "issues": issues,
            "issues_count": len(issues),
            "blocking_count": sum(1 for issue in issues if issue.get("blocking")),
            "has_blocking": any(issue.get("blocking") for issue in issues),
            "summary": summary,
        },
        "metrics": {},
    }


def test_review_author_view_marks_blocking_as_must_fix():
    view = build_review_author_view(
        _payload(
            [
                {
                    "severity": "critical",
                    "category": "timeline",
                    "location":"đoạn 2",
                    "description":"dòng thời gian nhảy ngược",
                    "fix_hint":"thêm một câu chuyển tiếp từ đêm khuya sang sáng sớm",
                    "blocking": True,
                },
                {
                    "severity": "medium",
                    "description":"nhịp hơi chậm",
                    "fix_hint":"nén phần giải thích",
                },
            ]
        )
    )

    assert view.status == "must_fix"
    assert view.verdict == "⛔ Cần sửa trước"
    assert len(view.actions) == 1
    assert "dòng thời gian nhảy ngược" in view.actions[0]
    assert "thêm một câu" in view.actions[0]


def test_review_author_view_limits_actions_to_three_and_prioritizes_severity():
    issues = [
        {"severity":"low","description":"ưu tiên thấp"},
        {"severity":"medium","description":"ưu tiên trung bình"},
        {"severity":"high","description":"ưu tiên cao"},
        {"severity":"critical","description":"nghiêm trọng nhưng không chặn","blocking": False},
    ]

    view = build_review_author_view(_payload(issues))

    assert view.status == "suggest_fix"
    assert view.verdict == "⚠️ Nên sửa"
    assert len(view.actions) == 3
    assert "nghiêm trọng nhưng không chặn" in view.actions[0]
    assert "ưu tiên cao" in view.actions[1]
    assert "ưu tiên trung bình" in view.actions[2]


def test_review_author_view_allows_clean_chapter_to_continue():
    view = build_review_author_view(_payload([], summary="tổng thể có thể tiếp tục"))

    assert view.status == "can_continue"
    assert view.verdict == "✅ Có thể viết tiếp"
    assert view.actions == ("tổng thể có thể tiếp tục",)


def test_review_author_view_render_has_author_section():
    rendered = render_review_author_view(
        _payload(
            [
                {
                    "severity": "high",
                    "location":"đoạn 5",
                    "description":"động cơ nhân vật chưa rõ",
                    "fix_hint":"thêm một câu cân nhắc nội tâm",
                }
            ]
        )
    )

    assert rendered.startswith("## Góc nhìn tác giả")
    assert "Kết luận chương này: ⚠️ Nên sửa" in rendered
    assert "động cơ nhân vật chưa rõ" in rendered
