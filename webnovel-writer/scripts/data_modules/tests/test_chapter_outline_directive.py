#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json

from chapter_outline_loader import load_chapter_execution_directive


def test_load_chapter_execution_directive_from_volume_outline(tmp_path):
    outline_dir = tmp_path / "Dàn-ý"
    outline_dir.mkdir()
    (tmp_path / ".webnovel").mkdir()
    (tmp_path / ".webnovel" / "state.json").write_text(
        json.dumps({"progress": {"volumes_planned": [{"volume": 1, "chapters_range": "1-50"}]}}),
        encoding="utf-8",
    )
    (outline_dir / "Quyển-1-Dàn-ý-chi-tiết.md").write_text(
        "\n".join(
            [
                "### Chương 1: Nợ từ trên trời rơi xuống",
                "- Mục tiêu: làm rõ sự vô lý của điều khoản giấy nợ",
                "- Trở lực: tạp dịch không được tùy ý rời tông môn",
                "- Cái giá: để lộ mình biết xem sổ sách",
                "- Mốc thời gian: D-Day sáng sớm",
                "- Khoảng thời gian trong chương: một nén nhang",
                "- Trạng thái đếm ngược: trả nợ trong ba ngày",
                "- Strand: điều tra nợ nần",
                "- Tầng phản diện：tiểu phản diện",
                "- Thực thể then chốt: Lục Minh, giấy nợ, lãi suất",
                "- CBN: tỉnh lại phát hiện món nợ",
                "- CPNs: kiểm tra giấy nợ; phát hiện bẫy lãi kép",
                "- CEN: quyết định ra bên giếng dò hỏi",
                "- Nút bắt buộc phải chạm: số tiền trên giấy nợ; cách tính lãi kép",
                "- Vùng cấm của chương: không được rời tông môn; không được lật bài sớm",
                "- Câu hỏi mở cuối chương: Ai đã sửa giấy nợ?",
                "- Loại móc câu: móc câu thông tin",
                "- Độ mạnh móc câu: trung bình",
                "",
                "### Chương 2: Lời đồn bên giếng",
                "- Mục tiêu: dò hỏi lai lịch chủ nợ",
            ]
        ),
        encoding="utf-8",
    )

    directive = load_chapter_execution_directive(tmp_path, 1)

    assert directive["goal"] == "làm rõ sự vô lý của điều khoản giấy nợ"
    assert directive["time_anchor"] == "D-Day sáng sớm"
    assert directive["chapter_span"] == "một nén nhang"
    assert directive["countdown"] == "trả nợ trong ba ngày"
    assert directive["cpns"] == ["kiểm tra giấy nợ","phát hiện bẫy lãi kép"]
    assert "không được rời tông môn" in directive["forbidden_zones"]
    assert "giấy nợ" in directive["key_entities"]
    assert directive["chapter_end_open_question"] == "Ai đã sửa giấy nợ?"
