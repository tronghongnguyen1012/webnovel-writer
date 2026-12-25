#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import json
import sys

import pytest

from data_modules.placeholder_scanner import scan_placeholders


def test_placeholder_scanner_finds_pending_marks(tmp_path):
    outline_dir = tmp_path / "Dàn-ý"
    settings_dir = tmp_path / "Thiết-lập"
    outline_dir.mkdir()
    settings_dir.mkdir()
    (outline_dir / "Quyển 1-dàn ý quyển.md").write_text(
        "nữ chính đầu tiên (tên tạm)| [chờ thiết kế cụ thể khi tách dàn ý chương]\n",
        encoding="utf-8",
    )
    (settings_dir / "Hồ-sơ-nhân-vật-chính.md").write_text("- huynh đệ: {giữ chỗ}\n", encoding="utf-8")

    results = scan_placeholders(tmp_path)

    assert len(results) == 3
    assert any(item["pattern"] == "(tên tạm)" for item in results)
    assert any(item["pattern"].startswith("[chờ thiết kế") for item in results)
    assert any(item["pattern"] == "{giữ chỗ}" for item in results)


def test_webnovel_placeholder_scan_cli_forwards_project_root(monkeypatch, tmp_path, capsys):
    import data_modules.webnovel as webnovel_module

    project_root = tmp_path / "book"
    (project_root / ".webnovel").mkdir(parents=True)
    (project_root / ".webnovel" / "state.json").write_text("{}", encoding="utf-8")
    (project_root / "Dàn-ý").mkdir()
    (project_root / "Dàn-ý" / "Tổng-cương.md").write_text("[Chờ bổ sung]\n", encoding="utf-8")

    monkeypatch.setattr(sys, "argv", ["webnovel", "--project-root", str(project_root), "placeholder-scan"])

    with pytest.raises(SystemExit) as exc:
        webnovel_module.main()

    assert int(exc.value.code or 0) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["ok"] is False
    assert payload["placeholders"][0]["file"] == "Dàn-ý/Tổng-cương.md"
