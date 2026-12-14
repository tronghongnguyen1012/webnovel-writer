#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Query router for RAG requests."""
from __future__ import annotations

import re
from typing import Any, Dict, List

from .text_utils import normalize_nfc


_ZH_STOPWORDS = {
    "关系",
    "图谱",
    "时间线",
    "剧情",
    "发生",
    "事件",
    "角色",
    "人物",
    "设定",
    "世界观",
    "地点",
    "场景",
}

_VI_STOPWORDS = {
    "ai",
    "bài",
    "bạn",
    "bao",
    "bây",
    "bên",
    "bị",
    "bí",
    "biệt",
    "bối",
    "bởi",
    "cá",
    "các",
    "cái",
    "cảnh",
    "câu",
    "cho",
    "chỗ",
    "chưa",
    "chương",
    "chuong",
    "có",
    "còn",
    "cốt",
    "của",
    "cùng",
    "cũng",
    "đã",
    "đang",
    "đây",
    "để",
    "đến",
    "đều",
    "đi",
    "địa",
    "điểm",
    "điều",
    "đó",
    "đồ",
    "đối",
    "đồng",
    "được",
    "gì",
    "giữa",
    "hay",
    "hãy",
    "hệ",
    "hết",
    "hỏi",
    "hôm",
    "khi",
    "không",
    "kia",
    "là",
    "lại",
    "làm",
    "lần",
    "lên",
    "liên",
    "lúc",
    "mà",
    "mình",
    "mọi",
    "mối",
    "một",
    "mới",
    "nào",
    "này",
    "nếu",
    "ngày",
    "người",
    "nhân",
    "nhưng",
    "những",
    "như",
    "nói",
    "nơi",
    "ở",
    "phải",
    "phần",
    "qua",
    "quan",
    "quay",
    "quy",
    "ra",
    "rằng",
    "rất",
    "rồi",
    "sau",
    "sẽ",
    "sự",
    "tại",
    "tạo",
    "tất",
    "thế",
    "thêm",
    "theo",
    "thì",
    "thiết",
    "thời",
    "thông",
    "thứ",
    "tìm",
    "tình",
    "tới",
    "tôi",
    "trong",
    "trước",
    "từ",
    "từng",
    "và",
    "vào",
    "vậy",
    "về",
    "vì",
    "việc",
    "vị",
    "với",
    "vừa",
    "xảy",
    "xem",
    "xuống",
}

_VI_START_STOPWORDS = _VI_STOPWORDS | {
    "anh",
    "bà",
    "ba",
    "bốn",
    "chị",
    "chú",
    "cô",
    "em",
    "hai",
    "hắn",
    "họ",
    "kẻ",
    "lịch",
    "mười",
    "năm",
    "nàng",
    "nó",
    "ông",
    "ta",
    "tháng",
    "tiết",
    "truyện",
    "vật",
}

_PHRASE_CONNECTORS = {
    "cư",
    "phố",
    "xã",
    "phường",
    "quận",
    "huyện",
    "tỉnh",
    "làng",
    "thôn",
    "khu",
    "tầng",
    "nhà",
    "đường",
    "cửa",
    "hồ",
    "sông",
    "núi",
    "đảo",
    "chùa",
    "đền",
    "viện",
    "quán",
    "phòng",
}


class QueryRouter:
    def __init__(self):
        self.intent_patterns = {
            "relationship": [
                r"关系",
                r"图谱",
                r"时间线",
                r"谁和谁",
                r"敌对",
                r"盟友",
                r"quan hệ",
                r"quan he",
                r"đồ thị",
                r"do thi",
                r"dòng thời gian",
                r"mối liên hệ",
                r"liên hệ",
                r"đồng minh",
                r"kẻ thù",
                r"đối đầu",
                r"ai với ai",
            ],
            "entity": [
                r"人物",
                r"角色",
                r"谁",
                r"身份",
                r"别名",
                r"nhân vật",
                r"nhan vat",
                r"\bai\b",
                r"danh tính",
                r"bí danh",
                r"biệt danh",
                r"tiểu sử",
            ],
            "scene": [
                r"地点",
                r"场景",
                r"哪里",
                r"位置",
                r"địa điểm",
                r"bối cảnh",
                r"ở đâu",
                r"vị trí",
                r"nơi nào",
                r"chỗ nào",
            ],
            "setting": [
                r"设定",
                r"规则",
                r"体系",
                r"世界观",
                r"thiết lập",
                r"quy tắc",
                r"quy định",
                r"hệ thống",
                r"thế giới quan",
                r"luật lệ",
            ],
            "plot": [
                r"剧情",
                r"发生",
                r"事件",
                r"经过",
                r"cốt truyện",
                r"xảy ra",
                r"sự kiện",
                r"diễn biến",
                r"tình tiết",
            ],
        }
        self.patterns = {
            "entity": list(self.intent_patterns["entity"]),
            "scene": list(self.intent_patterns["scene"]),
            "setting": list(self.intent_patterns["setting"]),
            "plot": list(self.intent_patterns["plot"]),
        }

    def _extract_entities(self, query: str) -> List[str]:
        normalized = normalize_nfc(query)
        if not normalized:
            return []

        entities: List[str] = []
        seen: set[str] = set()

        def _add(item: str) -> None:
            cleaned = item.strip()
            if cleaned and cleaned not in seen:
                seen.add(cleaned)
                entities.append(cleaned)

        # 1) Trích cụm CJK 2-6 ký tự (giữ nguyên hành vi cho tiếng Trung)
        for c in re.findall(r"[\u4e00-\u9fff]{2,6}", normalized):
            if c not in _ZH_STOPWORDS:
                _add(c)

        # 2) Trích cụm tên riêng viết hoa tiếng Việt (2-5 từ liên tiếp hoặc 1 từ không phải từ dừng đầu câu)
        tokens = list(re.finditer(r"[^\W\d_]+", normalized))
        idx = 0
        while idx < len(tokens):
            tok_match = tokens[idx]
            tok_text = tok_match.group(0)
            if not tok_text[0].isupper():
                idx += 1
                continue

            phrase_parts = [tok_text]
            start_pos = tok_match.start()
            end_pos = tok_match.end()
            next_idx = idx + 1

            while next_idx < len(tokens) and len(phrase_parts) < 5:
                nxt = tokens[next_idx]
                gap = normalized[end_pos : nxt.start()]
                if not re.fullmatch(r"[ \t]+", gap):
                    break
                nxt_text = nxt.group(0)
                if nxt_text[0].isupper():
                    phrase_parts.append(nxt_text)
                    end_pos = nxt.end()
                    next_idx += 1
                    continue

                if (
                    nxt_text.casefold() in _PHRASE_CONNECTORS
                    and len(phrase_parts) + 2 <= 5
                    and next_idx + 1 < len(tokens)
                ):
                    after = tokens[next_idx + 1]
                    gap2 = normalized[nxt.end() : after.start()]
                    if re.fullmatch(r"[ \t]+", gap2) and after.group(0)[0].isupper():
                        phrase_parts.extend([nxt_text, after.group(0)])
                        end_pos = after.end()
                        next_idx += 2
                        continue
                break

            if len(phrase_parts) >= 2:
                phrase = " ".join(phrase_parts)
                if phrase.casefold() not in _VI_STOPWORDS:
                    _add(phrase)
            else:
                word = phrase_parts[0]
                prefix = normalized[:start_pos].rstrip()
                is_sentence_start = not prefix or prefix[-1] in ".!?:;\n"
                lowered = word.casefold()
                if (
                    len(word) >= 2
                    and lowered not in _VI_STOPWORDS
                    and not (is_sentence_start and lowered in _VI_START_STOPWORDS)
                ):
                    _add(word)

            idx = next_idx

        return entities[:4]

    def _extract_time_scope(self, query: str) -> Dict[str, Any]:
        normalized = normalize_nfc(query)
        m_range = re.search(r"第?\s*(\d+)\s*[-~到]\s*(\d+)\s*章", normalized)
        if not m_range:
            m_range = re.search(
                r"(?:chương|chuong)\s*(\d+)\s*(?:[-~–—]|đến|den|tới|toi)\s*(?:(?:chương|chuong)\s*)?(\d+)",
                normalized,
                re.IGNORECASE,
            )
        if m_range:
            start = int(m_range.group(1))
            end = int(m_range.group(2))
            if start > end:
                start, end = end, start
            return {"from_chapter": start, "to_chapter": end}

        m_single = re.search(r"第?\s*(\d+)\s*章", normalized)
        if not m_single:
            m_single = re.search(r"(?:chương|chuong)\s*(\d+)", normalized, re.IGNORECASE)
        if m_single:
            chapter = int(m_single.group(1))
            return {"from_chapter": chapter, "to_chapter": chapter}

        return {}

    def route_intent(self, query: str) -> Dict[str, Any]:
        query = normalize_nfc(str(query or ""))
        intent = "plot"
        for intent_name, patterns in self.intent_patterns.items():
            if any(re.search(pat, query, re.IGNORECASE) for pat in patterns):
                intent = intent_name
                break

        time_scope = self._extract_time_scope(query)
        entities = self._extract_entities(query)
        lowered = query.lower()
        needs_graph = (
            intent == "relationship"
            or "关系" in query
            or "图谱" in query
            or "quan hệ" in lowered
            or "đồ thị" in lowered
        )
        return {
            "intent": intent,
            "entities": entities,
            "time_scope": time_scope,
            "needs_graph": needs_graph,
            "raw_query": query,
        }

    def plan_subqueries(self, intent_payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        intent = str((intent_payload or {}).get("intent") or "plot")
        entities = list((intent_payload or {}).get("entities") or [])
        time_scope = dict((intent_payload or {}).get("time_scope") or {})
        needs_graph = bool((intent_payload or {}).get("needs_graph"))

        steps: List[Dict[str, Any]] = []
        if intent == "relationship":
            steps.append(
                {
                    "name": "relationship_graph",
                    "strategy": "graph_lookup",
                    "entities": entities,
                    "time_scope": time_scope,
                }
            )
            steps.append(
                {
                    "name": "relationship_evidence",
                    "strategy": "graph_hybrid",
                    "entities": entities,
                    "time_scope": time_scope,
                }
            )
            return steps

        if needs_graph and entities:
            steps.append(
                {
                    "name": "graph_enhanced_retrieval",
                    "strategy": "graph_hybrid",
                    "entities": entities,
                    "time_scope": time_scope,
                }
            )
            return steps

        strategy_map = {
            "entity": "hybrid",
            "scene": "bm25",
            "setting": "bm25",
            "plot": "hybrid",
        }
        steps.append(
            {
                "name": "default_retrieval",
                "strategy": strategy_map.get(intent, "hybrid"),
                "entities": entities,
                "time_scope": time_scope,
            }
        )
        return steps

    def route(self, query: str) -> str:
        return str(self.route_intent(query).get("intent") or "plot")

    def split(self, query: str) -> List[str]:
        parts = re.split(r"[，,；;以及和]\s*", query)
        return [p.strip() for p in parts if p.strip()]
