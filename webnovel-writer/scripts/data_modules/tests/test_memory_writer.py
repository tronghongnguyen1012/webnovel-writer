#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from data_modules.config import DataModulesConfig
from data_modules.memory.store import ScratchpadManager
from data_modules.memory.writer import MemoryWriter


def _cfg(tmp_path):
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    return cfg


def test_writer_stage2_mapping(tmp_path):
    cfg = _cfg(tmp_path)
    writer = MemoryWriter(cfg)
    result = {
        "entities_new": [{"suggested_id":"yaolao","name":"Dược Lão","type":"nhân vật","tier":"quan trọng"}],
        "state_changes": [{"entity_id":"xiaoyan","field":"realm","old":"Đấu Giả","new":"Đấu Sư"}],
        "relationships_new": [{"from":"xiaoyan","to":"yaolao","type":"thầy trò","description":"thu đồ đệ"}],
        "chapter_meta": {"hook": {"content":"hẹn ước ba năm sắp tới","type":"móc câu huyền nghi","strength":"strong"}},
    }
    summary = writer.update_from_chapter_result(12, result)
    assert summary["items_added"] >= 4
    store = ScratchpadManager(cfg)
    chars = store.query(category="character_state", status="active")
    assert any(x.subject == "xiaoyan" and x.field == "realm" for x in chars)
    rels = store.query(category="relationship", status="active")
    assert any(x.subject == "xiaoyan" and x.field == "yaolao" for x in rels)


def test_writer_stage4_memory_facts_mapping(tmp_path):
    cfg = _cfg(tmp_path)
    writer = MemoryWriter(cfg)
    result = {
        "memory_facts": {
            "timeline_events": [{"event":"Tiêu Viêm rời Thiên Vân Tông","chapter": 100,"time_hint":"đêm trước hẹn ước ba năm"}],
            "world_rules": [{"rule":"hệ thống tu luyện chín cảnh giới","scope":"global","domain":"Hệ thống tu luyện","field":"phân chia cảnh giới"}],
            "open_loops": [{"content":"hẹn ước ba năm","status":"active","urgency": 80}],
            "reader_promises": [{"content":"Nạp Lan Yên Nhiên sẽ xuất hiện","type":"encounter","target":"Nạp Lan Yên Nhiên"}],
        }
    }
    summary = writer.update_from_chapter_result(100, result)
    assert summary["items_added"] >= 4
    store = ScratchpadManager(cfg)
    assert store.query(category="timeline", status="active")
    assert store.query(category="world_rule", status="active")
    assert store.query(category="open_loop", status="active")
    assert store.query(category="reader_promise", status="active")

