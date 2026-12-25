#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import json
import sys

import pytest


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def test_story_system_persist_writes_master_chapter_and_anti_patterns(tmp_path, monkeypatch):
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _write_csv(
        csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv",
        [
            "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
            "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
            "Chiến lược nhịp","cấm kỵ bắt buộc/Độc điểm","Bảng tra cơ bản","Bảng tra động","Từ khóa mặc định",
        ],
        [
            {
                "Mã số": "GR-001",
                "Skill áp dụng": "write",
                "Phân loại":"định tuyến thể loại",
                "Tầng": "bổ sung tri thức",
                "Từ khóa":"huyền huyễn dòng từ hôn",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn",
                "Thể loại áp dụng": "Huyền huyễn",
                "Chỉ dẫn cho LLM":"nén trước bùng nổ sau",
                "Tóm tắt cốt lõi":"mở đầu bằng từ hôn",
                "Triển khai chi tiết": "",
                "Thể loại/Dòng truyện":"huyền huyễn dòng từ hôn",
                "Tên gọi khác":"Dòng từ hôn",
                "Tông truyện cốt lõi":"nén trước bùng nổ sau",
                "Chiến lược nhịp":"phản đòn trong ba chương",
                "cấm kỵ bắt buộc/Độc điểm":"tát mặt không được kết mềm",
                "Bảng tra cơ bản": "Quy-tắc-đặt-tên",
                "Bảng tra động": "Môtíp-tình-tiết",
                "Từ khóa mặc định":"từ hôn|tát mặt",
            }
        ],
    )
    _write_csv(csv_dir / "Quy-tắc-đặt-tên.csv", ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"], [])
    _write_csv(csv_dir / "Môtíp-tình-tiết.csv", ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Cách viết cần tránh"], [])

    from story_system import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "story_system",
            "huyền huyễn dòng từ hôn",
            "--project-root",
            str(project_root),
            "--chapter",
            "1",
            "--persist",
            "--csv-dir",
            str(csv_dir),
            "--format",
            "both",
        ],
    )
    main()

    story_root = project_root / ".story-system"
    assert (story_root / "MASTER_SETTING.json").is_file()
    assert (story_root / "MASTER_SETTING.md").is_file()
    assert (story_root / "anti_patterns.json").is_file()
    assert (story_root / "chapters" / "chapter_001.json").is_file()
    assert (story_root / "chapters" / "chapter_001.md").is_file()

    payload = json.loads((story_root / "MASTER_SETTING.json").read_text(encoding="utf-8"))
    assert payload["route"]["primary_genre"] == "huyền huyễn dòng từ hôn"


def test_markdown_writer_preserves_manual_notes_outside_markers(tmp_path):
    from data_modules.story_contracts import write_marked_markdown

    target = tmp_path / "MASTER_SETTING.md"
    target.write_text(
        "# ghi chú thủ công\nchú thích thủ công\n<!-- STORY-SYSTEM:BEGIN -->\nnội dung cũ\n<!-- STORY-SYSTEM:END -->\n",
        encoding="utf-8",
    )

    write_marked_markdown(target,"## Auto\nnội dung mới\n")

    text = target.read_text(encoding="utf-8")
    assert "# ghi chú thủ công" in text
    assert "chú thích thủ công" in text
    assert "## Auto" in text
    assert "nội dung cũ" not in text


def test_story_system_default_csv_dir_routes_real_genre_seed(tmp_path, monkeypatch, capsys):
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    from story_system import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "story_system",
            "huyền huyễn dòng từ hôn",
            "--project-root",
            str(project_root),
            "--format",
            "json",
        ],
    )
    main()

    payload = json.loads(capsys.readouterr().out)
    assert payload["master_setting"]["route"]["primary_genre"] == "Huyền huyễn từ hôn"
    assert payload["master_setting"]["route"]["route_source"] != "empty_csv_fallback"


def test_story_system_warns_on_placeholder_query(tmp_path, monkeypatch, capsys):
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _write_csv(csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv", ["Mã số", "Từ khóa"], [])

    from story_system import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "story_system",
            "{Mục tiêu chương}",
            "--project-root",
            str(project_root),
            "--chapter",
            "1",
            "--csv-dir",
            str(csv_dir),
            "--format",
            "json",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2

    captured = capsys.readouterr()
    assert "placeholder" in captured.err
    assert "Không thể khớp tuyến thể loại story-system" in captured.err


def test_story_system_persist_unroutable_exits_without_contracts(tmp_path, monkeypatch, capsys):
    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True, exist_ok=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")

    csv_dir = tmp_path / "csv"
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
                "Từ khóa":"huyền huyễn dòng từ hôn",
                "Ý định và từ đồng nghĩa":"Dòng từ hôn",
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

    from story_system import main

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "story_system",
            "rules-mystery",
            "--genre",
            "rules-mystery",
            "--project-root",
            str(project_root),
            "--persist",
            "--csv-dir",
            str(csv_dir),
            "--format",
            "json",
        ],
    )
    with pytest.raises(SystemExit) as exc:
        main()

    assert exc.value.code == 2
    captured = capsys.readouterr()
    assert "rules-mystery" in captured.err
    assert "Quy tắc quái đàm" in captured.err
    assert not (project_root / ".story-system").exists()
