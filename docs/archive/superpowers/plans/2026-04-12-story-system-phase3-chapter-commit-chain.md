# Story System Phase 3 Chapter Commit Chain Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** lập mạch chính `CHAPTER_COMMIT`, ngữ nghĩa accepted / rejected và bốn loại projection writers, để việc ghi ngược dữ kiện sau khi viết chương thống nhất đi qua đối tượng nộp, không ghi rải rác vào `state / index / summary / memory` nữa.

**Architecture:** trên nền runtime ưu tiên hợp đồng của Phase 2, đưa vào `CHAPTER_COMMIT.json` làm cửa vào dữ kiện duy nhất sau khi viết. Giai đoạn nộp tổng hợp `review_result / fulfillment_result / disambiguation_result / accepted_events / deltas` trước, chỉ khi `commit accepted` mới cho bộ chiếu phân phối xuống các kho phía sau. Ở giai đoạn này `state_manager / memory writer / index_manager` được định vị lại làm đế cho projection writer, không phải nguồn sự thật của dữ kiện chương.

**Tech Stack:** Python 3.13, Pydantic, argparse, pytest, SQLite (`index.db`), JSON commit artifacts under `.story-system/commits`

**Spec:** `docs/superpowers/specs/2026-04-12-story-system-evolution-spec.md`

**Companion Plans:** `docs/superpowers/plans/2026-04-12-story-system-phase1-contract-seed.md`, `docs/superpowers/plans/2026-04-12-story-system-phase2-contract-first-runtime.md`

---

## Scope Split

Kế hoạch này chỉ phủ Phase 3:

1. `CHAPTER_COMMIT`
2. Bốn loại projection writers
3. Ngữ nghĩa accepted / rejected commit
4. Ghi ngược sau khi viết đổi sang dẫn dắt bằng commit

Nêu rõ không làm:

- Không đưa vào mạch chính canonical event log toàn cục
- Không mở rộng override ledger thành sổ cái kiểm toán đầy đủ
- Không làm phần chốt hạ cấp chuỗi cũ

Tiêu chuẩn kết thúc:

1. `PROJECT_ROOT/.story-system/commits/chapter_XXX.commit.json` trở thành cửa vào dữ kiện sau khi viết
2. rejected commit không ghi vào kho phía sau
3. Chỉ accepted commit mới kích hoạt projection `state / index / summary / memory`, trong đó `StateProjectionWriter` phải thật sự cập nhật `state.json`
4. `projection_status` theo dõi được tình trạng hoàn thành của từng writer; ghi lỗi chỉ ghi vào trạng thái writer tương ứng, không quay lui phán định `commit accepted/rejected`

Tài liệu tiếp tục cập nhật vào mục `Story System` có sẵn, không viết lại cấu trúc tổng thể README.

---

## File Structure

### Các tệp cần tạo

- `webnovel-writer/scripts/chapter_commit.py`
- `webnovel-writer/scripts/data_modules/story_commit_schema.py`
- `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- `webnovel-writer/scripts/data_modules/state_projection_writer.py`
- `webnovel-writer/scripts/data_modules/index_projection_writer.py`
- `webnovel-writer/scripts/data_modules/summary_projection_writer.py`
- `webnovel-writer/scripts/data_modules/memory_projection_writer.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py`
- `webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py`
- `webnovel-writer/scripts/data_modules/tests/test_projection_writers.py`
- `docs/architecture/story-system-phase3.md`

### Các tệp cần sửa

- `webnovel-writer/scripts/data_modules/story_contracts.py`
- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- `webnovel-writer/scripts/review_pipeline.py`
- `webnovel-writer/scripts/data_modules/state_manager.py`
- `webnovel-writer/scripts/data_modules/memory/writer.py`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- `README.md`
- `docs/architecture/overview.md`
- `docs/guides/commands.md`
- `docs/superpowers/README.md`

---

## Task 1: Định nghĩa schema `CHAPTER_COMMIT` và đường dẫn ghi đĩa

**Files:**
- Create: `webnovel-writer/scripts/data_modules/story_commit_schema.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py`
- Modify: `webnovel-writer/scripts/data_modules/story_contracts.py`

- [ ] **Step 1: Viết test schema trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data_modules.story_commit_schema import ChapterCommit


def test_chapter_commit_accepts_required_sections():
    payload = {
        "meta": {"schema_version": "story-system/v1", "chapter": 3, "status": "accepted"},
        "contract_refs": {"master": "MASTER_SETTING.json", "chapter": "chapter_003.json"},
        "outline_snapshot": {"planned_nodes": ["phát hiện cạm bẫy"]},
        "review_result": {"blocking_count": 0},
        "fulfillment_result": {"missed_nodes": []},
        "disambiguation_result": {"pending": []},
        "accepted_events": [],
        "state_deltas": [],
        "entity_deltas": [],
        "projection_status": {"state": "pending", "index": "pending", "summary": "pending", "memory": "pending"},
    }
    model = ChapterCommit.model_validate(payload)
    assert model.meta["status"] == "accepted"
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.story_commit_schema'`

- [ ] **Step 3: Hiện thực schema và đường dẫn commit**

```python
# webnovel-writer/scripts/data_modules/story_commit_schema.py
from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field


class ChapterCommit(BaseModel):
    meta: Dict[str, Any]
    contract_refs: Dict[str, str]
    outline_snapshot: Dict[str, Any]
    review_result: Dict[str, Any]
    fulfillment_result: Dict[str, Any]
    disambiguation_result: Dict[str, Any]
    accepted_events: List[Dict[str, Any]] = Field(default_factory=list)
    state_deltas: List[Dict[str, Any]] = Field(default_factory=list)
    entity_deltas: List[Dict[str, Any]] = Field(default_factory=list)
    projection_status: Dict[str, str]
```

```python
# webnovel-writer/scripts/data_modules/story_contracts.py
@property
def commits_dir(self) -> Path:
    return self.root / "commits"

def commit_json(self, chapter: int) -> Path:
    return self.commits_dir / f"chapter_{chapter:03d}.commit.json"
```

- [ ] **Step 4: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py -q --no-cov`

Expected: đạt

- [ ] **Step 5: Commit**

```bash
git add webnovel-writer/scripts/data_modules/story_commit_schema.py \
        webnovel-writer/scripts/data_modules/story_contracts.py \
        webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py
git commit -m "feat: add chapter commit schema and paths"
```

---

## Task 2: Hiện thực `chapter_commit_service` và kiểm tra khi nộp

**Files:**
- Create: `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py`
- Modify: `webnovel-writer/scripts/review_pipeline.py`

- [ ] **Step 1: Viết test nộp qua/chặn trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data_modules.chapter_commit_service import ChapterCommitService


def test_commit_service_rejects_when_missed_nodes_exist(tmp_path):
    service = ChapterCommitService(tmp_path)
    payload = service.build_commit(
        chapter=3,
        review_result={"blocking_count": 0},
        fulfillment_result={"planned_nodes": ["phát hiện cạm bẫy"], "missed_nodes": ["phát hiện cạm bẫy"]},
        disambiguation_result={"pending": []},
        extraction_result={"state_deltas": [], "entity_deltas": [], "accepted_events": []},
    )
    assert payload["meta"]["status"] == "rejected"


def test_commit_service_accepts_when_all_checks_pass(tmp_path):
    service = ChapterCommitService(tmp_path)
    payload = service.build_commit(
        chapter=3,
        review_result={"blocking_count": 0},
        fulfillment_result={"planned_nodes": ["phát hiện cạm bẫy"], "covered_nodes": ["phát hiện cạm bẫy"], "missed_nodes": [], "extra_nodes": []},
        disambiguation_result={"pending": []},
        extraction_result={"state_deltas": [], "entity_deltas": [], "accepted_events": []},
    )
    assert payload["meta"]["status"] == "accepted"
    assert payload["contract_refs"]["master"] == "MASTER_SETTING.json"
    assert payload["contract_refs"]["chapter"] == "chapter_003.json"
    assert payload["outline_snapshot"]["covered_nodes"] == ["phát hiện cạm bẫy"]
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.chapter_commit_service'`

- [ ] **Step 3: Hiện thực service nộp**

```python
# webnovel-writer/scripts/data_modules/chapter_commit_service.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from data_modules.index_projection_writer import IndexProjectionWriter
from data_modules.memory_projection_writer import MemoryProjectionWriter
from data_modules.state_projection_writer import StateProjectionWriter
from data_modules.summary_projection_writer import SummaryProjectionWriter


class ChapterCommitService:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)

    def build_commit(
        self,
        chapter: int,
        review_result: Dict[str, Any],
        fulfillment_result: Dict[str, Any],
        disambiguation_result: Dict[str, Any],
        extraction_result: Dict[str, Any],
    ) -> Dict[str, Any]:
        rejected = bool(review_result.get("blocking_count")) or bool(fulfillment_result.get("missed_nodes")) or bool(disambiguation_result.get("pending"))
        status = "rejected" if rejected else "accepted"
        return {
            "meta": {"schema_version": "story-system/v1", "chapter": chapter, "status": status},
            "contract_refs": {
                "master": "MASTER_SETTING.json",
                "chapter": f"chapter_{chapter:03d}.json",
                "review": f"chapter_{chapter:03d}.review.json",
            },
            "outline_snapshot": {
                "planned_nodes": fulfillment_result.get("planned_nodes", []),
                "covered_nodes": fulfillment_result.get("covered_nodes", []),
                "missed_nodes": fulfillment_result.get("missed_nodes", []),
                "extra_nodes": fulfillment_result.get("extra_nodes", []),
            },
            "review_result": review_result,
            "fulfillment_result": fulfillment_result,
            "disambiguation_result": disambiguation_result,
            "accepted_events": extraction_result.get("accepted_events", []),
            "state_deltas": extraction_result.get("state_deltas", []),
            "entity_deltas": extraction_result.get("entity_deltas", []),
            "projection_status": {"state": "pending", "index": "pending", "summary": "pending", "memory": "pending"},
        }

    def persist_commit(self, payload: Dict[str, Any]) -> Path:
        target = self.project_root / ".story-system" / "commits"
        target.mkdir(parents=True, exist_ok=True)
        path = target / f"chapter_{int(payload['meta']['chapter']):03d}.commit.json"
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        return path

    def apply_projections(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        if payload["meta"]["status"] != "accepted":
            return payload

        writers = {
            "state": StateProjectionWriter(self.project_root),
            "index": IndexProjectionWriter(self.project_root),
            "summary": SummaryProjectionWriter(self.project_root),
            "memory": MemoryProjectionWriter(self.project_root),
        }
        for name, writer in writers.items():
            try:
                result = writer.apply(payload)
                payload["projection_status"][name] = "done" if result.get("applied") else "skipped"
            except Exception as exc:
                payload["projection_status"][name] = f"failed:{exc}"
        self.persist_commit(payload)
        return payload
```

Ở đây bổ sung một thỏa thuận trách nhiệm Phase 3 / Phase 4, phần hiện thực về sau bắt buộc tuân thủ:

- `ChapterCommitService.apply_projections()` luôn là cửa điều phối duy nhất
- `EventProjectionRouter` đưa vào ở Phase 4 chỉ phụ trách phán định "writer nào nên được kích hoạt"
- `EventProjectionRouter` **không chạy riêng thêm một vòng projection**, tránh `state_deltas` và `accepted_events` ghi kho hai lần

Trong Task này `review_pipeline.py` phải bổ sung một đường nối dây rõ ràng:

- Tổng hợp `review_result / fulfillment_result / disambiguation_result / extraction_result`
- Gọi `ChapterCommitService.build_commit()`
- `persist_commit()` trước, rồi dựa vào `payload["meta"]["status"]` quyết có vào giai đoạn projection không

Tức là `review_pipeline.py` không còn chỉ "được liệt kê trong tệp cần sửa", mà là cửa gọi thật của mạch chính sau khi viết ở Phase 3.

- [ ] **Step 4: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py -q --no-cov`

Expected: đạt

- [ ] **Step 5: Commit**

```bash
git add webnovel-writer/scripts/data_modules/chapter_commit_service.py \
        webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py \
        webnovel-writer/scripts/review_pipeline.py
git commit -m "feat: add chapter commit service and status semantics"
```

---

## Task 3: Triển khai bốn loại projection writers

**Files:**
- Create: `webnovel-writer/scripts/data_modules/state_projection_writer.py`
- Create: `webnovel-writer/scripts/data_modules/index_projection_writer.py`
- Create: `webnovel-writer/scripts/data_modules/summary_projection_writer.py`
- Create: `webnovel-writer/scripts/data_modules/memory_projection_writer.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_projection_writers.py`
- Modify: `webnovel-writer/scripts/data_modules/index_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/memory/writer.py`

- [ ] **Step 1: Viết test projection accepted / rejected trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_projection_writers.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from data_modules.chapter_commit_service import ChapterCommitService
from data_modules.state_projection_writer import StateProjectionWriter


def test_state_projection_writer_skips_rejected_commit(tmp_path):
    writer = StateProjectionWriter(tmp_path)
    result = writer.apply({"meta": {"status": "rejected"}, "state_deltas": []})
    assert result["applied"] is False


def test_state_projection_writer_applies_accepted_commit(tmp_path):
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)
    result = writer.apply({"meta": {"status": "accepted"}, "state_deltas": [{"entity_id": "x", "field": "realm", "new": "Đấu Giả"}]})
    assert result["applied"] is True
    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["entity_state"]["x"]["realm"] == "Đấu Giả"


def test_accepted_commit_updates_state_json_end_to_end(tmp_path):
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    service = ChapterCommitService(tmp_path)
    commit_payload = service.build_commit(
        chapter=3,
        review_result={"blocking_count": 0},
        fulfillment_result={"planned_nodes": ["phát hiện cạm bẫy"], "covered_nodes": ["phát hiện cạm bẫy"], "missed_nodes": [], "extra_nodes": []},
        disambiguation_result={"pending": []},
        extraction_result={"state_deltas": [{"entity_id": "x", "field": "realm", "new": "Đấu Giả"}], "entity_deltas": [], "accepted_events": []},
    )

    StateProjectionWriter(tmp_path).apply(commit_payload)
    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["entity_state"]["x"]["realm"] == "Đấu Giả"
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_projection_writers.py -q --no-cov`

Expected: `ModuleNotFoundError` for projection writer modules

- [ ] **Step 3: Hiện thực bốn loại writer**

```python
# webnovel-writer/scripts/data_modules/state_projection_writer.py
from data_modules.story_contracts import read_json_if_exists


class StateProjectionWriter:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)

    def apply(self, commit_payload: dict) -> dict:
        if commit_payload["meta"]["status"] != "accepted":
            return {"applied": False, "writer": "state", "reason": "commit_rejected"}

        state_path = self.project_root / ".webnovel" / "state.json"
        state = read_json_if_exists(state_path) or {}
        entity_state = state.setdefault("entity_state", {})
        applied_count = 0
        for delta in commit_payload.get("state_deltas", []):
            entity_id = str(delta.get("entity_id") or "").strip()
            field = str(delta.get("field") or "").strip()
            if not entity_id or not field:
                continue
            entity_state.setdefault(entity_id, {})[field] = delta.get("new")
            applied_count += 1

        state_path.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
        return {"applied": applied_count > 0, "writer": "state", "applied_count": applied_count}
```

Ba writer còn lại ở Phase 3 có thể tạm giữ "projection tối thiểu", nhưng **không được là no-op stub**, ít nhất phải có lớp thích ứng mỏng tới đế hiện có:

```python
class IndexProjectionWriter:
    def apply(self, commit_payload: dict) -> dict:
        if commit_payload["meta"]["status"] != "accepted":
            return {"applied": False, "writer": "index", "reason": "commit_rejected"}
        manager = IndexManager(self.project_root)
        for delta in commit_payload.get("entity_deltas", []):
            manager.apply_entity_delta(delta)
        return {"applied": True, "writer": "index", "applied_count": len(commit_payload.get("entity_deltas", []))}


class SummaryProjectionWriter:
    def apply(self, commit_payload: dict) -> dict:
        if commit_payload["meta"]["status"] != "accepted":
            return {"applied": False, "writer": "summary", "reason": "commit_rejected"}
        return append_summary_projection(self.project_root, commit_payload)


class MemoryProjectionWriter:
    def apply(self, commit_payload: dict) -> dict:
        if commit_payload["meta"]["status"] != "accepted":
            return {"applied": False, "writer": "memory", "reason": "commit_rejected"}
        return MemoryWriter(self.project_root).apply_commit_projection(commit_payload)
```

Yêu cầu giao ở đây chốt cứng:

- `StateProjectionWriter` phải triển khai thật
- `Index / Summary / Memory` cho phép là lớp thích ứng mỏng, nhưng phải gọi đế thật hoặc ghi tệp thật
- Nếu repo hiện chưa có `IndexManager.apply_entity_delta()`, `append_summary_projection()`, `MemoryWriter.apply_commit_projection()`, thì bổ sung luôn khung adapter tối thiểu trong Task này; tên hàm chỉnh được, nhưng giao thức ngoài của tầng writer không đổi
- `projection_status` ghi `"done"` / `"skipped"` / `"failed:..."`, không được trả hết `"pending"`

- [ ] **Step 4: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_projection_writers.py -q --no-cov`

Expected: đạt

- [ ] **Step 5: Commit**

```bash
git add webnovel-writer/scripts/data_modules/state_projection_writer.py \
        webnovel-writer/scripts/data_modules/index_projection_writer.py \
        webnovel-writer/scripts/data_modules/summary_projection_writer.py \
        webnovel-writer/scripts/data_modules/memory_projection_writer.py \
        webnovel-writer/scripts/data_modules/tests/test_projection_writers.py \
        webnovel-writer/scripts/data_modules/state_manager.py \
        webnovel-writer/scripts/data_modules/memory/writer.py
git commit -m "feat: add commit-driven projection writers"
```

---

## Task 4: Nối CLI / Skill, tài liệu và kiểm chứng

**Files:**
- Create: `webnovel-writer/scripts/chapter_commit.py`
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py`
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- Create: `docs/architecture/story-system-phase3.md`
- Modify: `README.md`
- Modify: `docs/architecture/overview.md`
- Modify: `docs/guides/commands.md`
- Modify: `docs/superpowers/README.md`

- [ ] **Step 1: Thêm test chuyển tiếp qua CLI thống nhất**

```python
def test_webnovel_commit_forwards(monkeypatch, tmp_path):
    from data_modules import webnovel as cli
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    called = {}

    def _fake_run_script(script_name, argv):
        called["script_name"] = script_name
        called["argv"] = argv
        return 0

    monkeypatch.setattr(cli, "_run_script", _fake_run_script)
    monkeypatch.setattr(sys, "argv", ["webnovel", "--project-root", str(project_root), "chapter-commit", "--chapter", "3"])
    cli.main()

    assert called["script_name"] == "chapter_commit.py"


def test_chapter_commit_cli_builds_and_persists_commit(tmp_path, monkeypatch):
    review_path = tmp_path / "review.json"
    fulfillment_path = tmp_path / "fulfillment.json"
    disambiguation_path = tmp_path / "disambiguation.json"
    extraction_path = tmp_path / "extraction.json"
    review_path.write_text('{"blocking_count": 0}', encoding="utf-8")
    fulfillment_path.write_text('{"planned_nodes": ["phát hiện cạm bẫy"], "covered_nodes": ["phát hiện cạm bẫy"], "missed_nodes": [], "extra_nodes": []}', encoding="utf-8")
    disambiguation_path.write_text('{"pending": []}', encoding="utf-8")
    extraction_path.write_text('{"state_deltas": [], "entity_deltas": [], "accepted_events": []}', encoding="utf-8")

    from chapter_commit import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "chapter_commit",
            "--project-root",
            str(tmp_path),
            "--chapter",
            "3",
            "--review-result",
            str(review_path),
            "--fulfillment-result",
            str(fulfillment_path),
            "--disambiguation-result",
            str(disambiguation_path),
            "--extraction-result",
            str(extraction_path),
        ],
    )
    main()

    assert (tmp_path / ".story-system" / "commits" / "chapter_003.commit.json").is_file()
```

- [ ] **Step 2: Nối vào CLI và skill**

Thêm vào `webnovel.py`:

```python
# webnovel-writer/scripts/chapter_commit.py
def _read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Chapter commit CLI")
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--chapter", type=int, required=True)
    parser.add_argument("--review-result", required=True)
    parser.add_argument("--fulfillment-result", required=True)
    parser.add_argument("--disambiguation-result", required=True)
    parser.add_argument("--extraction-result", required=True)
    args = parser.parse_args()

    service = ChapterCommitService(Path(args.project_root))
    payload = service.build_commit(
        chapter=args.chapter,
        review_result=_read_json(args.review_result),
        fulfillment_result=_read_json(args.fulfillment_result),
        disambiguation_result=_read_json(args.disambiguation_result),
        extraction_result=_read_json(args.extraction_result),
    )
    service.persist_commit(payload)
    if payload["meta"]["status"] == "accepted":
        payload = service.apply_projections(payload)
    print(json.dumps(payload, ensure_ascii=False))

# webnovel-writer/scripts/data_modules/webnovel.py
p_commit = sub.add_parser("chapter-commit", help="chuyển tiếp tới chapter_commit.py")
p_commit.add_argument("args", nargs=argparse.REMAINDER)
```

Trong `skills/webnovel-write/SKILL.md`, thay phần "viết xong ghi ngược thẳng state / index / summaries / memory" bằng:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  chapter-commit --chapter {chapter_num} \
  --review-result "{review_json}" \
  --fulfillment-result "{fulfillment_json}" \
  --disambiguation-result "{disambiguation_json}" \
  --extraction-result "{extraction_json}"
```

Đồng thời nêu rõ trong tài liệu một ràng buộc vận hành:

- `chapter_commit.py` là cửa vào thủ công/CLI độc lập
- `review_pipeline.py` là cửa vào tích hợp trong quy trình chính của skill
- Cùng một lượt quy trình sau khi viết chỉ được đi một trong hai cửa, cấm `review_pipeline.py` đã nộp rồi còn chạy bù `chapter_commit.py`

- [ ] **Step 3: Tạo tài liệu Phase 3 và chạy hồi quy**

Run:

```bash
python -m pytest \
  webnovel-writer/scripts/data_modules/tests/test_story_commit_schema.py \
  webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py \
  webnovel-writer/scripts/data_modules/tests/test_projection_writers.py \
  webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
  webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py \
  -q --no-cov
```

Expected: đạt hết

- [ ] **Step 4: Commit cuối**

```bash
git add webnovel-writer/scripts/chapter_commit.py \
        webnovel-writer/scripts/data_modules/webnovel.py \
        webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
        webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py \
        webnovel-writer/skills/webnovel-write/SKILL.md \
        webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py \
        README.md \
        docs/architecture/story-system-phase3.md \
        docs/architecture/overview.md \
        docs/guides/commands.md \
        docs/superpowers/README.md
git commit -m "docs: document story system phase3 chapter commit chain"
```

---

## Spec Coverage Check

- `13.4 Phase 3: mạch chính nộp chương`
  - `CHAPTER_COMMIT`：Task 1 / Task 2
  - Bốn loại projection writers: Task 3
  - Ngữ nghĩa accepted / rejected: Task 2 / Task 3
  - Ghi ngược sau khi viết đổi sang dẫn dắt bằng commit: Task 3 / Task 4

- `9.2 / 9.3 / 9.5`
  - Cấu trúc tối thiểu, quy trình nộp, ngữ nghĩa thất bại: Task 1 / Task 2

- `11.2 / 11.3`
  - Chặn theo mức thực hiện / missed nodes: Task 2

---

## Placeholder Scan

- Không dùng `TODO / TBD`
- Không viết projection writer thành "bổ sung sau"
- Không trộn sớm canonical event log của Phase 4 vào giai đoạn này

---

## Next Plan

Xong Phase 3 thì vào:

1. `Phase 4 Event Log And Override Ledger`
