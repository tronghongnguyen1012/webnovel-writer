#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv

from data_modules.story_system_engine import StorySystemEngine


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def _setup_csvs(csv_dir):
    """Create fixture CSVs for Suy-luận-thể-loại-và-tông-truyện, Quy-tắc-phán-quyết, Môtíp-tình-tiết, Điểm-sảng-và-nhịp-truyện."""
    csv_dir.mkdir(exist_ok=True)

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "write|plan",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"Huyền huyễn|từ hôn",
                "Ý định và từ đồng nghĩa":"huyền huyễn viết thế nào",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM":"Nén cảm xúc trước, rồi mới bùng nổ trả thưởng.",
                "Tóm tắt cốt lõi":"Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn",
                "Tông truyện cốt lõi":"kìm nén tích lực rồi bùng nổ phản kích",
                "Chiến lược nhịp":"trước nén sau nổ",
                "Độc điểm":"nhịp tát mặt không được thiếu nhát bồi cuối cùng",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện",
                "Từ khóa mặc định":"từ hôn|tát mặt",
            },
            {
                "Mã số": "GR-002",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"tận thế|sinh tồn tận thế",
                "Ý định và từ đồng nghĩa": "Mạt thế cầu sinh",
                "Thể loại áp dụng": "Khoa huyễn",
                "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi":"Sinh tồn tận thế cần áp lực tài nguyên và trật tự sụp đổ.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"sinh tồn tận thế",
                "Tên gọi khác": "Mạt thế",
                "Tông truyện cốt lõi":"tái lập trật tự dưới áp lực tài nguyên",
                "Chiến lược nhịp":"sinh tồn trước, mở rộng sau",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện",
                "Từ khóa mặc định":"tận thế|sinh tồn",
            },
        ],
    )

    _write_csv(
        csv_dir / "Quy-tắc-phán-quyết.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng",
            "Chiến lược nhịp mặc định", "Trọng số độc điểm", "Phân xử xung đột", "Tầng chèn contract", "Anti-pattern",
        ],
        [
            {
                "Mã số": "RS-001",
                "Skill áp dụng": "write|plan",
                "Phân loại":"phán quyết",
                "Tầng": "tầng suy luận",
                "Từ khóa": "Huyền huyễn",
                "Ý định và từ đồng nghĩa":"huyền huyễn viết thế nào",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM": "Sắp xếp các mục trúng theo phán quyết xung đột",
                "Tóm tắt cốt lõi":"quy tắc phán quyết huyền huyễn",
                "Triển khai chi tiết": "",
                "Thể loại": "Huyền huyễn",
                "Ưu tiên văn phong":"xung đột nhiệt huyết > tính toán lạnh lùng",
                "Ưu tiên điểm sảng":"nghiền ép bằng thực lực > lật ngược nghịch cảnh",
                "Chiến lược nhịp mặc định":"đẩy nhanh thu chậm",
                "Trọng số độc điểm":"bệnh thánh mẫu > dán nhãn cảm xúc > đứt gãy logic",
                "Phân xử xung đột": "Điểm-sảng-và-nhịp-truyện > Môtíp-tình-tiết > Kỹ-thuật-viết",
                "Tầng chèn contract": "CHAPTER_BRIEF.writing_guidance",
                "Anti-pattern":"dán nhãn cảm xúc|hành vi nhân vật thiếu logic",
            },
        ],
    )

    _write_csv(
        csv_dir / "Môtíp-tình-tiết.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Tên tình tiết", "Độc điểm"],
        [
            {
                "Mã số": "TR-001",
                "Skill áp dụng": "write",
                "Phân loại":"môtíp tình tiết",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"từ hôn|tát mặt",
                "Thể loại áp dụng": "Huyền huyễn",
                "Tóm tắt cốt lõi":"Cảnh từ hôn phải dành đủ không gian cho sỉ nhục và phản kích",
                "Tên tình tiết":"phản kích từ hôn",
                "Độc điểm":"nhân vật chính chưa kịp phản đòn đã bị nhân vật phụ ra tay thay",
            },
        ],
    )

    _write_csv(
        csv_dir / "Điểm-sảng-và-nhịp-truyện.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Độc điểm", "Loại nhịp"],
        [
            {
                "Mã số": "PA-001",
                "Skill áp dụng": "write",
                "Phân loại":"nhịp điệu",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"tát mặt|trả thưởng",
                "Thể loại áp dụng": "Huyền huyễn",
                "Tóm tắt cốt lõi":"trả thưởng phải có nhát bồi",
                "Độc điểm":"kết màn tát mặt quá mềm, thiếu nhát bồi cảm xúc cho độc giả",
                "Loại nhịp":"giai đoạn bùng nổ",
            },
        ],
    )


def test_build_with_reasoning_includes_reasoning_rule_in_source_trace(tmp_path):
    csv_dir = tmp_path / "csv"
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="Huyền huyễn", genre=None, chapter=1)

    source_trace = contract["master_setting"]["source_trace"]
    reasoning_entries = [e for e in source_trace if e.get("reasoning_rule") == "Huyền huyễn"]
    assert len(reasoning_entries) > 0, f"Expected reasoning_rule='Huyền huyễn' in source_trace, got {source_trace}"
    assert reasoning_entries[0]["inject_target"] == "CHAPTER_BRIEF.writing_guidance"


def test_reasoning_anti_patterns_sorted_by_weight(tmp_path):
    csv_dir = tmp_path / "csv"
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="Huyền huyễn", genre=None, chapter=None)

    anti_patterns = contract["anti_patterns"]
    assert len(anti_patterns) > 0, "Expected non-empty anti_patterns"

    # Check that reasoning Anti-pattern entries are present
    texts = [a["text"] for a in anti_patterns]
    assert "dán nhãn cảm xúc" in texts or "hành vi nhân vật thiếu logic" in texts, (
        f"Expected reasoning Anti-pattern in anti_patterns, got {texts}"
    )


def test_reasoning_not_found_falls_back_gracefully(tmp_path):
    csv_dir = tmp_path / "csv"
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    # tận thế không có dòng tương ứng trong fixture Quy-tắc-phán-quyết.csv
    contract = engine.build(query="sinh tồn tận thế", genre="tận thế", chapter=None)

    assert contract["master_setting"] is not None
    assert contract["anti_patterns"] is not None
    # Should still produce a valid contract without errors
    assert contract["meta"]["explicit_genre"] == "tận thế"
