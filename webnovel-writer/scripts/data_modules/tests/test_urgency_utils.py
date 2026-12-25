#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử đơn vị urgency_utils.coerce_urgency."""
from __future__ import annotations

import math
import sys
from pathlib import Path

import pytest

# Bảo đảm scripts/ nằm trong sys.path
_scripts_dir = str(Path(__file__).resolve().parent.parent.parent)
if _scripts_dir not in sys.path:
    sys.path.insert(0, _scripts_dir)

from data_modules.urgency_utils import coerce_urgency


class TestCoerceUrgencyNumeric:
    """Đầu vào dạng số được dùng trực tiếp."""

    def test_int_input(self):
        assert coerce_urgency(80) == 80.0

    def test_float_input(self):
        assert coerce_urgency(0.9) == pytest.approx(0.9)

    def test_zero(self):
        assert coerce_urgency(0) == 0.0

    def test_large_number_not_clamped(self):
        # Bản cài đặt hiện tại không chặn cận trên, chỉ chuẩn hóa; sau này cần clamp thì thêm riêng.
        assert coerce_urgency(150) == 150.0

    def test_negative_number_preserved(self):
        # Số âm tuy ít dùng nhưng coerce không được lặng lẽ sửa nó.
        assert coerce_urgency(-5) == -5.0


class TestCoerceUrgencyString:
    """Đầu vào dạng chuỗi được ánh xạ hoặc phân tích."""

    @pytest.mark.parametrize(
        "label,expected",
        [
            ("high", 100.0),
            ("HIGH", 100.0),
            ("  High  ", 100.0),
            ("medium", 60.0),
            ("Medium", 60.0),
            ("low", 20.0),
        ],
    )
    def test_natural_language_label(self, label, expected):
        assert coerce_urgency(label) == expected

    @pytest.mark.parametrize(
        "numeric_str,expected",
        [
            ("100", 100.0),
            ("3.14", 3.14),
            ("1e2", 100.0),
            (" 42 ", 42.0),
        ],
    )
    def test_numeric_string(self, numeric_str, expected):
        assert coerce_urgency(numeric_str) == pytest.approx(expected)

    def test_unknown_label_returns_default(self):
        # "critical"/"urgent"... không có trong bảng ánh xạ → dùng default
        assert coerce_urgency("critical") == 0.0
        assert coerce_urgency("critical", default=50.0) == 50.0

    def test_empty_string_returns_default(self):
        assert coerce_urgency("") == 0.0
        assert coerce_urgency("   ") == 0.0

    def test_invalid_string_does_not_raise(self):
        """Then chốt: bản cũ sẽ raise, bản mới phải trả về default an toàn."""
        try:
            result = coerce_urgency("not-a-number")
        except Exception as e:  # pragma: no cover - regression guard
            pytest.fail(f"coerce_urgency should not raise on invalid string: {e}")
        assert result == 0.0


class TestCoerceUrgencyOther:
    """Các kiểu khác/trường hợp biên."""

    def test_none(self):
        assert coerce_urgency(None) == 0.0

    def test_none_with_custom_default(self):
        assert coerce_urgency(None, default=42.0) == 42.0

    def test_bool_returns_default(self):
        # bool là lớp con của int nhưng không mang nghĩa urgency; trả về default một cách tường minh.
        assert coerce_urgency(True) == 0.0
        assert coerce_urgency(False) == 0.0

    def test_list_returns_default(self):
        assert coerce_urgency([100]) == 0.0

    def test_dict_returns_default(self):
        assert coerce_urgency({"urgency": 100}) == 0.0


class TestRegressionOriginalBug:
    """Tái hiện Issue: data-agent xuất urgency dạng chuỗi khiến phía sau ValueError."""

    def test_high_no_longer_raises(self):
        """Mã cũ float("high") ném ValueError, mã mới phải trả về bình thường."""
        result = coerce_urgency("high")
        assert math.isfinite(result)
        assert result > 0
