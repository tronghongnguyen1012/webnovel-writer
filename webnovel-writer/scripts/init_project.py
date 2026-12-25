#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script khởi tạo dự án truyện mạng

Mục tiêu:
- Tạo cấu trúc dự án chạy được (webnovel-project)
- Tạo/cập nhật .webnovel/state.json (cấu hình khởi tạo và mô hình đọc tương thích)
- Tạo các tệp mẫu cơ bản của bộ thiết lập và dàn ý (cho /webnovel-plan và /webnovel-write dùng)

Ghi chú:
- Script này là "cửa tạo tệp duy nhất được phép" của lệnh /webnovel-init (thống nhất với tài liệu của lệnh).
- Nội dung sinh ra chủ yếu là "khung mẫu", để AI/tác giả bổ sung sau; nhưng bảo đảm có đủ mọi tệp then chốt.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from typing import Any, Dict, List
import re

# Sửa lỗi bảo mật: import các hàm tiện ích an toàn
from security_utils import sanitize_commit_message, atomic_write_json, is_git_available
from project_locator import write_current_project_pointer
from genre_taxonomy import (
    find_profile_key,
    resolve_genre_input,
    resolve_template_stems,
    split_genre_input,
    template_label,
)


# Sửa lỗi tương thích mã hóa trên Windows
if sys.platform == "win32":
    enable_windows_utf8_stdio()


def _validate_initial_genre_source(genre: str) -> str:
    normalized = str(genre or "").strip()
    profile_key = find_profile_key(normalized)
    if profile_key:
        raise SystemExit(
            "Thể loại phải dùng tên tiếng Việt, không được dùng mã hồ sơ tiếng Anh "
            f"'{profile_key}'. Ví dụ: Quy tắc quái đàm, Huyền nghi, Huyền huyễn."
        )
    return normalized


def _read_text_if_exists(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def _write_text_if_missing(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return
    path.write_text(content, encoding="utf-8")


def _split_genre_keys(genre: str) -> list[str]:
    # Hỗ trợ thể loại kết hợp: A+B / A, B / A và B
    return split_genre_input(genre)


def _normalize_genre_key(key: str) -> str:
    stems = resolve_template_stems(key)
    return stems[0] if stems else key


def _apply_label_replacements(text: str, replacements: Dict[str, str]) -> str:
    if not text or not replacements:
        return text
    lines = text.splitlines()
    for i, line in enumerate(lines):
        stripped = line.lstrip()
        for label, value in replacements.items():
            if not value:
                continue
            prefix = f"- {label}:"
            if stripped.startswith(prefix):
                leading = line[: len(line) - len(stripped)]
                lines[i] = f"{leading}{prefix} {value}"
    return "\n".join(lines)


def _parse_tier_map(raw: str) -> Dict[str, str]:
    result: Dict[str, str] = {}
    if not raw:
        return result
    for part in raw.split(";"):
        part = part.strip()
        if not part:
            continue
        if ":" in part:
            key, val = part.split(":", 1)
            result[key.strip().lower()] = val.strip()
    return result


def _needs_protagonist_group(protagonist_structure: str) -> bool:
    text = (protagonist_structure or "").strip().lower()
    markers = (
        "nhóm nhân vật chính", "hai nhân vật chính", "song nhân vật chính",
        "nhiều nhân vật chính", "đa nhân vật chính", "quần tượng",
    )
    return any(marker in text for marker in markers)


def _needs_heroine_card(heroine_config: str, heroine_names: str) -> bool:
    text = (heroine_config or "").strip().lower()
    if text in {"không", "không có", "không nữ chính", "không có nữ chính", "none", "no heroine"}:
        return False
    return bool((heroine_names or "").strip() or text)


def _render_team_rows(names: List[str], roles: List[str]) -> List[str]:
    rows = []
    for idx, name in enumerate(names):
        role = roles[idx] if idx < len(roles) else ""
        rows.append(f"| {name} | {role or 'Tuyến chính/Tuyến phụ'} | | | |")
    return rows


def _ensure_state_schema(state: Dict[str, Any]) -> Dict[str, Any]:
    """Bảo đảm state.json có đủ tập trường mà kiến trúc v5.1 cần (giữ ở v5.4).

    Thay đổi ở v5.1:
    - entities_v3 và alias_index đã chuyển sang index.db, không còn lưu trong state.json
    - structured_relationships đã chuyển sang bảng relationships của index.db
    - state.json giữ gọn (< 5KB)
    """
    state.setdefault("project_info", {})
    state.setdefault("progress", {})
    state.setdefault("protagonist_state", {})
    state.setdefault("relationships", {})  # update_state.py cần trường này
    state.setdefault("disambiguation_warnings", [])
    state.setdefault("disambiguation_pending", [])
    state.setdefault("world_settings", {"power_system": [], "factions": [], "locations": []})
    state.setdefault("plot_threads", {"active_threads": [], "foreshadowing": []})
    state.setdefault("review_checkpoints", [])
    state.setdefault("chapter_meta", {})
    state.setdefault(
        "strand_tracker",
        {
            "last_quest_chapter": 0,
            "last_fire_chapter": 0,
            "last_constellation_chapter": 0,
            "current_dominant": "quest",
            "chapters_since_switch": 0,
            "history": [],
        },
    )
    # v5.1: entities_v3, alias_index, structured_relationships đã chuyển sang index.db
    # Không còn khởi tạo các trường này trong state.json

    # progress schema evolution
    state["progress"].setdefault("current_chapter", 0)
    state["progress"].setdefault("total_words", 0)
    state["progress"].setdefault("last_updated", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    state["progress"].setdefault("volumes_completed", [])
    state["progress"].setdefault("current_volume", 1)
    state["progress"].setdefault("volumes_planned", [])

    # protagonist schema evolution
    ps = state["protagonist_state"]
    ps.setdefault("name", "")
    ps.setdefault("power", {"realm": "", "layer": 1, "bottleneck": ""})
    ps.setdefault("location", {"current": "", "last_chapter": 0})
    ps.setdefault("golden_finger", {"name": "", "level": 1, "cooldown": 0, "skills": []})
    ps.setdefault("attributes", {})

    return state


def _build_master_outline(target_chapters: int, *, chapters_per_volume: int = 50) -> str:
    volumes = (target_chapters - 1) // chapters_per_volume + 1 if target_chapters > 0 else 1
    lines: list[str] = [
        "# Tổng cương",
        "",
        "> Tệp này là \"khung tổng cương\", dùng cho /webnovel-plan triển khai thành dàn ý quyển và dàn ý chương.",
        "",
        "## Cấu trúc quyển",
        "",
    ]

    for v in range(1, volumes + 1):
        start = (v - 1) * chapters_per_volume + 1
        end = min(v * chapters_per_volume, target_chapters)
        lines.extend(
            [
                f"### Quyển {v} (Chương {start}-{end})",
                "- Xung đột cốt lõi:",
                "- Điểm sảng then chốt:",
                "- Cao trào cuối quyển:",
                "- Nhân vật xuất hiện chính:",
                "- Phục bút then chốt (cài/thu hồi):",
                "",
            ]
        )

    return "\n".join(lines).rstrip() + "\n"


def _inject_volume_rows(template_text: str, target_chapters: int, *, chapters_per_volume: int = 50) -> str:
    """Chỉ chèn hàng của quyển đầu vào bảng quyển trong mẫu tổng cương (các quyển sau được ghi lại khi quy hoạch xong)."""
    lines = template_text.splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        if line.strip().startswith("| Số quyển"):
            header_idx = i
            break
    if header_idx is None:
        return template_text

    insert_idx = header_idx + 2 if header_idx + 1 < len(lines) else len(lines)
    end = min(chapters_per_volume, target_chapters) if target_chapters > 0 else chapters_per_volume
    rows = [f"| 1 | | Chương 1-{end} | | |"]

    # Tránh chèn trùng (nếu mẫu đã có hàng dữ liệu)
    existing = {line.strip() for line in lines}
    rows = [r for r in rows if r.strip() not in existing]
    return "\n".join(lines[:insert_idx] + rows + lines[insert_idx:])


def init_project(
    project_dir: str,
    title: str,
    genre: str,
    *,
    protagonist_name: str = "",
    target_words: int = 2_000_000,
    target_chapters: int = 600,
    golden_finger_name: str = "",
    golden_finger_type: str = "",
    golden_finger_style: str = "",
    core_selling_points: str = "",
    protagonist_structure: str = "",
    heroine_config: str = "",
    heroine_names: str = "",
    heroine_role: str = "",
    co_protagonists: str = "",
    co_protagonist_roles: str = "",
    antagonist_tiers: str = "",
    world_scale: str = "",
    factions: str = "",
    power_system_type: str = "",
    social_class: str = "",
    resource_distribution: str = "",
    gf_visibility: str = "",
    gf_irreversible_cost: str = "",
    protagonist_desire: str = "",
    protagonist_flaw: str = "",
    protagonist_archetype: str = "",
    antagonist_level: str = "",
    target_reader: str = "",
    platform: str = "",
    currency_system: str = "",
    currency_exchange: str = "",
    sect_hierarchy: str = "",
    cultivation_chain: str = "",
    cultivation_subtiers: str = "",
) -> None:
    project_path = Path(project_dir).expanduser().resolve()
    if ".claude" in project_path.parts:
        raise SystemExit("Từ chối khởi tạo dự án bên trong .claude. Hãy chọn thư mục khác.")
    genre = _validate_initial_genre_source(genre)
    genre_resolution = resolve_genre_input(genre)
    canonical_genre = genre_resolution.canonical_genre or genre
    project_path.mkdir(parents=True, exist_ok=True)

    # Cấu trúc thư mục (tương thích cả "thư mục quyển" lẫn mở rộng về sau)
    directories = [
        ".webnovel/backups",
        ".webnovel/archive",
        ".webnovel/summaries",
        "Thiết-lập",
        "Dàn-ý",
        "Chính-văn",
        "Báo-cáo-thẩm-định",
    ]
    for dir_path in directories:
        (project_path / dir_path).mkdir(parents=True, exist_ok=True)

    # state.json (tạo mới hoặc bổ sung phần thiếu)
    state_path = project_path / ".webnovel" / "state.json"
    if state_path.exists():
        try:
            state: Dict[str, Any] = json.loads(state_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            corrupt_path = state_path.with_name(f"state.corrupt_{timestamp}.json")
            shutil.copy2(state_path, corrupt_path)
            print(f"⚠️ state.json gốc đã hỏng, đã lưu thành {corrupt_path} để xử lý khẩn cấp thủ công")
            state = {}
    else:
        state = {}

    state = _ensure_state_schema(state)
    created_at = state.get("project_info", {}).get("created_at") or datetime.now().strftime("%Y-%m-%d")

    state["project_info"].update(
        {
            "title": title,
            "genre": canonical_genre,
            "genre_label": genre,
            "genre_tags": {
                "route": genre_resolution.route_tags,
                "trope": genre_resolution.trope_tags,
                "format": genre_resolution.format_tags,
                "templates": [template_label(name) for name in genre_resolution.template_files],
            },
            "created_at": created_at,
            "target_words": int(target_words),
            "target_chapters": int(target_chapters),
            # Các trường dưới đây là "siêu thông tin khởi tạo", không ảnh hưởng script lúc chạy
            "golden_finger_name": golden_finger_name,
            "golden_finger_type": golden_finger_type,
            "golden_finger_style": golden_finger_style,
            "core_selling_points": core_selling_points,
            "protagonist_structure": protagonist_structure,
            "heroine_config": heroine_config,
            "heroine_names": heroine_names,
            "heroine_role": heroine_role,
            "co_protagonists": co_protagonists,
            "co_protagonist_roles": co_protagonist_roles,
            "antagonist_tiers": antagonist_tiers,
            "world_scale": world_scale,
            "factions": factions,
            "power_system_type": power_system_type,
            "social_class": social_class,
            "resource_distribution": resource_distribution,
            "gf_visibility": gf_visibility,
            "gf_irreversible_cost": gf_irreversible_cost,
            "target_reader": target_reader,
            "platform": platform,
            "currency_system": currency_system,
            "currency_exchange": currency_exchange,
            "sect_hierarchy": sect_hierarchy,
            "cultivation_chain": cultivation_chain,
            "cultivation_subtiers": cultivation_subtiers,
        }
    )

    if protagonist_name:
        state["protagonist_state"]["name"] = protagonist_name

    gf_type_norm = (golden_finger_type or "").strip()
    if gf_type_norm in {"không", "không có", "không bàn tay vàng", "không có bàn tay vàng", "none"}:
        state["protagonist_state"]["golden_finger"]["name"] = "Không có bàn tay vàng"
        state["protagonist_state"]["golden_finger"]["level"] = 0
        state["protagonist_state"]["golden_finger"]["cooldown"] = 0
    elif golden_finger_name:
        state["protagonist_state"]["golden_finger"]["name"] = golden_finger_name

    # Bảo đảm trường golden_finger tồn tại và sửa được
    if not state["protagonist_state"]["golden_finger"].get("name"):
        state["protagonist_state"]["golden_finger"]["name"] = "Bàn tay vàng chưa đặt tên"

    state["progress"]["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    state_path.parent.mkdir(parents=True, exist_ok=True)
    # Dùng ghi nguyên tử (khởi tạo thì không cần sao lưu tệp cũ)
    atomic_write_json(state_path, state, use_lock=True, backup=False)

    # Đọc mẫu có sẵn (tùy chọn)
    script_dir = Path(__file__).resolve().parent
    templates_dir = script_dir.parent / "templates"
    output_templates_dir = templates_dir / "output"
    genre_key = (genre or "").strip()
    template_files = list(genre_resolution.template_files)
    if not template_files:
        template_files = [f"{_normalize_genre_key(k).replace(' ', '-')}.md" for k in _split_genre_keys(genre_key)]
    genre_templates = []
    seen = set()
    for template_file in template_files:
        if not template_file or template_file in seen:
            continue
        seen.add(template_file)
        template_text = _read_text_if_exists(templates_dir / "genres" / template_file)
        if template_text:
            genre_templates.append(template_text.strip())
    genre_template = "\n\n---\n\n".join(genre_templates)
    output_worldview = _read_text_if_exists(output_templates_dir / "Thiết-lập-Thế-giới-quan.md")
    output_power = _read_text_if_exists(output_templates_dir / "Thiết-lập-Hệ-thống-sức-mạnh.md")
    output_protagonist = _read_text_if_exists(output_templates_dir / "Thiết-lập-Hồ-sơ-nhân-vật-chính.md")
    output_heroine = _read_text_if_exists(output_templates_dir / "Thiết-lập-Hồ-sơ-nữ-chính.md")
    output_team = _read_text_if_exists(output_templates_dir / "Thiết-lập-Nhóm-nhân-vật-chính.md")
    output_outline = _read_text_if_exists(output_templates_dir / "Dàn-ý-Tổng-cương.md")
    output_antagonist = _read_text_if_exists(output_templates_dir / "Thiết-lập-Thiết-kế-phản-diện.md")

    # Các tệp cơ bản (chỉ tạo khi thiếu, tránh ghi đè nội dung đã có)
    now = datetime.now().strftime("%Y-%m-%d")

    worldview_content = output_worldview.strip() if output_worldview else ""
    if not worldview_content:
        worldview_content = "\n".join(
            [
                "# Thế giới quan",
                "",
                f"> Dự án: {title} | Thể loại: {genre} | Ngày tạo: {now}",
                "",
                "## Thế giới quan trong một câu",
                "- (Mô tả quy tắc cốt lõi và điểm thu hút của thế giới trong một câu)",
                "",
                "## Quy tắc cốt lõi (Thiết lập là vật lý)",
                "- Quy tắc 1:",
                "- Quy tắc 2:",
                "- Quy tắc 3:",
                "",
                "## Thế lực và Địa lý (Bản tóm lược)",
                "- Thế lực chính:",
                "- Địa điểm then chốt:",
                "",
                "## Mẫu thể loại tham khảo (có thể xóa/chỉnh sửa)",
                "",
                (genre_template.strip() + "\n") if genre_template else "(Không tìm thấy mẫu thể loại tương ứng, có thể tự bổ sung)\n",
            ]
        ).rstrip() + "\n"
    else:
        worldview_content = _apply_label_replacements(
            worldview_content,
            {
                "Số lượng đại lục/vị diện": world_scale,
                "Thế lực cốt lõi": factions,
                "Tầng lớp xã hội": social_class,
                "Quy tắc phân phối tài nguyên": resource_distribution,
                "Phân cấp tông môn/tổ chức": sect_hierarchy,
                "Hệ thống tiền tệ": currency_system,
                "Quy tắc quy đổi": currency_exchange,
            },
        )
        if genre_template:
            worldview_content = (
                worldview_content.rstrip()
                + "\n\n## Mẫu thể loại tham khảo (có thể xóa/chỉnh sửa)\n\n"
                + genre_template.strip()
                + "\n"
            )
    _write_text_if_missing(
        project_path / "Thiết-lập" / "Thế-giới-quan.md",
        worldview_content,
    )

    power_content = output_power.strip() if output_power else ""
    if not power_content:
        power_content = "\n".join(
            [
                "# Hệ thống sức mạnh",
                "",
                f"> Dự án: {title} | Thể loại: {genre} | Ngày tạo: {now}",
                "",
                "## Phân chia cấp bậc / cảnh giới",
                "- (Liệt kê các cấp bậc từ yếu đến mạnh, kèm điều kiện đột phá và cái giá)",
                "",
                "## Quy tắc kỹ năng / chiêu thức",
                "- Cách đạt được:",
                "- Chi phí và tác dụng phụ:",
                "- Thăng cấp và kết hợp:",
                "",
                "## Điều cấm kỵ (chống vỡ thiết lập)",
                "- Chưa đạt cấp bậc không được dùng năng lực bậc cao (thiết lập là vật lý)",
                "- Năng lực mới thêm phải khai báo và nhập kho (phát minh phải khai báo)",
                "",
            ]
        ).rstrip() + "\n"
    else:
        power_content = _apply_label_replacements(
            power_content,
            {
                "Loại hình hệ thống": power_system_type,
                "Chuỗi cảnh giới điển hình (tùy chọn)": cultivation_chain,
                "Phân chia tiểu cảnh giới": cultivation_subtiers,
            },
        )
    _write_text_if_missing(
        project_path / "Thiết-lập" / "Hệ-thống-sức-mạnh.md",
        power_content,
    )

    protagonist_content = output_protagonist.strip() if output_protagonist else ""
    if not protagonist_content:
        protagonist_content = "\n".join(
            [
                "# Thẻ nhân vật chính",
                "",
                f"> Nhân vật chính: {protagonist_name or '(chờ điền)'} | Dự án: {title} | Ngày tạo: {now}",
                "",
                "## Ba yếu tố cốt lõi",
                f"- Khát vọng: {protagonist_desire or '(chờ điền)'}",
                f"- Điểm yếu: {protagonist_flaw or '(chờ điền)'}",
                f"- Hình mẫu nhân vật: {protagonist_archetype or '(chờ điền)'}",
                "",
                "## Trạng thái ban đầu (Mở màn)",
                "- Thân phận:",
                "- Tài nguyên:",
                "- Ràng buộc:",
                "",
                "## Tổng quan bàn tay vàng",
                f"- Tên gọi: {golden_finger_name or '(chờ điền)'}",
                f"- Loại hình: {golden_finger_type or '(chờ điền)'}",
                f"- Phong cách: {golden_finger_style or '(chờ điền)'}",
                "- Đường cong trưởng thành:",
                "",
            ]
        ).rstrip() + "\n"
    else:
        protagonist_content = _apply_label_replacements(
            protagonist_content,
            {
                "Họ tên": protagonist_name,
                "Khát vọng thật sự (có thể không tự biết)": protagonist_desire,
                "Khuyết điểm tính cách": protagonist_flaw,
            },
        )
    _write_text_if_missing(
        project_path / "Thiết-lập" / "Hồ-sơ-nhân-vật-chính.md",
        protagonist_content,
    )

    heroine_content = output_heroine.strip() if output_heroine else ""
    if heroine_content and _needs_heroine_card(heroine_config, heroine_names):
        heroine_content = _apply_label_replacements(
            heroine_content,
            {
                "Họ tên": heroine_names,
                "Định vị quan hệ với nhân vật chính (đối thủ/đồng minh/đồng mưu/kìm chế)": heroine_role,
            },
        )
        _write_text_if_missing(project_path / "Thiết-lập" / "Hồ-sơ-nữ-chính.md", heroine_content)

    team_content = output_team.strip() if output_team else ""
    if team_content and _needs_protagonist_group(protagonist_structure):
        names = [n.strip() for n in co_protagonists.split(",") if n.strip()] if co_protagonists else []
        roles = [r.strip() for r in co_protagonist_roles.split(",") if r.strip()] if co_protagonist_roles else []
        if names:
            lines = team_content.splitlines()
            new_rows = _render_team_rows(names, roles)
            replaced = False
            out_lines: List[str] = []
            for line in lines:
                if line.strip().startswith("| Nhân vật chính A"):
                    out_lines.extend(new_rows)
                    replaced = True
                    continue
                if replaced and line.strip().startswith("| Nhân vật chính"):
                    continue
                out_lines.append(line)
            team_content = "\n".join(out_lines)
        _write_text_if_missing(
            project_path / "Thiết-lập" / "Nhóm-nhân-vật-chính.md",
            team_content,
        )

    antagonist_content = output_antagonist.strip() if output_antagonist else ""
    if not antagonist_content:
        antagonist_content = "\n".join(
            [
                "# Thiết kế phản diện",
                "",
                f"> Dự án: {title} | Ngày tạo: {now}",
                "",
                f"- Cấp bậc phản diện: {antagonist_level or '(chờ điền)'}",
                "- Động cơ:",
                "- Tài nguyên / Thế lực:",
                "- Quan hệ đối chiếu với nhân vật chính:",
                "- Kết cục:",
                "",
            ]
        ).rstrip() + "\n"
    else:
        tier_map = _parse_tier_map(antagonist_tiers)
        if tier_map:
            lines = antagonist_content.splitlines()
            out_lines = []
            for line in lines:
                tier_label, stage = next(
                    (
                        (label, phase)
                        for label, phase in (
                            ("Tiểu phản diện", "Giai đoạn đầu"),
                            ("Trung phản diện", "Giai đoạn giữa"),
                            ("Đại phản diện", "Giai đoạn sau"),
                        )
                        if line.strip().startswith(f"| {label}")
                    ),
                    ("", ""),
                )
                if tier_label:
                    out_lines.append(f"| {tier_label} | {tier_map.get(tier_label.lower(), '')} | {stage} | | |")
                    continue
                out_lines.append(line)
            antagonist_content = "\n".join(out_lines)
    _write_text_if_missing(project_path / "Thiết-lập" / "Thiết-kế-phản-diện.md", antagonist_content)

    outline_content = output_outline.strip() if output_outline else ""
    if outline_content:
        outline_content = _inject_volume_rows(outline_content, int(target_chapters)).rstrip() + "\n"
    else:
        outline_content = _build_master_outline(int(target_chapters))
    _write_text_if_missing(project_path / "Dàn-ý" / "Tổng-cương.md", outline_content)

    # Tạo mẫu biến môi trường (không ghi khóa thật)
    _write_text_if_missing(
        project_path / ".env.example",
        "\n".join(
            [
                "# Mẫu cấu hình Webnovel Writer (sao chép thành .env rồi điền thông tin)",
                "# Lưu ý: Tuyệt đối không commit tệp .env chứa API_KEY thật lên kho mã nguồn.",
                "",
                "# Embedding",
                "EMBED_BASE_URL=https://api-inference.modelscope.cn/v1",
                "EMBED_MODEL=Qwen/Qwen3-Embedding-8B",
                "EMBED_API_KEY=",
                "",
                "# Rerank",
                "RERANK_BASE_URL=https://api.jina.ai/v1",
                "RERANK_MODEL=jina-reranker-v3",
                "RERANK_API_KEY=",
                "",
            ]
        )
        + "\n",
    )

    # Khởi tạo Git (chỉ khi trong thư mục dự án chưa có .git và máy có Git)
    git_dir = project_path / ".git"
    if not git_dir.exists():
        if not is_git_available():
            print("\n⚠️  Git không khả dụng, bỏ qua khởi tạo kiểm soát phiên bản")
            print("💡 Để bật kiểm soát phiên bản bằng Git, hãy cài đặt Git: https://git-scm.com/")
        else:
            print("\nĐang khởi tạo kho Git...")
            try:
                subprocess.run(["git", "init"], cwd=project_path, check=True, capture_output=True, text=True)

                gitignore_file = project_path / ".gitignore"
                if not gitignore_file.exists():
                    gitignore_file.write_text(
                        """# Python
__pycache__/
*.py[cod]
*.so

# Env (keep .env.example)
.env
.env.*
!.env.example

# Temporary files
*.tmp
*.bak
.DS_Store

# IDE
.vscode/
.idea/

# Don't ignore .webnovel (we need to track state.json)
# But ignore cache files
.webnovel/context_cache.json
.webnovel/*.lock
.webnovel/*.bak
""",
                        encoding="utf-8",
                    )

                subprocess.run(["git", "add", "."], cwd=project_path, check=True, capture_output=True)
                # Sửa lỗi bảo mật: làm sạch title để chống chèn lệnh
                safe_title = sanitize_commit_message(title)
                subprocess.run(
                    ["git", "commit", "-m", f"Khởi tạo dự án truyện mạng: {safe_title}"],
                    cwd=project_path,
                    check=True,
                    capture_output=True,
                )
                print("Đã khởi tạo Git.")
            except subprocess.CalledProcessError as e:
                print(f"Khởi tạo Git thất bại (không nghiêm trọng): {e}")

    # Ghi con trỏ dự án mặc định của không gian làm việc (không chặn luồng)
    try:
        pointer_file = write_current_project_pointer(project_path)
        if pointer_file is not None:
            print(f"Đã cập nhật con trỏ dự án mặc định: {pointer_file}")
    except Exception as e:
        print(f"Cập nhật con trỏ dự án mặc định thất bại (không nghiêm trọng): {e}")

    print(f"\nĐã khởi tạo dự án tại: {project_path}")
    print("Các tệp chính:")
    print(" - .webnovel/state.json")
    print(" - Thiết-lập/Thế-giới-quan.md")
    print(" - Thiết-lập/Hệ-thống-sức-mạnh.md")
    print(" - Thiết-lập/Hồ-sơ-nhân-vật-chính.md")
    print(" - Dàn-ý/Tổng-cương.md")


def main() -> None:
    parser = argparse.ArgumentParser(description="Script khởi tạo dự án truyện mạng (tạo cấu trúc dự án + state.json + mẫu cơ bản)")
    parser.add_argument("project_dir", help="Thư mục dự án (khuyến nghị ./webnovel-project)")
    parser.add_argument("title", help="Tên truyện")
    parser.add_argument(
        "genre",
        help="Thể loại, có thể ghép bằng '+' như 'Đô thị não động+Quy tắc quái đàm'; ví dụ: Tiên hiệp, Dòng hệ thống, Đô thị dị năng, Ngôn tình cổ đại, Đề tài hiện thực",
    )

    parser.add_argument("--protagonist-name", default="", help="Tên nhân vật chính")
    parser.add_argument("--target-words", type=int, default=2_000_000, help="Tổng số chữ mục tiêu (mặc định 2000000)")
    parser.add_argument("--target-chapters", type=int, default=600, help="Tổng số chương mục tiêu (mặc định 600)")

    parser.add_argument("--golden-finger-name", default="", help="Tên gọi bàn tay vàng / tên hệ thống (khuyến nghị dùng tên hiển thị cho độc giả)")
    parser.add_argument("--golden-finger-type", default="", help="Loại hình bàn tay vàng (ví dụ: hệ thống / giám định / điểm danh)")
    parser.add_argument("--golden-finger-style", default="", help="Phong cách bàn tay vàng (ví dụ: công cụ lạnh lùng / mồm độc châm biếm)")
    parser.add_argument("--core-selling-points", default="", help="Điểm bán cốt lõi (phân tách bằng dấu phẩy)")
    parser.add_argument("--protagonist-structure", default="", help="Cấu trúc nhân vật chính (một nhân vật chính / nhiều nhân vật chính)")
    parser.add_argument("--heroine-config", default="", help="Cấu hình nữ chính (không nữ chính / một nữ chính / nhiều nữ chính)")
    parser.add_argument("--heroine-names", default="", help="Tên nữ chính (nhiều người phân tách bằng dấu phẩy)")
    parser.add_argument("--heroine-role", default="", help="Định vị nữ chính (tuyến sự nghiệp / tuyến tình cảm / tuyến đối kháng)")
    parser.add_argument("--co-protagonists", default="", help="Tên các nhân vật chính phụ (phân tách bằng dấu phẩy)")
    parser.add_argument("--co-protagonist-roles", default="", help="Định vị các nhân vật chính phụ (phân tách bằng dấu phẩy)")
    parser.add_argument("--antagonist-tiers", default="", help="Phân tầng phản diện (ví dụ: tiểu phản diện:Trương Tam;trung phản diện:Lý Tứ;đại phản diện:Vương Ngũ)")
    parser.add_argument("--world-scale", default="", help="Quy mô thế giới")
    parser.add_argument("--factions", default="", help="Cục diện thế lực / thế lực cốt lõi")
    parser.add_argument("--power-system-type", default="", help="Loại hình hệ thống sức mạnh")
    parser.add_argument("--social-class", default="", help="Tầng lớp xã hội")
    parser.add_argument("--resource-distribution", default="", help="Phân bổ tài nguyên")
    parser.add_argument("--gf-visibility", default="", help="Mức độ công khai của bàn tay vàng (lộ bài / nửa lộ / giấu bài)")
    parser.add_argument("--gf-irreversible-cost", default="", help="Cái giá bất khả nghịch của bàn tay vàng")
    parser.add_argument("--currency-system", default="", help="Hệ thống tiền tệ")
    parser.add_argument("--currency-exchange", default="", help="Quy tắc quy đổi / mệnh giá tiền tệ")
    parser.add_argument("--sect-hierarchy", default="", help="Thứ bậc tông môn / tổ chức")
    parser.add_argument("--cultivation-chain", default="", help="Chuỗi cảnh giới điển hình")
    parser.add_argument("--cultivation-subtiers", default="", help="Phân chia tiểu cảnh giới (Sơ/Trung/Hậu/Đỉnh...)")

    # Tham số tùy chọn của chế độ sâu (để điền sẵn mẫu)
    parser.add_argument("--protagonist-desire", default="", help="Khát vọng cốt lõi của nhân vật chính (chế độ sâu)")
    parser.add_argument("--protagonist-flaw", default="", help="Điểm yếu tính cách của nhân vật chính (chế độ sâu)")
    parser.add_argument("--protagonist-archetype", default="", help="Hình mẫu nhân vật chính (chế độ sâu)")
    parser.add_argument("--antagonist-level", default="", help="Cấp bậc phản diện (chế độ sâu)")
    parser.add_argument("--target-reader", default="", help="Độc giả mục tiêu (chế độ sâu)")
    parser.add_argument("--platform", default="", help="Nền tảng phát hành (chế độ sâu)")

    args = parser.parse_args()

    init_project(
        args.project_dir,
        args.title,
        args.genre,
        protagonist_name=args.protagonist_name,
        target_words=args.target_words,
        target_chapters=args.target_chapters,
        golden_finger_name=args.golden_finger_name,
        golden_finger_type=args.golden_finger_type,
        golden_finger_style=args.golden_finger_style,
        core_selling_points=args.core_selling_points,
        protagonist_structure=args.protagonist_structure,
        heroine_config=args.heroine_config,
        heroine_names=args.heroine_names,
        heroine_role=args.heroine_role,
        co_protagonists=args.co_protagonists,
        co_protagonist_roles=args.co_protagonist_roles,
        antagonist_tiers=args.antagonist_tiers,
        world_scale=args.world_scale,
        factions=args.factions,
        power_system_type=args.power_system_type,
        social_class=args.social_class,
        resource_distribution=args.resource_distribution,
        gf_visibility=args.gf_visibility,
        gf_irreversible_cost=args.gf_irreversible_cost,
        protagonist_desire=args.protagonist_desire,
        protagonist_flaw=args.protagonist_flaw,
        protagonist_archetype=args.protagonist_archetype,
        antagonist_level=args.antagonist_level,
        target_reader=args.target_reader,
        platform=args.platform,
        currency_system=args.currency_system,
        currency_exchange=args.currency_exchange,
        sect_hierarchy=args.sect_hierarchy,
        cultivation_chain=args.cultivation_chain,
        cultivation_subtiers=args.cultivation_subtiers,
    )


if __name__ == "__main__":
    main()
