#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

import sync_plugin_version


ROOT = Path(__file__).resolve().parent.parent.parent
VERSION_RE = sync_plugin_version.VERSION_PATTERN
REQUIRED_RELEASE_HEADINGS = (
    "## Phạm vi phát hành",
    "## Thay đổi dành cho tác giả",
    "## Có cần sửa dự án cũ không",
    "## Dành cho người bảo trì",
    "## Kiểm chứng",
)
AUTHOR_WORDS = ("tác giả", "viết chương", "truyện mạng", "câu chuyện", "chính văn")


def _issue(code: str, *, message: str, path: str = "", repair: str = "") -> dict[str, str]:
    return {"code": code, "message": message, "path": path, "repair": repair}


def _load_text(path: Path) -> tuple[str, str]:
    try:
        return path.read_text(encoding="utf-8"), ""
    except FileNotFoundError:
        return "", "missing"
    except OSError as exc:
        return "", f"read_error:{exc}"


def _current_version(root: Path) -> str:
    payload = sync_plugin_version.load_json(root / "webnovel-writer" / ".claude-plugin" / "plugin.json")
    return str(payload.get("version") or "")


def _parse_version_tag(tag: str) -> tuple[int, int, int] | None:
    raw = tag[1:] if tag.startswith("v") else tag
    if not VERSION_RE.fullmatch(raw):
        return None
    major, minor, patch = raw.split(".")
    return int(major), int(minor), int(patch)


def _infer_previous_tag(root: Path, version: str) -> str:
    current = _parse_version_tag(version)
    if current is None:
        return ""
    try:
        completed = subprocess.run(
            ["git", "-C", str(root), "tag", "--list", "v*"],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except OSError:
        return ""
    if completed.returncode != 0:
        return ""
    candidates: list[tuple[tuple[int, int, int], str]] = []
    for line in completed.stdout.splitlines():
        tag = line.strip()
        parsed = _parse_version_tag(tag)
        if parsed and parsed < current:
            candidates.append((parsed, tag))
    if not candidates:
        return ""
    return sorted(candidates)[-1][1]


def _changelog_section(text: str, version: str) -> str:
    heading_re = re.compile(rf"^##\s+v{re.escape(version)}(?:\s|$)", re.MULTILINE)
    match = heading_re.search(text)
    if not match:
        return ""
    next_match = re.search(r"^##\s+", text[match.end():], re.MULTILINE)
    end = match.end() + next_match.start() if next_match else len(text)
    return text[match.start():end]


def validate_release_notes(
    root: str | Path | None = None,
    *,
    version: str | None = None,
    previous_tag: str | None = None,
) -> dict[str, Any]:
    repo_root = Path(root) if root is not None else ROOT
    target_version = version or _current_version(repo_root)
    previous = previous_tag or _infer_previous_tag(repo_root, target_version)
    issues: list[dict[str, str]] = []

    if not VERSION_RE.fullmatch(target_version):
        issues.append(_issue("version.invalid", message=f"invalid version: {target_version}", repair="Sử dụng số phiên bản theo định dạng X.Y.Z."))

    release_path = repo_root / "releases" / f"v{target_version}.md"
    release_text, release_error = _load_text(release_path)
    if release_error:
        issues.append(
            _issue(
                "release_note.missing",
                message=f"release note {release_path.name} {release_error}",
                path=str(release_path),
                repair="Thêm releases/vX.Y.Z.md và bao gồm toàn bộ thay đổi từ tag trước đến bản phát hành này.",
            )
        )
    else:
        expected_title = f"# v{target_version} - "
        if not release_text.startswith(expected_title):
            issues.append(
                _issue(
                    "release_note.title",
                    message=f"release note title must start with {expected_title!r}",
                    path=str(release_path),
                    repair="Dùng định dạng tiêu đề '# vX.Y.Z - <một câu nêu lợi ích cho người dùng>'.",
                )
            )
        for heading in REQUIRED_RELEASE_HEADINGS:
            if heading not in release_text:
                issues.append(
                    _issue(
                        "release_note.heading",
                        message=f"missing heading: {heading}",
                        path=str(release_path),
                        repair="Sử dụng đúng mẫu cố định trong releases/README.md.",
                    )
                )
        if previous and previous not in release_text:
            issues.append(
                _issue(
                    "release_note.range",
                    message=f"previous tag {previous} not mentioned",
                    path=str(release_path),
                    repair="Trong mục '## Phạm vi phát hành' hãy ghi rõ phạm vi từ tag chính thức trước đó đến bản phát hành này.",
                )
            )
        if not any(word in release_text for word in AUTHOR_WORDS):
            issues.append(
                _issue(
                    "release_note.audience",
                    message="release note does not look author-facing",
                    path=str(release_path),
                    repair="Phần đầu ghi chú phát hành phải dùng ngôn ngữ ngữ cảnh dễ hiểu với tác giả truyện mạng (chứa từ khóa kiểm tra trong AUTHOR_WORDS).",
                )
            )

    changelog_path = repo_root / "CHANGELOG.md"
    changelog_text, changelog_error = _load_text(changelog_path)
    if changelog_error:
        issues.append(
            _issue(
                "changelog.missing",
                message=f"CHANGELOG.md {changelog_error}",
                path=str(changelog_path),
                repair="Thêm tệp CHANGELOG.md ghi nhận các thay đổi dễ thấy với người dùng của từng phiên bản chính thức.",
            )
        )
    else:
        current_changelog_section = _changelog_section(changelog_text, target_version)
        if not current_changelog_section:
            issues.append(
                _issue(
                    "changelog.version",
                    message=f"CHANGELOG.md missing v{target_version}",
                    path=str(changelog_path),
                    repair="Thêm mục nhỏ của phiên bản hiện tại vào CHANGELOG.md.",
                )
            )
        if previous and current_changelog_section and previous not in current_changelog_section:
            issues.append(
                _issue(
                    "changelog.range",
                    message=f"CHANGELOG.md does not mention previous tag {previous}",
                    path=str(changelog_path),
                    repair="Ghi rõ phạm vi phát hành trong mục nhỏ của phiên bản hiện tại.",
                )
            )

    return {
        "schema_version": "webnovel-release-notes-validator/v1",
        "ok": not issues,
        "root": str(repo_root),
        "version": target_version,
        "previous_tag": previous,
        "release_note": str(release_path),
        "changelog": str(changelog_path),
        "issues": issues,
    }


def format_report(report: dict[str, Any], output_format: str = "text") -> str:
    if output_format == "json":
        return json.dumps(report, ensure_ascii=False, indent=2)
    status = "OK" if report.get("ok") else "ERROR"
    lines = [
        f"{status} release notes",
        f"version: {report.get('version')}",
        f"previous_tag: {report.get('previous_tag') or 'unknown'}",
    ]
    for item in report.get("issues") or []:
        lines.append(f"ERROR {item.get('code')}: {item.get('message')}")
        if item.get("path"):
            lines.append(f"  path: {item.get('path')}")
        if item.get("repair"):
            lines.append(f"  repair: {item.get('repair')}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate author-facing release notes and changelog")
    parser.add_argument("--root", default="", help="Thư mục gốc của kho lưu trữ, mặc định tự suy luận")
    parser.add_argument("--version", default="", help="Phiên bản mục tiêu; mặc định đọc từ plugin.json")
    parser.add_argument("--previous-tag", default="", help="Tag chính thức trước đó; mặc định suy luận từ git tag")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args()

    report = validate_release_notes(
        args.root or None,
        version=args.version or None,
        previous_tag=args.previous_tag or None,
    )
    print(format_report(report, args.format))
    return 0 if report.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
