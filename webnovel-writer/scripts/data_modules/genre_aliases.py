#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Genre alias normalization and profile key mapping.
"""

from __future__ import annotations

from genre_taxonomy import normalize_genre_label_for_profile

from .text_utils import normalize_label


# Fallback profile keys are a legacy markdown-section namespace, not canonical
# genre values. User-input aliases live in references/taxonomy/genre-index.csv.
GENRE_PROFILE_KEY_ALIASES: dict[str, str] = {
    "Tu tiên": "xianxia",
    "Tiên hiệp": "xianxia",
    "Tu tiên/Huyền huyễn": "xianxia",
    "Huyền huyễn": "xianxia",
    "Truyện sảng/Dòng hệ thống": "shuangwen",
    "Cao võ": "xianxia",
    "Tây huyễn": "xianxia",
    "Đô thị": "urban-power",
    "Đô thị dị năng": "urban-power",
    "Đô thị não động": "urban-power",
    "Đô thị đời thường": "urban-power",
    "Ngôn tình cẩu huyết": "romance",
    "Ngôn tình cổ đại": "romance",
    "Ngôn tình hiện đại": "romance",
    "Ngôn tình kỳ ảo": "romance",
    "Ngọt sủng thanh xuân": "romance",
    "Truyện thế thân": "substitute",
    "Quy tắc quái đàm": "rules-mystery",
    "Huyền nghi": "mystery",
    "Huyền nghi não động": "mystery",
    "Huyền nghi linh dị": "mystery",
    "Truyện ngắn kiểu Zhihu": "zhihu-short",
    "Trò chơi": "game-lit",
    "eSports": "esports",
    "Truyện livestream": "livestream",
    "Cthulhu": "cosmic-horror",
}


_PROFILE_KEY_BY_LABEL = {normalize_label(label): key for label, key in GENRE_PROFILE_KEY_ALIASES.items()}


def normalize_genre_token(token: str) -> str:
    value = str(token or "").strip()
    if not value:
        return ""
    return normalize_genre_label_for_profile(value)


def to_profile_key(genre: str) -> str:
    value = str(genre or "").strip()
    if not value:
        return ""
    normalized = normalize_genre_token(value)
    return _PROFILE_KEY_BY_LABEL.get(normalize_label(normalized), normalized.lower())

