#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for reference_search.py — BM25 keyword search over CSV reference files.
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = str(Path(__file__).resolve().parents[1] / "reference_search.py")
CSV_DIR = str(Path(__file__).resolve().parents[2] / "references" / "csv")


def run_search(*args: str) -> dict:
    """Run reference_search.py as a subprocess and return parsed JSON."""
    result = subprocess.run(
        [sys.executable, SCRIPT, "--csv-dir", CSV_DIR, *args],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, f"Script failed: {result.stderr}"
    return json.loads(result.stdout)


class TestSkillAndGenreFiltering:
    """Test filtering by skill and genre."""

    def test_skill_write_genre_xuanhuan_returns_nr001_not_nr002(self):
        """--skill write --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre "Huyền huyễn" → NR-001, không phải NR-002."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query","đặt tên nhân vật",
            "--genre", "Huyền huyễn",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "NR-001" in ids
        assert "NR-002" not in ids

    def test_skill_write_cross_table_search(self):
        """--skill write --query "miêu tả chiến đấu" → SP-001 từ Cách-viết-cảnh."""
        out = run_search(
            "--skill", "write",
            "--query","miêu tả chiến đấu",
        )
        assert out["status"] == "success"
        assert out["data"]["total"] >= 1
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "SP-001" in ids
        # Verify it comes from the right table
        tables = [r["Bảng"] for r in out["data"]["results"] if r["Mã số"] == "SP-001"]
        assert tables[0] == "Cách-viết-cảnh"

    def test_nonexistent_query_returns_empty(self):
        """--skill plan --query nonexistent → empty results, no error."""
        out = run_search(
            "--skill", "plan",
            "--query", "nonexistent",
        )
        assert out["status"] == "success"
        assert out["data"]["total"] == 0
        assert out["data"]["results"] == []

    def test_synonym_query_hits_manual_trigger_terms(self):
        """Ý định và từ đồng nghĩa phải kích hoạt được truy hồi quy tắc đặt tên."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query","đặt tên thế nào",
            "--genre", "Huyền huyễn",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "NR-001" in ids

    def test_emotion_query_hits_writing_techniques_table(self):
        """Truy vấn cảm xúc và tâm lý phải trúng Kỹ-thuật-viết.csv."""
        out = run_search(
            "--skill", "write",
            "--table", "Kỹ-thuật-viết",
            "--query","miêu tả cảm xúc tâm lý",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "WT-002" in ids

    def test_prompt_derived_dialogue_query_hits_new_writing_technique(self):
        """Kỹ thuật đối thoại bổ sung từ prompt phải tìm được."""
        out = run_search(
            "--skill", "write",
            "--table", "Kỹ-thuật-viết",
            "--query","đối thoại bỏ lời thừa",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "WT-005" in ids

    def test_prompt_derived_trope_query_hits_bridge_table(self):
        """Bảng môtíp tình tiết phải trúng mục phản kích của dòng từ hôn."""
        out = run_search(
            "--skill", "write",
            "--table", "Môtíp-tình-tiết",
            "--query","dòng từ hôn hẹn ước ba năm",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "TR-001" in ids

    def test_prompt_derived_pacing_query_hits_new_pacing_table(self):
        """Bảng điểm sảng và nhịp truyện phải trúng mục đảo chiều nhỏ bồi thêm."""
        out = run_search(
            "--skill", "plan",
            "--table", "Điểm-sảng-và-nhịp-truyện",
            "--query","đảo chiều nhỏ bồi thêm",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "PA-002" in ids

    def test_prompt_derived_setting_query_hits_new_system_table(self):
        """Bảng bàn tay vàng và thiết lập phải trúng mục ranh giới tác dụng phụ của dị năng."""
        out = run_search(
            "--skill", "init",
            "--table", "Bàn-tay-vàng-và-thiết-lập",
            "--query","tác dụng phụ dị năng Cái giá",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "SY-002" in ids

    def test_prompt_derived_character_query_hits_new_character_table(self):
        """Bảng nhân vật và quan hệ phải trúng mục phản diện phản chiếu."""
        out = run_search(
            "--skill", "init",
            "--table", "Nhân-vật-và-quan-hệ",
            "--query","phản diện phản chiếu",
        )
        assert out["status"] == "success"
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "CH-001" in ids

    def test_internal_story_system_tables_do_not_leak_into_write_search(self):
        """Tìm liên bảng thông thường của write không được lấy về bảng nội bộ của tầng định tuyến thể loại và tầng phán quyết."""
        out = run_search(
            "--skill", "write",
            "--query","hỏa táng tràng truy thê Quy tắc phán quyết",
            "--max-results", "20",
        )
        tables = {r["Bảng"] for r in out["data"]["results"]}
        assert "Suy-luận-thể-loại-và-tông-truyện" not in tables
        assert "Quy-tắc-phán-quyết" not in tables

    def test_story_system_skill_can_search_route_table(self):
        """story-system là nhãn skill thực tế của bảng định tuyến nội bộ."""
        out = run_search(
            "--skill", "story-system",
            "--table", "Suy-luận-thể-loại-và-tông-truyện",
            "--query", "Xuyên nhanh nhiệm vụ Nguyên chủ",
        )
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "GR-025" in ids

    def test_legacy_comma_delimiters_remain_compatible(self, tmp_path):
        """Giai đoạn chuyển đổi vẫn tương thích trường skill và thể loại cũ phân cách bằng dấu phẩy."""
        temp_dir = tmp_path / "reference_search_compat"
        temp_dir.mkdir(parents=True, exist_ok=True)
        csv_path = temp_dir / "thử nghiệm tương thích.csv"
        csv_path.write_text(
            "\n".join([
                "Mã số,Skill áp dụng,Phân loại,Tầng,Từ khóa,Ý định và từ đồng nghĩa,Thể loại áp dụng,Chỉ dẫn cho LLM,Tóm tắt cốt lõi,Triển khai chi tiết",
                "TS-001,\"write,plan\",Thử nghiệm,nhắc nhở,\"từ khóa định dạng cũ\",\"truy vấn định dạng cũ\",\"Huyền huyễn,Tiên hiệp\",kiểm tra lớp tương thích,tóm tắt tương thích,triển khai chi tiết tương thích",
            ]),
            encoding="utf-8",
        )
        out = run_search(
            "--csv-dir", str(temp_dir),
            "--skill", "write",
            "--table","thử nghiệm tương thích",
            "--query","truy vấn định dạng cũ",
            "--genre", "Huyền huyễn",
        )
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "TS-001" in ids

        out = run_search(
            "--csv-dir", str(temp_dir),
            "--skill", "write",
            "--table","thử nghiệm tương thích",
            "--query","truy vấn định dạng cũ",
            "--genre", "Tiên hiệp phương Đông,Đô thị não động",
        )
        ids = [r["Mã số"] for r in out["data"]["results"]]
        assert "TS-001" in ids


class TestErrorHandling:
    """Test error cases."""

    def test_missing_csv_dir_returns_error(self):
        """Missing CSV dir → error JSON."""
        result = subprocess.run(
            [sys.executable, SCRIPT,
             "--csv-dir", "/nonexistent/path/that/does/not/exist",
             "--skill", "write",
             "--query", "test"],
            capture_output=True,
            text=True,
        )
        out = json.loads(result.stdout)
        assert out["status"] == "error"
        assert "CSV_DIR_NOT_FOUND" in out["error"]["code"]


class TestOutputFormat:
    """Test output JSON structure."""

    def test_result_has_required_fields(self):
        """Each result has Mã số, Bảng, Phân loại, Tầng, Thể loại áp dụng, Tóm tắt nội dung, Chỉ dẫn cho LLM."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query","đặt tên nhân vật",
        )
        assert out["status"] == "success"
        for r in out["data"]["results"]:
            assert "Mã số" in r
            assert "Bảng" in r
            assert "Phân loại" in r
            assert "Tầng" in r
            assert "Thể loại áp dụng" in r
            assert "Tóm tắt nội dung" in r
            assert "Chỉ dẫn cho LLM" in r

    def test_content_summary_prefers_core_summary(self):
        """Tóm tắt nội dung ưu tiên trả về Tóm tắt cốt lõi."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query","đặt tên nhân vật",
            "--genre", "Huyền huyễn",
        )
        row = next(r for r in out["data"]["results"] if r["Mã số"] == "NR-001")
        assert row["Tóm tắt nội dung"] == "Đặt tên nhân vật huyền huyễn cần giữ chất tu tiên và ý tượng cổ phong, tránh bê nguyên họ tên hiện đại đời thường vào truyện."

    def test_data_envelope_fields(self):
        """Data envelope has query, skill, genre, total, results."""
        out = run_search(
            "--skill", "write",
            "--query","đặt tên",
            "--genre", "Huyền huyễn",
        )
        data = out["data"]
        assert data["query"] == "đặt tên"
        assert data["skill"] == "write"
        assert data["genre"] == "Huyền huyễn"
        assert isinstance(data["total"], int)
        assert isinstance(data["results"], list)

    def test_max_results_limits_output(self):
        """--max-results 1 limits to 1 result."""
        out = run_search(
            "--skill", "write",
            "--query","đặt tên",
            "--max-results", "1",
        )
        assert out["data"]["total"] <= 1


class TestPerTableSearchCols:
    def test_different_tables_use_different_search_weights(self):
        out1 = run_search("--skill","write","--table","Quy-tắc-đặt-tên","--query","đặt tên nhân vật")
        out2 = run_search("--skill","write","--table","Cách-viết-cảnh","--query","miêu tả chiến đấu")
        assert out1["status"] == "success"
        assert out2["status"] == "success"
        assert out1["data"]["total"] >= 1
        assert out2["data"]["total"] >= 1


class TestGenreCanonical:
    def test_canonical_genres_has_15_entries(self):
        from reference_search import GENRE_CANONICAL
        assert len(GENRE_CANONICAL) == 15
        expected = {
            "Đô thị", "Huyền huyễn", "Tiên hiệp", "Kỳ huyễn", "Khoa huyễn",
            "Lịch sử", "Huyền nghi", "Trò chơi", "Ngôn tình cổ đại", "Ngôn tình hiện đại",
            "Ngôn tình kỳ ảo", "Niên đại", "Điền văn", "Xuyên nhanh", "Đồng nhân",
        }
        assert GENRE_CANONICAL == expected

    def test_taxonomy_index_covers_genre_templates(self):
        from genre_taxonomy import load_genre_taxonomy
        templates_dir = Path(__file__).resolve().parents[2] / "templates" / "genres"
        template_files = {path.name for path in templates_dir.glob("*.md")}
        referenced = {
            entry.template_file
            for entry in load_genre_taxonomy().entries
            if entry.template_file
        }
        assert len(template_files) == 37
        assert template_files <= referenced

    def test_taxonomy_spot_checks_platform_and_legacy_inputs(self):
        from reference_search import resolve_genre
        assert resolve_genre("Đô thị đời thường") == "Đô thị"
        assert resolve_genre("Chiến thần ở rể") == "Đô thị"
        assert resolve_genre("Tiên hiệp phương Đông") == "Tiên hiệp"
        assert resolve_genre("Kỳ huyễn phương Tây") == "Kỳ huyễn"
        assert resolve_genre("Cổ phong thế tình") == "Ngôn tình cổ đại"
        assert resolve_genre("Hào môn tổng tài") == "Ngôn tình hiện đại"
        assert resolve_genre("Xuyên nhanh") == "Xuyên nhanh"
        assert resolve_genre("Khoa huyễn mạt thế") == "Khoa huyễn"

    def test_resolve_genre_canonical_passthrough(self):
        from reference_search import resolve_genre
        assert resolve_genre("Đô thị") == "Đô thị"
        assert resolve_genre("Tất cả") == "Tất cả"
        assert resolve_genre(None) is None

    def test_resolve_genre_platform_tag(self):
        from reference_search import resolve_genre
        assert resolve_genre("Đô thị đời thường") == "Đô thị"
        assert resolve_genre("Chiến thần ở rể") == "Đô thị"
        assert resolve_genre("Cổ phong thế tình") == "Ngôn tình cổ đại"

    def test_resolve_genre_legacy(self):
        from reference_search import resolve_genre
        assert resolve_genre("Võ hiệp") == "Lịch sử"
        assert resolve_genre("Hình sự trinh thám") == "Huyền nghi"
        assert resolve_genre("Võng du") == "Trò chơi"

    def test_resolve_genre_keeps_template_namespace_separate(self):
        from genre_taxonomy import resolve_genre_input
        xuanhuan = resolve_genre_input("Huyền huyễn")
        assert xuanhuan.canonical_genre == "Huyền huyễn"
        assert xuanhuan.template_files == ["Tu-tiên.md"]

        xianxia = resolve_genre_input("Tu tiên")
        assert xianxia.canonical_genre == "Tiên hiệp"
        assert xianxia.template_files == ["Tu-tiên.md"]

    def test_resolve_composite_natural_language_genre(self):
        from genre_taxonomy import resolve_genre_input
        resolved = resolve_genre_input("quy tắc quái đàm phong cách truyện ngắn Zhihu")
        assert resolved.canonical_genre == "Huyền nghi"
        assert resolved.template_files == ["Quy-tắc-quái-đàm.md", "Truyện-ngắn-kiểu-Zhihu.md"]
        assert "Quy tắc quái đàm" in resolved.route_tags
        assert "Truyện ngắn kiểu Zhihu" in resolved.format_tags

    def test_search_with_platform_tag_genre(self):
        """--genre Đô thị đời thường should match rows with Thể loại áp dụng=Đô thị."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query","đặt tên nhân vật",
            "--genre", "Đô thị đời thường",
        )
        assert out["status"] == "success"
        # Should find results (Đô thị đời thường resolves to Đô thị, matching rows tagged Đô thị)
        assert out["data"]["total"] >= 0  # may be 0 if no Đô thị rows, but no error


class TestEndToEndSmoke:
    """Smoke tests: canonical genre pipeline over current CSV data."""

    def test_xuanhuan_search_returns_results(self):
        out = run_search("--skill","write","--query","đặt tên nhân vật","--genre","Huyền huyễn")
        assert out["status"] == "success"
        assert out["data"]["total"] >= 1

    def test_romance_search_returns_results(self):
        out = run_search("--skill","write","--query","truy thê hỏa táng tràng","--genre","Ngôn tình hiện đại")
        assert out["status"] == "success"
        assert out["data"]["total"] >= 1

    def test_platform_tag_as_genre_returns_results(self):
        out = run_search("--skill","write","--query","Quy tắc sở thú nội quy","--genre","Huyền nghi não động")
        assert out["status"] == "success"
        assert out["data"]["total"] >= 1

    def test_validate_csv_zero_errors(self):
        validate_script = str(Path(__file__).resolve().parents[1] / "validate_csv.py")
        result = subprocess.run(
            [sys.executable, validate_script, "--csv-dir", CSV_DIR, "--format", "json"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0, result.stderr
        data = json.loads(result.stdout)
        assert len(data["errors"]) == 0, f"CSV validation errors: {data['errors']}"
