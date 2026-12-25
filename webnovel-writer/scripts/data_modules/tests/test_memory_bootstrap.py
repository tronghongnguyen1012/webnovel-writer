#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data_modules.config import DataModulesConfig
from data_modules.index_manager import EntityMeta, RelationshipMeta, StateChangeMeta, IndexManager
from data_modules.memory.bootstrap import bootstrap_from_index
from data_modules.memory.store import ScratchpadManager


def _cfg(tmp_path):
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    return cfg


def test_bootstrap_from_index_includes_state_changes_and_open_loops(tmp_path):
    cfg = _cfg(tmp_path)
    idx = IndexManager(cfg)
    idx.upsert_entity(
        EntityMeta(
            id="xiaoyan",
            type="nhân vật",
            canonical_name="Tiêu Viêm",
            current={"realm":"Đấu Giả"},
            first_appearance=1,
            last_appearance=2,
        )
    )
    idx.record_state_change(
        StateChangeMeta(
            entity_id="xiaoyan",
            field="realm",
            old_value="Đấu Giả",
            new_value="Đấu Sư",
            reason="đột phá",
            chapter=3,
        )
    )
    idx.record_state_change(
        StateChangeMeta(
            entity_id="xiaoyan",
            field="realm",
            old_value="Đấu Sư",
            new_value="Đại Đấu Sư",
            reason="lại đột phá",
            chapter=8,
        )
    )
    idx.upsert_relationship(
        RelationshipMeta(
            from_entity="xiaoyan",
            to_entity="yaolao",
            type="thầy trò",
            description="truyền nghề",
            chapter=2,
        )
    )

    summaries_dir = cfg.webnovel_dir / "summaries"
    summaries_dir.mkdir(parents=True, exist_ok=True)
    (summaries_dir / "ch0008.md").write_text(
        "## Tóm tắt cốt truyện\nnội dung\n\n## phục bút\n- hẹn ước ba năm\n- lai lịch ngọc bội bí ẩn\n",
        encoding="utf-8",
    )

    result = bootstrap_from_index(cfg)
    assert result["items_created"] > 0
    assert result["categories"].get("character_state", 0) >= 2
    assert result["categories"].get("open_loop", 0) >= 2

    store = ScratchpadManager(cfg)
    active_realm = store.query(category="character_state", subject="xiaoyan", status="active")
    assert any(item.field == "realm" and item.value == "Đại Đấu Sư" for item in active_realm)
    outdated_realm = store.query(category="character_state", subject="xiaoyan", status="outdated")
    assert any(item.field == "realm" and item.value == "Đấu Sư" for item in outdated_realm)
    loops = store.query(category="open_loop", status="active")
    assert any("hẹn ước ba năm" in item.value for item in loops)

