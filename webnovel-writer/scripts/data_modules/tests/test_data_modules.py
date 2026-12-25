#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm thử đơn vị cho Data Modules
"""

import pytest
import asyncio
import json
import tempfile
import sys
from pathlib import Path

from data_modules import (
    DataModulesConfig,
    EntityLinker,
    StateManager,
    IndexManager,
    RAGAdapter,
    StyleSampler,
    EntityState,
    ChapterMeta,
    SceneMeta,
    StyleSample,
)
import data_modules.index_manager as index_manager_module
from data_modules.index_manager import (
    EntityMeta,
    StateChangeMeta,
    RelationshipMeta,
    OverrideContractMeta,
    ChaseDebtMeta,
    ChapterReadingPowerMeta,
    ReviewMetrics,
    WritingChecklistScoreMeta,
)
from project_locator import write_current_project_pointer


@pytest.fixture
def temp_project():
    """Tạo thư mục dự án tạm"""
    with tempfile.TemporaryDirectory() as tmpdir:
        config = DataModulesConfig.from_project_root(tmpdir)
        config.ensure_dirs()
        _ensure_project_state(config)
        yield config




def _ensure_project_state(config):
    config.ensure_dirs()
    state_path = config.webnovel_dir / "state.json"
    if not state_path.exists():
        state_path.write_text(json.dumps({}, ensure_ascii=False), encoding="utf-8")


class TestEntityLinker:
    """Kiểm thử bộ liên kết thực thể"""

    def test_register_and_lookup_alias(self, temp_project):
        linker = EntityLinker(temp_project)
        # Phải đăng ký thực thể trước, nếu không phép JOIN aliases sẽ không trả về gì
        IndexManager(temp_project).upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )

        # canonical_name được tự động đăng ký làm biệt danh khi ghi thực thể
        assert linker.lookup_alias("Tiêu Viêm") == "xiaoyan"
        assert linker.register_alias("xiaoyan","Tiểu Viêm Tử")

        # Tra cứu
        assert linker.lookup_alias("Tiêu Viêm") == "xiaoyan"
        assert linker.lookup_alias("Tiểu Viêm Tử") == "xiaoyan"
        assert linker.lookup_alias("không tồn tại") is None

    def test_alias_one_to_many(self, temp_project):
        """v5.0: cùng một biệt danh có thể ánh xạ tới nhiều thực thể (một-nhiều)"""
        linker = EntityLinker(temp_project)

        idx = IndexManager(temp_project)
        idx.upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )
        idx.upsert_entity(
            EntityMeta(
                id="other_person",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )

        # canonical_name tự động là biệt danh; một biệt danh có thể gắn với nhiều thực thể (một-nhiều)

        # Tìm mọi kết quả khớp
        entries = linker.lookup_alias_all("Tiêu Viêm")
        assert len(entries) == 2

    def test_get_all_aliases(self, temp_project):
        linker = EntityLinker(temp_project)
        IndexManager(temp_project).upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )

        linker.register_alias("xiaoyan","Tiêu Viêm")
        linker.register_alias("xiaoyan","Tiểu Viêm Tử")
        linker.register_alias("xiaoyan","Viêm ca")

        aliases = linker.get_all_aliases("xiaoyan")
        assert len(aliases) == 3
        assert "Tiêu Viêm" in aliases

    def test_confidence_evaluation(self, temp_project):
        linker = EntityLinker(temp_project)

        # Độ tin cậy cao
        action, adopt, warning = linker.evaluate_confidence(0.9)
        assert action == "auto"
        assert adopt is True
        assert warning is None

        # Độ tin cậy trung bình
        action, adopt, warning = linker.evaluate_confidence(0.6)
        assert action == "warn"
        assert adopt is True
        assert warning is not None

        # Độ tin cậy thấp
        action, adopt, warning = linker.evaluate_confidence(0.3)
        assert action == "manual"
        assert adopt is False

    def test_process_uncertain(self, temp_project):
        linker = EntityLinker(temp_project)

        result = linker.process_uncertain(
            mention="vị tiền bối kia",
            candidates=["yaolao", "elder_zhang"],
            suggested="yaolao",
            confidence=0.7
        )

        assert result.mention == "vị tiền bối kia"
        assert result.entity_id == "yaolao"
        assert result.adopted is True
        assert result.warning is not None


class TestStateManager:
    """Kiểm thử bộ quản lý trạng thái"""

    def test_add_and_get_entity(self, temp_project):
        manager = StateManager(temp_project)

        entity = EntityState(
            id="xiaoyan",
            name="Tiêu Viêm",
            type="nhân vật",
            tier="cốt lõi"
        )
        assert manager.add_entity(entity)

        # Lấy thực thể
        result = manager.get_entity("xiaoyan")
        assert result is not None
        assert result["canonical_name"] == "Tiêu Viêm"

    def test_update_entity(self, temp_project):
        manager = StateManager(temp_project)

        entity = EntityState(id="xiaoyan", name="Tiêu Viêm", type="nhân vật")
        manager.add_entity(entity)

        # Cập nhật thuộc tính (v5.0: attributes nằm trong trường current)
        manager.update_entity("xiaoyan", {"current": {"realm":"Đấu Sư"}})

        result = manager.get_entity("xiaoyan")
        assert result["current"]["realm"] == "Đấu Sư"

    def test_record_state_change(self, temp_project):
        manager = StateManager(temp_project)

        entity = EntityState(id="xiaoyan", name="Tiêu Viêm", type="nhân vật")
        manager.add_entity(entity)

        manager.record_state_change(
            entity_id="xiaoyan",
            field="realm",
            old_value="Đấu Giả",
            new_value="Đấu Sư",
            reason="đột phá",
            chapter=100
        )

        changes = manager.get_state_changes("xiaoyan")
        assert len(changes) == 1
        assert changes[0]["new_value"] == "Đấu Sư"

    def test_add_relationship(self, temp_project):
        manager = StateManager(temp_project)

        manager.add_relationship(
            from_entity="xiaoyan",
            to_entity="yaolao",
            rel_type="thầy trò",
            description="Dược Lão nhận Tiêu Viêm làm đồ đệ",
            chapter=10
        )

        rels = manager.get_relationships("xiaoyan")
        assert len(rels) == 1
        assert rels[0]["type"] == "thầy trò"

    def test_process_chapter_result(self, temp_project):
        manager = StateManager(temp_project)

        result = {
            "entities_appeared": [
                {"id":"xiaoyan","mentions": ["Tiêu Viêm","hắn"]}
            ],
            "entities_new": [
                {"suggested_id":"hongyi_girl","name":"cô gái áo đỏ","type":"nhân vật","tier":"trang trí"}
            ],
            "state_changes": [
                {"entity_id":"xiaoyan","field":"realm","old":"Đấu Giả","new":"Đấu Sư","reason":"đột phá"}
            ],
            "relationships_new": [
                {"from":"xiaoyan","to":"hongyi_girl","type":"quen biết","description":"lần đầu gặp mặt"}
            ]
        }

        # Thêm Tiêu Viêm trước
        manager.add_entity(EntityState(id="xiaoyan", name="Tiêu Viêm", type="nhân vật"))

        warnings = manager.process_chapter_result(100, result)

        # Kiểm tra thực thể mới đã được thêm
        assert manager.get_entity("hongyi_girl") is not None

        # Kiểm tra thay đổi trạng thái
        changes = manager.get_state_changes("xiaoyan")
        assert len(changes) == 1

        # Kiểm tra cập nhật tiến độ
        assert manager.get_current_chapter() == 100

    def test_save_state_with_init_project_schema(self, temp_project):
        """Hồi quy: StateManager vẫn phải ghi được vào state.json do init_project tạo ra. (v5.1 SQLite-only)"""
        # v5.1: state.json không còn entities_v3/alias_index, dữ liệu thực thể nằm trong SQLite
        init_state = {
            "project_info": {"title":"Tên sách thử nghiệm","genre":"Tu tiên/Huyền huyễn","created_at":"2026-01-01"},
            "progress": {"current_chapter": 0, "total_words": 0, "last_updated": "2026-01-01 00:00:00"},
            "protagonist_state": {"name":"Nhân vật chính thử nghiệm"},
            "relationships": {},
            "world_settings": {"power_system": [], "factions": [], "locations": []},
            "plot_threads": {"active_threads": [], "foreshadowing": []},
            "review_checkpoints": [],
            "strand_tracker": {"current_dominant": "quest", "history": []},
        }
        temp_project.state_file.write_text(json.dumps(init_state, ensure_ascii=False, indent=2), encoding="utf-8")

        manager = StateManager(temp_project)
        manager.update_progress(5, words=100)
        manager.save_state()

        saved = json.loads(temp_project.state_file.read_text(encoding="utf-8"))
        assert "meta" not in saved
        assert saved["progress"]["current_chapter"] == 5
        assert saved["progress"]["total_words"] == 100
        # v5.1: entities_v3/alias_index không còn trong state.json

    def test_save_state_preserves_unrelated_fields(self, temp_project):
        """Hồi quy: chỉ ghi phần tăng thêm, không ghi đè/làm mất trường do mô-đun khác quản lý. (v5.1 SQLite-only)"""
        init_state = {
            "project_info": {"title":"Tên sách thử nghiệm","genre":"Tu tiên/Huyền huyễn","created_at":"2026-01-01"},
            "progress": {"current_chapter": 10, "total_words": 1000, "last_updated": "2026-01-01 00:00:00"},
            "protagonist_state": {"name":"Nhân vật chính thử nghiệm"},
            "relationships": {"allies": ["Dược Lão"],"enemies": []},
            "world_settings": {"power_system": [], "factions": [], "locations": []},
            "plot_threads": {"active_threads": [{"id": "t1", "title": "tuyến chính"}], "foreshadowing": []},
            "review_checkpoints": [],
            "strand_tracker": {"current_dominant": "quest", "history": []},
            "custom_field": {"keep": True},
        }
        temp_project.state_file.write_text(json.dumps(init_state, ensure_ascii=False, indent=2), encoding="utf-8")

        manager = StateManager(temp_project)
        manager.add_entity(EntityState(id="xiaoyan", name="Tiêu Viêm", type="nhân vật", tier="cốt lõi"))
        manager.save_state()

        saved = json.loads(temp_project.state_file.read_text(encoding="utf-8"))
        assert saved.get("custom_field", {}).get("keep") is True
        assert saved.get("plot_threads", {}).get("active_threads", [])[0].get("id") == "t1"
        assert isinstance(saved.get("relationships"), dict)

    def test_disambiguation_feedback_persisted(self, temp_project):
        """Hồi quy: khử nhập nhằng ở độ tin cậy trung bình/thấp phải hiện ra cho Writer (ghi vào state.json)."""
        manager = StateManager(temp_project)

        result = {
            "entities_appeared": [],
            "entities_new": [],
            "state_changes": [],
            "relationships_new": [],
            "uncertain": [
                {
                    "mention":"vị tiền bối kia",
                    "context":"Vị tiền bối kia liếc nhìn hắn",
                    "candidates": [{"type": "nhân vật", "id": "yaolao"}, {"type": "nhân vật", "id": "elder_zhang"}],
                    "suggested": "yaolao",
                    "confidence": 0.6,
                },
                {
                    "mention":"tông chủ",
                    "context":"Tông chủ xuất hiện ở bí cảnh Huyết Sát",
                    "candidates": ["xueshazonzhu", "lintian"],
                    "suggested": "xueshazonzhu",
                    "confidence": 0.4,
                },
            ],
        }

        warnings = manager.process_chapter_result(100, result)
        manager.save_state()

        state = json.loads(temp_project.state_file.read_text(encoding="utf-8"))
        assert isinstance(state.get("disambiguation_warnings"), list)
        assert isinstance(state.get("disambiguation_pending"), list)

        assert len(state["disambiguation_warnings"]) == 1
        assert len(state["disambiguation_pending"]) == 1

        warn = state["disambiguation_warnings"][0]
        assert warn.get("chapter") == 100
        assert warn.get("mention") == "vị tiền bối kia"
        assert warn.get("chosen_id") == "yaolao"

        pending = state["disambiguation_pending"][0]
        assert pending.get("chapter") == 100
        assert pending.get("mention") == "tông chủ"

        # Giá trị trả về cũng phải có cảnh báo nhìn thấy được để CLI/log chuyển tiếp
        assert any("Cảnh báo phân giải đồng âm" in w for w in warnings)
        assert any("cần xác nhận thủ công" in w for w in warnings)


class TestIndexManager:
    """Kiểm thử bộ quản lý chỉ mục"""

    def test_add_and_get_chapter(self, temp_project):
        manager = IndexManager(temp_project)

        meta = ChapterMeta(
            chapter=100,
            title="đột phá",
            location="Thiên Vân Tông",
            word_count=3500,
            characters=["xiaoyan", "yaolao"]
        )
        manager.add_chapter(meta)

        result = manager.get_chapter(100)
        assert result is not None
        assert result["title"] == "đột phá"
        assert "xiaoyan" in result["characters"]

    def test_add_scenes(self, temp_project):
        manager = IndexManager(temp_project)

        scenes = [
            SceneMeta(chapter=100, scene_index=1, start_line=1, end_line=50,
                     location="Thiên Vân Tông·Phòng bế quan", summary="Tiêu Viêm bế quan đột phá", characters=["xiaoyan"]),
            SceneMeta(chapter=100, scene_index=2, start_line=51, end_line=100,
                     location="Thiên Vân Tông·Diễn võ trường", summary="phô diễn thực lực", characters=["xiaoyan","lintian"])
        ]
        manager.add_scenes(100, scenes)

        result = manager.get_scenes(100)
        assert len(result) == 2
        assert result[0]["location"] == "Thiên Vân Tông·Phòng bế quan"

    def test_record_appearance(self, temp_project):
        manager = IndexManager(temp_project)

        manager.record_appearance("xiaoyan", 100, ["Tiêu Viêm","hắn"], 0.95)
        manager.record_appearance("yaolao", 100, ["Dược Lão"], 0.92)

        appearances = manager.get_chapter_appearances(100)
        assert len(appearances) == 2

        entity_history = manager.get_entity_appearances("xiaoyan")
        assert len(entity_history) == 1

    def test_search_scenes_by_location(self, temp_project):
        manager = IndexManager(temp_project)

        scenes = [
            SceneMeta(chapter=100, scene_index=1, start_line=1, end_line=50,
                     location="Thiên Vân Tông·Phòng bế quan", summary="bế quan", characters=[]),
            SceneMeta(chapter=101, scene_index=1, start_line=1, end_line=50,
                     location="Thiên Vân Tông·Đại điện", summary="nghị sự", characters=[])
        ]
        manager.add_scenes(100, scenes[:1])
        manager.add_scenes(101, scenes[1:])

        results = manager.search_scenes_by_location("Thiên Vân Tông")
        assert len(results) == 2

    def test_get_stats(self, temp_project):
        manager = IndexManager(temp_project)

        manager.upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )
        manager.add_chapter(ChapterMeta(chapter=1, title="", location="", word_count=1000, characters=[]))
        manager.add_scenes(1, [SceneMeta(chapter=1, scene_index=1, start_line=1, end_line=50,
                                        location="", summary="", characters=[])])
        manager.record_appearance("xiaoyan", 1, [], 1.0)

        stats = manager.get_stats()
        assert stats["chapters"] == 1
        assert stats["scenes"] == 1
        assert stats["entities"] == 1

    def test_entity_canonical_name_alias_fallback(self, temp_project):
        manager = IndexManager(temp_project)

        manager.upsert_entity(
            EntityMeta(
                id="chenfeng",
                type="nhân vật",
                canonical_name="Trần Phong",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )

        aliases = manager.get_entity_aliases("chenfeng")
        assert "Trần Phong" in aliases
        assert manager.get_entities_by_alias("Trần Phong")[0]["id"] == "chenfeng"
        assert manager.get_entity("Trần Phong")["id"] == "chenfeng"

    def test_entity_alias_and_relationships(self, temp_project):
        manager = IndexManager(temp_project)

        entity_main = EntityMeta(
            id="xiaoyan",
            type="nhân vật",
            canonical_name="Tiêu Viêm",
            tier="cốt lõi",
            desc="nhân vật chính",
            current={"realm":"Đấu Giả"},
            first_appearance=1,
            last_appearance=1,
            is_protagonist=True,
        )
        entity_other = EntityMeta(
            id="yaolao",
            type="nhân vật",
            canonical_name="Dược Lão",
            tier="quan trọng",
            current={},
            first_appearance=1,
            last_appearance=2,
        )

        assert manager.upsert_entity(entity_main) is True
        assert manager.upsert_entity(entity_other) is True

        # Cập nhật current
        assert manager.update_entity_current("xiaoyan", {"realm":"Đấu Sư"}) is True
        entity = manager.get_entity("xiaoyan")
        assert entity["current_json"]["realm"] == "Đấu Sư"

        # Cập nhật siêu dữ liệu
        entity_main.desc = "nhân vật chính (cập nhật)"
        entity_main.last_appearance = 3
        assert manager.upsert_entity(entity_main, update_metadata=True) is False

        # Quản lý biệt danh
        assert manager.register_alias("Viêm Đế","xiaoyan","nhân vật")
        assert "Viêm Đế" in manager.get_entity_aliases("xiaoyan")
        assert manager.get_entities_by_alias("Viêm Đế")[0]["id"] == "xiaoyan"
        assert manager.remove_alias("Viêm Đế","xiaoyan")
        assert manager.get_entities_by_alias("Viêm Đế") == []

        # Truy vấn theo loại/tầng/cốt lõi/nhân vật chính
        assert len(manager.get_entities_by_type("nhân vật")) == 2
        assert any(e["id"] == "xiaoyan" for e in manager.get_entities_by_tier("cốt lõi"))
        assert any(e["id"] == "xiaoyan" for e in manager.get_core_entities())
        assert manager.get_protagonist()["id"] == "xiaoyan"

        # Lưu trữ thực thể
        assert manager.archive_entity("yaolao") is True
        assert all(e["id"] != "yaolao" for e in manager.get_entities_by_type("nhân vật"))
        assert any(
            e["id"] == "yaolao"
            for e in manager.get_entities_by_type("nhân vật", include_archived=True)
        )

        # Quản lý quan hệ (tạo mới + cập nhật)
        rel = RelationshipMeta(
            from_entity="xiaoyan",
            to_entity="yaolao",
            type="thầy trò",
            description="thu đồ đệ",
            chapter=1,
        )
        assert manager.upsert_relationship(rel) is True
        rel.description = "thu đồ đệ (cập nhật)"
        rel.chapter = 2
        assert manager.upsert_relationship(rel) is False

        assert len(manager.get_entity_relationships("xiaoyan", "from")) == 1
        assert len(manager.get_entity_relationships("yaolao", "to")) == 1
        assert len(manager.get_entity_relationships("xiaoyan", "both")) >= 1
        assert len(manager.get_relationship_between("xiaoyan", "yaolao")) == 1
        assert len(manager.get_recent_relationships(limit=5)) >= 1

    def test_state_changes_and_appearances(self, temp_project):
        manager = IndexManager(temp_project)

        entity = EntityMeta(
            id="xiaoyan",
            type="nhân vật",
            canonical_name="Tiêu Viêm",
            current={},
            first_appearance=1,
            last_appearance=1,
        )
        manager.upsert_entity(entity)

        change = StateChangeMeta(
            entity_id="xiaoyan",
            field="realm",
            old_value="Đấu Giả",
            new_value="Đấu Sư",
            reason="đột phá",
            chapter=2,
        )
        change_id = manager.record_state_change(change)
        assert change_id > 0

        assert len(manager.get_entity_state_changes("xiaoyan")) == 1
        assert len(manager.get_recent_state_changes(limit=5)) == 1
        assert len(manager.get_chapter_state_changes(2)) == 1

        # Ghi nhận lần xuất hiện (gồm nhánh skip_if_exists)
        manager.record_appearance("xiaoyan", 2, ["Tiêu Viêm"], 1.0)
        manager.record_appearance("xiaoyan", 2, ["Tiêu Viêm"], 1.0, skip_if_exists=True)
        manager.record_appearance("xiaoyan", 3, ["Tiêu Viêm"], 1.0)

        assert len(manager.get_entity_appearances("xiaoyan")) == 2
        assert len(manager.get_recent_appearances(limit=5)) >= 1
        assert len(manager.get_chapter_appearances(2)) == 1

    def test_chapter_queries_and_bulk(self, temp_project):
        manager = IndexManager(temp_project)

        manager.add_chapter(
            ChapterMeta(
                chapter=1,
                title="điểm khởi đầu",
                location="Thiên Vân Tông",
                word_count=1000,
                characters=["xiaoyan"],
            )
        )
        manager.add_chapter(
            ChapterMeta(
                chapter=2,
                title="đột phá",
                location="Thiên Vân Tông",
                word_count=1200,
                characters=["xiaoyan", "yaolao"],
            )
        )

        recent = manager.get_recent_chapters()
        assert recent[0]["chapter"] == 2

        scenes = [
            SceneMeta(
                chapter=1,
                scene_index=1,
                start_line=1,
                end_line=50,
                location="Thiên Vân Tông·Phòng bế quan",
                summary="bế quan",
                characters=["xiaoyan"],
            ),
            SceneMeta(
                chapter=1,
                scene_index=2,
                start_line=51,
                end_line=80,
                location="Thiên Vân Tông·Diễn võ trường",
                summary="luyện tập",
                characters=["xiaoyan"],
            ),
        ]
        manager.add_scenes(1, scenes)
        assert len(manager.get_scenes(1)) == 2

        results = manager.search_scenes_by_location("Thiên Vân Tông")
        assert len(results) >= 2

        stats = manager.process_chapter_data(
            chapter=10,
            title="thí luyện",
            location="bí cảnh",
            word_count=1500,
            entities=[{"id":"xiaoyan","type":"nhân vật","mentions": ["Tiêu Viêm"]}],
            scenes=[{"index": 1,"start_line": 1,"end_line": 20,"location":"bí cảnh","summary":"mở màn","characters": ["xiaoyan"]}],
        )
        assert stats["chapters"] == 1
        assert stats["scenes"] == 1
        assert stats["appearances"] == 1

    def test_debt_and_override_flow(self, temp_project):
        manager = IndexManager(temp_project)

        contract = OverrideContractMeta(
            chapter=1,
            constraint_type="SOFT_MICROPAYOFF",
            constraint_id="micropayoff_count",
            rationale_type="TRANSITIONAL_SETUP",
            rationale_text="cần trải đệm",
            payback_plan="chương sau bù",
            due_chapter=3,
            status="pending",
        )
        contract_id = manager.create_override_contract(contract)
        assert contract_id > 0

        # Trạng thái pending được phép cập nhật
        contract.rationale_text = "điều chỉnh lý do"
        contract.due_chapter = 4
        assert manager.create_override_contract(contract) == contract_id
        updated = manager.get_chapter_overrides(1)[0]
        assert updated["rationale_text"] == "điều chỉnh lý do"
        assert updated["due_chapter"] == 4

        # Trạng thái cuối bị đóng băng
        contract.status = "fulfilled"
        contract.rationale_text = "lý do trạng thái cuối"
        contract.due_chapter = 5
        manager.create_override_contract(contract)
        frozen = manager.get_chapter_overrides(1)[0]
        assert frozen["status"] == "fulfilled"
        assert frozen["rationale_text"] == "lý do trạng thái cuối"

        # Thử ghi ngược về pending, không được làm đổi trường ở trạng thái cuối
        contract.status = "pending"
        contract.rationale_text = "không được có hiệu lực"
        contract.due_chapter = 99
        manager.create_override_contract(contract)
        frozen_again = manager.get_chapter_overrides(1)[0]
        assert frozen_again["status"] == "fulfilled"
        assert frozen_again["rationale_text"] == "lý do trạng thái cuối"
        assert frozen_again["due_chapter"] == 5

        debt_contract_id = manager.create_override_contract(
            OverrideContractMeta(
                chapter=2,
                constraint_type="SOFT_HOOK_STRENGTH",
                constraint_id="hook_strength",
                rationale_type="ARC_TIMING",
                rationale_text="sắp xếp nhịp điệu",
                payback_plan="sau này tăng cường",
                due_chapter=4,
                status="pending",
            )
        )

        debt1 = ChaseDebtMeta(
            debt_type="hook_strength",
            original_amount=1.0,
            current_amount=1.0,
            interest_rate=0.1,
            source_chapter=1,
            due_chapter=2,
            override_contract_id=debt_contract_id,
            status="active",
        )
        debt2 = ChaseDebtMeta(
            debt_type="micropayoff",
            original_amount=2.0,
            current_amount=2.0,
            interest_rate=0.2,
            source_chapter=1,
            due_chapter=2,
            override_contract_id=debt_contract_id,
            status="active",
        )
        debt_id_1 = manager.create_debt(debt1)
        debt_id_2 = manager.create_debt(debt2)
        assert len(manager.get_active_debts()) == 2
        assert manager.get_total_debt_balance() > 0

        # Tính lãi và bảo vệ bất biến
        result = manager.accrue_interest(current_chapter=2)
        assert result["debts_processed"] == 2
        result_again = manager.accrue_interest(current_chapter=2)
        assert result_again["skipped_already_processed"] == 2

        # Đánh dấu quá hạn
        result_overdue = manager.accrue_interest(current_chapter=3)
        assert result_overdue["new_overdues"] >= 1
        overdue = manager.get_overdue_debts(current_chapter=3)
        assert any(d["status"] == "overdue" for d in overdue)
        history = manager.get_debt_history(debt_id_1)
        assert any(h["event_type"] == "interest_accrued" for h in history)

        # Kiểm tra số tiền
        error = manager.pay_debt(debt_id_1, 0, chapter=3)
        assert "error" in error

        # Trả một phần
        partial = manager.pay_debt(debt_id_1, 0.5, chapter=3)
        assert partial["fully_paid"] is False

        # Trả hết (vẫn còn khoản nợ khác thì chưa được fulfilled)
        full = manager.pay_debt(debt_id_1, 100, chapter=3)
        assert full["fully_paid"] is True
        assert full["override_fulfilled"] is False

        # Trả sạch khoản nợ cuối cùng -> fulfilled
        full2 = manager.pay_debt(debt_id_2, 100, chapter=3)
        assert full2["fully_paid"] is True
        assert full2["override_fulfilled"] is True

    def test_reading_power_and_debt_summary(self, temp_project):
        manager = IndexManager(temp_project)

        # Siêu dữ liệu lực đọc tiếp
        manager.save_chapter_reading_power(
            ChapterReadingPowerMeta(
                chapter=1,
                hook_type="móc câu kỳ vọng",
                hook_strength="strong",
                coolpoint_patterns=["tát mặt kẻ quyền uy","lộ thân phận"],
                micropayoffs=["trả thưởng năng lực"],
                hard_violations=[],
                soft_suggestions=["SOFT_HOOK_STRENGTH"],
                is_transition=False,
                override_count=1,
                debt_balance=1.5,
            )
        )
        manager.save_chapter_reading_power(
            ChapterReadingPowerMeta(
                chapter=2,
                hook_type="móc câu huyền nghi",
                hook_strength="medium",
                coolpoint_patterns=["lộ thân phận"],
                micropayoffs=["trả thưởng thông tin"],
                hard_violations=["HARD-004"],
                soft_suggestions=[],
                is_transition=True,
                override_count=0,
                debt_balance=0.0,
            )
        )

        record = manager.get_chapter_reading_power(1)
        assert record["hook_type"] == "móc câu kỳ vọng"
        assert "lộ thân phận" in record["coolpoint_patterns"]
        assert record["is_transition"] == 0  # SQLite lưu thành 0/1
        assert manager.get_chapter_reading_power(999) is None

        recent = manager.get_recent_reading_power(limit=2)
        assert len(recent) == 2

        pattern_stats = manager.get_pattern_usage_stats(last_n_chapters=5)
        assert pattern_stats.get("lộ thân phận") == 2

        hook_stats = manager.get_hook_type_stats(last_n_chapters=5)
        assert hook_stats.get("móc câu kỳ vọng") == 1

        # Tổng hợp nợ
        contract_id = manager.create_override_contract(
            OverrideContractMeta(
                chapter=3,
                constraint_type="SOFT_HOOK_STRENGTH",
                constraint_id="hook_strength",
                rationale_type="ARC_TIMING",
                rationale_text="sắp xếp nhịp điệu",
                payback_plan="sau này tăng cường",
                due_chapter=5,
                status="pending",
            )
        )
        manager.create_debt(
            ChaseDebtMeta(
                debt_type="hook_strength",
                original_amount=1.0,
                current_amount=1.0,
                interest_rate=0.1,
                source_chapter=3,
                due_chapter=4,
                override_contract_id=contract_id,
                status="active",
            )
        )
        manager.create_debt(
            ChaseDebtMeta(
                debt_type="micropayoff",
                original_amount=2.0,
                current_amount=2.0,
                interest_rate=0.1,
                source_chapter=3,
                due_chapter=4,
                override_contract_id=0,
                status="overdue",
            )
        )

        summary = manager.get_debt_summary()
        assert summary["active_debts"] == 1
        assert summary["overdue_debts"] == 1
        assert summary["pending_overrides"] >= 1
        assert summary["total_balance"] == summary["active_total"] + summary["overdue_total"]

        pending = manager.get_pending_overrides()
        assert any(o["id"] == contract_id for o in pending)
        pending_before = manager.get_pending_overrides(before_chapter=10)
        assert any(o["id"] == contract_id for o in pending_before)
        overdue_overrides = manager.get_overdue_overrides(current_chapter=6)
        assert any(o["id"] == contract_id for o in overdue_overrides)

        other_id = manager.create_override_contract(
            OverrideContractMeta(
                chapter=4,
                constraint_type="SOFT_EXPECTATION_OVERLOAD",
                constraint_id="expectation_count",
                rationale_type="EDITORIAL_INTENT",
                rationale_text="ý đồ của tác giả",
                payback_plan="sau này bù đủ",
                due_chapter=6,
                status="pending",
            )
        )
        assert manager.fulfill_override(other_id) is True
        assert manager.get_chapter_overrides(4)[0]["status"] == "fulfilled"

    def test_review_metrics_and_trends(self, temp_project):
        manager = IndexManager(temp_project)

        manager.save_review_metrics(
            ReviewMetrics(
                start_chapter=1,
                end_chapter=1,
                overall_score=48,
                dimension_scores={
                    "mật độ điểm sảng": 8,
                    "tính nhất quán thiết lập": 7,
                    "kiểm soát nhịp điệu": 7,
                    "khắc họa nhân vật": 8,
                    "tính liền mạch": 9,
                    "lực đọc tiếp": 9,
                },
                severity_counts={"critical": 0, "high": 1, "medium": 2, "low": 0},
                critical_issues=[],
                report_file="Báo-cáo-thẩm-định/Chương-1-1-báo-cáo-thẩm-định.md",
            )
        )
        manager.save_review_metrics(
            ReviewMetrics(
                start_chapter=2,
                end_chapter=2,
                overall_score=42,
                dimension_scores={
                    "mật độ điểm sảng": 6,
                    "tính nhất quán thiết lập": 8,
                    "kiểm soát nhịp điệu": 7,
                    "khắc họa nhân vật": 7,
                    "tính liền mạch": 7,
                    "lực đọc tiếp": 7,
                },
                severity_counts={"critical": 1, "high": 0, "medium": 1, "low": 2},
                critical_issues=["thiết lập tự mâu thuẫn"],
                report_file="Báo-cáo-thẩm-định/Chương-2-2-báo-cáo-thẩm-định.md",
            )
        )

        recent = manager.get_recent_review_metrics(limit=2)
        assert len(recent) == 2

        trends = manager.get_review_trend_stats(last_n=5)
        assert trends["count"] == 2
        assert trends["overall_avg"] > 0
        assert "mật độ điểm sảng" in trends["dimension_avg"]

    def test_writing_checklist_score_persistence_and_trend(self, temp_project):
        manager = IndexManager(temp_project)

        manager.save_writing_checklist_score(
            WritingChecklistScoreMeta(
                chapter=10,
                template="plot",
                total_items=6,
                required_items=4,
                completed_items=4,
                completed_required=3,
                total_weight=6.2,
                completed_weight=4.1,
                completion_rate=0.6667,
                score=78.5,
                score_breakdown={"weighted_completion_rate": 0.66},
                pending_items=["để móc câu cuối đoạn"],
            )
        )
        manager.save_writing_checklist_score(
            WritingChecklistScoreMeta(
                chapter=11,
                template="plot",
                total_items=6,
                required_items=4,
                completed_items=5,
                completed_required=4,
                total_weight=6.2,
                completed_weight=5.4,
                completion_rate=0.8333,
                score=86.0,
                score_breakdown={"weighted_completion_rate": 0.87},
                pending_items=[],
            )
        )

        one = manager.get_writing_checklist_score(10)
        assert one is not None
        assert one["chapter"] == 10
        assert one["score"] == 78.5

        recent = manager.get_recent_writing_checklist_scores(limit=2)
        assert len(recent) == 2
        assert recent[0]["chapter"] == 11

        trend = manager.get_writing_checklist_score_trend(last_n=5)
        assert trend["count"] == 2
        assert trend["score_avg"] > 0
        assert trend["completion_avg"] > 0

    def test_index_manager_cli(self, temp_project, monkeypatch, capsys):
        root = str(temp_project.project_root)
        manager = IndexManager(temp_project)

        # Dữ liệu nền
        manager.upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                tier="cốt lõi",
                current={"realm":"Đấu Giả"},
                first_appearance=1,
                last_appearance=1,
                is_protagonist=True,
            )
        )
        manager.upsert_entity(
            EntityMeta(
                id="yaolao",
                type="nhân vật",
                canonical_name="Dược Lão",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )

        manager.register_alias("Viêm Đế","xiaoyan","nhân vật")
        manager.add_chapter(
            ChapterMeta(
                chapter=1,
                title="điểm khởi đầu",
                location="Thiên Vân Tông",
                word_count=1000,
                characters=["xiaoyan"],
            )
        )
        manager.add_scenes(
            1,
            [
                SceneMeta(
                    chapter=1,
                    scene_index=1,
                    start_line=1,
                    end_line=20,
                    location="Thiên Vân Tông·Phòng bế quan",
                    summary="bế quan",
                    characters=["xiaoyan"],
                )
            ],
        )
        manager.record_appearance("xiaoyan", 1, ["Tiêu Viêm"], 1.0)
        manager.record_state_change(
            StateChangeMeta(
                entity_id="xiaoyan",
                field="realm",
                old_value="Đấu Giả",
                new_value="Đấu Sư",
                reason="đột phá",
                chapter=1,
            )
        )
        manager.upsert_relationship(
            RelationshipMeta(
                from_entity="xiaoyan",
                to_entity="yaolao",
                type="thầy trò",
                description="thu đồ đệ",
                chapter=1,
            )
        )

        # Lực đọc tiếp và nợ
        manager.save_chapter_reading_power(
            ChapterReadingPowerMeta(
                chapter=1,
                hook_type="móc câu kỳ vọng",
                hook_strength="medium",
                coolpoint_patterns=["lộ thân phận"],
                micropayoffs=["trả thưởng năng lực"],
                hard_violations=[],
                soft_suggestions=[],
            )
        )
        contract_id = manager.create_override_contract(
            OverrideContractMeta(
                chapter=1,
                constraint_type="SOFT_HOOK_STRENGTH",
                constraint_id="hook_strength",
                rationale_type="ARC_TIMING",
                rationale_text="sắp xếp nhịp điệu",
                payback_plan="sau này tăng cường",
                due_chapter=2,
                status="pending",
            )
        )
        debt_id = manager.create_debt(
            ChaseDebtMeta(
                debt_type="hook_strength",
                original_amount=1.0,
                current_amount=1.0,
                interest_rate=0.1,
                source_chapter=1,
                due_chapter=2,
                override_contract_id=contract_id,
                status="active",
            )
        )

        def run_cli(args):
            monkeypatch.setattr(sys, "argv", ["index_manager"] + args)
            index_manager_module.main()

        # Lệnh cơ bản
        run_cli(["--project-root", root, "stats"])
        run_cli(["--project-root", root, "get-chapter", "--chapter", "1"])
        run_cli(["--project-root", root, "get-chapter", "--chapter", "99"])
        run_cli(["--project-root", root, "recent-appearances", "--limit", "5"])
        run_cli(["--project-root", root, "entity-appearances", "--entity", "xiaoyan", "--limit", "5"])
        run_cli(["--project-root", root,"search-scenes","--location","Thiên Vân Tông","--limit","5"])

        # Xử lý chương
        run_cli(
            [
                "--project-root",
                root,
                "process-chapter",
                "--chapter",
                "2",
                "--title",
                "thí luyện",
                "--location",
                "bí cảnh",
                "--word-count",
                "1200",
                "--entities",
                json.dumps([{"id":"xiaoyan","mentions": ["Tiêu Viêm"]}], ensure_ascii=False),
                "--scenes",
                json.dumps(
                    [
                        {
                            "index": 1,
                            "start_line": 1,
                            "end_line": 10,
                            "location":"bí cảnh",
                            "summary":"mở màn",
                            "characters": ["xiaoyan"],
                        }
                    ],
                    ensure_ascii=False,
                ),
            ]
        )

        # Lệnh v5.1
        run_cli(["--project-root", root, "get-entity", "--id", "xiaoyan"])
        run_cli(["--project-root", root, "get-entity", "--id", "missing"])
        run_cli(["--project-root", root, "get-core-entities"])
        run_cli(["--project-root", root, "get-protagonist"])
        run_cli(
            ["--project-root", root, "get-entities-by-type", "--type", "nhân vật", "--include-archived"]
        )
        run_cli(["--project-root", root,"get-by-alias","--alias","Viêm Đế"])
        run_cli(["--project-root", root,"get-by-alias","--alias","không tồn tại"])
        run_cli(["--project-root", root, "get-aliases", "--entity", "xiaoyan"])
        run_cli(["--project-root", root,"register-alias","--alias","Viêm ca","--entity","xiaoyan","--type","nhân vật"])
        run_cli(["--project-root", root, "get-relationships", "--entity", "xiaoyan", "--direction", "from"])
        run_cli(["--project-root", root, "get-state-changes", "--entity", "xiaoyan", "--limit", "20"])
        run_cli(
            [
                "--project-root",
                root,
                "upsert-entity",
                "--data",
                json.dumps(
                    {
                        "id": "lintian",
                        "type": "nhân vật",
                        "canonical_name":"Lâm Thiên",
                        "tier": "trang trí",
                        "current": {"realm":"Đấu Giả"},
                    },
                    ensure_ascii=False,
                ),
            ]
        )
        run_cli(
            [
                "--project-root",
                root,
                "upsert-relationship",
                "--data",
                json.dumps(
                    {
                        "from_entity": "xiaoyan",
                        "to_entity": "lintian",
                        "type": "quen biết",
                        "description":"mới gặp",
                        "chapter": 2,
                    },
                    ensure_ascii=False,
                ),
            ]
        )
        run_cli(
            [
                "--project-root",
                root,
                "record-state-change",
                "--data",
                json.dumps(
                    {
                        "entity_id": "xiaoyan",
                        "field": "realm",
                        "old_value":"Đấu Giả",
                        "new_value":"Đấu Sư",
                        "reason":"đột phá",
                        "chapter": 2,
                    },
                    ensure_ascii=False,
                ),
            ]
        )

        # Lệnh v5.3
        run_cli(["--project-root", root, "get-debt-summary"])
        run_cli(["--project-root", root, "get-recent-reading-power", "--limit", "5"])
        run_cli(["--project-root", root, "get-chapter-reading-power", "--chapter", "1"])
        run_cli(["--project-root", root, "get-chapter-reading-power", "--chapter", "99"])
        run_cli(["--project-root", root, "get-pattern-usage-stats", "--last-n", "5"])
        run_cli(["--project-root", root, "get-hook-type-stats", "--last-n", "5"])
        run_cli(["--project-root", root, "get-pending-overrides"])
        run_cli(["--project-root", root, "get-overdue-overrides", "--current-chapter", "3"])
        run_cli(["--project-root", root, "get-active-debts"])
        run_cli(["--project-root", root, "get-overdue-debts", "--current-chapter", "3"])
        run_cli(["--project-root", root, "accrue-interest", "--current-chapter", "3"])
        run_cli(["--project-root", root, "pay-debt", "--debt-id", str(debt_id), "--amount", "0", "--chapter", "3"])
        run_cli(["--project-root", root, "pay-debt", "--debt-id", str(debt_id), "--amount", "5", "--chapter", "3"])
        run_cli(
            [
                "--project-root",
                root,
                "create-override-contract",
                "--data",
                json.dumps(
                    {
                        "chapter": 3,
                        "constraint_type": "SOFT_MICROPAYOFF",
                        "constraint_id": "micropayoff_count",
                        "rationale_type": "TRANSITIONAL_SETUP",
                        "rationale_text":"trải đệm",
                        "payback_plan":"sau này bù",
                        "due_chapter": 4,
                    },
                    ensure_ascii=False,
                ),
            ]
        )
        run_cli(
            [
                "--project-root",
                root,
                "create-debt",
                "--data",
                json.dumps(
                    {
                        "debt_type": "micropayoff",
                        "original_amount": 1.0,
                        "current_amount": 1.0,
                        "interest_rate": 0.1,
                        "source_chapter": 3,
                        "due_chapter": 4,
                        "override_contract_id": contract_id,
                    },
                    ensure_ascii=False,
                ),
            ]
        )
        run_cli(["--project-root", root, "fulfill-override", "--contract-id", str(contract_id)])
        run_cli(
            [
                "--project-root",
                root,
                "save-chapter-reading-power",
                "--data",
                json.dumps(
                    {
                        "chapter": 3,
                        "hook_type": "móc câu huyền nghi",
                        "hook_strength": "medium",
                        "coolpoint_patterns": ["tát mặt kẻ quyền uy"],
                        "micropayoffs": ["trả thưởng thông tin"],
                        "hard_violations": [],
                        "soft_suggestions": [],
                        "is_transition": False,
                        "override_count": 0,
                        "debt_balance": 0.0,
                    },
                    ensure_ascii=False,
                ),
            ]
        )

        review_payload = {
            "start_chapter": 1,
            "end_chapter": 1,
            "overall_score": 50,
            "dimension_scores": {
                "mật độ điểm sảng": 8,
                "tính nhất quán thiết lập": 7,
                "kiểm soát nhịp điệu": 8,
                "khắc họa nhân vật": 8,
                "tính liền mạch": 9,
                "lực đọc tiếp": 10,
            },
            "severity_counts": {"critical": 0, "high": 1, "medium": 2, "low": 0},
            "critical_issues": [],
            "report_file": "Báo-cáo-thẩm-định/Chương-1-1-báo-cáo-thẩm-định.md",
        }
        run_cli(
            [
                "--project-root",
                root,
                "save-review-metrics",
                "--data",
                json.dumps(review_payload, ensure_ascii=False),
            ]
        )
        run_cli(["--project-root", root, "get-recent-review-metrics", "--limit", "5"])
        run_cli(["--project-root", root, "get-review-trend-stats", "--last-n", "5"])

        checklist_payload = {
            "chapter": 5,
            "template": "plot",
            "total_items": 6,
            "required_items": 4,
            "completed_items": 4,
            "completed_required": 3,
            "total_weight": 6.5,
            "completed_weight": 4.8,
            "completion_rate": 0.6667,
            "score": 79.2,
            "score_breakdown": {"weighted_completion_rate": 0.73},
            "pending_items": ["đa dạng hóa móc câu"],
            "source": "context_manager",
        }
        run_cli(
            [
                "--project-root",
                root,
                "save-writing-checklist-score",
                "--data",
                json.dumps(checklist_payload, ensure_ascii=False),
            ]
        )
        run_cli(["--project-root", root, "get-writing-checklist-score", "--chapter", "5"])
        run_cli(["--project-root", root, "get-writing-checklist-score", "--chapter", "99"])
        run_cli(["--project-root", root, "get-recent-writing-checklist-scores", "--limit", "5"])
        run_cli(["--project-root", root, "get-writing-checklist-score-trend", "--last-n", "5"])

        capsys.readouterr()

    def test_index_manager_cli_rejects_json_file_outside_resolved_book_root(
        self, tmp_path, monkeypatch
    ):
        workspace = tmp_path / "workspace"
        workspace.mkdir()
        (workspace / ".git").mkdir()
        (workspace / ".claude").mkdir()
        project_root = workspace / "book"
        config = DataModulesConfig.from_project_root(project_root)
        config.ensure_dirs()
        _ensure_project_state(config)
        write_current_project_pointer(project_root, workspace_root=workspace)

        entities = project_root / "entities.json"
        outside_scenes = workspace / "scenes.json"
        entities.write_text("[]", encoding="utf-8")
        outside_scenes.write_text("[]", encoding="utf-8")

        monkeypatch.setattr(
            sys,
            "argv",
            [
                "index_manager",
                "--project-root",
                str(workspace),
                "process-chapter",
                "--chapter",
                "2",
                "--title",
                "thí luyện",
                "--location",
                "bí cảnh",
                "--word-count",
                "1200",
                "--entities",
                f"@{entities}",
                "--scenes",
                f"@{outside_scenes}",
            ],
        )

        with pytest.raises(ValueError, match="outside allowed directory"):
            index_manager_module.main()


class TestStyleSampler:
    """Kiểm thử mẫu văn phong"""

    def test_add_and_get_sample(self, temp_project):
        sampler = StyleSampler(temp_project)

        sample = StyleSample(
            id="ch100_s1",
            chapter=100,
            scene_type="chiến đấu",
            content="Tiêu Viêm tung một quyền...",
            score=0.85,
            tags=["chiến đấu","kịch liệt"]
        )
        assert sampler.add_sample(sample)

        results = sampler.get_samples_by_type("chiến đấu")
        assert len(results) == 1
        assert results[0].id == "ch100_s1"

    def test_extract_candidates(self, temp_project):
        sampler = StyleSampler(temp_project)

        scenes = [
            {"index": 1,"summary":"cảnh chiến đấu","content":"Tiêu Viêm tung một quyền, đấu khí như cầu vồng, đánh thẳng đối thủ lùi ba trượng, không khí xung quanh rung lên ong ong..." + "a" * 200}
        ]

        # Điểm thấp thì không trích
        candidates = sampler.extract_candidates(100, "", 70, scenes)
        assert len(candidates) == 0

        # Điểm cao thì trích
        candidates = sampler.extract_candidates(100, "", 85, scenes)
        assert len(candidates) == 1
        assert candidates[0].scene_type == "chiến đấu"

    def test_select_samples_for_chapter(self, temp_project):
        sampler = StyleSampler(temp_project)

        # Thêm vài mẫu
        for i in range(3):
            sampler.add_sample(StyleSample(
                id=f"battle_{i}",
                chapter=i,
                scene_type="chiến đấu",
                content=f"nội dung chiến đấu {i}",
                score=0.9,
                tags=[]
            ))

        samples = sampler.select_samples_for_chapter("Chương này có một trận chiến đấu kịch liệt")
        assert len(samples) <= 3
        assert all(s.scene_type == "chiến đấu" for s in samples)


class TestRAGAdapter:
    """Kiểm thử bộ điều hợp RAG (không gọi API)"""

    def test_bm25_search(self, temp_project):
        adapter = RAGAdapter(temp_project)

        # Chèn tay vài dữ liệu thử
        with adapter._get_conn() as conn:
            cursor = conn.cursor()

            # Chèn bản ghi vector (vector rỗng, chỉ kiểm tra BM25)
            cursor.execute("""
                INSERT INTO vectors (chunk_id, chapter, scene_index, content, embedding)
                VALUES (?, ?, ?, ?, ?)
            """, ("ch1_s1", 1, 1,"Tiêu Viêm tu luyện đấu khí ở Thiên Vân Tông", b""))

            cursor.execute("""
                INSERT INTO vectors (chunk_id, chapter, scene_index, content, embedding)
                VALUES (?, ?, ?, ?, ?)
            """, ("ch1_s2", 1, 2,"Dược Lão truyền thụ kỹ xảo luyện đan", b""))

            conn.commit()

            # Cập nhật chỉ mục BM25
            adapter._update_bm25_index(cursor,"ch1_s1","Tiêu Viêm tu luyện đấu khí ở Thiên Vân Tông")
            adapter._update_bm25_index(cursor,"ch1_s2","Dược Lão truyền thụ kỹ xảo luyện đan")
            conn.commit()

        # Tìm kiếm BM25
        results = adapter.bm25_search("Tiêu Viêm tu luyện", top_k=5)
        assert len(results) >= 1
        assert results[0].chunk_id == "ch1_s1"

    def test_tokenize(self, temp_project):
        adapter = RAGAdapter(temp_project)

        tokens = adapter._tokenize("Tiêu Viêm hello thế giới world")
        assert "tiêu" in tokens
        assert "viêm" in tokens
        assert "hello" in tokens
        assert "world" in tokens


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
