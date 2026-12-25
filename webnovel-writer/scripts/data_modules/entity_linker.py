#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Entity Linker - module hỗ trợ khử nhập nhằng thực thể (v5.4)

Cung cấp cho Data Agent các chức năng hỗ trợ khử nhập nhằng thực thể:
- Đánh giá độ tin cậy
- Quản lý chỉ mục biệt danh (qua bảng aliases của index.db)
- Ghi lại kết quả khử nhập nhằng

Thay đổi ở v5.1 (giữ ở v5.4):
- Biệt danh chuyển từ state.json sang bảng aliases của index.db
- Đọc ghi biệt danh bằng IndexManager
- Bỏ thao tác trực tiếp lên state.json
"""

from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field

from .config import get_config
from .index_manager import IndexManager
from .observability import safe_log_tool_call


@dataclass
class DisambiguationResult:
    """Kết quả khử nhập nhằng"""
    mention: str
    entity_id: Optional[str]
    confidence: float
    candidates: List[str] = field(default_factory=list)
    adopted: bool = False
    warning: Optional[str] = None


class EntityLinker:
    """Bộ liên kết thực thể - hỗ trợ Data Agent khử nhập nhằng thực thể (SQLite v5.1, giữ ở v5.4)"""

    def __init__(self, config=None):
        self.config = config or get_config()
        self._index_manager = IndexManager(self.config)

    # ==================== Quản lý biệt danh (SQLite v5.1, giữ ở v5.4) ====================

    def register_alias(self, entity_id: str, alias: str, entity_type: str = "nhân vật") -> bool:
        """Đăng ký biệt danh mới (có từ v5.1: ghi vào bảng aliases của index.db)"""
        if not alias or not entity_id:
            return False
        return self._index_manager.register_alias(alias, entity_id, entity_type)

    def lookup_alias(self, mention: str, entity_type: str = None) -> Optional[str]:
        """Tra ID thực thể ứng với biệt danh (trả về kết quả khớp đầu tiên, có thể lọc theo loại)"""
        entries = self._index_manager.get_entities_by_alias(mention)
        if not entries:
            return None

        if entity_type:
            for entry in entries:
                if entry.get("type") == entity_type:
                    return entry.get("id")
            return None
        else:
            return entries[0].get("id") if entries else None

    def lookup_alias_all(self, mention: str) -> List[Dict]:
        """Tra mọi thực thể ứng với biệt danh (một - nhiều)"""
        entries = self._index_manager.get_entities_by_alias(mention)
        return [{"type": e.get("type"), "id": e.get("id")} for e in entries]

    def get_all_aliases(self, entity_id: str, entity_type: str = None) -> List[str]:
        """Lấy mọi biệt danh của thực thể"""
        return self._index_manager.get_entity_aliases(entity_id)

    # ==================== Đánh giá độ tin cậy ====================

    def evaluate_confidence(self, confidence: float) -> Tuple[str, bool, Optional[str]]:
        """
        Đánh giá độ tin cậy, trả về (action, adopt, warning)

        - action: "auto" | "warn" | "manual"
        - adopt: có dùng hay không
        - warning: nội dung cảnh báo
        """
        if confidence >= self.config.extraction_confidence_high:
            return ("auto", True, None)
        elif confidence >= self.config.extraction_confidence_medium:
            return ("warn", True, f"Khớp độ tin cậy trung bình (confidence: {confidence:.2f})")
        else:
            return ("manual", False, f"Cần xác nhận thủ công (confidence: {confidence:.2f})")

    def process_uncertain(
        self,
        mention: str,
        candidates: List[str],
        suggested: str,
        confidence: float,
        context: str = ""
    ) -> DisambiguationResult:
        """
        Xử lý phép khớp thực thể chưa chắc chắn

        Trả về kết quả khử nhập nhằng, gồm có dùng hay không, cảnh báo, v.v.
        """
        action, adopt, warning = self.evaluate_confidence(confidence)

        result = DisambiguationResult(
            mention=mention,
            entity_id=suggested if adopt else None,
            confidence=confidence,
            candidates=candidates,
            adopted=adopt,
            warning=warning
        )

        return result

    # ==================== Xử lý theo lô ====================

    def process_extraction_result(
        self,
        uncertain_items: List[Dict]
    ) -> Tuple[List[DisambiguationResult], List[str]]:
        """
        Xử lý các mục uncertain trong kết quả AI trích xuất

        Trả về (results, warnings)
        """
        results = []
        warnings = []

        for item in uncertain_items:
            result = self.process_uncertain(
                mention=item.get("mention", ""),
                candidates=item.get("candidates", []),
                suggested=item.get("suggested", ""),
                confidence=item.get("confidence", 0.0),
                context=item.get("context", "")
            )
            results.append(result)

            if result.warning:
                warnings.append(f"{result.mention} → {result.entity_id}: {result.warning}")

        return results, warnings

    def register_new_entities(
        self,
        new_entities: List[Dict]
    ) -> List[str]:
        """
        Đăng ký biệt danh cho thực thể mới (có từ v5.1, giữ ở v5.4)

        Trả về danh sách ID thực thể đã đăng ký
        """
        registered = []

        for entity in new_entities:
            entity_id = entity.get("suggested_id") or entity.get("id")
            if not entity_id or entity_id == "NEW":
                continue

            entity_type = entity.get("type", "nhân vật")

            # Đăng ký tên chính
            name = entity.get("name", "")
            if name:
                self.register_alias(entity_id, name, entity_type)

            # Đăng ký cách nhắc tới
            for mention in entity.get("mentions", []):
                if mention and mention != name:
                    self.register_alias(entity_id, mention, entity_type)

            registered.append(entity_id)

        return registered


# ==================== Giao diện CLI ====================

def main():
    import argparse
    import sys
    from .cli_output import print_success, print_error
    from .cli_args import normalize_global_project_root
    from .index_manager import IndexManager

    parser = argparse.ArgumentParser(description="Entity Linker CLI (v5.4 SQLite)")
    parser.add_argument("--project-root", type=str, help="Thư mục gốc dự án")

    subparsers = parser.add_subparsers(dest="command")

    # Đăng ký biệt danh
    register_parser = subparsers.add_parser("register-alias")
    register_parser.add_argument("--entity", required=True, help="ID thực thể")
    register_parser.add_argument("--alias", required=True, help="Bí danh")
    register_parser.add_argument("--type", default="nhân vật", help="Loại thực thể (mặc định: nhân vật)")

    # Tra biệt danh
    lookup_parser = subparsers.add_parser("lookup")
    lookup_parser.add_argument("--mention", required=True, help="Văn bản được nhắc đến")
    lookup_parser.add_argument("--type", help="Lọc theo loại")

    # Tra mọi kết quả khớp (một - nhiều)
    lookup_all_parser = subparsers.add_parser("lookup-all")
    lookup_all_parser.add_argument("--mention", required=True, help="Văn bản được nhắc đến")

    # Liệt kê biệt danh
    list_parser = subparsers.add_parser("list-aliases")
    list_parser.add_argument("--entity", required=True, help="ID thực thể")
    list_parser.add_argument("--type", help="Loại thực thể")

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

    linker = EntityLinker(config)
    logger = IndexManager(config)
    tool_name = f"entity_linker:{args.command or 'unknown'}"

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

    if args.command == "register-alias":
        entity_type = getattr(args, "type", "nhân vật")
        success = linker.register_alias(args.entity, args.alias, entity_type)
        if success:
            emit_success({"entity": args.entity, "alias": args.alias, "type": entity_type}, message="alias_registered")
        else:
            emit_error("ALIAS_EXISTS", "Đăng ký thất bại hoặc bí danh đã tồn tại")

    elif args.command == "lookup":
        entity_type = getattr(args, "type", None)
        entity_id = linker.lookup_alias(args.mention, entity_type)
        if entity_id:
            emit_success({"mention": args.mention, "entity": entity_id}, message="lookup")
        else:
            emit_error("NOT_FOUND", f"Không tìm thấy bí danh: {args.mention}")

    elif args.command == "lookup-all":
        matches = linker.lookup_alias_all(args.mention)
        emit_success(matches, message="lookup_all")

    elif args.command == "list-aliases":
        entity_type = getattr(args, "type", None)
        aliases = linker.get_all_aliases(args.entity, entity_type)
        emit_success(aliases, message="aliases")

    else:
        emit_error("UNKNOWN_COMMAND", "Chưa chỉ định lệnh hợp lệ", suggestion="Hãy xem --help")


if __name__ == "__main__":
    main()
