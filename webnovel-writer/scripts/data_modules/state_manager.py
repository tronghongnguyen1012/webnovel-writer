#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
State Manager - module quản lý trạng thái (v5.4)

Quản lý việc đọc ghi state.json:
- Quản lý trạng thái thực thể
- Theo dõi tiến độ
- Ghi quan hệ

Thay đổi ở v5.1 (giữ ở v5.4):
- Tích hợp SQLStateManager, đồng bộ ghi vào SQLite (index.db)
- state.json giữ dữ liệu gọn, dữ liệu lớn tự chuyển sang SQLite
"""

import json
import logging
import sys
import time
from copy import deepcopy
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict
from datetime import datetime
import filelock

from .config import get_config
from .observability import safe_append_perf_timing, safe_log_tool_call


logger = logging.getLogger(__name__)


try:
    # Khi thư mục scripts nằm trong sys.path (hay gặp: chạy từ scripts/)
    from security_utils import atomic_write_json, read_json_safe
except ImportError:  # pragma: no cover
    # Khi chạy `python -m scripts.data_modules...` từ gốc repo
    from scripts.security_utils import atomic_write_json, read_json_safe


@dataclass
class EntityState:
    """Trạng thái thực thể"""
    id: str
    name: str
    type: str  # nhân vật/địa điểm/vật phẩm/thế lực
    tier: str = "trang trí"  # cốt lõi/quan trọng/thứ yếu/trang trí
    aliases: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    first_appearance: int = 0
    last_appearance: int = 0


@dataclass
class Relationship:
    """Quan hệ thực thể"""
    from_entity: str
    to_entity: str
    type: str
    description: str
    chapter: int


@dataclass
class StateChange:
    """Bản ghi biến đổi trạng thái"""
    entity_id: str
    field: str
    old_value: Any
    new_value: Any
    reason: str
    chapter: int
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class _EntityPatch:
    """Bản vá tăng dần của thực thể chờ ghi (để gộp khi đang giữ khóa)"""
    entity_type: str
    entity_id: str
    replace: bool = False
    base_entity: Optional[Dict[str, Any]] = None  # Ảnh chụp đầy đủ khi tạo thực thể mới (để điền các trường còn thiếu)
    top_updates: Dict[str, Any] = field(default_factory=dict)
    current_updates: Dict[str, Any] = field(default_factory=dict)
    appearance_chapter: Optional[int] = None


def _unique_aliases(*groups: Any) -> List[str]:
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


class StateManager:
    """Trình quản lý trạng thái (định dạng entities_v3 v5.1 + đồng bộ SQLite, giữ ở v5.4)"""

    # Các loại thực thể có từ v5.0
    ENTITY_TYPES = ["nhân vật", "địa điểm", "vật phẩm", "thế lực", "chiêu thức"]

    # Máy trạng thái của chương (chỉ tiến, không lùi)
    CHAPTER_STATUS_ORDER = ["chapter_drafted", "chapter_reviewed", "chapter_committed"]
    REJECTED_CHAPTER_STATUS = "chapter_rejected"

    def __init__(self, config=None, enable_sqlite_sync: bool = True):
        """
        Khởi tạo trình quản lý trạng thái

        Tham số:
        - config: đối tượng cấu hình
        - enable_sqlite_sync: có bật đồng bộ SQLite không (mặc định True)
        """
        self.config = config or get_config()
        self._state: Dict[str, Any] = {}
        # Giữ nhất quán với security_utils.atomic_write_json: state.json.lock
        self._lock_path = self.config.state_file.with_suffix(self.config.state_file.suffix + ".lock")

        # Có từ v5.1: đồng bộ SQLite
        self._enable_sqlite_sync = enable_sqlite_sync
        self._sql_state_manager = None
        if enable_sqlite_sync:
            try:
                from .sql_state_manager import SQLStateManager
                self._sql_state_manager = SQLStateManager(self.config)
            except ImportError:
                pass  # Không dùng được SQLStateManager thì lặng lẽ hạ cấp

        # Phần tăng dần chờ ghi (đọc lại khi giữ khóa + gộp + ghi)
        self._pending_entity_patches: Dict[tuple[str, str], _EntityPatch] = {}
        self._pending_alias_entries: Dict[str, List[Dict[str, str]]] = {}
        self._pending_state_changes: List[Dict[str, Any]] = []
        self._pending_structured_relationships: List[Dict[str, Any]] = []
        self._pending_disambiguation_warnings: List[Dict[str, Any]] = []
        self._pending_disambiguation_pending: List[Dict[str, Any]] = []
        self._pending_progress_chapter: Optional[int] = None
        self._pending_progress_words_delta: int = 0
        self._pending_chapter_status: Dict[str, str] = {}
        self._pending_chapter_meta: Dict[str, Any] = {}

        # Có từ v5.1: đệm dữ liệu chờ đồng bộ vào SQLite
        self._pending_sqlite_data: Dict[str, Any] = {
            "entities_appeared": [],
            "entities_new": [],
            "state_changes": [],
            "relationships_new": [],
            "chapter": None
        }

        self._load_state()

    def _now_progress_timestamp(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def _ensure_state_schema(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Bảo đảm state.json có đủ các trường then chốt để chạy (cố không phá dữ liệu đã có)."""
        if not isinstance(state, dict):
            state = {}

        state.setdefault("project_info", {})
        state.setdefault("progress", {})
        state.setdefault("protagonist_state", {})

        # relationships: bản cũ có thể là list (quan hệ thực thể), từ v5.0 lúc chạy dùng dict (quan hệ nhân vật/quan hệ quan trọng)
        relationships = state.get("relationships")
        if isinstance(relationships, list):
            state.setdefault("structured_relationships", [])
            if isinstance(state.get("structured_relationships"), list):
                state["structured_relationships"].extend(relationships)
            state["relationships"] = {}
        elif not isinstance(relationships, dict):
            state["relationships"] = {}

        state.setdefault("world_settings", {"power_system": [], "factions": [], "locations": []})
        state.setdefault("plot_threads", {"active_threads": [], "foreshadowing": []})
        state.setdefault("review_checkpoints", [])
        state.setdefault("chapter_meta", {})
        state.setdefault(
            "strand_tracker",
            {
                "last_quest_chapter": 0,
                "last_fire_chapter": 0,
                "last_constellation_chapter": 0,
                "current_dominant": "quest",
                "chapters_since_switch": 0,
                "history": [],
            },
        )

        entities_v3 = state.get("entities_v3")
        # Có từ v5.1: entities_v3, alias_index, state_changes, structured_relationships đã chuyển sang index.db
        # Không còn khởi tạo hay duy trì các trường này trong state.json

        if not isinstance(state.get("disambiguation_warnings"), list):
            state["disambiguation_warnings"] = []

        if not isinstance(state.get("disambiguation_pending"), list):
            state["disambiguation_pending"] = []

        # Các trường cơ bản của progress
        progress = state["progress"]
        if not isinstance(progress, dict):
            progress = {}
            state["progress"] = progress
        progress.setdefault("current_chapter", 0)
        progress.setdefault("total_words", 0)
        progress.setdefault("last_updated", self._now_progress_timestamp())

        return state

    def _load_state(self):
        """Nạp tệp trạng thái"""
        if self.config.state_file.exists():
            self._state = read_json_safe(self.config.state_file, default={})
            self._state = self._ensure_state_schema(self._state)
        else:
            self._state = self._ensure_state_schema({})

    def save_state(self) -> Dict[str, Any]:
        """
        Lưu tệp trạng thái (đọc lại khi giữ khóa + gộp + ghi nguyên tử).

        Khắc phục nguy cơ "đọc - sửa - ghi đè" khi nhiều Agent chạy song song:
        - Lấy khóa
        - Đọc lại state.json mới nhất trên đĩa
        - Chỉ gộp phần tăng dần do phiên này tạo ra (pending_*)
        - Ghi nguyên tử
        """
        # Không có phần tăng dần thì không ghi, tránh ghi đè vô nghĩa
        has_pending = any(
            [
                self._pending_entity_patches,
                self._pending_alias_entries,
                self._pending_state_changes,
                self._pending_structured_relationships,
                self._pending_disambiguation_warnings,
                self._pending_disambiguation_pending,
                self._pending_chapter_meta,
                self._pending_progress_chapter is not None,
                self._pending_progress_words_delta != 0,
                self._pending_chapter_status,
            ]
        )
        if not has_pending:
            return {"saved": False, "sqlite_sync_ok": True}

        self.config.ensure_dirs()

        lock = filelock.FileLock(str(self._lock_path), timeout=10)
        try:
            with lock:
                disk_state = read_json_safe(self.config.state_file, default={})
                disk_state = self._ensure_state_schema(disk_state)

                # progress (gộp thành max(chapter) + cộng dồn words_delta)
                if self._pending_progress_chapter is not None or self._pending_progress_words_delta != 0:
                    progress = disk_state.get("progress", {})
                    if not isinstance(progress, dict):
                        progress = {}
                        disk_state["progress"] = progress

                    try:
                        current_chapter = int(progress.get("current_chapter", 0) or 0)
                    except (TypeError, ValueError):
                        current_chapter = 0

                    if self._pending_progress_chapter is not None:
                        progress["current_chapter"] = max(current_chapter, int(self._pending_progress_chapter))

                    if self._pending_progress_words_delta:
                        try:
                            total_words = int(progress.get("total_words", 0) or 0)
                        except (TypeError, ValueError):
                            total_words = 0
                        progress["total_words"] = total_words + int(self._pending_progress_words_delta)

                    progress["last_updated"] = self._now_progress_timestamp()

                if self._pending_chapter_status:
                    progress = disk_state.get("progress", {})
                    if not isinstance(progress, dict):
                        progress = {}
                        disk_state["progress"] = progress
                    chapter_status = progress.get("chapter_status")
                    if not isinstance(chapter_status, dict):
                        chapter_status = {}
                        progress["chapter_status"] = chapter_status

                    def _status_rank(value: str) -> int:
                        if value == self.REJECTED_CHAPTER_STATUS:
                            return -1
                        try:
                            return self.CHAPTER_STATUS_ORDER.index(value)
                        except ValueError:
                            return -1

                    for chapter, pending_status in self._pending_chapter_status.items():
                        current_status = str(chapter_status.get(chapter) or "")
                        if current_status == pending_status:
                            continue
                        if current_status and _status_rank(pending_status) < _status_rank(current_status):
                            continue
                        chapter_status[chapter] = pending_status
                    progress["last_updated"] = self._now_progress_timestamp()

                # Có từ v5.1: bắt buộc dùng chế độ SQLite, bỏ các trường dữ liệu lớn
                # Bảo đảm state.json không còn các trường phình to này
                for field in ["entities_v3", "alias_index", "state_changes", "structured_relationships"]:
                    disk_state.pop(field, None)
                # Đánh dấu đã chuyển
                disk_state["_migrated_to_sqlite"] = True

                # disambiguation_warnings (nối thêm, bỏ trùng + cắt bớt)
                if self._pending_disambiguation_warnings:
                    warnings_list = disk_state.get("disambiguation_warnings")
                    if not isinstance(warnings_list, list):
                        warnings_list = []
                        disk_state["disambiguation_warnings"] = warnings_list

                    def _warn_key(w: Dict[str, Any]) -> tuple:
                        return (
                            w.get("chapter"),
                            w.get("mention"),
                            w.get("chosen_id"),
                            w.get("confidence"),
                        )

                    existing_keys = {_warn_key(w) for w in warnings_list if isinstance(w, dict)}
                    for w in self._pending_disambiguation_warnings:
                        if not isinstance(w, dict):
                            continue
                        k = _warn_key(w)
                        if k in existing_keys:
                            continue
                        warnings_list.append(w)
                        existing_keys.add(k)

                    # Chỉ giữ N mục gần nhất, tránh tệp phình vô hạn
                    max_keep = self.config.max_disambiguation_warnings
                    if len(warnings_list) > max_keep:
                        disk_state["disambiguation_warnings"] = warnings_list[-max_keep:]

                # disambiguation_pending (nối thêm, bỏ trùng + cắt bớt)
                if self._pending_disambiguation_pending:
                    pending_list = disk_state.get("disambiguation_pending")
                    if not isinstance(pending_list, list):
                        pending_list = []
                        disk_state["disambiguation_pending"] = pending_list

                    def _pending_key(w: Dict[str, Any]) -> tuple:
                        return (
                            w.get("chapter"),
                            w.get("mention"),
                            w.get("suggested_id"),
                            w.get("confidence"),
                        )

                    existing_keys = {_pending_key(w) for w in pending_list if isinstance(w, dict)}
                    for w in self._pending_disambiguation_pending:
                        if not isinstance(w, dict):
                            continue
                        k = _pending_key(w)
                        if k in existing_keys:
                            continue
                        pending_list.append(w)
                        existing_keys.add(k)

                    max_keep = self.config.max_disambiguation_pending
                    if len(pending_list) > max_keep:
                        disk_state["disambiguation_pending"] = pending_list[-max_keep:]

                # chapter_meta (thêm mới: ghi đè theo số chương)
                if self._pending_chapter_meta:
                    chapter_meta = disk_state.get("chapter_meta")
                    if not isinstance(chapter_meta, dict):
                        chapter_meta = {}
                        disk_state["chapter_meta"] = chapter_meta
                    chapter_meta.update(self._pending_chapter_meta)

                # Ghi nguyên tử (đã giữ khóa, không khóa lần hai)
                atomic_write_json(self.config.state_file, disk_state, use_lock=False, backup=True)

                # Có từ v5.1: đồng bộ vào SQLite (thất bại thì giữ pending để thử lại)
                sqlite_pending_snapshot = self._snapshot_sqlite_pending()
                sqlite_sync_ok = self._sync_to_sqlite()

                # Đồng bộ bộ nhớ theo ảnh chụp mới nhất trên đĩa
                self._state = disk_state

                # pending phía state.json đã ghi đĩa, xóa luôn
                self._pending_disambiguation_warnings.clear()
                self._pending_disambiguation_pending.clear()
                self._pending_chapter_meta.clear()
                self._pending_progress_chapter = None
                self._pending_progress_words_delta = 0
                self._pending_chapter_status.clear()

                # pending phía SQLite: thành công thì xóa, thất bại thì khôi phục ảnh chụp (tránh lặng lẽ mất dữ liệu)
                if sqlite_sync_ok:
                    self._pending_entity_patches.clear()
                    self._pending_alias_entries.clear()
                    self._pending_state_changes.clear()
                    self._pending_structured_relationships.clear()
                    self._clear_pending_sqlite_data()
                else:
                    self._restore_sqlite_pending(sqlite_pending_snapshot)

                return {"saved": True, "sqlite_sync_ok": sqlite_sync_ok}

        except filelock.Timeout:
            raise RuntimeError("Không thể lấy khóa tệp state.json, vui lòng thử lại sau")

    def _sync_to_sqlite(self) -> bool:
        """Đồng bộ dữ liệu chờ xử lý vào SQLite (có từ v5.1, giữ ở v5.4)"""
        if not self._sql_state_manager:
            return True

        # Cách 1: dữ liệu thu qua process_chapter_result
        sqlite_data = self._pending_sqlite_data
        chapter = sqlite_data.get("chapter")

        # Ghi các cặp (entity_id, chapter) đã xử lý, tránh ghi trùng vào appearances
        processed_appearances = set()

        if chapter is not None:
            try:
                self._sql_state_manager.process_chapter_entities(
                    chapter=chapter,
                    entities_appeared=sqlite_data.get("entities_appeared", []),
                    entities_new=sqlite_data.get("entities_new", []),
                    state_changes=sqlite_data.get("state_changes", []),
                    relationships_new=sqlite_data.get("relationships_new", [])
                )
                # Đánh dấu các lần xuất hiện đã xử lý
                for entity in sqlite_data.get("entities_appeared", []):
                    if entity.get("id"):
                        processed_appearances.add((entity.get("id"), chapter))
                for entity in sqlite_data.get("entities_new", []):
                    eid = entity.get("suggested_id") or entity.get("id")
                    if eid:
                        processed_appearances.add((eid, chapter))
            except Exception as exc:
                logger.warning("SQLite sync failed (process_chapter_entities): %s", exc)
                return False

        # Cách 2: dữ liệu tăng dần thu bằng add_entity/update_entity.
        # Dữ liệu được đệm trong các biến như _pending_entity_patches.
        try:
            return self._sync_pending_patches_to_sqlite(processed_appearances)
        except Exception as exc:
            logger.warning("SQLite sync failed (pending patches): %s", exc)
            return False

    def _sync_pending_patches_to_sqlite(self, processed_appearances: set = None) -> bool:
        """Đồng bộ _pending_entity_patches và các phần tương tự vào SQLite (có từ v5.1, giữ ở v5.4)

        Args:
            processed_appearances: tập (entity_id, chapter) đã xử lý qua process_chapter_entities,
                                   dùng để không ghi trùng vào bảng appearances (tránh ghi đè mentions)
        """
        if not self._sql_state_manager:
            return True

        if processed_appearances is None:
            processed_appearances = set()

        # Các trường siêu dữ liệu (không được ghi vào current_json)
        METADATA_FIELDS = {"canonical_name", "tier", "desc", "is_protagonist", "is_archived"}

        try:
            from .sql_state_manager import EntityData
            from .index_manager import EntityMeta

            # Đồng bộ bản vá thực thể
            for (entity_type, entity_id), patch in self._pending_entity_patches.items():
                if patch.base_entity:
                    # Thực thể mới
                    entity_data = EntityData(
                        id=entity_id,
                        type=entity_type,
                        name=patch.base_entity.get("canonical_name", entity_id),
                        tier=patch.base_entity.get("tier", "trang trí"),
                        desc=patch.base_entity.get("desc", ""),
                        current=patch.base_entity.get("current", {}),
                        aliases=patch.base_entity.get("aliases", []),
                        first_appearance=patch.base_entity.get("first_appearance", 0),
                        last_appearance=patch.base_entity.get("last_appearance", 0),
                        is_protagonist=patch.base_entity.get("is_protagonist", False)
                    )
                    self._sql_state_manager.upsert_entity(entity_data)

                    # Ghi lần xuất hiện đầu (bỏ qua mục đã xử lý, tránh ghi đè mentions)
                    if patch.appearance_chapter is not None:
                        if (entity_id, patch.appearance_chapter) not in processed_appearances:
                            self._sql_state_manager._index_manager.record_appearance(
                                entity_id=entity_id,
                                chapter=patch.appearance_chapter,
                                mentions=[entity_data.name],
                                confidence=1.0,
                                skip_if_exists=True  # Điểm mấu chốt: không ghi đè bản ghi đã có
                            )
                else:
                    # Cập nhật thực thể đã có
                    has_metadata_updates = bool(patch.top_updates and
                                                 any(k in METADATA_FIELDS for k in patch.top_updates))

                    # top_updates không phải siêu dữ liệu thì phải coi là cập nhật current
                    # Ví dụ: các trường trạng thái như realm, layer, location
                    non_metadata_top_updates = {
                        k: v for k, v in patch.top_updates.items()
                        if k not in METADATA_FIELDS
                    } if patch.top_updates else {}

                    # Gộp current_updates với top_updates không phải siêu dữ liệu
                    effective_current_updates = {**non_metadata_top_updates}
                    if patch.current_updates:
                        effective_current_updates.update(patch.current_updates)

                    if has_metadata_updates:
                        # Có cập nhật siêu dữ liệu: dùng upsert_entity(update_metadata=True)
                        existing = self._sql_state_manager.get_entity(entity_id)
                        if existing:
                            # Gộp current
                            current = existing.get("current_json", {})
                            if isinstance(current, str):
                                import json
                                current = json.loads(current) if current else {}
                            if effective_current_updates:
                                current.update(effective_current_updates)

                            new_canonical_name = patch.top_updates.get("canonical_name")
                            old_canonical_name = existing.get("canonical_name", "")

                            entity_meta = EntityMeta(
                                id=entity_id,
                                type=existing.get("type", entity_type),
                                canonical_name=new_canonical_name or old_canonical_name,
                                tier=patch.top_updates.get("tier", existing.get("tier", "trang trí")),
                                desc=patch.top_updates.get("desc", existing.get("desc", "")),
                                current=current,
                                first_appearance=existing.get("first_appearance", 0),
                                last_appearance=patch.appearance_chapter or existing.get("last_appearance", 0),
                                is_protagonist=patch.top_updates.get("is_protagonist", existing.get("is_protagonist", False)),
                                is_archived=patch.top_updates.get("is_archived", existing.get("is_archived", False))
                            )
                            self._sql_state_manager._index_manager.upsert_entity(entity_meta, update_metadata=True)

                            # Nếu canonical_name đổi tên thì tự đăng ký tên mới làm alias
                            if new_canonical_name and new_canonical_name != old_canonical_name:
                                self._sql_state_manager.register_alias(
                                    new_canonical_name, entity_id, existing.get("type", entity_type)
                                )
                    elif effective_current_updates:
                        # Chỉ có cập nhật current (gồm top_updates không phải siêu dữ liệu)
                        self._sql_state_manager.update_entity_current(entity_id, effective_current_updates)

                    # Cập nhật last_appearance và ghi nhận xuất hiện
                    if patch.appearance_chapter is not None:
                        self._sql_state_manager._update_last_appearance(entity_id, patch.appearance_chapter)
                        # Bổ sung bản ghi appearances
                        # Dùng skip_if_exists=True để không ghi đè mentions của bản ghi đã có
                        if (entity_id, patch.appearance_chapter) not in processed_appearances:
                            self._sql_state_manager._index_manager.record_appearance(
                                entity_id=entity_id,
                                chapter=patch.appearance_chapter,
                                mentions=[],
                                confidence=1.0,
                                skip_if_exists=True  # Điểm mấu chốt: không ghi đè bản ghi đã có
                            )

            # Đồng bộ biệt danh
            for alias, entries in self._pending_alias_entries.items():
                for entry in entries:
                    entity_type = entry.get("type")
                    entity_id = entry.get("id")
                    if entity_type and entity_id:
                        self._sql_state_manager.register_alias(alias, entity_id, entity_type)

            # Đồng bộ biến đổi trạng thái
            for change in self._pending_state_changes:
                self._sql_state_manager.record_state_change(
                    entity_id=change.get("entity_id", ""),
                    field=change.get("field", ""),
                    old_value=change.get("old", change.get("old_value", "")),
                    new_value=change.get("new", change.get("new_value", "")),
                    reason=change.get("reason", ""),
                    chapter=change.get("chapter", 0)
                )

            # Đồng bộ quan hệ
            for rel in self._pending_structured_relationships:
                self._sql_state_manager.upsert_relationship(
                    from_entity=rel.get("from_entity", ""),
                    to_entity=rel.get("to_entity", ""),
                    type=rel.get("type", "quen biết"),
                    description=rel.get("description", ""),
                    chapter=rel.get("chapter", 0)
                )

            return True

        except Exception as e:
            # Đồng bộ SQLite thất bại thì ghi cảnh báo (không ngắt luồng chính)
            logger.warning("SQLite sync failed: %s", e)
            return False

    def _snapshot_sqlite_pending(self) -> Dict[str, Any]:
        """Chụp lại pending phía SQLite, để trả hàng đợi trong bộ nhớ về cũ khi đồng bộ thất bại."""
        return {
            "entity_patches": deepcopy(self._pending_entity_patches),
            "alias_entries": deepcopy(self._pending_alias_entries),
            "state_changes": deepcopy(self._pending_state_changes),
            "structured_relationships": deepcopy(self._pending_structured_relationships),
            "sqlite_data": deepcopy(self._pending_sqlite_data),
        }

    def _restore_sqlite_pending(self, snapshot: Dict[str, Any]) -> None:
        """Khôi phục ảnh chụp pending phía SQLite, tránh lặng lẽ mất dữ liệu khi đồng bộ thất bại."""
        self._pending_entity_patches = snapshot.get("entity_patches", {})
        self._pending_alias_entries = snapshot.get("alias_entries", {})
        self._pending_state_changes = snapshot.get("state_changes", [])
        self._pending_structured_relationships = snapshot.get("structured_relationships", [])
        self._pending_sqlite_data = snapshot.get("sqlite_data", {
            "entities_appeared": [],
            "entities_new": [],
            "state_changes": [],
            "relationships_new": [],
            "chapter": None,
        })

    def _clear_pending_sqlite_data(self):
        """Xóa dữ liệu SQLite chờ đồng bộ"""
        self._pending_sqlite_data = {
            "entities_appeared": [],
            "entities_new": [],
            "state_changes": [],
            "relationships_new": [],
            "chapter": None
        }

    # ==================== Quản lý tiến độ ====================

    def get_current_chapter(self) -> int:
        """Lấy số chương hiện tại"""
        return self._state.get("progress", {}).get("current_chapter", 0)

    def update_progress(self, chapter: int, words: int = 0):
        """Cập nhật tiến độ"""
        if "progress" not in self._state:
            self._state["progress"] = {}
        self._state["progress"]["current_chapter"] = chapter
        if words > 0:
            total = self._state["progress"].get("total_words", 0)
            self._state["progress"]["total_words"] = total + words

        # Ghi phần tăng dần: khi gộp trong khóa dùng max(chapter) + cộng dồn words_delta
        if self._pending_progress_chapter is None:
            self._pending_progress_chapter = chapter
        else:
            self._pending_progress_chapter = max(self._pending_progress_chapter, chapter)
        if words > 0:
            self._pending_progress_words_delta += int(words)

    # ==================== Quản lý trạng thái chương ====================

    def get_chapter_status(self, chapter: int) -> Optional[str]:
        """Truy vấn trạng thái chương."""
        statuses = self._state.get("progress", {}).get("chapter_status", {})
        return statuses.get(str(chapter))

    def set_chapter_status(self, chapter: int, status: str) -> None:
        """Đặt trạng thái chương (chỉ tiến, không được lùi)."""
        valid_statuses = set(self.CHAPTER_STATUS_ORDER + [self.REJECTED_CHAPTER_STATUS])
        if status not in valid_statuses:
            raise ValueError(
                f"Trạng thái không hợp lệ: {status}, giá trị hợp lệ: {self.CHAPTER_STATUS_ORDER + [self.REJECTED_CHAPTER_STATUS]}"
            )

        current = self.get_chapter_status(chapter)
        if current is not None:
            current_idx = self._chapter_status_rank(current)
            new_idx = self._chapter_status_rank(status)
            if new_idx < current_idx:
                raise ValueError(
                    f"Trạng thái chương {chapter} không thể quay lui: {current} -> {status}"
                )
            if new_idx == current_idx:
                return  # Lũy đẳng

        progress = self._state.setdefault("progress", {})
        chapter_status = progress.setdefault("chapter_status", {})
        chapter_status[str(chapter)] = status
        self._pending_chapter_status[str(chapter)] = status
        self.save_state()

    def _chapter_status_rank(self, status: str) -> int:
        if status == self.REJECTED_CHAPTER_STATUS:
            return -1
        try:
            return self.CHAPTER_STATUS_ORDER.index(status)
        except ValueError:
            return -1

    def _save_state(self) -> None:
        """Lưu thẳng trạng thái trong bộ nhớ xuống state.json (ghi nhẹ, không qua gộp pending)."""
        self.config.ensure_dirs()
        atomic_write_json(self.config.state_file, self._state, backup=False)

    # ==================== Quản lý thực thể (SQLite-first v5.1) ====================

    def get_entity(self, entity_id: str, entity_type: str = None) -> Optional[Dict]:
        """Lấy thực thể (có từ v5.1: ưu tiên đọc từ SQLite)"""
        # Có từ v5.1: ưu tiên đọc từ SQLite
        if self._sql_state_manager:
            entity = self._sql_state_manager.get_entity(entity_id)
            if entity:
                return entity

        # Lùi về state trong bộ nhớ (tương thích trường hợp chưa chuyển)
        entities_v3 = self._state.get("entities_v3", {})
        if entity_type:
            return entities_v3.get(entity_type, {}).get(entity_id)

        # Duyệt mọi loại để tìm
        for type_name, entities in entities_v3.items():
            if entity_id in entities:
                return entities[entity_id]
        return None

    def get_entity_type(self, entity_id: str) -> Optional[str]:
        """Lấy loại của thực thể"""
        # Có từ v5.1: ưu tiên đọc từ SQLite
        if self._sql_state_manager:
            entity = self._sql_state_manager._index_manager.get_entity(entity_id)
            if entity:
                return entity.get("type")

        # Lùi về state trong bộ nhớ
        for type_name, entities in self._state.get("entities_v3", {}).items():
            if entity_id in entities:
                return type_name
        return None

    def get_all_entities(self) -> Dict[str, Dict]:
        """Lấy mọi thực thể (dạng phẳng)"""
        # Có từ v5.1: ưu tiên đọc từ SQLite
        if self._sql_state_manager:
            result = {}
            for entity_type in self.ENTITY_TYPES:
                entities = self._sql_state_manager._index_manager.get_entities_by_type(entity_type)
                for e in entities:
                    eid = e.get("id")
                    if eid:
                        result[eid] = {**e, "type": entity_type}
            if result:
                return result

        # Lùi về state trong bộ nhớ
        result = {}
        for type_name, entities in self._state.get("entities_v3", {}).items():
            for eid, e in entities.items():
                result[eid] = {**e, "type": type_name}
        return result

    def get_entities_by_type(self, entity_type: str) -> Dict[str, Dict]:
        """Lấy thực thể theo loại"""
        # Có từ v5.1: ưu tiên đọc từ SQLite
        if self._sql_state_manager:
            entities = self._sql_state_manager._index_manager.get_entities_by_type(entity_type)
            if entities:
                return {e.get("id"): e for e in entities if e.get("id")}

        # Lùi về state trong bộ nhớ
        return self._state.get("entities_v3", {}).get(entity_type, {})

    def get_entities_by_tier(self, tier: str) -> Dict[str, Dict]:
        """Lấy thực thể theo tầng"""
        # Có từ v5.1: ưu tiên đọc từ SQLite
        if self._sql_state_manager:
            result = {}
            for entity_type in self.ENTITY_TYPES:
                entities = self._sql_state_manager._index_manager.get_entities_by_tier(tier)
                for e in entities:
                    eid = e.get("id")
                    if eid and e.get("type") == entity_type:
                        result[eid] = {**e, "type": entity_type}
            if result:
                return result

        # Lùi về state trong bộ nhớ
        result = {}
        for type_name, entities in self._state.get("entities_v3", {}).items():
            for eid, e in entities.items():
                if e.get("tier") == tier:
                    result[eid] = {**e, "type": type_name}
        return result

    def add_entity(self, entity: EntityState) -> bool:
        """Thêm thực thể mới (định dạng entities_v3 v5.0, giữ ở v5.4)"""
        entity_type = entity.type
        if entity_type not in self.ENTITY_TYPES:
            entity_type = "nhân vật"

        if "entities_v3" not in self._state:
            self._state["entities_v3"] = {t: {} for t in self.ENTITY_TYPES}

        if entity_type not in self._state["entities_v3"]:
            self._state["entities_v3"][entity_type] = {}

        # Kiểm tra đã có chưa
        if entity.id in self._state["entities_v3"][entity_type]:
            return False

        # Chuyển sang định dạng v3
        v3_entity = {
            "canonical_name": entity.name,
            "tier": entity.tier,
            "desc": "",
            "current": entity.attributes,
            "aliases": list(entity.aliases),
            "first_appearance": entity.first_appearance,
            "last_appearance": entity.last_appearance,
            "history": []
        }
        self._state["entities_v3"][entity_type][entity.id] = v3_entity

        # Ghi bản vá thực thể (tạo mới: chỉ điền trường thiếu, tránh ghi đè lần ghi đồng thời)
        patch = self._pending_entity_patches.get((entity_type, entity.id))
        if patch is None:
            patch = _EntityPatch(entity_type=entity_type, entity_id=entity.id)
            self._pending_entity_patches[(entity_type, entity.id)] = patch
        patch.replace = True
        patch.base_entity = v3_entity

        # Có từ v5.1: đăng ký biệt danh vào index.db (qua SQLStateManager)
        if self._sql_state_manager:
            self._sql_state_manager._index_manager.register_alias(entity.name, entity.id, entity_type)
            for alias in entity.aliases:
                if alias:
                    self._sql_state_manager._index_manager.register_alias(alias, entity.id, entity_type)

        return True

    def _register_alias_internal(self, entity_id: str, entity_type: str, alias: str):
        """Phương thức nội bộ: đăng ký biệt danh vào index.db (có từ v5.1)"""
        if not alias:
            return
        # Có từ v5.1: ghi thẳng vào SQLite
        if self._sql_state_manager:
            self._sql_state_manager._index_manager.register_alias(alias, entity_id, entity_type)

    def update_entity(self, entity_id: str, updates: Dict[str, Any], entity_type: str = None) -> bool:
        """Cập nhật thuộc tính thực thể (có từ v5.0, giữ ở v5.4)"""
        # v5.1+ SQLite-first:
        # - entity_type có thể lấy từ SQLite (bảng entities), nhưng state.json không còn lưu entities_v3.
        # - Vì vậy không được giả định self._state["entities_v3"][type][id] luôn có (nhật ký issues7 từng bị KeyError).
        resolved_type = entity_type or self.get_entity_type(entity_id)
        if not resolved_type:
            return False
        if resolved_type not in self.ENTITY_TYPES:
            resolved_type = "nhân vật"

        # Chỉ cập nhật ảnh chụp trong bộ nhớ khi đã có thực thể v3 (không ép tạo, tránh state.json phình lại)
        entities_v3 = self._state.get("entities_v3")
        entity = None
        if isinstance(entities_v3, dict):
            bucket = entities_v3.get(resolved_type)
            if isinstance(bucket, dict):
                entity = bucket.get(entity_id)

        # Khi bật SQLite, dù trong bộ nhớ thiếu thực thể vẫn phải ghi patch, để current ghi tăng dần về index.db được
        patch = None
        if self._sql_state_manager:
            patch = self._pending_entity_patches.get((resolved_type, entity_id))
            if patch is None:
                patch = _EntityPatch(entity_type=resolved_type, entity_id=entity_id)
                self._pending_entity_patches[(resolved_type, entity_id)] = patch

        if entity is None and patch is None:
            return False

        did_any = False
        for key, value in updates.items():
            if key == "attributes" and isinstance(value, dict):
                if entity is not None:
                    if "current" not in entity:
                        entity["current"] = {}
                    entity["current"].update(value)
                if patch is not None:
                    patch.current_updates.update(value)
                did_any = True
            elif key == "current" and isinstance(value, dict):
                if entity is not None:
                    if "current" not in entity:
                        entity["current"] = {}
                    entity["current"].update(value)
                if patch is not None:
                    patch.current_updates.update(value)
                did_any = True
            else:
                if entity is not None:
                    entity[key] = value
                if patch is not None:
                    patch.top_updates[key] = value
                did_any = True

        return did_any

    def update_entity_appearance(self, entity_id: str, chapter: int, entity_type: str = None):
        """Cập nhật chương xuất hiện của thực thể"""
        if not entity_type:
            entity_type = self.get_entity_type(entity_id)
        if not entity_type:
            return

        entities_v3 = self._state.get("entities_v3")
        if not isinstance(entities_v3, dict):
            entities_v3 = {t: {} for t in self.ENTITY_TYPES}
            self._state["entities_v3"] = entities_v3
        entities_v3.setdefault(entity_type, {})

        entity = entities_v3[entity_type].get(entity_id)
        if entity:
            if entity.get("first_appearance", 0) == 0:
                entity["first_appearance"] = chapter
            entity["last_appearance"] = chapter

            # Ghi bản vá: khi giữ khóa áp dụng first=min(non-zero), last=max
            patch = self._pending_entity_patches.get((entity_type, entity_id))
            if patch is None:
                patch = _EntityPatch(entity_type=entity_type, entity_id=entity_id)
                self._pending_entity_patches[(entity_type, entity_id)] = patch
            if patch.appearance_chapter is None:
                patch.appearance_chapter = chapter
            else:
                patch.appearance_chapter = max(int(patch.appearance_chapter), int(chapter))

    # ==================== Bản ghi biến đổi trạng thái ====================

    def record_state_change(
        self,
        entity_id: str,
        field: str,
        old_value: Any,
        new_value: Any,
        reason: str,
        chapter: int
    ):
        """Ghi biến đổi trạng thái"""
        if "state_changes" not in self._state:
            self._state["state_changes"] = []

        change = StateChange(
            entity_id=entity_id,
            field=field,
            old_value=old_value,
            new_value=new_value,
            reason=reason,
            chapter=chapter
        )
        change_dict = asdict(change)
        self._state["state_changes"].append(change_dict)
        self._pending_state_changes.append(change_dict)

        # Đồng thời cập nhật thuộc tính thực thể
        self.update_entity(entity_id, {"attributes": {field: new_value}})

    def get_state_changes(self, entity_id: Optional[str] = None) -> List[Dict]:
        """Lấy lịch sử biến đổi trạng thái"""
        changes = self._state.get("state_changes", [])
        if entity_id:
            changes = [c for c in changes if c.get("entity_id") == entity_id]
        return changes

    # ==================== Quản lý quan hệ ====================

    def add_relationship(
        self,
        from_entity: str,
        to_entity: str,
        rel_type: str,
        description: str,
        chapter: int
    ):
        """Thêm quan hệ"""
        rel = Relationship(
            from_entity=from_entity,
            to_entity=to_entity,
            type=rel_type,
            description=description,
            chapter=chapter
        )

        # Có từ v5.0: quan hệ thực thể lưu vào structured_relationships, tránh đụng với relationships (từ điển quan hệ nhân vật)
        if "structured_relationships" not in self._state:
            self._state["structured_relationships"] = []
        rel_dict = asdict(rel)
        self._state["structured_relationships"].append(rel_dict)
        self._pending_structured_relationships.append(rel_dict)

    def get_relationships(self, entity_id: Optional[str] = None) -> List[Dict]:
        """Lấy danh sách quan hệ"""
        rels = self._state.get("structured_relationships", [])
        if entity_id:
            rels = [
                r for r in rels
                if r.get("from_entity") == entity_id or r.get("to_entity") == entity_id
            ]
        return rels

    # ==================== Thao tác theo lô ====================

    def _record_disambiguation(self, chapter: int, uncertain_items: Any) -> List[str]:
        """
        Ghi phản hồi khử nhập nhằng vào state.json, để Writer/Context Agent biết rủi ro.

        Quy ước:
        - >= extraction_confidence_medium: ghi vào disambiguation_warnings (dùng nhưng có cảnh báo)
        - < extraction_confidence_medium: ghi vào disambiguation_pending (cần người xác nhận)
        """
        if not isinstance(uncertain_items, list) or not uncertain_items:
            return []

        warnings: List[str] = []
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for item in uncertain_items:
            if not isinstance(item, dict):
                continue

            mention = str(item.get("mention", "") or "").strip()
            if not mention:
                continue

            raw_conf = item.get("confidence", 0.0)
            try:
                confidence = float(raw_conf)
            except (TypeError, ValueError):
                confidence = 0.0

            # Ứng viên: hỗ trợ hai dạng [{"type","id"}...] hoặc ["id1","id2"]
            candidates_raw = item.get("candidates", [])
            candidates: List[Dict[str, str]] = []
            if isinstance(candidates_raw, list):
                for c in candidates_raw:
                    if isinstance(c, dict):
                        cid = str(c.get("id", "") or "").strip()
                        ctype = str(c.get("type", "") or "").strip()
                        entry: Dict[str, str] = {}
                        if ctype:
                            entry["type"] = ctype
                        if cid:
                            entry["id"] = cid
                        if entry:
                            candidates.append(entry)
                    else:
                        cid = str(c).strip()
                        if cid:
                            candidates.append({"id": cid})

            entity_type = str(item.get("type", "") or "").strip()
            suggested_id = str(item.get("suggested", "") or "").strip()

            adopted_raw = item.get("adopted", None)
            chosen_id = ""
            if isinstance(adopted_raw, str):
                chosen_id = adopted_raw.strip()
            elif adopted_raw is True:
                chosen_id = suggested_id
            else:
                # Tên trường tương thích: entity_id / chosen_id
                chosen_id = str(item.get("entity_id") or item.get("chosen_id") or "").strip() or suggested_id

            context = str(item.get("context", "") or "").strip()
            note = str(item.get("warning", "") or "").strip()

            record: Dict[str, Any] = {
                "chapter": int(chapter),
                "mention": mention,
                "type": entity_type,
                "suggested_id": suggested_id,
                "chosen_id": chosen_id,
                "confidence": confidence,
                "candidates": candidates,
                "context": context,
                "note": note,
                "created_at": now,
            }

            if confidence >= float(self.config.extraction_confidence_medium):
                self._state.setdefault("disambiguation_warnings", []).append(record)
                self._pending_disambiguation_warnings.append(record)
                chosen_part = f" → {chosen_id}" if chosen_id else ""
                warnings.append(f"Cảnh báo phân giải đồng âm: {mention}{chosen_part} (confidence: {confidence:.2f})")
            else:
                self._state.setdefault("disambiguation_pending", []).append(record)
                self._pending_disambiguation_pending.append(record)
                warnings.append(f"Phân giải đồng âm cần xác nhận thủ công: {mention} (confidence: {confidence:.2f})")

        return warnings

    def process_chapter_result(self, chapter: int, result: Dict) -> List[str]:
        """
        Xử lý kết quả chương của Data Agent (có từ v5.1, giữ ở v5.4)

        Định dạng đầu vào:
        - entities_appeared: danh sách thực thể xuất hiện
        - entities_new: danh sách thực thể mới
        - state_changes: danh sách biến đổi trạng thái
        - relationships_new: danh sách quan hệ mới

        Trả về danh sách cảnh báo
        """
        warnings = []

        # Có từ v5.1: ghi số chương để đồng bộ SQLite
        self._pending_sqlite_data["chapter"] = chapter

        # Xử lý thực thể xuất hiện
        for entity in result.get("entities_appeared", []):
            entity_id = entity.get("id")
            entity_type = entity.get("type")
            if entity_id:
                self.update_entity_appearance(entity_id, chapter, entity_type)
                resolved_type = entity_type or self.get_entity_type(entity_id) or "nhân vật"
                for alias in _unique_aliases(entity.get("mentions", [])):
                    entries = self._pending_alias_entries.setdefault(alias, [])
                    alias_entry = {"type": resolved_type, "id": entity_id}
                    if alias_entry not in entries:
                        entries.append(alias_entry)
                # Có từ v5.1: đệm lại để đồng bộ SQLite
                self._pending_sqlite_data["entities_appeared"].append(entity)

        # Xử lý thực thể mới
        for entity in result.get("entities_new", []):
            entity_id = entity.get("suggested_id") or entity.get("id")
            if entity_id and entity_id != "NEW":
                new_entity = EntityState(
                    id=entity_id,
                    name=entity.get("name", ""),
                    type=entity.get("type", "nhân vật"),
                    tier=entity.get("tier", "trang trí"),
                    aliases=_unique_aliases(
                        entity.get("mentions", []), entity.get("aliases", [])
                    ),
                    first_appearance=chapter,
                    last_appearance=chapter
                )
                if not self.add_entity(new_entity):
                    warnings.append(f"Thực thể đã tồn tại: {entity_id}")
                # Có từ v5.1: đệm lại để đồng bộ SQLite
                self._pending_sqlite_data["entities_new"].append(entity)

        # Xử lý biến đổi trạng thái
        for change in result.get("state_changes", []):
            self.record_state_change(
                entity_id=change.get("entity_id", ""),
                field=change.get("field", ""),
                old_value=change.get("old"),
                new_value=change.get("new"),
                reason=change.get("reason", ""),
                chapter=chapter
            )
            # Có từ v5.1: đệm lại để đồng bộ SQLite
            self._pending_sqlite_data["state_changes"].append(change)

        # Xử lý quan hệ
        for rel in result.get("relationships_new", []):
            self.add_relationship(
                from_entity=rel.get("from", ""),
                to_entity=rel.get("to", ""),
                rel_type=rel.get("type", ""),
                description=rel.get("description", ""),
                chapter=chapter
            )
            # Có từ v5.1: đệm lại để đồng bộ SQLite
            self._pending_sqlite_data["relationships_new"].append(rel)

        # Xử lý mục khử nhập nhằng chưa chắc chắn (không ảnh hưởng việc ghi thực thể, nhưng Writer phải nhìn thấy)
        warnings.extend(self._record_disambiguation(chapter, result.get("uncertain", [])))


        # Ghi chapter_meta (móc câu/mô thức/trạng thái kết thúc)
        chapter_meta = result.get("chapter_meta")
        if isinstance(chapter_meta, dict):
            meta_key = f"{int(chapter):04d}"
            self._state.setdefault("chapter_meta", {})
            self._state["chapter_meta"][meta_key] = chapter_meta
            self._pending_chapter_meta[meta_key] = chapter_meta
        # Cập nhật tiến độ
        self.update_progress(chapter)

        # Đồng bộ trạng thái nhân vật chính (entities_v3 → protagonist_state)
        self.sync_protagonist_from_entity()

        # Ghi trí nhớ dài hạn (best-effort, không chặn luồng chính)
        try:
            from .memory.writer import MemoryWriter

            writer = MemoryWriter(self.config)
            mem_result = writer.update_from_chapter_result(chapter, result)
            logger.info("memory_write: %s", mem_result)
        except Exception as exc:
            logger.warning("memory_write_failed: %s", exc)

        return warnings

    # ==================== Xuất dữ liệu ====================

    def export_for_context(self) -> Dict:
        """Xuất trạng thái rút gọn dùng cho ngữ cảnh (có từ v5.0, giữ ở v5.4)"""
        # Dựng dạng xem rút gọn từ entities_v3
        entities_flat = {}
        for type_name, entities in self._state.get("entities_v3", {}).items():
            for eid, e in entities.items():
                entities_flat[eid] = {
                    "name": e.get("canonical_name", eid),
                    "type": type_name,
                    "tier": e.get("tier", "trang trí"),
                    "current": e.get("current", {})
                }

        return {
            "progress": self._state.get("progress", {}),
            "entities": entities_flat,
            # Có từ v5.1: alias_index đã chuyển sang index.db, ở đây trả về rỗng (để tương thích)
            "alias_index": {},
            "recent_changes": [],  # Có từ v5.1: truy vấn từ index.db
            "disambiguation": {
                "warnings": self._state.get("disambiguation_warnings", [])[-self.config.export_disambiguation_slice:],
                "pending": self._state.get("disambiguation_pending", [])[-self.config.export_disambiguation_slice:],
            },
        }

    # ==================== Đồng bộ nhân vật chính ====================

    def get_protagonist_entity_id(self) -> Optional[str]:
        """Lấy ID thực thể nhân vật chính (qua dấu is_protagonist hoặc truy vấn SQLite)"""
        # Cách 1: truy vấn qua SQLStateManager (v5.1)
        if self._sql_state_manager:
            protagonist = self._sql_state_manager.get_protagonist()
            if protagonist:
                return protagonist.get("id")

        # Cách 2: tra biệt danh theo protagonist_state.name
        protag_name = self._state.get("protagonist_state", {}).get("name")
        if protag_name and self._sql_state_manager:
            entities = self._sql_state_manager._index_manager.get_entities_by_alias(protag_name)
            for entry in entities:
                if entry.get("type") == "nhân vật":
                    return entry.get("id")

        return None

    def sync_protagonist_from_entity(self, entity_id: str = None):
        """
        Đồng bộ trạng thái thực thể nhân vật chính vào protagonist_state (v5.1: đọc từ SQLite)

        Để các thành phần phụ thuộc protagonist_state như consistency-checker có dữ liệu mới nhất
        """
        if entity_id is None:
            entity_id = self.get_protagonist_entity_id()
        if entity_id is None:
            return

        entity = self.get_entity(entity_id, "nhân vật")
        if not entity:
            return

        current = entity.get("current")
        if not isinstance(current, dict):
            current = entity.get("current_json", {})
        if isinstance(current, str):
            try:
                current = json.loads(current) if current else {}
            except (json.JSONDecodeError, TypeError):
                current = {}
        if not isinstance(current, dict):
            current = {}
        protag = self._state.setdefault("protagonist_state", {})

        # Đồng bộ cảnh giới
        if "realm" in current:
            power = protag.setdefault("power", {})
            power["realm"] = current["realm"]
            if "layer" in current:
                power["layer"] = current["layer"]

        # Đồng bộ vị trí
        if "location" in current:
            loc = protag.setdefault("location", {})
            loc["current"] = current["location"]
            if "last_chapter" in current:
                loc["last_chapter"] = current["last_chapter"]

    def sync_protagonist_to_entity(self, entity_id: str = None):
        """
        Đồng bộ protagonist_state vào thực thể nhân vật chính trong entities_v3

        Để giữ nhất quán sau khi khởi tạo hoặc sửa tay protagonist_state
        """
        if entity_id is None:
            entity_id = self.get_protagonist_entity_id()
        if entity_id is None:
            return

        protag = self._state.get("protagonist_state", {})
        if not protag:
            return

        updates = {}

        # Đồng bộ cảnh giới
        power = protag.get("power", {})
        if power.get("realm"):
            updates["realm"] = power["realm"]
        if power.get("layer"):
            updates["layer"] = power["layer"]

        # Đồng bộ vị trí
        loc = protag.get("location", {})
        if loc.get("current"):
            updates["location"] = loc["current"]

        if updates:
            self.update_entity(entity_id, updates, "nhân vật")


# ==================== Giao diện CLI ====================

def main():
    import argparse
    import sys
    from pydantic import ValidationError
    from .cli_output import print_success, print_error
    from .cli_args import normalize_global_project_root, load_json_arg
    from .schemas import validate_data_agent_output, format_validation_error, normalize_data_agent_output
    from .index_manager import IndexManager

    parser = argparse.ArgumentParser(description="State Manager CLI (v5.4)")
    parser.add_argument("--project-root", type=str, help="Thư mục gốc dự án")

    subparsers = parser.add_subparsers(dest="command")

    # Đọc tiến độ
    subparsers.add_parser("get-progress")

    # Lấy thực thể
    get_entity_parser = subparsers.add_parser("get-entity")
    get_entity_parser.add_argument("--id", required=True)

    # Liệt kê thực thể
    list_parser = subparsers.add_parser("list-entities")
    list_parser.add_argument("--type", help="Lọc theo loại")
    list_parser.add_argument("--tier", help="Lọc theo tầng phân cấp")

    # Xử lý kết quả chương
    process_parser = subparsers.add_parser("process-chapter")
    process_parser.add_argument("--chapter", type=int, required=True, help="Số chương")
    process_parser.add_argument("--data", required=True, help="Kết quả xử lý định dạng JSON")

    # Truy vấn trạng thái chương
    status_get_parser = subparsers.add_parser("get-chapter-status")
    status_get_parser.add_argument("--chapter", type=int, required=True)

    # Đặt trạng thái chương
    status_set_parser = subparsers.add_parser("set-chapter-status")
    status_set_parser.add_argument("--chapter", type=int, required=True)
    status_set_parser.add_argument("--status", required=True,
        choices=["chapter_rejected", "chapter_drafted", "chapter_reviewed", "chapter_committed"])

    argv = normalize_global_project_root(sys.argv[1:])
    args = parser.parse_args(argv)
    command_started_at = time.perf_counter()

    # Khởi tạo
    config = None
    if args.project_root:
        # Cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện (phải chứa .webnovel/state.json)
        from project_locator import resolve_project_root
        from .config import DataModulesConfig

        try:
            resolved_root = resolve_project_root(args.project_root)
        except FileNotFoundError as exc:
            print_error(
                "INVALID_PROJECT_ROOT",
                str(exc),
                suggestion="Hãy truyền vào thư mục gốc dự án truyện chứa .webnovel/state.json, hoặc phân giải project_root qua webnovel.py trước.",
                )
            raise SystemExit(1) from exc
        config = DataModulesConfig.from_project_root(resolved_root)

    manager = StateManager(config)
    logger = IndexManager(config)
    json_base_dir = manager.config.project_root
    tool_name = f"state_manager:{args.command or 'unknown'}"

    def _append_timing(success: bool, *, error_code: str | None = None, error_message: str | None = None, chapter: int | None = None):
        elapsed_ms = int((time.perf_counter() - command_started_at) * 1000)
        safe_append_perf_timing(
            manager.config.project_root,
            tool_name=tool_name,
            success=success,
            elapsed_ms=elapsed_ms,
            chapter=chapter,
            error_code=error_code,
            error_message=error_message,
        )

    def emit_success(data=None, message: str = "ok", chapter: int | None = None):
        print_success(data, message=message)
        safe_log_tool_call(logger, tool_name=tool_name, success=True)
        _append_timing(True, chapter=chapter)

    def emit_error(code: str, message: str, suggestion: str | None = None, chapter: int | None = None):
        print_error(code, message, suggestion=suggestion)
        safe_log_tool_call(
            logger,
            tool_name=tool_name,
            success=False,
            error_code=code,
            error_message=message,
        )
        _append_timing(False, error_code=code, error_message=message, chapter=chapter)

    if args.command == "get-progress":
        emit_success(manager._state.get("progress", {}), message="progress")

    elif args.command == "get-entity":
        entity = manager.get_entity(args.id)
        if entity:
            emit_success(entity, message="entity")
        else:
            emit_error("NOT_FOUND", f"Không tìm thấy thực thể: {args.id}")

    elif args.command == "list-entities":
        if args.type:
            entities = manager.get_entities_by_type(args.type)
        elif args.tier:
            entities = manager.get_entities_by_tier(args.tier)
        else:
            entities = manager.get_all_entities()

        payload = [{"id": eid, **e} for eid, e in entities.items()]
        emit_success(payload, message="entities")

    elif args.command == "process-chapter":
        data = load_json_arg(args.data, base_dir=json_base_dir)
        validated = None
        last_exc = None
        for _ in range(3):
            try:
                validated = validate_data_agent_output(data)
                break
            except ValidationError as exc:
                last_exc = exc
                data = normalize_data_agent_output(data)
        if validated is None:
            err = format_validation_error(last_exc) if last_exc else {
                "code": "SCHEMA_VALIDATION_FAILED",
                "message": "Kiểm tra cấu trúc dữ liệu thất bại",
                "details": {"errors": []},
                "suggestion": "Hãy kiểm tra xem các trường đầu ra của data-agent đã đầy đủ và đúng kiểu chưa",
            }
            emit_error(err["code"], err["message"], suggestion=err.get("suggestion"))
            return

        warnings = manager.process_chapter_result(args.chapter, validated.model_dump(by_alias=True))
        save_result = manager.save_state()
        if not save_result.get("sqlite_sync_ok", True):
            emit_error(
                "SQLITE_SYNC_FAILED",
                "Trạng thái chương đã ghi vào state.json, nhưng đồng bộ SQLite thất bại",
                suggestion=f"Hãy chạy webnovel.py projections retry --chapter {args.chapter} để bù projection",
                chapter=args.chapter,
            )
            raise SystemExit(1)
        emit_success({"chapter": args.chapter, "warnings": warnings}, message="chapter_processed", chapter=args.chapter)

    elif args.command == "get-chapter-status":
        manager._load_state()
        status = manager.get_chapter_status(args.chapter)
        emit_success({"chapter": args.chapter, "status": status},
                     message="chapter_status")

    elif args.command == "set-chapter-status":
        manager._load_state()
        manager.set_chapter_status(args.chapter, args.status)
        emit_success({"chapter": args.chapter, "status": args.status},
                     message="chapter_status_set")

    else:
        emit_error("UNKNOWN_COMMAND", "Chưa chỉ định lệnh hợp lệ", suggestion="Hãy xem --help")


if __name__ == "__main__":
    if sys.platform == "win32":
        enable_windows_utf8_stdio()
    main()
