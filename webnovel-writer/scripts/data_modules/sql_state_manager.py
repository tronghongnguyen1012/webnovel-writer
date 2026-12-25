#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SQL State Manager - module quản lý trạng thái bằng SQLite (v5.4)

Mở rộng từ IndexManager, cung cấp giao diện cấp cao tương thích StateManager,
lưu dữ liệu lớn (thực thể, biệt danh, biến đổi trạng thái, quan hệ) vào SQLite thay vì JSON.

Mục tiêu (có từ v5.1, giữ ở v5.4):
- Thay các trường dữ liệu lớn trong state.json
- Giữ tương thích giao diện với Data Agent / Context Agent
- Hỗ trợ ghi tăng dần và truy vấn khi cần
"""

import json
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime

from .index_manager import (
    IndexManager,
    EntityMeta,
    StateChangeMeta,
    RelationshipMeta,
    RelationshipEventMeta,
)
from .config import get_config
from .observability import safe_log_tool_call


@dataclass
class EntityData:
    """Dữ liệu thực thể (đầu vào của Data Agent)"""
    id: str
    type: str  # nhân vật/địa điểm/vật phẩm/thế lực/chiêu thức
    name: str
    tier: str = "trang trí"
    desc: str = ""
    current: Dict[str, Any] = field(default_factory=dict)
    aliases: List[str] = field(default_factory=list)
    first_appearance: int = 0
    last_appearance: int = 0
    is_protagonist: bool = False


class SQLStateManager:
    """
    Trình quản lý trạng thái SQLite (có từ v5.1, giữ ở v5.4)

    Cung cấp giao diện tương thích StateManager, nhưng dữ liệu nằm trong SQLite (index.db).
    Dùng để thay các cấu trúc dữ liệu phình to trong state.json.

    Cách dùng:
    ```python
    manager = SQLStateManager(config)

    # Ghi thực thể
    manager.upsert_entity(EntityData(
        id="xiaoyan",
        type="nhân vật",
        name="Tiêu Viêm",
        tier="cốt lõi",
        current={"realm": "Đấu Sư", "location": "Thiên Vân Tông"},
        aliases=["Tiểu Viêm Tử", "phế vật"],
        is_protagonist=True
    ))

    # Ghi biến đổi trạng thái
    manager.record_state_change(
        entity_id="xiaoyan",
        field="realm",
        old_value="Đấu Giả",
        new_value="Đấu Sư",
        reason="bế quan đột phá",
        chapter=100
    )

    # Ghi quan hệ
    manager.upsert_relationship(
        from_entity="xiaoyan",
        to_entity="yaolao",
        type="thầy trò",
        description="Dược Lão thu Tiêu Viêm làm đồ đệ",
        chapter=5
    )

    # Đọc
    protagonist = manager.get_protagonist()
    core_entities = manager.get_core_entities()
    changes = manager.get_recent_state_changes(limit=50)
    ```
    """

    # Các loại thực thể có từ v5.0
    ENTITY_TYPES = ["nhân vật", "địa điểm", "vật phẩm", "thế lực", "chiêu thức"]

    def __init__(self, config=None):
        self.config = config or get_config()
        self._index_manager = IndexManager(config)

    def _unique_aliases(self, *groups: Any) -> List[str]:
        """Gộp aliases/mentions do Data Agent truyền vào, giữ thứ tự và bỏ trùng."""
        result = []
        seen = set()

        for group in groups:
            if not group:
                continue
            values = [group] if isinstance(group, str) else group
            for value in values:
                alias = str(value).strip() if value is not None else ""
                if alias and alias not in seen:
                    seen.add(alias)
                    result.append(alias)

        return result

    # ==================== Thao tác thực thể ====================

    def upsert_entity(self, entity: EntityData) -> bool:
        """
        Chèn hoặc cập nhật thực thể

        Tự động xử lý:
        - Ghi thông tin cơ bản của thực thể vào bảng entities
        - Ghi biệt danh vào bảng aliases
        - Tự thêm canonical_name làm biệt danh

        Trả về: có phải thực thể mới không
        """
        # Dựng EntityMeta
        meta = EntityMeta(
            id=entity.id,
            type=entity.type,
            canonical_name=entity.name,
            tier=entity.tier,
            desc=entity.desc,
            current=entity.current,
            first_appearance=entity.first_appearance,
            last_appearance=entity.last_appearance,
            is_protagonist=entity.is_protagonist,
            is_archived=False
        )

        is_new = self._index_manager.upsert_entity(meta)

        # Đăng ký biệt danh
        # 1. Bản thân canonical_name cũng là biệt danh
        self._index_manager.register_alias(entity.name, entity.id, entity.type)

        # 2. Các biệt danh khác
        for alias in entity.aliases:
            if alias and alias != entity.name:
                self._index_manager.register_alias(alias, entity.id, entity.type)

        return is_new

    def get_entity(self, entity_id: str) -> Optional[Dict]:
        """Lấy chi tiết thực thể"""
        entity = self._index_manager.get_entity(entity_id)
        if entity:
            # Thêm biệt danh
            entity["aliases"] = self._index_manager.get_entity_aliases(entity["id"])
        return entity

    def get_entities_by_type(self, entity_type: str, include_archived: bool = False) -> List[Dict]:
        """Lấy thực thể theo loại"""
        entities = self._index_manager.get_entities_by_type(entity_type, include_archived)
        for e in entities:
            e["aliases"] = self._index_manager.get_entity_aliases(e["id"])
        return entities

    def get_core_entities(self) -> List[Dict]:
        """
        Lấy các thực thể cốt lõi (để Context Agent nạp toàn bộ)

        Trả về mọi thực thể có tier=cốt lõi/quan trọng hoặc is_protagonist=1
        (thực thể thứ yếu/trang trí thì truy vấn khi cần, không nạp toàn bộ)
        """
        entities = self._index_manager.get_core_entities()
        for e in entities:
            e["aliases"] = self._index_manager.get_entity_aliases(e["id"])
        return entities

    def get_protagonist(self) -> Optional[Dict]:
        """Lấy thực thể nhân vật chính"""
        protagonist = self._index_manager.get_protagonist()
        if protagonist:
            protagonist["aliases"] = self._index_manager.get_entity_aliases(protagonist["id"])
        return protagonist

    def update_entity_current(self, entity_id: str, updates: Dict) -> bool:
        """Cập nhật tăng dần trường current của thực thể"""
        return self._index_manager.update_entity_current(entity_id, updates)

    def resolve_alias(self, alias: str) -> List[Dict]:
        """
        Phân giải thực thể theo biệt danh (một - nhiều)

        Trả về mọi thực thể khớp
        """
        return self._index_manager.get_entities_by_alias(alias)

    def register_alias(self, alias: str, entity_id: str, entity_type: str) -> bool:
        """Đăng ký biệt danh"""
        return self._index_manager.register_alias(alias, entity_id, entity_type)

    # ==================== Thao tác biến đổi trạng thái ====================

    def record_state_change(
        self,
        entity_id: str,
        field: str,
        old_value: Any,
        new_value: Any,
        reason: str,
        chapter: int
    ) -> int:
        """
        Ghi biến đổi trạng thái

        Trả về: ID bản ghi
        """
        change = StateChangeMeta(
            entity_id=entity_id,
            field=field,
            old_value=str(old_value) if old_value is not None else "",
            new_value=str(new_value),
            reason=reason,
            chapter=chapter
        )
        return self._index_manager.record_state_change(change)

    def get_entity_state_changes(self, entity_id: str, limit: int = 20) -> List[Dict]:
        """Lấy lịch sử biến đổi trạng thái của thực thể"""
        return self._index_manager.get_entity_state_changes(entity_id, limit)

    def get_recent_state_changes(self, limit: int = 50) -> List[Dict]:
        """Lấy các biến đổi trạng thái gần đây"""
        return self._index_manager.get_recent_state_changes(limit)

    def get_chapter_state_changes(self, chapter: int) -> List[Dict]:
        """Lấy mọi biến đổi trạng thái của một chương"""
        return self._index_manager.get_chapter_state_changes(chapter)

    # ==================== Thao tác quan hệ ====================

    def upsert_relationship(
        self,
        from_entity: str,
        to_entity: str,
        type: str,
        description: str,
        chapter: int
    ) -> bool:
        """
        Chèn hoặc cập nhật quan hệ

        Trả về: có phải quan hệ mới không
        """
        rel = RelationshipMeta(
            from_entity=from_entity,
            to_entity=to_entity,
            type=type,
            description=description,
            chapter=chapter
        )
        return self._index_manager.upsert_relationship(rel)

    def get_entity_relationships(self, entity_id: str, direction: str = "both") -> List[Dict]:
        """Lấy các quan hệ của thực thể"""
        return self._index_manager.get_entity_relationships(entity_id, direction)

    def get_relationship_between(self, entity1: str, entity2: str) -> List[Dict]:
        """Lấy mọi quan hệ giữa hai thực thể"""
        return self._index_manager.get_relationship_between(entity1, entity2)

    def get_recent_relationships(self, limit: int = 30) -> List[Dict]:
        """Lấy các quan hệ mới thiết lập gần đây"""
        return self._index_manager.get_recent_relationships(limit)

    # ==================== Ghi theo lô (cho Data Agent dùng) ====================

    def process_chapter_entities(
        self,
        chapter: int,
        entities_appeared: List[Dict],
        entities_new: List[Dict],
        state_changes: List[Dict],
        relationships_new: List[Dict]
    ) -> Dict[str, int]:
        """
        Xử lý dữ liệu thực thể của chương (cửa vào chính của Data Agent)

        Tham số:
        - chapter: số chương
        - entities_appeared: các thực thể đã có xuất hiện trong chương
          [{"id": "xiaoyan", "type": "nhân vật", "mentions": ["Tiêu Viêm", "hắn"], "confidence": 0.95}]
        - entities_new: các thực thể mới phát hiện
          [{"suggested_id": "hongyi_girl", "name": "Nữ tử áo đỏ", "type": "nhân vật", "tier": "trang trí"}]
        - state_changes: các biến đổi trạng thái
          [{"entity_id": "xiaoyan", "field": "realm", "old": "Đấu Giả", "new": "Đấu Sư", "reason": "đột phá"}]
        - relationships_new: các quan hệ mới
          [{"from": "xiaoyan", "to": "hongyi_girl", "type": "quen biết", "description": "gặp nhau lần đầu"}]

        Trả về: thống kê ghi
        """
        stats = {
            "entities_updated": 0,
            "entities_created": 0,
            "state_changes": 0,
            "relationships": 0,
            "aliases": 0
        }

        # 1. Xử lý thực thể xuất hiện (cập nhật last_appearance)
        for entity in entities_appeared:
            entity_id = entity.get("id")
            if not entity_id:
                continue

            existing = self._index_manager.get_entity(entity_id)
            resolved_id = existing.get("id") if existing else entity_id

            if existing:
                self._index_manager.update_entity_current(resolved_id, {})  # Kích hoạt updated_at
                entity_type = entity.get("type") or existing.get("type", "nhân vật")
                for alias in self._unique_aliases(entity.get("mentions", [])):
                    if self._index_manager.register_alias(alias, resolved_id, entity_type):
                        stats["aliases"] += 1

            # Cập nhật last_appearance
            if existing:
                # Dùng SQL cập nhật thẳng last_appearance
                self._update_last_appearance(resolved_id, chapter)
                stats["entities_updated"] += 1

            # Ghi nhận xuất hiện (giữ logic sẵn có)
            self._index_manager.record_appearance(
                entity_id=resolved_id,
                chapter=chapter,
                mentions=entity.get("mentions", []),
                confidence=entity.get("confidence", 1.0)
            )

        # 2. Xử lý thực thể mới
        for entity in entities_new:
            suggested_id = entity.get("suggested_id") or entity.get("id")
            if not suggested_id:
                continue

            entity_data = EntityData(
                id=suggested_id,
                type=entity.get("type", "nhân vật"),
                name=entity.get("name", suggested_id),
                tier=entity.get("tier", "trang trí"),
                desc=entity.get("desc", ""),
                current=entity.get("current", {}),
                aliases=self._unique_aliases(
                    entity.get("aliases", []), entity.get("mentions", [])
                ),
                first_appearance=chapter,
                last_appearance=chapter,
                is_protagonist=entity.get("is_protagonist", False)
            )
            is_new = self.upsert_entity(entity_data)
            if is_new:
                stats["entities_created"] += 1
            else:
                stats["entities_updated"] += 1

            # Đếm biệt danh
            stats["aliases"] += 1 + len(entity_data.aliases)

            # Ghi lần xuất hiện đầu tiên của thực thể mới (khắc phục việc thiếu appearances)
            mentions = entity.get("mentions", [])
            if not mentions:
                mentions = [entity_data.name]  # Ít nhất phải có tên thực thể
            self._index_manager.record_appearance(
                entity_id=suggested_id,
                chapter=chapter,
                mentions=mentions,
                confidence=entity.get("confidence", 1.0)
            )

        # 3. Xử lý biến đổi trạng thái
        for change in state_changes:
            entity_id = change.get("entity_id")
            if not entity_id:
                continue

            self.record_state_change(
                entity_id=entity_id,
                field=change.get("field", ""),
                old_value=change.get("old", change.get("old_value", "")),
                new_value=change.get("new", change.get("new_value", "")),
                reason=change.get("reason", ""),
                chapter=chapter
            )
            stats["state_changes"] += 1

            # Đồng bộ cập nhật current của thực thể
            field_name = change.get("field")
            new_value = change.get("new", change.get("new_value"))
            # Lưu ý: new_value có thể là giá trị falsy như 0/""/False, nên phải xét bằng is not None
            if field_name and new_value is not None:
                self._index_manager.update_entity_current(entity_id, {field_name: new_value})

        # 4. Xử lý quan hệ mới
        for rel in relationships_new:
            from_entity = rel.get("from", rel.get("from_entity"))
            to_entity = rel.get("to", rel.get("to_entity"))
            if not from_entity or not to_entity:
                continue
            rel_type = rel.get("type", "quen biết")
            description = rel.get("description", "")

            # v5.5: ghi sự kiện quan hệ trước, rồi cập nhật ảnh chụp quan hệ
            self._index_manager.record_relationship_event(
                RelationshipEventMeta(
                    from_entity=from_entity,
                    to_entity=to_entity,
                    type=rel_type,
                    chapter=chapter,
                    action=rel.get("action", "update"),
                    polarity=rel.get("polarity", 0),
                    strength=rel.get("strength", 0.5),
                    description=description,
                    scene_index=rel.get("scene_index", 0),
                    evidence=rel.get("evidence", ""),
                    confidence=rel.get("confidence", 1.0),
                )
            )

            self.upsert_relationship(
                from_entity=from_entity,
                to_entity=to_entity,
                type=rel_type,
                description=description,
                chapter=chapter
            )
            stats["relationships"] += 1

        return stats

    def _update_last_appearance(self, entity_id: str, chapter: int):
        """Cập nhật last_appearance của thực thể"""
        with self._index_manager._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE entities SET
                    last_appearance = MAX(last_appearance, ?),
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (chapter, entity_id))
            conn.commit()

    # ==================== Thống kê ====================

    def get_stats(self) -> Dict[str, int]:
        """Lấy thông tin thống kê"""
        return self._index_manager.get_stats()

    # ==================== Chuyển định dạng (tương thích) ====================

    def export_to_entities_v3_format(self) -> Dict[str, Dict[str, Dict]]:
        """
        Xuất ra định dạng entities_v3 (để tương thích)

        Trả về: {"nhân vật": {"xiaoyan": {...}}, "địa điểm": {...}, ...}
        """
        result = {t: {} for t in self.ENTITY_TYPES}

        for entity_type in self.ENTITY_TYPES:
            entities = self.get_entities_by_type(entity_type, include_archived=True)
            for e in entities:
                entity_dict = {
                    "canonical_name": e.get("canonical_name"),
                    "name": e.get("canonical_name"),  # Biệt danh tương thích
                    "tier": e.get("tier", "trang trí"),
                    "aliases": e.get("aliases", []),
                    "desc": e.get("desc", ""),
                    "current": e.get("current_json", {}),
                    "history": [],  # Lịch sử phải truy vấn từ bảng state_changes
                    "first_appearance": e.get("first_appearance", 0),
                    "last_appearance": e.get("last_appearance", 0)
                }
                if e.get("is_protagonist"):
                    entity_dict["is_protagonist"] = True
                result[entity_type][e["id"]] = entity_dict

        return result

    def export_to_alias_index_format(self) -> Dict[str, List[Dict[str, str]]]:
        """
        Xuất ra định dạng alias_index (để tương thích)

        Trả về: {"Tiêu Viêm": [{"type": "nhân vật", "id": "xiaoyan"}], ...}
        """
        result = {}

        with self._index_manager._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT alias, entity_id, entity_type FROM aliases")
            for row in cursor.fetchall():
                alias = row["alias"]
                if alias not in result:
                    result[alias] = []
                result[alias].append({
                    "type": row["entity_type"],
                    "id": row["entity_id"]
                })

        return result


# ==================== Giao diện CLI ====================

def main():
    import argparse
    import sys
    from .cli_output import print_success, print_error
    from .cli_args import normalize_global_project_root, load_json_arg
    from .index_manager import IndexManager

    parser = argparse.ArgumentParser(description="SQL State Manager CLI (v5.4)")
    parser.add_argument("--project-root", type=str, help="Thư mục gốc dự án")

    subparsers = parser.add_subparsers(dest="command")

    # Lấy thống kê
    subparsers.add_parser("stats")

    # Lấy nhân vật chính
    subparsers.add_parser("get-protagonist")

    # Lấy thực thể cốt lõi
    subparsers.add_parser("get-core-entities")

    # Xuất định dạng entities_v3
    subparsers.add_parser("export-entities-v3")

    # Xuất định dạng alias_index
    subparsers.add_parser("export-alias-index")

    # Xử lý dữ liệu chương
    process_parser = subparsers.add_parser("process-chapter")
    process_parser.add_argument("--chapter", type=int, required=True)
    process_parser.add_argument("--data", required=True, help="Dữ liệu chương định dạng JSON")

    argv = normalize_global_project_root(sys.argv[1:])
    args = parser.parse_args(argv)

    # Khởi tạo
    config = None
    if args.project_root:
        # Cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện (phải chứa .webnovel/state.json)
        from project_locator import resolve_project_root
        from .config import DataModulesConfig

        resolved_root = resolve_project_root(args.project_root)
        config = DataModulesConfig.from_project_root(resolved_root)

    manager = SQLStateManager(config)
    logger = IndexManager(config)
    tool_name = f"sql_state_manager:{args.command or 'unknown'}"

    def emit_success(data=None, message: str = "ok"):
        print_success(data, message=message)
        safe_log_tool_call(logger, tool_name=tool_name, success=True)

    def emit_error(code: str, message: str, suggestion: str | None = None):
        print_error(code, message, suggestion=suggestion)
        safe_log_tool_call(
            logger,
            tool_name=tool_name,
            success=False,
            error_code=code,
            error_message=message,
        )

    if args.command == "stats":
        stats = manager.get_stats()
        emit_success(stats, message="stats")

    elif args.command == "get-protagonist":
        protagonist = manager.get_protagonist()
        if protagonist:
            emit_success(protagonist, message="protagonist")
        else:
            emit_error("NOT_FOUND", "Chưa thiết lập nhân vật chính")

    elif args.command == "get-core-entities":
        entities = manager.get_core_entities()
        emit_success(entities, message="core_entities")

    elif args.command == "export-entities-v3":
        data = manager.export_to_entities_v3_format()
        emit_success(data, message="entities_v3")

    elif args.command == "export-alias-index":
        data = manager.export_to_alias_index_format()
        emit_success(data, message="alias_index")

    elif args.command == "process-chapter":
        data = load_json_arg(args.data, base_dir=config.project_root)
        stats = manager.process_chapter_entities(
            chapter=args.chapter,
            entities_appeared=data.get("entities_appeared", []),
            entities_new=data.get("entities_new", []),
            state_changes=data.get("state_changes", []),
            relationships_new=data.get("relationships_new", []),
        )
        emit_success(stats, message="chapter_processed")

    else:
        emit_error("UNKNOWN_COMMAND", "Chưa chỉ định lệnh hợp lệ", suggestion="Hãy xem --help")


if __name__ == "__main__":
    main()
