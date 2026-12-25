#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tiện ích xử lý văn bản Unicode cho tiếng Việt có dấu (vẫn đếm/tách được ký tự CJK nếu lẫn vào).

Chỉ sử dụng thư viện chuẩn Python (`re`, `unicodedata`, `typing`).
"""

from __future__ import annotations

import re
import unicodedata
from typing import Iterable, List


_CJK_CHAR_RE = re.compile(r"[\u4e00-\u9fff]")
_CJK_COUNT_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")
_CJK_RUN_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]+")
_CJK_CLUSTER_RE = re.compile(r"[\u4e00-\u9fff]{2,8}")
_UNICODE_WORD_RE = re.compile(r"[^\W\d_]+")
_UNICODE_ALNUM_RE = re.compile(r"[^\W_]+")
_QUERY_TOKEN_RE = re.compile(r"[^\W\d_][\w-]{1,30}")
_FENCED_CODE_RE = re.compile(r"```[\s\S]*?```")
_HEADING_RE = re.compile(r"^#+ .*$", flags=re.MULTILINE)
_HTML_COMMENT_RE = re.compile(r"<!--[\s\S]*?-->")
_HRULE_LINE_RE = re.compile(r"^\s*---+\s*$", flags=re.MULTILINE)
# Chữ Latin có dấu (tiếng Việt); loại trừ hai ký hiệu toán học "×" và "÷".
_ACCENTED_LATIN_RE = re.compile(r"[\u00c0-\u00d6\u00d8-\u00f6\u00f8-\u024f\u1ea0-\u1eff]")
_EDGE_PUNCT = ".,!?;:\"'()[]{}«»“”…—–"


def normalize_nfc(text: str) -> str:
    """Chuẩn hóa chuỗi về dạng Unicode NFC."""
    if not text:
        return ""
    return unicodedata.normalize("NFC", str(text))


def normalize_label(value: object) -> str:
    """Đưa nhãn phân loại (loại, tầng...) về một dạng: NFC, chữ thường, một khoảng trắng.

    LLM có thể viết "Nhân vật", "nhân vật" hoặc dạng tổ hợp dấu; mọi nơi ghi và so sánh
    nhãn thực thể đều đi qua hàm này để không bị lệch.
    """
    return " ".join(normalize_nfc(str(value or "")).lower().split())


def strip_accents(text: str) -> str:
    """Loại bỏ dấu thanh tiếng Việt và chuẩn hóa `đ/Đ` về `d/D`."""
    if not text:
        return ""
    nfd = unicodedata.normalize("NFD", str(text))
    stripped = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    stripped = stripped.replace("đ", "d").replace("Đ", "D")
    return unicodedata.normalize("NFC", stripped)


def contains_keyword(text: str, keywords: Iterable[str]) -> bool:
    """Kiểm tra văn bản có chứa ít nhất một từ khóa, không phân biệt hoa thường.

    Từ khóa có dấu tiếng Việt phải khớp trọn từ (tránh "thù địch" khớp nhầm giữa từ khác);
    từ khóa ASCII khớp chuỗi con.
    """
    normalized = normalize_nfc(text).lower()
    if not normalized:
        return False
    for raw in keywords:
        keyword = normalize_nfc(raw).lower()
        if not keyword or keyword not in normalized:
            continue
        if not _ACCENTED_LATIN_RE.search(keyword):
            return True
        if re.search(rf"(?<!\w){re.escape(keyword)}(?!\w)", normalized):
            return True
    return False


def tokenize_for_bm25(text: str) -> List[str]:
    """Tách token phục vụ BM25 cho tiếng Việt/Latin có dấu; ký tự CJK (nếu có) tách từng chữ."""
    normalized = normalize_nfc(text)
    if not normalized:
        return []

    cjk_tokens = _CJK_CHAR_RE.findall(normalized)
    non_cjk = re.sub(r"[\u4e00-\u9fff]+", " ", normalized)
    word_tokens = _UNICODE_WORD_RE.findall(non_cjk.lower())
    return cjk_tokens + word_tokens


def extract_query_ngrams(query: str, max_n: int = 4) -> List[str]:
    """Trích xuất cụm ứng viên thực thể từ câu truy vấn (CJK, Unicode token, n-gram)."""
    normalized = normalize_nfc(query).strip()
    if not normalized:
        return []

    candidates: List[str] = []
    seen: set[str] = set()

    def _add(item: str) -> None:
        cleaned = item.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            candidates.append(cleaned)

    cleaned_query = normalized.strip(_EDGE_PUNCT).strip()
    if cleaned_query and len(cleaned_query) <= 64:
        _add(cleaned_query)
    if normalized != cleaned_query and len(normalized) <= 64:
        _add(normalized)

    words = [w.strip(_EDGE_PUNCT) for w in normalized.split()]
    words = [w for w in words if w]
    upper_n = min(max(2, int(max_n)), len(words))
    for n in range(upper_n, 1, -1):
        for i in range(len(words) - n + 1):
            phrase = " ".join(words[i : i + n])
            if len(phrase) >= 2:
                _add(phrase)

    for cjk in _CJK_CLUSTER_RE.findall(normalized):
        _add(cjk)

    for token in _QUERY_TOKEN_RE.findall(normalized):
        _add(token)

    return candidates


def count_chapter_words(content: str) -> int:
    """Đếm số từ thực tế trong chương (hỗ trợ cả tiếng Việt/Latin và CJK)."""
    if not content:
        return 0
    text = normalize_nfc(content)
    text = _FENCED_CODE_RE.sub("", text)
    text = _HEADING_RE.sub("", text)
    text = _HTML_COMMENT_RE.sub("", text)
    text = _HRULE_LINE_RE.sub("", text)
    text = text.replace("---", "")
    cjk_count = len(_CJK_COUNT_RE.findall(text))
    non_cjk = _CJK_RUN_RE.sub(" ", text)
    word_count = len(_UNICODE_ALNUM_RE.findall(non_cjk))
    return cjk_count + word_count
