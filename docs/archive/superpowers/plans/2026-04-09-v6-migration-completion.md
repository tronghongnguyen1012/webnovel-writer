# v6 Migration Completion Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** hoàn tất phần còn lại của việc chuyển sang v6 — dọn mã legacy, triển khai mô hình trạng thái chương, sửa chỗ spec không khớp hiện thực, qua kiểm chứng tiêu chuẩn kết thúc.

**Architecture:** ba tuyến công việc song song: (A) xóa và dọn mã legacy, (B) thêm mô hình trạng thái chương, (C) sửa spec/tài liệu tham khảo. A và C không phụ thuộc nhau nên chạy song song được, B là tính năng mới cần phát triển và kiểm thử riêng.

**Tech Stack:** Python 3.13, pytest, SQLite (state.json + index.db), Claude Code plugin (markdown skills/agents)

**Spec:** `docs/superpowers/specs/2026-04-02-harness-v6-design.md` (v6)

**Điều kiện đi trước:** phần "tạo module mới" của Phase 1 đã xong (reviewer.md, review_schema.py, review_pipeline.py đều đã có và qua test). Phase 3 (memory_contract) và Phase 4 (chế độ research của context-agent) đã hoàn thành.

---

## Tóm tắt chênh lệch hiện tại

| Nhóm | Mục còn sót | Tệp |
|------|--------|------|
| Hàm checker cũ | `_normalize_checker_issue`, `_build_timeline_gate`, `_aggregate_checker_results`, `ReviewAggregateResult` | `index_manager.py:208-232, 678-808` |
| CLI checker cũ | `aggregate-review-results`, `materialize-review-metrics` | `index_manager.py:963-969, 1318-1327` |
| Script checker cũ | Cả tệp 570 dòng | `golden_three_checker.py` |
| Test checker cũ | `test_aggregate_checker_results_cli` (L1428-1551), `test_aggregate_checker_results_blocks_...` (L1553-1596) | `test_data_modules.py` |
| Test checker cũ | `test_index_aggregate_review_results_forwards_...` (L173) | `test_webnovel_unified_cli.py:173-218` |
| Tham chiếu checker cũ | `continuity-checker` trong danh sách checker đã biết | `test_prompt_integrity.py:247` |
| Workflow còn sót | Tham chiếu trong chú thích + danh sách trắng của test | `webnovel.py:94`, `test_prompt_integrity.py:221` |
| Step 2B còn sót | Giải thích ranh giới trách nhiệm | `polish-guide.md:13-17` |
| Tham chiếu legacy | Bảng ánh xạ `continuity-checker` | `reading-power-taxonomy.md:343-348` |
| Tiêu dùng legacy | `overall_score` dùng để cảnh báo điểm thấp | `context_manager.py:310-318` |
| Tính năng thiếu | Mô hình trạng thái chương | Chưa có (cần thêm vào `state_manager.py`) |
| spec không khớp | "giao diện v0 chưa hiện thực" nhưng thực tế đã có | spec 4.5 |

---

## File Structure

### Các tệp cần xóa

| Tệp | Lý do |
|------|------|
| `scripts/golden_three_checker.py` | Mô thức checker cũ, 570 dòng, đã bị reviewer thay thế |

### Các tệp cần sửa

| Tệp | Sửa gì |
|------|--------|
| `scripts/data_modules/index_manager.py` | Xóa `ReviewAggregateResult`, các hàm checker cũ, lệnh CLI cũ |
| `scripts/data_modules/context_manager.py` | Phán đoán điểm thấp theo `overall_score` đổi thành severity_counts |
| `scripts/data_modules/tests/test_data_modules.py` | Xóa test tổng hợp checker cũ (~170 dòng) |
| `scripts/data_modules/tests/test_webnovel_unified_cli.py` | Xóa test chuyển tiếp aggregate-review-results cũ |
| `scripts/data_modules/tests/test_prompt_integrity.py` | Dọn danh sách trắng checker, danh sách trắng workflow_manager |
| `scripts/data_modules/webnovel.py` | Dọn chú thích workflow_manager |
| `scripts/data_modules/state_manager.py` | Thêm quản lý chapter_status |
| `skills/webnovel-write/references/polish-guide.md` | Xóa đoạn ranh giới Step 2B |
| `references/reading-power-taxonomy.md` | Cập nhật bảng ánh xạ checker |
| `docs/superpowers/specs/2026-04-02-harness-v6-design.md` | Sửa chỗ spec không khớp hiện thực |

### Các tệp cần tạo

| Tệp | Trách nhiệm |
|------|------|
| `scripts/data_modules/tests/test_chapter_status.py` | Test mô hình trạng thái chương |

---

## Task 1: Xóa hàm tổng hợp checker cũ và CLI

**Files:**
- Modify: `scripts/data_modules/index_manager.py`
- Modify: `scripts/data_modules/tests/test_data_modules.py`
- Modify: `scripts/data_modules/tests/test_webnovel_unified_cli.py`

- [ ] **Step 1: Xóa dataclass ReviewAggregateResult khỏi index_manager.py**

Xóa dataclass `ReviewAggregateResult` ở L208-232 của `index_manager.py` và phương thức `to_review_metrics` của nó. Giữ dataclass `ReviewMetrics` (CLI `save-review-metrics` vẫn dùng).

```python
# Xóa khối mã sau (khoảng 25 dòng):
@dataclass
class ReviewAggregateResult:
    """Kết quả tổng hợp thẩm định Step 3"""
    chapter: int
    start_chapter: int
    end_chapter: int
    selected_checkers: List[str] = field(default_factory=list)
    checkers: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    issues: List[Dict[str, Any]] = field(default_factory=list)
    overall_score: float = 0.0
    severity_counts: Dict[str, int] = field(default_factory=dict)
    timeline_gate: Dict[str, Any] = field(default_factory=dict)
    # ... và mọi phương thức của nó
```

- [ ] **Step 2: Xóa các hàm checker cũ khỏi index_manager.py**

Xóa 3 hàm sau (L678-808):

```python
# Xóa 3 hàm này:
def _normalize_checker_issue(issue: object) -> dict: ...
def _build_timeline_gate(issues: ...) -> Dict[str, Any]: ...
def _aggregate_checker_results(chapter: int, raw_data: object) -> dict: ...
```

- [ ] **Step 3: Xóa đăng ký lệnh CLI cũ khỏi index_manager.py**

Xóa đăng ký parser của `aggregate-review-results` và `materialize-review-metrics` (L963-969):

```python
# Xóa:
review_aggregate_parser = subparsers.add_parser("aggregate-review-results")
review_aggregate_parser.add_argument("--chapter", ...)
review_aggregate_parser.add_argument("--data", ...)

review_materialize_parser = subparsers.add_parser("materialize-review-metrics")
review_materialize_parser.add_argument("--chapter", ...)
review_materialize_parser.add_argument("--data", ...)
```

Xóa nhánh xử lý CLI tương ứng (L1318-1327):

```python
# Xóa:
elif args.command == "aggregate-review-results":
    ...
elif args.command == "materialize-review-metrics":
    ...
```

- [ ] **Step 4: Xóa test checker cũ**

Xóa các hàm test sau khỏi `test_data_modules.py` (L1428-1596, ~170 dòng):

```python
# Xóa 2 hàm test này:
def test_aggregate_checker_results_cli(temp_project, monkeypatch, capsys): ...
def test_aggregate_checker_results_blocks_overall_pass_for_high_timeline_issue(temp_project, monkeypatch, capsys): ...
```

Xóa test chuyển tiếp aggregate cũ khỏi `test_webnovel_unified_cli.py` (L173-218):

```python
# Xóa:
def test_index_aggregate_review_results_forwards_with_resolved_project_root(monkeypatch, tmp_path): ...
```

- [ ] **Step 5: Chạy test xác nhận không hỏng gì**

Run: `cd "D:/wk/novel skill/webnovel-writer" && python -m pytest webnovel-writer/scripts -x --tb=short --no-cov`
Expected: đạt hết

- [ ] **Step 6: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/data_modules/index_manager.py webnovel-writer/scripts/data_modules/tests/test_data_modules.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
git commit -m "$(cat <<'EOF'
refactor: gỡ hàm tổng hợp checker cũ và CLI

Xóa ReviewAggregateResult, _aggregate_checker_results,
_build_timeline_gate, _normalize_checker_issue cùng CLI
và test tương ứng. reviewer + review_pipeline đã thay thế hoàn toàn.
EOF
)"
```

---

## Task 2: Xóa golden_three_checker.py

**Files:**
- Delete: `scripts/golden_three_checker.py`

- [ ] **Step 1: Xác nhận không có phụ thuộc lúc chạy**

Run: `cd "D:/wk/novel skill/webnovel-writer" && grep -r "golden_three" webnovel-writer/ --include="*.py" --include="*.md" | grep -v golden_three_checker.py`
Expected: không trúng gì (hoặc chỉ nằm trong danh sách trắng của test_prompt_integrity)

- [ ] **Step 2: Xóa tệp**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git rm webnovel-writer/scripts/golden_three_checker.py
```

- [ ] **Step 3: Chạy test**

Run: `cd "D:/wk/novel skill/webnovel-writer" && python -m pytest webnovel-writer/scripts -x --tb=short --no-cov`
Expected: đạt hết

- [ ] **Step 4: Commit**

```bash
git commit -m "refactor: xóa golden_three_checker.py (570 dòng), đã bị reviewer thay thế"
```

---

## Task 3: Dọn các tham chiếu legacy rải rác

**Files:**
- Modify: `scripts/data_modules/webnovel.py`
- Modify: `scripts/data_modules/tests/test_prompt_integrity.py`
- Modify: `skills/webnovel-write/references/polish-guide.md`
- Modify: `references/reading-power-taxonomy.md`

- [ ] **Step 1: Dọn chú thích workflow_manager của webnovel.py**

`webnovel.py:94` đổi thành không nhắc workflow_manager nữa:

```python
# Cũ:
#     Công dụng: tương thích script không có main() (ví dụ workflow_manager.py).
# Mới:
#     Công dụng: tương thích script không có main().
```

- [ ] **Step 2: Dọn test_prompt_integrity.py**

Thêm `golden_three_checker.py` vào danh sách `KNOWN_DELETED_FILES` (L215-223) nếu cần, và gỡ các tên checker cũ như `continuity-checker` khỏi mọi danh sách trắng checker (L247).

Xác nhận ngữ cảnh của tham chiếu `continuity-checker` ở L247: nếu là kiểm tra "không được xuất hiện trong prompt" thì giữ; nếu là danh sách trắng "được phép xuất hiện" thì gỡ.

- [ ] **Step 3: Dọn đoạn Step 2B của polish-guide.md**

Xóa giải thích ranh giới trách nhiệm về Step 2B ở `polish-guide.md:13-17`:

```markdown
# Xóa nội dung sau:
Ranh giới trách nhiệm với Step 2B:
- Step 2B: chuyển dịch văn phong (tầng diễn đạt)
- Step 4: sửa vấn đề (tầng chất lượng), gồm sửa vấn đề thẩm định, kiểm Anti-AI cuối, né độc điểm

Nếu đã chạy Step 2B thì bước này không viết lại toàn bộ câu văn, chỉ làm "sửa cần thiết".
```

Thay bằng:

```markdown
Định nghĩa trách nhiệm:
- Step 4 đồng thời phụ trách thích ứng văn phong (xóa giọng rập khuôn, giọng thuyết minh, giọng máy móc) và sửa vấn đề
- Gồm sửa vấn đề thẩm định, kiểm Anti-AI cuối, né độc điểm
```

- [ ] **Step 4: Dọn bảng ánh xạ checker của reading-power-taxonomy.md**

Cập nhật bảng ánh xạ checker cũ ở `reading-power-taxonomy.md:343-349`:

```markdown
# Cũ:
| Checker hiện có | Taxonomy sử dụng |
|--------------|----------------|
| `reader-pull-checker` | Loại móc câu, cường độ móc câu, Hard-002 |
| `high-point-checker` | Mẫu điểm sảng, vi trả thưởng |
| `pacing-checker` | Hard-003 (thảm họa nhịp) |
| `continuity-checker` | Hard-001 (giới hạn dễ đọc) |

# Mới:
| Chiều thẩm định (reviewer) | Taxonomy sử dụng |
|---------------------|----------------|
| continuity | Hard-001 (giới hạn dễ đọc), Hard-002 (cấu trúc trọn vẹn) |
| pacing | Hard-003 (thảm họa nhịp), mẫu điểm sảng, vi trả thưởng |
| ai_flavor | Loại móc câu, cường độ móc câu |
```

- [ ] **Step 5: Chạy test**

Run: `cd "D:/wk/novel skill/webnovel-writer" && python -m pytest webnovel-writer/scripts -x --tb=short --no-cov`
Expected: đạt hết

- [ ] **Step 6: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/data_modules/webnovel.py webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py webnovel-writer/skills/webnovel-write/references/polish-guide.md webnovel-writer/references/reading-power-taxonomy.md
git commit -m "$(cat <<'EOF'
refactor: dọn tham chiếu legacy - chú thích workflow_manager, ranh giới Step 2B, ánh xạ checker cũ
EOF
)"
```

---

## Task 4: Chuyển việc tiêu dùng overall_score của context_manager.py

**Files:**
- Modify: `scripts/data_modules/context_manager.py`

- [ ] **Step 1: Kiểm tra các điểm tiêu dùng overall_score**

`context_manager.py:310-318` dùng `overall_score < 75` để cảnh báo điểm thấp. Đổi sang phán đoán bằng trường `severity_counts` hoặc `notes`:

```python
# Logic cũ (L310-318):
for row in review_trend.get("recent_ranges", []):
    score = row.get("overall_score")
    if isinstance(score, (int, float)) and float(score) < 75:
        low_score_ranges.append({
            "start_chapter": row.get("start_chapter"),
            "end_chapter": row.get("end_chapter"),
            "overall_score": score,
        })

# Logic mới:
for row in review_trend.get("recent_ranges", []):
    score = row.get("overall_score")
    notes = row.get("notes", "")
    has_issues = "blocking=" in notes and "blocking=0" not in notes
    is_low_score = isinstance(score, (int, float)) and float(score) < 75
    if is_low_score or has_issues:
        low_score_ranges.append({
            "start_chapter": row.get("start_chapter"),
            "end_chapter": row.get("end_chapter"),
            "overall_score": score if isinstance(score, (int, float)) else 0.0,
            "notes": notes,
        })
```

- [ ] **Step 2: Chạy test liên quan**

Run: `cd "D:/wk/novel skill/webnovel-writer" && python -m pytest webnovel-writer/scripts/data_modules/tests/test_context_manager.py -x --tb=short --no-cov`
Expected: đạt

- [ ] **Step 3: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/data_modules/context_manager.py
git commit -m "refactor: cảnh báo điểm thấp của context_manager tương thích severity_counts v6"
```

---

## Task 5: Triển khai mô hình trạng thái chương

**Files:**
- Modify: `scripts/data_modules/state_manager.py`
- Create: `scripts/data_modules/tests/test_chapter_status.py`

- [ ] **Step 1: Viết test**

```python
# scripts/data_modules/tests/test_chapter_status.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test mô hình trạng thái chương"""
import json
import pytest
from pathlib import Path


@pytest.fixture
def state_project(tmp_path):
    webnovel_dir = tmp_path / ".webnovel"
    webnovel_dir.mkdir()
    state_file = webnovel_dir / "state.json"
    state_file.write_text(json.dumps({
        "progress": {"current_chapter": 5}
    }), encoding="utf-8")
    return tmp_path


def _make_manager(project_root):
    import sys
    scripts_dir = str(Path(__file__).resolve().parent.parent.parent)
    if scripts_dir not in sys.path:
        sys.path.insert(0, scripts_dir)
    from data_modules.config import DataModulesConfig
    from data_modules.state_manager import StateManager
    config = DataModulesConfig(
        project_root=project_root,
        webnovel_dir=project_root / ".webnovel",
    )
    return StateManager(config)


def test_get_chapter_status_default(state_project):
    sm = _make_manager(state_project)
    sm._load_state()
    status = sm.get_chapter_status(5)
    assert status is None  # chưa từng đặt


def test_set_chapter_status_drafted(state_project):
    sm = _make_manager(state_project)
    sm._load_state()
    sm.set_chapter_status(5, "chapter_drafted")
    status = sm.get_chapter_status(5)
    assert status == "chapter_drafted"


def test_set_chapter_status_monotonic(state_project):
    sm = _make_manager(state_project)
    sm._load_state()
    sm.set_chapter_status(5, "chapter_reviewed")
    # Không được lùi về drafted
    with pytest.raises(ValueError, match="không thể lùi"):
        sm.set_chapter_status(5, "chapter_drafted")


def test_set_chapter_status_progression(state_project):
    sm = _make_manager(state_project)
    sm._load_state()
    sm.set_chapter_status(5, "chapter_drafted")
    sm.set_chapter_status(5, "chapter_reviewed")
    sm.set_chapter_status(5, "chapter_committed")
    assert sm.get_chapter_status(5) == "chapter_committed"


def test_chapter_status_persists(state_project):
    sm = _make_manager(state_project)
    sm._load_state()
    sm.set_chapter_status(3, "chapter_drafted")
    sm._save_state()

    # Nạp lại
    sm2 = _make_manager(state_project)
    sm2._load_state()
    assert sm2.get_chapter_status(3) == "chapter_drafted"
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest data_modules/tests/test_chapter_status.py -v --no-cov`
Expected: FAIL — `AttributeError: 'StateManager' object has no attribute 'get_chapter_status'`

- [ ] **Step 3: Hiện thực chapter_status trong state_manager.py**

Thêm các phương thức sau vào lớp `StateManager`:

```python
CHAPTER_STATUS_ORDER = ["chapter_drafted", "chapter_reviewed", "chapter_committed"]

def get_chapter_status(self, chapter: int) -> Optional[str]:
    """Truy vấn trạng thái chương."""
    statuses = self._state.get("progress", {}).get("chapter_status", {})
    return statuses.get(str(chapter))

def set_chapter_status(self, chapter: int, status: str) -> None:
    """Đặt trạng thái chương (tiến đơn điệu, không thể lùi)."""
    if status not in self.CHAPTER_STATUS_ORDER:
        raise ValueError(f"trạng thái không hợp lệ: {status}, giá trị hợp lệ: {self.CHAPTER_STATUS_ORDER}")

    current = self.get_chapter_status(chapter)
    if current is not None:
        current_idx = self.CHAPTER_STATUS_ORDER.index(current)
        new_idx = self.CHAPTER_STATUS_ORDER.index(status)
        if new_idx < current_idx:
            raise ValueError(
                f"trạng thái chương {chapter} không thể lùi: {current} -> {status}"
            )
        if new_idx == current_idx:
            return  # lũy đẳng

    progress = self._state.setdefault("progress", {})
    chapter_status = progress.setdefault("chapter_status", {})
    chapter_status[str(chapter)] = status
    self._save_state()
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest data_modules/tests/test_chapter_status.py -v --no-cov`
Expected: 5 passed

- [ ] **Step 5: Thêm lệnh con CLI**

Thêm lệnh con `get-chapter-status` và `set-chapter-status` vào phần CLI của `state_manager.py`:

```python
# Đăng ký parser
status_get_parser = subparsers.add_parser("get-chapter-status")
status_get_parser.add_argument("--chapter", type=int, required=True)

status_set_parser = subparsers.add_parser("set-chapter-status")
status_set_parser.add_argument("--chapter", type=int, required=True)
status_set_parser.add_argument("--status", required=True,
    choices=["chapter_drafted", "chapter_reviewed", "chapter_committed"])
```

```python
# Xử lý lệnh
elif args.command == "get-chapter-status":
    manager._load_state()
    status = manager.get_chapter_status(args.chapter)
    emit_success({"chapter": args.chapter, "status": status},
                 message="chapter_status")

elif args.command == "set-chapter-status":
    manager._load_state()
    manager.set_chapter_status(args.chapter, args.status)
    emit_success({"chapter": args.chapter, "status": args.status},
                 message="chapter_status_set")
```

- [ ] **Step 6: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/data_modules/state_manager.py webnovel-writer/scripts/data_modules/tests/test_chapter_status.py
git commit -m "$(cat <<'EOF'
feat: mô hình trạng thái chương - chapter_drafted/reviewed/committed

Máy trạng thái tiến đơn điệu, hỗ trợ truy vấn và đặt qua CLI.
Dùng cho cửa kiểm tra tính đầy đủ của quy trình Write v6.
EOF
)"
```

---

## Task 6: Sửa chỗ spec không khớp hiện thực

**Files:**
- Modify: `docs/superpowers/specs/2026-04-02-harness-v6-design.md`

- [ ] **Step 1: Sửa mô tả memory contract v0**

Đổi trong mục 4.5:

```
**v0 (giao diện mục tiêu, để việc tái cấu trúc prompt ở Phase 1/2A lập trình theo):**

> Lưu ý: giao diện v0 hiện chưa hiện thực, phần hiện có do các lệnh con CLI của `webnovel.py` (như `state get-entity`, `index get-recent-state-changes`) đảm nhận. Phase 3 gom các CLI này thành hợp đồng thống nhất sau.
```

thành:

```
**v0 (đã hiện thực, hiện đóng băng):**

> Giao diện v0 đã hiện thực qua `memory_contract.py` (Protocol + kiểu) và `memory_contract_adapter.py` (adapter), cửa CLI là lệnh con `webnovel.py memory-contract`. context-agent đang dùng.
```

- [ ] **Step 2: Cập nhật trạng thái trong bảng Phase**

Trong bảng lộ trình thực hiện, cột trạng thái của Phase 3 và Phase 4 ghi thêm "đã hoàn thành":

```markdown
| Phase 3 | Thiết kế hợp đồng giao diện module trí nhớ | Không | **✅ Đã hoàn thành** |
| Phase 4 | Tái cấu trúc chế độ research của context-agent | Phase 3 (hợp đồng) | **✅ Đã hoàn thành** |
```

- [ ] **Step 3: Cập nhật số phiên bản**

```
> Trạng thái: bản thảo v7 (v6 + sửa cho khớp hiện thực)
```

- [ ] **Step 4: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add docs/superpowers/specs/2026-04-02-harness-v6-design.md
git commit -m "docs: spec v7 - sửa trạng thái memory contract, đánh dấu Phase 3/4 đã hoàn thành"
```

---

## Task 7: Kiểm chứng hồi quy toàn bộ + kiểm tra tiêu chuẩn kết thúc

**Files:** không có tệp mới

- [ ] **Step 1: Toàn bộ test**

Run: `cd "D:/wk/novel skill/webnovel-writer" && python -m pytest webnovel-writer/scripts --tb=short`
Expected: đạt hết

- [ ] **Step 2: Kiểm chứng từng tiêu chuẩn kết thúc**

```bash
cd "D:/wk/novel skill/webnovel-writer"

# Tiêu chuẩn 1: không còn tham chiếu checker cũ lúc chạy
echo "--- Tiêu chuẩn 1: tham chiếu checker cũ ---"
grep -rn "continuity-checker\|setting-checker\|ooc-checker\|high-point-checker\|pacing-checker\|reader-pull-checker" \
  webnovel-writer/skills/ webnovel-writer/agents/ webnovel-writer/scripts/*.py \
  --include="*.md" --include="*.py" || echo "PASS: không còn tham chiếu checker cũ"

# Tiêu chuẩn 2: đường thẩm định duy nhất
echo "--- Tiêu chuẩn 2: đường thẩm định ---"
grep -l "reviewer" webnovel-writer/skills/webnovel-write/SKILL.md webnovel-writer/skills/webnovel-review/SKILL.md && echo "PASS: đều đi qua reviewer"

# Tiêu chuẩn 3: đã gỡ workflow_manager
echo "--- Tiêu chuẩn 3: workflow_manager ---"
test ! -f webnovel-writer/scripts/workflow_manager.py && echo "PASS: tệp đã xóa" || echo "FAIL: tệp vẫn còn"

# Tiêu chuẩn 4: thuật ngữ legacy (đường lúc chạy)
echo "--- Tiêu chuẩn 4: thuật ngữ legacy ---"
grep -rn "timeline_gate\|_aggregate_checker\|_normalize_checker\|_build_timeline_gate" \
  webnovel-writer/scripts/ --include="*.py" | grep -v "test_" | grep -v "__pycache__" || echo "PASS: lúc chạy không còn legacy"

# Tiêu chuẩn 6: mô hình trạng thái chương
echo "--- Tiêu chuẩn 6: CLI trạng thái chương ---"
cd webnovel-writer/scripts && python -X utf8 data_modules/state_manager.py --help 2>&1 | grep -q "get-chapter-status" && echo "PASS: CLI đã đăng ký" || echo "FAIL: CLI chưa đăng ký"
```

- [ ] **Step 3: Có mục thất bại thì sửa rồi commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add -A
git commit -m "chore: tiêu chuẩn kết thúc chuyển đổi v6 đã kiểm chứng đạt"
```
