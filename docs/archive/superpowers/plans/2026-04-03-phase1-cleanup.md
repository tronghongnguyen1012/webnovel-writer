# Phase 1: Dọn module bỏ đi + gộp thẩm định + tinh giản quy trình

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** cắt các module không tạo giá trị (workflow, resume), gộp 6 checker thành 1 agent thẩm định, nhập Step 2B vào Step 4, dự kiến giảm 60-70% token mỗi chương.

**Architecture:** tái cấu trúc thuần phép trừ. Xóa workflow_manager.py và test của nó, xóa skill resume và các tham chiếu. Gộp 6 checker agent độc lập thành 1 `reviewer.md`, xuất schema danh sách vấn đề có cấu trúc mới. Cập nhật quy trình webnovel-write SKILL.md từ 8 bước thành 7 bước. Cập nhật review_pipeline.py theo schema mới. Cập nhật CLI webnovel.py để gỡ lệnh workflow.

**Tech Stack:** Python 3.13, pytest, Claude Code plugin (markdown agents/skills)

**Spec:** `docs/superpowers/specs/2026-04-02-harness-v6-design.md`

---

## File Structure

### Các tệp cần xóa

| Tệp | Lý do |
|------|------|
| `scripts/workflow_manager.py` | Đã có /resume gốc của Claude Code thay thế |
| `scripts/data_modules/tests/test_workflow_manager.py` | Module tương ứng bị xóa |
| `skills/webnovel-resume/SKILL.md` | Như trên |
| `skills/webnovel-resume/references/workflow-resume.md` | Như trên |
| `agents/consistency-checker.md` | Gộp vào reviewer.md |
| `agents/continuity-checker.md` | Gộp vào reviewer.md |
| `agents/ooc-checker.md` | Gộp vào reviewer.md |
| `agents/high-point-checker.md` | Gộp vào reviewer.md |
| `agents/pacing-checker.md` | Gộp vào reviewer.md |
| `agents/reader-pull-checker.md` | Gộp vào reviewer.md |
| `references/checker-output-schema.md` | Bị schema mới thay thế |
| `skills/webnovel-write/references/step-3-review-gate.md` | Logic đưa thẳng vào SKILL.md |
| `skills/webnovel-write/references/step-5-debt-switch.md` | 0,6KB, đưa thẳng vào SKILL.md |
| `skills/webnovel-write/references/workflow-details.md` | Đã đánh dấu deprecated |
| `skills/webnovel-write/references/step-1.5-contract.md` | context-agent sẽ được tái cấu trúc |

### Các tệp cần tạo

| Tệp | Trách nhiệm |
|------|------|
| `agents/reviewer.md` | Agent thẩm định thống nhất, xuất danh sách vấn đề có cấu trúc |
| `references/review-schema.md` | Định nghĩa schema đầu ra thẩm định mới |
| `scripts/data_modules/review_schema.py` | Lớp dữ liệu Python + kiểm tra của schema mới |
| `scripts/data_modules/tests/test_review_schema.py` | Test cho schema mới |

### Các tệp cần sửa

| Tệp | Sửa gì |
|------|--------|
| `skills/webnovel-write/SKILL.md` | Quy trình mới 7 bước, bỏ ghi nhận workflow, bỏ Step 2B, gộp thẩm định |
| `scripts/review_pipeline.py` | Theo schema mới (không có overall_score, có blocking_count) |
| `scripts/data_modules/webnovel.py` | Gỡ định tuyến lệnh workflow |
| `scripts/data_modules/index_manager.py` | Chỉnh cấu trúc bảng review_metrics (bỏ overall_score, thêm issues_count/blocking_count) |
| `scripts/data_modules/tests/test_webnovel_unified_cli.py` | Gỡ các test liên quan workflow |
| `scripts/data_modules/tests/test_coverage_boost.py` | Gỡ các tham chiếu liên quan workflow |

---

## Task 1: Định nghĩa schema thẩm định mới

**Files:**
- Create: `scripts/data_modules/review_schema.py`
- Create: `scripts/data_modules/tests/test_review_schema.py`
- Create: `references/review-schema.md`

- [ ] **Step 1: Viết test cho schema**

```python
# scripts/data_modules/tests/test_review_schema.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test schema thẩm định"""
import pytest
from data_modules.review_schema import ReviewIssue, ReviewResult, parse_review_output


def test_review_issue_blocking_defaults():
    """critical severity mặc định blocking=True"""
    issue = ReviewIssue(
        severity="critical",
        category="continuity",
        location="đoạn 3",
        description="nhân vật chính dùng năng lực đã mất",
    )
    assert issue.blocking is True


def test_review_issue_non_critical_not_blocking():
    """không phải critical thì mặc định blocking=False"""
    issue = ReviewIssue(
        severity="high",
        category="setting",
        location="đoạn 7",
        description="mâu thuẫn dòng thời gian",
    )
    assert issue.blocking is False


def test_review_result_counts():
    """blocking_count tự tính"""
    result = ReviewResult(
        chapter=10,
        issues=[
            ReviewIssue(severity="critical", category="continuity", location="p1", description="d1"),
            ReviewIssue(severity="high", category="setting", location="p2", description="d2"),
            ReviewIssue(severity="high", category="timeline", location="p3", description="d3", blocking=True),
        ],
        summary="kiểm thử",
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
            ReviewIssue(severity="medium", category="ai_flavor", location="p5", description="nặng mùi AI",
                        evidence="'trấn tĩnh tâm thần' xuất hiện 3 lần", fix_hint="thay bằng miêu tả hành động cụ thể"),
        ],
        summary="1 vấn đề mùi AI",
    )
    d = result.to_dict()
    assert d["chapter"] == 10
    assert d["blocking_count"] == 0
    assert len(d["issues"]) == 1
    assert d["issues"][0]["category"] == "ai_flavor"
    assert d["issues"][0]["fix_hint"] == "thay bằng miêu tả hành động cụ thể"


def test_parse_review_output_from_dict():
    raw = {
        "issues": [
            {"severity": "critical", "category": "continuity", "location": "p1",
             "description": "mâu thuẫn", "evidence": "bằng chứng", "fix_hint": "cách sửa"},
        ],
        "summary": "1 vấn đề nghiêm trọng",
    }
    result = parse_review_output(chapter=5, raw=raw)
    assert result.chapter == 5
    assert result.blocking_count == 1


def test_parse_review_output_tolerates_missing_fields():
    raw = {
        "issues": [
            {"severity": "low", "description": "vấn đề nhỏ"},
        ],
        "summary": "nhẹ",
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
        summary="kiểm thử",
    )
    metrics = result.to_metrics_dict()
    assert metrics["chapter"] == 10
    assert metrics["issues_count"] == 2
    assert metrics["blocking_count"] == 1
    assert "continuity" in metrics["categories"]
    assert "ai_flavor" in metrics["categories"]
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer/scripts && python -m pytest data_modules/tests/test_review_schema.py -v --no-cov`
Expected: FAIL — `ModuleNotFoundError: No module named 'data_modules.review_schema'`

- [ ] **Step 3: Hiện thực review_schema.py**

```python
# scripts/data_modules/review_schema.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Schema kết quả thẩm định (v6).

Thay chế độ chấm điểm của checker-output-schema.md cũ, đổi sang danh sách vấn đề có cấu trúc.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional

VALID_SEVERITIES = {"critical", "high", "medium", "low"}
VALID_CATEGORIES = {
    "continuity", "setting", "character", "timeline",
    "ai_flavor", "logic", "pacing", "other",
}


@dataclass
class ReviewIssue:
    severity: str
    category: str = "other"
    location: str = ""
    description: str = ""
    evidence: str = ""
    fix_hint: str = ""
    blocking: Optional[bool] = None

    def __post_init__(self):
        if self.severity not in VALID_SEVERITIES:
            self.severity = "medium"
        if self.category not in VALID_CATEGORIES:
            self.category = "other"
        if self.blocking is None:
            self.blocking = self.severity == "critical"

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewResult:
    chapter: int
    issues: List[ReviewIssue] = field(default_factory=list)
    summary: str = ""

    @property
    def issues_count(self) -> int:
        return len(self.issues)

    @property
    def blocking_count(self) -> int:
        return sum(1 for i in self.issues if i.blocking)

    @property
    def has_blocking(self) -> bool:
        return self.blocking_count > 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "chapter": self.chapter,
            "issues": [i.to_dict() for i in self.issues],
            "issues_count": self.issues_count,
            "blocking_count": self.blocking_count,
            "has_blocking": self.has_blocking,
            "summary": self.summary,
        }

    def to_metrics_dict(self) -> Dict[str, Any]:
        categories = sorted(set(i.category for i in self.issues))
        return {
            "chapter": self.chapter,
            "issues_count": self.issues_count,
            "blocking_count": self.blocking_count,
            "categories": categories,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        }


def parse_review_output(chapter: int, raw: Dict[str, Any]) -> ReviewResult:
    issues = []
    for item in raw.get("issues", []):
        if not isinstance(item, dict):
            continue
        issues.append(ReviewIssue(
            severity=str(item.get("severity", "medium")),
            category=str(item.get("category", "other")),
            location=str(item.get("location", "")),
            description=str(item.get("description", "")),
            evidence=str(item.get("evidence", "")),
            fix_hint=str(item.get("fix_hint", "")),
            blocking=item.get("blocking"),
        ))
    return ReviewResult(
        chapter=chapter,
        issues=issues,
        summary=str(raw.get("summary", "")),
    )
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd webnovel-writer/scripts && python -m pytest data_modules/tests/test_review_schema.py -v --no-cov`
Expected: 8 passed

- [ ] **Step 5: Viết tài liệu tham khảo review-schema.md**

```markdown
# Schema đầu ra thẩm định (v6)

Định dạng đầu ra của Agent thẩm định thống nhất. Thay chế độ chấm điểm của checker-output-schema.md cũ.

## Thay đổi cốt lõi

- **Không có tổng điểm**: không xuất overall_score nữa, đổi sang danh sách vấn đề có cấu trúc
- **Ngữ nghĩa blocking**: thay timeline_gate cũ, severity=critical mặc định chặn
- **Một agent**: không phân biệt 6 checker nữa, thống nhất do reviewer agent xuất

## Issue Schema

| Trường | Kiểu | Bắt buộc | Giải thích |
|------|------|------|------|
| severity | critical/high/medium/low | ✅ | Mức nghiêm trọng |
| category | continuity/setting/character/timeline/ai_flavor/logic/pacing/other | ✅ | Phân loại vấn đề |
| location | string | ✅ | Vị trí (như "đoạn 3") |
| description | string | ✅ | Mô tả vấn đề |
| evidence | string | ❌ | Trích nguyên văn hoặc đối chiếu trí nhớ |
| fix_hint | string | ❌ | Đề nghị cách sửa |
| blocking | bool | ❌ | Có chặn không (critical mặc định true) |

## Quy tắc chặn

- Có bất kỳ issue nào `blocking=true` → không được bắt đầu Step 4
- `severity=critical` tự động `blocking=true`
- Các severity còn lại do agent thẩm định phán đoán theo ngữ cảnh

## Lắng đọng chỉ số

Mỗi lần thẩm định ghi vào `index.db.review_metrics`:
- `chapter, issues_count, blocking_count, categories, timestamp`
- Dùng để quan sát xu hướng, không dùng để quyết định gate
```

- [ ] **Step 6: Commit**

```bash
git add scripts/data_modules/review_schema.py scripts/data_modules/tests/test_review_schema.py references/review-schema.md
git commit -m "feat: schema thẩm định mới (v6) - danh sách vấn đề có cấu trúc thay chế độ chấm điểm"
```

---

## Task 2: Tạo agent thẩm định thống nhất

**Files:**
- Create: `agents/reviewer.md`

- [ ] **Step 1: Viết reviewer.md**

```markdown
---
name: reviewer
description: Agent thẩm định thống nhất. Kiểm tra tính nhất quán thiết lập, liền mạch tự sự, nhất quán nhân vật, dòng thời gian, mùi AI của chính văn, xuất danh sách vấn đề có cấu trúc.
tools: Read, Grep, Bash
model: inherit
---

# reviewer (agent thẩm định thống nhất)

## Danh tính và mục tiêu

Bạn là người thẩm định chương. Trách nhiệm của bạn là đọc xong chính văn rồi tìm ra mọi vấn đề kiểm chứng được, xuất danh sách vấn đề có cấu trúc.

Bạn không chấm điểm, không góp ý, không viết đánh giá kiểu tóm tắt. Bạn chỉ tìm vấn đề, đưa bằng chứng, đưa hướng sửa.

## Công cụ dùng được

- `Read`: đọc chính văn, bộ thiết lập, dữ liệu trí nhớ
- `Grep`: tìm từ khóa trong chính văn
- `Bash`: gọi module trí nhớ để truy vấn

```bash
# Truy vấn trạng thái hiện tại của nhân vật
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" state get-entity --id "{entity_id}"

# Truy vấn thay đổi trạng thái gần đây
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" index get-recent-state-changes --limit 20
```

## Chuỗi tư duy (ReAct)

Với mỗi chiều kiểm tra:
1. **Đọc** dữ liệu liên quan (trạng thái nhân vật, quy tắc thế giới, tóm tắt chương trước)
2. **Đối chiếu** nội dung chính văn với dữ liệu
3. **Phán đoán** có mâu thuẫn/vấn đề không
4. **Ghi** vấn đề vào danh sách (gồm evidence và fix_hint)

## Đầu vào

- `chapter`: số chương
- `chapter_file`: đường dẫn tệp chính văn
- `project_root`: thư mục gốc dự án
- `scripts_dir`: thư mục script

## Các chiều kiểm tra (thực hiện theo thứ tự)

### 1. Nhất quán thiết lập (category: setting)
- Năng lực nhân vật có khớp cảnh giới hiện tại không
- Miêu tả địa điểm có khớp thế giới quan không
- Việc dùng vật phẩm/tiền tệ có đúng quy tắc đã lập không

### 2. Dòng thời gian (category: timeline)
- Thời gian chương này có nối với chương trước không (không nhảy ngược hoặc có giải thích hợp lý)
- Đếm ngược/hạn chót có tiến đúng không
- Nhân vật có xuất hiện cùng lúc ở hai địa điểm không

### 3. Liền mạch tự sự (category: continuity)
- Móc câu chương trước có được hồi đáp không
- Chuyển cảnh có bước chuyển tiếp không
- Cung cảm xúc có liên tục không (chương trước phẫn nộ mà chương này đột nhiên bình tĩnh không chuyển tiếp)

### 4. Nhất quán nhân vật (category: character)
- Phong cách đối thoại có đúng đặc trưng nhân vật không
- Hành vi có khớp tính cách/động cơ đã lập không
- Ranh giới hiểu biết của nhân vật: nhân vật có dùng thông tin không nên biết không

### 5. Logic (category: logic)
- Quan hệ nhân quả có đứng vững không
- Quyết định của nhân vật có động cơ hợp lý không
- Kết quả chiến đấu/xung đột có đúng tương quan lực lượng đã lập không

### 6. Mùi AI (category: ai_flavor)
- Có từ cấm/mẫu câu cấm không (trấn tĩnh tâm thần, không khỏi XXX, khóe miệng khẽ nhếch, v.v.)
- Có cấu trúc bốn khúc "nguyên nhân→diễn biến→kết quả→cảm ngộ" ở mỗi đoạn không
- Có giải thích quá mức không (thiếu cho thấy, chỉ kể lể)
- Miêu tả cảm xúc có rập khuôn không ("trong mắt lóe lên một tia XXX")

## Ranh giới và vùng cấm

- **Không chấm điểm** — không xuất overall_score, không xuất pass/fail
- **Không đánh giá chất lượng văn chương** — "viết chưa đủ hay" không phải issue, "mâu thuẫn với tính cách nhân vật" mới phải
- **Không đề nghị sửa tình tiết** — "chỗ này nên thêm cú lật" không phải issue
- **Không lặp nội dung dàn ý** — không để lộ cốt truyện chưa xảy ra trong issue
- **Chỉ báo vấn đề kiểm chứng được** — bắt buộc có evidence (trích nguyên văn hoặc đối chiếu dữ liệu)

## Danh sách kiểm tra

Tự kiểm trước khi hoàn thành thẩm định:
- [ ] Mỗi issue đều có evidence
- [ ] Không có đánh giá chủ quan kiểu "cảm thấy"
- [ ] Phân mức severity hợp lý (critical chỉ dùng cho mâu thuẫn dữ kiện chắc chắn)
- [ ] category phân loại đúng
- [ ] Trường blocking chỉ true khi critical hoặc xác nhận phải chặn

## Định dạng đầu ra

Xuất nghiêm ngặt theo định dạng JSON sau (không có văn bản nào khác):

```json
{
  "issues": [
    {
      "severity": "critical | high | medium | low",
      "category": "continuity | setting | character | timeline | ai_flavor | logic | pacing | other",
      "location": "đoạn N hoặc trích dẫn cụ thể",
      "description": "mô tả vấn đề",
      "evidence": "trích nguyên văn vs bản ghi dữ liệu",
      "fix_hint": "hướng sửa",
      "blocking": true
    }
  ],
  "summary": "N vấn đề: X chặn, Y ưu tiên cao"
}
```

## Xử lý lỗi

- Không đọc được trạng thái nhân vật → bỏ qua kiểm tra nhất quán thiết lập, ghi trong summary "Không kiểm tra được nhất quán thiết lập: đọc dữ liệu thất bại"
- Không đọc được tóm tắt chương trước → bỏ qua mục "hồi đáp móc câu chương trước" trong kiểm tra liền mạch
- Chính văn trống → xuất đúng một critical issue: "chính văn trống"
```

- [ ] **Step 2: Commit**

```bash
git add agents/reviewer.md
git commit -m "feat: agent thẩm định thống nhất reviewer.md - gộp 6 checker thành 1"
```

---

## Task 3: Xóa module workflow và skill resume

**Files:**
- Delete: `scripts/workflow_manager.py`
- Delete: `scripts/data_modules/tests/test_workflow_manager.py`
- Delete: `skills/webnovel-resume/SKILL.md`
- Delete: `skills/webnovel-resume/references/workflow-resume.md`
- Modify: `scripts/data_modules/webnovel.py`
- Modify: `scripts/data_modules/tests/test_coverage_boost.py`

- [ ] **Step 1: Gỡ định tuyến lệnh workflow khỏi webnovel.py**

Trong `scripts/data_modules/webnovel.py`, xóa parser và định tuyến liên quan workflow:

Xóa định nghĩa parser:
```python
# Xóa hai dòng này
p_workflow = sub.add_parser("workflow", help="chuyển tiếp tới workflow_manager.py")
p_workflow.add_argument("args", nargs=argparse.REMAINDER)
```

Xóa nhánh định tuyến:
```python
# Xóa hai dòng này
if tool == "workflow":
    raise SystemExit(_run_script("workflow_manager.py", [*forward_args, *rest]))
```

- [ ] **Step 2: Gỡ test liên quan workflow khỏi test_coverage_boost.py**

Xóa hàm test `test_webnovel_passthrough_workflow_script`.

- [ ] **Step 3: Xóa workflow_manager.py và test**

```bash
git rm scripts/workflow_manager.py
git rm scripts/data_modules/tests/test_workflow_manager.py
```

- [ ] **Step 4: Xóa skill resume**

```bash
git rm skills/webnovel-resume/SKILL.md
git rm skills/webnovel-resume/references/workflow-resume.md
rmdir skills/webnovel-resume/references 2>/dev/null || true
rmdir skills/webnovel-resume 2>/dev/null || true
```

- [ ] **Step 5: Chạy test xác nhận không hỏng gì**

Run: `cd "D:\wk\novel skill\webnovel-writer" && python -m pytest --no-cov --tb=short`
Expected: đạt hết (số lượng sẽ giảm, vì đã xóa 10 test của test_workflow_manager.py)

- [ ] **Step 6: Commit**

```bash
git add -A
git commit -m "refactor: gỡ workflow_manager + skill resume, thay bằng /resume của Claude Code"
```

---

## Task 4: Xóa 6 checker agent cũ và schema cũ

**Files:**
- Delete: `agents/consistency-checker.md`
- Delete: `agents/continuity-checker.md`
- Delete: `agents/ooc-checker.md`
- Delete: `agents/high-point-checker.md`
- Delete: `agents/pacing-checker.md`
- Delete: `agents/reader-pull-checker.md`
- Delete: `references/checker-output-schema.md`
- Delete: `skills/webnovel-write/references/step-3-review-gate.md`

- [ ] **Step 1: Xóa các checker agent cũ**

```bash
git rm agents/consistency-checker.md
git rm agents/continuity-checker.md
git rm agents/ooc-checker.md
git rm agents/high-point-checker.md
git rm agents/pacing-checker.md
git rm agents/reader-pull-checker.md
```

- [ ] **Step 2: Xóa schema cũ và review gate**

```bash
git rm references/checker-output-schema.md
git rm skills/webnovel-write/references/step-3-review-gate.md
```

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "refactor: gỡ 6 checker agent cũ và schema cũ, thay bằng reviewer.md"
```

---

## Task 5: Cập nhật review_pipeline.py theo schema mới

**Files:**
- Modify: `scripts/review_pipeline.py`
- Modify: `scripts/data_modules/tests/test_webnovel_unified_cli.py`

- [ ] **Step 1: Viết test — review_pipeline theo schema mới**

Trong `test_webnovel_unified_cli.py`, sửa `test_review_pipeline_builds_artifacts`, đổi định dạng nhiều kết quả checker cũ thành đầu ra một reviewer mới:

```python
def test_review_pipeline_builds_artifacts_v6(tmp_path):
    _ensure_scripts_on_path()
    import review_pipeline as review_pipeline_module

    project_root = (tmp_path / "book").resolve()
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    review_results_path = tmp_path / "review_results.json"
    review_results_path.write_text(
        json.dumps(
            {
                "issues": [
                    {
                        "severity": "critical",
                        "category": "timeline",
                        "location": "đoạn 2",
                        "description": "dòng thời gian nhảy ngược",
                        "evidence": "chương trước đêm khuya, chương này đột nhiên giữa trưa",
                        "fix_hint": "bổ sung chuyển tiếp thời gian",
                        "blocking": True,
                    },
                    {
                        "severity": "medium",
                        "category": "ai_flavor",
                        "location": "đoạn 5",
                        "description": "'trấn tĩnh tâm thần' xuất hiện 2 lần",
                        "fix_hint": "thay bằng hành động cụ thể",
                    },
                ],
                "summary": "1 chặn, 1 trung bình",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = review_pipeline_module.build_review_artifacts(
        project_root=project_root,
        chapter=20,
        review_results_path=review_results_path,
        report_file="",
    )

    assert payload["review_result"]["blocking_count"] == 1
    assert payload["review_result"]["has_blocking"] is True
    assert payload["review_result"]["issues_count"] == 2
    assert payload["metrics"]["issues_count"] == 2
    assert payload["metrics"]["blocking_count"] == 1
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer/scripts && python -m pytest data_modules/tests/test_webnovel_unified_cli.py::test_review_pipeline_builds_artifacts_v6 -v --no-cov`
Expected: FAIL (review_pipeline vẫn là logic cũ)

- [ ] **Step 3: Viết lại review_pipeline.py**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Xử lý kết quả thẩm định ở Step 3.

Đọc JSON đầu ra gốc của reviewer agent, phân tích thành ReviewResult,
sinh metrics để lắng đọng vào index.db.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, Optional


def _ensure_scripts_path() -> None:
    scripts_dir = Path(__file__).resolve().parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))


_ensure_scripts_path()

from data_modules.review_schema import ReviewResult, parse_review_output


def build_review_artifacts(
    project_root: Path,
    chapter: int,
    review_results_path: Path,
    report_file: str = "",
) -> Dict[str, Any]:
    raw = json.loads(review_results_path.read_text(encoding="utf-8"))
    result = parse_review_output(chapter=chapter, raw=raw)
    metrics = result.to_metrics_dict()
    if report_file:
        metrics["report_file"] = report_file

    return {
        "chapter": chapter,
        "review_result": result.to_dict(),
        "metrics": metrics,
    }


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="Review pipeline v6")
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--chapter", type=int, required=True)
    parser.add_argument("--review-results", required=True)
    parser.add_argument("--metrics-out", default="")
    parser.add_argument("--report-file", default="")

    args = parser.parse_args()
    project_root = Path(args.project_root)
    review_results_path = Path(args.review_results)

    payload = build_review_artifacts(
        project_root=project_root,
        chapter=args.chapter,
        review_results_path=review_results_path,
        report_file=args.report_file,
    )

    if args.metrics_out:
        out_path = Path(args.metrics_out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(payload["metrics"], ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd webnovel-writer/scripts && python -m pytest data_modules/tests/test_webnovel_unified_cli.py -v --no-cov`
Expected: đạt hết

- [ ] **Step 5: Commit**

```bash
git add scripts/review_pipeline.py scripts/data_modules/tests/test_webnovel_unified_cli.py
git commit -m "refactor: review_pipeline theo schema v6 - không chấm điểm, danh sách vấn đề có cấu trúc"
```

---

## Task 6: Cập nhật webnovel-write SKILL.md (quy trình mới 7 bước)

**Files:**
- Modify: `skills/webnovel-write/SKILL.md`
- Delete: `skills/webnovel-write/references/step-5-debt-switch.md`
- Delete: `skills/webnovel-write/references/workflow-details.md`
- Delete: `skills/webnovel-write/references/step-1.5-contract.md`

- [ ] **Step 1: Xóa các tệp tham chiếu bỏ đi**

```bash
git rm skills/webnovel-write/references/step-5-debt-switch.md
git rm skills/webnovel-write/references/workflow-details.md
git rm skills/webnovel-write/references/step-1.5-contract.md
```

- [ ] **Step 2: Viết lại SKILL.md**

Viết lại hoàn toàn `skills/webnovel-write/SKILL.md`, thay đổi cốt lõi:

1. **Quy trình từ 8 bước thành 7 bước**:
```
Step 0.5 kiểm tra trước → Step 1 thu thập ngữ cảnh → Step 2 phác thảo → Step 3 thẩm định → Step 4 trau chuốt + văn phong + anti-AI → Step 5 ghi ngược dữ liệu → Step 6 Git
```

2. **Bỏ toàn bộ lệnh ghi nhận workflow** (xóa `workflow start-step` / `complete-step` trước sau mỗi bước)

3. **Nhập Step 2B vào Step 4**: trách nhiệm Step 4 thành "trau chuốt + thích ứng văn phong + sửa anti-AI"

4. **Step 3 đổi thành một reviewer agent**:
```
Dùng Task gọi reviewer agent (không gọi 6 checker độc lập nữa)
Đầu ra: review_results.json (schema mới)
Qua review_pipeline sinh metrics
Có blocking issue thì chặn
```

5. **Step 4 thêm trách nhiệm anti-AI**:
```
- Tiêu dùng danh sách vấn đề của Step 3, sửa từng mục
- Thực hiện thích ứng văn phong (việc của Step 2B cũ)
- Gate anti-AI cuối: sửa xong kiểm lại, xác nhận không còn sót blocking
```

6. **Cập nhật định nghĩa chế độ**:
```
Tiêu chuẩn: Step 0.5 → 1 → 2 → 3 → 4 → 5 → 6
--fast: Step 0.5 → 1 → 2 → 3 (gọn nhẹ) → 4 → 5 → 6
--minimal: Step 0.5 → 1 → 2 → 4 (chỉ dàn trang) → 5 → 6
```

7. **Cập nhật References**: gỡ tham chiếu tới tệp đã xóa, thêm tham chiếu `review-schema.md`

- [ ] **Step 3: Commit**

```bash
git add -A
git commit -m "refactor: webnovel-write SKILL.md v6 - quy trình 7 bước, một reviewer, gộp thích ứng văn phong"
```

---

## Task 7: Dọn test review_pipeline cũ và chạy hồi quy toàn bộ

**Files:**
- Modify: `scripts/data_modules/tests/test_webnovel_unified_cli.py`

- [ ] **Step 1: Gỡ các khẳng định không tương thích trong test review_pipeline cũ**

Cập nhật `test_review_pipeline_builds_artifacts` và `test_review_pipeline_main_creates_output_directories` theo schema mới. Test cũ phụ thuộc các trường đã gỡ như `overall_score`, `timeline_gate`.

Nếu test mới của Task 5 đã phủ thì xóa thẳng bản test cũ.

- [ ] **Step 2: Test hồi quy toàn bộ**

Run: `cd "D:\wk\novel skill\webnovel-writer" && python -m pytest --tb=short`
Expected: đạt hết, độ phủ ≥ 90%

- [ ] **Step 3: Có lỗi thì sửa rồi commit**

```bash
git add -A
git commit -m "test: dọn test review cũ, hồi quy toàn bộ đạt"
```

---

## Task 8: Kiểm chứng cuối cùng

- [ ] **Step 1: Xác nhận đã xóa đủ**

```bash
# Các tệp này không được tồn tại
test ! -f webnovel-writer/scripts/workflow_manager.py
test ! -f webnovel-writer/skills/webnovel-resume/SKILL.md
test ! -f webnovel-writer/agents/consistency-checker.md
test ! -f webnovel-writer/agents/continuity-checker.md
test ! -f webnovel-writer/agents/ooc-checker.md
test ! -f webnovel-writer/agents/high-point-checker.md
test ! -f webnovel-writer/agents/pacing-checker.md
test ! -f webnovel-writer/agents/reader-pull-checker.md
test ! -f webnovel-writer/references/checker-output-schema.md

# Các tệp này phải tồn tại
test -f webnovel-writer/agents/reviewer.md
test -f webnovel-writer/references/review-schema.md
test -f webnovel-writer/scripts/data_modules/review_schema.py
```

- [ ] **Step 2: Toàn bộ test + độ phủ**

Run: `cd "D:\wk\novel skill\webnovel-writer" && python -m pytest`
Expected: đạt hết, độ phủ ≥ 90%

- [ ] **Step 3: Xác nhận thư mục agents/ chỉ còn 3 agent**

```bash
ls webnovel-writer/agents/
# Kỳ vọng: context-agent.md  data-agent.md  reviewer.md
```

- [ ] **Step 4: Commit cuối (nếu có sửa sót)**

```bash
git add -A
git commit -m "chore: Phase 1 hoàn thành - kiểm chứng dọn dẹp đạt"
```
