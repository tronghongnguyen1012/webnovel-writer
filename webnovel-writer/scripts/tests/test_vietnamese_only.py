#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bảo đảm repo chỉ dùng tiếng Việt; chữ Hán chỉ được nằm ở phần nhận diện dự án cũ."""

from __future__ import annotations

import os
import re
from pathlib import Path

_PACKAGE_ROOT = Path(__file__).resolve().parents[2]
_REPO_ROOT = _PACKAGE_ROOT.parent

_HAN = re.compile("[\u3400-\u9fff\uf900-\ufaff]")
_TEXT_SUFFIXES = {
    ".css", ".csv", ".html", ".js", ".json", ".jsonl", ".jsx", ".md", ".mjs",
    ".ps1", ".py", ".sh", ".toml", ".txt", ".yaml", ".yml",
}
_SKIP_DIRS = {
    ".agents", ".claude", ".codex", ".gemini", ".git", ".npm-cache", ".pytest_cache", ".tmp",
    ".trellis", ".venv", ".webnovel", ".worktrees", "__pycache__", "dist", "htmlcov", "node_modules", "venv",
}
_ALLOWED = {
    "scripts/data_modules/legacy_zh.py",
    "scripts/data_modules/legacy_zh_labels.json",
    "scripts/data_modules/tests/test_localize_project.py",
}


def _scan_root() -> Path:
    """Quét cả repo khi chạy từ bản clone; khi chạy từ plugin đã cài thì chỉ quét gói plugin."""
    return _REPO_ROOT if (_REPO_ROOT / ".claude-plugin" / "marketplace.json").is_file() else _PACKAGE_ROOT


def _find_han(root: Path) -> list[str]:
    allowed = {(_PACKAGE_ROOT / rel).resolve() for rel in _ALLOWED}
    found: list[str] = []
    for current, dirs, files in os.walk(root):
        dirs[:] = sorted(name for name in dirs if name not in _SKIP_DIRS and not name.startswith(".tmp_"))
        for name in sorted([*dirs, *files]):
            if _HAN.search(name):
                found.append(f"{(Path(current) / name).relative_to(root).as_posix()}: tên có chữ Hán")
        for name in sorted(files):
            path = Path(current) / name
            if path.suffix.lower() not in _TEXT_SUFFIXES or path.resolve() in allowed:
                continue
            for number, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), start=1):
                if _HAN.search(line):
                    found.append(f"{path.relative_to(root).as_posix()}:{number}: {line.strip()[:80]}")
    return found


def test_repo_contains_no_chinese_outside_legacy_support():
    found = _find_han(_scan_root())
    assert not found, "Còn chữ Hán ngoài phần nhận diện dự án cũ:\n" + "\n".join(found[:50])


def test_scanner_reports_chinese_in_content_and_names(tmp_path):
    (tmp_path / "sạch.md").write_text("Chỉ có tiếng Việt\n", encoding="utf-8")
    (tmp_path / "bẩn.md").write_text("dòng một\nchữ \u6b63 lạc vào\n", encoding="utf-8")
    (tmp_path / "\u5927.md").write_text("tên tệp sai\n", encoding="utf-8")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "bỏ qua.md").write_text("\u6587", encoding="utf-8")

    found = _find_han(tmp_path)

    assert len(found) == 2
    assert any(item.startswith("bẩn.md:2:") for item in found)
    assert any(item.endswith("tên có chữ Hán") for item in found)
