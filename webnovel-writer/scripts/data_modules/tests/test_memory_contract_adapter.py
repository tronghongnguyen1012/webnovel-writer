#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử tích hợp MemoryContractAdapter."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

# Bảo đảm scripts/ nằm trong sys.path
_scripts_dir = str(Path(__file__).resolve().parent.parent.parent)
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

from data_modules.config import DataModulesConfig
from data_modules.memory_contract import (
    CommitResult,
    ContextPack,
    EntitySnapshot,
    MemoryContract,
    OpenLoop,
    Rule,
    TimelineEvent,
)
from data_modules.memory_contract_adapter import MemoryContractAdapter


def _make_project(tmp_path: Path) -> DataModulesConfig:
    """Tạo cấu trúc dự án tối thiểu và trả về cấu hình."""
    webnovel_dir = tmp_path / ".webnovel"
    webnovel_dir.mkdir(parents=True, exist_ok=True)
    (webnovel_dir / "state.json").write_text("{}", encoding="utf-8")
    (webnovel_dir / "summaries").mkdir(exist_ok=True)
    return DataModulesConfig.from_project_root(tmp_path)


class TestAdapterSatisfiesProtocol:
    def test_isinstance_check(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert isinstance(adapter, MemoryContract)


class TestReadSummary:
    def test_read_existing_summary(self, tmp_path):
        cfg = _make_project(tmp_path)
        summary_dir = cfg.webnovel_dir / "summaries"
        summary_dir.mkdir(parents=True, exist_ok=True)
        (summary_dir / "ch0010.md").write_text("Chương 10tóm tắt", encoding="utf-8")

        adapter = MemoryContractAdapter(cfg)
        text = adapter.read_summary(10)
        assert text == "Chương 10tóm tắt"

    def test_read_missing_summary(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert adapter.read_summary(999) == ""


class TestQueryEntity:
    def test_query_nonexistent_entity(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert adapter.query_entity("nobody") is None

    def test_query_existing_entity(self, tmp_path):
        cfg = _make_project(tmp_path)
        # Ghi state.json có thực thể
        state = {
            "entities_v3": {
                "nhân vật": {
                    "xiaoyan": {
                        "name":"Tiêu Viêm",
                        "tier": "cốt lõi",
                        "aliases": ["hắn"],
                        "realm":"Đấu Đế",
                        "first_appearance": 1,
                        "last_appearance": 100,
                    }
                }
            },
            "state_changes": [
                {"entity_id":"xiaoyan","field":"realm","old":"Đấu Thánh","new":"Đấu Đế","chapter": 100}
            ],
        }
        (cfg.state_file).write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

        adapter = MemoryContractAdapter(cfg)
        snap = adapter.query_entity("xiaoyan")
        assert snap is not None
        assert snap.name == "Tiêu Viêm"
        assert snap.type == "nhân vật"
        assert snap.tier == "cốt lõi"
        assert "hắn" in snap.aliases
        assert len(snap.recent_state_changes) == 1


class TestQueryRules:
    def test_query_rules_empty(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert adapter.query_rules() == []

    def test_query_rules_with_data(self, tmp_path):
        cfg = _make_project(tmp_path)
        # Ghi dữ liệu scratchpad
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        store.upsert_item(MemoryItem(
            id="rule-1", layer="semantic", category="world_rule",
            subject="Hệ-thống-sức-mạnh", field="số lượng dị hỏa", value="23loại",
            status="active", source_chapter=1,
        ))

        adapter = MemoryContractAdapter(cfg)
        rules = adapter.query_rules()
        assert len(rules) == 1
        assert rules[0].value == "23loại"
        assert rules[0].domain == "Hệ-thống-sức-mạnh"

    def test_query_rules_filter_by_domain(self, tmp_path):
        cfg = _make_project(tmp_path)
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        store.upsert_item(MemoryItem(
            id="rule-1", layer="semantic", category="world_rule",
            subject="Hệ-thống-sức-mạnh", field="số lượng dị hỏa", value="23loại",
            status="active", source_chapter=1,
        ))
        store.upsert_item(MemoryItem(
            id="rule-2", layer="semantic", category="world_rule",
            subject="cấu trúc xã hội", field="số lượng đế quốc", value="4",
            status="active", source_chapter=2,
        ))

        adapter = MemoryContractAdapter(cfg)
        rules = adapter.query_rules(domain="Hệ-thống-sức-mạnh")
        assert len(rules) == 1
        assert rules[0].field == "số lượng dị hỏa"


class TestGetOpenLoops:
    def test_get_open_loops_empty(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert adapter.get_open_loops() == []

    def test_get_open_loops_with_data(self, tmp_path):
        cfg = _make_project(tmp_path)
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        store.upsert_item(MemoryItem(
            id="ol-1", layer="semantic", category="open_loop",
            subject="hẹn ước ba năm", field="", value="hẹn ước ba năm giữa Tiêu Viêm và Nạp Lan Yên Nhiên",
            status="active", source_chapter=1,
            payload={"expected_payoff":"đại hội","urgency": 0.9},
        ))

        adapter = MemoryContractAdapter(cfg)
        loops = adapter.get_open_loops()
        assert len(loops) == 1
        assert loops[0].content == "hẹn ước ba năm giữa Tiêu Viêm và Nạp Lan Yên Nhiên"
        assert loops[0].urgency == 0.9

    def test_get_open_loops_with_string_urgency_does_not_crash(self, tmp_path):
        """Hồi quy: khi data-agent xuất urgency dạng chuỗi, cả loạt phục bút không được bị nuốt mất.

        Nguyên nhân gốc: ``get_open_loops`` gọi ``float("high")`` và ném
        ``ValueError``, ``except`` bên ngoài trả về ``[]`` nên mọi phục bút cùng biến mất.
        """
        cfg = _make_project(tmp_path)
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        # Mô phỏng ba giá trị chuỗi điển hình do LLM ghi, kèm một giá trị số bình thường
        for idx, urgency in enumerate(["high", "medium", "low", 75]):
            store.upsert_item(MemoryItem(
                id=f"ol-str-{idx}",
                layer="semantic",
                category="open_loop",
                subject=f"loop-{idx}",
                field="",
                value=f"phục bút {idx}",
                status="active",
                source_chapter=idx + 1,
                payload={"urgency": urgency, "expected_payoff": ""},
            ))

        adapter = MemoryContractAdapter(cfg)
        loops = adapter.get_open_loops()
        # Then chốt: trả về đủ 4 mục, không vì một chuỗi kích hoạt except mà mất cả loạt
        assert len(loops) == 4
        urgencies = sorted(loop.urgency for loop in loops)
        # high=100, medium=60, low=20, số=75 → sau khi sắp xếp phải là [20, 60, 75, 100]
        assert urgencies == [20.0, 60.0, 75.0, 100.0]


class TestGetTimeline:
    def test_get_timeline_empty(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        assert adapter.get_timeline(1, 100) == []

    def test_get_timeline_filters_by_range(self, tmp_path):
        cfg = _make_project(tmp_path)
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        for ch in [5, 10, 50, 100]:
            store.upsert_item(MemoryItem(
                id=f"tl-{ch}", layer="semantic", category="timeline",
                subject="sự kiện", field=f"thời điểm chương {ch}", value=f"sự kiện {ch}",
                status="active", source_chapter=ch,
            ))

        adapter = MemoryContractAdapter(cfg)
        events = adapter.get_timeline(8, 55)
        assert len(events) == 2
        assert events[0].chapter == 10
        assert events[1].chapter == 50


class TestLoadContext:
    def test_load_context_returns_context_pack(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(10)
        assert isinstance(pack, ContextPack)
        assert pack.chapter == 10

    def test_load_context_includes_protagonist(self, tmp_path):
        cfg = _make_project(tmp_path)
        state = {
            "progress": {"current_chapter": 9},
            "protagonist_state": {"location":"Học viện Già Nam","power": {"realm":"Đấu Sư"}},
        }
        cfg.state_file.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(10)
        assert "protagonist" in pack.sections
        assert pack.sections["protagonist"]["location"] == "Học viện Già Nam"
        assert "progress" in pack.sections

    def test_load_context_includes_recent_summaries(self, tmp_path):
        cfg = _make_project(tmp_path)
        summary_dir = cfg.webnovel_dir / "summaries"
        summary_dir.mkdir(parents=True, exist_ok=True)
        (summary_dir / "ch0008.md").write_text("Chương 8nội dung tóm tắt", encoding="utf-8")
        (summary_dir / "ch0009.md").write_text("Chương 9nội dung tóm tắt", encoding="utf-8")

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(10)
        assert "recent_summaries" in pack.sections
        assert "ch0008" in pack.sections["recent_summaries"]
        assert "ch0009" in pack.sections["recent_summaries"]

    def test_load_context_includes_rules_and_loops(self, tmp_path):
        cfg = _make_project(tmp_path)
        from data_modules.memory.schema import MemoryItem
        from data_modules.memory.store import ScratchpadManager

        store = ScratchpadManager(cfg)
        store.upsert_item(MemoryItem(
            id="rule-1", layer="semantic", category="world_rule",
            subject="Hệ-thống-sức-mạnh", field="dị hỏa", value="23loại",
            status="active", source_chapter=1,
        ))
        store.upsert_item(MemoryItem(
            id="ol-1", layer="semantic", category="open_loop",
            subject="hẹn ước ba năm", field="", value="hẹn ước ba năm giữa Tiêu Viêm và Nạp Lan Yên Nhiên",
            status="active", source_chapter=1,
        ))

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(10)
        assert "active_rules" in pack.sections
        assert len(pack.sections["active_rules"]) == 1
        assert "urgent_loops" in pack.sections
        assert len(pack.sections["urgent_loops"]) == 1

    def test_load_context_includes_story_runtime_sections(self, tmp_path):
        cfg = _make_project(tmp_path)
        story_root = tmp_path / ".story-system"
        (story_root / "chapters").mkdir(parents=True, exist_ok=True)
        (story_root / "volumes").mkdir(parents=True, exist_ok=True)
        (story_root / "reviews").mkdir(parents=True, exist_ok=True)
        (story_root / "commits").mkdir(parents=True, exist_ok=True)

        (story_root / "MASTER_SETTING.json").write_text(
            json.dumps(
                {
                    "meta": {"contract_type": "MASTER_SETTING"},
                    "route": {"primary_genre": "Huyền huyễn"},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        (story_root / "volumes" / "volume_001.json").write_text(
            json.dumps({"meta": {"contract_type": "VOLUME_BRIEF"}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "chapters" / "chapter_003.json").write_text(
            json.dumps({"meta": {"contract_type": "CHAPTER_BRIEF", "chapter": 3}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "reviews" / "chapter_003.review.json").write_text(
            json.dumps({"meta": {"contract_type": "REVIEW_CONTRACT", "chapter": 3}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "commits" / "chapter_003.commit.json").write_text(
            json.dumps(
                {
                    "meta": {"chapter": 3, "status": "accepted"},
                    "provenance": {"write_fact_role": "chapter_commit"},
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(3)

        assert pack.sections["story_contracts"]["master"]["route"]["primary_genre"] == "Huyền huyễn"
        assert pack.sections["runtime_status"]["primary_write_source"] == "chapter_commit"
        assert pack.sections["latest_commit"]["meta"]["status"] == "accepted"

    def test_load_context_genre_profile_fallback_reads_project_info(self, tmp_path):
        cfg = _make_project(tmp_path)
        (cfg.webnovel_dir / "state.json").write_text(
            json.dumps({"project_info": {"genre": "Quy tắc quái đàm"}}, ensure_ascii=False),
            encoding="utf-8",
        )
        refs_dir = tmp_path / ".claude" / "references"
        refs_dir.mkdir(parents=True, exist_ok=True)
        (refs_dir / "genre-profiles.md").write_text("## Quy tắc quái đàm\n- quy tắc là trên hết", encoding="utf-8")

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(1)

        assert "quy tắc là trên hết" in pack.sections["genre_profile_excerpt"]

    def test_load_context_prefers_actual_latest_commit_status(self, tmp_path):
        cfg = _make_project(tmp_path)
        story_root = tmp_path / ".story-system"
        (story_root / "chapters").mkdir(parents=True, exist_ok=True)
        (story_root / "reviews").mkdir(parents=True, exist_ok=True)
        (story_root / "commits").mkdir(parents=True, exist_ok=True)
        (story_root / "MASTER_SETTING.json").write_text(
            json.dumps({"meta": {"contract_type": "MASTER_SETTING"}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "chapters" / "chapter_003.json").write_text(
            json.dumps({"meta": {"contract_type": "CHAPTER_BRIEF", "chapter": 3}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "reviews" / "chapter_003.review.json").write_text(
            json.dumps({"meta": {"contract_type": "REVIEW_CONTRACT", "chapter": 3}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "commits" / "chapter_002.commit.json").write_text(
            json.dumps({"meta": {"chapter": 2, "status": "accepted"}}, ensure_ascii=False),
            encoding="utf-8",
        )
        (story_root / "commits" / "chapter_003.commit.json").write_text(
            json.dumps({"meta": {"chapter": 3, "status": "rejected"}}, ensure_ascii=False),
            encoding="utf-8",
        )

        adapter = MemoryContractAdapter(cfg)
        pack = adapter.load_context(3)

        assert pack.sections["latest_commit"]["meta"]["status"] == "rejected"
        assert pack.sections["runtime_status"]["latest_accepted_commit"]["meta"]["status"] == "accepted"


class TestCommitChapter:
    def test_commit_chapter_basic(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)
        result = adapter.commit_chapter(1, {
            "entities_appeared": [{"id": "xiaoyan", "type": "nhân vật"}],
            "entities_new": [],
            "state_changes": [],
            "relationships_new": [],
        })
        assert isinstance(result, CommitResult)
        assert result.chapter == 1
        assert result.entities_updated == 1

    def test_commit_chapter_delegates_to_chapter_commit_mainline(self, tmp_path):
        cfg = _make_project(tmp_path)
        adapter = MemoryContractAdapter(cfg)

        result = adapter.commit_chapter(
            3,
            {
                "review_result": {"blocking_count": 0},
                "fulfillment_result": {
                    "planned_nodes": ["phát hiện cạm bẫy"],
                    "covered_nodes": ["phát hiện cạm bẫy"],
                    "missed_nodes": [],
                    "extra_nodes": [],
                },
                "disambiguation_result": {"pending": []},
                "extraction_result": {
                    "state_deltas": [],
                    "entity_deltas": [],
                    "accepted_events": [],
                    "summary_text": "Tóm tắt chương này",
                },
            },
        )

        assert (tmp_path / ".story-system" / "commits" / "chapter_003.commit.json").is_file()
        assert result.chapter == 3
        assert "commit_status=accepted" in result.warnings


class TestLoadContextAuthorStyle:
    """issue #131: load_context phải đọc project_memory.json và Khế-ước-văn-phong.md."""

    def _write_memory(self, tmp_path: Path, patterns) -> None:
        (tmp_path / ".webnovel" / "project_memory.json").write_text(
            json.dumps({"patterns": patterns}, ensure_ascii=False), encoding="utf-8"
        )

    def test_author_style_patterns_present(self, tmp_path):
        cfg = _make_project(tmp_path)
        self._write_memory(
            tmp_path,
            [
                {
                    "pattern_type":"phong cách viết",
                    "description":"Cấm cách chỉ mơ hồ như “có thứ gì đó”.",
                    "source_chapter": 1,
                    "importance": "5",
                },
                {
                    "pattern_type":"nhịp điệu",
                    "description":"Trong ba đoạn mở đầu bắt buộc phải vào xung đột.",
                    "importance": "low",
                },
            ],
        )
        pack = MemoryContractAdapter(cfg).load_context(chapter=3)
        section = pack.sections.get("author_style_patterns")
        assert section, "load_context không trả về author_style_patterns (nội dung chính của issue #131)"
        assert any("cách chỉ mơ hồ" in str(p.get("description","")) for p in section)

    def test_patterns_sorted_by_importance_and_capped(self, tmp_path):
        cfg = _make_project(tmp_path)
        patterns = [
            {"pattern_type":"thấp","description": f"quy tắc ưu tiên thấp{i}","importance":"low"}
            for i in range(12)
        ]
        patterns.append(
            {"pattern_type":"cao","description":"quy tắc quan trọng nhất","importance":"5"}
        )
        self._write_memory(tmp_path, patterns)
        pack = MemoryContractAdapter(cfg).load_context(chapter=2)
        section = pack.sections["author_style_patterns"]
        assert len(section) <= 10, "patterns không được cắt theo ngân sách token"
        assert section[0]["description"] == "quy tắc quan trọng nhất", "mục quan trọng cao không được xếp lên đầu"

    def test_style_contract_present(self, tmp_path):
        cfg = _make_project(tmp_path)
        settings = tmp_path / "Thiết-lập"
        settings.mkdir(exist_ok=True)
        (settings / "Khế-ước-văn-phong.md").write_text("Ưu tiên câu ngắn, ít dùng thành ngữ.", encoding="utf-8")
        pack = MemoryContractAdapter(cfg).load_context(chapter=2)
        assert "Ưu tiên câu ngắn" in str(pack.sections.get("style_contract",""))

    def test_absent_files_sections_omitted(self, tmp_path):
        cfg = _make_project(tmp_path)
        pack = MemoryContractAdapter(cfg).load_context(chapter=2)
        assert "author_style_patterns" not in pack.sections
        assert "style_contract" not in pack.sections

    def test_malformed_memory_does_not_crash(self, tmp_path):
        cfg = _make_project(tmp_path)
        (tmp_path / ".webnovel" / "project_memory.json").write_text(
            "{broken json", encoding="utf-8"
        )
        pack = MemoryContractAdapter(cfg).load_context(chapter=2)
        assert "author_style_patterns" not in pack.sections
