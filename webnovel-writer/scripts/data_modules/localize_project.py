#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Chuyển dự án truyện tạo bằng bản tiếng Trung sang cấu trúc tiếng Việt.

Mặc định chỉ in kế hoạch. Thêm `--apply` thì mới sửa, và luôn sao lưu trước.
Lệnh chạy hoàn toàn trên máy: không gọi API, không gửi nội dung truyện đi đâu.
"""

from __future__ import annotations

import argparse
import json
import logging
import shutil
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from runtime_compat import enable_windows_utf8_stdio

from . import legacy_zh
from .config import DataModulesConfig
from .projection_log import commit_hash

logger = logging.getLogger(__name__)

BACKUP_DIRNAME = "localize"
_SKIP_DIRS = {".git", "backups", "__pycache__", "node_modules"}
_TEXT_SUFFIXES = {".md", ".txt"}
_JSON_SUFFIXES = {".json", ".jsonl"}
_SUPPORT_DIRS = (".webnovel", ".story-system")


class LocalizeError(RuntimeError):
    """Không thể chuyển an toàn; chưa có tệp nào bị sửa."""


def _iter_files(root: Path) -> list[Path]:
    found: list[Path] = []
    for path in sorted(root.rglob("*")):
        rel_parts = path.relative_to(root).parts
        if any(part in _SKIP_DIRS for part in rel_parts[:-1]) or path.is_dir():
            continue
        found.append(path)
    return found


def _project_files(root: Path) -> list[Path]:
    """Các tệp thuộc quyền quản lý của plugin: bốn thư mục nội dung, dữ liệu máy và `.env.example`."""
    managed = {*legacy_zh.LEGACY_DIRS, *legacy_zh.load_labels()["folders"].values(), *_SUPPORT_DIRS}
    return [
        path
        for path in _iter_files(root)
        if path.relative_to(root).parts[0] in managed or path.relative_to(root).as_posix() == ".env.example"
    ]


def _is_chapter(rel: Path) -> bool:
    return rel.parts[0] in (legacy_zh.CHAPTERS_DIR, legacy_zh.load_labels()["folders"][legacy_zh.CHAPTERS_DIR])


def plan_renames(root: Path) -> list[tuple[Path, Path]]:
    renames: list[tuple[Path, Path]] = []
    targets: dict[Path, Path] = {}
    for path in _project_files(root):
        rel = path.relative_to(root)
        new_rel = rel if rel.parts[0] in _SUPPORT_DIRS else Path(*(legacy_zh.convert_name(part) for part in rel.parts))
        if new_rel in targets:
            raise LocalizeError(
                f"Hai tệp cùng mang tên {new_rel.as_posix()}: {targets[new_rel].as_posix()} và {rel.as_posix()}"
            )
        targets[new_rel] = rel
        if new_rel != rel:
            renames.append((rel, new_rel))
    return renames


def _read(path: Path) -> str | None:
    try:
        with path.open("r", encoding="utf-8", newline="") as handle:
            return handle.read()
    except UnicodeDecodeError:
        return None


def _write(path: Path, text: str) -> None:
    with path.open("w", encoding="utf-8", newline="") as handle:
        handle.write(text)


def _convert_file_text(rel: Path, text: str) -> str:
    suffix = rel.suffix.lower()
    if _is_chapter(rel):
        return legacy_zh.convert_chapter_heading(text)
    if suffix == ".json":
        try:
            data = json.loads(text)
        except ValueError:
            return text
        new = legacy_zh.convert_json(data)
        return text if new == data else json.dumps(new, ensure_ascii=False, indent=2) + "\n"
    if suffix == ".jsonl":
        lines = []
        for line in text.splitlines():
            try:
                lines.append(json.dumps(legacy_zh.convert_json(json.loads(line)), ensure_ascii=False))
            except ValueError:
                lines.append(line)
        return "\n".join(lines) + ("\n" if text.endswith("\n") else "")
    if suffix in _TEXT_SUFFIXES or rel.name == ".env.example":
        return legacy_zh.convert_markdown(text)
    return text


def _convertible(path: Path) -> bool:
    return path.suffix.lower() in _TEXT_SUFFIXES | _JSON_SUFFIXES or path.name == ".env.example"


def _convert_database(path: Path) -> int:
    changed = 0
    conn = sqlite3.connect(str(path))
    try:
        tables = [
            row[0]
            for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
        ]
        for table in tables:
            columns = [row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')]
            select = ", ".join(f'"{column}"' for column in columns)
            for rowid, *values in conn.execute(f'SELECT rowid, {select} FROM "{table}"').fetchall():
                updates: dict[str, str] = {}
                for column, value in zip(columns, values):
                    if not isinstance(value, str) or not legacy_zh.has_han(value):
                        continue
                    new = _convert_db_text(value)
                    if new != value:
                        updates[column] = new
                if not updates:
                    continue
                assignments = ", ".join(f'"{column}" = ?' for column in updates)
                cursor = conn.execute(
                    f'UPDATE OR IGNORE "{table}" SET {assignments} WHERE rowid = ?', (*updates.values(), rowid)
                )
                if cursor.rowcount == 0:
                    # Bản ghi tiếng Việt tương ứng đã có sẵn: bỏ bản ghi cũ bị trùng khóa.
                    conn.execute(f'DELETE FROM "{table}" WHERE rowid = ?', (rowid,))
                changed += 1
        conn.commit()
    finally:
        conn.close()
    return changed


def _convert_db_text(value: str) -> str:
    stripped = value.lstrip()
    if stripped.startswith(("{", "[")):
        try:
            return json.dumps(legacy_zh.convert_json(json.loads(value)), ensure_ascii=False)
        except ValueError:
            pass
    return legacy_zh.convert_value(value)


def _load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _commit_hashes(root: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in sorted((root / ".story-system" / "commits").glob("*.commit.json")):
        payload = _load_json(path)
        if isinstance(payload, dict):
            hashes[path.name] = commit_hash(payload)
    return hashes


def _relink_projection_log(root: Path, old_hashes: dict[str, str]) -> None:
    """Commit đổi nhãn thì mã băm đổi theo; nối lại nhật ký để không bị coi là chưa chiếu."""
    log_path = root / ".webnovel" / "projection_log.jsonl"
    text = _read(log_path) if log_path.is_file() else None
    if not text:
        return
    for name, new_hash in _commit_hashes(root).items():
        old_hash = old_hashes.get(name)
        if old_hash and old_hash != new_hash:
            text = text.replace(old_hash, new_hash)
    _write(log_path, text)


def _rebuild_contracts(root: Path) -> dict[str, Any]:
    """Dựng lại hợp đồng `.story-system` từ bảng CSV tiếng Việt, giữ mục cấm rút ra từ thẩm định."""
    from chapter_outline_loader import load_chapter_execution_directive

    from .runtime_contract_builder import RuntimeContractBuilder
    from .story_contracts import (
        StoryContractPaths,
        merge_anti_patterns,
        persist_runtime_contracts,
        persist_story_seed,
    )
    from .story_system_engine import StorySystemEngine

    paths = StoryContractPaths.from_project_root(root)
    master = _load_json(paths.master_json)
    if not isinstance(master, dict):
        return {"rebuilt": 0, "errors": []}
    state = _load_json(root / ".webnovel" / "state.json") or {}
    genre = str((state.get("project_info") or {}).get("genre") or "").strip() or None
    csv_dir = Path(__file__).resolve().parents[2] / "references" / "csv"
    csv_tables = {path.stem for path in csv_dir.glob("*.csv")}
    old_rows = _load_json(paths.anti_patterns_json)
    kept = [
        row
        for row in (old_rows if isinstance(old_rows, list) else [])
        if isinstance(row, dict) and row.get("source_table") not in csv_tables
    ]
    engine = StorySystemEngine(csv_dir=csv_dir)

    def persist(contract: dict[str, Any]) -> None:
        persist_story_seed(
            project_root=root,
            master_payload=contract["master_setting"],
            chapter_payload=contract.get("chapter_brief"),
            anti_patterns=merge_anti_patterns(contract["anti_patterns"], kept),
        )

    rebuilt, errors = 0, []
    chapters = sorted(paths.chapters_dir.glob("chapter_*.json"))
    for path in chapters:
        chapter = int(path.stem.split("_")[1])
        payload = _load_json(path) or {}
        query = str((payload.get("override_allowed") or {}).get("chapter_focus") or "").strip()
        try:
            directive = load_chapter_execution_directive(root, chapter)
            persist(engine.build(query=query, genre=genre, chapter=chapter, chapter_directive=directive))
            volume_brief, review_contract = RuntimeContractBuilder(root).build_for_chapter(chapter)
            persist_runtime_contracts(root, chapter, volume_brief, review_contract)
            rebuilt += 1
        except Exception as exc:  # hợp đồng dựng lại được bằng /webnovel-plan nên không chặn cả lần chuyển
            logger.warning("rebuild contract failed for chapter %s: %s", chapter, exc)
            errors.append(f"chương {chapter}: {exc}")
    if not chapters:
        query = str((master.get("meta") or {}).get("query") or "")
        try:
            persist(engine.build(query=query, genre=genre, chapter=None))
            rebuilt += 1
        except Exception as exc:
            errors.append(f"MASTER_SETTING: {exc}")
    return {"rebuilt": rebuilt, "errors": errors}


def _rebuild_search_index(root: Path) -> dict[str, int]:
    """Dựng lại đoạn văn tìm kiếm và chỉ mục BM25 từ các commit; embedding sẵn có được giữ nguyên."""
    from .rag_adapter import RAGAdapter
    from .vector_projection_writer import VectorProjectionWriter

    config = DataModulesConfig.from_project_root(root)
    if not Path(config.vector_db).is_file():
        return {"rebuilt_chunks": 0, "distinct_terms": 0}
    adapter = RAGAdapter(config)
    writer = VectorProjectionWriter(root)
    with adapter._get_conn() as conn:
        for path in sorted((root / ".story-system" / "commits").glob("*.commit.json")):
            payload = _load_json(path)
            if not isinstance(payload, dict) or (payload.get("meta") or {}).get("status") != "accepted":
                continue
            for chunk in writer._collect_chunks(payload):
                conn.execute(
                    """
                    INSERT INTO vectors
                    (chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT(chunk_id) DO UPDATE SET content = excluded.content
                    """,
                    (
                        chunk["chunk_id"], chunk["chapter"], chunk.get("scene_index", 0), chunk["content"], b"",
                        chunk.get("parent_chunk_id"), chunk["chunk_type"], chunk.get("source_file"),
                    ),
                )
        conn.commit()
    return adapter.rebuild_bm25_index()


def _leftovers(root: Path) -> dict[str, Any]:
    files: list[dict[str, Any]] = []
    chapters = 0
    for path in _project_files(root):
        if not _convertible(path):
            continue
        count = legacy_zh.han_count(_read(path) or "")
        if not count:
            continue
        rel = path.relative_to(root)
        if _is_chapter(rel):
            chapters += 1
        else:
            files.append({"file": rel.as_posix(), "han_chars": count})
    return {"files": files, "chapters_with_han": chapters}


def _backup(root: Path) -> Path:
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    target = root / ".webnovel" / "backups" / f"{BACKUP_DIRNAME}_{stamp}"
    for path in _project_files(root):
        destination = target / path.relative_to(root)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    return target


def _restore(root: Path, backup: Path) -> None:
    """Trả dự án về đúng trạng thái trước khi chuyển."""
    for path in _project_files(root):
        path.unlink()
    for path in _iter_files(backup):
        destination = root / path.relative_to(backup)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, destination)
    for name in legacy_zh.load_labels()["folders"].values():
        if (root / name).is_dir():
            _remove_empty_tree(root / name)


def _remove_empty_dirs(root: Path) -> None:
    for name in legacy_zh.LEGACY_DIRS:
        if (root / name).is_dir():
            _remove_empty_tree(root / name)


def _remove_empty_tree(base: Path) -> None:
    subdirs = sorted((p for p in base.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True)
    for path in [*subdirs, base]:
        if not any(path.iterdir()):
            path.rmdir()


def build_plan(root: Path) -> dict[str, Any]:
    renames = plan_renames(root)
    edits = []
    for path in _project_files(root):
        text = _read(path) if _convertible(path) else None
        if text is not None and _convert_file_text(path.relative_to(root), text) != text:
            edits.append(path.relative_to(root).as_posix())
    return {
        "markers": legacy_zh.find_legacy_markers(root),
        "renames": [{"from": old.as_posix(), "to": new.as_posix()} for old, new in renames],
        "edits": edits,
    }


def localize_project(project_root: str | Path, *, apply: bool = False) -> dict[str, Any]:
    root = Path(project_root).expanduser().resolve()
    if not (root / ".webnovel" / "state.json").is_file():
        raise LocalizeError(f"Không phải dự án truyện (thiếu .webnovel/state.json): {root}")
    plan = build_plan(root)
    result: dict[str, Any] = {"project_root": str(root), "applied": False, **plan}
    if not apply:
        return result

    backup = _backup(root)
    result["backup"] = backup.relative_to(root).as_posix()
    try:
        _apply_plan(root, plan, result)
    except Exception as exc:
        _restore(root, backup)
        raise LocalizeError(f"{exc}. Đã khôi phục nguyên trạng từ {result['backup']}") from exc
    return result


def _apply_plan(root: Path, plan: dict[str, Any], result: dict[str, Any]) -> None:
    old_hashes = _commit_hashes(root)
    for item in plan["renames"]:
        target = root / item["to"]
        target.parent.mkdir(parents=True, exist_ok=True)
        (root / item["from"]).rename(target)
    _remove_empty_dirs(root)
    for new_dir in legacy_zh.load_labels()["folders"].values():
        (root / new_dir).mkdir(exist_ok=True)

    for path in _project_files(root):
        if not _convertible(path):
            continue
        text = _read(path)
        if text is None:
            continue
        new = _convert_file_text(path.relative_to(root), text)
        if new != text:
            _write(path, new)
    _relink_projection_log(root, old_hashes)

    result["database_rows"] = sum(
        _convert_database(path) for path in sorted((root / ".webnovel").glob("*.db")) if path.name != "vectors.db"
    )
    result["contracts"] = _rebuild_contracts(root)
    result["search_index"] = _rebuild_search_index(root)
    for stale in [*root.glob(".story-system/**/*.bak"), *(root / ".webnovel").glob("*.bak")]:
        # Bản .bak cạnh tệp vẫn là nội dung cũ; bản sao đầy đủ đã nằm trong thư mục sao lưu.
        stale.unlink()
    result["leftovers"] = _leftovers(root)
    result["applied"] = True


def format_report(result: dict[str, Any]) -> str:
    lines = [f"Dự án: {result['project_root']}"]
    if not result["markers"] and not result["renames"] and not result["edits"]:
        lines.append("Dự án đã dùng cấu trúc tiếng Việt, không có gì cần chuyển.")
        return "\n".join(lines)
    if not result["applied"]:
        lines.append(f"Sẽ đổi tên {len(result['renames'])} tệp và sửa nhãn trong {len(result['edits'])} tệp:")
        lines.extend(f"  {item['from']} -> {item['to']}" for item in result["renames"])
        lines.append("Chưa có gì thay đổi. Thêm --apply để thực hiện (tự sao lưu trước).")
        return "\n".join(lines)
    contracts = result["contracts"]
    lines.extend(
        [
            f"Đã đổi tên {len(result['renames'])} tệp, sửa nhãn trong {len(result['edits'])} tệp, "
            f"cập nhật {result['database_rows']} bản ghi cơ sở dữ liệu.",
            f"Đã dựng lại {contracts['rebuilt']} hợp đồng chương và chỉ mục tìm kiếm "
            f"({result['search_index']['rebuilt_chunks']} đoạn).",
            f"Bản sao lưu: {result['backup']}",
        ]
    )
    lines.extend(f"Chưa dựng lại được hợp đồng {error}" for error in contracts["errors"])
    leftovers = result["leftovers"]
    if leftovers["files"]:
        lines.append("Còn chữ Hán trong phần văn bản tự do (cần dịch tay hoặc nhờ Claude dịch):")
        lines.extend(f"  {item['file']}: {item['han_chars']} chữ" for item in leftovers["files"])
    if leftovers["chapters_with_han"]:
        lines.append(f"Có {leftovers['chapters_with_han']} chương chính văn chứa chữ Hán; lệnh này không sửa chính văn.")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Chuyển dự án truyện bản tiếng Trung sang cấu trúc tiếng Việt")
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--apply", action="store_true", help="Thực hiện chuyển (mặc định chỉ in kế hoạch)")
    parser.add_argument("--format", choices=["json", "text"], default="text")
    args = parser.parse_args()
    try:
        result = localize_project(args.project_root, apply=args.apply)
    except LocalizeError as exc:
        print(f"Không thể chuyển: {exc}", file=sys.stderr)
        raise SystemExit(2) from exc
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.format == "json" else format_report(result))


if __name__ == "__main__":
    if sys.platform == "win32":
        enable_windows_utf8_stdio()
    main()
