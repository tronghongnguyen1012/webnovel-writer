#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ kiểm tra dữ liệu CSV.

Kiểm tra chất lượng dữ liệu của mọi bảng trong references/csv/ theo CSV_CONFIG và danh mục thể loại chuẩn.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional


sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference_search import CSV_CONFIG, GENRE_CANONICAL, split_multi_value
from genre_taxonomy import GENRE_ALL, default_taxonomy_path, load_genre_taxonomy


_FULLWIDTH_COMMA_RE = re.compile(r"\uff0c")
_MULTI_VALUE_COLUMNS = ("Skill áp dụng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng")
_ROUTE_TABLE = "Suy-luận-thể-loại-và-tông-truyện"
_REASONING_TABLE = "Quy-tắc-phán-quyết"
_MIN_ROUTE_ROWS = 16
_MIN_REASONING_ROWS = 14
_VALID_SKILLS = {"init", "plan", "write", "review", "query", "learn", "dashboard", "story-system"}
_VALID_LEVELS = {"nhắc nhở", "bù khuyết điểm", "bổ sung tri thức"}


def _split_multi_value(cell: str) -> List[str]:
    return split_multi_value(cell)


def _default_csv_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "references" / "csv"


def _read_csv(path: Path) -> tuple[List[str], List[Dict[str, Any]]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        headers = list(reader.fieldnames or [])
    return headers, rows


def _validate_genre_taxonomy(errors: List[str], warnings: List[str]) -> None:
    taxonomy_path = default_taxonomy_path()
    if not taxonomy_path.exists():
        errors.append(f"[genre-index] Tệp không tồn tại: {taxonomy_path}")
        return
    try:
        taxonomy = load_genre_taxonomy(str(taxonomy_path))
    except Exception as exc:
        errors.append(f"[genre-index] Tải thất bại: {exc}")
        return

    templates_dir = Path(__file__).resolve().parent.parent / "templates" / "genres"
    template_files = {path.name for path in templates_dir.glob("*.md")}
    referenced_files = {entry.template_file for entry in taxonomy.entries if entry.template_file}

    missing_templates = sorted(referenced_files - template_files)
    if missing_templates:
        errors.append(f"[genre-index] template_file không tồn tại: {', '.join(missing_templates)}")

    unreferenced_templates = sorted(template_files - referenced_files)
    if unreferenced_templates:
        errors.append(f"[genre-index] Mẫu chưa được bao phủ trong index: {', '.join(unreferenced_templates)}")

    for entry in taxonomy.entries:
        if entry.template_file and not entry.template_file.endswith(".md"):
            errors.append(f"[genre-index] {entry.label} template_file phải kết thúc bằng .md: {entry.template_file}")
        if entry.canonical_genre != GENRE_ALL and entry.canonical_genre not in GENRE_CANONICAL:
            errors.append(f"[genre-index] {entry.label} canonical_genre không hợp lệ: {entry.canonical_genre}")

    if len(template_files) != 37:
        warnings.append(f"[genre-index] Số lượng mẫu hiện tại là {len(template_files)}, kỳ vọng 37")


def validate(csv_dir: Path) -> Dict[str, List[str]]:
    errors: List[str] = []
    warnings: List[str] = []
    all_ids: Dict[str, str] = {}
    valid_genres = GENRE_CANONICAL | {GENRE_ALL}

    _validate_genre_taxonomy(errors, warnings)

    for table_name, config in CSV_CONFIG.items():
        csv_path = csv_dir / config["file"]
        if not csv_path.exists():
            errors.append(f"[{table_name}] Tệp không tồn tại: {config['file']}")
            continue

        headers, rows = _read_csv(csv_path)
        header_set = set(headers)
        prefix = str(config.get("prefix", "")).strip()
        required_cols = list(config.get("required_cols", []))

        declared_cols = set(config.get("search_cols", {}).keys())
        declared_cols.update(config.get("output_cols", []))
        declared_cols.update(required_cols)
        poison_col = str(config.get("poison_col", "")).strip()
        if poison_col:
            declared_cols.add(poison_col)

        missing_headers = declared_cols - header_set
        if missing_headers:
            joined = ", ".join(sorted(missing_headers))
            errors.append(f"[{table_name}] CSV thiếu tiêu đề cột: {joined}")

        for line_no, row in enumerate(rows, start=2):
            row_id = (row.get("Mã số") or "").strip()

            if None in row:
                extras = row.get(None) or []
                errors.append(
                    f"[{table_name}] Dòng {line_no} ({row_id or 'không có mã số'}) có số trường vượt quá tiêu đề cột: {extras}"
                )

            if row_id:
                if row_id in all_ids:
                    errors.append(
                        f"[{table_name}] Dòng {line_no} mã số {row_id} bị trùng (xuất hiện lần đầu ở {all_ids[row_id]})"
                    )
                else:
                    all_ids[row_id] = table_name

            if prefix and row_id and not row_id.startswith(f"{prefix}-"):
                errors.append(f"[{table_name}] Dòng {line_no} mã số {row_id} phải bắt đầu bằng {prefix}-")

            for col in required_cols:
                value = (row.get(col) or "").strip()
                if not value:
                    errors.append(f"[{table_name}] Dòng {line_no} ({row_id}) cột bắt buộc {col} bị trống")

            for col in _MULTI_VALUE_COLUMNS:
                value = row.get(col) or ""
                if _FULLWIDTH_COMMA_RE.search(value):
                    errors.append(
                        f"[{table_name}] Dòng {line_no} ({row_id}) {col} chứa dấu phẩy toàn góc (U+FF0C), phải dùng |"
                    )

            skill_cell = (row.get("Skill áp dụng") or "").strip()
            if "Skill áp dụng" in header_set:
                skill_tokens = _split_multi_value(skill_cell)
                if not skill_tokens:
                    errors.append(f"[{table_name}] Dòng {line_no} ({row_id}) Skill áp dụng bị trống")
                for skill in skill_tokens:
                    if skill not in _VALID_SKILLS:
                        errors.append(f"[{table_name}] Dòng {line_no} ({row_id}) giá trị Skill áp dụng '{skill}' không hợp lệ")

            if "Tầng" in header_set:
                level = (row.get("Tầng") or "").strip()
                allowed_levels = set(_VALID_LEVELS)
                if table_name == _REASONING_TABLE:
                    allowed_levels.add("tầng suy luận")
                if not level:
                    errors.append(f"[{table_name}] Dòng {line_no} ({row_id}) Tầng bị trống")
                elif level not in allowed_levels:
                    errors.append(f"[{table_name}] Dòng {line_no} ({row_id}) giá trị Tầng '{level}' không hợp lệ")

            genre_cell = (row.get("Thể loại áp dụng") or "").strip()
            if genre_cell:
                for genre in _split_multi_value(genre_cell):
                    if genre not in valid_genres:
                        warnings.append(
                            f"[{table_name}] Dòng {line_no} ({row_id}) giá trị Thể loại áp dụng '{genre}' không nằm trong enum canonical"
                        )

    route_path = csv_dir / f"{_ROUTE_TABLE}.csv"
    route_canonicals: set[str] = set()
    route_rows: List[Dict[str, str]] = []
    if route_path.exists():
        _, route_rows = _read_csv(route_path)
        if len(route_rows) < _MIN_ROUTE_ROWS:
            warnings.append(
                f"[{_ROUTE_TABLE}] Số dòng định tuyến {len(route_rows)} thấp hơn ngưỡng nghiệm thu Phase 2 ({_MIN_ROUTE_ROWS})"
            )
        for line_no, row in enumerate(route_rows, start=2):
            row_id = (row.get("Mã số") or "").strip()
            canonical = (row.get("canonical_genre") or "").strip()
            if not canonical:
                warnings.append(f"[{_ROUTE_TABLE}] Dòng {line_no} ({row_id}) canonical_genre bị trống")
                continue
            if canonical == GENRE_ALL:
                continue
            if canonical not in GENRE_CANONICAL:
                warnings.append(
                    f"[{_ROUTE_TABLE}] Dòng {line_no} ({row_id}) canonical_genre '{canonical}' không nằm trong enum canonical"
                )
                continue
            route_canonicals.add(canonical)

    reasoning_path = csv_dir / f"{_REASONING_TABLE}.csv"
    reasoning_rows: List[Dict[str, str]] = []
    reasoning_genres: set[str] = set()
    if reasoning_path.exists():
        _, reasoning_rows = _read_csv(reasoning_path)
        if len(reasoning_rows) < _MIN_REASONING_ROWS:
            warnings.append(
                f"[{_REASONING_TABLE}] Số dòng phán quyết {len(reasoning_rows)} thấp hơn ngưỡng nghiệm thu Phase 2 ({_MIN_REASONING_ROWS})"
            )
        for line_no, row in enumerate(reasoning_rows, start=2):
            row_id = (row.get("Mã số") or "").strip()
            genre = (row.get("Thể loại") or "").strip()
            if not genre:
                continue
            if genre not in GENRE_CANONICAL:
                warnings.append(f"[{_REASONING_TABLE}] Dòng {line_no} ({row_id}) Thể loại '{genre}' không nằm trong enum canonical")
                continue
            reasoning_genres.add(genre)

        for canonical_genre in sorted(GENRE_CANONICAL):
            if canonical_genre not in reasoning_genres:
                warnings.append(f"[{_REASONING_TABLE}] canonical genre '{canonical_genre}' không có dòng phán quyết tương ứng")

    for canonical_genre in sorted(route_canonicals):
        if canonical_genre not in reasoning_genres:
            warnings.append(f"[{_ROUTE_TABLE}] canonical genre '{canonical_genre}' không có dòng phán quyết tương ứng")
    for canonical_genre in sorted(reasoning_genres):
        if route_rows and canonical_genre not in route_canonicals:
            warnings.append(f"[{_REASONING_TABLE}] canonical genre '{canonical_genre}' không có dòng định tuyến tương ứng")

    return {"errors": errors, "warnings": warnings}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Kiểm tra các tệp CSV tham chiếu")
    parser.add_argument("--csv-dir", default=None, help="Ghi đè thư mục CSV")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    csv_dir = Path(args.csv_dir) if args.csv_dir else _default_csv_dir()
    result = validate(csv_dir)

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for error in result["errors"]:
            print(f"ERROR: {error}")
        for warning in result["warnings"]:
            print(f"WARN:  {warning}")
        print(f"\n--- {len(result['errors'])} error(s), {len(result['warnings'])} warning(s) ---")

    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
