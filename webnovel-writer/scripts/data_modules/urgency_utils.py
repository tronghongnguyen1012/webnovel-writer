#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tiện ích chuẩn hóa kiểu của trường urgency.

Khi sinh commit, LLM có thể viết ``urgency`` thành chuỗi ngôn ngữ tự nhiên
(``"high"``/``"medium"``/``"low"``), còn phía tiêu thụ (``MemoryContractAdapter``,
``status_reporter``, v.v.) đều xử lý theo số 0-100. Module này là cửa vào thống nhất,
tránh để ``ValueError`` kiểu ``float("high")`` rải rác khắp nơi khiến các lệnh như
``get_open_loops()`` lặng lẽ trả về danh sách rỗng vì bị ``except`` nuốt lỗi.

Ánh xạ chuỗi → số theo quy ước, khớp với ``DataModulesConfig.foreshadowing_urgency_score_*``:
``high≈100``, ``medium≈60``, ``low≈20``.
"""
from __future__ import annotations

from typing import Any


# Ánh xạ chuỗi → số; khớp với config.foreshadowing_urgency_score_*.
# Để ở dạng hằng của module để nơi gọi cần thì tham chiếu thẳng được ý nghĩa.
_URGENCY_STRING_MAP = {
    "high": 100.0,
    "medium": 60.0,
    "low": 20.0,
}


def coerce_urgency(value: Any, default: float = 0.0) -> float:
    """Chuẩn hóa đầu vào bất kỳ thành số thực 0-100.

    Đầu vào hỗ trợ:

    - ``int`` / ``float``: chuyển nguyên sang ``float``.
    - Chuỗi dạng số (như ``"100"``, ``"3.14"``, ``"1e2"``): phân tích bằng ``float()`` rồi trả về.
    - Chuỗi ngôn ngữ tự nhiên (``"high"``/``"medium"``/``"low"``, không phân biệt hoa thường, khoảng trắng):
      ánh xạ thành giá trị định sẵn.
    - ``None``, chuỗi rỗng, giá trị khác không phân tích được: trả về ``default``.

    Mục tiêu thiết kế: phía tiêu thụ không sập cả loạt chỉ vì một trường sai kiểu.
    """
    if value is None:
        return default
    if isinstance(value, bool):
        # bool là lớp con của int, loại riêng ra để tránh nhiễu nghĩa kiểu True→1.0 / False→0.0.
        return default
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        s = value.strip().lower()
        if not s:
            return default
        if s in _URGENCY_STRING_MAP:
            return _URGENCY_STRING_MAP[s]
        try:
            return float(s)
        except ValueError:
            return default
    return default
