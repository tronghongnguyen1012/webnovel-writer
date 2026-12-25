#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử lệnh chuyển dự án bản tiếng Trung sang cấu trúc tiếng Việt.

Tệp này chủ ý chứa chữ Hán: đó là dữ liệu đầu vào của phép chuyển.
"""

import json
import sqlite3

import pytest

from chapter_outline_loader import load_chapter_execution_directive
from data_modules import legacy_zh
from data_modules import webnovel as webnovel_module
from data_modules.localize_project import LocalizeError, format_report, localize_project
from data_modules.projection_log import commit_hash
from data_modules.story_contracts import read_json_if_exists

CHAPTER_BODY = "Anh thấy tấm biển ghi 正文 và 第3章.\n\n- 目标：không phải nhãn, đây là chính văn.\n"

OUTLINE = """# 第 1 卷：Sơ Kiếp - 详细大纲

## 章纲（第1-2章）

### 第1章：Tiếng Gõ
- 目标：Vào tòa nhà
- 阻力：Cửa khóa
- 代价：Mất đèn pin
- 时间锚点：Ngày 1, 22h
- 章内时间跨度：1 giờ
- 与上章时间差：-（首章）
- 倒计时状态：无
- 反派层级：小反派（chưa lộ diện）
- CBN：A | vào | tòa nhà
- CPNs：[A | nghe | tiếng gõ; A | im | lặng]
- CEN：A | thấy | cửa mở
- 必须覆盖节点：A | nghe | tiếng gõ
- 本章禁区：Không giải thích quy tắc
"""


@pytest.fixture
def legacy_project(tmp_path):
    root = tmp_path / "truyen"
    for name in ("正文/第1卷", "大纲", "设定集", "审查报告", ".webnovel", ".story-system/commits"):
        (root / name).mkdir(parents=True)

    def write(rel, content):
        path = root / rel
        text = content if isinstance(content, str) else json.dumps(content, ensure_ascii=False)
        path.write_text(text, encoding="utf-8", newline="\n")

    write("正文/第0001章-Tiếng Gõ.md", f"# 第1章：Tiếng Gõ\n\n{CHAPTER_BODY}")
    write("正文/第1卷/第002章-Bóng.md", CHAPTER_BODY)
    write("大纲/第1卷-详细大纲.md", OUTLINE)
    write("大纲/总纲.md", "# 总纲\n\n## 卷划分\n| 卷号 | 卷名 | 章节范围 |\n|---|---|---|\n| 1 | Sơ Kiếp | 第1-60章 |\n")
    write("大纲/第1卷-总纲写回.json", {"foreshadowing": [{"content": "Cánh cửa", "level": "跨卷"}]})
    write("设定集/主角卡.md", "# 主角卡\n\n- 姓名：Minh Duy\n")
    write("审查报告/第1章审查报告.md", "# 第1章审查报告\n\n## 总览\n\n- 问题数：0\n- 结论：无阻断问题\n")
    write(
        ".webnovel/state.json",
        {
            "project_info": {
                "title": "Truyện thử",
                "genre": "悬疑",
                "genre_label": "悬疑+规则怪谈",
                "protagonist_structure": "单主角",
                "antagonist_tiers": "小反派:dị tượng;大反派:Đạo Diễn",
            },
            "progress": {"current_chapter": 1},
        },
    )
    commit = {
        "meta": {"status": "accepted", "chapter": 1},
        "extraction": {"entities_new": [{"id": "minh_duy", "type": "角色", "tier": "核心"}]},
    }
    write(".story-system/commits/chapter_001.commit.json", commit)
    write(".webnovel/projection_log.jsonl", json.dumps({"chapter": 1, "commit_hash": commit_hash(commit)}) + "\n")

    conn = sqlite3.connect(str(root / ".webnovel" / "index.db"))
    conn.execute("CREATE TABLE aliases (alias TEXT, entity_id TEXT, entity_type TEXT, PRIMARY KEY (alias, entity_id))")
    conn.executemany(
        "INSERT INTO aliases VALUES (?, ?, ?)",
        [("主角", "minh_duy", "角色"), ("nhân vật chính", "minh_duy", "nhân vật"), ("bà cụ", "ba_cu", "角色")],
    )
    conn.execute("CREATE TABLE review_metrics (report_file TEXT)")
    conn.execute("INSERT INTO review_metrics VALUES ('审查报告/第1章审查报告.md')")
    conn.commit()
    conn.close()
    return root


def _snapshot(root):
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and "backups" not in path.parts
    }


def test_dry_run_changes_nothing(legacy_project):
    before = _snapshot(legacy_project)
    result = localize_project(legacy_project)
    assert result["applied"] is False
    assert {"from": "大纲/总纲.md", "to": "Dàn-ý/Tổng-cương.md"} in result["renames"]
    assert "--apply" in format_report(result)
    assert _snapshot(legacy_project) == before


def test_apply_renames_and_backs_up(legacy_project):
    result = localize_project(legacy_project, apply=True)
    assert result["applied"] is True
    for name in legacy_zh.LEGACY_DIRS:
        assert not (legacy_project / name).exists()
    for rel in (
        "Chính-văn/Chương-0001-Tiếng Gõ.md",
        "Chính-văn/Quyển-1/Chương-002-Bóng.md",
        "Dàn-ý/Quyển-1-Dàn-ý-chi-tiết.md",
        "Dàn-ý/Quyển-1-Ghi-ngược-tổng-cương.json",
        "Thiết-lập/Hồ-sơ-nhân-vật-chính.md",
        "Báo-cáo-thẩm-định/Chương-1-báo-cáo-thẩm-định.md",
    ):
        assert (legacy_project / rel).is_file(), rel
    assert (legacy_project / result["backup"] / "正文" / "第0001章-Tiếng Gõ.md").is_file()
    assert legacy_zh.find_legacy_markers(legacy_project) == []
    assert result["leftovers"]["files"] == []


def test_chapter_prose_is_never_rewritten(legacy_project):
    localize_project(legacy_project, apply=True)
    first = (legacy_project / "Chính-văn" / "Chương-0001-Tiếng Gõ.md").read_text(encoding="utf-8")
    assert first == f"# Chương 1: Tiếng Gõ\n\n{CHAPTER_BODY}"
    second = (legacy_project / "Chính-văn" / "Quyển-1" / "Chương-002-Bóng.md").read_text(encoding="utf-8")
    assert second == CHAPTER_BODY


def test_converted_outline_is_readable_by_runtime(legacy_project):
    localize_project(legacy_project, apply=True)
    directive = load_chapter_execution_directive(legacy_project, 1)
    assert directive["goal"] == "Vào tòa nhà"
    assert directive["obstacles"] == ["Cửa khóa"] or directive["obstacles"] == "Cửa khóa"
    assert "tiểu phản diện" in str(directive["antagonist_tier"]).lower()
    outline = (legacy_project / "Dàn-ý" / "Quyển-1-Dàn-ý-chi-tiết.md").read_text(encoding="utf-8")
    assert outline.startswith("# Quyển 1: Sơ Kiếp - Dàn ý chi tiết\n")
    assert not legacy_zh.has_han(outline)


def test_state_and_database_values(legacy_project):
    localize_project(legacy_project, apply=True)
    info = read_json_if_exists(legacy_project / ".webnovel" / "state.json")["project_info"]
    assert info["genre"] == "Huyền nghi"
    assert info["genre_label"] == "Huyền nghi+Quy tắc quái đàm"
    assert info["protagonist_structure"] == "một nhân vật chính"
    assert info["antagonist_tiers"] == "tiểu phản diện:dị tượng;đại phản diện:Đạo Diễn"

    conn = sqlite3.connect(str(legacy_project / ".webnovel" / "index.db"))
    aliases = sorted(conn.execute("SELECT alias, entity_type FROM aliases").fetchall())
    report = conn.execute("SELECT report_file FROM review_metrics").fetchone()[0]
    conn.close()
    assert aliases == [("bà cụ", "nhân vật"), ("nhân vật chính", "nhân vật")]
    assert report == "Báo-cáo-thẩm-định/Chương-1-báo-cáo-thẩm-định.md"


def test_projection_log_follows_converted_commit(legacy_project):
    localize_project(legacy_project, apply=True)
    commit = read_json_if_exists(legacy_project / ".story-system" / "commits" / "chapter_001.commit.json")
    assert commit["extraction"]["entities_new"][0] == {"id": "minh_duy", "type": "nhân vật", "tier": "cốt lõi"}
    log = json.loads((legacy_project / ".webnovel" / "projection_log.jsonl").read_text(encoding="utf-8"))
    assert log["commit_hash"] == commit_hash(commit)


def test_second_run_is_a_no_op(legacy_project):
    localize_project(legacy_project, apply=True)
    result = localize_project(legacy_project)
    assert result["renames"] == [] and result["edits"] == []
    assert "không có gì cần chuyển" in format_report(result)


def test_failure_restores_original_project(legacy_project, monkeypatch):
    before = _snapshot(legacy_project)

    def boom(_root):
        raise RuntimeError("hỏng giữa chừng")

    monkeypatch.setitem(localize_project.__globals__, "_rebuild_contracts", boom)
    with pytest.raises(LocalizeError, match="khôi phục nguyên trạng"):
        localize_project(legacy_project, apply=True)
    assert _snapshot(legacy_project) == before
    assert not (legacy_project / "Dàn-ý").exists()


def test_refuses_to_overwrite_existing_target(legacy_project):
    (legacy_project / "Dàn-ý").mkdir()
    (legacy_project / "Dàn-ý" / "Tổng-cương.md").write_text("bản mới", encoding="utf-8")
    with pytest.raises(LocalizeError, match="Hai tệp cùng mang tên Dàn-ý/Tổng-cương.md"):
        localize_project(legacy_project, apply=True)
    assert (legacy_project / "大纲" / "总纲.md").is_file()


def test_unified_cli_stops_on_legacy_layout(legacy_project, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["webnovel", "--project-root", str(legacy_project), "status"])
    with pytest.raises(SystemExit) as exc:
        webnovel_module.main()
    assert exc.value.code == 2
    assert "localize-project" in capsys.readouterr().err

    report = webnovel_module._build_preflight_report(str(legacy_project))
    assert report["ok"] is False
    assert any(item["name"] == "project_layout" for item in report["checks"])


def test_unified_cli_runs_localize_project(legacy_project, monkeypatch, capsys):
    argv = ["webnovel", "--project-root", str(legacy_project), "localize-project", "--apply", "--format", "json"]
    monkeypatch.setattr("sys.argv", argv)
    with pytest.raises(SystemExit) as exc:
        webnovel_module.main()
    assert exc.value.code == 0
    assert json.loads(capsys.readouterr().out)["applied"] is True


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("第1-14章", "Chương 1-14"),
        ("第2、3章", "Chương 2, 3"),
        ("第3卷", "Quyển 3"),
        ("悬疑+规则怪谈", "Huyền nghi+Quy tắc quái đàm"),
        ("小反派（dị tượng）", "tiểu phản diện (dị tượng)"),
        ("大纲/第1卷-时间线.md", "Dàn-ý/Quyển-1-Dòng-thời-gian.md"),
        ("这是一句没有标签的完整中文句子。", "这是一句没有标签的完整中文句子。"),
        ("Không có chữ Hán", "Không có chữ Hán"),
    ],
)
def test_convert_value(source, expected):
    assert legacy_zh.convert_value(source) == expected


def test_label_table_has_no_han_on_the_vietnamese_side():
    for section, mapping in legacy_zh.load_labels().items():
        for source, target in mapping.items():
            assert not legacy_zh.has_han(target), (section, source, target)
