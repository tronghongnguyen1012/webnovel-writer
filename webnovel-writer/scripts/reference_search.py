#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ tra cứu CSV tham khảo.

Tìm kiếm từ khóa BM25 trong các tệp CSV ở thư mục references/csv/,
hỗ trợ lọc theo skill và thể loại, trả về kết quả dạng JSON.

Cách dùng:
    python reference_search.py --skill write --query "đặt tên nhân vật" --genre "Huyền huyễn"
    python reference_search.py --skill write --table Quy-tắc-đặt-tên --query "miêu tả chiến đấu" --max-results 3
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, Dict, List, Optional

from genre_taxonomy import GENRE_ALL, GENRE_CANONICAL, resolve_canonical_genre


# ---------------------------------------------------------------------------
# CSV loading
# ---------------------------------------------------------------------------

def _load_csv(path: Path) -> List[Dict[str, str]]:
    """Load a single CSV file (UTF-8 with BOM)."""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def load_tables(csv_dir: Path, table: Optional[str] = None) -> Dict[str, List[Dict[str, str]]]:
    """
    Load CSV tables from *csv_dir*.

    If *table* is given, load only that file (``<table>.csv``).
    Otherwise load every ``.csv`` file in the directory.

    Returns ``{table_name: [row_dict, ...]}``.
    """
    tables: Dict[str, List[Dict[str, str]]] = {}
    if table:
        target = csv_dir / f"{table}.csv"
        if target.is_file():
            tables[table] = _load_csv(target)
    else:
        for p in sorted(csv_dir.glob("*.csv")):
            tables[p.stem] = _load_csv(p)
    return tables


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------

_MULTI_VALUE_SPLIT_RE = re.compile(r"[|,;]+")
_INTERNAL_TABLE_ROLES = {"route", "reasoning"}


def split_multi_value(cell: Any) -> List[str]:
    """Split list-like cells while remaining compatible with legacy comma data."""
    if not cell:
        return []
    return [part.strip() for part in _MULTI_VALUE_SPLIT_RE.split(str(cell)) if part.strip()]


def _split_multi_value(cell: Any) -> List[str]:
    return split_multi_value(cell)


def _skill_matches(row: Dict[str, str], skill: str) -> bool:
    """Trả về True nếu *skill* có trong cột ``Skill áp dụng`` (ngăn cách bằng dấu gạch đứng)."""
    return skill in _split_multi_value(row.get("Skill áp dụng", ""))


def _genre_matches(row: Dict[str, str], genre: Optional[str]) -> bool:
    """Trả về True nếu *genre* là None, hoặc khớp ``Thể loại áp dụng`` (``Tất cả`` thì luôn khớp).

    Both the input *genre* and the cell values are resolved to canonical form
    before comparison, so platform tags and legacy values work transparently.
    """
    if genre is None:
        return True
    cell = row.get("Thể loại áp dụng", "")
    if cell.strip() == GENRE_ALL:
        return True
    requested_genres = [
        resolved
        for raw in _split_multi_value(genre)
        for resolved in [resolve_genre(raw)]
        if resolved
    ]
    cell_genres = [resolve_genre(v) for v in _split_multi_value(cell)]
    return any(resolved in cell_genres for resolved in requested_genres)


def _table_visible_for_search(table_name: str, skill: str, explicit_table: bool) -> bool:
    """Keep story-system internals out of normal cross-table skill searches."""
    if explicit_table or skill == "story-system":
        return True
    cfg = CSV_CONFIG.get(table_name) or {}
    return cfg.get("role") not in _INTERNAL_TABLE_ROLES


# ---------------------------------------------------------------------------
# Genre canonical resolution
# ---------------------------------------------------------------------------


def resolve_genre(genre: Optional[str]) -> Optional[str]:
    """Resolve a user-facing genre string to its canonical form.

    Accepts canonical genres, platform tags, and legacy values.
    Returns the canonical genre string, or the original input if unresolvable.
    """
    if genre is None:
        return None
    return resolve_canonical_genre(genre)


# ---------------------------------------------------------------------------
# CSV_CONFIG – per-table metadata registry
# ---------------------------------------------------------------------------

CSV_CONFIG: Dict[str, Dict[str, Any]] = {
    "Quy-tắc-đặt-tên": {
        "file": "Quy-tắc-đặt-tên.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Đối tượng đặt tên", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "contract_inject": "MASTER_SETTING.base_context",
        "prefix": "NR",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Cách-viết-cảnh": {
        "file": "Cách-viết-cảnh.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên mô thức", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "contract_inject": "CHAPTER_BRIEF.dynamic_context",
        "prefix": "SP",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Kỹ-thuật-viết": {
        "file": "Kỹ-thuật-viết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên kỹ thuật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "contract_inject": "CHAPTER_BRIEF.dynamic_context",
        "prefix": "WT",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Môtíp-tình-tiết": {
        "file": "Môtíp-tình-tiết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên tình tiết", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
        "contract_inject": "CHAPTER_BRIEF.dynamic_context",
        "prefix": "TR",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Điểm-sảng-và-nhịp-truyện": {
        "file": "Điểm-sảng-và-nhịp-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhịp", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
        "contract_inject": "CHAPTER_BRIEF.dynamic_context",
        "prefix": "PA",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Nhân-vật-và-quan-hệ": {
        "file": "Nhân-vật-và-quan-hệ.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhân vật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "contract_inject": "MASTER_SETTING.base_context",
        "prefix": "CH",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Bàn-tay-vàng-và-thiết-lập": {
        "file": "Bàn-tay-vàng-và-thiết-lập.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại thiết lập", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "contract_inject": "MASTER_SETTING.base_context",
        "prefix": "SY",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Suy-luận-thể-loại-và-tông-truyện": {
        "file": "Suy-luận-thể-loại-và-tông-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tên gọi khác": 3},
        "output_cols": ["Mã số", "Thể loại/Dòng truyện", "canonical_genre", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
        "poison_col": "Độc điểm",
        "role": "route",
        "contract_inject": "MASTER_SETTING.route",
        "prefix": "GR",
        "required_cols": ["Mã số", "Skill áp dụng", "Thể loại/Dòng truyện", "canonical_genre", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
    },
    "Quy-tắc-phán-quyết": {
        "file": "Quy-tắc-phán-quyết.csv",
        "search_cols": {"Thể loại": 4},
        "output_cols": ["Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định",
                        "Trọng số độc điểm", "Phân xử xung đột", "Tầng chèn contract", "Anti-pattern"],
        "poison_col": "",
        "role": "reasoning",
        "contract_inject": "CHAPTER_BRIEF.writing_guidance",
        "prefix": "RS",
        "required_cols": ["Mã số", "Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định", "Phân xử xung đột"],
    },
}

# ---------------------------------------------------------------------------
# BM25-lite scoring
# ---------------------------------------------------------------------------

_PHRASE_SPLIT_RE = re.compile(r"[|,/;:()\[\]<>\"“”!?.…\n]+")
_WORD_RE = re.compile(r"[^\W_]+")
_DEFAULT_SEARCH_WEIGHTS = {
    "Ý định và từ đồng nghĩa": 4,
    "Từ khóa": 3,
    "Tóm tắt cốt lõi": 2,
    "Triển khai chi tiết": 1,
}


def _tokenize(text: str) -> List[str]:
    """Tách văn bản thành từ đơn và cặp từ liền nhau.

    Phần lớn từ tiếng Việt gồm hai âm tiết ("đặt tên", "chiến đấu"), nên cặp từ giúp xếp đúng dòng
    cần tìm lên trước thay vì khớp rời rạc từng âm tiết. Cặp từ không vượt qua dấu câu.
    """
    if not text:
        return []
    normalized = unicodedata.normalize("NFC", text).lower()
    tokens: List[str] = []
    for phrase in _PHRASE_SPLIT_RE.split(normalized):
        # Bỏ ký tự ASCII đơn lẻ (don't -> t) để không khớp nhầm.
        words = [word for word in _WORD_RE.findall(phrase) if len(word) > 1 or not word.isascii()]
        tokens.extend(words)
        tokens.extend(f"{left} {right}" for left, right in zip(words, words[1:]))
    return tokens


def extract_search_terms(text: str) -> List[str]:
    """Lấy các cụm từ đáng để so khớp: cặp từ liền nhau, hoặc từ đơn khi cụm chỉ có một từ."""
    terms: List[str] = []
    for phrase in _PHRASE_SPLIT_RE.split(unicodedata.normalize("NFC", str(text or "")).lower()):
        words = [word for word in _WORD_RE.findall(phrase) if len(word) > 1 or not word.isascii()]
        candidates = [f"{left} {right}" for left, right in zip(words, words[1:])] or words
        terms.extend(term for term in candidates if term not in terms)
    return terms


def _build_doc_terms(row: Dict[str, str], search_weights: Optional[Dict[str, int]] = None) -> List[str]:
    """Build weighted BM25 terms from the configured search fields."""
    weights = search_weights or _DEFAULT_SEARCH_WEIGHTS
    terms: List[str] = []
    for field, weight in weights.items():
        field_terms = _tokenize(row.get(field, ""))
        if not field_terms:
            continue
        terms.extend(field_terms * weight)
    return terms


def _bm25_score(query_terms: List[str], doc_terms: List[str],
                avg_dl: float, k1: float = 1.5, b: float = 0.75,
                idf_map: Optional[Dict[str, float]] = None) -> float:
    """
    Simplified BM25 score for a single document.

    *idf_map* maps each query term to its IDF value.
    """
    if not doc_terms:
        return 0.0
    dl = len(doc_terms)
    score = 0.0
    tf_map: Dict[str, int] = {}
    for t in doc_terms:
        tf_map[t] = tf_map.get(t, 0) + 1
    for qt in query_terms:
        tf = tf_map.get(qt, 0)
        if tf == 0:
            continue
        idf = idf_map.get(qt, 1.0) if idf_map else 1.0
        numerator = tf * (k1 + 1)
        denominator = tf + k1 * (1 - b + b * dl / max(avg_dl, 1))
        score += idf * numerator / denominator
    return score


def _compute_idf(query_terms: List[str], all_docs: List[List[str]]) -> Dict[str, float]:
    """Compute IDF for each query term across all documents."""
    n = len(all_docs)
    if n == 0:
        return {}
    doc_sets = [set(doc) for doc in all_docs]
    idf: Dict[str, float] = {}
    for qt in query_terms:
        df = sum(1 for doc in doc_sets if qt in doc)
        # BM25 IDF: log((N - df + 0.5) / (df + 0.5) + 1)
        idf[qt] = math.log((n - df + 0.5) / (df + 0.5) + 1)
    return idf


# ---------------------------------------------------------------------------
# Content summary builder
# ---------------------------------------------------------------------------

# Hardcoded fallback columns when no CSV_CONFIG entry exists.
_FALLBACK_CONTENT_COLUMNS = [
    "Tên kỹ thuật", "Tên tình tiết", "Loại nhân vật", "Loại nhịp", "Loại thiết lập",
    "Quy tắc", "Giải thích", "Tên mô thức",
    "Sai lầm thường gặp", "Dọn đường", "Điểm sảng cốt lõi", "Thiết kế bước ngoặt",
    "Động cơ cốt lõi", "Logic hành vi", "Mô thức tương tác", "Cách viết cần tránh",
    "Cách khơi gợi cảm xúc", "Lỗi vỡ nhịp thường gặp",
    "Ranh giới kiểm soát chỉ số", "Cách tương tác với cốt truyện",
    "Ví dụ đúng", "Đoạn ví dụ",
    "Ví dụ sai", "Cách viết sai",
    "Đối tượng đặt tên", "Loại cảnh", "Loại kỹ thuật", "Cảnh áp dụng",
]

_SUMMARY_SKIP_COLS = {"Mã số", "Chỉ dẫn cho LLM", "Triển khai chi tiết", "Tóm tắt cốt lõi"}


def _build_summary(row: Dict[str, str], table_name: Optional[str] = None) -> str:
    """Merge key content columns into a single summary string."""
    core_summary = row.get("Tóm tắt cốt lõi", "").strip()
    if core_summary:
        return core_summary

    # Derive fallback columns from CSV_CONFIG if available
    tbl_cfg = CSV_CONFIG.get(table_name) if table_name else None
    if tbl_cfg:
        cols = [c for c in tbl_cfg["output_cols"] if c not in _SUMMARY_SKIP_COLS]
    else:
        cols = _FALLBACK_CONTENT_COLUMNS

    parts: List[str] = []
    for col in cols:
        val = row.get(col, "").strip()
        if val:
            parts.append(val)
    if parts:
        return "; ".join(parts)
    return row.get("Triển khai chi tiết", "").strip()


# ---------------------------------------------------------------------------
# Search entry point
# ---------------------------------------------------------------------------

def search(
    csv_dir: Path,
    skill: str,
    query: str,
    table: Optional[str] = None,
    genre: Optional[str] = None,
    max_results: int = 5,
) -> Dict[str, Any]:
    """
    Run a BM25 keyword search across CSV reference tables.

    Returns a result dict suitable for JSON serialisation.
    """
    if not csv_dir.is_dir():
        return {
            "status": "error",
            "error": {
                "code": "CSV_DIR_NOT_FOUND",
                "message": f"CSV directory not found: {csv_dir}",
            },
        }

    tables = load_tables(csv_dir, table=table)
    if not tables:
        return {
            "status": "success",
            "message": "search_results",
            "data": {
                "query": query,
                "skill": skill,
                "genre": genre,
                "total": 0,
                "results": [],
            },
        }

    # 1) Collect filtered rows with table name annotation
    candidates: List[tuple] = []  # (table_name, row)
    for tbl_name, rows in tables.items():
        if not _table_visible_for_search(tbl_name, skill, explicit_table=table is not None):
            continue
        for row in rows:
            if _skill_matches(row, skill) and _genre_matches(row, genre):
                candidates.append((tbl_name, row))

    if not candidates:
        return {
            "status": "success",
            "message": "search_results",
            "data": {
                "query": query,
                "skill": skill,
                "genre": genre,
                "total": 0,
                "results": [],
            },
        }

    # 2) Tokenize
    query_terms = _tokenize(query)
    doc_terms_list = []
    for tbl_name, row in candidates:
        tbl_cfg = CSV_CONFIG.get(tbl_name)
        weights = dict(tbl_cfg["search_cols"]) if tbl_cfg else None
        doc_terms_list.append(_build_doc_terms(row, weights))
    avg_dl = sum(len(d) for d in doc_terms_list) / len(doc_terms_list) if doc_terms_list else 1.0
    idf_map = _compute_idf(query_terms, doc_terms_list)

    # 3) Score
    scored: List[tuple] = []
    for idx, (tbl_name, row) in enumerate(candidates):
        score = _bm25_score(query_terms, doc_terms_list[idx], avg_dl, idf_map=idf_map)
        if score > 0:
            scored.append((score, tbl_name, row))

    scored.sort(key=lambda x: x[0], reverse=True)
    top = scored[:max_results]

    # 4) Format results
    results: List[Dict[str, Any]] = []
    for _score, tbl_name, row in top:
        results.append({
            "Mã số": row.get("Mã số", ""),
            "Bảng": tbl_name,
            "Phân loại": row.get("Phân loại", ""),
            "Tầng": row.get("Tầng", ""),
            "Thể loại áp dụng": row.get("Thể loại áp dụng", ""),
            "Tóm tắt nội dung": _build_summary(row, table_name=tbl_name),
            "Chỉ dẫn cho LLM": row.get("Chỉ dẫn cho LLM", "").strip(),
        })

    return {
        "status": "success",
        "message": "search_results",
        "data": {
            "query": query,
            "skill": skill,
            "genre": genre,
            "total": len(results),
            "results": results,
        },
    }


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def _default_csv_dir() -> Path:
    """Auto-detect the csv directory relative to this script's location."""
    return Path(__file__).resolve().parent.parent / "references" / "csv"


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        description="Tìm kiếm từ khóa BM25 trên các tệp CSV tham chiếu",
    )
    parser.add_argument("--skill", required=True, help="Lọc theo cột Skill áp dụng")
    parser.add_argument("--table", default=None, help="Tên tệp CSV mục tiêu (không gồm .csv)")
    parser.add_argument("--query", required=True, help="Từ khóa tìm kiếm BM25")
    parser.add_argument("--genre", default=None, help="Lọc theo cột Thể loại áp dụng")
    parser.add_argument("--max-results", type=int, default=5, help="Số kết quả tối đa (mặc định 5)")
    parser.add_argument("--csv-dir", default=None, help="Ghi đè đường dẫn thư mục CSV")

    args = parser.parse_args(argv)
    csv_dir = Path(args.csv_dir) if args.csv_dir else _default_csv_dir()

    result = search(
        csv_dir=csv_dir,
        skill=args.skill,
        query=args.query,
        table=args.table,
        genre=args.genre,
        max_results=args.max_results,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
