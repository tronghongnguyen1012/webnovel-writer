#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import Any, Dict, List, Optional

from genre_taxonomy import GENRE_ALL, find_genre_label, find_profile_key
from reference_search import (
    CSV_CONFIG,
    GENRE_CANONICAL,
    extract_search_terms,
    resolve_genre,
    search as search_reference,
    split_multi_value,
)

from .story_contracts import merge_anti_patterns
from .text_utils import contains_keyword


ANTI_PATTERN_SOURCE_FIELDS = {
    "Cách-viết-cảnh": ["Độc điểm"],
    "Kỹ-thuật-viết": ["Độc điểm"],
    "Điểm-sảng-và-nhịp-truyện": ["Độc điểm"],
    "Nhân-vật-và-quan-hệ": ["Độc điểm"],
    "Môtíp-tình-tiết": ["Độc điểm"],
    "Suy-luận-thể-loại-và-tông-truyện": ["Độc điểm"],
    "Quy-tắc-đặt-tên": ["Độc điểm"],
    "Bàn-tay-vàng-và-thiết-lập": ["Độc điểm"],
}

_TEXT_CHUNK_RE = re.compile(r"[|,/;:()\[\]<>\"'!?.…\n]+")
_PLACEHOLDER_QUERY_RE = re.compile(
    r"^\s*(\{[^{}]*mục tiêu[^{}]*\}|(?:Chương\s*\d+\s*[:\-]?\s*)?mục tiêu(?: dàn ý)? chương(?:\s*\d+)?)\s*$",
    re.IGNORECASE,
)


def is_placeholder_query(query: str) -> bool:
    text = str(query or "").strip()
    if not text:
        return True
    return bool(_PLACEHOLDER_QUERY_RE.match(text))


class StorySystemRoutingError(ValueError):
    """Raised when story-system cannot select a route row."""


def _validate_explicit_genre_source(genre: Optional[str]) -> Optional[str]:
    normalized = str(genre or "").strip()
    if not normalized:
        return None
    profile_key = find_profile_key(normalized)
    if profile_key:
        raise StorySystemRoutingError(
            "Tham số thể loại của story-system phải dùng tên tiếng Việt, không dùng mã hồ sơ tiếng Anh "
            f"'{profile_key}'. Sẽ không tạo .story-system contracts. "
            "Ví dụ: Quy tắc quái đàm, Huyền nghi, Huyền huyễn."
        )
    return normalized


class StorySystemEngine:
    def __init__(self, csv_dir: str | Path):
        self.csv_dir = Path(csv_dir)

    def build(
        self,
        query: str,
        genre: Optional[str],
        chapter: Optional[int],
        chapter_directive: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        chapter_directive = chapter_directive or {}
        genre = _validate_explicit_genre_source(genre)
        route = self._route(query=query, genre=genre)
        search_query = self._expand_query(
            query,
            route.get("default_query", ""),
            self._directive_query_text(chapter_directive),
        )
        base_context = self._collect_tables(
            search_query,
            route["recommended_base_tables"],
            genre=route["genre_filter"],
            top_k=1,
        )
        dynamic_context = self._collect_tables(
            search_query,
            route["recommended_dynamic_tables"],
            genre=route["genre_filter"],
            top_k=2,
        )

        # Reasoning layer — try routed genre first, then original genre
        canonical_genre = str(route.get("meta", {}).get("canonical_genre", "") or "").strip()
        reasoning = self._load_reasoning(canonical_genre)
        if not reasoning and genre:
            fallback_genre = self._primary_resolved_genre(genre) or genre
            if fallback_genre != canonical_genre:
                reasoning = self._load_reasoning(fallback_genre)
        ranked = self._apply_reasoning(reasoning, base_context, dynamic_context, chapter_directive)

        source_trace = route["source_trace"] + self._build_source_trace_with_reasoning(ranked, reasoning)

        raw_anti = merge_anti_patterns(
            route["route_anti_patterns"],
            self._extract_anti_patterns(base_context),
            self._extract_anti_patterns(dynamic_context),
        )
        anti_patterns = self._rank_anti_patterns(reasoning, raw_anti)

        return {
            "meta": {"query": query, "chapter": chapter, "explicit_genre": genre or ""},
            "master_setting": {
                "meta": {
                    "schema_version": "story-system/v1",
                    "contract_type": "MASTER_SETTING",
                    "generator_version": "phase1",
                    "query": query,
                },
                "route": route["meta"],
                "master_constraints": {
                    "core_tone": route["core_tone"],
                    "pacing_strategy": route["pacing_strategy"],
                },
                "base_context": [r for r in ranked if r.get("_priority_rank", 999) < 999],
                "source_trace": source_trace,
                "override_policy": {
                    "locked": ["route.primary_genre", "master_constraints.core_tone"],
                    "append_only": ["anti_patterns"],
                    "override_allowed": [],
                },
            },
            "chapter_brief": (
                {
                    "meta": {
                        "schema_version": "story-system/v1",
                        "contract_type": "CHAPTER_BRIEF",
                        "generator_version": "phase1",
                        "chapter": chapter,
                    },
                    "override_allowed": {
                        "chapter_focus": self._suggest_chapter_focus(query, chapter_directive),
                    },
                    "chapter_directive": chapter_directive,
                    "dynamic_context": ranked,
                    "source_trace": source_trace,
                    "reasoning": (
                        {
                            "genre": reasoning.get("Thể loại", ""),
                            "inject_target": self._reasoning_inject_target(reasoning),
                            "style_priority": reasoning.get("Ưu tiên văn phong", ""),
                            "pacing_strategy": reasoning.get("Chiến lược nhịp mặc định", ""),
                        }
                        if reasoning
                        else {}
                    ),
                }
                if chapter is not None
                else None
            ),
            "anti_patterns": anti_patterns,
        }

    def _route(self, query: str, genre: Optional[str]) -> Dict[str, Any]:
        route_rows = self._load_csv_rows("Suy-luận-thể-loại-và-tông-truyện")
        query_text = self._normalize_text(" ".join([query or "", genre or ""]))
        inferred_canonical = "" if genre else self._infer_genre_from_text(query)

        matched = None
        route_source = ""
        for row in route_rows:
            aliases = (
                self._split_multi_value(row.get("Từ khóa"))
                + self._split_multi_value(row.get("Ý định và từ đồng nghĩa"))
                + self._split_multi_value(row.get("Tên gọi khác"))
            )
            if contains_keyword(query_text, aliases):
                matched = row
                route_source = "keyword_or_alias_match"
                break
        if matched is None and genre:
            matched = self._fallback_row_for_genre(route_rows, genre)
            if matched is not None:
                route_source = "explicit_genre_fallback"
        if matched is None and inferred_canonical:
            matched = self._fallback_row_for_genre(route_rows, inferred_canonical)
            if matched is not None:
                route_source = "inferred_genre_fallback"
        if matched is None:
            raise self._routing_error(query=query, genre=genre, route_rows=route_rows)

        primary_genre = str(matched.get("Thể loại/Dòng truyện") or genre or "").strip()
        explicit_canonical = self._primary_resolved_genre(genre)
        canonical_genre = str(matched.get("canonical_genre") or "").strip()
        row_canonicals = [
            resolved
            for raw in self._split_genre_value(matched.get("Thể loại áp dụng"))
            for resolved in [resolve_genre(raw) or str(raw or "").strip()]
            if resolved and resolved != GENRE_ALL
        ]
        if explicit_canonical and explicit_canonical != GENRE_ALL:
            if not row_canonicals or explicit_canonical in row_canonicals or canonical_genre in ("", GENRE_ALL):
                canonical_genre = explicit_canonical
        elif inferred_canonical and inferred_canonical != GENRE_ALL:
            if not row_canonicals or inferred_canonical in row_canonicals or canonical_genre in ("", GENRE_ALL):
                canonical_genre = inferred_canonical
        if not canonical_genre:
            resolved_primary = resolve_genre(primary_genre)
            if resolved_primary in GENRE_CANONICAL:
                canonical_genre = resolved_primary
            elif explicit_canonical and explicit_canonical != GENRE_ALL:
                canonical_genre = explicit_canonical
        genre_filter = canonical_genre if canonical_genre not in ("", GENRE_ALL) else ""
        return {
            "meta": {
                "primary_genre": primary_genre,
                "canonical_genre": canonical_genre,
                "route_source": route_source,
                "genre_filter": genre_filter,
                "recommended_base_tables": self._split_multi_value(matched.get("Bảng tra cơ bản")),
                "recommended_dynamic_tables": self._split_multi_value(matched.get("Bảng tra động")),
            },
            "core_tone": str(matched.get("Tông truyện cốt lõi") or "").strip(),
            "pacing_strategy": str(matched.get("Chiến lược nhịp") or "").strip(),
            "route_anti_patterns": self._extract_route_anti_patterns(matched),
            "recommended_base_tables": self._split_multi_value(matched.get("Bảng tra cơ bản")),
            "recommended_dynamic_tables": self._split_multi_value(matched.get("Bảng tra động")),
            "genre_filter": genre_filter,
            "default_query": str(matched.get("Từ khóa mặc định") or "").strip(),
            "source_trace": [{"table": "Suy-luận-thể-loại-và-tông-truyện", "id": matched.get("Mã số", ""), "reason": route_source}],
        }

    def _collect_tables(self, query: str, tables: List[str], genre: str, top_k: int) -> List[Dict[str, Any]]:
        rows: List[Dict[str, Any]] = []
        for table_name in tables:
            result = search_reference(
                csv_dir=self.csv_dir,
                skill="write",
                query=query,
                table=table_name,
                genre=genre or None,
                max_results=top_k,
            )
            raw_rows = {str(row.get("Mã số") or ""): row for row in self._load_csv_rows(table_name)}
            for item in result.get("data", {}).get("results", []):
                row_id = str(item.get("Mã số") or "")
                full_row = dict(raw_rows.get(row_id) or {})
                full_row["_table"] = str(item.get("Bảng") or table_name)
                full_row["Mã số"] = row_id
                full_row["Tóm tắt cốt lõi"] = str(
                    full_row.get("Tóm tắt cốt lõi")
                    or item.get("Tóm tắt nội dung")
                    or item.get("Tóm tắt cốt lõi")
                    or ""
                ).strip()
                rows.append(full_row)
        return rows

    def _extract_anti_patterns(self, rows: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        extracted: List[Dict[str, Any]] = []
        for row in rows:
            table_name = str(row.get("_table") or "")
            for field_name in ANTI_PATTERN_SOURCE_FIELDS.get(table_name, []):
                for text in self._split_multi_value(row.get(field_name)):
                    extracted.append(
                        {
                            "text": text,
                            "source_table": table_name,
                            "source_id": row.get("Mã số", ""),
                        }
                    )
        return extracted

    def _suggest_chapter_focus(self, query: str, chapter_directive: Optional[Dict[str, Any]] = None) -> str:
        directive = chapter_directive or {}
        goal = str(directive.get("goal") or "").strip()
        if goal:
            return goal
        query_text = str(query or "").strip()
        if query_text and not is_placeholder_query(query_text):
            return query_text
        return ""

    def _build_source_trace(self, *groups: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        trace: List[Dict[str, Any]] = []
        for group in groups:
            for row in group:
                trace.append(
                    {
                        "table": row.get("_table", ""),
                        "id": row.get("Mã số", ""),
                        "summary": row.get("Tóm tắt cốt lõi", ""),
                    }
                )
        return trace

    def _load_csv_rows(self, table_name: str) -> List[Dict[str, Any]]:
        csv_path = self.csv_dir / f"{table_name}.csv"
        if not csv_path.is_file():
            return []
        with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))

    def _normalize_text(self, text: str) -> str:
        return str(text or "").strip().lower()

    def _split_multi_value(self, raw: Any) -> List[str]:
        return [item.strip() for item in re.split(r"[|;]+", str(raw or "")) if item.strip()]

    def _split_genre_value(self, raw: Any) -> List[str]:
        return split_multi_value(raw)

    def _resolve_genre_values(self, raw: Any) -> List[str]:
        return [
            resolved
            for token in self._split_genre_value(raw)
            for resolved in [resolve_genre(token)]
            if resolved
        ]

    def _primary_resolved_genre(self, raw: Any) -> Optional[str]:
        resolved_values = self._resolve_genre_values(raw)
        for value in resolved_values:
            if value in GENRE_CANONICAL or value == GENRE_ALL:
                return value
        return resolved_values[0] if resolved_values else None

    def _expand_query(self, query: str, default_query: str, chapter_query: str = "") -> str:
        items: List[str] = []
        for candidate in [query, chapter_query, *self._split_multi_value(default_query)]:
            text = str(candidate or "").strip()
            if text and text not in items:
                items.append(text)
        return " ".join(items)

    def _directive_query_text(self, chapter_directive: Dict[str, Any]) -> str:
        parts: List[str] = []
        for key in ("goal", "strand", "antagonist_tier"):
            value = str(chapter_directive.get(key) or "").strip()
            if value:
                parts.append(value)
        for key in ("key_entities", "must_cover_nodes"):
            for value in chapter_directive.get(key) or []:
                text = str(value or "").strip()
                if text:
                    parts.append(text)
        return " ".join(parts)

    def _fallback_row_for_genre(self, rows: List[Dict[str, Any]], genre: str) -> Dict[str, Any] | None:
        genre_texts = {
            self._normalize_text(value)
            for value in self._resolve_genre_values(genre)
            if value
        }
        for row in rows:
            candidates = (
                self._split_genre_value(row.get("Thể loại áp dụng"))
                + self._split_genre_value(row.get("Thể loại/Dòng truyện"))
                + self._split_genre_value(row.get("canonical_genre"))
            )
            resolved_candidates = {
                self._normalize_text(resolve_genre(candidate) or candidate)
                for candidate in candidates
                if candidate
            }
            if genre_texts.intersection(resolved_candidates):
                return row
        return None

    def _infer_genre_from_text(self, text: str) -> str:
        """Infer a canonical genre from plain query text before default routing."""
        raw_text = str(text or "")
        chunks = [chunk.strip() for chunk in _TEXT_CHUNK_RE.split(raw_text) if chunk.strip()]
        for candidate in chunks:
            resolved = resolve_genre(candidate)
            if resolved in GENRE_CANONICAL:
                return resolved or ""

        canonical = find_genre_label(raw_text)
        return canonical if canonical in GENRE_CANONICAL else ""

    def _extract_route_anti_patterns(self, row: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [
            {"text": text, "source_table": "Suy-luận-thể-loại-và-tông-truyện", "source_id": row.get("Mã số", "")}
            for text in self._split_multi_value(row.get("Độc điểm"))
        ]

    # ------------------------------------------------------------------
    # Tầng suy luận / phân xử
    # ------------------------------------------------------------------

    def _load_reasoning(self, genre: str) -> Dict[str, Any]:
        """Nạp hàng khớp với *genre* từ Quy-tắc-phán-quyết.csv."""
        rows = self._load_csv_rows("Quy-tắc-phán-quyết")
        genre_norm = self._normalize_text(genre)
        if not genre_norm:
            return {}
        for row in rows:
            if self._normalize_text(row.get("Thể loại")) == genre_norm:
                return row
            aliases = (
                self._split_multi_value(row.get("Từ khóa"))
                + self._split_multi_value(row.get("Ý định và từ đồng nghĩa"))
            )
            if any(genre_norm == self._normalize_text(a) for a in aliases):
                return row
        return {}

    def _apply_reasoning(
        self,
        reasoning: Dict[str, Any],
        base_context: List[Dict[str, Any]],
        dynamic_context: List[Dict[str, Any]],
        chapter_directive: Optional[Dict[str, Any]] = None,
    ) -> List[Dict[str, Any]]:
        """Xếp hạng các hàng của *base_context* + *dynamic_context* theo thứ tự ưu tiên ở cột Phân xử xung đột."""
        combined = [dict(r) for r in base_context] + [dict(r) for r in dynamic_context]
        chapter_terms = self._chapter_keyword_terms(chapter_directive or {})
        if not reasoning and not chapter_terms:
            return combined

        priority_order = [
            s.strip()
            for s in str(reasoning.get("Phân xử xung đột") or "").split(">")
            if s.strip()
        ]
        priority_map = {name: idx for idx, name in enumerate(priority_order)}

        genre_label = reasoning.get("Thể loại", "")
        ranked_priorities = sorted(priority_map.values())
        max_priority = max(ranked_priorities) if ranked_priorities else 0
        max_chapter_score = 0
        for row in combined:
            table = str(row.get("_table") or "")
            row["_priority_rank"] = priority_map.get(table, 999)
            row["_reasoning_rule"] = genre_label
            row["_chapter_keyword_score"] = self._chapter_keyword_score(row, chapter_terms)
            max_chapter_score = max(max_chapter_score, int(row.get("_chapter_keyword_score") or 0))

        for row in combined:
            row["_combined_rank_score"] = self._combined_rank_score(
                int(row.get("_priority_rank") or 999),
                int(row.get("_chapter_keyword_score") or 0),
                max_priority=max_priority,
                max_chapter_score=max_chapter_score,
                has_reasoning=bool(priority_map),
                has_chapter_terms=bool(chapter_terms),
            )

        combined.sort(
            key=lambda r: (
                -float(r.get("_combined_rank_score") or 0.0),
                r["_priority_rank"],
                -int(r.get("_chapter_keyword_score") or 0),
            )
        )
        return combined

    def _combined_rank_score(
        self,
        priority_rank: int,
        chapter_score: int,
        *,
        max_priority: int,
        max_chapter_score: int,
        has_reasoning: bool,
        has_chapter_terms: bool,
    ) -> float:
        priority_component = 0.0
        if has_reasoning:
            if priority_rank >= 999:
                priority_component = 0.0
            elif max_priority <= 0:
                priority_component = 1.0
            else:
                priority_component = 1.0 - (priority_rank / float(max_priority + 1))

        chapter_component = 0.0
        if has_chapter_terms and max_chapter_score > 0:
            chapter_component = chapter_score / float(max_chapter_score)

        if has_reasoning and has_chapter_terms:
            return round((priority_component * 0.4) + (chapter_component * 0.6), 6)
        if has_chapter_terms:
            return round(chapter_component, 6)
        return round(priority_component, 6)

    def _chapter_keyword_terms(self, chapter_directive: Dict[str, Any]) -> List[str]:
        raw_items: List[str] = []
        for key in ("goal", "strand", "antagonist_tier"):
            value = str(chapter_directive.get(key) or "").strip()
            if value:
                raw_items.append(value)
        for key in ("key_entities", "must_cover_nodes"):
            raw_items.extend(str(item or "") for item in chapter_directive.get(key) or [])

        terms: List[str] = []
        for item in raw_items:
            for token in extract_search_terms(item):
                if token not in terms:
                    terms.append(token)
        return terms

    def _chapter_keyword_score(self, row: Dict[str, Any], terms: List[str]) -> int:
        if not terms:
            return 0
        haystack = " ".join(
            str(row.get(field) or "")
            for field in ("Từ khóa", "Ý định và từ đồng nghĩa", "Cảnh áp dụng", "Tóm tắt cốt lõi", "Triển khai chi tiết")
        )
        return sum(1 for term in terms if contains_keyword(haystack, (term,)))

    def _rank_anti_patterns(
        self,
        reasoning: Dict[str, Any],
        anti_patterns: List[Dict[str, Any]],
    ) -> List[Dict[str, Any]]:
        """Sắp xếp *anti_patterns* theo Trọng số độc điểm rồi nối thêm Anti-pattern của tầng suy luận."""
        if not reasoning:
            return anti_patterns

        weight_order = [
            s.strip()
            for s in str(reasoning.get("Trọng số độc điểm") or "").split(">")
            if s.strip()
        ]

        def _sort_key(item: Dict[str, Any]) -> int:
            text = str(item.get("text") or "")
            for idx, keyword in enumerate(weight_order):
                if keyword.lower() in text.lower():
                    return idx
            return len(weight_order)

        sorted_anti = sorted(anti_patterns, key=_sort_key)

        # Nối các mục Anti-pattern lấy từ hàng suy luận
        existing_texts = {str(a.get("text") or "") for a in sorted_anti}
        for text in self._split_multi_value(reasoning.get("Anti-pattern")):
            if text and text not in existing_texts:
                sorted_anti.append(
                    {"text": text, "source_table": "Quy-tắc-phán-quyết", "source_id": reasoning.get("Mã số", "")}
                )
                existing_texts.add(text)

        return sorted_anti

    def _build_source_trace_with_reasoning(
        self,
        ranked: List[Dict[str, Any]],
        reasoning: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Build source trace entries enriched with reasoning metadata."""
        inject_target = self._reasoning_inject_target(reasoning)
        trace: List[Dict[str, Any]] = []
        for row in ranked:
            trace.append(
                {
                    "table": row.get("_table", ""),
                    "id": row.get("Mã số", ""),
                    "summary": row.get("Tóm tắt cốt lõi", ""),
                    "reasoning_rule": row.get("_reasoning_rule", ""),
                    "priority_rank": row.get("_priority_rank", 999),
                    "chapter_keyword_score": row.get("_chapter_keyword_score", 0),
                    "combined_rank_score": row.get("_combined_rank_score", 0),
                    "inject_target": inject_target,
                }
            )
        return trace

    def _reasoning_inject_target(self, reasoning: Dict[str, Any]) -> str:
        if reasoning:
            explicit = str(reasoning.get("Tầng chèn contract") or "").strip()
            if explicit:
                return explicit
        cfg = CSV_CONFIG.get("Quy-tắc-phán-quyết") or {}
        return str(cfg.get("contract_inject") or "")

    def _routing_error(
        self,
        *,
        query: str,
        genre: Optional[str],
        route_rows: List[Dict[str, Any]],
    ) -> StorySystemRoutingError:
        query_text = str(query or "").strip()
        genre_text = str(genre or "").strip()
        if not route_rows:
            detail = "Suy-luận-thể-loại-và-tông-truyện.csv không có dòng định tuyến khả dụng"
        else:
            detail = f"query={query_text!r}, genre={genre_text!r} không khớp dòng định tuyến nào"
        return StorySystemRoutingError(
            f"Không thể khớp tuyến thể loại story-system: {detail}. "
            "Sẽ không tạo .story-system contracts. "
            "Vui lòng dùng thể loại/dòng truyện có trong danh mục (ví dụ: Quy tắc quái đàm, Huyền huyễn, Tiên hiệp), "
            "hoặc thêm dòng định tuyến vào Suy-luận-thể-loại-và-tông-truyện.csv trước."
        )
