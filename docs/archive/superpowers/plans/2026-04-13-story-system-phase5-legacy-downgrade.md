# Story System Phase 5 Legacy Downgrade Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** hạ cấp chính thức các trung tâm cũ thành tầng tương thích/projection, để đầu vào mặc định trước khi viết thống nhất về Story Contracts, để dữ kiện mặc định sau khi viết thống nhất về accepted `CHAPTER_COMMIT`, và để preflight / dashboard / skills / agents đều phản ánh tường minh mạch chính này.

**Architecture:** thêm tầng phân giải nguồn runtime thống nhất, trả lời tập trung câu "chương này bây giờ nên tin cái gì". `context_manager`, `memory_contract_adapter`, `extract_chapter_context`, skills và dashboard đều chỉ nhận `MASTER / VOLUME / CHAPTER / REVIEW + latest accepted CHAPTER_COMMIT`; `state.json / index.db / summaries / memory_scratchpad` vẫn giữ, nhưng chỉ làm projection của commit và read-model để truy vấn. `genre-profiles.md` cũ, lệnh ghi rải rác cũ, mô hình tư duy state-first cũ nếu còn tồn tại thì chỉ được phơi bày rõ là fallback / compatibility, không được giả làm mạch chính nữa.

**Tech Stack:** Python 3.13, pytest, Pydantic, SQLite (`index.db`), FastAPI dashboard, React frontend, Story System JSON artifacts under `.story-system/`

**Spec:** `docs/superpowers/specs/2026-04-12-story-system-evolution-spec.md`

**Companion Plans:** `docs/superpowers/plans/2026-04-12-story-system-phase2-contract-first-runtime.md`, `docs/superpowers/plans/2026-04-12-story-system-phase3-chapter-commit-chain.md`, `docs/superpowers/plans/2026-04-12-story-system-phase4-event-log-and-override-ledger.md`

---

## Scope Split

Kế hoạch này chỉ phủ Phase 5:

1. Hợp đồng thành đầu vào chính mặc định
2. accepted `CHAPTER_COMMIT` thành cửa vào dữ kiện mặc định sau khi viết
3. `state / index / summary / memory` hạ cấp tường minh thành projection/read-model
4. `genre-profiles.md` và chuỗi phán đoán theo reference cũ lùi tường minh thành fallback
5. preflight / dashboard / query / write / review / context-agent / data-agent đều chuyển sang nhận thức mạch chính mới

Nêu rõ không làm:

- Không viết lại lưu trữ tầng dưới của `StateManager / IndexManager / ScratchpadManager`
- Không xóa `.webnovel/state.json`, `.webnovel/index.db`, `.webnovel/memory_scratchpad.json`
- Không dựng lại toàn bộ dữ liệu commit / event lịch sử
- Không thêm hệ commit / projection thứ hai
- Không làm đại tu UI không liên quan Phase 5

Tiêu chuẩn kết thúc:

1. `context_manager`, `memory_contract_adapter`, `extract_chapter_context` mặc định đọc hợp đồng và latest accepted commit, thay vì đọc trạng thái cũ rồi ráp phán đoán
2. Siêu dữ liệu commit do `ChapterCommitService` ghi ra đủ để tuyên bố nó là nguồn dữ kiện duy nhất sau khi viết, và định vị ổn định `MASTER / VOLUME / CHAPTER / REVIEW`
3. Chỉ thị mặc định của `webnovel-write` / `webnovel-query` / `webnovel-review` / `webnovel-plan` cùng `context-agent` / `data-agent` đã chuyển sang contract-first + commit-first
4. preflight và dashboard phơi bày trực tiếp được "mạch chính đã sẵn sàng chưa, còn rơi vào legacy fallback không, có rejected / projection backlog không"
5. `genre-profiles.md` được ghi rõ là fallback-only; có hợp đồng thì không tham gia phán đoán toàn cục của hệ thống nữa
6. Tài liệu, giải thích lệnh, sổ tay vận hành đều mô tả đúng quan hệ giữa mạch chính `.story-system` và chuỗi projection `.webnovel/*`

---

## File Structure

### Các tệp cần tạo

- `webnovel-writer/scripts/data_modules/story_runtime_sources.py`
- `webnovel-writer/scripts/data_modules/story_runtime_health.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py`
- `docs/architecture/story-system-phase5.md`

### Các tệp cần sửa

- `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- `webnovel-writer/scripts/data_modules/context_manager.py`
- `webnovel-writer/scripts/data_modules/memory_contract_adapter.py`
- `webnovel-writer/scripts/extract_chapter_context.py`
- `webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py`
- `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`
- `webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py`
- `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`
- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- `webnovel-writer/dashboard/app.py`
- `webnovel-writer/dashboard/frontend/src/App.jsx`
- `webnovel-writer/dashboard/frontend/src/api.js`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/skills/webnovel-review/SKILL.md`
- `webnovel-writer/skills/webnovel-query/SKILL.md`
- `webnovel-writer/skills/webnovel-plan/SKILL.md`
- `webnovel-writer/skills/webnovel-dashboard/SKILL.md`
- `webnovel-writer/agents/context-agent.md`
- `webnovel-writer/agents/data-agent.md`
- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- `webnovel-writer/references/genre-profiles.md`
- `README.md`
- `docs/architecture/overview.md`
- `docs/guides/commands.md`
- `docs/operations/operations.md`
- `docs/superpowers/README.md`

### Trách nhiệm từng tệp

- `story_runtime_sources.py`: phân giải thống nhất contracts của chương này, latest commit, trạng thái fallback, tránh mỗi cửa tự phán đoán
- `story_runtime_health.py`: tổng hợp trạng thái mạch chính, legacy fallback, rejected/backlog thành báo cáo sức khỏe dùng chung cho preflight / dashboard
- `chapter_commit_service.py`: bổ sung đủ write-fact provenance, bảo đảm commit dẫn rõ được hợp đồng volume và vai trò nguồn chân lý sau khi viết
- `context_manager.py`: chuyển runtime pack thành "mạch chính hợp đồng + tóm tắt commit + legacy fallback hints"
- `memory_contract_adapter.py`: để `load_context` và `commit_chapter` đều tuân theo mạch chính contract/commit
- `extract_chapter_context.py`: nâng văn bản xuất từ "tóm tắt trạng thái cũ" thành "trạng thái mạch chính + hiển thị fallback"
- `webnovel.py`: preflight phơi bày story runtime health, thống nhất ngữ nghĩa CLI ra ngoài
- `dashboard/app.py` + `frontend/src/*`: cung cấp quan sát trực quan runtime health / trạng thái commit / legacy fallback
- `skills/*` + `agents/*`: chuyển quy trình mặc định trong prompt từ chuỗi ghi rải rác cũ sang mạch chính commit

---

## Task 1: Lập phân giải nguồn runtime thống nhất và commit provenance

**Files:**
- Create: `webnovel-writer/scripts/data_modules/story_runtime_sources.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py`
- Modify: `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py`

- [ ] **Step 1: Viết test thất bại cho nguồn runtime và commit provenance trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from data_modules.story_runtime_sources import load_runtime_sources


def test_load_runtime_sources_prefers_latest_accepted_commit(tmp_path):
    story_root = tmp_path / ".story-system"
    (story_root / "chapters").mkdir(parents=True, exist_ok=True)
    (story_root / "volumes").mkdir(parents=True, exist_ok=True)
    (story_root / "reviews").mkdir(parents=True, exist_ok=True)
    (story_root / "commits").mkdir(parents=True, exist_ok=True)

    (story_root / "MASTER_SETTING.json").write_text(
        json.dumps({"meta": {"contract_type": "MASTER_SETTING"}, "route": {"primary_genre": "Huyền huyễn"}}),
        encoding="utf-8",
    )
    (story_root / "chapters" / "chapter_003.json").write_text(
        json.dumps({"meta": {"contract_type": "CHAPTER_BRIEF", "chapter": 3}}),
        encoding="utf-8",
    )
    (story_root / "volumes" / "volume_001.json").write_text(
        json.dumps({"meta": {"contract_type": "VOLUME_BRIEF", "volume": 1}}),
        encoding="utf-8",
    )
    (story_root / "reviews" / "chapter_003.review.json").write_text(
        json.dumps({"meta": {"contract_type": "REVIEW_CONTRACT", "chapter": 3}}),
        encoding="utf-8",
    )
    (story_root / "commits" / "chapter_003.commit.json").write_text(
        json.dumps(
            {
                "meta": {"schema_version": "story-system/v1", "chapter": 3, "status": "accepted"},
                "provenance": {"write_fact_role": "chapter_commit"},
                "projection_status": {"state": "done", "index": "done", "summary": "done", "memory": "done"},
            }
        ),
        encoding="utf-8",
    )

    snapshot = load_runtime_sources(tmp_path, chapter=3)

    assert snapshot.latest_accepted_commit["meta"]["status"] == "accepted"
    assert snapshot.primary_write_source == "chapter_commit"
    assert snapshot.fallback_sources == []
```

```python
# webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py
def test_commit_service_includes_volume_ref_and_write_fact_provenance(tmp_path):
    service = ChapterCommitService(tmp_path)
    payload = service.build_commit(
        chapter=3,
        review_result={"blocking_count": 0},
        fulfillment_result={"planned_nodes": ["phát hiện cạm bẫy"], "covered_nodes": ["phát hiện cạm bẫy"], "missed_nodes": [], "extra_nodes": []},
        disambiguation_result={"pending": []},
        extraction_result={"state_deltas": [], "entity_deltas": [], "accepted_events": []},
    )

    assert payload["contract_refs"]["volume"] == "volume_001.json"
    assert payload["provenance"]["write_fact_role"] == "chapter_commit"
    assert payload["provenance"]["projection_role"] == "derived_read_models"
```

- [ ] **Step 2: Chạy đèn đỏ, xác nhận test mới đúng là thất bại**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py -q --no-cov`

Expected:
- `ModuleNotFoundError: No module named 'data_modules.story_runtime_sources'`
- hoặc `KeyError: 'volume' / 'provenance'`

- [ ] **Step 3: Hiện thực bộ phân giải nguồn runtime thống nhất**

```python
# webnovel-writer/scripts/data_modules/story_runtime_sources.py
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from .story_contracts import StoryContractPaths, read_json_if_exists


@dataclass
class RuntimeSourceSnapshot:
    chapter: int
    contracts: dict[str, dict[str, Any]]
    latest_commit: dict[str, Any] | None
    latest_accepted_commit: dict[str, Any] | None
    fallback_sources: list[str] = field(default_factory=list)
    primary_write_source: str = "chapter_commit"

    def to_dict(self) -> dict[str, Any]:
        return {
            "chapter": self.chapter,
            "contracts": self.contracts,
            "latest_commit": self.latest_commit,
            "latest_accepted_commit": self.latest_accepted_commit,
            "fallback_sources": self.fallback_sources,
            "primary_write_source": self.primary_write_source,
        }


def load_runtime_sources(project_root: Path, chapter: int) -> RuntimeSourceSnapshot:
    paths = StoryContractPaths.from_project_root(project_root)
    contracts = {
        "master": read_json_if_exists(paths.master_json) or {},
        "chapter": read_json_if_exists(paths.chapter_json(chapter)) or {},
        "volume": read_json_if_exists(paths.volume_json(1)) or {},
        "review": read_json_if_exists(paths.review_json(chapter)) or {},
    }

    latest_commit = read_json_if_exists(paths.commit_json(chapter))
    latest_accepted_commit = latest_commit if (latest_commit or {}).get("meta", {}).get("status") == "accepted" else None

    fallback_sources: list[str] = []
    for key, payload in contracts.items():
        if not payload:
            fallback_sources.append(f"missing_{key}_contract")
    if latest_accepted_commit is None:
        fallback_sources.append("missing_accepted_commit")

    return RuntimeSourceSnapshot(
        chapter=chapter,
        contracts=contracts,
        latest_commit=latest_commit,
        latest_accepted_commit=latest_accepted_commit,
        fallback_sources=fallback_sources,
    )
```

- [ ] **Step 4: Bổ sung trường provenance và tham chiếu volume trong commit service**

```python
# webnovel-writer/scripts/data_modules/chapter_commit_service.py
from chapter_outline_loader import volume_num_for_chapter_from_state


def build_commit(
    self,
    chapter: int,
    review_result: Dict[str, Any],
    fulfillment_result: Dict[str, Any],
    disambiguation_result: Dict[str, Any],
    extraction_result: Dict[str, Any],
) -> Dict[str, Any]:
    volume = volume_num_for_chapter_from_state(self.project_root, chapter) or 1
    return {
        "meta": {
            "schema_version": "story-system/v1",
            "chapter": chapter,
            "status": status,
        },
        "contract_refs": {
            "master": "MASTER_SETTING.json",
            "volume": f"volume_{volume:03d}.json",
            "chapter": f"chapter_{chapter:03d}.json",
            "review": f"chapter_{chapter:03d}.review.json",
        },
        "provenance": {
            "write_fact_role": "chapter_commit",
            "projection_role": "derived_read_models",
            "legacy_state_role": "projection_only",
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
        "summary_text": extraction_result.get("summary_text", ""),
        "projection_status": {"state": "pending", "index": "pending", "summary": "pending", "memory": "pending"},
    }
```

- [ ] **Step 5: Chạy lại test trọng điểm**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py -q --no-cov`

Expected: `2 passed`

- [ ] **Step 6: Commit nhiệm vụ này**

```bash
git add webnovel-writer/scripts/data_modules/story_runtime_sources.py \
        webnovel-writer/scripts/data_modules/chapter_commit_service.py \
        webnovel-writer/scripts/data_modules/tests/test_story_runtime_sources.py \
        webnovel-writer/scripts/data_modules/tests/test_chapter_commit_service.py
git commit -m "feat: add story runtime source resolver"
```

---

## Task 2: Chuyển cửa vào ngữ cảnh sang contract-first + commit-first

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/context_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/memory_contract_adapter.py`
- Modify: `webnovel-writer/scripts/extract_chapter_context.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`

- [ ] **Step 1: Bổ sung ba nhóm test thất bại trước, khóa ngữ nghĩa mạch chính mới**

```python
# webnovel-writer/scripts/data_modules/tests/test_context_manager.py
def test_context_manager_prefers_contract_route_over_legacy_genre_profile(temp_project):
    refs_dir = temp_project.project_root / ".claude" / "references"
    refs_dir.mkdir(parents=True, exist_ok=True)
    (refs_dir / "genre-profiles.md").write_text("## Đô thị\n- gợi ý hồ sơ cũ", encoding="utf-8")
    (refs_dir / "reading-power-taxonomy.md").write_text("## Đô thị\n- phân loại cũ", encoding="utf-8")

    state = {
        "project": {"genre": "Đô thị"},
        "protagonist_state": {"name": "Lâm Mặc"},
        "chapter_meta": {},
        "disambiguation_warnings": [],
        "disambiguation_pending": [],
    }
    temp_project.state_file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

    story_root = temp_project.story_system_dir
    story_root.mkdir(parents=True, exist_ok=True)
    (story_root / "MASTER_SETTING.json").write_text(
        json.dumps(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING"},
                "route": {"primary_genre": "Đô thị dị năng"},
                "master_constraints": {"core_tone": "trước nén sau nổ"},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    manager = ContextManager(temp_project)
    payload = manager.build_context(3, use_snapshot=False, save_snapshot=False)

    assert payload["sections"]["story_contract"]["content"]["master"]["route"]["primary_genre"] == "Đô thị dị năng"
    assert payload["sections"]["runtime_status"]["content"]["fallback_sources"] == ["missing_volume_contract", "missing_chapter_contract", "missing_review_contract", "missing_accepted_commit"]
```

```python
# webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py
def test_commit_chapter_delegates_to_chapter_commit_mainline(tmp_path):
    cfg = _make_project(tmp_path)
    adapter = MemoryContractAdapter(cfg)

    result = adapter.commit_chapter(
        3,
        {
            "review_result": {"blocking_count": 0},
            "fulfillment_result": {"planned_nodes": ["phát hiện cạm bẫy"], "covered_nodes": ["phát hiện cạm bẫy"], "missed_nodes": [], "extra_nodes": []},
            "disambiguation_result": {"pending": []},
            "extraction_result": {"state_deltas": [], "entity_deltas": [], "accepted_events": [], "summary_text": "tóm tắt chương này"},
        },
    )

    assert (tmp_path / ".story-system" / "commits" / "chapter_003.commit.json").is_file()
    assert result.chapter == 3
    assert "commit_status=accepted" in result.warnings
```

```python
# webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
def test_render_text_contains_runtime_status_section(tmp_path):
    from extract_chapter_context import _render_text

    text = _render_text(
        {
            "chapter": 3,
            "outline": "dàn ý kiểm thử",
            "previous_summaries": [],
            "state_summary": "tóm tắt trạng thái cũ",
            "context_contract_version": "v2",
            "reader_signal": {},
            "genre_profile": {},
            "writing_guidance": {},
            "runtime_status": {
                "primary_write_source": "chapter_commit",
                "fallback_sources": ["missing_accepted_commit"],
            },
            "latest_commit": {"meta": {"chapter": 3, "status": "rejected"}},
        }
    )

    assert "## Runtime Status" in text
    assert "- Cửa vào dữ kiện sau khi viết: chapter_commit" in text
    assert "- Legacy Fallback: missing_accepted_commit" in text
```

- [ ] **Step 2: Chạy đèn đỏ, xác nhận cửa vào hiện tại vẫn nghiêng về chuỗi cũ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_context_manager.py webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov`

Expected:
- `KeyError: 'runtime_status'`
- `AssertionError` (`commit_chapter` vẫn chưa sinh `.story-system/commits/chapter_003.commit.json`)
- Trong `_render_text` không có đoạn runtime status

- [ ] **Step 3: Viết lại thứ tự lắp ráp pack của ContextManager**

```python
# webnovel-writer/scripts/data_modules/context_manager.py
from .story_runtime_sources import load_runtime_sources


def _build_pack(self, chapter: int) -> Dict[str, Any]:
    runtime_sources = load_runtime_sources(self.config.project_root, chapter)
    state = self._load_state()

    story_contract = {
        "master": runtime_sources.contracts.get("master") or {},
        "volume": runtime_sources.contracts.get("volume") or {},
        "chapter": runtime_sources.contracts.get("chapter") or {},
        "review_contract": runtime_sources.contracts.get("review") or {},
    }

    genre_profile = {}
    if runtime_sources.fallback_sources:
        genre_profile = self._load_genre_profile(state)
        genre_profile["mode"] = "fallback_only"

    reader_signal = self._load_reader_signal(chapter)
    return {
        "story_contract": story_contract,
        "runtime_status": runtime_sources.to_dict(),
        "latest_commit": runtime_sources.latest_accepted_commit or runtime_sources.latest_commit or {},
        "genre_profile": genre_profile,
        "reader_signal": reader_signal,
        "preferences": self._load_json_optional(self.config.webnovel_dir / "preferences.json"),
        "writing_guidance": self._build_writing_guidance(chapter, reader_signal, genre_profile),
    }
```

- [ ] **Step 4: Để MemoryContractAdapter chuyển cả chuỗi đọc lẫn chuỗi ghi**

```python
# webnovel-writer/scripts/data_modules/memory_contract_adapter.py
from .chapter_commit_service import ChapterCommitService
from .story_runtime_sources import load_runtime_sources


def load_context(self, chapter: int, budget_tokens: int = 4000) -> ContextPack:
    runtime_sources = load_runtime_sources(self.config.project_root, chapter)
    sections = {
        "story_contracts": runtime_sources.contracts,
        "runtime_status": runtime_sources.to_dict(),
        "latest_commit": runtime_sources.latest_accepted_commit or runtime_sources.latest_commit or {},
    }
    return ContextPack(chapter=chapter, sections=sections, budget_used_tokens=0)


def commit_chapter(self, chapter: int, result: dict) -> CommitResult:
    service = ChapterCommitService(self.config.project_root)
    payload = service.build_commit(
        chapter=chapter,
        review_result=result.get("review_result", {}),
        fulfillment_result=result.get("fulfillment_result", {}),
        disambiguation_result=result.get("disambiguation_result", {}),
        extraction_result=result.get("extraction_result", {}),
    )
    service.persist_commit(payload)
    payload = service.apply_projections(payload) if payload["meta"]["status"] == "accepted" else payload
    summary_path = str(self.config.webnovel_dir / "summaries" / f"ch{chapter:04d}.md")
    return CommitResult(
        chapter=chapter,
        entities_added=len((payload.get("entity_deltas") or [])),
        entities_updated=0,
        state_changes_recorded=len((payload.get("state_deltas") or [])),
        relationships_added=0,
        memory_items_added=0,
        summary_path=summary_path if Path(summary_path).exists() else "",
        warnings=[f"commit_status={payload['meta']['status']}"],
    )
```

- [ ] **Step 5: Cập nhật đầu ra văn bản của `extract_chapter_context.py`, để legacy fallback hiện tường minh**

```python
# webnovel-writer/scripts/extract_chapter_context.py
def _render_text(payload: Dict[str, Any]) -> str:
    lines = [f"# Ngữ cảnh chương {payload.get('chapter', 0)}"]
    runtime_status = payload.get("runtime_status") or {}
    latest_commit = payload.get("latest_commit") or {}
    lines.extend(
        [
            "## Runtime Status",
            f"- Cửa vào dữ kiện sau khi viết: {runtime_status.get('primary_write_source', 'unknown')}",
            f"- Legacy Fallback: {', '.join(runtime_status.get('fallback_sources') or ['none'])}",
            f"- Latest Commit: {(latest_commit.get('meta') or {}).get('status', 'missing')}",
        ]
    )
    return "\n".join(lines)
```

- [ ] **Step 6: Chạy lại test trọng điểm**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_context_manager.py webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov`

Expected: `3 passed` hoặc đạt hết trong tệp tương ứng

- [ ] **Step 7: Commit nhiệm vụ này**

```bash
git add webnovel-writer/scripts/data_modules/context_manager.py \
        webnovel-writer/scripts/data_modules/memory_contract_adapter.py \
        webnovel-writer/scripts/extract_chapter_context.py \
        webnovel-writer/scripts/data_modules/tests/test_context_manager.py \
        webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py \
        webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
git commit -m "feat: switch context loading to contract and commit chain"
```

---

## Task 3: Chuyển quy trình mặc định của skills / agents sang mạch chính commit

**Files:**
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-review/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-query/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-plan/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-dashboard/SKILL.md`
- Modify: `webnovel-writer/agents/context-agent.md`
- Modify: `webnovel-writer/agents/data-agent.md`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Viết test prompt integrity thất bại trước, khóa cách trình bày mạch chính mới**

```python
# webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
def test_webnovel_write_skill_uses_chapter_commit_as_step5_mainline():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "chapter-commit" in text
    assert "accepted `CHAPTER_COMMIT`" in text
    assert "state process-chapter" not in text


def test_data_agent_is_described_as_extraction_only_not_direct_write_mainline():
    text = (AGENTS_DIR / "data-agent.md").read_text(encoding="utf-8")
    assert "chapter-commit" in text
    assert "ghi thẳng vào index.db và state.json" not in text


def test_webnovel_query_skill_prefers_story_system_and_memory_contract():
    text = (SKILLS_DIR / "webnovel-query" / "SKILL.md").read_text(encoding="utf-8")
    assert "memory-contract load-context" in text
    assert ".story-system/" in text
    assert 'cat "$PROJECT_ROOT/.webnovel/state.json"' not in text
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov`

Expected: ít nhất 1 khẳng định thất bại, cho thấy prompt vẫn dùng mô hình tư duy ghi rải rác cũ

- [ ] **Step 3: Viết lại `webnovel-write`, để Step 5 lấy commit làm phán định thành công**

````md
<!-- webnovel-writer/skills/webnovel-write/SKILL.md -->
### Step 5: Dựng extraction artifacts và nộp `CHAPTER_COMMIT`

Bắt buộc tạo các tệp trung gian:
- `${PROJECT_ROOT}/.webnovel/tmp/review_results.json`
- `${PROJECT_ROOT}/.webnovel/tmp/fulfillment_result.json`
- `${PROJECT_ROOT}/.webnovel/tmp/disambiguation_result.json`
- `${PROJECT_ROOT}/.webnovel/tmp/extraction_result.json`

Lệnh chính:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" chapter-commit \
  --chapter {chapter_num} \
  --review-result "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --fulfillment-result "${PROJECT_ROOT}/.webnovel/tmp/fulfillment_result.json" \
  --disambiguation-result "${PROJECT_ROOT}/.webnovel/tmp/disambiguation_result.json" \
  --extraction-result "${PROJECT_ROOT}/.webnovel/tmp/extraction_result.json"
```

Tiêu chuẩn thành công:
- `.story-system/commits/chapter_{chapter_num}.commit.json` đã tồn tại
- `meta.status == accepted`
- Trong `projection_status`, `state/index/summary/memory` đều là `done` hoặc `skipped` rõ ràng
````

- [ ] **Step 4: Viết lại phần trình bày đọc và ghi mặc định của query / review / plan / context-agent / data-agent**

```md
<!-- webnovel-writer/agents/data-agent.md -->
Bạn phụ trách sinh `extraction_result.json`, và cung cấp cho `chapter-commit`:
- `accepted_events`
- `state_deltas`
- `entity_deltas`
- `summary_text`

Bạn không phải nguồn chân lý sau khi viết.
Việc ghi cuối cùng của `state.json / index.db / summaries / memory_scratchpad` do projection writers của accepted `CHAPTER_COMMIT` hoàn thành.
```

```md
<!-- webnovel-writer/skills/webnovel-query/SKILL.md -->
Thứ tự truy vấn cố định là:
1. `.story-system/MASTER_SETTING.json`
2. `.story-system/volumes/*.json`
3. `.story-system/chapters/*.json`
4. latest accepted `.story-system/commits/chapter_XXX.commit.json`
5. `memory-contract load-context`
6. `.webnovel/state.json` / `index.db` (chỉ fallback/read-model)
```

- [ ] **Step 5: Chạy lại prompt integrity**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov`

Expected: `passed`

- [ ] **Step 6: Commit nhiệm vụ này**

```bash
git add webnovel-writer/skills/webnovel-write/SKILL.md \
        webnovel-writer/skills/webnovel-review/SKILL.md \
        webnovel-writer/skills/webnovel-query/SKILL.md \
        webnovel-writer/skills/webnovel-plan/SKILL.md \
        webnovel-writer/skills/webnovel-dashboard/SKILL.md \
        webnovel-writer/agents/context-agent.md \
        webnovel-writer/agents/data-agent.md \
        webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "docs: cut skills over to chapter commit mainline"
```

---

## Task 4: Phơi bày story runtime health, xóa cảnh "nhìn thì đã chuyển, thực tế chưa chuyển"

**Files:**
- Create: `webnovel-writer/scripts/data_modules/story_runtime_health.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py`
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- Modify: `webnovel-writer/dashboard/app.py`
- Modify: `webnovel-writer/dashboard/frontend/src/api.js`
- Modify: `webnovel-writer/dashboard/frontend/src/App.jsx`

- [ ] **Step 1: Viết test thất bại cho health helper và preflight trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py
from data_modules.story_runtime_health import build_story_runtime_health


def test_story_runtime_health_reports_missing_commit_as_not_ready(tmp_path):
    report = build_story_runtime_health(tmp_path, chapter=3)
    assert report["mainline_ready"] is False
    assert "missing_accepted_commit" in report["fallback_sources"]
```

```python
# webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
def test_preflight_includes_story_runtime_health(monkeypatch, tmp_path, capsys):
    module = _load_webnovel_module()

    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["webnovel", "--project-root", str(project_root), "preflight", "--format", "json"])

    with pytest.raises(SystemExit):
        module.main()

    captured = capsys.readouterr()
    assert '"story_runtime"' in captured.out
    assert '"mainline_ready"' in captured.out
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py -q --no-cov`

Expected:
- `ModuleNotFoundError: No module named 'data_modules.story_runtime_health'`
- Trong JSON preflight không có `story_runtime`

- [ ] **Step 3: Hiện thực health helper và nối vào preflight**

```python
# webnovel-writer/scripts/data_modules/story_runtime_health.py
from __future__ import annotations

from pathlib import Path
from typing import Any

from .story_runtime_sources import load_runtime_sources


def build_story_runtime_health(project_root: Path, chapter: int | None = None) -> dict[str, Any]:
    current_chapter = int(chapter or 0)
    snapshot = load_runtime_sources(project_root, current_chapter) if current_chapter else None
    fallback_sources = list((snapshot.fallback_sources if snapshot else ["chapter_unspecified"]))
    latest_commit = (snapshot.latest_commit if snapshot else None) or {}
    return {
        "chapter": current_chapter,
        "mainline_ready": bool(snapshot and not snapshot.fallback_sources),
        "fallback_sources": fallback_sources,
        "latest_commit_status": (latest_commit.get("meta") or {}).get("status", "missing"),
        "primary_write_source": (snapshot.primary_write_source if snapshot else "chapter_commit"),
    }
```

```python
# webnovel-writer/scripts/data_modules/webnovel.py
from data_modules.story_runtime_health import build_story_runtime_health


def _build_preflight_report(explicit_project_root: Optional[str]) -> dict:
    scripts_dir = _scripts_dir().resolve()
    plugin_root = scripts_dir.parent
    skill_root = plugin_root / "skills" / "webnovel-write"
    entry_script = scripts_dir / "webnovel.py"
    extract_script = scripts_dir / "extract_chapter_context.py"

    checks = [
        {"name": "scripts_dir", "ok": scripts_dir.is_dir(), "path": str(scripts_dir)},
        {"name": "entry_script", "ok": entry_script.is_file(), "path": str(entry_script)},
        {"name": "extract_context_script", "ok": extract_script.is_file(), "path": str(extract_script)},
        {"name": "skill_root", "ok": skill_root.is_dir(), "path": str(skill_root)},
    ]

    project_root = ""
    project_root_error = ""
    try:
        resolved_root = _resolve_root(explicit_project_root)
        project_root = str(resolved_root)
        checks.append({"name": "project_root", "ok": True, "path": project_root})
    except Exception as exc:
        project_root_error = str(exc)
        checks.append({"name": "project_root", "ok": False, "path": explicit_project_root or "", "error": project_root_error})

    story_runtime = build_story_runtime_health(Path(project_root)) if project_root else {}
    return {
        "ok": all(bool(item["ok"]) for item in checks),
        "project_root": project_root,
        "scripts_dir": str(scripts_dir),
        "skill_root": str(skill_root),
        "checks": checks,
        "project_root_error": project_root_error,
        "story_runtime": story_runtime,
    }
```

- [ ] **Step 4: Phơi bày story runtime health và trạng thái latest commit trên dashboard**

```python
# webnovel-writer/dashboard/app.py
from data_modules.story_runtime_health import build_story_runtime_health


@app.get("/api/story-runtime/health")
def story_runtime_health():
    project_root = _get_project_root()
    state_path = project_root / ".webnovel" / "state.json"
    chapter = 0
    if state_path.is_file():
        state = json.loads(state_path.read_text(encoding="utf-8"))
        chapter = int(((state.get("progress") or {}).get("current_chapter") or 0))
    return build_story_runtime_health(project_root, chapter=chapter)
```

```jsx
// webnovel-writer/dashboard/frontend/src/App.jsx
const [runtimeHealth, setRuntimeHealth] = useState(null)

useEffect(() => {
  fetchJSON('/api/story-runtime/health').then(setRuntimeHealth).catch(() => setRuntimeHealth(null))
}, [refreshKey])

{runtimeHealth ? (
  <div className="card stat-card">
    <span className="stat-label">Story Runtime</span>
    <span className="stat-value plain">{runtimeHealth.mainline_ready ? 'Mainline' : 'Fallback'}</span>
    <span className="stat-sub">
      {runtimeHealth.latest_commit_status} · {(runtimeHealth.fallback_sources || []).join(', ') || 'no fallback'}
    </span>
  </div>
) : null}
```

- [ ] **Step 5: Chạy test backend và build frontend**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py -q --no-cov`

Expected: `passed`

Run: `npm --prefix webnovel-writer/dashboard/frontend run build`

Expected: Vite build thành công, không có lint/blocking error mới

- [ ] **Step 6: Commit nhiệm vụ này**

```bash
git add webnovel-writer/scripts/data_modules/story_runtime_health.py \
        webnovel-writer/scripts/data_modules/webnovel.py \
        webnovel-writer/scripts/data_modules/tests/test_story_runtime_health.py \
        webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
        webnovel-writer/dashboard/app.py \
        webnovel-writer/dashboard/frontend/src/api.js \
        webnovel-writer/dashboard/frontend/src/App.jsx
git commit -m "feat: surface story runtime health in preflight and dashboard"
```

---

## Task 5: Chốt tài liệu legacy fallback và giải thích vận hành

**Files:**
- Create: `docs/architecture/story-system-phase5.md`
- Modify: `webnovel-writer/references/genre-profiles.md`
- Modify: `README.md`
- Modify: `docs/architecture/overview.md`
- Modify: `docs/guides/commands.md`
- Modify: `docs/operations/operations.md`
- Modify: `docs/superpowers/README.md`

- [ ] **Step 1: Bổ sung khung tài liệu architecture trước, nêu rõ mạch chính đã chuyển**

````md
<!-- docs/architecture/story-system-phase5.md -->
# Story System Phase 5

## Kết luận cốt lõi

- Nguồn sự thật trước khi viết: `MASTER / VOLUME / CHAPTER / REVIEW`
- Nguồn sự thật sau khi viết: accepted `CHAPTER_COMMIT`
- `state / index / summary / memory`: projection/read-model
- `genre-profiles.md`：fallback-only

## Chuỗi mặc định

```text
story-system --persist/--emit-runtime-contracts
    -> context / query / write / review đọc hợp đồng
chapter-commit --chapter N
    -> accepted commit
    -> projection writers
    -> state / index / summaries / memory
```
````

- [ ] **Step 2: Gắn nhãn fallback-only tường minh ở đầu tệp `genre-profiles.md`**

```md
<!-- webnovel-writer/references/genre-profiles.md -->
# genre-profiles

> **Trạng thái: Fallback Only (Chỉ dùng dự phòng)**
> Phán định chính, tông truyện chính, điều cấm chính của thể loại tần suất cao đã chuyển sang Story Contract / CSV route seed.
> Tệp này chỉ cung cấp gợi ý bổ sung khi thiếu hợp đồng, dự án chưa nâng cấp hoặc fallback tường minh.
```

- [ ] **Step 3: Cập nhật README / commands / operations, viết mạch chính thành sổ tay thực thi được**

```md
<!-- docs/guides/commands.md -->
## Mạch chính Story System

1. Sinh hợp đồng:
   `python -X utf8 "webnovel-writer/scripts/webnovel.py" --project-root "{WORKSPACE_ROOT}" story-system "{goal}" --chapter {N} --persist --emit-runtime-contracts --format both`
2. Nộp chương:
   `python -X utf8 "webnovel-writer/scripts/webnovel.py" --project-root "{PROJECT_ROOT}" chapter-commit --chapter {N} --review-result ".webnovel/tmp/review_results.json" --fulfillment-result ".webnovel/tmp/fulfillment_result.json" --disambiguation-result ".webnovel/tmp/disambiguation_result.json" --extraction-result ".webnovel/tmp/extraction_result.json"`
3. Kiểm tra sức khỏe:
   `python -X utf8 "webnovel-writer/scripts/webnovel.py" --project-root "{PROJECT_ROOT}" preflight --format json`
```

- [ ] **Step 4: Chạy hồi quy cuối một lần**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py webnovel-writer/scripts/data_modules/tests/test_context_manager.py webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py -q --no-cov`

Expected: đạt hết

- [ ] **Step 5: Commit nhiệm vụ này**

```bash
git add docs/architecture/story-system-phase5.md \
        webnovel-writer/references/genre-profiles.md \
        README.md \
        docs/architecture/overview.md \
        docs/guides/commands.md \
        docs/operations/operations.md \
        docs/superpowers/README.md
git commit -m "docs: finalize phase5 legacy downgrade"
```

---

## Self-Review

### Spec Coverage

- `13.6 Phase 5: hạ cấp chuỗi cũ`
  - Task 1 phụ trách thống nhất nguồn runtime và commit provenance
  - Task 2 phụ trách chuyển đầu vào chính mặc định và dữ kiện mặc định sau khi viết
  - Task 3 phụ trách chuyển chuỗi trong prompt của skills / agents
  - Task 4 phụ trách quan sát preflight / dashboard / health
  - Task 5 phụ trách chốt tài liệu fallback-only và sổ tay lệnh

- `7.2 Thứ tự ưu tiên lúc chạy`
  - Task 2 cố định tường minh `story_contracts -> latest accepted commit -> legacy fallback` ở tầng cửa vào

- `7.3 Nguồn chân lý sau khi viết`
  - Task 1 và Task 2 làm cho `CHAPTER_COMMIT` thành cửa vào dữ kiện duy nhất sau khi viết

- `17.1 Yêu cầu cập nhật tài liệu`
  - Task 5 phủ tài liệu kiến trúc, tài liệu lệnh, sổ tay vận hành và tài liệu tổng quan

### Placeholder Scan

- Toàn văn không có câu giữ chỗ hoãn hiện thực
- Mỗi nhiệm vụ đều đưa tệp, test, lệnh và thông điệp commit cụ thể
- Không dùng tham chiếu chéo nhiệm vụ thay cho bước thật

### Type Consistency

Kế hoạch này thống nhất dùng các tên sau, không đổi tên ở nhiệm vụ về sau:

- `RuntimeSourceSnapshot`
- `load_runtime_sources(project_root, chapter)`
- `build_story_runtime_health(project_root, chapter=None)`
- `latest_accepted_commit`
- `fallback_sources`
- `write_fact_role = "chapter_commit"`

---

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-04-13-story-system-phase5-legacy-downgrade.md`. Two execution options:

**1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration

**2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints

Which approach?
