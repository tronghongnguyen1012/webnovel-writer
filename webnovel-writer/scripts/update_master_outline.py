#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from runtime_compat import enable_windows_utf8_stdio


REQUIRED_VOLUME_ARTIFACTS = (
    "Quyển-{volume}-Bảng-tiết-tấu.md",
    "Quyển-{volume}-Dòng-thời-gian.md",
    "Quyển-{volume}-Dàn-ý-chi-tiết.md",
)


class MasterOutlineSyncError(RuntimeError):
    pass


def _read_json(path: Path) -> dict[str, Any]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise MasterOutlineSyncError(f"missing writeback file: {path}") from exc
    except json.JSONDecodeError as exc:
        raise MasterOutlineSyncError(f"invalid writeback JSON: {path}: {exc}") from exc
    if not isinstance(payload, dict):
        raise MasterOutlineSyncError("writeback JSON must be an object")
    return payload


def _require_current_volume_artifacts(project_root: Path, volume: int) -> list[str]:
    missing: list[str] = []
    outline_dir = project_root / "Dàn-ý"
    for pattern in REQUIRED_VOLUME_ARTIFACTS:
        path = outline_dir / pattern.format(volume=volume)
        if not path.is_file() or not path.read_text(encoding="utf-8").strip():
            missing.append(path.relative_to(project_root).as_posix())
    if missing:
        raise MasterOutlineSyncError(
            "current volume planning artifacts are incomplete: " + ", ".join(missing)
        )
    return [f.format(volume=volume) for f in REQUIRED_VOLUME_ARTIFACTS]


def _resolve_writeback_source(
    project_root: Path,
    outline_dir: Path,
    volume: int,
    writeback_file: str | Path | None,
) -> Path:
    expected = (outline_dir / f"Quyển-{volume}-Ghi-ngược-tổng-cương.json").resolve()
    if writeback_file:
        candidate = Path(writeback_file)
        if not candidate.is_absolute():
            candidate = project_root / candidate
        candidate = candidate.resolve()
        if candidate != expected:
            raise MasterOutlineSyncError(
                "writeback source must be the structured planning file: "
                f"{expected.relative_to(project_root).as_posix()}"
            )
        return candidate
    return expected


def _cell(value: Any) -> str:
    text = "" if value is None else str(value)
    return text.replace("\n", " ").replace("|", "/").strip()


def _split_row(line: str) -> list[str]:
    return [part.strip() for part in line.strip().strip("|").split("|")]


def _render_row(cells: list[Any]) -> str:
    return "| " + " | ".join(_cell(cell) for cell in cells) + " |"


def _normalize_anchor(payload: dict[str, Any], expected_volume: int) -> dict[str, str]:
    raw = payload.get("next_volume_anchor")
    if not isinstance(raw, dict):
        raise MasterOutlineSyncError("writeback JSON missing object field: next_volume_anchor")

    volume_value = raw.get("volume") or raw.get("volume_id") or raw.get("Số quyển") or expected_volume
    try:
        volume = int(volume_value)
    except (TypeError, ValueError) as exc:
        raise MasterOutlineSyncError(f"invalid next volume value: {volume_value}") from exc
    if volume != expected_volume:
        raise MasterOutlineSyncError(f"next_volume_anchor.volume must be {expected_volume}, got {volume}")

    name = raw.get("volume_name") or raw.get("name") or raw.get("Tên quyển")
    conflict = raw.get("core_conflict") or raw.get("Xung đột cốt lõi")
    climax = raw.get("volume_end_climax") or raw.get("end_climax") or raw.get("Cao trào cuối quyển")
    if not all(_cell(v) for v in (name, conflict, climax)):
        raise MasterOutlineSyncError(
            "next_volume_anchor requires volume_name, core_conflict, and volume_end_climax"
        )
    return {
        "volume": str(expected_volume),
        "volume_name": _cell(name),
        "core_conflict": _cell(conflict),
        "volume_end_climax": _cell(climax),
        "chapters_range": _cell(raw.get("chapters_range") or raw.get("Phạm vi chương") or ""),
    }


def _update_volume_table(text: str, anchor: dict[str, str]) -> tuple[str, bool]:
    lines = text.splitlines()
    header_idx = next((i for i, line in enumerate(lines) if line.strip().startswith("| Số quyển")), None)
    new_row = _render_row(
        [
            anchor["volume"],
            anchor["volume_name"],
            anchor["chapters_range"],
            anchor["core_conflict"],
            anchor["volume_end_climax"],
        ]
    )
    if header_idx is None:
        addition = [
            "",
            "## Phân chia quyển",
            "| Số quyển | Tên quyển | Phạm vi chương | Xung đột cốt lõi | Cao trào cuối quyển |",
            "|------|------|----------|----------|----------|",
            new_row,
        ]
        return "\n".join(lines + addition).rstrip() + "\n", True

    row_start = header_idx + 2
    row_end = row_start
    while row_end < len(lines) and lines[row_end].strip().startswith("|"):
        row_end += 1

    changed = False
    for idx in range(row_start, row_end):
        cells = _split_row(lines[idx])
        if cells and cells[0] == anchor["volume"]:
            while len(cells) < 5:
                cells.append("")
            cells[1] = anchor["volume_name"]
            if anchor["chapters_range"]:
                cells[2] = anchor["chapters_range"]
            cells[3] = anchor["core_conflict"]
            cells[4] = anchor["volume_end_climax"]
            rendered = _render_row(cells[:5])
            changed = rendered != lines[idx]
            lines[idx] = rendered
            return "\n".join(lines).rstrip() + "\n", changed

    lines.insert(row_end, new_row)
    return "\n".join(lines).rstrip() + "\n", True


def _structured_writeback_items(payload: dict[str, Any]) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for field, default_level in (
        ("foreshadow_writeback", "phục bút"),
        ("open_loop_writeback", "vòng lặp mở kéo dài"),
    ):
        raw_items = payload.get(field, [])
        if raw_items is None:
            continue
        if not isinstance(raw_items, list):
            raise MasterOutlineSyncError(f"{field} must be a list")
        for raw in raw_items:
            if not isinstance(raw, dict):
                raise MasterOutlineSyncError(f"{field} entries must be objects")
            content = raw.get("content") or raw.get("text") or raw.get("Nội dung phục bút")
            if not _cell(content):
                continue
            items.append(
                {
                    "content": _cell(content),
                    "buried_chapter": _cell(raw.get("buried_chapter") or raw.get("bury_chapter") or raw.get("Chương cài") or ""),
                    "payoff_chapter": _cell(raw.get("payoff_chapter") or raw.get("recover_chapter") or raw.get("Chương thu hồi") or ""),
                    "level": _cell(raw.get("level") or raw.get("Tầng") or default_level),
                }
            )
    return items


def _append_foreshadow_rows(text: str, items: list[dict[str, str]]) -> tuple[str, int]:
    if not items:
        return text, 0

    lines = text.splitlines()
    header_idx = next((i for i, line in enumerate(lines) if line.strip().startswith("| Nội dung phục bút")), None)
    if header_idx is None:
        lines.extend(
            [
                "",
                "## Bảng phục bút",
                "| Nội dung phục bút | Chương cài | Chương thu hồi | Tầng |",
                "|----------|--------|--------|------|",
            ]
        )
        header_idx = len(lines) - 2

    row_start = header_idx + 2
    row_end = row_start
    while row_end < len(lines) and lines[row_end].strip().startswith("|"):
        row_end += 1

    existing_contents = set()
    blank_row_indices: list[int] = []
    for idx in range(row_start, row_end):
        cells = _split_row(lines[idx])
        if cells and any(cell for cell in cells):
            existing_contents.add(cells[0])
        else:
            blank_row_indices.append(idx)

    for idx in reversed(blank_row_indices):
        del lines[idx]
        row_end -= 1

    appended = 0
    insert_at = row_end
    for item in items:
        if item["content"] in existing_contents:
            continue
        lines.insert(
            insert_at,
            _render_row([item["content"], item["buried_chapter"], item["payoff_chapter"], item["level"]]),
        )
        insert_at += 1
        appended += 1
        existing_contents.add(item["content"])

    return "\n".join(lines).rstrip() + "\n", appended


def sync_master_outline(
    project_root: str | Path,
    volume: int,
    *,
    writeback_file: str | Path | None = None,
) -> dict[str, Any]:
    root = Path(project_root).expanduser().resolve()
    if volume < 1:
        raise MasterOutlineSyncError("volume must be >= 1")

    _require_current_volume_artifacts(root, volume)

    outline_dir = root / "Dàn-ý"
    master_path = outline_dir / "Tổng-cương.md"
    if not master_path.is_file():
        raise MasterOutlineSyncError("missing master outline: Dàn-ý/Tổng-cương.md")

    source_path = _resolve_writeback_source(root, outline_dir, volume, writeback_file)
    payload = _read_json(source_path)
    anchor = _normalize_anchor(payload, volume + 1)
    structured_items = _structured_writeback_items(payload)

    before = master_path.read_text(encoding="utf-8")
    after, volume_changed = _update_volume_table(before, anchor)
    after, appended_count = _append_foreshadow_rows(after, structured_items)
    if after != before:
        master_path.write_text(after, encoding="utf-8")

    return {
        "ok": True,
        "master_outline": master_path.relative_to(root).as_posix(),
        "writeback_file": source_path.relative_to(root).as_posix(),
        "next_volume": volume + 1,
        "volume_anchor_written": volume_changed,
        "structured_items_appended": appended_count,
        "updated": after != before,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Đồng bộ điểm neo tối thiểu cho quyển tiếp theo vào Dàn-ý/Tổng-cương.md")
    parser.add_argument("--project-root", required=True)
    parser.add_argument("--volume", type=int, required=True, help="Số quyển hiện tại đã lập kế hoạch xong")
    parser.add_argument("--writeback-file", default="", help="JSON ghi ngược có cấu trúc tường minh; mặc định Dàn-ý/Quyển-N-Ghi-ngược-tổng-cương.json")
    parser.add_argument("--format", choices=["json", "text"], default="json")
    args = parser.parse_args()

    try:
        result = sync_master_outline(
            args.project_root,
            args.volume,
            writeback_file=args.writeback_file or None,
        )
    except MasterOutlineSyncError as exc:
        if args.format == "json":
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False, indent=2))
        else:
            print(f"ERROR {exc}", file=sys.stderr)
        raise SystemExit(1)

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(
            "OK master outline synced: "
            f"next_volume={result['next_volume']} "
            f"structured_items_appended={result['structured_items_appended']}"
        )


if __name__ == "__main__":
    enable_windows_utf8_stdio(skip_in_pytest=True)
    main()
