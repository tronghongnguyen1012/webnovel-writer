#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử tương thích Schema: bảo vệ hành vi của các bộ chiếu với schema mà LLM (DeepSeek v4pro) thực sự xuất ra.

Bối cảnh: prompt data-agent.md ghi `{"field": "realm", "new": "..."}`,
nhưng LLM thực tế xuất `{"field_path": "physical.condition", "new_value": "..."}`,
entity_deltas dùng `entity_type` thay vì `type`, payload của sự kiện open_loop_created không có `content`
mà có `description/loop_type/unanswered_question`.

Các test này dùng dạng đầu ra thật của DeepSeek v4pro làm fixture để bảo đảm bộ chiếu nhận cả schema cũ lẫn mới.
"""

import json

from data_modules.config import DataModulesConfig
from data_modules.memory.store import ScratchpadManager
from data_modules.memory_projection_writer import MemoryProjectionWriter
from data_modules.state_projection_writer import StateProjectionWriter
from data_modules.vector_projection_writer import VectorProjectionWriter


# ============================================================
# state_projection_writer: chấp nhận field_path / new_value
# ============================================================


def test_state_writer_accepts_field_path_alias(tmp_path):
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [
                {
                    "entity_id": "luming",
                    "field_path": "physical.condition",
                    "old_value":"suy yếu",
                    "new_value":"suy yếu (kéo dài)",
                    "change_type": "confirmed",
                }
            ],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    luming = payload["entity_state"]["luming"]
    # Đường dẫn lồng được mở thành từ điển
    assert luming["physical"]["condition"] == "suy yếu (kéo dài)"


def test_state_writer_accepts_flat_field_legacy(tmp_path):
    """schema field/new sẵn có cũng phải tiếp tục hoạt động (tương thích ngược)."""
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 3},
            "state_deltas": [{"entity_id":"x","field":"realm","new":"Đấu Sư"}],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["entity_state"]["x"]["realm"] == "Đấu Sư"


def test_state_writer_handles_array_value_in_field_path(tmp_path):
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    (tmp_path / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [
                {
                    "entity_id": "luming",
                    "field_path": "relationships.acquaintances",
                    "old_value": [],
                    "new_value": [
                        {"entity_id":"liu_dazhu","type":"tạp dịch cùng phòng"},
                        {"entity_id":"sun_wang","type":"tạp dịch cùng phòng"},
                    ],
                    "change_type": "initialize",
                }
            ],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    acquaintances = payload["entity_state"]["luming"]["relationships"]["acquaintances"]
    assert len(acquaintances) == 2
    assert acquaintances[0]["entity_id"] == "liu_dazhu"


def test_state_writer_mirrors_protagonist_state_when_entity_is_protagonist(tmp_path):
    """state_delta của thực thể nhân vật chính phải đồng bộ vào state.json:protagonist_state để đường đọc cũ vẫn dùng được."""
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    initial = {
        "protagonist_state": {
            "name":"Lục Minh",
            "power": {"realm": "", "layer": 1},
            "location": {"current": "", "last_chapter": 0},
            "golden_finger": {"name":"tri thức người xuyên không","level": 1,"cooldown": 0,"skills": []},
            "attributes": {},
        }
    }
    (tmp_path / ".webnovel" / "state.json").write_text(json.dumps(initial), encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [
                {"entity_id":"luming","field_path":"power.realm","new_value":"Luyện Khí tầng năm"},
                {
                    "entity_id": "luming",
                    "field_path": "location.current",
                    "new_value":"Tạp Dịch Viện Thanh Vân Tông",
                },
            ],
            "entity_deltas": [
                {
                    "entity_id": "luming",
                    "canonical_name":"Lục Minh",
                    "entity_type": "nhân vật",
                    "tier": "cốt lõi",
                    "is_protagonist": True,
                }
            ],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["protagonist_state"]["power"]["realm"] == "Luyện Khí tầng năm"
    assert payload["protagonist_state"]["location"]["current"] == "Tạp Dịch Viện Thanh Vân Tông"
    # name không được bị delta ghi đè
    assert payload["protagonist_state"]["name"] == "Lục Minh"


def test_state_writer_recognizes_protagonist_via_tier_zhujue(tmp_path):
    """LLM thực tế đánh dấu bằng tier='nhân vật chính' chứ không phải is_protagonist=True."""
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    initial = {
        "protagonist_state": {
            "name":"Lục Minh",
            "power": {"realm": "", "layer": 1},
        }
    }
    (tmp_path / ".webnovel" / "state.json").write_text(json.dumps(initial), encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 1},
            "state_deltas": [
                {"entity_id":"luming","field_path":"power.realm","new_value":"Luyện Khí tầng năm"},
            ],
            "entity_deltas": [
                {
                    "entity_id": "luming",
                    "canonical_name":"Lục Minh",
                    "entity_type": "nhân vật",
                    "tier": "nhân vật chính",
                }
            ],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["protagonist_state"]["power"]["realm"] == "Luyện Khí tầng năm"


def test_state_writer_recognizes_protagonist_via_canonical_name_match(tmp_path):
    """Không có tier lẫn is_protagonist thì dự phòng bằng cách khớp tên với state.protagonist_state.name."""
    (tmp_path / ".webnovel").mkdir(parents=True, exist_ok=True)
    initial = {"protagonist_state": {"name":"Lục Minh","power": {}}}
    (tmp_path / ".webnovel" / "state.json").write_text(json.dumps(initial), encoding="utf-8")
    writer = StateProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 1},
            "state_deltas": [
                {"entity_id":"luming","field_path":"power.realm","new_value":"Luyện Khí tầng năm"},
            ],
            "entity_deltas": [
                {"entity_id":"luming","canonical_name":"Lục Minh","entity_type":"nhân vật"}
            ],
        }
    )

    payload = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    assert payload["protagonist_state"]["power"]["realm"] == "Luyện Khí tầng năm"


# ============================================================
# index_manager.apply_entity_delta: nhận diện tier=nhân vật chính / entity_type
# ============================================================


def test_index_manager_marks_protagonist_via_tier_zhujue(tmp_path):
    """tier='nhân vật chính' thì phải tự đặt is_protagonist=True để get_protagonist tìm thấy."""
    from data_modules.index_manager import IndexManager

    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    manager = IndexManager(cfg)

    manager.apply_entity_delta(
        {
            "entity_id": "luming",
            "action": "upsert",
            "entity_type": "nhân vật",
            "tier": "nhân vật chính",
            "chapter": 1,
            "payload": {"name":"Lục Minh"},
        }
    )

    protagonist = manager.get_protagonist()
    assert protagonist is not None, "tier=nhân vật chính should be recognized as protagonist"
    assert protagonist["id"] == "luming"


def test_index_manager_preserves_entity_type_for_organization(tmp_path):
    """entity_deltas dùng entity_type='tổ chức' thì type trong chỉ mục cũng phải là 'tổ chức' chứ không phải 'nhân vật' mặc định."""
    from data_modules.index_manager import IndexManager

    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    manager = IndexManager(cfg)

    manager.apply_entity_delta(
        {
            "entity_id": "qingyun_zong",
            "action": "upsert",
            "entity_type": "tổ chức",
            "tier": "quan trọng",
            "chapter": 1,
            "payload": {"name":"Thanh Vân Tông"},
        }
    )

    entity = manager.get_entity("qingyun_zong")
    assert entity is not None
    assert entity["type"] == "tổ chức", f"expected type=tổ chức, got {entity['type']!r}"


def test_index_manager_uses_payload_name_when_canonical_name_missing(tmp_path):
    """LLM thực tế thường đặt tên ở payload.name thay vì canonical_name cấp ngoài."""
    from data_modules.index_manager import IndexManager

    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    manager = IndexManager(cfg)

    manager.apply_entity_delta(
        {
            "entity_id": "lu_ming",
            "action": "upsert",
            "entity_type": "nhân vật",
            "tier": "nhân vật chính",
            "chapter": 1,
            "payload": {"name":"Lục Minh"},
        }
    )

    entity = manager.get_entity("lu_ming")
    assert entity is not None
    assert entity["canonical_name"] == "Lục Minh", (
        f"expected canonical_name=Lục Minh, got {entity['canonical_name']!r}"
    )


def test_index_manager_corrects_entity_type_on_re_upsert(tmp_path):
    """Thực thể sẵn có bị phiên bản cũ gán nhầm là 'nhân vật' thì khi phát lại commit mới phải sửa được type thành 'tổ chức', v.v."""
    from data_modules.index_manager import IndexManager

    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    manager = IndexManager(cfg)

    # Mô phỏng lỗi cũ: ghi xuống với type='nhân vật' trước (dự phòng mặc định)
    manager.apply_entity_delta(
        {
            "entity_id": "qingyun_zong",
            "tier": "quan trọng",
            "chapter": 1,
            "payload": {"name":"Thanh Vân Tông"},
        }
    )
    entity = manager.get_entity("qingyun_zong")
    assert entity["type"] == "nhân vật"

    # Sau khi sửa, phát lại commit và truyền rõ entity_type='tổ chức'
    manager.apply_entity_delta(
        {
            "entity_id": "qingyun_zong",
            "entity_type": "tổ chức",
            "tier": "quan trọng",
            "chapter": 1,
            "payload": {"name":"Thanh Vân Tông"},
        }
    )
    entity = manager.get_entity("qingyun_zong")
    assert entity["type"] == "tổ chức", f"expected type=tổ chức after re-upsert, got {entity['type']!r}"


def test_index_manager_resolves_underscored_id_to_compact_entity(tmp_path):
    """Thực thể đăng ký là 'luming' thì truy vấn 'lu_ming' cũng phải tìm ra (dự phòng khi LLM đặt tên không nhất quán)."""
    from data_modules.index_manager import IndexManager

    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    manager = IndexManager(cfg)

    manager.apply_entity_delta(
        {
            "entity_id": "luming",
            "entity_type": "nhân vật",
            "tier": "nhân vật chính",
            "chapter": 1,
            "payload": {"name":"Lục Minh"},
        }
    )

    # Tra trực tiếp, vốn đã chạy được
    assert manager.get_entity("luming")["id"] == "luming"
    # Dự phòng chiều ngược, biến thể có dấu gạch dưới
    found = manager.get_entity("lu_ming")
    assert found is not None, "lu_ming should resolve to luming"
    assert found["id"] == "luming"


# ============================================================
# memory_writer: chấp nhận entity_type / field_path / loop description
# ============================================================


def test_memory_writer_preserves_entity_type_for_organization(tmp_path):
    """entity_deltas dùng trường entity_type thì tổ chức không được bị gán nhầm thành 'nhân vật'."""
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    writer = MemoryProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 1},
            "entity_deltas": [
                {
                    "entity_id": "qingyun_zong",
                    "action": "upsert",
                    "entity_type": "tổ chức",
                    "tier": "quan trọng",
                    "payload": {"name":"Thanh Vân Tông"},
                }
            ],
            "state_deltas": [],
            "accepted_events": [],
        }
    )

    store = ScratchpadManager(cfg)
    chars = store.query(category="character_state", status="active")
    qingyun = [x for x in chars if x.subject == "qingyun_zong"]
    assert qingyun, "qingyun_zong entity should be recorded"
    assert qingyun[0].payload.get("type") == "tổ chức", (
        f"expected type=tổ chức, got {qingyun[0].payload.get('type')!r}"
    )


def test_memory_writer_accepts_field_path_in_state_delta(tmp_path):
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    writer = MemoryProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [
                {
                    "entity_id": "luming",
                    "field_path": "physical.condition",
                    "old_value":"suy yếu",
                    "new_value":"suy yếu (kéo dài)",
                }
            ],
            "entity_deltas": [],
            "accepted_events": [],
        }
    )

    store = ScratchpadManager(cfg)
    chars = store.query(category="character_state", status="active")
    assert any(
        x.subject == "luming" and "physical" in x.field for x in chars
    ), [(x.subject, x.field) for x in chars]


def test_memory_writer_extracts_open_loop_from_description_when_no_content(tmp_path):
    """payload của sự kiện open_loop_created không có content thì lấy từ description / unanswered_question."""
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    writer = MemoryProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [],
            "entity_deltas": [],
            "accepted_events": [
                {
                    "event_id": "evt_002",
                    "chapter": 2,
                    "event_type": "open_loop_created",
                    "subject": "luming",
                    "payload": {
                        "description":"Lục Minh phát hiện giấy nợ'một thức ba bản'điều khoản, thân phận người bảo lãnh là bí ẩn",
                        "loop_type":"huyền nghi thân phận",
                        "unanswered_question":"Người bảo lãnh là ai? Ai đưa nguyên thân đi ký giấy nợ?",
                        "narrative_weight": "major",
                    },
                }
            ],
        }
    )

    store = ScratchpadManager(cfg)
    loops = store.query(category="open_loop", status="active")
    assert loops, "open_loop should be recorded"
    # subject phải là nội dung huyền nghi có nghĩa, không được là 'luming' (dự phòng lấy từ event.subject)
    contents = [x.subject for x in loops]
    assert any("Người bảo lãnh" in c or "giấy nợ" in c or "thân phận" in c for c in contents), (
        f"expected meaningful loop content, got {contents}"
    )


def test_memory_writer_extracts_world_rule_from_rule_content(tmp_path):
    """Sự kiện world_rule_revealed dùng rule_content / description thì phải vào được ký ức world_rule."""
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    writer = MemoryProjectionWriter(tmp_path)

    writer.apply(
        {
            "meta": {"status": "accepted", "chapter": 2},
            "state_deltas": [],
            "entity_deltas": [],
            "accepted_events": [
                {
                    "event_id": "evt_003",
                    "chapter": 2,
                    "event_type": "world_rule_revealed",
                    "subject": "luming",
                    "payload": {
                        "description":"Ba khoảng trống lớn của thị trường vay mượn Thanh Vân Thành",
                        "rule_category":"tài chính/kinh tế",
                        "rule_content":"lũng đoạn lãi suất, không có hệ thống tín dụng, đòi nợ bằng bạo lực",
                    },
                }
            ],
        }
    )

    store = ScratchpadManager(cfg)
    rules = store.query(category="world_rule", status="active")
    assert rules
    rule_texts = [x.value for x in rules]
    assert any("lãi suất" in r or "tín dụng" in r or "tài chính" in r or "vay mượn" in r for r in rule_texts), (
        f"expected meaningful rule text, got {rule_texts}"
    )


# ============================================================
# vector_projection_writer: chấp nhận description / new_state
# ============================================================


def test_vector_writer_handles_character_state_changed_with_description():
    writer = VectorProjectionWriter.__new__(VectorProjectionWriter)
    event = {
        "event_type": "character_state_changed",
        "chapter": 2,
        "subject": "luming",
        "payload": {
            "description":"Lục Minh nhận ra mình là người duy nhất trên thế giới này hiểu tài chính",
            "previous_state":"ngơ ngác vì vừa xuyên không",
            "new_state":"kích hoạt nhận thức",
            "narrative_weight": "pivotal",
        },
    }
    text = writer._event_to_text(event)
    assert text, "should produce non-empty text"
    assert "Chương 2" in text
    assert "luming" in text or "Lục Minh" in text or "nhận thức" in text or "tài chính" in text


# ============================================================
# Tích hợp: dùng commit payload thật do DeepSeek xuất để chạy trọn chuỗi chiếu
# ============================================================


def test_integration_real_deepseek_commit_projects_full_state(tmp_path):
    """Đầu cuối: kết hợp bộ chiếu state + memory xử lý commit payload thật, xác nhận mọi dữ liệu vào đúng chỗ."""
    cfg = DataModulesConfig.from_project_root(tmp_path)
    cfg.ensure_dirs()
    (tmp_path / ".webnovel" / "state.json").write_text(
        json.dumps(
            {
                "protagonist_state": {
                    "name":"Lục Minh",
                    "power": {"realm": "", "layer": 1},
                    "location": {"current": ""},
                }
            }
        ),
        encoding="utf-8",
    )

    # Trích đầu ra thật của DeepSeek v4pro
    real_payload = {
        "meta": {"status": "accepted", "chapter": 2},
        "state_deltas": [
            {
                "entity_id": "luming",
                "field_path": "physical.condition",
                "old_value":"suy yếu",
                "new_value":"suy yếu (kéo dài)",
                "change_type": "confirmed",
            },
            {
                "entity_id": "luming",
                "field_path": "knowledge.lending_ecosystem",
                "old_value":"chỉ biết có nợ Diêm Vương",
                "new_value":"bản đồ thị trường hoàn chỉnh",
                "change_type": "initialize",
            },
        ],
        "entity_deltas": [
            {
                "entity_id": "luming",
                "action": "upsert",
                "entity_type": "nhân vật",
                "tier": "cốt lõi",
                "is_protagonist": True,
                "payload": {"name":"Lục Minh"},
            },
            {
                "entity_id": "qingyun_zong",
                "action": "upsert",
                "entity_type": "tổ chức",
                "tier": "quan trọng",
                "payload": {"name":"Thanh Vân Tông"},
            },
            {
                "entity_id": "heishi_fangshi",
                "action": "upsert",
                "entity_type": "địa điểm",
                "tier": "quan trọng",
                "payload": {"name":"phường thị Hắc Thạch"},
            },
        ],
        "accepted_events": [
            {
                "event_id": "evt_ch002_guarantor_mystery",
                "chapter": 2,
                "event_type": "open_loop_created",
                "subject": "luming",
                "payload": {
                    "description":"thân phận người bảo lãnh chưa rõ",
                    "loop_type":"huyền nghi thân phận",
                    "unanswered_question":"Người bảo lãnh là ai?",
                },
            }
        ],
    }

    StateProjectionWriter(tmp_path).apply(real_payload)
    MemoryProjectionWriter(tmp_path).apply(real_payload)

    state = json.loads((tmp_path / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    # entity_state phải có nội dung (không còn là {})
    assert state["entity_state"], "entity_state should not be empty"
    assert "luming" in state["entity_state"]
    # Trường của nhân vật chính phản chiếu sang protagonist_state, không bị mất
    assert state["protagonist_state"]["name"] == "Lục Minh"

    # memory_scratchpad: tổ chức và địa điểm không được bị gán nhầm
    store = ScratchpadManager(cfg)
    chars = store.query(category="character_state", status="active")
    by_id = {x.subject: x for x in chars}
    assert by_id["qingyun_zong"].payload.get("type") == "tổ chức"
    assert by_id["heishi_fangshi"].payload.get("type") == "địa điểm"

    # open_loop phải có nội dung có nghĩa (không được là 'luming')
    loops = store.query(category="open_loop", status="active")
    contents = [x.subject for x in loops]
    assert any("Người bảo lãnh" in c or "huyền nghi thân phận" in c for c in contents), contents
