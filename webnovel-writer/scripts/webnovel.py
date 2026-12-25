#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script cửa vào thống nhất của webnovel (không cần `cd`)

Ví dụ cách dùng:
  python "<SCRIPTS_DIR>/webnovel.py" preflight
  python "<SCRIPTS_DIR>/webnovel.py" where
  python "<SCRIPTS_DIR>/webnovel.py" index stats

Ghi chú:
- Script này chỉ thêm thư mục `scripts/` chứa nó vào sys.path rồi chuyển tiếp tới `data_modules.webnovel`.
- Phù hợp với cách gọi khi skills/agents cài ở cấp dự án hoặc cấp người dùng (~/.claude).
"""

from __future__ import annotations

import sys
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio


def main() -> None:
    scripts_dir = Path(__file__).resolve().parent
    sys.path.insert(0, str(scripts_dir))

    # Import trễ, tránh lúc sys.path chưa sẵn sàng
    from data_modules.webnovel import main as _main

    _main()


if __name__ == "__main__":
    enable_windows_utf8_stdio(skip_in_pytest=True)
    main()
