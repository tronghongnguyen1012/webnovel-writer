#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Bộ quy đổi nhãn tiếng Trung sang tiếng Việt cho dự án truyện tạo bằng bản gốc.

Đây là nơi DUY NHẤT trong mã nguồn còn chữ Hán: dự án cũ đặt tên thư mục, tên tệp, nhãn dàn ý
và giá trị phân loại bằng tiếng Trung, nên muốn chuyển thì phải nhận ra chúng. Bảng quy đổi nằm
trong `legacy_zh_labels.json`. Phần còn lại của plugin chỉ dùng nhãn tiếng Việt.

Nguyên tắc: chỉ đổi phần khung (tên tệp, tiêu đề, nhãn đầu dòng, tiêu đề bảng, giá trị phân loại).
Nội dung chính văn không bị sửa, trừ dòng tiêu đề chương ở đầu tệp.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

LABELS_FILE = Path(__file__).with_name("legacy_zh_labels.json")

HAN = "\u3400-\u9fff\uf900-\ufaff"
HAN_RE = re.compile(f"[{HAN}]")

CHAPTERS_DIR, OUTLINE_DIR, SETTINGS_DIR, REPORTS_DIR = "正文", "大纲", "设定集", "审查报告"
LEGACY_DIRS = (CHAPTERS_DIR, OUTLINE_DIR, SETTINGS_DIR, REPORTS_DIR)

_NUM = r"\d+"
_RANGE = rf"(?P<a>{_NUM})\s*(?:章|卷)?\s*[-–—~～→至到]\s*第?\s*(?P<b>{_NUM})"
_CHAPTER_RANGE_RE = re.compile(rf"第\s*{_RANGE}\s*章")
_CHAPTER_RE = re.compile(rf"第\s*(?P<a>{_NUM})\s*章")
_CHAPTER_LIST_RE = re.compile(rf"第\s*(?P<a>{_NUM}(?:\s*[、,，]\s*{_NUM})+)\s*章")
_VOLUME_RANGE_RE = re.compile(rf"第\s*{_RANGE}\s*卷")
_VOLUME_RE = re.compile(rf"第\s*(?P<a>{_NUM})\s*卷")
_ZH_NUMBERED = re.compile(r"(?P<head>(?:Chương|Quyển) \d+(?:-\d+)?)\s*[：:]\s*")

_CHAPTER_FILE_RE = re.compile(r"^第\s*(\d+)\s*章(?:[-—_ ：:]*(.*))?$")
_REPORT_FILE_RE = re.compile(r"^第\s*(\d+(?:\s*-\s*\d+)?)\s*章审查报告$")
_VOLUME_FILE_RE = re.compile(r"^第\s*(\d+)\s*卷(?:[-—_ ]*(.*))?$")
_PATH_RE = re.compile(rf"(?<![{HAN}])(?:{'|'.join(LEGACY_DIRS)})(?:[/\\]+[^\n\"'`|<>*]*?\.(?:md|json)|[/\\]?(?=[\s\"'`),;]|$))")

_LABEL_LINE_RE = re.compile(
    r"^(?P<lead>\s*(?:>\s*)?(?:(?:[-*+]|\d+[.、])\s+)?(?:\[[ xX]\]\s*)?)(?P<bold>\*\*)?"
    r"(?P<label>(?:[^：:|（(]|[（(][^）)]*[）)])*?[^：:|\s*])(?P<bold2>\*\*)?\s*[：:](?P<bold3>\*\*)?\s*(?P<rest>.*)$"
)
_PAREN_RE = re.compile(r"^(?P<head>[^（(]+?)\s*[（(](?P<inner>.*)[）)]$")
_TIER_PREFIX_RE = re.compile(r"(^|[;；]\s*)(小反派|中反派|大反派)\s*[:：]\s*")

_PUNCT = (
    ("（", " ("), ("）", ") "), ("：", ": "), ("，", ", "), ("；", "; "), ("、", ", "), ("。", ". "),
    ("！", "! "), ("？", "? "), ("“", "“"), ("”", "”"), ("《", "“"), ("》", "”"), ("【", "["), ("】", "]"),
)


@lru_cache(maxsize=1)
def load_labels() -> dict[str, dict[str, str]]:
    data = json.loads(LABELS_FILE.read_text(encoding="utf-8"))
    return {key: value for key, value in data.items() if isinstance(value, dict)}


def has_han(text: str) -> bool:
    return bool(HAN_RE.search(text or ""))


def han_count(text: str) -> int:
    return len(HAN_RE.findall(text or ""))


def _upper_first(text: str) -> str:
    return text[:1].upper() + text[1:]


@lru_cache(maxsize=1)
def _inline_pattern() -> tuple[re.Pattern[str], dict[str, str]]:
    labels = load_labels()
    merged: dict[str, str] = {}
    for section in ("values", "columns", "cells", "labels", "headings", "files", "sentences"):
        for key, value in labels[section].items():
            if has_han(key):
                merged.setdefault(key, value)
    keys = sorted(merged, key=len, reverse=True)
    pattern = re.compile(rf"(?<![{HAN}])(?:{'|'.join(map(re.escape, keys))})(?![{HAN}])")
    return pattern, merged


def convert_numbers(text: str) -> str:
    """`第3章` -> `Chương 3`, `第1-14章` -> `Chương 1-14`, `第2卷` -> `Quyển 2`."""
    text = _CHAPTER_RANGE_RE.sub(lambda m: f"Chương {int(m['a'])}-{int(m['b'])}", text)
    text = _CHAPTER_LIST_RE.sub(lambda m: "Chương " + ", ".join(re.findall(r"\d+", m["a"])), text)
    text = _CHAPTER_RE.sub(lambda m: f"Chương {int(m['a'])}", text)
    text = _VOLUME_RANGE_RE.sub(lambda m: f"Quyển {int(m['a'])}-{int(m['b'])}", text)
    text = _VOLUME_RE.sub(lambda m: f"Quyển {int(m['a'])}", text)
    return _ZH_NUMBERED.sub(lambda m: f"{m['head']}: ", text)


def convert_name(name: str) -> str:
    """Đổi tên một tệp hoặc thư mục; không nhận ra thì giữ nguyên."""
    labels = load_labels()
    stem, dot, ext = name.rpartition(".")
    if not dot or len(ext) > 8 or " " in ext:
        stem, dot, ext = name, "", ""
    if stem in labels["folders"]:
        return labels["folders"][stem] + dot + ext
    match = _REPORT_FILE_RE.match(stem)
    if match:
        chapters = re.sub(r"\s", "", match[1])
        return f"Chương-{chapters}-báo-cáo-thẩm-định{dot}{ext}"
    match = _CHAPTER_FILE_RE.match(stem)
    if match:
        title = (match[2] or "").strip()
        return f"Chương-{match[1]}" + (f"-{title}" if title else "") + dot + ext
    match = _VOLUME_FILE_RE.match(stem)
    if match:
        rest = (match[2] or "").strip()
        rest = labels["files"].get(rest, rest)
        return f"Quyển-{match[1]}" + (f"-{rest}" if rest else "") + dot + ext
    return labels["files"].get(stem, stem) + dot + ext


def convert_path(path_text: str) -> str:
    """Đổi từng đoạn của đường dẫn, giữ nguyên dấu phân cách."""
    return "".join(
        part if re.fullmatch(r"[/\\]+", part) else convert_name(part) for part in re.split(r"([/\\]+)", path_text)
    )


def _convert_paths_in(text: str) -> str:
    return _PATH_RE.sub(lambda m: convert_path(m.group(0)), text)


def _lookup(text: str, *sections: str) -> str | None:
    labels = load_labels()
    key = text.strip()
    for section in sections:
        if key in labels[section]:
            return labels[section][key]
    return None


def _normalize_punctuation(text: str) -> str:
    """Đổi dấu câu toàn khổ còn sót ở dòng đã hết chữ Hán."""
    if has_han(text) or not re.search("[（）：，；、。！？《》【】]", text):
        return text
    tail = text[len(text.rstrip()):]
    for old, new in _PUNCT:
        text = text.replace(old, new)
    text = re.sub(r"(?<=\S) {2,}", " ", text)
    text = re.sub(r"([(\[]) +", r"\1", text)
    text = re.sub(r" +([,.;:!?)\]])", r"\1", text)
    text = re.sub(r"(?<=\d): (?=\d)", ":", text)
    return text.rstrip() + tail


def convert_value(text: str) -> str:
    """Đổi một giá trị phân loại, đường dẫn hoặc chuỗi ghép trong JSON/SQLite."""
    if not isinstance(text, str) or not has_han(text):
        return text
    direct = _lookup(text, "values", "columns", "sentences", "cells")
    if direct is not None:
        return direct
    out = _convert_paths_in(text)
    out = _TIER_PREFIX_RE.sub(lambda m: f"{m[1]}{load_labels()['values'][m[2]]}:", out)
    if not has_han(out):
        return out
    parts = re.split(r"(\s*[+|/,，、;；]\s*)", out)
    if len(parts) > 1:
        mapped = [part if i % 2 or not has_han(part) else _lookup(part, "values", "columns") for i, part in enumerate(parts)]
        if all(part is not None for part in mapped):
            return "".join(str(part) for part in mapped)
    paren = _PAREN_RE.match(out)
    if paren:
        head = _lookup(paren["head"], "values", "cells")
        if head is not None:
            return _normalize_punctuation(f"{head} ({convert_value(paren['inner'])})")
    pattern, merged = _inline_pattern()
    mapped = pattern.sub(lambda m: merged[m.group(0)], convert_numbers(out))
    if 2 * han_count(mapped) > han_count(out):
        return out  # câu văn tiếng Trung hoàn chỉnh: để nguyên cho người dịch, tránh nửa nọ nửa kia
    return _normalize_punctuation(mapped)


def convert_json(node: Any) -> Any:
    if isinstance(node, dict):
        labels = load_labels()
        out: dict[str, Any] = {}
        for key, value in node.items():
            new_key = labels["columns"].get(key) or labels["values"].get(key) or key
            out[new_key] = convert_json(value)
        return out
    if isinstance(node, list):
        return [convert_json(item) for item in node]
    return convert_value(node) if isinstance(node, str) else node


def _convert_phrase(text: str, *sections: str) -> str:
    """Đổi một cụm theo bảng nhãn, chấp nhận phần ngoặc bổ sung ở cuối."""
    direct = _lookup(text, *sections)
    if direct is not None:
        return direct
    paren = _PAREN_RE.match(text.strip())
    if paren:
        head = _lookup(paren["head"], *sections)
        if head is not None:
            return f"{head} ({convert_value(paren['inner'])})"
    return convert_value(text)


def _convert_heading(text: str) -> str:
    direct = _lookup(text, "headings", "sentences")
    if direct is not None:
        return direct
    report = re.fullmatch(r"第\s*(\d+(?:\s*-\s*\d+)?)\s*章审查报告", text.strip())
    if report:
        return f"Báo cáo thẩm định chương {report[1]}"
    text = convert_numbers(_convert_paths_in(text))
    parts = [_convert_phrase(part, "headings", "labels", "cells") for part in re.split(r"\s+[-–—]\s+", text)]
    joined = " - ".join(parts)
    match = re.match(rf"^((?:Chương|Quyển) \d+)\s*([{HAN}].*)$", joined)
    if match:
        rest = _lookup(match[2], "headings")
        if rest is not None:
            joined = f"{match[1]} - {rest}"
    return joined


def convert_markdown_line(line: str) -> str:
    """Đổi phần khung của một dòng Markdown trong dàn ý, bộ thiết lập, tóm tắt, báo cáo."""
    if not has_han(line):
        return _normalize_punctuation(line)
    heading = re.match(r"^(\s*#{1,6}\s+)(.*?)\s*$", line)
    if heading:
        return _normalize_punctuation(heading[1] + _convert_heading(heading[2]))
    if line.lstrip().startswith("|"):
        cells = re.split(r"(?<!\\)\|", line)
        out = [
            cell if not has_han(cell) else f" {_upper_first(_convert_phrase(cell.strip(), 'cells', 'labels', 'values', 'sentences'))} "
            for cell in cells
        ]
        return _normalize_punctuation("|".join(out))
    bullet = re.match(r"^(\s*(?:>\s*)?(?:(?:[-*+]|\d+[.、])\s+)?)(.*?)\s*$", line)
    if bullet:
        whole = _lookup(bullet[2], "sentences")
        if whole is not None:
            return bullet[1] + whole
    match = _LABEL_LINE_RE.match(line)
    if match and has_han(match["label"]):
        label = _convert_phrase(match["label"], "labels", "headings", "cells")
        if label != match["label"]:
            closing = "**" if match["bold2"] or match["bold3"] else ""
            rest = match["rest"]
            converted = _convert_phrase(rest, "values", "sentences") if has_han(rest) else rest
            out = f"{match['lead']}{match['bold'] or ''}{_upper_first(label)}{closing}: {converted}".rstrip()
            return _normalize_punctuation(out)
    scalar = re.match(r'^(\s*[\w]+:\s*"?)([^"]+)("?\s*)$', line)
    if scalar and has_han(scalar[2]):
        value = _lookup(scalar[2], "values")
        if value is not None:
            return f"{scalar[1]}{value}{scalar[3]}"
    return convert_value(line)


def convert_markdown(text: str) -> str:
    newline = "\r\n" if "\r\n" in text else "\n"
    return newline.join(convert_markdown_line(line) for line in text.split(newline))


def convert_chapter_heading(text: str) -> str:
    """Chính văn: chỉ đổi dòng tiêu đề `# 第N章 ...` đầu tiên, không đụng nội dung."""
    match = re.search(r"^(#{1,6}[ \t]*)第[ \t]*(\d+)[ \t]*章[：: \t]*(.*?)[ \t\r]*$", text, re.MULTILINE)
    if not match or HAN_RE.search(text[: match.start()]):
        return text
    title = match[3].strip()
    heading = f"{match[1]}Chương {int(match[2])}" + (f": {title}" if title else "")
    return text[: match.start()] + heading + text[match.end():]


def find_legacy_markers(project_root: str | Path) -> list[str]:
    """Liệt kê thư mục tiếng Trung còn trong dự án; danh sách rỗng là đã dùng cấu trúc mới."""
    root = Path(project_root)
    return [name for name in LEGACY_DIRS if (root / name).is_dir()]


def legacy_project_message(project_root: str | Path, markers: list[str]) -> str:
    return (
        "Dự án truyện này được tạo bằng bản tiếng Trung (còn: "
        + ", ".join(markers)
        + "). Bản tiếng Việt không đọc được cấu trúc cũ. Hãy xem trước thay đổi bằng "
        + f'`webnovel.py --project-root "{project_root}" localize-project`, rồi thêm `--apply` để chuyển '
        + "(lệnh tự sao lưu trước khi sửa)."
    )
