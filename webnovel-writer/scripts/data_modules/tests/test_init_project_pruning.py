#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pytest
import json


def test_init_skips_dead_templates_and_empty_libraries_for_single_protagonist(tmp_path, monkeypatch):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"

    init_project_module.init_project(
        str(project_root),
        title="Sách thử nghiệm",
        genre="Tiên hiệp",
        protagonist_name="Lục Minh",
        protagonist_structure="một nhân vật chính+góc nhìn phụ",
        heroine_config="không nữ chính",
        target_chapters=50,
    )

    assert (project_root / "Thiết-lập" / "Hồ-sơ-nhân-vật-chính.md").is_file()
    assert not (project_root / "Thiết-lập" / "Nhóm-nhân-vật-chính.md").exists()
    assert not (project_root / "Thiết-lập" / "Hồ-sơ-nữ-chính.md").exists()
    assert not (project_root / "Thiết-lập" / "Bàn-tay-vàng.md").exists()
    assert not (project_root / "Thiết-lập" / "Thể-loại-kết-hợp-Logic-dung-hợp.md").exists()
    assert not (project_root / "Dàn-ý" / "Kế-hoạch-điểm-sảng.md").exists()
    assert not (project_root / "Thiết-lập" / "Kho-nhân-vật").exists()
    assert not (project_root / "Thiết-lập" / "Kho-vật-phẩm").exists()
    assert not (project_root / "Thiết-lập" / "Thiết-lập-khác").exists()


def test_init_master_outline_does_not_prefill_future_volume_rows(tmp_path, monkeypatch):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"

    init_project_module.init_project(
        str(project_root),
        title="Sách thử nghiệm",
        genre="Tiên hiệp",
        protagonist_name="Lục Minh",
        target_chapters=600,
    )

    summary = (project_root / "Dàn-ý" / "Tổng-cương.md").read_text(encoding="utf-8")
    assert "| 1 |" in summary
    assert "| 2 |" not in summary
    assert "| 20 |" not in summary


def test_init_generates_conditional_protagonist_group_and_heroine(tmp_path, monkeypatch):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"

    init_project_module.init_project(
        str(project_root),
        title="Sách thử nghiệm",
        genre="Tiên hiệp",
        protagonist_name="Lục Minh",
        protagonist_structure="hai nhân vật chính",
        heroine_config="một nữ chính",
        heroine_names="Tô Vân",
        target_chapters=50,
    )

    assert (project_root / "Thiết-lập" / "Nhóm-nhân-vật-chính.md").is_file()
    assert (project_root / "Thiết-lập" / "Hồ-sơ-nữ-chính.md").is_file()


def test_init_persists_canonical_genre_and_template_tags(tmp_path, monkeypatch):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"

    init_project_module.init_project(
        str(project_root),
        title="Sách thử nghiệm",
        genre="quy tắc quái đàm phong cách truyện ngắn Zhihu",
        protagonist_name="Lục Minh",
        target_chapters=50,
    )

    state = json.loads((project_root / ".webnovel" / "state.json").read_text(encoding="utf-8"))
    project_info = state["project_info"]
    assert project_info["genre"] == "Huyền nghi"
    assert project_info["genre_label"] == "quy tắc quái đàm phong cách truyện ngắn Zhihu"
    assert project_info["genre_tags"]["route"] == ["Quy tắc quái đàm"]
    assert project_info["genre_tags"]["format"] == ["Truyện ngắn kiểu Zhihu"]
    assert project_info["genre_tags"]["templates"] == ["Quy tắc quái đàm", "Truyện ngắn kiểu Zhihu"]

    worldview = (project_root / "Thiết-lập" / "Thế-giới-quan.md").read_text(encoding="utf-8")
    assert "Quy tắc quái đàm" in worldview
    assert "Truyện ngắn kiểu Zhihu" in worldview


def test_init_rejects_english_profile_key_before_writing_state(tmp_path, monkeypatch):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"

    with pytest.raises(SystemExit) as exc:
        init_project_module.init_project(
            str(project_root),
            title="Sách thử nghiệm",
            genre="rules-mystery",
            protagonist_name="Lục Minh",
            target_chapters=50,
        )

    message = str(exc.value)
    assert "rules-mystery" in message
    assert "Quy tắc quái đàm" in message
    assert not (project_root / ".webnovel" / "state.json").exists()


def test_init_preserves_corrupt_state_json_before_rebuilding(tmp_path, monkeypatch, capsys):
    import init_project as init_project_module

    monkeypatch.setattr(init_project_module, "is_git_available", lambda: False)
    project_root = tmp_path / "book"
    state_dir = project_root / ".webnovel"
    state_dir.mkdir(parents=True)
    corrupt_text = '{"project_info": '
    (state_dir / "state.json").write_text(corrupt_text, encoding="utf-8")

    init_project_module.init_project(
        str(project_root),
        title="Sách thử nghiệm",
        genre="Tiên hiệp",
        protagonist_name="Lục Minh",
        target_chapters=50,
    )

    corrupt_copies = sorted(state_dir.glob("state.corrupt_*.json"))
    assert len(corrupt_copies) == 1
    assert corrupt_copies[0].read_text(encoding="utf-8") == corrupt_text
    assert "state.json gốc đã hỏng" in capsys.readouterr().out
