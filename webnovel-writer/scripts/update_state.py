#!/usr/bin/env python3
"""
Script cập nhật state.json an toàn

Chức năng:
1. Cung cấp giao diện cập nhật state.json có cấu trúc
2. Tự kiểm tra định dạng JSON và tính toàn vẹn dữ liệu
3. Tự sao lưu (kèm dấu thời gian)
4. Hỗ trợ cập nhật một phần (không ảnh hưởng trường khác)
5. Thao tác nguyên tử (hoặc thành công hết, hoặc quay lui hết)

Cách dùng:
  # Cập nhật trạng thái nhân vật chính
  python update_state.py --protagonist-power "Kim Đan" 3 "lôi kiếp"

  # Cập nhật quan hệ nhân vật
  python update_state.py --relationship "Lý Tuyết" affection 95

  # Ghi phục bút
  python update_state.py --add-foreshadowing "Bí mật của miếng ngọc bội bí ẩn" "chưa thu hồi"

  # Thu hồi phục bút
  python update_state.py --resolve-foreshadowing "Tung tích của thiên lôi quả" 45

  # Cập nhật tiến độ
  python update_state.py --progress 45 198765

  # Đánh dấu quyển đã quy hoạch
  python update_state.py --volume-planned 1 --chapters-range 1-100

  # Cập nhật kết hợp (nguyên tử)
  python update_state.py \
    --protagonist-power "Kim Đan" 3 "lôi kiếp" \
    --progress 45 198765 \
    --relationship "Lý Tuyết" affection 95 \
    --add-foreshadowing "Miếng ngọc bội bí ẩn" "chưa thu hồi"

Đặc tính an toàn:
  - Tự sao lưu tệp gốc (.backup_TIMESTAMP.json)
  - Kiểm tra định dạng JSON
  - Kiểm tra tính toàn vẹn của schema
  - Thao tác nguyên tử (thất bại thì tự quay lui)
  - Chế độ dry-run (--dry-run)
"""

import json
import os
import sys
import argparse
import shutil
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from datetime import datetime
from typing import Dict, Any, Optional

# ============================================================================
# Sửa lỗi bảo mật: import các hàm tiện ích an toàn (P1 MEDIUM)
# ============================================================================
from security_utils import create_secure_directory, atomic_write_json, restore_from_backup
from project_locator import resolve_state_file
from data_modules.state_validator import (
    normalize_foreshadowing_status,
    normalize_state_runtime_sections,
)

# Sửa lỗi tương thích mã hóa trên Windows
if sys.platform == "win32":
    enable_windows_utf8_stdio()

class StateUpdater:
    """Trình cập nhật state.json an toàn"""

    def __init__(self, state_file: str, dry_run: bool = False):
        self.state_file = state_file
        self.dry_run = dry_run
        self.backup_file = None
        self.state = None

    def _validate_schema(self, state: Dict) -> bool:
        """Kiểm tra cấu trúc cơ bản của state.json (có từ v5.0, giữ ở v5.4)"""
        required_keys = [
            "project_info",
            "progress",
            "protagonist_state",
            "relationships",
            "world_settings",
            "plot_threads",
            "review_checkpoints"
        ]

        for key in required_keys:
            if key not in state:
                print(f"❌ Thiếu trường bắt buộc: {key}")
                return False

        # Kiểm tra cấu trúc lồng nhau (hỗ trợ hai định dạng: lồng và phẳng)
        ps = state["protagonist_state"]
        # Trường power: hỗ trợ power.realm hoặc realm trực tiếp
        has_nested_power = "power" in ps and isinstance(ps.get("power"), dict)
        has_flat_power = "realm" in ps
        if not (has_nested_power or has_flat_power):
            print("❌ Thiếu trường protagonist_state.power hoặc protagonist_state.realm")
            return False

        # Trường location: hỗ trợ location.current hoặc location trực tiếp
        has_nested_location = isinstance(ps.get("location"), dict) and "current" in ps.get("location", {})
        has_flat_location = isinstance(ps.get("location"), str)
        if not (has_nested_location or has_flat_location):
            print("❌ Thiếu trường protagonist_state.location")
            return False

        # Kiểm tra và bổ sung cấu trúc strand_tracker (tương thích state.json cũ)
        tracker = state.get("strand_tracker")
        if tracker is None or not isinstance(tracker, dict):
            if tracker is None:
                print("⚠️ Thiếu strand_tracker, đã tự động bổ sung cấu trúc mặc định")
            else:
                print("⚠️ Kiểu strand_tracker bất thường, đã đặt lại cấu trúc mặc định")
            state["strand_tracker"] = {
                "last_quest_chapter": 0,
                "last_fire_chapter": 0,
                "last_constellation_chapter": 0,
                "current_dominant": "quest",
                "chapters_since_switch": 0,
                "history": [],
            }
        else:
            tracker.setdefault("last_quest_chapter", 0)
            tracker.setdefault("last_fire_chapter", 0)
            tracker.setdefault("last_constellation_chapter", 0)
            tracker.setdefault("current_dominant", "quest")
            tracker.setdefault("chapters_since_switch", 0)
            tracker.setdefault("history", [])

        normalize_state_runtime_sections(state)
        return True

    def load(self) -> bool:
        """Nạp và kiểm tra state.json"""
        if not os.path.exists(self.state_file):
            print(f"❌ Tệp trạng thái không tồn tại: {self.state_file}")
            return False

        try:
            with open(self.state_file, 'r', encoding='utf-8') as f:
                self.state = json.load(f)

            if not self._validate_schema(self.state):
                print("❌ Cấu trúc state.json không đầy đủ, vui lòng kiểm tra")
                return False

            return True

        except json.JSONDecodeError as e:
            print(f"❌ Lỗi định dạng JSON: {e}")
            return False

    def backup(self) -> bool:
        """Sao lưu state.json hiện tại"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_dir = Path(self.state_file).parent / "backups"
        # ============================================================================
        # Sửa lỗi bảo mật: dùng hàm tạo thư mục an toàn (P1 MEDIUM)
        # Mã cũ: backup_dir.mkdir(exist_ok=True)
        # Lỗ hổng: không đặt quyền, dùng mặc định của hệ điều hành (có thể là 755, cho người cùng nhóm đọc)
        # ============================================================================
        create_secure_directory(str(backup_dir))

        self.backup_file = backup_dir / f"state.backup_{timestamp}.json"

        try:
            shutil.copy2(self.state_file, self.backup_file)
            print(f"✅ Đã sao lưu: {self.backup_file}")
            return True
        except Exception as e:
            print(f"❌ Sao lưu thất bại: {e}")
            return False

    def save(self) -> bool:
        """Lưu state.json đã cập nhật (ghi nguyên tử)"""
        if self.dry_run:
            print("\n⚠️  Chế độ Dry-run, không thực hiện ghi thực tế")
            print("\n📄 Xem trước nội dung sau khi cập nhật:")
            print(json.dumps(self.state, ensure_ascii=False, indent=2))
            return True

        try:
            # Dùng hàm ghi nguyên tử tập trung (có filelock + tự sao lưu)
            atomic_write_json(self.state_file, self.state, use_lock=True, backup=True)
            print(f"✅ Đã lưu (nguyên tử): {self.state_file}")
            return True

        except Exception as e:
            print(f"❌ Lưu thất bại: {e}")
            # Thử khôi phục từ bản sao lưu
            if restore_from_backup(self.state_file):
                print("✅ Đã khôi phục từ bản sao lưu")
            return False

    def update_protagonist_power(self, realm: str, layer: int, bottleneck: str):
        """Cập nhật thực lực nhân vật chính (hỗ trợ cả định dạng lồng và phẳng)"""
        ps = self.state["protagonist_state"]
        # Dò định dạng hiện tại
        if "power" in ps and isinstance(ps.get("power"), dict):
            # Định dạng lồng
            ps["power"] = {
                "realm": realm,
                "layer": layer,
                "bottleneck": bottleneck if bottleneck != "null" else None
            }
        else:
            # Định dạng phẳng
            ps["realm"] = realm
            ps["layer"] = layer
            ps["bottleneck"] = bottleneck if bottleneck != "null" else None
        print(f"📝 Cập nhật thực lực nhân vật chính: {realm} tầng {layer}, bình cảnh: {bottleneck}")

    def update_protagonist_location(self, location: str, chapter: int):
        """Cập nhật vị trí nhân vật chính (hỗ trợ cả định dạng lồng và phẳng)"""
        ps = self.state["protagonist_state"]
        # Dò định dạng hiện tại
        if isinstance(ps.get("location"), dict):
            # Định dạng lồng
            ps["location"] = {
                "current": location,
                "last_chapter": chapter
            }
        else:
            # Định dạng phẳng
            ps["location"] = location
            ps["location_since_chapter"] = chapter
        print(f"📝 Cập nhật vị trí nhân vật chính: {location} (chương {chapter})")

    def update_golden_finger(self, name: str, level: int, cooldown: int):
        """Cập nhật trạng thái bàn tay vàng"""
        ps = self.state.setdefault("protagonist_state", {})
        golden_finger = ps.get("golden_finger")
        if not isinstance(golden_finger, dict):
            golden_finger = {}
            ps["golden_finger"] = golden_finger

        golden_finger.setdefault("skills", [])
        golden_finger["name"] = name
        golden_finger["level"] = level
        golden_finger["cooldown"] = cooldown
        print(f"📝 Cập nhật bàn tay vàng: {name} Lv.{level}, hồi chiêu: {cooldown} ngày")

    def update_relationship(self, char_name: str, key: str, value: Any):
        """Cập nhật quan hệ nhân vật"""
        if char_name not in self.state["relationships"]:
            self.state["relationships"][char_name] = {}

        self.state["relationships"][char_name][key] = value
        print(f"📝 Cập nhật quan hệ: {char_name}.{key} = {value}")

    def add_foreshadowing(self, content: str, status: str = "chưa thu hồi"):
        """Thêm phục bút"""
        if "foreshadowing" not in self.state["plot_threads"]:
            self.state["plot_threads"]["foreshadowing"] = []

        # Kiểm tra đã có chưa
        for item in self.state["plot_threads"]["foreshadowing"]:
            if item.get("content") == content:
                print(f"⚠️  Phục bút đã tồn tại: {content}")
                return

        # Chuẩn hóa trạng thái, tránh dùng lẫn "chờ thu hồi/đang diễn ra/active/pending" khiến bộ lọc phía sau bỏ sót
        status = normalize_foreshadowing_status(status)

        planted_chapter = int(self.state.get("progress", {}).get("current_chapter", 0) or 0)
        if planted_chapter <= 0:
            planted_chapter = 1
            print("⚠️ Không tìm thấy progress.current_chapter hợp lệ, mặc định planted_chapter=1")

        target_chapter = planted_chapter + 100

        self.state["plot_threads"]["foreshadowing"].append({
            "content": content,
            "status": status,
            "added_at": datetime.now().strftime("%Y-%m-%d"),
            "planted_chapter": planted_chapter,
            "target_chapter": target_chapter,
            "tier": "tuyến phụ"
        })
        print(f"📝 Đã thêm phục bút: {content} ({status})")

    def resolve_foreshadowing(self, content: str, chapter: int):
        """Thu hồi phục bút"""
        if "foreshadowing" not in self.state["plot_threads"]:
            print("❌ Không tìm thấy danh sách phục bút")
            return

        for item in self.state["plot_threads"]["foreshadowing"]:
            if item.get("content") == content:
                item["status"] = "đã thu hồi"
                item["resolved_chapter"] = chapter
                item["resolved_at"] = datetime.now().strftime("%Y-%m-%d")
                normalize_state_runtime_sections(self.state)
                print(f"📝 Thu hồi phục bút: {content} (chương {chapter})")
                return

        print(f"⚠️  Không tìm thấy phục bút: {content}")

    def update_progress(self, current_chapter: int, total_words: int):
        """Cập nhật tiến độ sáng tác"""
        self.state["progress"]["current_chapter"] = current_chapter
        self.state["progress"]["total_words"] = total_words
        self.state["progress"]["last_updated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"📝 Cập nhật tiến độ: chương {current_chapter}, tổng số chữ: {total_words}")

    def mark_volume_planned(self, volume: int, chapters_range: str):
        """Đánh dấu quyển đã quy hoạch"""
        if "volumes_planned" not in self.state["progress"]:
            self.state["progress"]["volumes_planned"] = []

        # Kiểm tra đã có chưa
        for item in self.state["progress"]["volumes_planned"]:
            if item.get("volume") == volume:
                print(f"⚠️  Quyển {volume} đã được lập kế hoạch, cập nhật khoảng chương")
                item["chapters_range"] = chapters_range
                item["updated_at"] = datetime.now().strftime("%Y-%m-%d")
                return

        self.state["progress"]["volumes_planned"].append({
            "volume": volume,
            "chapters_range": chapters_range,
            "planned_at": datetime.now().strftime("%Y-%m-%d")
        })
        print(f"📝 Đánh dấu quyển {volume} đã lập kế hoạch: chương {chapters_range}")

    def add_review_checkpoint(self, chapters_range: str, report_file: str):
        """Thêm bản ghi thẩm định"""
        if "review_checkpoints" not in self.state:
            self.state["review_checkpoints"] = []

        self.state["review_checkpoints"].append({
            "chapters": chapters_range,
            "report": report_file,
            "reviewed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        print(f"📝 Đã thêm bản ghi thẩm định: chương {chapters_range} → {report_file}")

    def update_strand_tracker(self, strand: str, chapter: int):
        """Cập nhật tuyến tình tiết chủ đạo (hệ Strand Weave)"""
        # Kiểm tra tham số strand
        valid_strands = ["quest", "fire", "constellation"]
        if strand.lower() not in valid_strands:
            print(f"❌ Loại tuyến cốt truyện không hợp lệ: {strand} (giá trị hợp lệ: quest, fire, constellation)")
            return False

        strand = strand.lower()

        # Khởi tạo strand_tracker (nếu chưa có)
        if "strand_tracker" not in self.state:
            self.state["strand_tracker"] = {
                "last_quest_chapter": 0,
                "last_fire_chapter": 0,
                "last_constellation_chapter": 0,
                "current_dominant": None,
                "chapters_since_switch": 0,
                "history": []
            }

        tracker = self.state["strand_tracker"]

        # Cập nhật chương gần nhất của strand tương ứng
        tracker[f"last_{strand}_chapter"] = chapter

        # Xét có chuyển strand không
        if tracker.get("current_dominant") != strand:
            tracker["current_dominant"] = strand
            tracker["chapters_since_switch"] = 1
        else:
            tracker["chapters_since_switch"] += 1

        # Thêm vào lịch sử
        tracker["history"].append({
            "chapter": chapter,
            "dominant": strand
        })

        # Chỉ giữ lịch sử 50 chương gần nhất (tránh tệp quá lớn)
        if len(tracker["history"]) > 50:
            tracker["history"] = tracker["history"][-50:]

        print("✅ strand_tracker đã cập nhật")
        print(f"   - Tuyến chủ đạo chương {chapter}: {strand}")
        print(f"   - Tuyến này đã liên tục {tracker['chapters_since_switch']} chương")

        return True

def main():
    parser = argparse.ArgumentParser(
        description="Cập nhật an toàn state.json",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Cập nhật thực lực nhân vật chính
  python update_state.py --protagonist-power "Kim Đan" 3 "Lôi Kiếp"

  # Cập nhật quan hệ nhân vật
  python update_state.py --relationship "Lý Tuyết" affection 95

  # Thêm phục bút
  python update_state.py --add-foreshadowing "Bí mật ngọc bội thần bí" "chưa thu hồi"

  # Thu hồi phục bút
  python update_state.py --resolve-foreshadowing "Tung tích Thiên Lôi Quả" 45

  # Cập nhật tiến độ
  python update_state.py --progress 45 198765

  # Đánh dấu quyển đã lập kế hoạch
  python update_state.py --volume-planned 1 --chapters-range "1-100"

  # Cập nhật kết hợp (nguyên tử)
  python update_state.py \
    --protagonist-power "Kim Đan" 3 "Lôi Kiếp" \
    --progress 45 198765 \
    --relationship "Lý Tuyết" affection 95
        """
    )

    parser.add_argument(
        '--project-root',
        default=None,
        help='Thư mục gốc dự án (chứa .webnovel/state.json). Tự động tìm nếu không cung cấp (hỗ trợ webnovel-project/ và thư mục cha).'
    )

    parser.add_argument(
        '--state-file',
        default=None,
        help='Đường dẫn tệp state.json (tùy chọn). Mặc định tự định vị từ thư mục gốc dự án thành .webnovel/state.json.'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Chế độ xem trước, không thực hiện ghi thực tế'
    )

    # Cập nhật trạng thái nhân vật chính
    parser.add_argument(
        '--protagonist-power',
        nargs=3,
        metavar=('REALM', 'LAYER', 'BOTTLENECK'),
        help='Cập nhật thực lực nhân vật chính (cảnh giới, tầng, bình cảnh)'
    )

    parser.add_argument(
        '--protagonist-location',
        nargs=2,
        metavar=('LOCATION', 'CHAPTER'),
        help='Cập nhật vị trí nhân vật chính (địa điểm, số chương)'
    )

    parser.add_argument(
        '--golden-finger',
        nargs=3,
        metavar=('NAME', 'LEVEL', 'COOLDOWN'),
        help='Cập nhật bàn tay vàng (tên, cấp độ, số ngày hồi chiêu)'
    )

    # Cập nhật quan hệ nhân vật
    parser.add_argument(
        '--relationship',
        nargs=3,
        action='append',
        metavar=('CHAR_NAME', 'KEY', 'VALUE'),
        help='Cập nhật quan hệ nhân vật (tên nhân vật, thuộc tính, giá trị)'
    )

    # Quản lý phục bút
    parser.add_argument(
        '--add-foreshadowing',
        nargs=2,
        metavar=('CONTENT', 'STATUS'),
        help='Thêm phục bút (nội dung, trạng thái)'
    )

    parser.add_argument(
        '--resolve-foreshadowing',
        nargs=2,
        metavar=('CONTENT', 'CHAPTER'),
        help='Thu hồi phục bút (nội dung, số chương)'
    )

    # Cập nhật tiến độ
    parser.add_argument(
        '--progress',
        nargs=2,
        type=int,
        metavar=('CHAPTER', 'WORDS'),
        help='Cập nhật tiến độ (chương hiện tại, tổng số chữ)'
    )

    # Quy hoạch quyển
    parser.add_argument(
        '--volume-planned',
        type=int,
        metavar='VOLUME',
        help='Đánh dấu quyển đã lập kế hoạch (số quyển)'
    )

    parser.add_argument(
        '--chapters-range',
        metavar='RANGE',
        help='Khoảng chương (ví dụ "1-100")'
    )

    # Bản ghi thẩm định
    parser.add_argument(
        '--add-review',
        nargs=2,
        metavar=('CHAPTERS_RANGE', 'REPORT_FILE'),
        help='Thêm bản ghi thẩm định (khoảng chương, tệp báo cáo)'
    )

    # Cập nhật Strand Tracker
    parser.add_argument(
        '--strand-dominant',
        nargs=2,
        metavar=('STRAND', 'CHAPTER'),
        help='Cập nhật tuyến cốt truyện chủ đạo (quest/fire/constellation, số chương)'
    )

    args = parser.parse_args()

    # Nếu không có tham số cập nhật nào thì hiện trợ giúp rồi thoát
    if not any([
        args.protagonist_power,
        args.protagonist_location,
        args.golden_finger,
        args.relationship,
        args.add_foreshadowing,
        args.resolve_foreshadowing,
        args.progress,
        args.volume_planned,
        args.add_review,
        args.strand_dominant
    ]):
        parser.print_help()
        sys.exit(1)

    # Phân giải đường dẫn state.json (hỗ trợ chạy từ gốc repo)
    state_file_path = resolve_state_file(args.state_file, explicit_project_root=args.project_root)

    # Tạo trình cập nhật
    updater = StateUpdater(str(state_file_path), args.dry_run)

    # Nạp tệp trạng thái
    if not updater.load():
        sys.exit(1)

    # Sao lưu (trừ khi dry-run)
    if not args.dry_run:
        if not updater.backup():
            sys.exit(1)

    print("\n📝 Bắt đầu cập nhật...")

    # Thực hiện các thao tác cập nhật
    try:
        if args.protagonist_power:
            realm, layer, bottleneck = args.protagonist_power
            updater.update_protagonist_power(realm, int(layer), bottleneck)

        if args.protagonist_location:
            location, chapter = args.protagonist_location
            updater.update_protagonist_location(location, int(chapter))

        if args.golden_finger:
            name, level, cooldown = args.golden_finger
            updater.update_golden_finger(name, int(level), int(cooldown))

        if args.relationship:
            for char_name, key, value in args.relationship:
                # Thử chuyển sang số
                try:
                    value = int(value)
                except ValueError:
                    pass
                updater.update_relationship(char_name, key, value)

        if args.add_foreshadowing:
            content, status = args.add_foreshadowing
            updater.add_foreshadowing(content, status)

        if args.resolve_foreshadowing:
            content, chapter = args.resolve_foreshadowing
            updater.resolve_foreshadowing(content, int(chapter))

        if args.progress:
            chapter, words = args.progress
            updater.update_progress(chapter, words)

        if args.volume_planned:
            if not args.chapters_range:
                print("❌ --volume-planned cần tham số --chapters-range")
                sys.exit(1)
            updater.mark_volume_planned(args.volume_planned, args.chapters_range)

        if args.add_review:
            chapters_range, report_file = args.add_review
            updater.add_review_checkpoint(chapters_range, report_file)

        # Cập nhật Strand Tracker
        if args.strand_dominant:
            strand, chapter = args.strand_dominant
            updater.update_strand_tracker(strand, int(chapter))

        # Lưu cập nhật
        if not updater.save():
            sys.exit(1)

        print("\n✅ Cập nhật hoàn tất!")

        if not args.dry_run:
            print("\n💡 Gợi ý:")
            print(f"  - Tệp gốc đã được sao lưu: {updater.backup_file}")
            print(f"  - Nếu cần khôi phục, có thể sao chép tệp sao lưu sang {updater.state_file}")

    except Exception as e:
        print(f"\n❌ Cập nhật thất bại: {e}")
        if updater.backup_file and os.path.exists(updater.backup_file):
            print("🔄 Đang khôi phục...")
            shutil.copy2(updater.backup_file, updater.state_file)
            print("✅ Đã khôi phục về phiên bản sao lưu")
        sys.exit(1)

if __name__ == "__main__":
    main()
