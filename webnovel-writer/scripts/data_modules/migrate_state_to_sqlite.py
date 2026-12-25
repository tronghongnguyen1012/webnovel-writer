#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
migrate_state_to_sqlite.py - script chuyển dữ liệu (v5.4)

Chuyển dữ liệu lớn trong state.json sang SQLite (index.db):
- entities_v3 → bảng entities
- alias_index → bảng aliases
- state_changes → bảng state_changes
- structured_relationships → bảng relationships

Sau khi chuyển, state.json chỉ giữ dữ liệu gọn (< 5KB):
- progress
- protagonist_state
- strand_tracker
- disambiguation_warnings/pending
- project_info
- world_settings (khung)
- plot_threads
- relationships (bản rút gọn)
- review_checkpoints

Cách dùng:
    python -m data_modules.migrate_state_to_sqlite --project-root "D:/wk/Đấu Phá Thương Khung"
    python -m data_modules.migrate_state_to_sqlite --project-root "." --dry-run
    python -m data_modules.migrate_state_to_sqlite --project-root "." --backup
"""

import json
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

from .config import get_config, DataModulesConfig
from .sql_state_manager import SQLStateManager, EntityData
from security_utils import atomic_write_json


def migrate_state_to_sqlite(
    config: DataModulesConfig,
    dry_run: bool = False,
    backup: bool = True,
    verbose: bool = True
) -> Dict[str, int]:
    """
    Thực hiện chuyển dữ liệu

    Tham số:
    - config: đối tượng cấu hình
    - dry_run: chỉ phân tích, không ghi thật
    - backup: sao lưu state.json trước khi chuyển
    - verbose: in nhật ký chi tiết

    Trả về: thống kê việc chuyển
    """
    stats = {
        "entities": 0,
        "aliases": 0,
        "state_changes": 0,
        "relationships": 0,
        "skipped": 0,
        "errors": 0
    }

    # Đọc state.json
    state_file = config.state_file
    if not state_file.exists():
        if verbose:
            print(f"❌ state.json không tồn tại: {state_file}")
        return stats

    with open(state_file, 'r', encoding='utf-8') as f:
        state = json.load(f)

    if verbose:
        file_size = state_file.stat().st_size / 1024
        print(f"📄 Đang đọc state.json ({file_size:.1f} KB)")

    # Sao lưu
    if backup and not dry_run:
        backup_file = state_file.with_suffix(f".json.backup-{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        shutil.copy(state_file, backup_file)
        if verbose:
            print(f"💾 Đã sao lưu tới: {backup_file}")

    # Khởi tạo SQLStateManager
    sql_manager = SQLStateManager(config)

    # 1. Chuyển entities_v3
    entities_v3 = state.get("entities_v3", {})
    if verbose:
        print("\n🔄 Đang di trú entities_v3...")

    for entity_type, entities in entities_v3.items():
        if not isinstance(entities, dict):
            continue

        for entity_id, entity_data in entities.items():
            if not isinstance(entity_data, dict):
                stats["skipped"] += 1
                continue

            try:
                entity = EntityData(
                    id=entity_id,
                    type=entity_type,
                    name=entity_data.get("canonical_name", entity_data.get("name", entity_id)),
                    tier=entity_data.get("tier", "trang trí"),
                    desc=entity_data.get("desc", ""),
                    current=entity_data.get("current", {}),
                    aliases=[],  # Biệt danh xử lý riêng
                    first_appearance=entity_data.get("first_appearance", 0),
                    last_appearance=entity_data.get("last_appearance", 0),
                    is_protagonist=entity_data.get("is_protagonist", False)
                )

                if not dry_run:
                    sql_manager.upsert_entity(entity)
                stats["entities"] += 1

                if verbose and stats["entities"] % 50 == 0:
                    print(f"  Đã di trú {stats['entities']} thực thể...")

            except Exception as e:
                stats["errors"] += 1
                if verbose:
                    print(f"  ⚠️ Di trú thực thể thất bại {entity_id}: {e}")

    if verbose:
        print(f"  ✅ Thực thể: {stats['entities']}")

    # 2. Chuyển alias_index
    alias_index = state.get("alias_index", {})
    if verbose:
        print("\n🔄 Đang di trú alias_index...")

    for alias, entries in alias_index.items():
        if not isinstance(entries, list):
            continue

        for entry in entries:
            if not isinstance(entry, dict):
                stats["skipped"] += 1
                continue

            entity_id = entry.get("id")
            entity_type = entry.get("type")
            if not entity_id or not entity_type:
                stats["skipped"] += 1
                continue

            try:
                if not dry_run:
                    sql_manager.register_alias(alias, entity_id, entity_type)
                stats["aliases"] += 1

            except Exception as e:
                stats["errors"] += 1
                if verbose:
                    print(f"  ⚠️ Di trú bí danh thất bại {alias}: {e}")

    if verbose:
        print(f"  ✅ Bí danh: {stats['aliases']}")

    # 3. Chuyển state_changes
    state_changes = state.get("state_changes", [])
    if verbose:
        print("\n🔄 Đang di trú state_changes...")

    for change in state_changes:
        if not isinstance(change, dict):
            stats["skipped"] += 1
            continue

        try:
            entity_id = change.get("entity_id", "")
            if not entity_id:
                stats["skipped"] += 1
                continue

            if not dry_run:
                sql_manager.record_state_change(
                    entity_id=entity_id,
                    field=change.get("field", ""),
                    old_value=change.get("old", change.get("old_value", "")),
                    new_value=change.get("new", change.get("new_value", "")),
                    reason=change.get("reason", ""),
                    chapter=change.get("chapter", 0)
                )
            stats["state_changes"] += 1

        except Exception as e:
            stats["errors"] += 1
            if verbose:
                print(f"  ⚠️ Di trú biến đổi trạng thái thất bại: {e}")

    if verbose:
        print(f"  ✅ Biến đổi trạng thái: {stats['state_changes']}")

    # 4. Chuyển structured_relationships
    relationships = state.get("structured_relationships", [])
    if verbose:
        print("\n🔄 Đang di trú structured_relationships...")

    for rel in relationships:
        if not isinstance(rel, dict):
            stats["skipped"] += 1
            continue

        try:
            from_entity = rel.get("from", rel.get("from_entity", ""))
            to_entity = rel.get("to", rel.get("to_entity", ""))
            if not from_entity or not to_entity:
                stats["skipped"] += 1
                continue

            if not dry_run:
                sql_manager.upsert_relationship(
                    from_entity=from_entity,
                    to_entity=to_entity,
                    type=rel.get("type", "quen biết"),
                    description=rel.get("description", ""),
                    chapter=rel.get("chapter", 0)
                )
            stats["relationships"] += 1

        except Exception as e:
            stats["errors"] += 1
            if verbose:
                print(f"  ⚠️ Di trú quan hệ thất bại: {e}")

    if verbose:
        print(f"  ✅ Quan hệ: {stats['relationships']}")

    # 5. Rút gọn state.json (bỏ các trường đã chuyển)
    if stats["errors"]:
        if verbose:
            print("\n⚠️ Có lỗi di trú, đã giữ lại các trường gốc")
    elif not dry_run:
        if verbose:
            print("\n🔄 Đang tinh gọn state.json...")

        # Các trường giữ lại
        slim_state = {
            "project_info": state.get("project_info", {}),
            "progress": state.get("progress", {}),
            "protagonist_state": state.get("protagonist_state", {}),
            "strand_tracker": state.get("strand_tracker", {}),
            "world_settings": _slim_world_settings(state.get("world_settings", {})),
            "plot_threads": state.get("plot_threads", {}),
            "relationships": _slim_relationships(state.get("relationships", {})),
            "review_checkpoints": state.get("review_checkpoints", [])[-10:],  # Chỉ giữ 10 mục gần nhất
            "disambiguation_warnings": state.get("disambiguation_warnings", [])[-20:],
            "disambiguation_pending": state.get("disambiguation_pending", [])[-10:],
            # Dấu có từ v5.1
            "_migrated_to_sqlite": True,
            "_migration_timestamp": datetime.now().isoformat()
        }

        atomic_write_json(state_file, slim_state, use_lock=True)

        new_size = state_file.stat().st_size / 1024
        if verbose:
            print(f"  ✅ Sau tinh gọn: {new_size:.1f} KB")

    # In thống kê
    if verbose:
        print("\n" + "=" * 50)
        print("📊 Thống kê di trú:")
        print(f"  Thực thể: {stats['entities']}")
        print(f"  Bí danh: {stats['aliases']}")
        print(f"  Biến đổi trạng thái: {stats['state_changes']}")
        print(f"  Quan hệ: {stats['relationships']}")
        print(f"  Bỏ qua: {stats['skipped']}")
        print(f"  Lỗi: {stats['errors']}")
        if dry_run:
            print("\n⚠️ Đây là chế độ dry-run, thực tế chưa ghi dữ liệu nào")

    return stats


def _slim_world_settings(world_settings: Dict) -> Dict:
    """Rút gọn world_settings, chỉ giữ khung"""
    if not isinstance(world_settings, dict):
        return {}

    slim = {}

    # power_system: chỉ giữ tên cấp bậc
    power_system = world_settings.get("power_system", [])
    if isinstance(power_system, list):
        slim["power_system"] = [
            p.get("name") if isinstance(p, dict) else p
            for p in power_system[:20]  # Tối đa 20 cấp bậc
        ]

    # factions: chỉ giữ tên và mô tả ngắn
    factions = world_settings.get("factions", [])
    if isinstance(factions, list):
        slim["factions"] = [
            {"name": f.get("name"), "type": f.get("type")}
            if isinstance(f, dict) else f
            for f in factions[:30]  # Tối đa 30 thế lực
        ]

    # locations: chỉ giữ tên
    locations = world_settings.get("locations", [])
    if isinstance(locations, list):
        slim["locations"] = [
            loc.get("name") if isinstance(loc, dict) else loc
            for loc in locations[:50]  # Tối đa 50 địa điểm
        ]

    return slim


def _slim_relationships(relationships: Dict) -> Dict:
    """Rút gọn relationships, chỉ giữ quan hệ cốt lõi"""
    if not isinstance(relationships, dict):
        return {}

    # Chỉ giữ chính từ điển relationships, không rút gọn thêm
    # Vì bản thân trường này vốn đã nhỏ
    return relationships


def main():
    import argparse
    from .cli_output import print_success, print_error
    from .index_manager import IndexManager

    parser = argparse.ArgumentParser(description="Di trú state.json sang SQLite (v5.4)")
    parser.add_argument("--project-root", type=str, required=True, help="Thư mục gốc dự án")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ phân tích, không ghi thực tế")
    parser.add_argument("--backup", action="store_true", default=True, help="Sao lưu trước khi di trú")
    parser.add_argument("--no-backup", action="store_true", help="Không sao lưu")
    parser.add_argument("--quiet", action="store_true", help="Chế độ im lặng")

    args = parser.parse_args()

    # Cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện (phải chứa .webnovel/state.json)
    from project_locator import resolve_project_root

    resolved_root = resolve_project_root(args.project_root)
    config = DataModulesConfig.from_project_root(resolved_root)
    backup = not args.no_backup
    logger = IndexManager(config)
    tool_name = "migrate_state_to_sqlite"

    try:
        stats = migrate_state_to_sqlite(
            config=config,
            dry_run=args.dry_run,
            backup=backup,
            verbose=False,
        )
    except Exception as exc:
        print_error("MIGRATE_FAILED", str(exc), suggestion="Kiểm tra quyền truy cập state.json và index.db")
        try:
            logger.log_tool_call(tool_name, False, error_code="MIGRATE_FAILED", error_message=str(exc))
        except Exception:
            pass
        raise SystemExit(1)

    if stats.get("errors", 0) > 0:
        print_error("MIGRATE_ERRORS", "Quá trình di trú phát sinh lỗi", details=stats)
        try:
            logger.log_tool_call(tool_name, False, error_code="MIGRATE_ERRORS", error_message="Quá trình di trú phát sinh lỗi")
        except Exception:
            pass
        raise SystemExit(1)

    print_success({"project": str(config.project_root), **stats}, message="migrated")
    try:
        logger.log_tool_call(tool_name, True)
    except Exception:
        pass


if __name__ == "__main__":
    main()
