# Story System Phase 1 Contract Seed Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** không phá `reference_search.py`, `context_manager.py` và quy trình viết chính hiện có, triển khai tầng hạt giống hợp đồng Story System Phase 1: `Suy-luận-thể-loại-và-tông-truyện.csv`, lưu bền tối thiểu `MASTER_SETTING` / `CHAPTER_BRIEF` / `anti_patterns`, và cửa đọc hợp đồng của `context_manager`.

**Architecture:** theo bốn đoạn "tầng dữ liệu -> bộ tổng hợp hợp đồng -> lưu bền `.story-system/` -> chèn vào runtime". Phase 1 chỉ lập nguồn sự thật hợp đồng tối thiểu, không đưa vào `VOLUME_BRIEF`, `REVIEW_CONTRACT`, `CHAPTER_COMMIT`, và vẫn cho phép `genre-profiles.md` làm nguồn lùi.

**Tech Stack:** Python 3.13, argparse, pytest, CSV (UTF-8 with BOM), tệp hợp đồng Markdown + JSON, unified CLI `webnovel.py`

**Spec:** `docs/superpowers/specs/2026-04-12-story-system-evolution-spec.md`

**Companion Spec:** `docs/superpowers/specs/2026-04-12-story-system-pro-max-retrofit-spec.md`

---

## Scope Split

Kế hoạch này **chỉ phủ Phase 1 của evolution spec**, lý do:

- Từ `Phase 2` sẽ đưa vào `VOLUME_BRIEF`, `REVIEW_CONTRACT`, diff thực hiện dàn ý, review blocking rules.
- `Phase 3` sẽ thêm `CHAPTER_COMMIT` và bốn loại projection writers.
- `Phase 4` sẽ thêm canonical event log.
- Tới `Phase 5` mới hạ cấp chuỗi cũ một cách an toàn.

Nhét hết vào một kế hoạch hiện thực sẽ dẫn tới:

- Ranh giới trách nhiệm của tệp bị méo
- Độ mịn TDD mất kiểm soát
- Sửa tài liệu và mã không tạo thành sản phẩm giai đoạn kiểm chứng được

Vì vậy tiêu chuẩn kết thúc của kế hoạch này cố định là:

1. `PROJECT_ROOT/.story-system/` sinh được `MASTER_SETTING`, `chapter_XXX`, `anti_patterns` tối thiểu
2. `context_manager` đọc được và chèn section `story_contract`
3. `genre_profile` cũ vẫn giữ làm tầng lùi
4. Tài liệu đã nêu rõ ngữ nghĩa đường dẫn, schema và cách dùng của Phase 1

Về sau nên viết riêng ba kế hoạch:

- `Phase 2 Contract-First Runtime`
- `Phase 3 Chapter Commit Chain`
- `Phase 4 Event Log + Override Ledger`

Ranh giới tài liệu cũng chốt ở giai đoạn này:

- `README.md` chỉ thêm mục cấp một `Story System` và giải thích thư mục cơ bản
- Phase 2/3/4 về sau chỉ được thêm dưới mục có sẵn, không viết lại cấu trúc cả đoạn

---

## File Structure

### Các tệp cần tạo

- `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`
- `webnovel-writer/scripts/data_modules/story_contracts.py`
- `webnovel-writer/scripts/data_modules/story_system_engine.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_contracts.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py`
- `webnovel-writer/scripts/story_system.py`
- `docs/architecture/story-system-phase1.md`

### Các tệp cần sửa

- `webnovel-writer/references/csv/README.md`
- `webnovel-writer/references/csv/Môtíp-tình-tiết.csv`
- `webnovel-writer/scripts/data_modules/config.py`
- `webnovel-writer/scripts/data_modules/context_manager.py`
- `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`
- `webnovel-writer/scripts/extract_chapter_context.py`
- `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`
- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- `README.md`
- `docs/architecture/overview.md`
- `docs/guides/commands.md`
- `docs/superpowers/README.md`

### Trách nhiệm từng tệp

- `story_contracts.py`: đường dẫn hợp đồng, quy tắc merge, lưu bền JSON/Markdown, cập nhật marker an toàn
- `story_system_engine.py`: định tuyến thể loại, điều phối tìm kiếm nhiều bảng, tổng hợp anti-pattern, dựng từ điển hợp đồng tối thiểu
- `story_system.py`: cửa vào CLI, phụ trách `query -> build -> render -> persist`
- `context_manager.py`: đọc `MASTER_SETTING` / `chapter_XXX` / `anti_patterns` và chèn section `story_contract`
- `extract_chapter_context.py`: đưa `story_contract` vào kết quả trích xuất văn bản/JSON
- `docs/architecture/story-system-phase1.md`: schema hợp đồng Phase 1, cấu trúc thư mục, quy tắc ghi đè, giải thích chuyển đổi

---

## Task 1: Lập tầng đường dẫn hợp đồng và quy tắc merge tối thiểu

**Files:**
- Create: `webnovel-writer/scripts/data_modules/story_contracts.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_contracts.py`
- Modify: `webnovel-writer/scripts/data_modules/config.py`

- [ ] **Step 1: Viết test thất bại cho `story_contracts` trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_contracts.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data_modules.config import DataModulesConfig
from data_modules.story_contracts import StoryContractPaths, merge_contract_layers, merge_anti_patterns


def test_story_contract_paths_live_under_project_root(tmp_path):
    cfg = DataModulesConfig.from_project_root(tmp_path)
    paths = StoryContractPaths.from_project_root(cfg.project_root)

    assert paths.root == tmp_path / ".story-system"
    assert paths.master_json == tmp_path / ".story-system" / "MASTER_SETTING.json"
    assert paths.anti_patterns_json == tmp_path / ".story-system" / "anti_patterns.json"
    assert paths.chapter_json(1) == tmp_path / ".story-system" / "chapters" / "chapter_001.json"


def test_merge_contract_layers_respects_lock_categories():
    master = {
        "locked": {
            "core_tone": "thăng cấp lạnh lùng",
            "golden_finger_limit": "mỗi ngày chỉ kích hoạt một lần",
        },
        "append_only": {
            "anti_patterns": ["vai phụ cướp diễn liên tục quá 300 chữ"],
        },
        "override_allowed": {
            "scene_focus": "tát mặt ở phiên đấu giá",
        },
    }
    chapter = {
        "locked": {
            "core_tone": "đời thường hài nhẹ",
        },
        "append_only": {
            "anti_patterns": ["chương này cấm lời dẫn giải thích"],
        },
        "override_allowed": {
            "scene_focus": "phản đòn ngay tại lễ từ hôn",
        },
    }

    merged = merge_contract_layers(master, chapter)

    assert merged["locked"]["core_tone"] == "thăng cấp lạnh lùng"
    assert merged["locked"]["golden_finger_limit"] == "mỗi ngày chỉ kích hoạt một lần"
    assert merged["append_only"]["anti_patterns"] == [
        "vai phụ cướp diễn liên tục quá 300 chữ",
        "chương này cấm lời dẫn giải thích",
    ]
    assert merged["override_allowed"]["scene_focus"] == "phản đòn ngay tại lễ từ hôn"


def test_merge_anti_patterns_deduplicates_by_text():
    rows = merge_anti_patterns(
        [{"text": "nhịp tát mặt không được thiếu nhát bồi", "source_table": "Suy-luận-thể-loại-và-tông-truyện", "source_id": "GR-001"}],
        [{"text": "nhịp tát mặt không được thiếu nhát bồi", "source_table": "Điểm-sảng-và-nhịp-truyện", "source_id": "PA-002"}],
    )

    assert [item["text"] for item in rows] == ["nhịp tát mặt không được thiếu nhát bồi"]
    assert rows[0]["source_table"] == "Suy-luận-thể-loại-và-tông-truyện"
```

- [ ] **Step 2: Chạy test, xác nhận đúng là đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_contracts.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.story_contracts'`

- [ ] **Step 3: Thêm thuộc tính đường dẫn `.story-system` vào `config.py`**

```python
# webnovel-writer/scripts/data_modules/config.py
@property
def story_system_dir(self) -> Path:
    return self.project_root / ".story-system"

@property
def story_system_chapters_dir(self) -> Path:
    return self.story_system_dir / "chapters"

@property
def story_system_master_json(self) -> Path:
    return self.story_system_dir / "MASTER_SETTING.json"

@property
def story_system_anti_patterns_json(self) -> Path:
    return self.story_system_dir / "anti_patterns.json"
```

- [ ] **Step 4: Hiện thực `StoryContractPaths`, quy tắc merge và công cụ cập nhật marker**

```python
# webnovel-writer/scripts/data_modules/story_contracts.py
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List


MARKER_BEGIN = "<!-- STORY-SYSTEM:BEGIN -->"
MARKER_END = "<!-- STORY-SYSTEM:END -->"


@dataclass(frozen=True)
class StoryContractPaths:
    project_root: Path

    @classmethod
    def from_project_root(cls, project_root: str | Path) -> "StoryContractPaths":
        return cls(Path(project_root).expanduser().resolve())

    @property
    def root(self) -> Path:
        return self.project_root / ".story-system"

    @property
    def chapters_dir(self) -> Path:
        return self.root / "chapters"

    @property
    def master_json(self) -> Path:
        return self.root / "MASTER_SETTING.json"

    @property
    def anti_patterns_json(self) -> Path:
        return self.root / "anti_patterns.json"

    def chapter_json(self, chapter: int) -> Path:
        return self.chapters_dir / f"chapter_{chapter:03d}.json"


def merge_contract_layers(master: Dict[str, Any], chapter: Dict[str, Any] | None) -> Dict[str, Any]:
    chapter = chapter or {}
    return {
        "locked": dict(master.get("locked") or {}),
        "append_only": _merge_append_only(master.get("append_only") or {}, chapter.get("append_only") or {}),
        "override_allowed": {
            **(master.get("override_allowed") or {}),
            **(chapter.get("override_allowed") or {}),
        },
    }


def merge_anti_patterns(*groups: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen: set[str] = set()
    merged: List[Dict[str, Any]] = []
    for group in groups:
        for row in group:
            text = str(row.get("text") or "").strip()
            if not text or text in seen:
                continue
            seen.add(text)
            merged.append(dict(row))
    return merged


def read_json_if_exists(path: Path) -> Any | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"Bad JSON in {path}") from exc
```

Đồng thời bổ sung một quy ước đọc thống nhất để Phase 2-4 về sau dùng lại:

- `read_json_if_exists(path) -> dict | list | None`
- Tệp không tồn tại thì trả về `None`
- JSON sai định dạng thì ném `ValueError` kèm đường dẫn
- Giai đoạn này đặt helper vào `story_contracts.py` trước, projection / runtime builder về sau không tự viết một bộ nuốt lỗi riêng nữa

- [ ] **Step 5: Chạy lại test, xác nhận tầng nền đã xanh**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_contracts.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/config.py \
        webnovel-writer/scripts/data_modules/story_contracts.py \
        webnovel-writer/scripts/data_modules/tests/test_story_contracts.py
git commit -m "feat: add story contract path helpers and merge rules"
```

---

## Task 2: Triển khai bảng định tuyến thể loại và bộ tổng hợp hợp đồng

**Files:**
- Create: `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`
- Create: `webnovel-writer/scripts/data_modules/story_system_engine.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py`
- Modify: `webnovel-writer/references/csv/README.md`
- Modify: `webnovel-writer/references/csv/Môtíp-tình-tiết.csv`

- [ ] **Step 1: Viết test thất bại cho `story_system_engine` trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv

from data_modules.story_system_engine import StorySystemEngine


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def test_story_system_routes_explicit_genre_and_collects_anti_patterns(tmp_path):
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Điều cấm/Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "write|plan",
                "Phân loại": "định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa": "huyền huyễn dòng từ hôn|từ hôn tát mặt",
                "Ý định và từ đồng nghĩa": "Dòng từ hôn|phế vật nghịch tập",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM": "Nén cảm xúc trước, rồi mới bùng nổ trả thưởng.",
                "Tóm tắt cốt lõi": "Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện": "huyền huyễn dòng từ hôn",
                "Tên gọi khác": "Dòng từ hôn|phế vật nghịch tập",
                "Tông truyện cốt lõi": "kìm nén tích lực rồi bùng nổ phản kích",
                "Chiến lược nhịp": "trước nén sau nổ, trong ba chương phải có cú phản đòn đầu tiên",
                "Điều cấm/Độc điểm": "nhịp tát mặt không được thiếu nhát bồi cuối cùng|nhân vật phụ không được lấn át phần trả thưởng của nhân vật chính",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh",
                "Từ khóa mặc định": "từ hôn|tát mặt|phế vật nghịch tập",
            }
        ],
    )

    _write_csv(
        csv_dir / "Môtíp-tình-tiết.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Tên tình tiết", "Cách viết cần tránh"],
        [
            {
                "Mã số": "TR-001",
                "Skill áp dụng": "write",
                "Phân loại": "môtíp tình tiết",
                "Tầng": "bổ sung tri thức",
                "Từ khóa": "từ hôn|tát mặt",
                "Thể loại áp dụng": "Huyền huyễn",
                "Tóm tắt cốt lõi": "Cảnh từ hôn phải cho đủ sỉ nhục và không gian phản đòn",
                "Tên tình tiết": "phản đòn từ hôn",
                "Cách viết cần tránh": "nhân vật chính chưa kịp phản đòn đã bị vai phụ ra tay thay",
            }
        ],
    )

    _write_csv(
        csv_dir / "Điểm-sảng-và-nhịp-truyện.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Lỗi sập nhịp thường gặp", "Loại nhịp"],
        [
            {
                "Mã số": "PA-001",
                "Skill áp dụng": "write",
                "Phân loại": "nhịp truyện",
                "Tầng": "bổ sung tri thức",
                "Từ khóa": "tát mặt|trả thưởng",
                "Thể loại áp dụng": "Huyền huyễn",
                "Tóm tắt cốt lõi": "Trả thưởng bắt buộc phải có nhát bồi",
                "Lỗi sập nhịp thường gặp": "tát mặt kết quá mềm, thiếu nhát bồi cảm xúc cho độc giả",
                "Loại nhịp": "kỳ bùng nổ",
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="huyền huyễn dòng từ hôn", genre=None, chapter=None)

    assert contract["master_setting"]["route"]["primary_genre"] == "huyền huyễn dòng từ hôn"
    assert contract["master_setting"]["master_constraints"]["core_tone"] == "kìm nén tích lực rồi bùng nổ phản kích"
    assert "Quy-tắc-đặt-tên" in contract["master_setting"]["route"]["recommended_base_tables"]
    assert {
        item["text"] for item in contract["anti_patterns"]
    } >= {
        "nhịp tát mặt không được thiếu nhát bồi cuối cùng",
        "nhân vật chính chưa kịp phản đòn đã bị vai phụ ra tay thay",
        "tát mặt kết quá mềm, thiếu nhát bồi cảm xúc cho độc giả",
    }


def test_story_system_falls_back_to_explicit_genre(tmp_path):
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Điều cấm/Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="kìm nén một chút, sau bùng nổ", genre="Ngôn tình hiện đại", chapter=None)

    assert contract["master_setting"]["route"]["primary_genre"] == "Ngôn tình hiện đại"
    assert contract["master_setting"]["route"]["route_source"] == "explicit_genre_fallback"
    assert contract["master_setting"]["route"]["recommended_dynamic_tables"] == ["Môtíp-tình-tiết", "Điểm-sảng-và-nhịp-truyện", "Cách-viết-cảnh"]
```

- [ ] **Step 2: Chạy đèn đỏ, xác nhận thiếu là do bộ tổng hợp chứ không phải do test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.story_system_engine'`

- [ ] **Step 3: Hiện thực `StorySystemEngine` và ánh xạ chuẩn hóa anti-pattern**

```python
# webnovel-writer/scripts/data_modules/story_system_engine.py
from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Dict, List, Optional

from reference_search import search as search_reference

from .story_contracts import merge_anti_patterns


ANTI_PATTERN_SOURCE_FIELDS = {
    "Cách-viết-cảnh": ["Cách viết sai mẫu"],
    "Kỹ-thuật-viết": ["Lỗi thường gặp"],
    "Điểm-sảng-và-nhịp-truyện": ["Lỗi sập nhịp thường gặp"],
    "Nhân-vật-và-quan-hệ": ["Cách viết cần tránh"],
    "Môtíp-tình-tiết": ["Cách viết cần tránh"],
    "Suy-luận-thể-loại-và-tông-truyện": ["Điều cấm/Độc điểm"],
}


class StorySystemEngine:
    def __init__(self, csv_dir: str | Path):
        self.csv_dir = Path(csv_dir)

    def build(self, query: str, genre: Optional[str], chapter: Optional[int]) -> Dict[str, Any]:
        route = self._route(query=query, genre=genre)
        base_context = self._collect_tables(query, route["recommended_base_tables"], genre=route["genre_filter"], top_k=1)
        dynamic_context = self._collect_tables(query, route["recommended_dynamic_tables"], genre=route["genre_filter"], top_k=2)
        source_trace = route["source_trace"] + self._build_source_trace(base_context, dynamic_context)
        anti_patterns = merge_anti_patterns(
            route["route_anti_patterns"],
            self._extract_anti_patterns(base_context),
            self._extract_anti_patterns(dynamic_context),
        )
        return {
            "meta": {"query": query, "chapter": chapter, "explicit_genre": genre or ""},
            "master_setting": {
                "meta": {
                    "schema_version": "story-system/v1",
                    "contract_type": "MASTER_SETTING",
                    "generator_version": "phase1",
                    "query": query,
                },
                "route": route["meta"],
                "master_constraints": {
                    "core_tone": route["core_tone"],
                    "pacing_strategy": route["pacing_strategy"],
                },
                "base_context": base_context,
                "source_trace": source_trace,
                "override_policy": {
                    "locked": ["route.primary_genre", "master_constraints.core_tone"],
                    "append_only": ["anti_patterns"],
                    "override_allowed": [],
                },
            },
            "chapter_brief": (
                {
                    "meta": {
                        "schema_version": "story-system/v1",
                        "contract_type": "CHAPTER_BRIEF",
                        "generator_version": "phase1",
                        "chapter": chapter,
                    },
                    "override_allowed": {
                        "chapter_focus": self._suggest_chapter_focus(query, dynamic_context),
                    },
                    "dynamic_context": dynamic_context,
                    "source_trace": source_trace,
                }
                if chapter is not None
                else None
            ),
            "anti_patterns": anti_patterns,
        }

    def _route(self, query: str, genre: Optional[str]) -> Dict[str, Any]:
        route_rows = self._load_csv_rows("Suy-luận-thể-loại-và-tông-truyện")
        query_text = self._normalize_text(" ".join([query or "", genre or ""]))

        # Thứ tự trúng cố định: trúng từ khóa/từ đồng nghĩa -> lùi về genre tường minh -> lùi về dòng đầu mặc định
        matched = None
        for row in route_rows:
            aliases = self._split_multi_value(row.get("Từ khóa")) + self._split_multi_value(row.get("Ý định và từ đồng nghĩa")) + self._split_multi_value(row.get("Tên gọi khác"))
            if any(alias and alias in query_text for alias in aliases):
                matched = row
                route_source = "keyword_or_alias_match"
                break
        if matched is None and genre:
            matched = self._fallback_row_for_genre(route_rows, genre)
            route_source = "explicit_genre_fallback"
        if matched is None and route_rows:
            matched = route_rows[0]
            route_source = "default_seed_fallback"
        if matched is None:
            return self._empty_route(query=query, genre=genre)

        primary_genre = str(matched.get("Thể loại/Dòng truyện") or genre or "").strip()
        genre_filter = str(matched.get("Thể loại áp dụng") or genre or primary_genre).strip()
        return {
            "meta": {
                "primary_genre": primary_genre,
                "route_source": route_source,
                "genre_filter": genre_filter,
                "recommended_base_tables": self._split_multi_value(matched.get("Bảng tra cơ bản")),
                "recommended_dynamic_tables": self._split_multi_value(matched.get("Bảng tra động")),
            },
            "core_tone": str(matched.get("Tông truyện cốt lõi") or "").strip(),
            "pacing_strategy": str(matched.get("Chiến lược nhịp") or "").strip(),
            "route_anti_patterns": self._extract_route_anti_patterns(matched),
            "recommended_base_tables": self._split_multi_value(matched.get("Bảng tra cơ bản")),
            "recommended_dynamic_tables": self._split_multi_value(matched.get("Bảng tra động")),
            "genre_filter": genre_filter,
            "source_trace": [{"table": "Suy-luận-thể-loại-và-tông-truyện", "id": matched.get("Mã số", ""), "reason": route_source}],
        }

    def _collect_tables(self, query: str, tables: List[str], genre: str, top_k: int) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for table_name in tables:
            result = search_reference(
                csv_dir=self.csv_dir,
                skill="write",
                query=query,
                table=table_name,
                genre=genre,
                max_results=top_k,
            )
            rows.extend(result.get("data", {}).get("results", []))
        return rows

    def _extract_anti_patterns(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        extracted: List[Dict[str, Any]] = []
        for row in rows:
            table_name = str(row.get("_table") or "")
            for field_name in ANTI_PATTERN_SOURCE_FIELDS.get(table_name, []):
                for text in self._split_multi_value(row.get(field_name)):
                    extracted.append({"text": text, "source_table": table_name, "source_id": row.get("Mã số", "")})
        return extracted

    def _suggest_chapter_focus(self, query: str, dynamic_rows: List[Dict[str, Any]]) -> str:
        for row in dynamic_rows:
            summary = str(row.get("Tóm tắt cốt lõi") or "").strip()
            if summary:
                return summary
        return query

    def _build_source_trace(self, *groups: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        trace: List[Dict[str, Any]] = []
        for group in groups:
            for row in group:
                trace.append(
                    {
                        "table": row.get("_table", ""),
                        "id": row.get("Mã số", ""),
                        "summary": row.get("Tóm tắt cốt lõi", ""),
                    }
                )
        return trace

    def _load_csv_rows(self, table_name: str) -> List[Dict[str, Any]]:
        csv_path = self.csv_dir / f"{table_name}.csv"
        if not csv_path.is_file():
            return []
        with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def _normalize_text(self, text: str) -> str:
        return str(text or "").strip().lower()

    def _split_multi_value(self, raw: Any) -> List[str]:
        return [item.strip() for item in str(raw or "").split("|") if item.strip()]

    def _fallback_row_for_genre(self, rows: List[Dict[str, Any]], genre: str) -> Dict[str, Any] | None:
        genre = str(genre or "").strip()
        for row in rows:
            if genre and genre in self._split_multi_value(row.get("Thể loại áp dụng")):
                return row
        return None

    def _extract_route_anti_patterns(self, row: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {"text": text, "source_table": "Suy-luận-thể-loại-và-tông-truyện", "source_id": row.get("Mã số", "")}
            for text in self._split_multi_value(row.get("Điều cấm/Độc điểm"))
        ]

    def _empty_route(self, query: str, genre: Optional[str]) -> Dict[str, Any]:
        fallback_genre = str(genre or "chưa trúng thể loại").strip()
        return {
            "meta": {
                "primary_genre": fallback_genre,
                "route_source": "empty_csv_fallback",
                "genre_filter": fallback_genre,
                "recommended_base_tables": ["Quy-tắc-đặt-tên", "Nhân-vật-và-quan-hệ"],
                "recommended_dynamic_tables": ["Môtíp-tình-tiết", "Điểm-sảng-và-nhịp-truyện", "Cách-viết-cảnh"],
            },
            "core_tone": "",
            "pacing_strategy": "",
            "route_anti_patterns": [],
            "recommended_base_tables": ["Quy-tắc-đặt-tên", "Nhân-vật-và-quan-hệ"],
            "recommended_dynamic_tables": ["Môtíp-tình-tiết", "Điểm-sảng-và-nhịp-truyện", "Cách-viết-cảnh"],
            "genre_filter": fallback_genre,
            "source_trace": [{"table": "Suy-luận-thể-loại-và-tông-truyện", "id": "", "reason": f"empty_route_for:{query}"}],
        }
```

Ở đây ràng buộc rõ chiến lược test:

- Đưa thẳng `tmp_path / csv` cho `reference_search.search()`
- Không cần monkeypatch hàm tìm kiếm
- Nếu về sau chữ ký `reference_search.search()` thay đổi, ưu tiên đồng bộ lớp bọc của bộ tổng hợp ở đây, không lách giao diện thật ở tầng test

- [ ] **Step 4: Triển khai dữ liệu CSV thật và tài liệu trường**

`Suy-luận-thể-loại-và-tông-truyện.csv` trước hết nhập tay ít nhất 3 dòng dữ liệu hạt giống, phủ:

```csv
Mã số,Skill áp dụng,Phân loại,Tầng,Từ khóa,Ý định và từ đồng nghĩa,Thể loại áp dụng,Chỉ dẫn cho LLM,Tóm tắt cốt lõi,Triển khai chi tiết,Thể loại/Dòng truyện,Tên gọi khác,Tông truyện cốt lõi,Chiến lược nhịp,Mẫu xung đột chính,Điểm sảng bắt buộc,Điều cấm/Độc điểm,Bảng tra cơ bản,Bảng tra động,Trọng số bảng cơ bản,Trọng số bảng động,Từ khóa mặc định
GR-001,write|plan,định tuyến thể loại,bổ sung tri thức,huyền huyễn dòng từ hôn|từ hôn tát mặt,Dòng từ hôn|phế vật nghịch tập,Huyền huyễn,"Trước nén sau nổ, cú phản đòn đầu phải có phản lực từ sỉ nhục",Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh,,huyền huyễn dòng từ hôn,Dòng từ hôn|phế vật nghịch tập,kìm nén tích lực rồi bùng nổ phản kích,"trước nén sau nổ, trong ba chương phải có cú phản đòn đầu tiên",sỉ nhục từ hôn→tranh đoạt tài nguyên→phản sát tại chỗ,phản đòn trước đám đông|lật ngược thân phận,nhịp tát mặt không được thiếu nhát bồi cuối cùng|nhân vật phụ không được lấn át phần trả thưởng của nhân vật chính,Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập,Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh,Quy-tắc-đặt-tên:1.0|Nhân-vật-và-quan-hệ:0.9,Môtíp-tình-tiết:1.0|Điểm-sảng-và-nhịp-truyện:0.9,từ hôn|tát mặt|phế vật nghịch tập
GR-002,write|plan,định tuyến thể loại,bổ sung tri thức,vườn thú quy tắc|phó bản quái đàm,quy tắc quái đàm|quy tắc sở thú,Huyền nghi|Light novel,"Dựng cứng quy tắc trước, cái giá bắt buộc phải trả",Vườn thú quy tắc nặng ở áp lực quy tắc và cái giá thử sai,,vườn thú quy tắc,quy tắc quái đàm|quy tắc sở thú,áp lực quỷ dị và quan sát lạnh,mỗi chương ít nhất một lần kiểm chứng quy tắc hoặc hậu quả phán đoán sai,quy tắc vào vườn→thử sai hy sinh→phát hiện quy tắc ẩn,đảo ngược quy tắc|trả giá cho sai lầm,giải thích quy tắc quá nhiều|hệ thống tiết lộ chân tướng quá sớm,Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ,Môtíp-tình-tiết|Cách-viết-cảnh|Kỹ-thuật-viết,Quy-tắc-đặt-tên:0.7|Nhân-vật-và-quan-hệ:0.8,Cách-viết-cảnh:1.0|Kỹ-thuật-viết:0.9,quy tắc|sở thú|phó bản
GR-003,write|plan,định tuyến thể loại,bổ sung tri thức,trước nén sau nổ|lật kèo về sau,nén một chút sau bùng nổ|đầu uất ức sau lật kèo,Ngôn tình hiện đại|Đô thị,"Kìm nén không được phí công, phải gắn với tài sản trả thưởng về sau",Tuyến trước nén sau nổ cần liên tục tích thế năng phản kích,,trước nén sau nổ,trước uất sau nổ|lật kèo về sau,bùng nổ tập trung sau khi bị dồn ép liên tục,cứ 2-3 chương phải bồi một tín hiệu phản kháng nhìn thấy được,tích lũy dồn ép→phán sai rồi phản công→trả thưởng cảm xúc tổng,điểm nổ cảm xúc|đảo ngược thân phận,kìm nén không có lợi ích|uất ức toàn nhờ lời dẫn nói cứng,Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Kỹ-thuật-viết,Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh|Môtíp-tình-tiết,Kỹ-thuật-viết:0.9|Nhân-vật-và-quan-hệ:0.8,Điểm-sảng-và-nhịp-truyện:1.0|Cách-viết-cảnh:0.8,kìm nén|lật kèo|phản kích
```

Đồng thời thêm cột `Cách viết cần tránh` cho `Môtíp-tình-tiết.csv`, và bổ sung vào `references/csv/README.md`:

```markdown
### Suy-luận-thể-loại-và-tông-truyện.csv

| Tên cột | Giải thích |
|------|------|
| `Thể loại/Dòng truyện` | Nhãn chính của định tuyến |
| `Tên gọi khác` | Từ đồng nghĩa / tiếng lóng nền tảng |
| `Tông truyện cốt lõi` | Nền cảm xúc toàn cục |
| `Chiến lược nhịp` | Nhịp mở đầu và trả thưởng |
| `Điều cấm/Độc điểm` | Lằn ranh đỏ tuyệt đối cấp thể loại |
| `Bảng tra cơ bản` | Các bảng tra cơ bản mặc định |
| `Bảng tra động` | Các bảng tra động mặc định |
```

- [ ] **Step 5: Chạy lại test, xác nhận hợp đồng định tuyến + tổng hợp đã xanh**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv \
        webnovel-writer/references/csv/Môtíp-tình-tiết.csv \
        webnovel-writer/references/csv/README.md \
        webnovel-writer/scripts/data_modules/story_system_engine.py \
        webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py
git commit -m "feat: add genre routing csv and story system engine"
```

---

## Task 3: Hiện thực lưu bền `.story-system` và nối vào CLI thống nhất

**Files:**
- Create: `webnovel-writer/scripts/story_system.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py`
- Modify: `webnovel-writer/scripts/data_modules/story_contracts.py`
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`

- [ ] **Step 1: Viết test thất bại cho `--persist` và chuyển tiếp qua CLI thống nhất trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
import sys


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def test_story_system_persist_writes_master_chapter_and_anti_patterns(tmp_path, monkeypatch):
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Điều cấm/Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "write",
                "Phân loại": "định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa": "huyền huyễn dòng từ hôn",
                "Ý định và từ đồng nghĩa": "Dòng từ hôn",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM": "trước nén sau nổ",
                "Tóm tắt cốt lõi": "mở đầu bằng từ hôn",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện": "huyền huyễn dòng từ hôn",
                "Tên gọi khác": "Dòng từ hôn",
                "Tông truyện cốt lõi": "trước nén sau nổ",
                "Chiến lược nhịp": "phản đòn trong ba chương",
                "Điều cấm/Độc điểm": "tát mặt không được kết mềm",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên",
                "Bảng tra động": "Môtíp-tình-tiết",
                "Từ khóa mặc định": "từ hôn|tát mặt",
            }
        ],
    )
    _write_csv(csv_dir / "Quy-tắc-đặt-tên.csv", ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"], [])
    _write_csv(csv_dir / "Môtíp-tình-tiết.csv", ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Cách viết cần tránh"], [])

    from story_system import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "story_system",
            "huyền huyễn dòng từ hôn",
            "--project-root",
            str(project_root),
            "--chapter",
            "1",
            "--persist",
            "--csv-dir",
            str(csv_dir),
            "--format",
            "both",
        ],
    )
    main()

    story_root = project_root / ".story-system"
    assert (story_root / "MASTER_SETTING.json").is_file()
    assert (story_root / "MASTER_SETTING.md").is_file()
    assert (story_root / "anti_patterns.json").is_file()
    assert (story_root / "chapters" / "chapter_001.json").is_file()
    assert (story_root / "chapters" / "chapter_001.md").is_file()

    payload = json.loads((story_root / "MASTER_SETTING.json").read_text(encoding="utf-8"))
    assert payload["route"]["primary_genre"] == "huyền huyễn dòng từ hôn"


def test_markdown_writer_preserves_manual_notes_outside_markers(tmp_path):
    from data_modules.story_contracts import write_marked_markdown

    target = tmp_path / "MASTER_SETTING.md"
    target.write_text(
        "# Ghi chú thủ công\nchú thích thủ công\n<!-- STORY-SYSTEM:BEGIN -->\nnội dung cũ\n<!-- STORY-SYSTEM:END -->\n",
        encoding="utf-8",
    )

    write_marked_markdown(target, "## Auto\nnội dung mới\n")

    text = target.read_text(encoding="utf-8")
    assert "# Ghi chú thủ công" in text
    assert "chú thích thủ công" in text
    assert "## Auto" in text
    assert "nội dung cũ" not in text
```

Thêm vào `test_webnovel_unified_cli.py`:

```python
def test_webnovel_story_system_forwards_with_resolved_project_root(monkeypatch, tmp_path):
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
    monkeypatch.setattr(sys, "argv", ["webnovel", "--project-root", str(project_root), "story-system", "huyền huyễn dòng từ hôn"])

    cli.main()

    assert called["script_name"] == "story_system.py"
    assert called["argv"][:2] == ["--project-root", str(project_root.resolve())]
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py -q --no-cov`

Expected: thất bại vì `No module named 'story_system'` hoặc `write_marked_markdown` chưa hiện thực

- [ ] **Step 3: Hiện thực bộ ghi lưu bền và CLI `story_system.py`**

Bổ sung hàm lưu bền vào `story_contracts.py`. Ở đây nêu rõ một ranh giới: **mỗi tệp `.md` chỉ được có một cặp marker `<!-- STORY-SYSTEM:BEGIN/END -->`**; phát hiện nhiều cặp thì ném thẳng `ValueError`, tránh từ Phase 2 trở đi còn sót phần ghi đè cục bộ.

```python
def write_marked_markdown(path: Path, generated_block: str) -> None:
    wrapped = f"{MARKER_BEGIN}\n{generated_block.rstrip()}\n{MARKER_END}\n"
    if path.exists():
        current = path.read_text(encoding="utf-8")
        if current.count(MARKER_BEGIN) > 1 or current.count(MARKER_END) > 1:
            raise ValueError(f"{path} contains multiple STORY-SYSTEM markers")
        if MARKER_BEGIN in current and MARKER_END in current:
            before, _, rest = current.partition(MARKER_BEGIN)
            _, _, after = rest.partition(MARKER_END)
            path.write_text(f"{before}{wrapped}{after.lstrip()}", encoding="utf-8")
            return
    path.write_text(wrapped, encoding="utf-8")


def render_master_markdown(master_payload: dict) -> str:
    route = master_payload.get("route") or {}
    constraints = master_payload.get("master_constraints") or {}
    return "\n".join(
        [
            "# MASTER_SETTING",
            f"- Thể loại: {route.get('primary_genre', '')}",
            f"- Tông truyện: {constraints.get('core_tone', '')}",
            f"- Nhịp: {constraints.get('pacing_strategy', '')}",
        ]
    )


def render_anti_patterns_markdown(anti_patterns: list[dict]) -> str:
    lines = ["# ANTI_PATTERNS"]
    for row in anti_patterns:
        lines.append(f"- {row.get('text', '')}")
    return "\n".join(lines)


def render_chapter_markdown(chapter_payload: dict) -> str:
    focus = (chapter_payload.get("override_allowed") or {}).get("chapter_focus", "")
    return "\n".join(
        [
            f"# CHAPTER_{int(chapter_payload['meta']['chapter']):03d}",
            f"- Tiêu điểm chương: {focus}",
        ]
    )


def persist_story_seed(project_root: Path, master_payload: dict, chapter_payload: dict | None, anti_patterns: list[dict]) -> None:
    paths = StoryContractPaths.from_project_root(project_root)
    paths.root.mkdir(parents=True, exist_ok=True)
    paths.chapters_dir.mkdir(parents=True, exist_ok=True)
    write_json(paths.master_json, master_payload)
    write_json(paths.anti_patterns_json, anti_patterns)
    write_marked_markdown(paths.master_json.with_suffix(".md"), render_master_markdown(master_payload))
    write_marked_markdown(paths.anti_patterns_json.with_suffix(".md"), render_anti_patterns_markdown(anti_patterns))
    if chapter_payload is not None:
        chapter_num = int(chapter_payload["meta"]["chapter"])
        write_json(paths.chapter_json(chapter_num), chapter_payload)
        write_marked_markdown(paths.chapter_json(chapter_num).with_suffix(".md"), render_chapter_markdown(chapter_payload))
```

Cửa vào CLI mới:

```python
# webnovel-writer/scripts/story_system.py
def main() -> None:
    parser = argparse.ArgumentParser(description="Bộ tổng hợp Story System")
    parser.add_argument("query", help="Mô tả thể loại hoặc ý định hiện tại")
    parser.add_argument("--project-root", help="Thư mục gốc dự án truyện hoặc thư mục gốc workspace")
    parser.add_argument("--genre", default="", help="Thể loại tường minh")
    parser.add_argument("--chapter", type=int, default=0, help="Số chương")
    parser.add_argument("--persist", action="store_true", help="Ghi vào PROJECT_ROOT/.story-system/")
    parser.add_argument("--format", choices=["json", "markdown", "both"], default="json")
    parser.add_argument("--csv-dir", default="", help="Ghi đè thư mục CSV khi kiểm thử")
    args = parser.parse_args()

    project_root = resolve_project_root(args.project_root) if args.project_root else resolve_project_root()
    csv_dir = Path(args.csv_dir) if args.csv_dir else Path(__file__).resolve().parent.parent / "references" / "csv"

    engine = StorySystemEngine(csv_dir=csv_dir)
    payload = engine.build(query=args.query, genre=args.genre or None, chapter=args.chapter or None)
    if args.persist:
        persist_story_seed(project_root, payload["master_setting"], payload.get("chapter_brief"), payload["anti_patterns"])
```

- [ ] **Step 4: Gắn `story-system` vào CLI thống nhất `webnovel.py`**

```python
# webnovel-writer/scripts/data_modules/webnovel.py
p_story_system = sub.add_parser("story-system", help="chuyển tiếp tới story_system.py")
p_story_system.add_argument("args", nargs=argparse.REMAINDER)

# Nhánh định tuyến trong main()
elif args.tool == "story-system":
    forward_args = ["--project-root", str(project_root), *(_strip_project_root_args(args.args))]
    raise SystemExit(_run_script("story_system.py", forward_args))
```

- [ ] **Step 5: Chạy lại test, xác nhận hợp đồng lưu bền và CLI đã xanh**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/story_system.py \
        webnovel-writer/scripts/data_modules/story_contracts.py \
        webnovel-writer/scripts/data_modules/webnovel.py \
        webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py \
        webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py
git commit -m "feat: persist story system seed contracts and expose unified cli"
```

---

## Task 4: Nối hạt giống hợp đồng vào `context_manager` và `extract_chapter_context`

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/context_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`
- Modify: `webnovel-writer/scripts/extract_chapter_context.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`

- [ ] **Step 1: Viết test thất bại cho cửa đọc hợp đồng trước**

Thêm vào `test_context_manager.py`:

```python
def test_context_manager_includes_story_contract_section_before_genre_profile(temp_project):
    state = {
        "genre": "Huyền huyễn",
        "protagonist_state": {"name": "Tiêu Viêm"},
        "chapter_meta": {},
        "disambiguation_warnings": [],
        "disambiguation_pending": [],
    }
    temp_project.state_file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

    story_root = temp_project.project_root / ".story-system"
    (story_root / "chapters").mkdir(parents=True, exist_ok=True)
    (story_root / "MASTER_SETTING.json").write_text(
        json.dumps(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING", "query": "huyền huyễn dòng từ hôn"},
                "route": {"primary_genre": "huyền huyễn dòng từ hôn"},
                "master_constraints": {"core_tone": "trước nén sau nổ"},
                "base_context": [],
                "source_trace": [],
                "override_policy": {"locked": ["route.primary_genre"], "append_only": ["anti_patterns"], "override_allowed": []},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (story_root / "anti_patterns.json").write_text(
        json.dumps([{"text": "tát mặt không được kết mềm"}], ensure_ascii=False),
        encoding="utf-8",
    )
    (story_root / "chapters" / "chapter_001.json").write_text(
        json.dumps(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "CHAPTER_BRIEF", "chapter": 1},
                "override_allowed": {"chapter_focus": "phản đòn tại lễ từ hôn"},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    payload = ContextManager(temp_project).build_context(1, use_snapshot=False, save_snapshot=False)

    assert "story_contract" in payload["sections"]
    assert payload["sections"]["story_contract"]["content"]["route"]["primary_genre"] == "huyền huyễn dòng từ hôn"
    assert payload["sections"]["story_contract"]["content"]["chapter_brief"]["override_allowed"]["chapter_focus"] == "phản đòn tại lễ từ hôn"
    assert ContextManager.SECTION_ORDER.index("story_contract") < ContextManager.SECTION_ORDER.index("genre_profile")
```

Thêm vào `test_extract_chapter_context.py`:

```python
def test_build_chapter_context_payload_includes_story_contract(tmp_path):
    from extract_chapter_context import build_chapter_context_payload

    project_root = tmp_path
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text(
        json.dumps({"protagonist_state": {}, "chapter_meta": {}}, ensure_ascii=False),
        encoding="utf-8",
    )
    story_root = project_root / ".story-system"
    (story_root / "chapters").mkdir(parents=True, exist_ok=True)
    (story_root / "MASTER_SETTING.json").write_text(
        json.dumps({"route": {"primary_genre": "vườn thú quy tắc"}}, ensure_ascii=False),
        encoding="utf-8",
    )
    (story_root / "anti_patterns.json").write_text(
        json.dumps([{"text": "đừng giải thích chân tướng quá sớm"}], ensure_ascii=False),
        encoding="utf-8",
    )
    (story_root / "chapters" / "chapter_001.json").write_text(
        json.dumps({"override_allowed": {"chapter_focus": "nội quy du khách được kích hoạt lần đầu"}}, ensure_ascii=False),
        encoding="utf-8",
    )

    payload = build_chapter_context_payload(project_root, 1)

    assert payload["story_contract"]["route"]["primary_genre"] == "vườn thú quy tắc"
    assert payload["story_contract"]["anti_patterns"][0]["text"] == "đừng giải thích chân tướng quá sớm"
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_context_manager.py webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov`

Expected: section / trường payload `story_contract` không tồn tại

- [ ] **Step 3: Thêm việc nạp hợp đồng và chèn section vào `context_manager.py`**

```python
# webnovel-writer/scripts/data_modules/context_manager.py
SECTION_ORDER = [
    "core",
    "story_contract",
    "scene",
    "global",
    "reader_signal",
    "genre_profile",
    "writing_guidance",
    "plot_structure",
    "story_skeleton",
    "memory",
    "long_term_memory",
    "preferences",
    "alerts",
]

def _load_story_contract(self, chapter: int) -> Dict[str, Any]:
    paths = StoryContractPaths.from_project_root(self.config.project_root)
    master = read_json_if_exists(paths.master_json)
    chapter_payload = read_json_if_exists(paths.chapter_json(chapter))
    anti_patterns = read_json_if_exists(paths.anti_patterns_json) or []
    if not master and not chapter_payload and not anti_patterns:
        return {}
    return {
        "master_setting": master,
        "chapter_brief": chapter_payload,
        "route": (master or {}).get("route", {}),
        "master_constraints": (master or {}).get("master_constraints", {}),
        "anti_patterns": anti_patterns,
    }

# Chèn khi _build_pack() lắp ráp pack:
story_contract = self._load_story_contract(chapter)
pack = {
    "meta": {"chapter": chapter},
    "core": core,
    "scene": scene,
    "global": global_ctx,
    "reader_signal": reader_signal,
    "genre_profile": genre_profile,
    "writing_guidance": writing_guidance,
    "plot_structure": plot_structure,
    "story_skeleton": story_skeleton,
    "memory": memory_ctx,
    "long_term_memory": long_term_memory,
    "preferences": preferences,
    "alerts": alerts,
}
if story_contract:
    pack["story_contract"] = story_contract
```

- [ ] **Step 4: Đưa `story_contract` ra trong `extract_chapter_context.py`**

```python
# webnovel-writer/scripts/extract_chapter_context.py
def _load_contract_context(project_root: Path, chapter_num: int) -> Dict[str, Any]:
    manager = ContextManager(get_config(project_root))
    payload = manager.build_context(chapter_num, use_snapshot=False, save_snapshot=False)
    sections = payload.get("sections") or {}
    return {
        "reader_signal": (sections.get("reader_signal") or {}).get("content", {}),
        "genre_profile": (sections.get("genre_profile") or {}).get("content", {}),
        "story_contract": (sections.get("story_contract") or {}).get("content", {}),
        "writing_guidance": (sections.get("writing_guidance") or {}).get("content", {}),
        "plot_structure": (sections.get("plot_structure") or {}).get("content", {}),
        "long_term_memory": (sections.get("long_term_memory") or {}).get("content", {}),
    }
```

Phần kết xuất văn bản thêm một mục gọn:

```python
story_contract = payload.get("story_contract") or {}
if story_contract:
    lines.append("## Story Contract")
    route = story_contract.get("route") or {}
    if route.get("primary_genre"):
        lines.append(f"- Thể loại định tuyến chính: {route['primary_genre']}")
    anti_patterns = story_contract.get("anti_patterns") or []
    for row in anti_patterns[:5]:
        lines.append(f"- Lằn ranh đỏ: {row.get('text')}")
```

- [ ] **Step 5: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_context_manager.py webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/context_manager.py \
        webnovel-writer/scripts/data_modules/tests/test_context_manager.py \
        webnovel-writer/scripts/extract_chapter_context.py \
        webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
git commit -m "feat: load story contract seed into context assembly"
```

---

## Task 5: Cập nhật tài liệu kiến trúc, tài liệu lệnh và kiểm chứng hồi quy

**Files:**
- Create: `docs/architecture/story-system-phase1.md`
- Modify: `README.md`
- Modify: `docs/architecture/overview.md`
- Modify: `docs/guides/commands.md`
- Modify: `docs/superpowers/README.md`

- [ ] **Step 1: Tạo tài liệu kiến trúc Phase 1**

`docs/architecture/story-system-phase1.md` ít nhất phải viết rõ bốn đoạn sau, tránh việc mã Phase 1 lên sóng rồi lại thành "quy ước ngầm":

```markdown
# Story System Phase 1

## Nguồn sự thật JSON
- `PROJECT_ROOT/.story-system/MASTER_SETTING.json`
- `PROJECT_ROOT/.story-system/anti_patterns.json`
- `PROJECT_ROOT/.story-system/chapters/chapter_XXX.json`

## Quy tắc ghi đè
- `locked`: chapter không được ghi đè
- `append_only`: chapter chỉ được bổ sung
- `override_allowed`: chapter được ghi đè cục bộ

## Thứ tự đọc lúc chạy
1. chapter brief
2. master setting
3. anti-patterns
4. genre profile fallback

## Ranh giới chuyển đổi
- Phase 1 không đưa vào `VOLUME_BRIEF`
- Phase 1 không viết lại mạch chính ghi ngược sau khi viết
- `genre-profiles.md` tiếp tục giữ làm tầng lùi
```

- [ ] **Step 2: Cập nhật tài liệu lệnh và tài liệu tổng quan**

Thêm vào `docs/guides/commands.md`:

````markdown
## Story System（Phase 1）

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" \
  --project-root "<WORKSPACE_ROOT>" \
  story-system "huyền huyễn dòng từ hôn" --chapter 1 --persist --format both
```

Giải thích:
- `--project-root` cho phép truyền gốc workspace hoặc gốc dự án truyện
- Vị trí ghi thật luôn là `PROJECT_ROOT/.story-system/`
- `*.json` là nguồn sự thật, `*.md` là góc nhìn projection
````

Bổ sung một dòng giải thích Phase 1 vào `README.md` và `docs/architecture/overview.md`:

```markdown
- Story System Phase 1: thêm tầng hạt giống hợp đồng tối thiểu (`MASTER_SETTING` / `chapter_XXX` / `anti_patterns`),
  làm tầng đầu vào hợp đồng đi trước của `context_manager`.
```

- [ ] **Step 3: Cập nhật dẫn đường `docs/superpowers/README.md`**

```markdown
- [`plans/2026-04-12-story-system-phase1-contract-seed.md`](./plans/2026-04-12-story-system-phase1-contract-seed.md): kế hoạch thực hiện Story System Phase 1, tầng hạt giống hợp đồng
```

- [ ] **Step 4: Chạy bộ test mục tiêu của Phase 1**

Run:

```bash
python -m pytest \
  webnovel-writer/scripts/data_modules/tests/test_story_contracts.py \
  webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py \
  webnovel-writer/scripts/data_modules/tests/test_story_system_cli.py \
  webnovel-writer/scripts/data_modules/tests/test_context_manager.py \
  webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py \
  webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
  -q --no-cov
```

Expected: đạt hết

- [ ] **Step 5: Chạy hồi quy `reference_search.py`, chứng minh không phá primitive tầng dưới**

Run: `python -m pytest webnovel-writer/scripts/tests/test_reference_search.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit cuối**

```bash
git add README.md \
        docs/architecture/story-system-phase1.md \
        docs/architecture/overview.md \
        docs/guides/commands.md \
        docs/superpowers/README.md
git commit -m "docs: document story system phase1 contract seed layer"
```

---

## Spec Coverage Check

Kế hoạch này phủ `2026-04-12-story-system-evolution-spec.md` như sau:

- `13.2 Phase 1: tầng hạt giống hợp đồng`
  - `Suy-luận-thể-loại-và-tông-truyện.csv`: Task 2
  - `MASTER_SETTING` tối thiểu: Task 3
  - `CHAPTER_BRIEF` tối thiểu: Task 3
  - `anti_patterns.json`：Task 3
  - `context_manager` đọc hợp đồng: Task 4

- `14.1 / 14.1.1 Ràng buộc phân giải đường dẫn`
  - `PROJECT_ROOT/.story-system`：Task 1 / Task 3
  - `resolve_project_root(args.project_root)` được chèn qua unified CLI: Task 3

- `15.3 Kết luận giai đoạn hiện tại`
  - Giữ hai hệ CSV + MD, không chuyển đổi tự động: Task 2

- `17.1 Yêu cầu cập nhật tài liệu`
  - Tài liệu schema hợp đồng / thư mục / quy trình chạy / giải thích chuyển đổi: Task 5

- `19. Đề nghị thực hiện`
  - Nêu rõ làm tầng hạt giống hợp đồng trước, không làm sớm `CHAPTER_COMMIT` hay event log: toàn phạm vi kế hoạch

---

## Placeholder Scan

Đã tránh các cách viết giữ chỗ sau:

- Không dùng "TODO / TBD / bổ sung sau"
- Không biến "viết test" thành khẩu hiệu rỗng, đều đưa khung test
- Không viết việc cập nhật tài liệu thành một câu "đồng bộ cập nhật tài liệu", mà nêu rõ tệp đích
- Không trộn nội dung Phase 2-4 vào nhiệm vụ thực hiện Phase 1

---

## Next Plan

Phase 1 hoàn thành và ổn định rồi mới vào kế hoạch kế tiếp:

1. `Phase 2 Contract-First Runtime`: `VOLUME_BRIEF`, `REVIEW_CONTRACT`, vùng cấm trước khi viết, diff thực hiện
2. `Phase 3 Chapter Commit Chain`: `CHAPTER_COMMIT`, ngữ nghĩa accepted/rejected, projection writers
3. `Phase 4 Event Log + Override Ledger`：canonical event log、`contract_override` / `amend_proposal`
