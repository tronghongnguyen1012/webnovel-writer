#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import sys
from pathlib import Path

import pytest


def _ensure_scripts_on_path() -> None:
    scripts_dir = Path(__file__).resolve().parents[2]
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))


def _write_project(project_root: Path) -> None:
    outline_dir = project_root / "Dàn-ý"
    outline_dir.mkdir(parents=True)
    (outline_dir / "Tổng-cương.md").write_text(
        "\n".join(
            [
                "# Tổng-cương",
                "",
                "## Phân chia quyển",
                "| Số quyển | Tên quyển | Phạm vi chương | Xung đột cốt lõi | Cao trào cuối quyển |",
                "|------|------|----------|----------|----------|",
                "| 1 | nợ Diêm Vương | Chương 1-50 | điều tra vụ ép nợ | chân tướng khế ước nợ lộ diện |",
                "",
                "## Bảng phục bút",
                "| Nội dung phục bút | Chương cài | Chương thu hồi | Tầng |",
                "|----------|--------|--------|------|",
                "| phục bút cũ | Chương 1 | | cấp quyển |",
                "",
            ]
        ),
        encoding="utf-8",
    )
    for name in ("Quyển-1-Bảng-tiết-tấu.md", "Quyển-1-Dòng-thời-gian.md", "Quyển-1-Dàn-ý-chi-tiết.md"):
        (outline_dir / name).write_text(f"# {name}\nnội dung hợp lệ\n", encoding="utf-8")


def _write_writeback(project_root: Path, *, include_free_text: bool = False) -> Path:
    payload = {
        "next_volume_anchor": {
            "volume": 2,
            "volume_name":"sổ sách Hắc Thủy",
            "core_conflict":"truy tra mạch nợ phía sau cuốn sổ Hắc Thủy",
            "volume_end_climax":"chủ nhân cuốn sổ hiện thân tại đại hội tông môn",
        },
        "foreshadow_writeback": [
            {
                "content":"dấu đỏ ở mặt sau khế ước nợ vẫn chưa được giải thích",
                "buried_chapter": "Chương 12",
                "payoff_chapter": "",
                "level":"cấp quyển",
            }
        ],
        "open_loop_writeback": [
            {"content":"thân phận Tô Vân và nguồn gốc nợ Diêm Vương vẫn chưa khép lại"}
        ],
    }
    if include_free_text:
        payload["notes"] = "văn bản tự do nhắc tới một kẻ giấu mặt không được phép thêm vào"
    path = project_root / "Dàn-ý" / "Quyển-1-Ghi-ngược-tổng-cương.json"
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def test_next_volume_anchor_writeback(tmp_path):
    _ensure_scripts_on_path()
    from update_master_outline import sync_master_outline

    _write_project(tmp_path)
    _write_writeback(tmp_path)

    result = sync_master_outline(tmp_path, 1)

    summary = (tmp_path / "Dàn-ý" / "Tổng-cương.md").read_text(encoding="utf-8")
    assert result["next_volume"] == 2
    assert "| 2 | sổ sách Hắc Thủy |  | truy tra mạch nợ phía sau cuốn sổ Hắc Thủy | chủ nhân cuốn sổ hiện thân tại đại hội tông môn |" in summary
    assert "| 3 |" not in summary


def test_structured_foreshadow_append_only(tmp_path):
    _ensure_scripts_on_path()
    from update_master_outline import sync_master_outline

    _write_project(tmp_path)
    _write_writeback(tmp_path, include_free_text=True)

    result = sync_master_outline(tmp_path, 1)

    summary = (tmp_path / "Dàn-ý" / "Tổng-cương.md").read_text(encoding="utf-8")
    assert result["structured_items_appended"] == 2
    assert "dấu đỏ ở mặt sau khế ước nợ vẫn chưa được giải thích" in summary
    assert "thân phận Tô Vân và nguồn gốc nợ Diêm Vương vẫn chưa khép lại" in summary
    assert "kẻ giấu mặt" not in summary
    assert "|  |  |  |  |" not in summary


def test_master_outline_sync_does_not_create_next_volume_detail_files(tmp_path):
    _ensure_scripts_on_path()
    from update_master_outline import sync_master_outline

    _write_project(tmp_path)
    _write_writeback(tmp_path)

    sync_master_outline(tmp_path, 1)

    assert not (tmp_path / "Dàn-ý" / "Quyển-2-Dàn-ý-chi-tiết.md").exists()
    assert not (tmp_path / "Dàn-ý" / "Quyển-2-Bảng-tiết-tấu.md").exists()
    assert not (tmp_path / "Dàn-ý" / "Quyển-2-Dòng-thời-gian.md").exists()


def test_master_outline_sync_requires_completed_current_volume_artifacts(tmp_path):
    _ensure_scripts_on_path()
    from update_master_outline import MasterOutlineSyncError, sync_master_outline

    _write_project(tmp_path)
    _write_writeback(tmp_path)
    (tmp_path / "Dàn-ý" / "Quyển-1-Dòng-thời-gian.md").unlink()

    with pytest.raises(MasterOutlineSyncError, match="artifacts are incomplete"):
        sync_master_outline(tmp_path, 1)


def test_master_outline_sync_rejects_noncanonical_writeback_source(tmp_path):
    _ensure_scripts_on_path()
    from update_master_outline import MasterOutlineSyncError, sync_master_outline

    _write_project(tmp_path)
    other = tmp_path / "Dàn-ý" / "chú thích thủ công.json"
    other.write_text(
        json.dumps(
            {
                "next_volume_anchor": {
                    "volume": 2,
                    "volume_name":"sổ sách Hắc Thủy",
                    "core_conflict":"truy tra mạch nợ phía sau cuốn sổ Hắc Thủy",
                    "volume_end_climax":"chủ nhân cuốn sổ hiện thân tại đại hội tông môn",
                }
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    with pytest.raises(MasterOutlineSyncError, match="structured planning file"):
        sync_master_outline(tmp_path, 1, writeback_file=other)


def test_webnovel_master_outline_sync_cli_forwards_project_root(monkeypatch, tmp_path):
    _ensure_scripts_on_path()
    import data_modules.webnovel as webnovel_module

    project_root = (tmp_path / "book").resolve()
    called = {}

    def _fake_resolve(explicit_project_root=None):
        return project_root

    def _fake_run_script(script_name, argv):
        called["script_name"] = script_name
        called["argv"] = list(argv)
        return 0

    monkeypatch.setattr(webnovel_module, "_resolve_root", _fake_resolve)
    monkeypatch.setattr(webnovel_module, "_run_script", _fake_run_script)
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "webnovel",
            "--project-root",
            str(tmp_path),
            "master-outline-sync",
            "--volume",
            "1",
            "--writeback-file",
            "Dàn-ý/Quyển-1-Ghi-ngược-tổng-cương.json",
            "--format",
            "text",
        ],
    )

    with pytest.raises(SystemExit) as exc:
        webnovel_module.main()

    assert int(exc.value.code or 0) == 0
    assert called["script_name"] == "update_master_outline.py"
    assert called["argv"] == [
        "--project-root",
        str(project_root),
        "--volume",
        "1",
        "--format",
        "text",
        "--writeback-file",
        "Dàn-ý/Quyển-1-Ghi-ngược-tổng-cương.json",
    ]
