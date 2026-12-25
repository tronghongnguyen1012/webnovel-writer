#!/usr/bin/env python3
"""
Tiện ích đường dẫn tệp chương.

Dự án chấp nhận hai cách đặt tên tệp chương:
1) Bố cục phẳng:      Chính-văn/Chương-0007.md hoặc Chính-văn/Chương-0007-Tên chương.md
2) Bố cục theo quyển: Chính-văn/Quyển-1/Chương-007-Tên chương.md

Luôn tìm tệp chương qua các hàm ở đây thay vì tự ghép tên. Mẫu glob `Chương-1*` khớp nhầm cả
Chương-10, nên việc so số chương phải đi qua `chapter_num_from_name` / `iter_chapter_files`.
"""

from __future__ import annotations

import re
import unicodedata
from pathlib import Path
from typing import Iterator, Optional


CHAPTERS_DIRNAME = "Chính-văn"
OUTLINE_DIRNAME = "Dàn-ý"
SETTINGS_DIRNAME = "Thiết-lập"
REPORTS_DIRNAME = "Báo-cáo-thẩm-định"

_CHAPTER_NUM_RE = re.compile(r"Chương[-_ ]*(?P<num>\d+)", re.IGNORECASE)
_CHAPTER_FILENAME_RE = re.compile(r"^Chương[-_ ]*0*(?P<num>\d+)(?=[-—_ .]|$)", re.IGNORECASE)
_OUTLINE_HEADING_RE = re.compile(
    r"^#{1,6}\s*Chương\s*(?P<num>\d+)\s*:\s*(?P<title>.+?)\s*$", re.MULTILINE | re.IGNORECASE
)
_SPLIT_OUTLINE_FILENAME_RE = re.compile(r"^Chương[-_ ]*0*(?P<num>\d+)[-—_ ]+(?P<title>.+?)\.md$", re.IGNORECASE)


def chapter_num_from_name(name: str) -> Optional[int]:
    """Số chương ở đầu tên tệp (`Chương-0012-Tên.md` -> 12); trả None nếu tên không theo quy ước."""
    match = _CHAPTER_FILENAME_RE.match(unicodedata.normalize("NFC", str(name or "")))
    return int(match.group("num")) if match else None


def iter_chapter_files(directory: Path, chapter_num: int, *, recursive: bool = False) -> Iterator[Path]:
    """Duyệt các tệp Markdown có tên bắt đầu bằng đúng số chương (không lẫn Chương-1 với Chương-10)."""
    if not directory.is_dir():
        return
    entries = directory.rglob("*.md") if recursive else directory.glob("*.md")
    for path in sorted(entries):
        if path.is_file() and chapter_num_from_name(path.name) == chapter_num:
            yield path


def volume_num_for_chapter(chapter_num: int, *, chapters_per_volume: int = 50) -> int:
    if chapter_num <= 0:
        raise ValueError("chapter_num must be >= 1")
    return (chapter_num - 1) // chapters_per_volume + 1


def extract_chapter_num_from_filename(filename: str) -> Optional[int]:
    m = _CHAPTER_NUM_RE.search(unicodedata.normalize("NFC", str(filename or "")))
    if not m:
        return None
    try:
        return int(m.group("num"))
    except ValueError:
        return None


def _safe_title_for_filename(title: str) -> str:
    cleaned = title.strip()
    if not cleaned:
        return ""

    try:
        from security_utils import sanitize_filename
    except ImportError:  # pragma: no cover
        from scripts.security_utils import sanitize_filename

    safe_title = sanitize_filename(cleaned, max_length=60)
    return "" if safe_title == "unnamed_entity" else safe_title.replace("_", " ").strip()


def _extract_title_from_outline_text(outline_text: str, chapter_num: int) -> str:
    for match in _OUTLINE_HEADING_RE.finditer(outline_text):
        if int(match.group("num")) != chapter_num:
            continue
        return _safe_title_for_filename(match.group("title"))
    return ""


def _extract_title_from_split_outline_filename(outline_dir: Path, chapter_num: int) -> str:
    for path in iter_chapter_files(outline_dir, chapter_num):
        match = _SPLIT_OUTLINE_FILENAME_RE.match(unicodedata.normalize("NFC", path.name))
        if not match:
            continue
        title = _safe_title_for_filename(match.group("title"))
        if title:
            return title
    return ""


def extract_chapter_title(project_root: Path, chapter_num: int) -> str:
    """Lấy tên chương từ dàn ý chi tiết để đặt tên tệp chương dễ nhận biết."""
    try:
        from chapter_outline_loader import load_chapter_outline
    except ImportError:  # pragma: no cover
        from scripts.chapter_outline_loader import load_chapter_outline

    outline_text = load_chapter_outline(project_root, chapter_num, max_chars=None)
    if not outline_text.startswith("⚠️"):
        title = _extract_title_from_outline_text(outline_text, chapter_num)
        if title:
            return title

    outline_dir = project_root / OUTLINE_DIRNAME
    if outline_dir.exists():
        return _extract_title_from_split_outline_filename(outline_dir, chapter_num)
    return ""


def _build_chapter_filename(project_root: Path, chapter_num: int, *, use_volume_layout: bool) -> str:
    padded = f"{chapter_num:03d}" if use_volume_layout else f"{chapter_num:04d}"
    title = extract_chapter_title(project_root, chapter_num)
    if title:
        return f"Chương-{padded}-{title}.md"
    return f"Chương-{padded}.md"


def find_chapter_file(project_root: Path, chapter_num: int) -> Optional[Path]:
    """
    Tìm tệp chương đã có của chapter_num trong project_root/Chính-văn.
    Trả về tệp khớp đầu tiên (thứ tự sắp xếp ổn định) hoặc None nếu không có.
    """
    chapters_dir = project_root / CHAPTERS_DIRNAME
    if not chapters_dir.exists():
        return None

    flat = chapters_dir / f"Chương-{chapter_num:04d}.md"
    if flat.exists():
        return flat

    vol_dir = chapters_dir / f"Quyển-{volume_num_for_chapter(chapter_num)}"
    in_volume = next(iter_chapter_files(vol_dir, chapter_num), None)
    if in_volume is not None:
        return in_volume

    # Dự phòng: tìm ở mọi nơi trong Chính-văn/ (hỗ trợ bố cục tự đặt)
    return next(iter_chapter_files(chapters_dir, chapter_num, recursive=True), None)


def default_chapter_draft_path(project_root: Path, chapter_num: int, *, use_volume_layout: bool = False) -> Path:
    """
    Đường dẫn nên dùng khi tạo tệp chương mới.

    Args:
        project_root: thư mục gốc của dự án
        chapter_num: số chương
        use_volume_layout: True dùng bố cục theo quyển (Chính-văn/Quyển-N/Chương-NNN-Tên chương.md),
            False dùng bố cục phẳng (Chính-văn/Chương-NNNN-Tên chương.md)

    Mặc định là bố cục phẳng. Nếu dàn ý chi tiết đã có tên chương thì nối vào tên tệp cho dễ tìm.
    """
    if use_volume_layout:
        vol_dir = project_root / CHAPTERS_DIRNAME / f"Quyển-{volume_num_for_chapter(chapter_num)}"
        return vol_dir / _build_chapter_filename(project_root, chapter_num, use_volume_layout=True)
    else:
        return project_root / CHAPTERS_DIRNAME / _build_chapter_filename(project_root, chapter_num, use_volume_layout=False)

