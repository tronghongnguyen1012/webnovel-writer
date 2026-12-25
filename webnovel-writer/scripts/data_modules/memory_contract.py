#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Định nghĩa kiểu và Protocol của contract trí nhớ.

Bên dùng ở tầng trên (context-agent, data-agent, reviewer) chỉ phụ thuộc kiểu và giao thức trong module này,
không phụ thuộc trực tiếp vào hiện thực cụ thể như StateManager / IndexManager / ScratchpadManager.

Hiện thực cụ thể xem memory_contract_adapter.py.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any, Dict, List, Optional, Protocol, runtime_checkable


# ---------------------------------------------------------------------------
# Các kiểu trả về của contract
# ---------------------------------------------------------------------------

@dataclass
class CommitResult:
    """Giá trị trả về của commit_chapter."""
    chapter: int
    entities_added: int = 0
    entities_updated: int = 0
    state_changes_recorded: int = 0
    relationships_added: int = 0
    memory_items_added: int = 0
    summary_path: str = ""
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class EntitySnapshot:
    """Giá trị trả về của query_entity."""
    id: str
    name: str
    type: str = "nhân vật"
    tier: str = "cốt lõi"
    aliases: List[str] = field(default_factory=list)
    attributes: Dict[str, Any] = field(default_factory=dict)
    first_appearance: int = 0
    last_appearance: int = 0
    recent_state_changes: List[Dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class Rule:
    """Một mục trong giá trị trả về của query_rules."""
    id: str
    subject: str
    field: str
    value: str
    domain: str = ""
    source_chapter: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class OpenLoop:
    """Một mục trong giá trị trả về của get_open_loops."""
    id: str
    content: str
    status: str = "active"
    planted_chapter: int = 0
    expected_payoff: str = ""
    urgency: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class TimelineEvent:
    """Một mục trong giá trị trả về của get_timeline."""
    event: str
    chapter: int = 0
    time_hint: str = ""
    event_type: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class ContextPack:
    """Giá trị trả về của load_context. Cấu trúc cụ thể của sections do nơi gọi tự hiểu."""
    chapter: int
    sections: Dict[str, Any] = field(default_factory=dict)
    budget_used_tokens: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


# ---------------------------------------------------------------------------
# Protocol của contract
# ---------------------------------------------------------------------------

@runtime_checkable
class MemoryContract(Protocol):
    """Contract chung của module trí nhớ.

    Bên dùng ở tầng trên phụ thuộc Protocol này, không phụ thuộc lớp hiện thực cụ thể.
    """

    def commit_chapter(self, chapter: int, result: dict) -> CommitResult:
        """Nộp sau khi viết: ghi kết quả xử lý chương vào mọi kho lưu trữ."""
        ...

    def load_context(self, chapter: int, budget_tokens: int = 4000) -> ContextPack:
        """Đọc trước khi viết: nạp gói ngữ cảnh của chương."""
        ...

    def query_entity(self, entity_id: str) -> Optional[EntitySnapshot]:
        """Truy vấn ảnh chụp của một thực thể."""
        ...

    def query_rules(self, domain: str = "") -> List[Rule]:
        """Truy vấn quy tắc thế giới, có thể lọc theo domain."""
        ...

    def read_summary(self, chapter: int) -> str:
        """Đọc văn bản tóm tắt chương."""
        ...

    def get_open_loops(self, status: str = "active") -> List[OpenLoop]:
        """Truy vấn phục bút/nghi vấn chưa khép lại."""
        ...

    def get_timeline(self, from_ch: int, to_ch: int) -> List[TimelineEvent]:
        """Truy vấn sự kiện dòng thời gian trong khoảng chương."""
        ...
