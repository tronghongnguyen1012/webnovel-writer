#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import uuid
from pathlib import Path

import pytest

from data_modules.story_system_engine import StorySystemEngine, StorySystemRoutingError
from reference_search import GENRE_CANONICAL


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def _make_local_tmp_path() -> Path:
    base_dir = Path(__file__).resolve().parents[4] / ".tmp_story_system_engine"
    base_dir.mkdir(exist_ok=True)
    tmp_dir = base_dir / f"case_{uuid.uuid4().hex}"
    tmp_dir.mkdir()
    return tmp_dir


def test_story_system_routes_explicit_genre_and_collects_anti_patterns():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn|từ hôn tát mặt",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn|phế vật nghịch tập",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM":"Nén cảm xúc trước, rồi mới bùng nổ trả thưởng.",
                "Tóm tắt cốt lõi":"Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "canonical_genre": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn|phế vật nghịch tập",
                "Tông truyện cốt lõi":"kìm nén tích lực rồi bùng nổ phản kích",
                "Chiến lược nhịp":"trước nén sau nổ, trong ba chương phải có cú phản đòn đầu tiên",
                "Độc điểm":"nhịp tát mặt không được thiếu nhát bồi cuối cùng|nhân vật phụ không được lấn át phần trả thưởng của nhân vật chính",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh",
                "Từ khóa mặc định":"từ hôn|tát mặt|phế vật nghịch tập",
            }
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
            }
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
            }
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
                "Skill áp dụng": "story-system",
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
                "Phân xử xung đột": "Điểm-sảng-và-nhịp-truyện > Môtíp-tình-tiết > Cách-viết-cảnh",
                "Tầng chèn contract": "CHAPTER_BRIEF.writing_guidance",
                "Anti-pattern":"dán nhãn cảm xúc|hành vi nhân vật thiếu logic",
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="huyền huyễn dòng từ hôn", genre=None, chapter=None)

    assert contract["master_setting"]["route"]["primary_genre"] == "huyền huyễn dòng từ hôn"
    assert contract["master_setting"]["master_constraints"]["core_tone"] == "kìm nén tích lực rồi bùng nổ phản kích"
    assert "Quy-tắc-đặt-tên" in contract["master_setting"]["route"]["recommended_base_tables"]
    assert {
        item["text"] for item in contract["anti_patterns"]
    } >= {
        "nhịp tát mặt không được thiếu nhát bồi cuối cùng",
        "nhân vật chính chưa kịp phản đòn đã bị nhân vật phụ ra tay thay",
        "kết màn tát mặt quá mềm, thiếu nhát bồi cảm xúc cho độc giả",
    }


def test_story_system_falls_back_to_explicit_genre():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-010",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"đời thường ngọt sủng",
                "Ý định và từ đồng nghĩa": "",
                "Thể loại áp dụng": "Ngôn tình hiện đại",
                "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện": "Ngôn tình hiện đại",
                "canonical_genre": "Ngôn tình hiện đại",
                "Tên gọi khác": "",
                "Tông truyện cốt lõi": "",
                "Chiến lược nhịp": "",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh",
                "Từ khóa mặc định": "",
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="nén một chút, sau bùng nổ", genre="Ngôn tình hiện đại", chapter=None)

    assert contract["master_setting"]["route"]["primary_genre"] == "Ngôn tình hiện đại"
    assert contract["master_setting"]["route"]["route_source"] == "explicit_genre_fallback"
    assert contract["master_setting"]["route"]["recommended_dynamic_tables"] == ["Môtíp-tình-tiết", "Điểm-sảng-và-nhịp-truyện", "Cách-viết-cảnh"]


def test_story_system_unmatched_genre_raises_routing_error():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn|từ hôn tát mặt",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn|phế vật nghịch tập",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "canonical_genre": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn",
                "Tông truyện cốt lõi": "",
                "Chiến lược nhịp": "",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên",
                "Bảng tra động": "Môtíp-tình-tiết",
                "Từ khóa mặc định": "",
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)

    with pytest.raises(StorySystemRoutingError) as exc:
        engine.build(query="trù thần cyber", genre="trù thần cyber", chapter=None)

    message = str(exc.value)
    assert "trù thần cyber" in message
    assert "không khớp dòng định tuyến nào" in message
    assert "huyền huyễn dòng từ hôn" not in message


def test_story_system_routes_chinese_rules_mystery_to_canonical_suspense():
    csv_dir = Path(__file__).resolve().parents[3] / "references" / "csv"

    contract = StorySystemEngine(csv_dir=csv_dir).build(
        query="Quy tắc quái đàm",
        genre="Quy tắc quái đàm",
        chapter=None,
    )

    route = contract["master_setting"]["route"]
    assert route["canonical_genre"] == "Huyền nghi"
    assert route["genre_filter"] == "Huyền nghi"
    assert route["route_source"] != "default_seed_fallback"


def test_story_system_routes_every_real_route_row():
    csv_dir = Path(__file__).resolve().parents[3] / "references" / "csv"
    engine = StorySystemEngine(csv_dir=csv_dir)
    route_rows = engine._load_csv_rows("Suy-luận-thể-loại-và-tông-truyện")

    assert route_rows
    for row in route_rows:
        aliases = (
            engine._split_multi_value(row.get("Từ khóa"))
            + engine._split_multi_value(row.get("Ý định và từ đồng nghĩa"))
            + engine._split_multi_value(row.get("Tên gọi khác"))
        )
        query = next((value for value in aliases if value), row.get("Thể loại/Dòng truyện") or row.get("canonical_genre") or "")
        contract = engine.build(query=query, genre=None, chapter=None)
        route = contract["master_setting"]["route"]

        canonical = route["canonical_genre"]
        assert canonical in GENRE_CANONICAL or canonical == "Tất cả"
        if canonical == "Tất cả":
            assert route["genre_filter"] == ""
        else:
            assert route["genre_filter"] == canonical
        assert route["route_source"] in {
            "keyword_or_alias_match",
            "explicit_genre_fallback",
            "inferred_genre_fallback",
        }


def test_story_system_rejects_english_explicit_genre_even_when_query_routes():
    csv_dir = Path(__file__).resolve().parents[3] / "references" / "csv"

    for query in ("rules-mystery", "Quy tắc quái đàm"):
        with pytest.raises(StorySystemRoutingError) as exc:
            StorySystemEngine(csv_dir=csv_dir).build(
                query=query,
                genre="rules-mystery",
                chapter=None,
            )

        message = str(exc.value)
        assert "rules-mystery" in message
        assert "Quy tắc quái đàm" in message
        assert "Sẽ không tạo .story-system contracts" in message


def test_route_output_includes_canonical_genre():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn|từ hôn tát mặt",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn|phế vật nghịch tập",
                "Thể loại áp dụng": "Huyền huyễn|Tiên hiệp",
                "Chỉ dẫn cho LLM":"Nén cảm xúc trước, rồi mới bùng nổ trả thưởng.",
                "Tóm tắt cốt lõi":"Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "canonical_genre": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn|phế vật nghịch tập",
                "Tông truyện cốt lõi":"kìm nén tích lực rồi bùng nổ phản kích",
                "Chiến lược nhịp":"trước nén sau nổ, trong ba chương phải có cú phản đòn đầu tiên",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh",
                "Từ khóa mặc định":"từ hôn|tát mặt|phế vật nghịch tập",
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    route = engine._route("dòng từ hôn hẹn ước ba năm","Huyền huyễn")

    assert route["meta"]["canonical_genre"] == "Huyền huyễn"
    assert route["meta"]["genre_filter"] == "Huyền huyễn"
    assert route["genre_filter"] == "Huyền huyễn"


def test_route_infers_canonical_genre_from_spaced_query():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn|Dòng từ hôn",
                "Ý định và từ đồng nghĩa": "",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "canonical_genre": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn",
                "Tông truyện cốt lõi":"nén trước bùng nổ sau",
                "Chiến lược nhịp": "",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên",
                "Bảng tra động": "Môtíp-tình-tiết",
                "Từ khóa mặc định": "",
            },
            {
                "Mã số": "GR-025",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa": "Nhiệm vụ xuyên nhanh|Hệ thống công lược",
                "Ý định và từ đồng nghĩa": "",
                "Thể loại áp dụng": "Xuyên nhanh",
                "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện": "Nhiệm vụ xuyên nhanh",
                "canonical_genre": "Xuyên nhanh",
                "Tên gọi khác": "Tiểu thế giới|Nhiệm vụ xuyên thế giới",
                "Tông truyện cốt lõi":"hướng nhiệm vụ",
                "Chiến lược nhịp": "",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Nhân-vật-và-quan-hệ",
                "Bảng tra động": "Môtíp-tình-tiết",
                "Từ khóa mặc định": "",
            },
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    route = engine._route("Xuyên nhanh nhiệm vụ Nguyên chủ", None)

    assert route["meta"]["primary_genre"] == "Nhiệm vụ xuyên nhanh"
    assert route["meta"]["canonical_genre"] == "Xuyên nhanh"
    assert route["meta"]["route_source"] == "inferred_genre_fallback"


def test_build_uses_canonical_genre_for_reasoning_lookup():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()

    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "story-system",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn|từ hôn tát mặt",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn|phế vật nghịch tập",
                "Thể loại áp dụng": "Huyền huyễn|Tiên hiệp",
                "Chỉ dẫn cho LLM":"Nén cảm xúc trước, rồi mới bùng nổ trả thưởng.",
                "Tóm tắt cốt lõi":"Huyền huyễn dòng từ hôn cần mở đầu bằng sỉ nhục và trả thưởng thật mạnh.",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "canonical_genre": "Huyền huyễn",
                "Tên gọi khác":"Dòng từ hôn|phế vật nghịch tập",
                "Tông truyện cốt lõi":"kìm nén tích lực rồi bùng nổ phản kích",
                "Chiến lược nhịp":"trước nén sau nổ, trong ba chương phải có cú phản đòn đầu tiên",
                "Độc điểm": "",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên",
                "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện",
                "Từ khóa mặc định":"từ hôn|tát mặt|phế vật nghịch tập",
            }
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
                "Skill áp dụng": "story-system",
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
                "Phân xử xung đột": "Môtíp-tình-tiết > Điểm-sảng-và-nhịp-truyện",
                "Tầng chèn contract": "CHAPTER_BRIEF.writing_guidance",
                "Anti-pattern":"dán nhãn cảm xúc|hành vi nhân vật thiếu logic",
            }
        ],
    )

    _write_csv(
        csv_dir / "Quy-tắc-đặt-tên.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Đối tượng đặt tên", "Độc điểm"],
        [
            {
                "Mã số": "NR-001",
                "Skill áp dụng": "write",
                "Phân loại": "nhân vật",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"Huyền huyễn|tên người",
                "Thể loại áp dụng": "Huyền huyễn",
                "Tóm tắt cốt lõi":"Tên người huyền huyễn cần giữ hình ảnh tu tiên.",
                "Đối tượng đặt tên":"tên nhân vật",
                "Độc điểm": "",
            }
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
            }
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
            }
        ],
    )

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="dòng từ hôn hẹn ước ba năm", genre=None, chapter=1)

    assert contract["master_setting"]["route"]["canonical_genre"] == "Huyền huyễn"
    assert contract["chapter_brief"]["reasoning"]["genre"] == "Huyền huyễn"


def test_chapter_focus_uses_directive_goal_not_dynamic_summary():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số":"GR-001","Skill áp dụng":"story-system","Phân loại":"định tuyến thể loại","Tầng":"bổ sung tri thức",
                "Từ khóa": "Tiên hiệp", "Ý định và từ đồng nghĩa": "", "Thể loại áp dụng": "Tiên hiệp", "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "", "Thể loại/Dòng truyện": "Tiên hiệp", "canonical_genre": "Tiên hiệp",
                "Tên gọi khác": "", "Tông truyện cốt lõi": "", "Chiến lược nhịp": "", "Độc điểm": "",
                "Bảng tra cơ bản": "", "Bảng tra động": "Cách-viết-cảnh", "Từ khóa mặc định": "",
            }
        ],
    )
    _write_csv(
        csv_dir / "Cách-viết-cảnh.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Độc điểm"],
        [
            {
                "Mã số":"SP-087","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"luận đạo","Thể loại áp dụng":"Tiên hiệp","Tóm tắt cốt lõi":"Sức căng của cảnh văn đấu đến từ việc quan điểm đánh trúng căn cơ tu hành.",
                "Độc điểm": "",
            }
        ],
    )

    contract = StorySystemEngine(csv_dir).build(
        query="Tiên hiệp",
        genre="Tiên hiệp",
        chapter=2,
        chapter_directive={"goal":"đối thoại bên giếng thu thập tình báo vay mượn"},
    )

    brief = contract["chapter_brief"]
    assert brief["chapter_directive"]["goal"] == "đối thoại bên giếng thu thập tình báo vay mượn"
    assert brief["override_allowed"]["chapter_focus"] == "đối thoại bên giếng thu thập tình báo vay mượn"


def test_chapter_focus_never_taken_from_dynamic_context_summary_for_placeholder_query():
    engine = StorySystemEngine(_make_local_tmp_path())
    focus = engine._suggest_chapter_focus("{Mục tiêu chương}", {})

    assert focus == ""


def test_story_system_reference_matching_prefers_chapter_keywords_with_same_priority():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số":"GR-001","Skill áp dụng":"story-system","Phân loại":"định tuyến thể loại","Tầng":"bổ sung tri thức",
                "Từ khóa": "Tiên hiệp", "Ý định và từ đồng nghĩa": "", "Thể loại áp dụng": "Tiên hiệp", "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "", "Thể loại/Dòng truyện": "Tiên hiệp", "canonical_genre": "Tiên hiệp",
                "Tên gọi khác": "", "Tông truyện cốt lõi": "", "Chiến lược nhịp": "", "Độc điểm": "",
                "Bảng tra cơ bản":"","Bảng tra động":"Cách-viết-cảnh","Từ khóa mặc định":"tông môn",
            }
        ],
    )
    _write_csv(
        csv_dir / "Cách-viết-cảnh.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Cảnh áp dụng", "Tóm tắt cốt lõi", "Độc điểm"],
        [
            {
                "Mã số":"SP-001","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"tông môn|luận đạo","Thể loại áp dụng":"Tiên hiệp","Cảnh áp dụng":"luận đạo",
                "Tóm tắt cốt lõi":"Luận đạo tông môn phải viết ra màn giao phong quan điểm.","Độc điểm":"",
            },
            {
                "Mã số":"FIN-001","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"giấy nợ|lãi suất|lãi kép|nợ","Thể loại áp dụng":"Tiên hiệp","Cảnh áp dụng":"điều tra vay mượn",
                "Tóm tắt cốt lõi":"Cảnh vay mượn phải viết rõ cạm bẫy trong điều khoản.","Độc điểm":"",
            },
        ],
    )

    contract = StorySystemEngine(csv_dir).build(
        query="nhìn thấu sự vô lý của điều khoản giấy nợ",
        genre="Tiên hiệp",
        chapter=1,
        chapter_directive={"goal":"nhìn thấu sự vô lý của điều khoản giấy nợ","key_entities": ["giấy nợ","lãi suất","lãi kép"]},
    )

    selected = contract["chapter_brief"]["dynamic_context"]
    assert selected[0]["Mã số"] == "FIN-001"


def test_story_system_reference_matching_combines_priority_and_chapter_keywords():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số":"GR-001","Skill áp dụng":"story-system","Phân loại":"định tuyến thể loại","Tầng":"bổ sung tri thức",
                "Từ khóa": "Tiên hiệp", "Ý định và từ đồng nghĩa": "", "Thể loại áp dụng": "Tiên hiệp", "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "", "Thể loại/Dòng truyện": "Tiên hiệp", "canonical_genre": "Tiên hiệp",
                "Tên gọi khác": "", "Tông truyện cốt lõi": "", "Chiến lược nhịp": "", "Độc điểm": "",
                "Bảng tra cơ bản":"","Bảng tra động":"Môtíp-tình-tiết|Cách-viết-cảnh","Từ khóa mặc định":"tông môn",
            }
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
                "Mã số":"RS-001","Skill áp dụng":"story-system","Phân loại":"phán quyết","Tầng":"tầng suy luận",
                "Từ khóa": "Tiên hiệp", "Ý định và từ đồng nghĩa": "", "Thể loại áp dụng": "Tiên hiệp", "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "", "Thể loại": "Tiên hiệp", "Ưu tiên văn phong": "",
                "Ưu tiên điểm sảng": "", "Chiến lược nhịp mặc định": "", "Trọng số độc điểm": "",
                "Phân xử xung đột": "Môtíp-tình-tiết > Cách-viết-cảnh", "Tầng chèn contract": "CHAPTER_BRIEF", "Anti-pattern": "",
            }
        ],
    )
    _write_csv(
        csv_dir / "Môtíp-tình-tiết.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Tên tình tiết", "Độc điểm"],
        [
            {
                "Mã số":"TR-001","Skill áp dụng":"write","Phân loại":"môtíp tình tiết","Tầng":"bổ sung tri thức",
                "Từ khóa":"tông môn|luận đạo","Thể loại áp dụng":"Tiên hiệp","Tóm tắt cốt lõi":"xung đột luận đạo tông môn.",
                "Tên tình tiết":"luận đạo","Độc điểm":"",
            }
        ],
    )
    _write_csv(
        csv_dir / "Cách-viết-cảnh.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Cảnh áp dụng", "Tóm tắt cốt lõi", "Độc điểm"],
        [
            {
                "Mã số":"FIN-001","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"giấy nợ|lãi suất|lãi kép|nợ","Thể loại áp dụng":"Tiên hiệp","Cảnh áp dụng":"điều tra vay mượn",
                "Tóm tắt cốt lõi":"Cảnh vay mượn phải viết rõ cạm bẫy trong điều khoản.","Độc điểm":"",
            }
        ],
    )

    contract = StorySystemEngine(csv_dir).build(
        query="nhìn thấu sự vô lý của điều khoản giấy nợ",
        genre="Tiên hiệp",
        chapter=1,
        chapter_directive={"goal":"nhìn thấu sự vô lý của điều khoản giấy nợ","key_entities": ["giấy nợ","lãi suất","lãi kép"]},
    )

    selected = contract["chapter_brief"]["dynamic_context"]
    assert [row["Mã số"] for row in selected[:2]] == ["FIN-001", "TR-001"]
    trace_by_id = {row["id"]: row for row in contract["chapter_brief"]["source_trace"]}
    assert trace_by_id["FIN-001"]["combined_rank_score"] > trace_by_id["TR-001"]["combined_rank_score"]


def test_story_system_composite_platform_genre_filters_dynamic_context():
    csv_dir = _make_local_tmp_path() / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "canonical_genre", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
        ],
        [
            {
                "Mã số":"GR-CITY","Skill áp dụng":"story-system","Phân loại":"định tuyến thể loại","Tầng":"bổ sung tri thức",
                "Từ khóa": "", "Ý định và từ đồng nghĩa": "", "Thể loại áp dụng": "Đô thị", "Chỉ dẫn cho LLM": "",
                "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "", "Thể loại/Dòng truyện": "Đô thị não động", "canonical_genre": "Đô thị",
                "Tên gọi khác": "", "Tông truyện cốt lõi": "", "Chiến lược nhịp": "", "Độc điểm": "",
                "Bảng tra cơ bản": "", "Bảng tra động": "Cách-viết-cảnh", "Từ khóa mặc định": "",
            }
        ],
    )
    _write_csv(
        csv_dir / "Cách-viết-cảnh.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Cảnh áp dụng", "Tóm tắt cốt lõi", "Độc điểm"],
        [
            {
                "Mã số":"FOOD-001","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"ẩm thực|cửa tiệm","Thể loại áp dụng":"Đô thị","Cảnh áp dụng":"quán ăn đêm",
                "Tóm tắt cốt lõi":"Cảnh ẩm thực đô thị phải viết ra hơi thở đời thường.","Độc điểm":"",
            },
            {
                "Mã số":"ELIXIR-001","Skill áp dụng":"write","Phân loại":"cảnh","Tầng":"bổ sung tri thức",
                "Từ khóa":"ẩm thực|đan dược","Thể loại áp dụng":"Tiên hiệp","Cảnh áp dụng":"luyện đan",
                "Tóm tắt cốt lõi":"Cảnh luyện đan tiên hiệp nhấn mạnh linh tài.","Độc điểm":"",
            },
        ],
    )

    contract = StorySystemEngine(csv_dir).build(
        query="ẩm thực cửa tiệm",
        genre="Đô thị não động,ẩm thực,Ngọt sủng",
        chapter=1,
    )

    route = contract["master_setting"]["route"]
    assert route["canonical_genre"] == "Đô thị"
    assert route["route_source"] == "explicit_genre_fallback"
    selected_ids = [row["Mã số"] for row in contract["chapter_brief"]["dynamic_context"]]
    assert selected_ids == ["FOOD-001"]
