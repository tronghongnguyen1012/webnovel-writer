#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict

try:
    from chapter_paths import OUTLINE_DIRNAME, iter_chapter_files, volume_num_for_chapter
except ImportError:  # pragma: no cover
    from scripts.chapter_paths import OUTLINE_DIRNAME, iter_chapter_files, volume_num_for_chapter


_CHAPTER_RANGE_RE = re.compile(r"^\s*(\d+)\s*-\s*(\d+)\s*$")


def _parse_chapters_range(value: object) -> tuple[int, int] | None:
    if not isinstance(value, str):
        return None
    match = _CHAPTER_RANGE_RE.match(value)
    if not match:
        return None
    try:
        start = int(match.group(1))
        end = int(match.group(2))
    except ValueError:
        return None
    if start <= 0 or end <= 0 or start > end:
        return None
    return start, end


def volume_num_for_chapter_from_state(project_root: Path, chapter_num: int) -> int | None:
    state_path = project_root / ".webnovel" / "state.json"
    if not state_path.exists():
        return None

    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except Exception:
        return None

    if not isinstance(state, dict):
        return None

    progress = state.get("progress")
    if not isinstance(progress, dict):
        return None

    volumes_planned = progress.get("volumes_planned")
    if not isinstance(volumes_planned, list):
        return None

    best: tuple[int, int] | None = None
    for item in volumes_planned:
        if not isinstance(item, dict):
            continue
        volume = item.get("volume")
        if not isinstance(volume, int) or volume <= 0:
            continue
        parsed = _parse_chapters_range(item.get("chapters_range"))
        if not parsed:
            continue
        start, end = parsed
        if start <= chapter_num <= end:
            candidate = (start, volume)
            if best is None or candidate[0] > best[0] or (candidate[0] == best[0] and candidate[1] < best[1]):
                best = candidate

    return best[1] if best else None


def _find_split_outline_file(outline_dir: Path, chapter_num: int) -> Path | None:
    return next(iter_chapter_files(outline_dir, chapter_num), None)


def _find_volume_outline_file(project_root: Path, chapter_num: int) -> Path | None:
    outline_dir = project_root / OUTLINE_DIRNAME
    volume_num = volume_num_for_chapter_from_state(project_root, chapter_num) or volume_num_for_chapter(chapter_num)
    candidates = [
        outline_dir / f"Quyển-{volume_num}-Dàn-ý-chi-tiết.md",
        outline_dir / f"Quyển {volume_num} - Dàn ý chi tiết.md",
        outline_dir / f"Quyển {volume_num} Dàn ý chi tiết.md",
    ]
    return next((path for path in candidates if path.exists()), None)


def _extract_outline_section(content: str, chapter_num: int) -> str | None:
    pattern = rf"###\s*Chương\s*0*{chapter_num}\s*:\s*(.+?)(?=###\s*Chương\s*\d+|##\s|$)"
    match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
    return match.group(0).strip() if match else None


def _parse_chapter_num(value: str) -> int | None:
    """Đọc số chương viết bằng chữ số hoặc bằng chữ tiếng Việt ("12", "mười hai", "hai mươi mốt")."""
    text = " ".join(str(value or "").strip().lower().split())
    if not text:
        return None
    if text.isdigit():
        return int(text)

    words = text.split(" ")
    if len(words) == 1:
        return 10 if words[0] == "mười" else _VIETNAMESE_NUMERALS.get(words[0])
    if words[0] == "mười":
        ones = _VIETNAMESE_NUMERALS.get(words[1]) if len(words) == 2 else None
        return 10 + ones if ones else None
    tens = _VIETNAMESE_NUMERALS.get(words[0])
    if not tens or words[1] != "mươi" or len(words) > 3:
        return None
    ones = _VIETNAMESE_NUMERALS.get(words[2]) if len(words) == 3 else 0
    return None if ones is None else tens * 10 + ones


def _extract_directive_section(content: str, chapter_num: int) -> str | None:
    matches = list(_CHAPTER_HEADING_RE.finditer(content))
    for index, match in enumerate(matches):
        parsed = _parse_chapter_num(match.group(2))
        if parsed != chapter_num:
            continue
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        return content[match.start():end].strip()
    return _extract_outline_section(content, chapter_num)


def load_chapter_outline(project_root: Path, chapter_num: int, max_chars: int | None = 1500) -> str:
    outline_dir = project_root / OUTLINE_DIRNAME

    split_outline = _find_split_outline_file(outline_dir, chapter_num)
    if split_outline is not None:
        return split_outline.read_text(encoding="utf-8")

    volume_outline = _find_volume_outline_file(project_root, chapter_num)
    if volume_outline is None:
        return f"⚠️ Tệp dàn ý không tồn tại: Chương {chapter_num}"

    outline = _extract_outline_section(volume_outline.read_text(encoding="utf-8"), chapter_num)
    if outline is None:
        return f"⚠️ Không tìm thấy dàn ý cho chương {chapter_num}"

    if max_chars and len(outline) > max_chars:
        return outline[:max_chars] + "\n...(đã cắt bớt)"
    return outline

_PLOT_SECTION_FIELD_MAP = {
    "cbn": "cbn",
    "cpns": "cpns",
    "cen": "cen",
    "Nút bắt buộc phải chạm": "mandatory_nodes",
    "Vùng cấm của chương": "prohibitions",
}

_NUMERAL_WORD = r"(?:mười|mươi|một|mốt|hai|ba|bốn|tư|năm|lăm|sáu|bảy|tám|chín)"
_CHAPTER_HEADING_RE = re.compile(
    rf"^(#{{1,6}})\s*Chương\s+(\d+(?!\d)|{_NUMERAL_WORD}(?:[ \t]+{_NUMERAL_WORD}){{0,2}}(?=[ \t]*(?:[:.\-–—]|$))).*$",
    re.MULTILINE | re.IGNORECASE,
)

_VIETNAMESE_NUMERALS = {
    "một": 1,
    "mốt": 1,
    "hai": 2,
    "ba": 3,
    "bốn": 4,
    "tư": 4,
    "năm": 5,
    "lăm": 5,
    "sáu": 6,
    "bảy": 7,
    "tám": 8,
    "chín": 9,
}

_DIRECTIVE_FIELD_MAP = {
    "Mục tiêu": "goal",
    "Mục tiêu chương này": "goal",
    "Mục tiêu chương": "goal",
    "Trở lực": "obstacles",
    "Chướng ngại": "obstacles",
    "Cái giá": "cost",
    "Mốc thời gian": "time_anchor",
    "Thời gian": "time_anchor",
    "Khoảng thời gian trong chương": "chapter_span",
    "Khoảng thời gian của chương": "chapter_span",
    "Trạng thái đếm ngược": "countdown",
    "Đếm ngược": "countdown",
    "cbn": "cbn",
    "cpns": "cpns",
    "cen": "cen",
    "Nút bắt buộc phải chạm": "must_cover_nodes",
    "Vùng cấm của chương": "forbidden_zones",
    "Câu hỏi mở cuối chương": "chapter_end_open_question",
    "Câu hỏi cuối chương": "chapter_end_open_question",
    "Loại móc câu": "hook_type",
    "Độ mạnh móc câu": "hook_strength",
    "Thực thể then chốt": "key_entities",
    "Thực thể liên quan": "key_entities",
    "strand": "strand",
    "Tầng phản diện": "antagonist_tier",
}

# Nhãn trường mà phần mềm nhận trong dàn ý chương, dài trước ngắn sau để khớp trọn nhãn.
OUTLINE_FIELD_LABELS = tuple(sorted({*_PLOT_SECTION_FIELD_MAP, *_DIRECTIVE_FIELD_MAP}, key=len, reverse=True))

_DIRECTIVE_LIST_FIELDS = {"cpns", "must_cover_nodes", "forbidden_zones", "key_entities"}


def _clean_plot_line(line: str) -> str:
    text = str(line or "").strip()
    text = re.sub(r"^[\-\*•]+\s*", "", text)
    text = re.sub(r"^\d+[\.、]\s*", "", text)
    return text.strip()


def _append_plot_value(target: Dict[str, Any], field: str, value: str) -> None:
    value = _clean_plot_line(value)
    if not value:
        return

    if field in {"cpns", "mandatory_nodes", "prohibitions"}:
        target.setdefault(field, [])
        candidates = [value]
        if field in {"mandatory_nodes", "prohibitions"}:
            split_values = [part.strip() for part in re.split(r"[、,，；;|]+", value) if part.strip()]
            if split_values:
                candidates = split_values
        for item in candidates:
            if item not in target[field]:
                target[field].append(item)
        return

    if field not in target:
        target[field] = value


def _split_directive_values(value: str) -> list[str]:
    text = _clean_plot_line(value)
    if not text:
        return []
    return [part.strip() for part in re.split(r"[、,，；;|]+", text) if part.strip()]


def _append_directive_value(target: Dict[str, Any], field: str, value: str) -> None:
    value = _clean_plot_line(value)
    if not value:
        return
    if field in _DIRECTIVE_LIST_FIELDS:
        target.setdefault(field, [])
        for item in _split_directive_values(value) or [value]:
            if item not in target[field]:
                target[field].append(item)
        return
    if field not in target:
        target[field] = value


def parse_chapter_plot_structure(outline_text: str) -> Dict[str, Any]:
    text = str(outline_text or "")
    if not text or text.startswith("⚠️"):
        return {}

    structure: Dict[str, Any] = {}
    current_field = ""

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            current_field = ""
            continue
        if re.match(r"^#{1,6}\s*Chương\s*\d+", stripped, re.IGNORECASE):
            current_field = ""
            continue

        cleaned = _clean_plot_line(stripped)
        matched_field = ""
        matched_value = ""
        for label, field in _PLOT_SECTION_FIELD_MAP.items():
            match = re.match(rf"^{re.escape(label)}\s*[：:]\s*(.*)$", cleaned, re.IGNORECASE)
            if match:
                matched_field = field
                matched_value = match.group(1).strip()
                break

        if matched_field:
            current_field = matched_field
            _append_plot_value(structure, matched_field, matched_value)
            continue

        if current_field:
            _append_plot_value(structure, current_field, cleaned)

    cpns = structure.get("cpns") or []
    mandatory_nodes = structure.get("mandatory_nodes") or []
    prohibitions = structure.get("prohibitions") or []
    if not any([structure.get("cbn"), cpns, structure.get("cen"), mandatory_nodes, prohibitions]):
        return {}

    return {
        "cbn": str(structure.get("cbn") or "").strip(),
        "cpns": cpns,
        "cen": str(structure.get("cen") or "").strip(),
        "mandatory_nodes": mandatory_nodes,
        "prohibitions": prohibitions,
        "source": "chapter_outline",
    }


def load_chapter_plot_structure(project_root: Path, chapter_num: int) -> Dict[str, Any]:
    outline = load_chapter_outline(project_root, chapter_num, max_chars=None)
    return parse_chapter_plot_structure(outline)


def parse_chapter_execution_directive(outline_text: str) -> Dict[str, Any]:
    text = str(outline_text or "")
    if not text or text.startswith("⚠️"):
        return {}

    directive: Dict[str, Any] = {}
    current_field = ""
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            current_field = ""
            continue
        if _CHAPTER_HEADING_RE.match(stripped):
            current_field = ""
            continue

        cleaned = _clean_plot_line(stripped)
        matched_field = ""
        matched_value = ""
        for label, field in _DIRECTIVE_FIELD_MAP.items():
            match = re.match(rf"^{re.escape(label)}\s*[：:]\s*(.*)$", cleaned, re.IGNORECASE)
            if match:
                matched_field = field
                matched_value = match.group(1).strip()
                break

        if matched_field:
            current_field = matched_field
            _append_directive_value(directive, matched_field, matched_value)
            continue
        if current_field:
            _append_directive_value(directive, current_field, cleaned)

    plot_structure = parse_chapter_plot_structure(text)
    for source_key, target_key in (
        ("cbn", "cbn"),
        ("cpns", "cpns"),
        ("cen", "cen"),
        ("mandatory_nodes", "must_cover_nodes"),
        ("prohibitions", "forbidden_zones"),
    ):
        if plot_structure.get(source_key) and not directive.get(target_key):
            directive[target_key] = plot_structure[source_key]

    if directive:
        directive["source"] = "chapter_outline"
    return directive


def load_chapter_execution_directive(project_root: Path, chapter_num: int) -> Dict[str, Any]:
    outline_dir = project_root / OUTLINE_DIRNAME
    split_outline = _find_split_outline_file(outline_dir, chapter_num)
    if split_outline is not None:
        return parse_chapter_execution_directive(split_outline.read_text(encoding="utf-8"))

    volume_outline = _find_volume_outline_file(project_root, chapter_num)
    if volume_outline is None:
        return {}
    section = _extract_directive_section(volume_outline.read_text(encoding="utf-8"), chapter_num)
    if section is None:
        return {}
    return parse_chapter_execution_directive(section)
