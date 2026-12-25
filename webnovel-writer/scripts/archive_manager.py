#!/usr/bin/env python3
"""
Script quản lý lưu trữ dữ liệu state.json

Mục tiêu: ngăn state.json phình to vô hạn, bảo đảm viết dài 2 triệu chữ vẫn chạy ổn định

Chức năng:
1. Tự động lưu trữ dữ liệu lâu không dùng (nhân vật/phục bút/báo cáo thẩm định)
2. Tự kiểm tra điều kiện kích hoạt (kích thước tệp/số chương)
3. Cơ chế sao lưu và khôi phục an toàn
4. Dữ liệu đã lưu trữ có thể khôi phục bất cứ lúc nào

Chiến lược lưu trữ:
- Nhân vật: nhân vật thứ yếu quá 50 chương không xuất hiện → archive/characters.json
- Phục bút: phục bút có status="đã thu hồi" và đã quá 20 chương → archive/plot_threads.json
- Báo cáo thẩm định: báo cáo cũ quá 50 chương → archive/reviews.json

Cách dùng:
  # Tự động kiểm tra lưu trữ (nên gọi sau update_state.py)
  python archive_manager.py --auto-check

  # Buộc lưu trữ (bỏ qua điều kiện kích hoạt)
  python archive_manager.py --force

  # Khôi phục một nhân vật cụ thể
  python archive_manager.py --restore-character "Lý Tuyết"

  # Xem thống kê lưu trữ
  python archive_manager.py --stats

  # Chế độ dry-run (chỉ hiển thị dữ liệu sẽ được lưu trữ)
  python archive_manager.py --auto-check --dry-run
"""

import json
import os
import sys
import argparse
from datetime import datetime
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio

# ============================================================================
# Sửa lỗi bảo mật: import các hàm tiện ích an toàn (P1 MEDIUM)
# ============================================================================
from security_utils import create_secure_directory, atomic_write_json
from project_locator import resolve_project_root

# Có từ v5.1: dùng IndexManager để đọc thực thể
try:
    from data_modules.index_manager import IndexManager
    from data_modules.config import get_config
except ImportError:
    from scripts.data_modules.index_manager import IndexManager
    from scripts.data_modules.config import get_config

# Sửa lỗi mã hóa UTF-8 trên Windows
if sys.platform == "win32":
    enable_windows_utf8_stdio()


class ArchiveManager:
    """Trình quản lý lưu trữ dữ liệu state.json"""

    def __init__(self, project_root=None):
        if project_root is None:
            # Mặc định dùng thư mục hiện tại
            project_root = Path.cwd()
        else:
            project_root = Path(project_root)

        self.project_root = project_root
        self.state_file = project_root / ".webnovel" / "state.json"
        self.archive_dir = project_root / ".webnovel" / "archive"

        # Có từ v5.1: IndexManager dùng để đọc thực thể
        self._config = get_config(project_root)
        self._index_manager = IndexManager(self._config)

        # ============================================================================
        # Sửa lỗi bảo mật: dùng hàm tạo thư mục an toàn (P1 MEDIUM)
        # Mã cũ: self.archive_dir.mkdir(parents=True, exist_ok=True)
        # Lỗ hổng: không đặt quyền, dùng mặc định của hệ điều hành (có thể là 755, cho người cùng nhóm đọc)
        # ============================================================================
        create_secure_directory(str(self.archive_dir))

        # Đường dẫn các tệp lưu trữ
        self.characters_archive = self.archive_dir / "characters.json"
        self.plot_threads_archive = self.archive_dir / "plot_threads.json"
        self.reviews_archive = self.archive_dir / "reviews.json"

        # Cấu hình quy tắc lưu trữ
        self.config = {
            "character_inactive_threshold": 50,  # Nhân vật quá 50 chương không xuất hiện thì coi là không hoạt động
            "plot_resolved_threshold": 20,       # Phục bút đã thu hồi quá 20 chương thì lưu trữ
            "review_old_threshold": 50,          # Báo cáo thẩm định quá 50 chương thì lưu trữ
            "file_size_trigger_mb": 1.0,         # state.json vượt 1.0MB thì buộc lưu trữ
            "chapter_trigger": 10                # Cứ 10 chương kiểm tra một lần
        }

    def load_state(self):
        """Nạp state.json"""
        if not self.state_file.exists():
            print(f"❌ state.json không tồn tại: {self.state_file}")
            sys.exit(1)

        with open(self.state_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_state(self, state):
        """Lưu state.json (ghi nguyên tử)"""
        # Dùng hàm ghi nguyên tử tập trung (tự sao lưu)
        atomic_write_json(self.state_file, state, use_lock=True, backup=True)
        print("✅ state.json đã được cập nhật nguyên tử")

    def load_archive(self, archive_file):
        """Nạp tệp lưu trữ"""
        if not archive_file.exists():
            return []

        with open(archive_file, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_archive(self, archive_file, data):
        """Lưu tệp lưu trữ (ghi nguyên tử)"""
        atomic_write_json(archive_file, data, use_lock=True, backup=True)

    def check_trigger_conditions(self, state):
        """Kiểm tra có cần kích hoạt lưu trữ không"""
        current_chapter = state.get("progress", {}).get("current_chapter", 0)

        # Điều kiện 1: kích thước tệp vượt ngưỡng
        file_size_mb = self.state_file.stat().st_size / (1024 * 1024)
        size_trigger = file_size_mb >= self.config["file_size_trigger_mb"]

        # Điều kiện 2: số chương là bội số của khoảng kích hoạt
        chapter_trigger = (current_chapter % self.config["chapter_trigger"]) == 0 and current_chapter > 0

        return {
            "should_archive": size_trigger or chapter_trigger,
            "file_size_mb": file_size_mb,
            "current_chapter": current_chapter,
            "size_trigger": size_trigger,
            "chapter_trigger": chapter_trigger
        }

    def identify_inactive_characters(self, state):
        """Tìm nhân vật thứ yếu không còn hoạt động (có từ v5.1, giữ ở v5.4)"""
        current_chapter = state.get("progress", {}).get("current_chapter", 0)
        threshold = self.config["character_inactive_threshold"]

        # Có từ v5.1: lấy mọi thực thể nhân vật từ SQLite
        characters = self._index_manager.get_entities_by_type("nhân vật")

        inactive = []
        for char in characters:
            # Chỉ lưu trữ nhân vật thứ yếu (tier="trang trí" hoặc tier="tuyến phụ")
            tier = str(char.get("tier", "")).strip()
            if tier == "cốt lõi":
                continue

            # Kiểm tra chương xuất hiện gần nhất
            last_appearance = char.get("last_appearance", 0)
            try:
                last_appearance = int(last_appearance)
            except (TypeError, ValueError):
                last_appearance = 0
            if last_appearance <= 0:
                continue

            inactive_chapters = current_chapter - last_appearance

            if inactive_chapters >= threshold:
                char_id = char.get("id", "")
                char_data = {
                    "id": char_id,
                    "name": char.get("canonical_name", char_id),
                    "tier": tier,
                    "last_appearance_chapter": last_appearance
                }
                char_data.update(char)
                inactive.append({
                    "character": char_data,
                    "inactive_chapters": inactive_chapters,
                    "last_appearance": last_appearance
                })

        return inactive

    def identify_resolved_plot_threads(self, state):
        """Tìm phục bút đã thu hồi có thể lưu trữ"""
        current_chapter = state.get("progress", {}).get("current_chapter", 0)
        plot_threads = state.get("plot_threads", {}) or {}
        foreshadowing = plot_threads.get("foreshadowing", []) or []
        resolved_legacy = plot_threads.get("resolved", []) or []
        threshold = self.config["plot_resolved_threshold"]

        archivable = []
        # Định dạng mới: plot_threads.foreshadowing (dùng status để đánh dấu đã thu hồi hay chưa)
        if isinstance(foreshadowing, list):
            for item in foreshadowing:
                if not isinstance(item, dict):
                    continue
                status = str(item.get("status", "")).strip()
                if status not in ["đã thu hồi", "resolved"]:
                    continue
                try:
                    resolved_chapter = int(item.get("resolved_chapter", 0))
                except (TypeError, ValueError):
                    continue
                chapters_since_resolved = current_chapter - resolved_chapter
                if chapters_since_resolved >= threshold:
                    archivable.append({
                        "thread": item,
                        "chapters_since_resolved": chapters_since_resolved,
                        "resolved_chapter": resolved_chapter
                    })

        # Tương thích định dạng cũ: plot_threads.resolved (lưu thẳng danh sách đã thu hồi)
        if isinstance(resolved_legacy, list):
            for item in resolved_legacy:
                if not isinstance(item, dict):
                    continue
                try:
                    resolved_chapter = int(item.get("resolved_chapter", 0))
                except (TypeError, ValueError):
                    continue
                chapters_since_resolved = current_chapter - resolved_chapter
                if chapters_since_resolved >= threshold:
                    archivable.append({
                        "thread": item,
                        "chapters_since_resolved": chapters_since_resolved,
                        "resolved_chapter": resolved_chapter
                    })

        return archivable

    def identify_old_reviews(self, state):
        """Tìm báo cáo thẩm định cũ có thể lưu trữ"""
        current_chapter = state.get("progress", {}).get("current_chapter", 0)
        reviews = state.get("review_checkpoints", [])
        threshold = self.config["review_old_threshold"]

        def _parse_end_chapter(review: dict) -> int:
            # Định dạng mới: {"chapters":"5-6","report":"...","reviewed_at":"..."}
            chapters = review.get("chapters")
            if isinstance(chapters, str):
                parts = [p.strip() for p in chapters.replace("—", "-").split("-") if p.strip()]
                if parts:
                    try:
                        return int(parts[-1])
                    except ValueError:
                        pass

            # Định dạng cũ: {"chapter_range":[5,6], "date":"..."}
            cr = review.get("chapter_range")
            if isinstance(cr, (list, tuple)) and len(cr) >= 2:
                try:
                    return int(cr[1])
                except (TypeError, ValueError):
                    pass

            # Dự phòng: lấy "Ch5-6" hoặc "Chương-005-006" từ tên tệp trong report
            report = review.get("report")
            if isinstance(report, str):
                import re
                m = re.search(r"Ch(\d+)[-–—](\d+)", report)
                if m:
                    try:
                        return int(m.group(2))
                    except ValueError:
                        pass
                m = re.search(r"Chương[-_ ]*(\d+)[-–—](\d+)", report, re.IGNORECASE)
                if m:
                    try:
                        return int(m.group(2))
                    except ValueError:
                        pass

            return 0

        old_reviews = []
        for review in reviews:
            review_chapter = _parse_end_chapter(review)
            chapters_since_review = current_chapter - review_chapter

            if chapters_since_review >= threshold:
                old_reviews.append({
                    "review": review,
                    "chapters_since_review": chapters_since_review,
                    "review_chapter": review_chapter
                })

        return old_reviews

    def archive_characters(self, inactive_list, dry_run=False):
        """Lưu trữ nhân vật không hoạt động (có từ v5.1: cập nhật trạng thái bằng IndexManager)"""
        if not inactive_list:
            return 0

        # Nạp dữ liệu lưu trữ hiện có
        archived = self.load_archive(self.characters_archive)

        # Thêm dấu thời gian
        timestamp = datetime.now().isoformat()
        for item in inactive_list:
            item["character"]["archived_at"] = timestamp
            archived.append(item["character"])

            # Có từ v5.1: cập nhật trạng thái thực thể qua IndexManager
            if not dry_run:
                try:
                    entity_id = item["character"].get("id")
                    if entity_id:
                        # Thêm dấu archived vào current_json của thực thể
                        self._index_manager.update_entity_field(
                            entity_id, "status", "archived"
                        )
                except Exception as e:
                    print(f"⚠️ Cập nhật trạng thái thực thể thất bại (không ảnh hưởng lưu trữ): {e}")

        if not dry_run:
            self.save_archive(self.characters_archive, archived)

        return len(inactive_list)

    def archive_plot_threads(self, resolved_list, dry_run=False):
        """Lưu trữ phục bút đã thu hồi"""
        if not resolved_list:
            return 0

        # Nạp dữ liệu lưu trữ hiện có
        archived = self.load_archive(self.plot_threads_archive)

        # Thêm dấu thời gian
        timestamp = datetime.now().isoformat()
        for item in resolved_list:
            item["thread"]["archived_at"] = timestamp
            archived.append(item["thread"])

        if not dry_run:
            self.save_archive(self.plot_threads_archive, archived)

        return len(resolved_list)

    def archive_reviews(self, old_reviews_list, dry_run=False):
        """Lưu trữ báo cáo thẩm định cũ"""
        if not old_reviews_list:
            return 0

        # Nạp dữ liệu lưu trữ hiện có
        archived = self.load_archive(self.reviews_archive)

        # Thêm dấu thời gian
        timestamp = datetime.now().isoformat()
        for item in old_reviews_list:
            item["review"]["archived_at"] = timestamp
            archived.append(item["review"])

        if not dry_run:
            self.save_archive(self.reviews_archive, archived)

        return len(old_reviews_list)

    def remove_from_state(self, state, inactive_chars, resolved_threads, old_reviews):
        """Gỡ dữ liệu đã lưu trữ khỏi state.json/SQLite (có từ v5.1, giữ ở v5.4)"""
        # Có từ v5.1: dữ liệu nhân vật nằm trong SQLite, archive_characters đã cập nhật trạng thái
        # Ở đây chỉ cần xử lý phục bút và báo cáo thẩm định trong state.json

        # Gỡ phục bút đã lưu trữ
        if resolved_threads:
            thread_ids = {
                (item.get("thread", {}) or {}).get("content") or (item.get("thread", {}) or {}).get("description")
                for item in resolved_threads
            }
            thread_ids = {t for t in thread_ids if isinstance(t, str) and t.strip()}

            plot_threads = state.get("plot_threads", {}) or {}
            if isinstance(plot_threads.get("foreshadowing"), list):
                plot_threads["foreshadowing"] = [
                    t for t in plot_threads["foreshadowing"]
                    if not isinstance(t, dict) or (t.get("content") or t.get("description")) not in thread_ids
                ]
            if isinstance(plot_threads.get("resolved"), list):
                plot_threads["resolved"] = [
                    t for t in plot_threads["resolved"]
                    if not isinstance(t, dict) or (t.get("content") or t.get("description")) not in thread_ids
                ]
            state["plot_threads"] = plot_threads

        # Gỡ báo cáo thẩm định cũ
        if old_reviews:
            review_keys = set()
            for item in old_reviews:
                review = item.get("review", {}) or {}
                key = review.get("report") or review.get("reviewed_at") or review.get("date")
                if isinstance(key, str) and key.strip():
                    review_keys.add(key)

            state["review_checkpoints"] = [
                review for review in state.get("review_checkpoints", [])
                if (review.get("report") or review.get("reviewed_at") or review.get("date")) not in review_keys
            ]

        return state

    def run_auto_check(self, force=False, dry_run=False):
        """Tự động kiểm tra lưu trữ"""
        state = self.load_state()

        # Kiểm tra điều kiện kích hoạt
        trigger = self.check_trigger_conditions(state)

        if not force and not trigger["should_archive"]:
            print("✅ Không cần lưu trữ (chưa đạt điều kiện kích hoạt)")
            print(f"   Kích thước tệp: {trigger['file_size_mb']:.2f} MB (ngưỡng: {self.config['file_size_trigger_mb']} MB)")
            print(f"   Chương hiện tại: {trigger['current_chapter']} (kích hoạt mỗi {self.config['chapter_trigger']} chương)")
            return

        print("🔍 Bắt đầu kiểm tra lưu trữ...")
        print(f"   Kích thước tệp: {trigger['file_size_mb']:.2f} MB")
        print(f"   Chương hiện tại: {trigger['current_chapter']}")

        # Tìm dữ liệu có thể lưu trữ
        inactive_chars = self.identify_inactive_characters(state)
        resolved_threads = self.identify_resolved_plot_threads(state)
        old_reviews = self.identify_old_reviews(state)

        # In thống kê
        print("\n📊 Thống kê lưu trữ:")
        print(f"   Nhân vật không hoạt động: {len(inactive_chars)}")
        print(f"   Phục bút đã thu hồi: {len(resolved_threads)}")
        print(f"   Báo cáo thẩm định cũ: {len(old_reviews)}")

        if not (inactive_chars or resolved_threads or old_reviews):
            print("\n✅ Không cần lưu trữ (không có dữ liệu đủ điều kiện)")
            return

        # Chế độ dry-run
        if dry_run:
            print("\n🔍 [Dry-run] Dữ liệu sẽ được lưu trữ:")
            if inactive_chars:
                print("\n   Nhân vật không hoạt động:")
                for item in inactive_chars[:5]:  # Chỉ hiển thị 5 mục đầu
                    print(f"   - {item['character']['name']} (quá {item['inactive_chapters']} chương chưa xuất hiện)")
            if resolved_threads:
                print("\n   Phục bút đã thu hồi:")
                for item in resolved_threads[:5]:
                    desc = item["thread"].get("content") or item["thread"].get("description") or ""
                    print(f"   - {str(desc)[:30]}... (đã thu hồi {item['chapters_since_resolved']} chương)")
            if old_reviews:
                print("\n   Báo cáo thẩm định cũ:")
                for item in old_reviews[:5]:
                    print(f"   - Ch{item['review_chapter']} ({item['chapters_since_review']} chương trước)")
            return

        # Thực hiện lưu trữ
        chars_archived = self.archive_characters(inactive_chars, dry_run=dry_run)
        threads_archived = self.archive_plot_threads(resolved_threads, dry_run=dry_run)
        reviews_archived = self.archive_reviews(old_reviews, dry_run=dry_run)

        # Gỡ khỏi state.json
        state = self.remove_from_state(state, inactive_chars, resolved_threads, old_reviews)
        self.save_state(state)

        # Thống kê cuối
        print("\n✅ Lưu trữ hoàn tất:")
        print(f"   Nhân vật đã lưu trữ: {chars_archived} → {self.characters_archive.name}")
        print(f"   Phục bút đã lưu trữ: {threads_archived} → {self.plot_threads_archive.name}")
        print(f"   Báo cáo đã lưu trữ: {reviews_archived} → {self.reviews_archive.name}")

        # Hiển thị kích thước tệp sau khi lưu trữ
        new_size_mb = self.state_file.stat().st_size / (1024 * 1024)
        saved_mb = trigger["file_size_mb"] - new_size_mb
        print(f"\n💾 Kích thước tệp: {trigger['file_size_mb']:.2f} MB → {new_size_mb:.2f} MB (tiết kiệm {saved_mb:.2f} MB)")

    def restore_character(self, name):
        """Khôi phục nhân vật đã lưu trữ (có từ v5.1: khôi phục trạng thái bằng IndexManager)"""
        archived = self.load_archive(self.characters_archive)

        # Tìm nhân vật
        char_to_restore = None
        for char in archived:
            if char["name"] == name:
                char_to_restore = char
                break

        if not char_to_restore:
            print(f"❌ Không tìm thấy nhân vật trong kho lưu trữ: {name}")
            return False

        restored_character = dict(char_to_restore)
        restored_character.pop("archived_at", None)

        # Có từ v5.1: khôi phục vào SQLite (qua IndexManager)
        char_id = restored_character.get("id", restored_character.get("name", "unknown"))
        try:
            # Đổi trạng thái thực thể thành active
            self._index_manager.update_entity_field(char_id, "status", "active")
        except Exception as e:
            print(f"❌ Khôi phục trạng thái thực thể thất bại, kho lưu trữ được giữ nguyên: {e}")
            return False

        archived = [char for char in archived if char.get("name") != name]
        try:
            self.save_archive(self.characters_archive, archived)
        except Exception as e:
            print(f"❌ Cập nhật kho lưu trữ thất bại, nhân vật đã khôi phục nhưng bản lưu trữ chưa xóa: {e}")
            return False

        print(f"✅ Đã khôi phục nhân vật: {name}")
        return True

    def show_stats(self):
        """Hiển thị thống kê lưu trữ"""
        chars = self.load_archive(self.characters_archive)
        threads = self.load_archive(self.plot_threads_archive)
        reviews = self.load_archive(self.reviews_archive)

        print("📊 Thống kê lưu trữ:")
        print(f"   Nhân vật đã lưu trữ: {len(chars)}")
        print(f"   Phục bút đã lưu trữ: {len(threads)}")
        print(f"   Báo cáo đã lưu trữ: {len(reviews)}")

        # Tính kích thước tệp lưu trữ
        total_size = 0
        for archive_file in [self.characters_archive, self.plot_threads_archive, self.reviews_archive]:
            if archive_file.exists():
                total_size += archive_file.stat().st_size

        print(f"   Kích thước lưu trữ: {total_size / 1024:.2f} KB")

        # Hiển thị kích thước state.json
        state_size_mb = self.state_file.stat().st_size / (1024 * 1024)
        print(f"\n💾 Kích thước hiện tại của state.json: {state_size_mb:.2f} MB")


def main():
    parser = argparse.ArgumentParser(description="Quản lý lưu trữ dữ liệu state.json")

    parser.add_argument("--auto-check", action="store_true", help="Kiểm tra lưu trữ tự động")
    parser.add_argument("--force", action="store_true", help="Bắt buộc lưu trữ (bỏ qua điều kiện kích hoạt)")
    parser.add_argument("--dry-run", action="store_true", help="Chế độ Dry-run (chỉ hiển thị dữ liệu sẽ được lưu trữ)")
    parser.add_argument("--restore-character", metavar="NAME", help="Khôi phục nhân vật đã lưu trữ")
    parser.add_argument("--stats", action="store_true", help="Hiển thị thống kê lưu trữ")
    parser.add_argument("--project-root", metavar="PATH", help="Thư mục gốc dự án (mặc định là thư mục hiện tại)")

    args = parser.parse_args()

    # Phân giải thư mục gốc dự án (cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện)
    try:
        project_root = str(resolve_project_root(args.project_root) if args.project_root else resolve_project_root())
    except FileNotFoundError as exc:
        print(f"❌ Không thể định vị thư mục gốc dự án (cần chứa .webnovel/state.json): {exc}", file=sys.stderr)
        sys.exit(1)

    manager = ArchiveManager(project_root=project_root)

    # Thực hiện thao tác
    if args.auto_check or args.force:
        manager.run_auto_check(force=args.force, dry_run=args.dry_run)
    elif args.restore_character:
        manager.restore_character(args.restore_character)
    elif args.stats:
        manager.show_stats()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
