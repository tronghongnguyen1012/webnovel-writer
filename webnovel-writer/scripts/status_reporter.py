#!/usr/bin/env python3
"""
Hệ thống báo cáo trạng thái trực quan (Status Reporter)

Ý tưởng cốt lõi: đối mặt 1000 chương, tác giả sẽ lạc lối. Cần khả năng "nhìn toàn cảnh".

Chức năng:
1. Phân tích độ hoạt động nhân vật: nhân vật nào quá lâu không xuất hiện (thống kê vắng mặt)
2. Phân tích độ sâu phục bút: hố nào đào quá lâu (quá 200 nghìn chữ chưa thu) + xếp hạng độ khẩn
3. Phân bố nhịp điểm sảng: tần suất cao trào trong toàn truyện (biểu đồ nhiệt)
4. Thống kê phân bố số chữ: số chữ theo từng quyển, từng phần
5. Đồ thị quan hệ nhân vật: xu hướng thiện cảm/thù hận
6. Phân tích nhịp Strand Weave: tỷ lệ ba tuyến Quest/Fire/Constellation
7. Xếp hạng độ khẩn của phục bút: tính ưu tiên theo hệ ba tầng (cốt lõi/tuyến phụ/trang trí)

Định dạng đầu ra:
  - Báo cáo Markdown (.webnovel/health_report.md)
  - Có biểu đồ Mermaid (sơ đồ quan hệ nhân vật, biểu đồ nhiệt điểm sảng)

Cách dùng:
  # Tạo báo cáo sức khỏe đầy đủ
  python status_reporter.py --output .webnovel/health_report.md

  # Chỉ phân tích độ hoạt động nhân vật
  python status_reporter.py --focus characters

  # Chỉ phân tích phục bút
  python status_reporter.py --focus foreshadowing

  # Chỉ phân tích nhịp điểm sảng
  python status_reporter.py --focus pacing

  # Phân tích nhịp Strand Weave
  python status_reporter.py --focus strand

Ví dụ báo cáo:
  # Báo cáo sức khỏe toàn truyện

  ## 📊 Dữ liệu cơ bản

  - **Tổng số chương**: 450 chương
  - **Tổng số chữ**: 1,985,432 chữ
  - **Trung bình chữ/chương**: 4,412 chữ
  - **Tiến độ sáng tác**: 99.3% (mục tiêu 2 triệu chữ)

  ## ⚠️ Nhân vật vắng mặt lâu (3 người)

  | Nhân vật | Xuất hiện gần nhất | Số chương vắng | Trạng thái |
  |------|---------|---------|------|
  | Lý Tuyết | Chương 350 | 100 chương | 🔴 Vắng mặt nghiêm trọng |
  | Môn chủ Huyết Sát Môn | Chương 300 | 150 chương | 🔴 Vắng mặt nghiêm trọng |
  | Tông chủ Thiên Vân Tông | Chương 400 | 50 chương | 🟡 Vắng mặt nhẹ |

  ## ⚠️ Phục bút quá hạn (2 mục)

  | Nội dung phục bút | Chương cài | Số chương đã qua | Trạng thái |
  |---------|---------|---------|------|
  | "Bí mật minh văn trong bảo khố nhà họ Lâm" | Chương 200 | 250 chương | 🔴 Quá hạn nghiêm trọng |
  | "Lai lịch miếng ngọc bội bí ẩn" | Chương 270 | 180 chương | 🟡 Quá hạn nhẹ |

  ## 📈 Phân bố nhịp điểm sảng

  ```
  Chương 1-100     ████████████ Xuất sắc (1200 chữ/điểm sảng)
  Chương 101-200   ██████████ Tốt (1500 chữ/điểm sảng)
  Chương 201-300   ████████ Tốt (1600 chữ/điểm sảng)
  Chương 301-400   ████ Hơi thấp (2200 chữ/điểm sảng) ⚠️
  Chương 401-450   ██████ Tốt (1550 chữ/điểm sảng)
  ```

  ## 💑 Xu hướng quan hệ nhân vật

  ```mermaid
  graph LR
    Nhân vật chính -->|thiện cảm 95| Lý Tuyết
    Nhân vật chính -->|thiện cảm 60| Mộ Dung Tuyết
    Nhân vật chính -->|thù hận 100| Huyết Sát Môn
  ```
"""

import json
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from datetime import datetime
from collections import defaultdict
from project_locator import resolve_project_root
from chapter_paths import extract_chapter_num_from_filename
from runtime_compat import enable_windows_utf8_stdio

# Import cấu hình
try:
    from data_modules.config import get_config, DataModulesConfig
    from data_modules.index_manager import IndexManager
    from data_modules.text_utils import count_chapter_words
    from data_modules.state_validator import (
        get_chapter_meta_entry,
        is_resolved_foreshadowing_status,
        normalize_foreshadowing_tier,
        normalize_state_runtime_sections,
        resolve_chapter_field,
        to_positive_int,
    )
except ImportError:
    from scripts.data_modules.config import get_config, DataModulesConfig
    from scripts.data_modules.index_manager import IndexManager
    from scripts.data_modules.text_utils import count_chapter_words
    from scripts.data_modules.state_validator import (
        get_chapter_meta_entry,
        is_resolved_foreshadowing_status,
        normalize_foreshadowing_tier,
        normalize_state_runtime_sections,
        resolve_chapter_field,
        to_positive_int,
    )

def _is_resolved_foreshadowing_status(raw_status: Any) -> bool:
    """Xét phục bút đã thu hồi chưa (tương thích trường cũ và từ đồng nghĩa)."""
    return is_resolved_foreshadowing_status(raw_status)

def _enable_windows_utf8_stdio() -> None:
    """Bật đầu ra UTF-8 trên Windows; bỏ qua trong môi trường pytest để tránh xung đột bắt đầu ra."""
    enable_windows_utf8_stdio(skip_in_pytest=True)


class StatusReporter:
    """Trình tạo báo cáo trạng thái"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.config = get_config(self.project_root)
        self.state_file = self.project_root / ".webnovel/state.json"
        self.chapters_dir = self.project_root / "Chính-văn"

        self.state = None
        self.chapters_data = []
        self._reading_power_cache: Dict[int, Optional[Dict[str, Any]]] = {}

        # Có từ v5.1: dùng IndexManager để đọc thực thể
        self._index_manager = IndexManager(self.config)

    def _extract_stats_field(self, content: str, field_name: str) -> str:
        """
        Rút giá trị trường từ khối "Thống kê chương này", ví dụ:
        - **Strand chủ đạo**: quest
        """
        pattern = rf"^\s*-\s*\*\*{re.escape(field_name)}\*\*\s*:\s*(.+?)\s*$"
        for line in content.splitlines():
            m = re.match(pattern, line)
            if m:
                return m.group(1).strip()
        return ""

    def load_state(self) -> bool:
        """Nạp state.json"""
        if not self.state_file.exists():
            print(f"❌ Tệp trạng thái không tồn tại: {self.state_file}")
            return False

        with open(self.state_file, 'r', encoding='utf-8') as f:
            self.state = json.load(f)

        if isinstance(self.state, dict):
            self.state = normalize_state_runtime_sections(self.state)

        return True

    def _to_positive_int(self, value: Any) -> Optional[int]:
        """Phân tích đầu vào thành số nguyên dương; thất bại thì trả về None."""
        return to_positive_int(value)

    def _normalize_foreshadowing_tier(self, raw_tier: Any) -> Tuple[str, float]:
        """Chuẩn hóa tầng phục bút và trả về trọng số tương ứng."""
        tier = normalize_foreshadowing_tier(raw_tier)

        if tier == "cốt lõi":
            return "cốt lõi", self.config.foreshadowing_tier_weight_core
        if tier == "trang trí":
            return "trang trí", self.config.foreshadowing_tier_weight_decor
        return "tuyến phụ", self.config.foreshadowing_tier_weight_sub

    def _resolve_chapter_field(self, item: Dict[str, Any], keys: List[str]) -> Optional[int]:
        """Đọc số chương theo thứ tự các key ứng viên."""
        return resolve_chapter_field(item, keys)

    def _collect_foreshadowing_records(self) -> List[Dict[str, Any]]:
        """Gom phục bút chưa thu hồi, dựng bản ghi phân tích từ các trường thật."""
        if not self.state:
            return []

        current_chapter = self.state.get("progress", {}).get("current_chapter", 0)
        plot_threads = self.state.get("plot_threads", {}) if isinstance(self.state.get("plot_threads"), dict) else {}
        foreshadowing = plot_threads.get("foreshadowing", [])
        if not isinstance(foreshadowing, list):
            return []

        records: List[Dict[str, Any]] = []
        for item in foreshadowing:
            if not isinstance(item, dict):
                continue
            if _is_resolved_foreshadowing_status(item.get("status")):
                continue

            content = str(item.get("content") or "").strip() or "[Phục bút chưa đặt tên]"
            tier, weight = self._normalize_foreshadowing_tier(item.get("tier"))

            planted_chapter = self._resolve_chapter_field(
                item,
                [
                    "planted_chapter",
                    "added_chapter",
                    "source_chapter",
                    "start_chapter",
                    "chapter",
                ],
            )
            target_chapter = self._resolve_chapter_field(
                item,
                [
                    "target_chapter",
                    "due_chapter",
                    "deadline_chapter",
                    "resolve_by_chapter",
                    "target",
                ],
            )

            elapsed = None
            if planted_chapter is not None:
                elapsed = max(0, current_chapter - planted_chapter)

            remaining = None
            if target_chapter is not None:
                remaining = target_chapter - current_chapter

            if remaining is not None and remaining < 0:
                overtime_status = "🔴 Đã quá hạn"
            elif elapsed is None:
                overtime_status = "⚪ Thiếu dữ liệu"
            else:
                overtime_status = self._get_foreshadowing_status(elapsed)

            urgency: Optional[float] = None
            if (
                planted_chapter is not None
                and target_chapter is not None
                and target_chapter > planted_chapter
                and elapsed is not None
            ):
                urgency = round((elapsed / (target_chapter - planted_chapter)) * weight, 2)
            elif (
                planted_chapter is not None
                and target_chapter is not None
                and target_chapter <= planted_chapter
                and elapsed is not None
            ):
                urgency = round(weight * 2.0, 2)

            if remaining is not None and remaining < 0:
                urgency_status = "🔴 Đã quá hạn"
            elif urgency is None:
                urgency_status = "⚪ Thiếu dữ liệu"
            else:
                urgency_status = self._get_urgency_status(urgency, remaining if remaining is not None else 0)

            records.append(
                {
                    "content": content,
                    "tier": tier,
                    "weight": weight,
                    "planted_chapter": planted_chapter,
                    "target_chapter": target_chapter,
                    "elapsed": elapsed,
                    "remaining": remaining,
                    "status": overtime_status,
                    "urgency": urgency,
                    "urgency_status": urgency_status,
                }
            )

        return records

    def _get_chapter_meta(self, chapter: int) -> Dict[str, Any]:
        """Đọc chapter_meta của chương chỉ định (hỗ trợ cả hai dạng key 0001/1)."""
        if not self.state:
            return {}
        return get_chapter_meta_entry(self.state, chapter)

    def _parse_pattern_count(self, raw_value: Any) -> Optional[int]:
        """Phân tích số lượng mô thức điểm sảng, thất bại thì trả về None."""
        if raw_value is None:
            return None

        if isinstance(raw_value, list):
            patterns = [str(x).strip() for x in raw_value if str(x).strip()]
            return len(set(patterns))

        if isinstance(raw_value, str):
            text = raw_value.strip()
            if not text:
                return None
            parts = [p.strip() for p in re.split(r"[、,，/|+；;]+", text) if p.strip()]
            if parts:
                return len(set(parts))
            return 1

        return None

    def _get_chapter_reading_power_cached(self, chapter: int) -> Optional[Dict[str, Any]]:
        """Đọc và đệm chapter_reading_power."""
        if chapter in self._reading_power_cache:
            return self._reading_power_cache[chapter]

        try:
            record = self._index_manager.get_chapter_reading_power(chapter)
        except Exception:
            record = None

        self._reading_power_cache[chapter] = record
        return record

    def _get_chapter_cool_points(self, chapter: int, chapter_data: Dict[str, Any]) -> Tuple[Optional[int], str]:
        """Lấy số điểm sảng của một chương (ưu tiên siêu dữ liệu thật)."""
        reading_power = self._get_chapter_reading_power_cached(chapter)
        if isinstance(reading_power, dict):
            count = self._parse_pattern_count(reading_power.get("coolpoint_patterns"))
            if count is not None:
                return count, "chapter_reading_power"

        chapter_meta = self._get_chapter_meta(chapter)
        for key in ("coolpoint_patterns", "coolpoint_pattern", "cool_point_patterns", "cool_point_pattern", "patterns", "pattern"):
            count = self._parse_pattern_count(chapter_meta.get(key))
            if count is not None:
                return count, "chapter_meta"

        count = self._parse_pattern_count(chapter_data.get("cool_point"))
        if count is not None:
            return count, "chapter_stats"

        return None, "none"

    def scan_chapters(self):
        """Quét mọi tệp chương"""
        if not self.chapters_dir.exists():
            print(f"⚠️  Thư mục chính văn không tồn tại: {self.chapters_dir}")
            return

        # Hỗ trợ hai cấu trúc thư mục:
        # 1) Chính-văn/Chương-0001.md
        # 2) Chính-văn/Quyển-1/Chương-001-Tên chương.md
        chapter_files = sorted(self.chapters_dir.rglob("Chương*.md"))

        # Có từ v5.1: lấy tên nhân vật đã biết từ SQLite
        known_character_names: List[str] = []
        protagonist_name = ""
        if self.state:
            protagonist_name = self.state.get("protagonist_state", {}).get("name", "") or ""

        # Lấy canonical_name của mọi nhân vật từ SQLite
        try:
            characters_from_db = self._index_manager.get_entities_by_type("nhân vật")
            known_character_names = [
                c.get("canonical_name", c.get("id", ""))
                for c in characters_from_db
                if c.get("canonical_name")
            ]
        except Exception:
            known_character_names = []

        for chapter_file in chapter_files:
            chapter_num = extract_chapter_num_from_filename(chapter_file.name)
            if not chapter_num:
                continue

            # Đọc nội dung chương
            with open(chapter_file, 'r', encoding='utf-8') as f:
                content = f.read()

            # Đếm số từ chương (hỗ trợ tiếng Việt và CJK)
            word_count = count_chapter_words(content)

            # Strand chủ đạo / loại điểm sảng (ưu tiên phân tích từ "Thống kê chương này")
            dominant_strand = (self._extract_stats_field(content, "Strand chủ đạo") or "").lower()
            cool_point_type = self._extract_stats_field(content, "Điểm sảng")

            # Có từ v5.1: nhân vật được đọc từ bảng chapters của SQLite
            characters: List[str] = []
            try:
                chapter_info = self._index_manager.get_chapter(chapter_num)
                if chapter_info and chapter_info.get("characters"):
                    stored = chapter_info["characters"]
                    if isinstance(stored, str):
                        stored = json.loads(stored)
                    if isinstance(stored, list):
                        for entity_id in stored:
                            entity_id = str(entity_id).strip()
                            if not entity_id:
                                continue
                            # Thử lấy canonical_name
                            entity = self._index_manager.get_entity(entity_id)
                            name = entity.get("canonical_name", entity_id) if entity else entity_id
                            characters.append(name)
            except Exception:
                characters = []

            if not characters and (protagonist_name or known_character_names):
                # Giới hạn số ứng viên, tránh quá chậm khi kho nhân vật cực lớn
                candidates = []
                if protagonist_name:
                    candidates.append(protagonist_name)
                candidates.extend(known_character_names[:self.config.character_candidates_limit])

                seen = set()
                for name in candidates:
                    if not name or name in seen:
                        continue
                    if name in content:
                        characters.append(name)
                        seen.add(name)

            self.chapters_data.append({
                "chapter": chapter_num,
                "file": chapter_file,
                "word_count": word_count,
                "characters": characters,
                "dominant": dominant_strand,
                "cool_point": cool_point_type,
            })

    def analyze_characters(self) -> Dict:
        """Phân tích độ hoạt động nhân vật (có từ v5.1, giữ ở v5.4)"""
        if not self.state:
            return {}

        current_chapter = self.state.get("progress", {}).get("current_chapter", 0)

        # Có từ v5.1: lấy mọi nhân vật từ SQLite
        try:
            characters_list = self._index_manager.get_entities_by_type("nhân vật")
        except Exception:
            characters_list = []

        # Thống kê chương xuất hiện gần nhất của từng nhân vật
        character_activity = {}

        for char in characters_list:
            char_name = char.get("canonical_name", char.get("id", ""))
            if not char_name:
                continue

            # Tìm chương xuất hiện gần nhất
            last_appearance = char.get("last_appearance", 0) or 0

            # Kiểm tra thêm từ chapters_data
            for ch_data in self.chapters_data:
                if char_name in ch_data.get("characters", []):
                    last_appearance = max(last_appearance, ch_data["chapter"])

            absence = current_chapter - last_appearance

            character_activity[char_name] = {
                "last_appearance": last_appearance,
                "absence": absence,
                "status": self._get_absence_status(absence)
            }

        return character_activity

    def _get_absence_status(self, absence: int) -> str:
        """Xét trạng thái vắng mặt"""
        if absence == 0:
            return "✅ Đang hoạt động"
        elif absence < self.config.character_absence_warning:
            return "🟢 Bình thường"
        elif absence < self.config.character_absence_critical:
            return "🟡 Vắng mặt nhẹ"
        else:
            return "🔴 Vắng mặt lâu"

    def analyze_foreshadowing(self) -> List[Dict]:
        """Phân tích độ sâu phục bút"""
        records = self._collect_foreshadowing_records()
        return [
            {
                "content": item["content"],
                "planted_chapter": item["planted_chapter"],
                "estimated_chapter": item["planted_chapter"],
                "target_chapter": item["target_chapter"],
                "elapsed": item["elapsed"],
                "status": item["status"],
            }
            for item in records
        ]

    def _get_foreshadowing_status(self, elapsed: int) -> str:
        """Xét trạng thái quá hạn của phục bút"""
        if elapsed < self.config.foreshadowing_urgency_pending_medium:
            return "🟢 Bình thường"
        elif elapsed < self.config.foreshadowing_urgency_pending_high + 50:
            return "🟡 Quá hạn nhẹ"
        else:
            return "🔴 Quá hạn nặng"

    def analyze_foreshadowing_urgency(self) -> List[Dict]:
        """
        Phân tích độ khẩn của phục bút (theo hệ ba tầng)

        Trọng số ba tầng:
        - Cốt lõi (Core): trọng số 3.0 - bắt buộc thu hồi, nếu không cốt truyện sụp
        - Tuyến phụ (Sub): trọng số 2.0 - nên thu hồi, nếu không trông như tác giả quên
        - Trang trí (Decor): trọng số 1.0 - thu hồi hay không cũng được, chỉ tăng cảm giác thật

        Công thức tính độ khẩn:
        urgency = (số chương đã qua / chương dự kiến thu hồi) × trọng số tầng
        """
        records = self._collect_foreshadowing_records()
        urgency_list = [
            {
                "content": item["content"],
                "tier": item["tier"],
                "weight": item["weight"],
                "planted_chapter": item["planted_chapter"],
                "target_chapter": item["target_chapter"],
                "elapsed": item["elapsed"],
                "remaining": item["remaining"],
                "urgency": item["urgency"],
                "status": item["urgency_status"],
            }
            for item in records
        ]

        # Sắp theo "có tính được không" trước, rồi giảm dần theo độ khẩn
        return sorted(
            urgency_list,
            key=lambda x: (x["urgency"] is None, -(x["urgency"] if x["urgency"] is not None else -1)),
        )

    def _get_urgency_status(self, urgency: float, remaining: int) -> str:
        """Xét trạng thái độ khẩn"""
        if remaining < 0:
            return "🔴 Đã quá hạn"
        elif urgency >= self.config.foreshadowing_tier_weight_sub:
            return "🔴 Khẩn cấp"
        elif urgency >= 1.0:
            return "🟡 Cảnh báo"
        else:
            return "🟢 Bình thường"

    def analyze_strand_weave(self) -> Dict:
        """
        Phân tích phân bố nhịp Strand Weave

        Định nghĩa ba tuyến:
        - Quest (tuyến chính): chiến đấu, nhiệm vụ, thăng cấp - mục tiêu 55-65%
        - Fire (tình cảm): tuyến tình cảm, tương tác giữa người với người - mục tiêu 20-30%
        - Constellation (thế giới quan): mở rộng thế giới quan, bối cảnh thế lực - mục tiêu 10-20%

        Quy tắc kiểm tra:
        - Tuyến Quest không liên tục quá 5 chương
        - Tuyến Fire không vắng quá 10 chương
        - Tuyến Constellation không vắng quá 15 chương
        """
        if not self.state:
            return {}

        strand_tracker = self.state.get("strand_tracker", {})
        history = strand_tracker.get("history", [])

        if not history:
            return {
                "has_data": False,
                "message": "Chưa có dữ liệu Strand Weave"
            }

        # Đếm tỷ lệ từng tuyến
        quest_count = 0
        fire_count = 0
        constellation_count = 0
        total = len(history)

        for entry in history:
            strand = (entry.get("strand") or entry.get("dominant") or "").lower()
            if strand in ["quest", "tuyến chính", "chiến đấu", "nhiệm vụ"]:
                quest_count += 1
            elif strand in ["fire", "tình cảm", "tuyến tình cảm", "tương tác"]:
                fire_count += 1
            elif strand in ["constellation", "thế giới quan", "bối cảnh", "thế lực"]:
                constellation_count += 1

        # Tính tỷ lệ
        quest_ratio = (quest_count / total * 100) if total > 0 else 0
        fire_ratio = (fire_count / total * 100) if total > 0 else 0
        constellation_ratio = (constellation_count / total * 100) if total > 0 else 0

        # Kiểm tra vi phạm
        violations = []

        # Kiểm tra Quest liên tục quá 5 chương
        quest_streak = 0
        max_quest_streak = 0
        for entry in history:
            strand = (entry.get("strand") or entry.get("dominant") or "").lower()
            if strand in ["quest", "tuyến chính", "chiến đấu", "nhiệm vụ"]:
                quest_streak += 1
                max_quest_streak = max(max_quest_streak, quest_streak)
            else:
                quest_streak = 0

        if max_quest_streak > self.config.strand_quest_max_consecutive:
            violations.append(f"Tuyến Quest liên tiếp {max_quest_streak} chương (vượt giới hạn {self.config.strand_quest_max_consecutive} chương)")

        # Kiểm tra Fire vắng quá 10 chương
        fire_gap = 0
        max_fire_gap = 0
        for entry in history:
            strand = (entry.get("strand") or entry.get("dominant") or "").lower()
            if strand in ["fire", "tình cảm", "tuyến tình cảm", "tương tác"]:
                max_fire_gap = max(max_fire_gap, fire_gap)
                fire_gap = 0
            else:
                fire_gap += 1
        max_fire_gap = max(max_fire_gap, fire_gap)

        if max_fire_gap > self.config.strand_fire_max_gap:
            violations.append(f"Tuyến Fire vắng mặt {max_fire_gap} chương (vượt giới hạn {self.config.strand_fire_max_gap} chương)")

        # Kiểm tra Constellation vắng quá 15 chương
        const_gap = 0
        max_const_gap = 0
        for entry in history:
            strand = (entry.get("strand") or entry.get("dominant") or "").lower()
            if strand in ["constellation", "thế giới quan", "bối cảnh", "thế lực"]:
                max_const_gap = max(max_const_gap, const_gap)
                const_gap = 0
            else:
                const_gap += 1
        max_const_gap = max(max_const_gap, const_gap)

        if max_const_gap > self.config.strand_constellation_max_gap:
            violations.append(f"Tuyến Constellation vắng mặt {max_const_gap} chương (vượt giới hạn {self.config.strand_constellation_max_gap} chương)")

        # Kiểm tra tỷ lệ có nằm trong khoảng hợp lý không
        cfg = self.config
        if quest_ratio < cfg.strand_quest_ratio_min:
            violations.append(f"Tỷ lệ Quest {quest_ratio:.1f}% hơi thấp (mục tiêu {cfg.strand_quest_ratio_min}-{cfg.strand_quest_ratio_max}%)")
        elif quest_ratio > cfg.strand_quest_ratio_max:
            violations.append(f"Tỷ lệ Quest {quest_ratio:.1f}% hơi cao (mục tiêu {cfg.strand_quest_ratio_min}-{cfg.strand_quest_ratio_max}%)")

        if fire_ratio < cfg.strand_fire_ratio_min:
            violations.append(f"Tỷ lệ Fire {fire_ratio:.1f}% hơi thấp (mục tiêu {cfg.strand_fire_ratio_min}-{cfg.strand_fire_ratio_max}%)")
        elif fire_ratio > cfg.strand_fire_ratio_max:
            violations.append(f"Tỷ lệ Fire {fire_ratio:.1f}% hơi cao (mục tiêu {cfg.strand_fire_ratio_min}-{cfg.strand_fire_ratio_max}%)")

        if constellation_ratio < cfg.strand_constellation_ratio_min:
            violations.append(f"Tỷ lệ Constellation {constellation_ratio:.1f}% hơi thấp (mục tiêu {cfg.strand_constellation_ratio_min}-{cfg.strand_constellation_ratio_max}%)")
        elif constellation_ratio > cfg.strand_constellation_ratio_max:
            violations.append(f"Tỷ lệ Constellation {constellation_ratio:.1f}% hơi cao (mục tiêu {cfg.strand_constellation_ratio_min}-{cfg.strand_constellation_ratio_max}%)")

        return {
            "has_data": True,
            "total_chapters": total,
            "quest": {"count": quest_count, "ratio": quest_ratio},
            "fire": {"count": fire_count, "ratio": fire_ratio},
            "constellation": {"count": constellation_count, "ratio": constellation_ratio},
            "violations": violations,
            "max_quest_streak": max_quest_streak,
            "max_fire_gap": max_fire_gap,
            "max_const_gap": max_const_gap,
            "health": "✅ Khỏe mạnh" if not violations else f"⚠️ {len(violations)} vấn đề"
        }

    def analyze_pacing(self) -> List[Dict]:
        """Phân tích phân bố nhịp điểm sảng (mỗi N chương một đoạn)"""
        segment_size = self.config.pacing_segment_size
        segments = []

        for i in range(0, len(self.chapters_data), segment_size):
            segment_chapters = self.chapters_data[i:i+segment_size]

            if not segment_chapters:
                continue

            start_ch = segment_chapters[0]["chapter"]
            end_ch = segment_chapters[-1]["chapter"]
            total_words = sum(ch["word_count"] for ch in segment_chapters)

            cool_points = 0
            chapters_with_data = 0
            source_counter: Dict[str, int] = {}

            for chapter_data in segment_chapters:
                chapter = chapter_data["chapter"]
                count, source = self._get_chapter_cool_points(chapter, chapter_data)
                source_counter[source] = source_counter.get(source, 0) + 1
                if count is None:
                    continue
                chapters_with_data += 1
                cool_points += count

            words_per_point = None
            if cool_points > 0:
                words_per_point = total_words / cool_points

            rating = self._get_pacing_rating(words_per_point)
            missing_chapters = len(segment_chapters) - chapters_with_data
            dominant_source = "none"
            if source_counter:
                dominant_source = max(source_counter.items(), key=lambda x: x[1])[0]

            segments.append({
                "start": start_ch,
                "end": end_ch,
                "total_words": total_words,
                "cool_points": cool_points,
                "words_per_point": words_per_point,
                "rating": rating,
                "missing_chapters": missing_chapters,
                "data_coverage": (chapters_with_data / len(segment_chapters)) if segment_chapters else 0.0,
                "dominant_source": dominant_source,
            })

        return segments

    def _get_pacing_rating(self, words_per_point: Optional[float]) -> str:
        """Xếp loại nhịp"""
        if words_per_point is None:
            return "Thiếu dữ liệu"
        if words_per_point < self.config.pacing_words_per_point_excellent:
            return "Xuất sắc"
        elif words_per_point < self.config.pacing_words_per_point_good:
            return "Tốt"
        elif words_per_point < self.config.pacing_words_per_point_acceptable:
            return "Đạt"
        else:
            return "Hơi thấp ⚠️"

    def _resolve_protagonist_entity_id(self) -> Optional[str]:
        """Phân giải ID thực thể nhân vật chính (ưu tiên index.db)."""
        protagonist = self._index_manager.get_protagonist()
        if protagonist and protagonist.get("id"):
            return str(protagonist["id"])

        if not self.state:
            return None
        name = str(self.state.get("protagonist_state", {}).get("name", "") or "").strip()
        if not name:
            return None
        hits = self._index_manager.get_entities_by_alias(name)
        if hits:
            return str(hits[0].get("id") or "")
        return None

    def _generate_relationship_graph_from_index(self) -> str:
        """Sinh sơ đồ quan hệ từ index.db."""
        protagonist_id = self._resolve_protagonist_entity_id()
        if not protagonist_id:
            return ""

        current_chapter = 0
        if self.state:
            current_chapter = int(self.state.get("progress", {}).get("current_chapter", 0) or 0)
        chapter = current_chapter if current_chapter > 0 else None

        graph = self._index_manager.build_relationship_subgraph(
            center_entity=protagonist_id,
            depth=2,
            chapter=chapter,
            top_edges=40,
        )
        if not graph.get("nodes"):
            return ""
        return self._index_manager.render_relationship_subgraph_mermaid(graph)

    def generate_relationship_graph(self) -> str:
        """Sinh sơ đồ Mermaid quan hệ nhân vật"""
        if not self.state:
            return ""

        # v5.5: ưu tiên dùng đồ thị quan hệ của index.db (tắt được bằng cấu hình)
        if bool(getattr(self.config, "relationship_graph_from_index_enabled", True)):
            try:
                graph = self._generate_relationship_graph_from_index()
                if graph:
                    return graph
            except Exception:
                # Lùi về logic cũ, tránh đứt quãng khi sinh báo cáo
                pass

        # Tương thích cấu trúc relationships của state.json bản cũ
        relationships = self.state.get("relationships", {})
        protagonist_name = self.state.get("protagonist_state", {}).get("name", "Nhân vật chính")

        lines = ["```mermaid", "graph LR"]

        # Hỗ trợ hai định dạng:
        # Định dạng 1 (mới): {"allies": [...], "enemies": [...]}
        # Định dạng 2 (cũ): {"tên nhân vật": {"affection": X, "hatred": Y}}

        allies = relationships.get("allies", [])
        enemies = relationships.get("enemies", [])

        if allies or enemies:
            # Định dạng mới
            for ally in allies:
                if isinstance(ally, dict):
                    name = ally.get("name", "Chưa rõ")
                    relation = ally.get("relation", "Thân thiện")
                    lines.append(f"    {protagonist_name} -->|{relation}| {name}")

            for enemy in enemies:
                if isinstance(enemy, dict):
                    name = enemy.get("name", "Chưa rõ")
                    relation = enemy.get("relation", "Đối địch")
                    lines.append(f"    {protagonist_name} -.->|{relation}| {name}")
        else:
            # Tương thích định dạng cũ
            for char_name, rel_data in relationships.items():
                if isinstance(rel_data, dict):
                    affection = rel_data.get("affection", 0)
                    hatred = rel_data.get("hatred", 0)

                    if affection > 0:
                        lines.append(f"    {protagonist_name} -->|Thiện cảm {affection}| {char_name}")

                    if hatred > 0:
                        lines.append(f"    {protagonist_name} -.->|Thù hận {hatred}| {char_name}")

        lines.append("```")

        return "\n".join(lines)

    def generate_report(self, focus: str = "all") -> str:
        """Sinh báo cáo sức khỏe (định dạng Markdown)"""

        report_lines = [
            "# Báo cáo sức khỏe toàn truyện",
            "",
            f"> **Thời điểm tạo**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "---",
            ""
        ]

        # Dữ liệu cơ bản
        if focus in ["all", "basic"]:
            report_lines.extend(self._generate_basic_stats())

        # Thống kê trí nhớ (trí nhớ dài hạn)
        if focus in ["all", "basic"]:
            report_lines.extend(self._generate_memory_section())

        # Độ hoạt động nhân vật
        if focus in ["all", "characters"]:
            report_lines.extend(self._generate_character_section())

        # Độ sâu phục bút
        if focus in ["all", "foreshadowing"]:
            report_lines.extend(self._generate_foreshadowing_section())

        # Độ khẩn phục bút (thêm mới)
        if focus in ["all", "foreshadowing", "urgency"]:
            report_lines.extend(self._generate_urgency_section())

        # Nhịp điểm sảng
        if focus in ["all", "pacing"]:
            report_lines.extend(self._generate_pacing_section())

        # Nhịp Strand Weave (thêm mới)
        if focus in ["all", "strand", "pacing"]:
            report_lines.extend(self._generate_strand_section())

        # Quan hệ nhân vật
        if focus in ["all", "relationships"]:
            report_lines.extend(self._generate_relationship_section())

        return "\n".join(report_lines)

    def _generate_memory_section(self) -> List[str]:
        """Sinh mục thống kê trí nhớ dài hạn (best-effort)."""
        try:
            from data_modules.memory.store import ScratchpadManager
        except Exception:
            try:
                from scripts.data_modules.memory.store import ScratchpadManager
            except Exception:
                return []

        try:
            manager = ScratchpadManager(self.config)
            stats = manager.stats()
            conflicts = manager.conflicts()
        except Exception:
            return []

        return [
            "## 🧠 Thống kê trí nhớ dài hạn",
            "",
            f"- **Tổng số mục**: {stats.get('total', 0)}",
            f"- **Active**: {stats.get('active', 0)}",
            f"- **Outdated**: {stats.get('outdated', 0)}",
            f"- **Contradicted**: {stats.get('contradicted', 0)}",
            f"- **Tentative**: {stats.get('tentative', 0)}",
            f"- **Số khóa xung đột**: {len(conflicts)}",
            "",
            "---",
            "",
        ]

    def _generate_basic_stats(self) -> List[str]:
        """Sinh thống kê cơ bản"""
        if not self.state:
            return []

        progress = self.state.get("progress", {})
        current_chapter = progress.get("current_chapter", 0)
        total_words = progress.get("total_words", 0)
        target_words = self.state.get("project_info", {}).get("target_words", 2000000)

        avg_words = total_words / current_chapter if current_chapter > 0 else 0
        completion = (total_words / target_words * 100) if target_words > 0 else 0

        return [
            "## 📊 Dữ liệu cơ bản",
            "",
            f"- **Tổng số chương**: {current_chapter} chương",
            f"- **Tổng số chữ**: {total_words:,} chữ",
            f"- **Trung bình chữ/chương**: {avg_words:,.0f} chữ",
            f"- **Tiến độ sáng tác**: {completion:.1f}% (mục tiêu {target_words:,} chữ)",
            "",
            "---",
            ""
        ]

    def _generate_character_section(self) -> List[str]:
        """Sinh mục phân tích nhân vật"""
        activity = self.analyze_characters()

        if not activity:
            return []

        # Lọc nhân vật vắng mặt lâu
        dropped = {name: data for name, data in activity.items()
                  if "Vắng mặt" in data["status"]}

        lines = [
            f"## ⚠️ Nhân vật vắng mặt lâu ({len(dropped)} người)",
            ""
        ]

        if dropped:
            lines.extend([
                "| Nhân vật | Lần xuất hiện cuối | Số chương vắng | Trạng thái |",
                "|------|---------|---------|------|"
            ])

            for char_name, data in sorted(dropped.items(),
                                         key=lambda x: x[1]["absence"],
                                         reverse=True):
                lines.append(
                    f"| {char_name} | Chương {data['last_appearance']} | "
                    f"{data['absence']} chương | {data['status']} |"
                )
        else:
            lines.append("✅ Độ hiện diện của mọi nhân vật đều bình thường")

        lines.extend(["", "---", ""])

        return lines

    def _generate_foreshadowing_section(self) -> List[str]:
        """Sinh mục phân tích phục bút"""
        overdue = self.analyze_foreshadowing()

        # Lọc phục bút quá hạn
        overdue_items = [
            item for item in overdue if "quá hạn" in item["status"].lower()
        ]
        unknown_items = [item for item in overdue if item["status"] == "⚪ Thiếu dữ liệu"]

        lines = [
            f"## ⚠️ Phục bút quá hạn ({len(overdue_items)} mục)",
            ""
        ]

        if overdue_items:
            lines.extend([
                "| Nội dung phục bút | Chương cài | Đã qua | Trạng thái |",
                "|---------|---------|---------|------|"
            ])

            for item in sorted(overdue_items, key=lambda x: (x["elapsed"] if x["elapsed"] is not None else -1), reverse=True):
                planted = item["planted_chapter"] if item["planted_chapter"] is not None else "Chưa rõ"
                elapsed = item["elapsed"] if item["elapsed"] is not None else "Chưa rõ"
                lines.append(
                    f"| {item['content'][:30]}... | Chương {planted} | "
                    f"{elapsed} chương | {item['status']} |"
                )
        else:
            lines.append("✅ Tiến độ mọi phục bút đều bình thường")

        if unknown_items:
            lines.append("")
            lines.append(f"⚪ Ngoài ra còn {len(unknown_items)} phục bút thiếu thông tin chương nên chưa đánh giá được quá hạn")

        lines.extend(["", "---", ""])

        return lines

    def _generate_urgency_section(self) -> List[str]:
        """Sinh mục độ khẩn phục bút (theo hệ ba tầng)"""
        urgency_list = self.analyze_foreshadowing_urgency()

        # Lọc phục bút khẩn
        urgent_items = [
            item
            for item in urgency_list
            if (item["urgency"] is not None and item["urgency"] >= 1.0) or item["status"] == "🔴 Đã quá hạn"
        ]

        lines = [
            f"## 🚨 Xếp hạng độ khẩn cấp phục bút ({len(urgent_items)} mục cần lưu ý)",
            "",
            "> Dựa trên hệ thống 3 tầng: cốt lõi (×3) / tuyến phụ (×2) / trang trí (×1)",
            "> Độ khẩn cấp = (Số chương đã qua / (Chương mục tiêu - Chương cài)) × Trọng số tầng",
            ""
        ]

        unknown_items = [item for item in urgency_list if item["urgency"] is None]
        if unknown_items:
            lines.append(f"> {len(unknown_items)} phục bút thiếu chương cài hoặc chương mục tiêu, độ khẩn cấp ghi N/A")
            lines.append("")

        if urgency_list:
            lines.extend([
                "| Nội dung phục bút | Tầng | Chương cài | Mục tiêu | Độ khẩn cấp | Trạng thái |",
                "|---------|------|------|------|--------|------|"
            ])

            for item in urgency_list[:10]:  # Chỉ hiển thị 10 mục đầu
                planted = f"Ch.{item['planted_chapter']}" if item["planted_chapter"] is not None else "Chưa rõ"
                target = f"Ch.{item['target_chapter']}" if item["target_chapter"] is not None else "Chưa rõ"
                urgency_text = f"{item['urgency']:.2f}" if item["urgency"] is not None else "N/A"
                lines.append(
                    f"| {item['content'][:20]}... | {item['tier']} | "
                    f"{planted} | {target} | "
                    f"{urgency_text} | {item['status']} |"
                )
        else:
            lines.append("✅ Chưa có dữ liệu phục bút")

        lines.extend(["", "---", ""])

        return lines

    def _generate_strand_section(self) -> List[str]:
        """Sinh mục nhịp Strand Weave"""
        strand_data = self.analyze_strand_weave()

        lines = [
            "## 🎭 Phân tích nhịp Strand Weave",
            ""
        ]

        if not strand_data.get("has_data"):
            lines.append(f"⚠️ {strand_data.get('message', 'Chưa có dữ liệu')}")
            lines.extend(["", "---", ""])
            return lines

        # Thống kê tỷ lệ
        cfg = self.config
        lines.extend([
            "### Tỷ lệ ba tuyến",
            "",
            "| Strand | Số chương | Tỷ lệ | Khoảng mục tiêu | Trạng thái |",
            "|--------|--------|------|----------|------|"
        ])

        q = strand_data["quest"]
        q_status = "✅" if cfg.strand_quest_ratio_min <= q["ratio"] <= cfg.strand_quest_ratio_max else "⚠️"
        lines.append(f"| Quest (tuyến chính) | {q['count']} | {q['ratio']:.1f}% | {cfg.strand_quest_ratio_min}-{cfg.strand_quest_ratio_max}% | {q_status} |")

        f = strand_data["fire"]
        f_status = "✅" if cfg.strand_fire_ratio_min <= f["ratio"] <= cfg.strand_fire_ratio_max else "⚠️"
        lines.append(f"| Fire (tuyến tình cảm) | {f['count']} | {f['ratio']:.1f}% | {cfg.strand_fire_ratio_min}-{cfg.strand_fire_ratio_max}% | {f_status} |")

        c = strand_data["constellation"]
        c_status = "✅" if cfg.strand_constellation_ratio_min <= c["ratio"] <= cfg.strand_constellation_ratio_max else "⚠️"
        lines.append(f"| Constellation (thế giới quan) | {c['count']} | {c['ratio']:.1f}% | {cfg.strand_constellation_ratio_min}-{cfg.strand_constellation_ratio_max}% | {c_status} |")

        lines.append("")

        # Kiểm tra tính liên tục
        lines.extend([
            "### Kiểm tra tính liên tục",
            "",
            f"- Quest liên tiếp tối đa: {strand_data['max_quest_streak']} chương (giới hạn ≤5)",
            f"- Fire vắng mặt tối đa: {strand_data['max_fire_gap']} chương (giới hạn ≤10)",
            f"- Constellation vắng mặt tối đa: {strand_data['max_const_gap']} chương (giới hạn ≤15)",
            ""
        ])

        # Danh sách vi phạm
        if strand_data["violations"]:
            lines.extend([
                "### ⚠️ Danh sách vi phạm",
                ""
            ])
            for v in strand_data["violations"]:
                lines.append(f"- {v}")
        else:
            lines.append("### ✅ Không vi phạm")

        lines.extend(["", f"**Mức độ khỏe mạnh tổng thể**: {strand_data['health']}", "", "---", ""])

        return lines

    def _generate_pacing_section(self) -> List[str]:
        """Sinh mục phân tích nhịp"""
        segments = self.analyze_pacing()

        lines = [
            "## 📈 Phân bố nhịp và điểm sảng",
            "",
            "```"
        ]

        for seg in segments:
            words_per_point = seg["words_per_point"]
            if words_per_point is None:
                lines.append(
                    f"Ch.{seg['start']}-{seg['end']}   ░ Thiếu dữ liệu"
                    f" (thiếu dữ liệu điểm sảng ở {seg['missing_chapters']} chương)"
                )
                continue

            bar_length = int(12 - (words_per_point / 2000 * 12))
            bar_length = max(1, min(12, bar_length))
            bar = "█" * bar_length

            suffix = ""
            if seg["missing_chapters"] > 0:
                suffix = f", thiếu dữ liệu điểm sảng ở {seg['missing_chapters']} chương"

            lines.append(
                f"Ch.{seg['start']}-{seg['end']}   {bar} {seg['rating']}"
                f" ({words_per_point:.0f} chữ/điểm sảng, ghi nhận {seg['cool_points']} điểm sảng{suffix})"
            )

        lines.extend(["```", "", "---", ""])

        return lines

    def _generate_relationship_section(self) -> List[str]:
        """Sinh mục quan hệ nhân vật"""
        graph = self.generate_relationship_graph()

        lines = [
            "## 💑 Xu hướng quan hệ nhân vật",
            "",
            graph,
            "",
            "---",
            ""
        ]

        return lines

def main():
    import argparse

    _enable_windows_utf8_stdio()

    parser = argparse.ArgumentParser(
        description="Trình tạo báo cáo trạng thái trực quan",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Tạo báo cáo sức khỏe đầy đủ
  python status_reporter.py --output .webnovel/health_report.md

  # Chỉ phân tích độ hiện diện nhân vật
  python status_reporter.py --focus characters

  # Chỉ phân tích phục bút
  python status_reporter.py --focus foreshadowing

  # Chỉ phân tích nhịp điểm sảng
  python status_reporter.py --focus pacing
        """
    )

    parser.add_argument('--output', default='.webnovel/health_report.md',
                       help='Đường dẫn tệp đầu ra')
    parser.add_argument('--focus', choices=['all', 'basic', 'characters',
                                            'foreshadowing', 'urgency', 'pacing',
                                            'strand', 'relationships'],
                       default='all', help='Trọng tâm phân tích (bổ sung urgency, strand)')
    parser.add_argument('--project-root', default='.', help='Thư mục gốc dự án')

    args = parser.parse_args()

    # Phân giải thư mục gốc dự án (cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện)
    try:
        project_root = str(resolve_project_root(args.project_root))
    except FileNotFoundError as exc:
        print(f"❌ Không tìm thấy thư mục gốc dự án (cần chứa .webnovel/state.json): {exc}", file=sys.stderr)
        sys.exit(1)

    # Tạo trình sinh báo cáo
    reporter = StatusReporter(project_root)

    # Nạp trạng thái
    if not reporter.load_state():
        sys.exit(1)

    print("📖 Đang quét các tệp chương...")
    reporter.scan_chapters()

    print(f"✅ Đã quét {len(reporter.chapters_data)} chương")

    print("\n📊 Đang phân tích...")

    # Sinh báo cáo
    report = reporter.generate_report(args.focus)

    # Lưu báo cáo
    output_file = Path(args.output)
    if args.output == '.webnovel/health_report.md' and project_root != '.':
        output_file = Path(project_root) / '.webnovel' / 'health_report.md'
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(report)

    print(f"\n✅ Đã tạo báo cáo sức khỏe: {output_file}")

    # Xem trước báo cáo (30 dòng đầu)
    print("\n" + "="*60)
    print("📄 Xem trước báo cáo:\n")
    print("\n".join(report.split("\n")[:30]))
    print("\n...")
    print("="*60)

if __name__ == "__main__":
    main()
