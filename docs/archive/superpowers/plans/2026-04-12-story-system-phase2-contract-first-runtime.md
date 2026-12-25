# Story System Phase 2 Contract-First Runtime Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** trên nền tầng hạt giống hợp đồng Phase 1, triển khai `VOLUME_BRIEF`, `REVIEW_CONTRACT`, vùng cấm và miền khử nhập nhằng trước khi viết, diff thực hiện dàn ý, pack contract-first của `context_manager`, để quy hoạch/viết/thẩm định mặc định tiêu dùng hợp đồng trước chứ không ráp tư liệu tạm.

**Architecture:** lấy `.story-system/*.json` làm nguồn sự thật hợp đồng duy nhất, trên nền `MASTER_SETTING / CHAPTER_BRIEF / anti_patterns` của Phase 1 thêm hợp đồng cấp quyển và cấp thẩm định, đồng thời tách kết quả tổng hợp phẳng của Phase 1 thành họ hợp đồng có schema. Lúc chạy tuân thủ thứ tự ưu tiên cố định `chapter -> volume -> master -> old profile/reference fallback`; ở giai đoạn này Markdown lùi thành sản phẩm kết xuất chỉ đọc của JSON.

**Tech Stack:** Python 3.13, Pydantic, argparse, pytest, unified CLI `webnovel.py`, Markdown + JSON contract artifacts

**Spec:** `docs/superpowers/specs/2026-04-12-story-system-evolution-spec.md`

**Companion Specs:** `docs/superpowers/specs/2026-04-12-webnovel-story-intelligence-system-spec.md`, `docs/superpowers/plans/2026-04-12-story-system-phase1-contract-seed.md`

---

## Scope Split

Kế hoạch này chỉ phủ Phase 2:

1. `VOLUME_BRIEF`
2. `REVIEW_CONTRACT`
3. Vùng cấm và miền khử nhập nhằng trước khi viết
4. Diff thực hiện dàn ý
5. `context_manager` contract-first pack

Nêu rõ không làm:

- Không đưa vào `CHAPTER_COMMIT`
- Không đổi việc ghi ngược sau khi viết sang dẫn dắt bằng commit
- Không lập canonical event log
- Không làm việc mở rộng và chuyển đổi override ledger

Tiêu chuẩn kết thúc của giai đoạn này:

1. `MASTER / VOLUME / CHAPTER / REVIEW` đều có schema JSON ổn định
2. `context_manager` xuất được pack theo thứ tự ưu tiên hợp đồng
3. Trước khi viết sinh được `prewrite_validation` và `fulfillment_seed`
4. Thứ tự đọc mặc định của `webnovel-plan` / `webnovel-write` / `webnovel-review` đã chuyển sang ưu tiên hợp đồng
5. `genre-profiles.md` và reference cũ chỉ làm fallback, không còn đứng ngang hàng làm nguồn sự thật để hệ thống phán đoán

Việc cập nhật tài liệu dùng tiếp mục `Story System` đã lập ở Phase 1:

- Phase 2 chỉ thêm `contract-first runtime`, `VOLUME_BRIEF`, `REVIEW_CONTRACT`
- Không viết lại cấu trúc tổng thể của `README.md / overview.md / commands.md`

---

## File Structure

### Các tệp cần tạo

- `webnovel-writer/scripts/data_modules/story_contract_schema.py`
- `webnovel-writer/scripts/data_modules/runtime_contract_builder.py`
- `webnovel-writer/scripts/data_modules/prewrite_validator.py`
- `webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py`
- `webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py`
- `webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py`
- `docs/architecture/story-system-phase2.md`

### Các tệp cần sửa

- `webnovel-writer/scripts/data_modules/story_contracts.py`
- `webnovel-writer/scripts/data_modules/story_system_engine.py`
- `webnovel-writer/scripts/story_system.py`
- `webnovel-writer/scripts/data_modules/context_manager.py`
- `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`
- `webnovel-writer/scripts/extract_chapter_context.py`
- `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`
- `webnovel-writer/scripts/chapter_outline_loader.py`
- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- `webnovel-writer/skills/webnovel-plan/SKILL.md`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/skills/webnovel-review/SKILL.md`
- `README.md`
- `docs/architecture/overview.md`
- `docs/guides/commands.md`
- `docs/superpowers/README.md`

### Trách nhiệm từng tệp

- `story_contract_schema.py`: schema Pydantic và siêu dữ liệu phiên bản của `MASTER_SETTING / VOLUME_BRIEF / CHAPTER_BRIEF / REVIEW_CONTRACT`
- `runtime_contract_builder.py`: từ seed Phase 1, phạm vi quyển, cấu trúc dàn ý, plot structure sinh `VOLUME_BRIEF` và `REVIEW_CONTRACT`
- `prewrite_validator.py`: kiểm tra vùng cấm trước khi viết, dựng miền khử nhập nhằng, sinh seed thực hiện và danh sách must-check
- `story_contracts.py`: thêm đường dẫn `volumes/`, `reviews/`, ghi nguồn sự thật JSON, dựng lại Markdown chỉ đọc
- `context_manager.py`: lấy contract-first pack làm thứ tự lắp ráp mặc định
- `skills/*/SKILL.md`: chuyển cửa vào lúc chạy sang sinh/đọc hợp đồng trước, rồi mới viết hoặc thẩm định

---

## Task 1: Lập schema hợp đồng Phase 2 và mở rộng thư mục

**Files:**
- Create: `webnovel-writer/scripts/data_modules/story_contract_schema.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py`
- Modify: `webnovel-writer/scripts/data_modules/story_contracts.py`

- [ ] **Step 1: Viết test schema thất bại trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pytest

from data_modules.story_contract_schema import ChapterBrief, MasterSetting, ReviewContract, VolumeBrief


def test_master_setting_and_chapter_brief_accept_phase1_seed_shape():
    master = MasterSetting.model_validate(
        {
            "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING"},
            "route": {"primary_genre": "huyền huyễn dòng từ hôn"},
            "master_constraints": {"core_tone": "trước nén sau nổ", "pacing_strategy": "cú phản đòn đầu tiên trong ba chương"},
            "base_context": [],
            "source_trace": [],
            "override_policy": {"locked": ["route.primary_genre"], "append_only": ["anti_patterns"], "override_allowed": []},
        }
    )
    chapter = ChapterBrief.model_validate(
        {
            "meta": {"schema_version": "story-system/v1", "contract_type": "CHAPTER_BRIEF"},
            "override_allowed": {"chapter_focus": "phản đòn tại lễ từ hôn"},
            "dynamic_context": [],
            "source_trace": [],
        }
    )
    assert master.route["primary_genre"] == "huyền huyễn dòng từ hôn"
    assert chapter.override_allowed["chapter_focus"] == "phản đòn tại lễ từ hôn"


def test_volume_brief_requires_selected_fields():
    payload = {
        "meta": {"schema_version": "story-system/v1", "contract_type": "VOLUME_BRIEF"},
        "volume_goal": {"summary": "quyển một đứng vững gót chân"},
        "selected_tropes": ["phản đòn từ hôn"],
        "selected_pacing": {"wave": "nén rồi nổ"},
        "selected_scenes": ["đại sảnh tông môn", "tranh đoạt tài nguyên"],
        "anti_patterns": ["vai phụ cướp phần trả thưởng của nhân vật chính"],
        "system_constraints": ["bàn tay vàng mỗi ngày giới hạn một lần"],
        "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
    }
    model = VolumeBrief.model_validate(payload)
    assert model.volume_goal["summary"] == "quyển một đứng vững gót chân"


def test_review_contract_requires_blocking_rules_list():
    with pytest.raises(Exception):
        ReviewContract.model_validate(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "REVIEW_CONTRACT"},
                "must_check": ["mandatory_nodes"],
                "blocking_rules": "not-a-list",
                "genre_specific_risks": [],
                "anti_patterns": [],
                "system_constraints": [],
                "review_thresholds": {"blocking_count": 0},
                "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
            }
        )
```

- [ ] **Step 2: Chạy test xác nhận đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.story_contract_schema'`

- [ ] **Step 3: Hiện thực schema và đường dẫn thư mục của Phase 2**

```python
# webnovel-writer/scripts/data_modules/story_contract_schema.py
from __future__ import annotations

from typing import Any, Dict, List

from pydantic import BaseModel, Field


class ContractMeta(BaseModel):
    schema_version: str = "story-system/v1"
    contract_type: str
    generator_version: str = "phase2"
    source_trace: List[Dict[str, Any]] = Field(default_factory=list)


class OverrideBundle(BaseModel):
    locked: Dict[str, Any] = Field(default_factory=dict)
    append_only: Dict[str, Any] = Field(default_factory=dict)
    override_allowed: Dict[str, Any] = Field(default_factory=dict)


class MasterSetting(BaseModel):
    meta: ContractMeta
    route: Dict[str, Any] = Field(default_factory=dict)
    master_constraints: Dict[str, Any] = Field(default_factory=dict)
    base_context: List[Dict[str, Any]] = Field(default_factory=list)
    source_trace: List[Dict[str, Any]] = Field(default_factory=list)
    override_policy: Dict[str, List[str]] = Field(default_factory=dict)


class ChapterBrief(BaseModel):
    meta: ContractMeta
    override_allowed: Dict[str, Any] = Field(default_factory=dict)
    dynamic_context: List[Dict[str, Any]] = Field(default_factory=list)
    source_trace: List[Dict[str, Any]] = Field(default_factory=list)


class VolumeBrief(BaseModel):
    meta: ContractMeta
    volume_goal: Dict[str, Any]
    selected_tropes: List[str] = Field(default_factory=list)
    selected_pacing: Dict[str, Any] = Field(default_factory=dict)
    selected_scenes: List[str] = Field(default_factory=list)
    anti_patterns: List[str] = Field(default_factory=list)
    system_constraints: List[str] = Field(default_factory=list)
    overrides: OverrideBundle = Field(default_factory=OverrideBundle)


class ReviewContract(BaseModel):
    meta: ContractMeta
    must_check: List[str] = Field(default_factory=list)
    blocking_rules: List[str] = Field(default_factory=list)
    genre_specific_risks: List[str] = Field(default_factory=list)
    anti_patterns: List[str] = Field(default_factory=list)
    system_constraints: List[str] = Field(default_factory=list)
    review_thresholds: Dict[str, Any] = Field(default_factory=dict)
    overrides: OverrideBundle = Field(default_factory=OverrideBundle)
```

`blocking_rules` ở Phase 2 tạm giữ `List[str]`, tránh đưa schema phức tạp vào quá sớm; nhưng tài liệu ghi rõ đây là **chỗ dành sẵn mà Phase 5 có thể nâng thành `List[BlockingRule]`**, về sau nếu cần kèm mức nghiêm trọng, nguồn và mẫu khớp thì mới gom có cấu trúc.

- [ ] **Step 4: Mở rộng đường dẫn cấp quyển/cấp thẩm định của `story_contracts.py`**

```python
# webnovel-writer/scripts/data_modules/story_contracts.py
@property
def volumes_dir(self) -> Path:
    return self.root / "volumes"

@property
def reviews_dir(self) -> Path:
    return self.root / "reviews"

def volume_json(self, volume: int) -> Path:
    return self.volumes_dir / f"volume_{volume:03d}.json"

def review_json(self, chapter: int) -> Path:
    return self.reviews_dir / f"chapter_{chapter:03d}.review.json"
```

- [ ] **Step 5: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/story_contract_schema.py \
        webnovel-writer/scripts/data_modules/story_contracts.py \
        webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py
git commit -m "feat: add phase2 contract schemas and paths"
```

---

## Task 2: Sinh `VOLUME_BRIEF` và `REVIEW_CONTRACT`

**Files:**
- Create: `webnovel-writer/scripts/data_modules/runtime_contract_builder.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py`
- Modify: `webnovel-writer/scripts/data_modules/story_system_engine.py`
- Modify: `webnovel-writer/scripts/data_modules/story_contracts.py`
- Modify: `webnovel-writer/scripts/story_system.py`
- Modify: `webnovel-writer/scripts/chapter_outline_loader.py`

- [ ] **Step 1: Viết test cho bộ sinh trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from data_modules.runtime_contract_builder import RuntimeContractBuilder


def test_runtime_contract_builder_creates_volume_and_review_contracts(tmp_path):
    project_root = tmp_path
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text(
        json.dumps(
            {
                "progress": {"volumes_planned": [{"volume": 1, "chapters_range": "1-20"}]},
                "chapter_meta": {},
                "disambiguation_pending": [],
                "disambiguation_warnings": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (project_root / ".story-system" / "MASTER_SETTING.json").parent.mkdir(parents=True, exist_ok=True)
    (project_root / ".story-system" / "MASTER_SETTING.json").write_text(
        json.dumps(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING"},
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
    (project_root / ".story-system" / "anti_patterns.json").write_text(
        json.dumps([{"text": "vai phụ không được cướp phần trả thưởng của nhân vật chính"}], ensure_ascii=False),
        encoding="utf-8",
    )
    (project_root / "Dàn-ý").mkdir(parents=True, exist_ok=True)
    (project_root / "Dàn-ý" / "Quyển-1-Dàn-ý-chi-tiết.md").write_text(
        "### Chương 3: Thử áp lực\\nCBN: tiếp tục dồn ép\\nNút bắt buộc phải chạm: phát hiện cạm bẫy, quyết định ẩn nhẫn\\nVùng cấm của chương: không được ngả bài sớm",
        encoding="utf-8",
    )

    builder = RuntimeContractBuilder(project_root)
    volume_brief, review_contract = builder.build_for_chapter(3)

    assert volume_brief["meta"]["contract_type"] == "VOLUME_BRIEF"
    assert review_contract["meta"]["contract_type"] == "REVIEW_CONTRACT"
    assert "phát hiện cạm bẫy" in review_contract["must_check"]
    assert "không được ngả bài sớm" in review_contract["blocking_rules"]
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.runtime_contract_builder'`

- [ ] **Step 3: Hiện thực bộ sinh**

```python
# webnovel-writer/scripts/data_modules/runtime_contract_builder.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, Tuple

from chapter_outline_loader import load_chapter_plot_structure, volume_num_for_chapter_from_state

from data_modules.story_contract_schema import MasterSetting, ReviewContract, VolumeBrief


class RuntimeContractBuilder:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)

    def build_for_chapter(self, chapter: int) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        master = self._load_master_setting()
        anti_patterns = self._load_anti_patterns()
        plot = self._load_plot_structure(chapter)
        volume = self._resolve_volume(chapter)

        volume_brief = VolumeBrief.model_validate(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "VOLUME_BRIEF"},
                "volume_goal": {"summary": f"Quyển {volume} tiếp nối xung đột chính của {master.route.get('primary_genre', '')}"},
                "selected_tropes": [master.route.get("primary_genre", "")],
                "selected_pacing": {"wave": master.master_constraints.get("pacing_strategy", "")},
                "selected_scenes": list(plot.get("cpns") or []),
                "anti_patterns": [row.get("text", "") for row in anti_patterns if row.get("text")],
                "system_constraints": [master.master_constraints.get("core_tone", "")],
                "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
            }
        ).model_dump()
        review_contract = ReviewContract.model_validate(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "REVIEW_CONTRACT"},
                "must_check": list(plot.get("mandatory_nodes") or []),
                "blocking_rules": list(plot.get("prohibitions") or []),
                "genre_specific_risks": [master.route.get("primary_genre", "")],
                "anti_patterns": volume_brief["anti_patterns"],
                "system_constraints": volume_brief["system_constraints"],
                "review_thresholds": {"blocking_count": 0, "missed_nodes": 0},
                "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
            }
        ).model_dump()
        return volume_brief, review_contract

    def _load_master_setting(self) -> MasterSetting:
        raw = json.loads((self.project_root / ".story-system" / "MASTER_SETTING.json").read_text(encoding="utf-8"))
        return MasterSetting.model_validate(raw)

    def _load_anti_patterns(self) -> list[Dict[str, Any]]:
        raw = json.loads((self.project_root / ".story-system" / "anti_patterns.json").read_text(encoding="utf-8"))
        return list(raw or [])

    def _load_plot_structure(self, chapter: int) -> Dict[str, Any]:
        raw = load_chapter_plot_structure(self.project_root, chapter) or {}
        return {
            "mandatory_nodes": list(raw.get("mandatory_nodes") or []),
            "prohibitions": list(raw.get("prohibitions") or []),
            "cpns": list(raw.get("cpns") or []),
        }

    def _resolve_volume(self, chapter: int) -> int:
        return volume_num_for_chapter_from_state(self.project_root, chapter) or 1
```

- [ ] **Step 4: Thêm cửa vào `build-runtime-contracts` trong `story_system.py`**

```python
# webnovel-writer/scripts/data_modules/story_contracts.py
from chapter_outline_loader import volume_num_for_chapter_from_state


def persist_runtime_contracts(project_root: Path, chapter: int, volume_brief: dict, review_contract: dict) -> None:
    paths = StoryContractPaths.from_project_root(project_root)
    volume = volume_num_for_chapter_from_state(project_root, chapter) or 1
    paths.volumes_dir.mkdir(parents=True, exist_ok=True)
    paths.reviews_dir.mkdir(parents=True, exist_ok=True)
    write_json(paths.volume_json(volume), volume_brief)
    write_json(paths.review_json(chapter), review_contract)

# webnovel-writer/scripts/story_system.py
parser.add_argument("--emit-runtime-contracts", action="store_true")

if args.emit_runtime_contracts:
    builder = RuntimeContractBuilder(project_root)
    volume_brief, review_contract = builder.build_for_chapter(args.chapter)
    persist_runtime_contracts(project_root, args.chapter, volume_brief, review_contract)
```

- [ ] **Step 5: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/runtime_contract_builder.py \
        webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py \
        webnovel-writer/scripts/data_modules/story_contracts.py \
        webnovel-writer/scripts/story_system.py \
        webnovel-writer/scripts/chapter_outline_loader.py
git commit -m "feat: generate volume brief and review contract"
```

---

## Task 3: Vùng cấm trước khi viết, miền khử nhập nhằng và diff thực hiện dàn ý

**Files:**
- Create: `webnovel-writer/scripts/data_modules/prewrite_validator.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py`
- Modify: `webnovel-writer/scripts/data_modules/context_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`

- [ ] **Step 1: Viết test thất bại cho `prewrite_validator` trước**

```python
# webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from data_modules.prewrite_validator import PrewriteValidator


def test_prewrite_validator_builds_disambiguation_domain_and_fulfillment_seed(tmp_path):
    project_root = tmp_path
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text(
        json.dumps(
            {
                "disambiguation_pending": [],
                "disambiguation_warnings": [{"mention": "tông chủ"}],
                "chapter_meta": {},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    review_contract = {"must_check": ["phát hiện cạm bẫy"], "blocking_rules": ["không được ngả bài sớm"]}
    plot_structure = {"mandatory_nodes": ["phát hiện cạm bẫy"], "prohibitions": ["không được ngả bài sớm"]}

    payload = PrewriteValidator(project_root).build(chapter=3, review_contract=review_contract, plot_structure=plot_structure)

    assert payload["blocking"] is False
    assert payload["fulfillment_seed"]["planned_nodes"] == ["phát hiện cạm bẫy"]
    assert payload["disambiguation_domain"]["pending_count"] == 0
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py -q --no-cov`

Expected: `ModuleNotFoundError: No module named 'data_modules.prewrite_validator'`

- [ ] **Step 3: Hiện thực bộ kiểm tra trước khi viết**

```python
# webnovel-writer/scripts/data_modules/prewrite_validator.py
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


class PrewriteValidator:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)

    def build(self, chapter: int, review_contract: Dict[str, Any], plot_structure: Dict[str, Any]) -> Dict[str, Any]:
        state = json.loads((self.project_root / ".webnovel" / "state.json").read_text(encoding="utf-8"))
        pending = state.get("disambiguation_pending") or []
        warnings = state.get("disambiguation_warnings") or []
        return {
            "chapter": chapter,
            "blocking": bool(pending),
            "blocking_reasons": ["còn disambiguation_pending ưu tiên cao"] if pending else [],
            "forbidden_zones": list(review_contract.get("blocking_rules") or []),
            "disambiguation_domain": {
                "pending_count": len(pending),
                "warning_count": len(warnings),
                "allowed_mentions": [item.get("mention", "") for item in warnings if item.get("mention")],
            },
            "fulfillment_seed": {
                "planned_nodes": list(plot_structure.get("mandatory_nodes") or []),
                "prohibitions": list(plot_structure.get("prohibitions") or []),
            },
        }
```

- [ ] **Step 4: Thêm section `prewrite_validation` trong `context_manager`**

```python
# webnovel-writer/scripts/data_modules/context_manager.py
SECTION_ORDER = [
    "core",
    "story_contract",
    "prewrite_validation",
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

validator = PrewriteValidator(self.config.project_root)
pack["prewrite_validation"] = validator.build(
    chapter=chapter,
    review_contract=story_contract.get("review_contract") or {},
    plot_structure=plot_structure,
)
```

- [ ] **Step 5: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py webnovel-writer/scripts/data_modules/tests/test_context_manager.py -q --no-cov`

Expected: đạt

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/prewrite_validator.py \
        webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py \
        webnovel-writer/scripts/data_modules/context_manager.py \
        webnovel-writer/scripts/data_modules/tests/test_context_manager.py
git commit -m "feat: add prewrite validation and fulfillment seed"
```

---

## Task 4: Chuyển runtime sang contract-first, nối vào skills / CLI

**Files:**
- Modify: `webnovel-writer/scripts/extract_chapter_context.py`
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- Modify: `webnovel-writer/skills/webnovel-plan/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-review/SKILL.md`

- [ ] **Step 1: Bổ sung test thứ tự đọc contract-first trước**

Trong `test_prompt_integrity.py` thêm khẳng định "khối bước" chắc hơn, thay vì chỉ kiểm chuỗi trần có mặt:

```python
def test_story_system_runtime_contract_commands_exist():
    import re

    text = Path("webnovel-writer/skills/webnovel-write/SKILL.md").read_text(encoding="utf-8")
    block = re.search(r"story-system[\\s\\S]+--emit-runtime-contracts[\\s\\S]+REVIEW_CONTRACT", text)
    assert block, "skill webnovel-write phải có khối bước đầy đủ để sinh runtime contracts"
```

Thêm vào `test_webnovel_unified_cli.py`:

```python
def test_webnovel_story_system_runtime_forwards(monkeypatch, tmp_path):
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
    monkeypatch.setattr(sys, "argv", ["webnovel", "--project-root", str(project_root), "story-system", "huyền huyễn dòng từ hôn", "--emit-runtime-contracts"])
    cli.main()

    assert called["script_name"] == "story_system.py"
    assert "--emit-runtime-contracts" in called["argv"]
```

- [ ] **Step 2: Chạy đèn đỏ**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov`

Expected: các khẳng định mới thất bại

- [ ] **Step 3: Sửa skill và script trích văn bản**

Chèn thống nhất bước đi trước của Phase 2 vào ba skill:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" \
  story-system "{chapter_goal}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

Và trong `extract_chapter_context.py` xuất:

```python
story_contract = contract_context.get("story_contract") or {}
review_contract = story_contract.get("review_contract") or {}
prewrite_validation = payload.get("prewrite_validation") or {}

lines.append("## Contract-First Runtime")
lines.append(f"- Review blocking rules: {len(review_contract.get('blocking_rules') or [])}")
lines.append(f"- Prewrite blocking: {prewrite_validation.get('blocking')}")
```

- [ ] **Step 4: Chạy lại test**

Run: `python -m pytest webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov`

Expected: đạt

- [ ] **Step 5: Commit**

```bash
git add webnovel-writer/scripts/extract_chapter_context.py \
        webnovel-writer/scripts/data_modules/webnovel.py \
        webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
        webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py \
        webnovel-writer/skills/webnovel-plan/SKILL.md \
        webnovel-writer/skills/webnovel-write/SKILL.md \
        webnovel-writer/skills/webnovel-review/SKILL.md
git commit -m "feat: switch runtime entrypoints to contract-first flow"
```

---

## Task 5: Cập nhật tài liệu và kiểm chứng hồi quy Phase 2

**Files:**
- Create: `docs/architecture/story-system-phase2.md`
- Modify: `README.md`
- Modify: `docs/architecture/overview.md`
- Modify: `docs/guides/commands.md`
- Modify: `docs/superpowers/README.md`

- [ ] **Step 1: Tạo tài liệu kiến trúc Phase 2**

`docs/architecture/story-system-phase2.md` ít nhất phải có:

```markdown
# Story System Phase 2

## Nguồn sự thật hợp đồng
- `MASTER_SETTING.json`
- `volumes/volume_XXX.json`
- `chapters/chapter_XXX.json`
- `reviews/chapter_XXX.review.json`

## Thứ tự lúc chạy
1. chapter brief
2. volume brief
3. master setting
4. fallback references

## Kiểm tra trước khi viết
- forbidden zones
- disambiguation domain
- fulfillment seed

## Phi mục tiêu
- Không đưa vào `CHAPTER_COMMIT`
- Không đưa vào canonical event log
```

- [ ] **Step 2: Cập nhật tài liệu lệnh**

Thêm vào `docs/guides/commands.md`:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" \
  --project-root "<WORKSPACE_ROOT>" \
  story-system "huyền huyễn dòng từ hôn" --chapter 3 --persist --emit-runtime-contracts --format both
```

- [ ] **Step 3: Chạy bộ kiểm chứng tối thiểu của Phase 2**

Run:

```bash
python -m pytest \
  webnovel-writer/scripts/data_modules/tests/test_story_contract_schema.py \
  webnovel-writer/scripts/data_modules/tests/test_runtime_contract_builder.py \
  webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py \
  webnovel-writer/scripts/data_modules/tests/test_context_manager.py \
  webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py \
  webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py \
  webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py \
  -q --no-cov
```

Expected: đạt hết

- [ ] **Step 4: Hồi quy `reference_search.py`**

Run: `python -m pytest webnovel-writer/scripts/tests/test_reference_search.py -q --no-cov`

Expected: đạt

- [ ] **Step 5: Commit cuối**

```bash
git add README.md \
        docs/architecture/story-system-phase2.md \
        docs/architecture/overview.md \
        docs/guides/commands.md \
        docs/superpowers/README.md
git commit -m "docs: document story system phase2 contract-first runtime"
```

---

## Spec Coverage Check

- `13.3 Phase 2: runtime ưu tiên hợp đồng`
  - `VOLUME_BRIEF`：Task 1 / Task 2
  - `REVIEW_CONTRACT`：Task 1 / Task 2
  - Vùng cấm và miền khử nhập nhằng trước khi viết: Task 3
  - Seed diff thực hiện dàn ý: Task 3
  - `context_manager` contract-first pack：Task 3 / Task 4

- `7.2 Thứ tự ưu tiên lúc chạy`
  - `chapter -> volume -> master -> old profile`：Task 3 / Task 4

- `11.1 Kiểm tra trước khi viết`
  - Hợp đồng nhìn thấy được, vùng cấm, mục pending khử nhập nhằng, must cover: Task 3

- `17.1 Yêu cầu cập nhật tài liệu`
  - schema, thư mục, quy trình, lệnh: Task 5

---

## Placeholder Scan

- Không dùng `TODO / TBD / implement later`
- Không viết "nối vào skill" thành lời rỗng, đã đưa tệp skill cụ thể
- Không trộn `CHAPTER_COMMIT` của Phase 3 vào nhiệm vụ giai đoạn này

---

## Next Plan

Xong Phase 2 thì vào:

1. `Phase 3 Chapter Commit Chain`
2. `Phase 4 Event Log And Override Ledger`
