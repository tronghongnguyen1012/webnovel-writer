#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Writing guidance and checklist builders.
"""

from __future__ import annotations

from typing import Any, Dict, List

from .genre_aliases import to_profile_key


GENRE_GUIDANCE_TEXT: dict[str, str] = {
    "xianxia": "Ưu tiên thể loại: làm rõ phản hồi nhìn thấy được từ việc thăng cấp/đối đầu; đặt phần giải thích thuật ngữ ra sau.",
    "shuangwen": "Ưu tiên thể loại: giữ mật độ điểm sảng cao; ngoài điểm sảng chính, chồng thêm một trục phụ tạo tương phản.",
    "urban-power": "Ưu tiên thể loại: ưu tiên viết chuỗi phản hồi xã hội (phản ứng người ngoài -> thay đổi tài nguyên -> thay đổi địa vị).",
    "romance": "Ưu tiên thể loại: mỗi chương đều thúc đẩy chuyển dịch quan hệ, tránh lặp lại cảm xúc tại chỗ.",
    "mystery": "Ưu tiên thể loại: manh mối phải thu hồi được, ưu tiên tạo huyền nghi từ xung đột quy tắc.",
    "rules-mystery": "Ưu tiên thể loại: quy tắc đi trước giải thích, cái giá đi trước chiến thắng.",
    "zhihu-short": "Ưu tiên thể loại: nén phần dọn đường, ưu tiên đảo chiều và móc câu cuối chương cường độ cao.",
    "substitute": "Ưu tiên thể loại: đẩy mạnh chuỗi hiểu lầm - giằng co - dứt khoát, tránh lặp lại điểm ngược.",
    "esports": "Ưu tiên thể loại: mỗi trận đối đầu phải viết rõ ít nhất một điểm quyết định chiến thuật và hệ quả của nó.",
    "livestream": "Ưu tiên thể loại: làm rõ vòng khép kín tức thì 'phản hồi bên ngoài -> nhân vật chính phản chế -> biến động số liệu'.",
    "cosmic-horror": "Ưu tiên thể loại: nỗi kinh dị đến từ quy tắc và cái giá, không dựa vào tính từ rùng rợn sáo rỗng.",
}


GENRE_METHOD_ANCHORS: dict[str, dict[str, str]] = {
    "xianxia": {
        "pressure_source": "Tranh đoạt tài nguyên / áp chế cảnh giới",
        "release_target": "Nhân vật chính chủ động phá cục và thu được lợi ích rõ rệt",
    },
    "urban-power": {
        "pressure_source": "Chèn ép tầng lớp / áp chế quyền lực",
        "release_target": "Nhân vật chính qua đấu trí tài nguyên để giành địa vị và phần thưởng",
    },
    "romance": {
        "pressure_source": "Hiểu lầm quan hệ / giằng co tình cảm",
        "release_target": "Quan hệ dịch chuyển rõ ràng và hình thành cam kết cho bước tiếp theo",
    },
    "mystery": {
        "pressure_source": "Thiếu manh mối / xung đột quy tắc",
        "release_target": "Đưa ra manh mối mới kiểm chứng được nhưng vẫn giữ vùng chưa biết",
    },
    "rules-mystery": {
        "pressure_source": "Phản phệ quy tắc / cái giá tăng dần",
        "release_target": "Đánh đổi cái giá để đột phá và để lại câu hỏi quy tắc bậc cao hơn",
    },
    "zhihu-short": {
        "pressure_source": "Chênh lệch thông tin / va chạm lập trường",
        "release_target": "Trả thưởng đảo chiều và tạo móc câu cuối chương cường độ cao",
    },
    "substitute": {
        "pressure_source": "Nhìn nhầm thân phận / đối đầu cảm xúc",
        "release_target": "Đẩy chuỗi hiểu lầm tới bước dứt khoát rõ ràng",
    },
    "esports": {
        "pressure_source": "Áp chế chiến thuật / mất nhịp thi đấu",
        "release_target": "Quyết định then chốt phát huy tác dụng và chuyển thành lợi thế cục diện",
    },
    "livestream": {
        "pressure_source": "Biến động dư luận / tụt chỉ số",
        "release_target": "Phản đòn ngay tại chỗ tạo cú bật số liệu nhìn thấy được",
    },
    "cosmic-horror": {
        "pressure_source": "Biến dạng nhận thức / ăn mòn quy tắc",
        "release_target": "Dùng cái giá rõ ràng đổi lấy khoảng thở sinh tồn theo giai đoạn",
    },
    "history-travel": {
        "pressure_source": "Quán tính lịch sử / lực cản lễ giáo",
        "release_target": "Trả thưởng lợi thế tri thức và kích hoạt phản ứng dây chuyền mới",
    },
    "game-lit": {
        "pressure_source": "Giới hạn quy tắc hệ thống / khan hiếm tài nguyên",
        "release_target": "Đột phá chỉ số đồng thời làm lộ mối đe dọa cấp cao hơn",
    },
}


def build_methodology_strategy_card(
    *,
    chapter: int,
    reader_signal: Dict[str, Any],
    genre_profile: Dict[str, Any],
    label: str = "digital-serial-v1",
) -> Dict[str, Any]:
    genre = str(genre_profile.get("genre") or "").strip()
    profile_key = to_profile_key(genre) or "general"

    hook_usage = reader_signal.get("hook_type_usage") or {}
    pattern_usage = reader_signal.get("pattern_usage") or {}
    review_trend = reader_signal.get("review_trend") or {}
    low_ranges = reader_signal.get("low_score_ranges") or []

    dominant_hook = ""
    if isinstance(hook_usage, dict) and hook_usage:
        dominant_hook = max(hook_usage.items(), key=lambda kv: kv[1])[0]

    dominant_pattern = ""
    if isinstance(pattern_usage, dict) and pattern_usage:
        dominant_pattern = max(pattern_usage.items(), key=lambda kv: kv[1])[0]

    overall_avg = float(review_trend.get("overall_avg") or 0.0)
    has_low_range = bool(low_ranges)
    hook_variety = len(hook_usage) if isinstance(hook_usage, dict) else 0
    pattern_variety = len(pattern_usage) if isinstance(pattern_usage, dict) else 0

    next_reason_clarity = 70.0 + (4.0 if has_low_range else 8.0)
    anchor_effectiveness = 68.0 + (6.0 if dominant_hook else 0.0) + (4.0 if overall_avg >= 75 else -4.0)
    rhythm_naturalness = 65.0 + min(10.0, float(hook_variety + pattern_variety) * 2.0)

    risk_flags: List[str] = []
    if has_low_range:
        risk_flags.append("low_score_recency")
    if dominant_pattern:
        risk_flags.append("pattern_overuse_watch")
    if overall_avg > 0 and overall_avg < 75:
        risk_flags.append("readability_guard")

    stage_mod = chapter % 5
    if stage_mod in {1, 2}:
        stage = "build_up"
    elif stage_mod in {3, 4}:
        stage = "confront"
    else:
        stage = "release"

    anchor_preset = GENRE_METHOD_ANCHORS.get(
        profile_key,
        {
            "pressure_source": "Mục tiêu sinh tồn / cạnh tranh tài nguyên",
            "release_target": "Nhân vật chính hoàn thành mục tiêu giai đoạn và để lại lý do hành động mới",
        },
    )

    return {
        "enabled": True,
        "framework": label,
        "pilot": profile_key,
        "genre_profile_key": profile_key,
        "chapter_stage": stage,
        "emotion_anchor": {
            "pressure_source": anchor_preset["pressure_source"],
            "release_target": anchor_preset["release_target"],
            "position_hint": "Đặt áp lực ở đoạn đầu, giải tỏa ở đoạn giữa hoặc cuối; tránh đánh nhịp ở vị trí chữ cứng nhắc",
        },
        "long_arc_controls": {
            "map_transition": "Khi chuyển giai đoạn/bản đồ phải kế thừa tài sản và sổ quan hệ hiện có, tránh để năng lực và thu hoạch về 0",
            "power_guard": "Chiến thắng then chốt phải có lý do cơ chế rõ ràng (thông tin / tài nguyên / cái giá / chiến lược)",
            "antagonist_model": "Phản diện cần đủ 3 yếu tố mục tiêu - thủ đoạn - cái giá, tránh biến thành nhân vật công cụ đẩy cốt truyện",
        },
        "serialization_ops": {
            "next_reason": "Cuối chương hoặc đoạn sau phải có câu động lực đọc chương tiếp có thể thuật lại được",
            "interaction_note": "Giữ lại một điểm phân kỳ đáng thảo luận để dễ thu hút tương tác theo dõi dài kỳ",
        },
        "observability": {
            "next_reason_clarity": round(max(0.0, min(100.0, next_reason_clarity)), 2),
            "anchor_effectiveness": round(max(0.0, min(100.0, anchor_effectiveness)), 2),
            "rhythm_naturalness": round(max(0.0, min(100.0, rhythm_naturalness)), 2),
        },
        "signals": {
            "dominant_hook": dominant_hook,
            "dominant_pattern": dominant_pattern,
            "risk_flags": risk_flags,
        },
    }


def build_methodology_guidance_items(strategy_card: Dict[str, Any]) -> List[str]:
    if not isinstance(strategy_card, dict) or not strategy_card.get("enabled"):
        return []

    observability = strategy_card.get("observability") or {}
    signals = strategy_card.get("signals") or {}
    risk_flags = list(signals.get("risk_flags") or [])
    stage = str(strategy_card.get("chapter_stage") or "build_up")
    genre_key = str(strategy_card.get("genre_profile_key") or strategy_card.get("pilot") or "general")

    stage_text = {
        "build_up": "Chương này thiên về dồn áp lực, ưu tiên dọn đường cảm nhận rõ mối đe dọa và cái giá.",
        "confront": "Chương này thiên về đối đầu trực diện, đảm bảo đường phá cục rõ ràng và kiểm chứng lại được.",
        "release": "Chương này thiên về giải tỏa và dư chấn, đưa ra lợi ích thực chất rồi dẫn sang câu hỏi tiếp theo.",
    }.get(stage, "Chương này giữ trọn chuỗi áp lực - phá cục - dư chấn.")

    items = [
        f"Chiến lược phương pháp luận (chung/{genre_key}): {stage_text}",
        "Kiểm soát dài hạn: sang bản đồ mới phải kế thừa tài sản cũ, tránh để nhân vật chính vào vùng mới mà năng lực và tài nguyên về 0.",
        "Kiểm soát cơ chế: chiến thắng then chốt phải viết rõ lý do cơ chế và cái giá, không dùng hào quang nghiền ép thuần túy.",
        (
            "Tương tác dài kỳ: giữ lại một điểm phân kỳ đáng thảo luận để tăng động lực đọc tiếp chương sau."
            f" (next_reason={observability.get('next_reason_clarity')})"
        ),
    ]

    if "pattern_overuse_watch" in risk_flags:
        dominant_pattern = str(signals.get("dominant_pattern") or "").strip()
        if dominant_pattern:
            items.append(f"Điều chỉnh rủi ro: gần đây \"{dominant_pattern}\" xuất hiện quá dày, chương này bổ sung một trục phụ khác biệt để tránh nhàm.")
    if "readability_guard" in risk_flags:
        items.append("Điều chỉnh rủi ro: điểm thẩm định trung bình gần đây hơi thấp, chương này ưu tiên đảm bảo vòng khép kín hành động - kết quả và độ dễ đọc theo đoạn.")

    return items


def build_guidance_items(
    *,
    chapter: int,
    reader_signal: Dict[str, Any],
    genre_profile: Dict[str, Any],
    low_score_threshold: float,
    hook_diversify_enabled: bool,
) -> Dict[str, Any]:
    guidance: List[str] = []

    low_ranges = reader_signal.get("low_score_ranges") or []
    if low_ranges:
        worst = min(
            low_ranges,
            key=lambda row: float(row.get("overall_score", 9999)),
        )
        guidance.append(
            f"Chương {chapter} ưu tiên xử lý lỗi ở đoạn điểm thấp gần đây: tham khảo chương {worst.get('start_chapter')}-{worst.get('end_chapter')}, tăng cường đẩy xung đột và móc câu cuối chương."
        )

    hook_usage = reader_signal.get("hook_type_usage") or {}
    if hook_usage and hook_diversify_enabled:
        dominant_hook = max(hook_usage.items(), key=lambda kv: kv[1])[0]
        guidance.append(
            f"Gần đây loại móc câu \"{dominant_hook}\" dùng hơi nhiều, chương này nên đa dạng hóa móc câu để tránh lặp một kiểu liên tiếp."
        )

    pattern_usage = reader_signal.get("pattern_usage") or {}
    if pattern_usage:
        top_pattern = max(pattern_usage.items(), key=lambda kv: kv[1])[0]
        guidance.append(
            f"Mô hình điểm sảng \"{top_pattern}\" gần đây tần suất cao, chương này có thể giữ điểm sảng chính nhưng chồng thêm một trục phụ mới."
        )

    review_trend = reader_signal.get("review_trend") or {}
    overall_avg = review_trend.get("overall_avg")
    if isinstance(overall_avg, (int, float)) and float(overall_avg) < low_score_threshold:
        guidance.append(
            f"Điểm thẩm định trung bình gần đây ({overall_avg:.1f}) thấp hơn ngưỡng {low_score_threshold:.1f}, nên giữ nhịp ổn định trước: giảm nhảy cảnh và bổ sung vòng khép kín hành động - kết quả ở mỗi đoạn."
        )

    genre = str(genre_profile.get("genre") or "").strip()
    refs = genre_profile.get("reference_hints") or []
    if genre:
        guidance.append(f"Neo thể loại: đẩy mạch tự sự chính theo \"{genre}\", giữ đúng kỳ vọng độc giả thể loại đó.")
    if refs:
        guidance.append(f"Gợi ý thực thi chiến lược thể loại: {refs[0]}")

    guidance.append("Chuẩn nhịp truyện mạng: trong 300 chữ đầu chương phải nêu rõ mục tiêu và lực cản; cuối chương giữ lại câu hỏi chưa khép kín.")
    guidance.append("Chuẩn mật độ trả thưởng: cứ 600-900 chữ cho một vi trả thưởng (micro-payoff), và đảm bảo chương này có ít nhất 1 biến chuyển đo đếm được.")

    normalized_genre = to_profile_key(genre)
    genre_hint = GENRE_GUIDANCE_TEXT.get(normalized_genre)
    if genre_hint:
        guidance.append(genre_hint)

    composite_hints = genre_profile.get("composite_hints") or []
    if composite_hints:
        guidance.append(f"Hiệp đồng thể loại kết hợp: {composite_hints[0]}")

    if not guidance:
        guidance.append("Chương này chạy chiến lược dễ đọc mặc định: đưa xung đột lên trước, lùi phần giải thích ra sau, cuối đoạn đặt móc câu.")

    return {
        "guidance": guidance,
        "low_ranges": low_ranges,
        "hook_usage": hook_usage,
        "pattern_usage": pattern_usage,
        "genre": genre,
    }


def build_writing_checklist(
    *,
    guidance_items: List[str],
    reader_signal: Dict[str, Any],
    genre_profile: Dict[str, Any],
    strategy_card: Dict[str, Any] | None = None,
    min_items: int,
    max_items: int,
    default_weight: float,
) -> List[Dict[str, Any]]:
    items: List[Dict[str, Any]] = []

    def _add_item(
        item_id: str,
        label: str,
        *,
        weight: float | None = None,
        required: bool = False,
        source: str = "writing_guidance",
        verify_hint: str = "",
    ) -> None:
        if len(items) >= max_items:
            return
        if any(row.get("id") == item_id for row in items):
            return

        item_weight = float(weight if weight is not None else default_weight)
        if item_weight <= 0:
            item_weight = default_weight

        items.append(
            {
                "id": item_id,
                "label": label,
                "weight": round(item_weight, 2),
                "required": bool(required),
                "source": source,
                "verify_hint": verify_hint,
            }
        )

    low_ranges = reader_signal.get("low_score_ranges") or []
    if low_ranges:
        worst = min(low_ranges, key=lambda row: float(row.get("overall_score", 9999)))
        span = f"{worst.get('start_chapter')}-{worst.get('end_chapter')}"
        _add_item(
            "fix_low_score_range",
            f"Xử lý vấn đề ở khoảng điểm thấp (tham khảo chương {span})",
            weight=max(default_weight, 1.4),
            required=True,
            source="reader_signal.low_score_ranges",
            verify_hint="Hoàn thành ít nhất 1 bước leo thang xung đột và đặt móc câu cuối đoạn.",
        )

    hook_usage = reader_signal.get("hook_type_usage") or {}
    if hook_usage:
        dominant_hook = max(hook_usage.items(), key=lambda kv: kv[1])[0]
        _add_item(
            "hook_diversification",
            f"Đa dạng hóa móc câu (tránh lặp đơn điệu \"{dominant_hook}\")",
            weight=max(default_weight, 1.2),
            required=True,
            source="reader_signal.hook_type_usage",
            verify_hint="Loại móc câu cuối chương có ít nhất một điểm khác với loại chủ đạo 20 chương gần đây.",
        )

    pattern_usage = reader_signal.get("pattern_usage") or {}
    if pattern_usage:
        top_pattern = max(pattern_usage.items(), key=lambda kv: kv[1])[0]
        _add_item(
            "coolpoint_combo",
            f"Tổ hợp điểm sảng chính + phụ (chính: {top_pattern})",
            weight=default_weight,
            required=False,
            source="reader_signal.pattern_usage",
            verify_hint="Thêm ít nhất 1 điểm sảng phụ và nối thành chuỗi nhân quả với điểm sảng chính.",
        )

    review_trend = reader_signal.get("review_trend") or {}
    overall_avg = review_trend.get("overall_avg")
    if isinstance(overall_avg, (int, float)):
        _add_item(
            "readability_loop",
            "Vòng khép kín độ dễ đọc theo đoạn (hành động -> kết quả -> cảm xúc)",
            weight=max(default_weight, 1.1),
            required=True,
            source="reader_signal.review_trend",
            verify_hint="Kiểm tra ngẫu nhiên 3 đoạn, đoạn nào cũng đủ vòng khép kín hành động - kết quả.",
        )

    genre = str(genre_profile.get("genre") or "").strip()
    if genre:
        _add_item(
            "genre_anchor_consistency",
            f"Tính nhất quán neo thể loại ({genre})",
            weight=max(default_weight, 1.1),
            required=True,
            source="genre_profile.genre",
            verify_hint="Xung đột chính giữ nhất quán với lời hứa cốt lõi của thể loại.",
        )

    if isinstance(strategy_card, dict) and strategy_card.get("enabled"):
        _add_item(
            "methodology_next_reason",
            "Phương pháp luận: động lực sang chương sau phải thuật lại được (ở cuối chương hoặc nửa sau đều được)",
            weight=default_weight,
            required=False,
            source="methodology.next_reason",
            verify_hint="Chắt lọc được một câu trả lời cho câu hỏi 'vì sao phải bấm đọc chương tiếp'.",
        )
        _add_item(
            "methodology_power_guard",
            "Phương pháp luận: vượt cấp và phá cục phải nêu rõ lý do cơ chế và cái giá",
            weight=default_weight,
            required=False,
            source="methodology.power_guard",
            verify_hint="Viết rõ ít nhất 1 lý do cơ chế và 1 cái giá.",
        )
        _add_item(
            "methodology_antagonist_pressure",
            "Phương pháp luận: hành động của phản diện đủ mục tiêu - thủ đoạn - cái giá",
            weight=default_weight,
            required=False,
            source="methodology.antagonist",
            verify_hint="Phản diện không phải công cụ đẩy tình tiết, phải có logic hành động giải thích được.",
        )

    for idx, text in enumerate(guidance_items, start=1):
        if len(items) >= max_items:
            break
        label = str(text).strip()
        if not label:
            continue
        _add_item(
            f"guidance_item_{idx}",
            label,
            weight=default_weight,
            required=False,
            source="writing_guidance.guidance_items",
            verify_hint="Sau khi viết xong có thể đối chiếu được đoạn tương ứng trong chính văn.",
        )

    fallback_items = [
        (
            "opening_conflict",
            "Trong 300 chữ mở đầu phải có kích hoạt xung đột",
            "Đoạn mở đầu xuất hiện mục tiêu và lực cản rõ ràng.",
        ),
        (
            "scene_goal_block",
            "Mục tiêu và lực cản trong cảnh phải rõ ràng",
            "Mỗi cảnh có ít nhất 1 mục tiêu kiểm chứng được.",
        ),
        (
            "ending_hook",
            "Cuối đoạn đặt móc câu và mở ra câu hỏi tiếp theo",
            "Phần kết xuất hiện vấn đề chưa giải hoặc bước hành động tiếp theo.",
        ),
    ]
    for item_id, label, verify_hint in fallback_items:
        if len(items) >= min_items or len(items) >= max_items:
            break
        _add_item(
            item_id,
            label,
            weight=default_weight,
            required=False,
            source="fallback",
            verify_hint=verify_hint,
        )

    return items[:max_items]


def is_checklist_item_completed(item: Dict[str, Any], reader_signal: Dict[str, Any]) -> bool:
    item_id = str(item.get("id") or "")
    if item_id in {"fix_low_score_range", "readability_loop"}:
        review_trend = reader_signal.get("review_trend") or {}
        overall = review_trend.get("overall_avg")
        return isinstance(overall, (int, float)) and float(overall) >= 75.0

    if item_id == "hook_diversification":
        hook_usage = reader_signal.get("hook_type_usage") or {}
        return len(hook_usage) >= 2

    if item_id == "coolpoint_combo":
        pattern_usage = reader_signal.get("pattern_usage") or {}
        return len(pattern_usage) >= 2

    if item_id == "genre_anchor_consistency":
        return True

    source = str(item.get("source") or "")
    if source.startswith("fallback"):
        return True

    if source.startswith("methodology."):
        # Các mục phương pháp luận hiện chỉ là gợi ý mềm, để quan sát và dẫn dắt, không trừ điểm.
        return True

    return False
