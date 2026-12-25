#!/usr/bin/env python3
"""
Hệ thống quản lý sao lưu tích hợp Git (Backup Manager with Git)

Ý tưởng cốt lõi: viết 2 triệu chữ thì kiểu gì cũng có lúc "viết hỏng thiết lập", nên cần quay lại được bất kỳ thời điểm nào.

🔧 Nâng cấp lớn: dùng Git để quản lý phiên bản nguyên tử

Vì sao chọn Git:
1. ✅ Quay lui nguyên tử: state.json + Chính-văn/*.md cùng quay lui, dữ liệu khớp 100%
2. ✅ Lưu tăng dần: chỉ lưu diff, tiết kiệm 95% dung lượng
3. ✅ Chín muồi, ổn định: hệ quản lý phiên bản đã được kiểm chứng 20 năm
4. ✅ Quản lý nhánh: hỗ trợ sẵn việc sáng tác "thế giới song song"

Chức năng:
1. Tự commit Git: mỗi lần /webnovel-write xong thì tự commit
2. Quay lui nguyên tử: git checkout đưa mọi tệp về cùng lúc
3. Lịch sử phiên bản: git log xem toàn bộ lịch sử
4. So sánh khác biệt: git diff xem khác biệt giữa hai phiên bản bất kỳ
5. Tạo nhánh: git branch tạo nhánh từ bất kỳ thời điểm nào

Cách dùng:
  # Tự sao lưu sau khi xong chương 45 (tự git commit)
  python backup_manager.py --chapter 45

  # Quay lui về trạng thái chương 30 (git checkout)
  python backup_manager.py --rollback 30

  # Xem khác biệt giữa chương 20 và chương 40 (git diff)
  python backup_manager.py --diff 20 40

  # Tạo nhánh từ chương 50 (git branch)
  python backup_manager.py --create-branch 50 --branch-name "alternative-ending"

  # Liệt kê mọi bản sao lưu (git log)
  python backup_manager.py --list

Quy ước commit Git:
  - Định dạng thông điệp commit: "Chapter {N}: {tên chương}"
  - Định dạng tag: "ch{N}" (ví dụ ch0045)
  - Mỗi chương ứng với một commit + một tag

Bảo đảm nhất quán dữ liệu:
  ✅ Khi quay lui, state.json và mọi tệp .md cùng quay lui
  ✅ Không có cảnh dữ liệu xé đôi kiểu "trạng thái ghi Trúc Cơ kỳ mà trong tệp lại viết Kim Đan kỳ"
  ✅ Thao tác nguyên tử: hoặc thành công hết, hoặc thất bại hết
"""

import subprocess
import json
import os
import sys
import shutil
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from datetime import datetime
from typing import Optional, List, Tuple

# ============================================================================
# Sửa lỗi bảo mật: import các hàm tiện ích an toàn (P1 MEDIUM)
# ============================================================================
from security_utils import sanitize_commit_message, is_git_available, is_git_repo, git_graceful_operation
from project_locator import resolve_project_root

# Sửa lỗi tương thích mã hóa trên Windows
if sys.platform == "win32":
    enable_windows_utf8_stdio()


class BackupError(RuntimeError):
    """Git backup operation failed."""


class GitBackupManager:
    """Trình quản lý sao lưu dựa trên Git (hỗ trợ hạ cấp êm)"""

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.git_dir = self.project_root / ".git"
        self.git_available = is_git_available()

        if not self.git_available:
            print("⚠️  Git không khả dụng, sẽ dùng chế độ sao lưu cục bộ")
            print("💡 Để bật kiểm soát phiên bản bằng Git, hãy cài đặt Git: https://git-scm.com/")
            return

        # Kiểm tra Git đã khởi tạo chưa
        if not self.git_dir.exists():
            print("⚠️  Git chưa được khởi tạo, vui lòng chạy /webnovel-init trước hoặc tự chạy git init")
            print("💡 Đang tự động khởi tạo Git ngay...")
            self._init_git()

    def _init_git(self) -> bool:
        """Khởi tạo kho Git"""
        try:
            # git init
            subprocess.run(
                ["git", "init"],
                cwd=self.project_root,
                check=True,
                capture_output=True
            )

            # Tạo .gitignore
            gitignore_file = self.project_root / ".gitignore"
            if not gitignore_file.exists():
                with open(gitignore_file, 'w', encoding='utf-8') as f:
                    f.write("""# Python
__pycache__/
*.py[cod]
*.so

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

# Env files
.env
.env.*
!.env.example
""")

            # Commit ban đầu
            subprocess.run(
                ["git", "add", "."],
                cwd=self.project_root,
                check=True,
                capture_output=True
            )

            subprocess.run(
                ["git", "commit", "-m", "Initial commit: Project initialized"],
                cwd=self.project_root,
                check=True,
                capture_output=True
            )

            print("✅ Đã khởi tạo kho Git")
            return True

        except subprocess.CalledProcessError as e:
            print(f"❌ Khởi tạo Git thất bại: {e}")
            return False

    def _run_git_command(self, args: List[str], check: bool = True) -> Tuple[bool, str, str]:
        """Chạy lệnh Git (hỗ trợ hạ cấp êm)"""
        if not self.git_available:
            return False, "", "Git không khả dụng"

        try:
            result = subprocess.run(
                ["git", *args],
                cwd=self.project_root,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=60
            )
            ok = result.returncode == 0
            if check and not ok:
                message = (result.stderr or result.stdout).strip()
                raise BackupError(f"git {' '.join(args)} thất bại: {message}")
            return ok, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            if check:
                raise BackupError(f"git {' '.join(args)} thất bại: Lệnh Git quá thời gian chờ")
            return False, "", "Lệnh Git quá thời gian chờ"
        except OSError as e:
            if check:
                raise BackupError(f"git {' '.join(args)} thất bại: {e}")
            return False, "", str(e)

    @staticmethod
    def _format_git_output(stdout: str, stderr: str) -> str:
        """Gộp đầu ra của Git, ưu tiên giữ thông tin lỗi trong stderr."""
        return "\n".join(part.strip() for part in (stderr, stdout) if part.strip())

    def _local_backup(self, chapter_num: int) -> bool:
        """Sao lưu cục bộ (phương án hạ cấp khi không dùng được Git)"""
        backup_dir = self.project_root / ".webnovel" / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        backup_name = f"snapshot_ch{chapter_num:04d}_{timestamp}"
        backup_path = backup_dir / backup_name

        try:
            backup_path.mkdir(parents=True, exist_ok=True)
            copied = []

            for folder_name in ("Chính-văn", "Dàn-ý", "Thiết-lập"):
                source_dir = self.project_root / folder_name
                if source_dir.exists():
                    shutil.copytree(source_dir, backup_path / folder_name)
                    copied.append(folder_name)

            state_file = self.project_root / ".webnovel" / "state.json"
            if state_file.exists():
                target_state_dir = backup_path / ".webnovel"
                target_state_dir.mkdir(parents=True, exist_ok=True)
                shutil.copy2(state_file, target_state_dir / "state.json")
                copied.append(".webnovel/state.json")

            snapshots = sorted(
                (path for path in backup_dir.glob("snapshot_ch*") if path.is_dir()),
                key=lambda path: path.name,
            )
            for old_snapshot in snapshots[:-10]:
                shutil.rmtree(old_snapshot)

            print(f"✅ Sao lưu cục bộ hoàn tất: {backup_path}")
            if copied:
                print(f"📦 Đã sao lưu: {', '.join(copied)}")
            else:
                print("⚠️  Không tìm thấy Chính-văn/Dàn-ý/Thiết-lập hoặc state.json để sao lưu")
            return True
        except OSError as e:
            print(f"❌ Sao lưu cục bộ thất bại: {e}")
            return False

    def backup(self, chapter_num: int, chapter_title: str = "") -> bool:
        """
        Sao lưu trạng thái hiện tại (Git commit + tag, hoặc sao lưu cục bộ)

        Args:
            chapter_num: số chương
            chapter_title: tên chương (tùy chọn)
        """
        print(f"📝 Đang sao lưu chương {chapter_num}...")

        # Nếu không dùng được Git thì sao lưu cục bộ
        if not self.git_available:
            return self._local_backup(chapter_num)

        # Step 1: git add .
        success, stdout, stderr = self._run_git_command(["add", "."], check=False)
        if not success:
            print(f"❌ Sao lưu thất bại: git add thất bại: {self._format_git_output(stdout, stderr)}")
            return False

        # Step 2: git commit
        commit_message = f"Chapter {chapter_num}"
        if chapter_title:
            # ============================================================================
            # Sửa lỗi bảo mật: làm sạch thông điệp commit, chống chèn lệnh (CWE-77) - P1 MEDIUM
            # Mã cũ: commit_message += f": {chapter_title}"
            # Lỗ hổng: chapter_title có thể chứa cờ Git (như --author, --amend) dẫn tới chèn lệnh
            # ============================================================================
            safe_chapter_title = sanitize_commit_message(chapter_title)
            commit_message += f": {safe_chapter_title}"

        success, stdout, stderr = self._run_git_command(
            ["commit", "-m", commit_message],
            check=False  # Cho phép trường hợp "không có thay đổi"
        )
        commit_output = self._format_git_output(stdout, stderr)

        if not success and "nothing to commit" in commit_output.lower():
            print("⚠️  Chương này không có thay đổi, bỏ qua commit")
            return True
        elif not success:
            print("❌ Sao lưu thất bại: git commit thất bại")
            if commit_output:
                print(commit_output)
            print('💡 Hãy chạy trước: git config user.name "Tên của bạn" && git config user.email "you@example.com"')
            return False

        print(f"✅ Đã commit Git: {commit_message}")

        # Step 3: git tag
        tag_name = f"ch{chapter_num:04d}"

        # Xóa tag cũ (nếu có)
        self._run_git_command(["tag", "-d", tag_name], check=False)

        success, stdout, stderr = self._run_git_command(["tag", tag_name], check=False)
        if not success:
            print(f"⚠️  Tạo tag thất bại (không nghiêm trọng): {self._format_git_output(stdout, stderr)}")
        else:
            print(f"✅ Đã tạo Git tag: {tag_name}")

        return True

    def rollback(self, chapter_num: int) -> bool:
        """
        Khôi phục tiến tới chương chỉ định (tạo commit khôi phục trên nhánh hiện tại)
        """

        tag_name = f"ch{chapter_num:04d}"

        print(f"🔄 Đang khôi phục về chương {chapter_num}...")
        print("💾 Sẽ tạo một commit khôi phục trên nhánh hiện tại, lịch sử không bị mất")

        success, _, error = self._run_git_command(["rev-parse", "--verify", tag_name], check=False)
        if not success:
            print(f"❌ Điểm sao lưu {tag_name} không tồn tại")
            return False

        success, branch, branch_error = self._run_git_command(["symbolic-ref", "--short", "HEAD"], check=False)
        if not success or not branch.strip():
            print(f"❌ Hiện không ở trên nhánh nào, không thể tạo commit khôi phục tiến: {self._format_git_output(branch, branch_error)}")
            return False

        success, stdout, stderr = self._run_git_command(["checkout", tag_name, "--", "."], check=False)

        if not success:
            print(f"❌ Khôi phục thất bại: {self._format_git_output(stdout, stderr)}")
            print(f"💡 Gợi ý: Đảm bảo tag '{tag_name}' tồn tại (chạy --list để xem tất cả bản sao lưu)")
            return False

        success, stdout, stderr = self._run_git_command(["add", "-A"], check=False)
        if not success:
            print(f"❌ Khôi phục thất bại: {self._format_git_output(stdout, stderr)}")
            return False

        success, stdout, stderr = self._run_git_command(
            ["commit", "-m", f"rollback: khôi phục điểm sao lưu {tag_name}"],
            check=False,
        )
        commit_output = self._format_git_output(stdout, stderr)
        if not success and "nothing to commit" not in commit_output.lower():
            print(f"❌ Commit khôi phục thất bại: {commit_output}")
            return False

        print(f"✅ Đã khôi phục về chương {chapter_num} trên nhánh {branch.strip()}!")
        print("\n💡 Gợi ý:")
        print("  - Mọi tệp (state.json + Chính-văn/*.md) đã được khôi phục đồng bộ")
        print("  - Lịch sử commit được giữ nguyên, có thể dùng git log để xem bản ghi khôi phục")

        return True

    def diff(self, chapter_a: int, chapter_b: int):
        """So sánh khác biệt giữa hai phiên bản (Git diff)"""

        tag_a = f"ch{chapter_a:04d}"
        tag_b = f"ch{chapter_b:04d}"

        print(f"📊 So sánh khác biệt giữa chương {chapter_a} và chương {chapter_b}...\n")

        success, output, error = self._run_git_command(["diff", tag_a, tag_b, "--stat"], check=False)

        if not success:
            print(f"❌ So sánh thất bại: {self._format_git_output(output, error)}")
            return

        print("📈 Thống kê thay đổi tệp:")
        print(output)

        # Hiển thị khác biệt chi tiết của state.json
        print("\n📝 Chi tiết thay đổi của state.json:")
        success, state_diff, _ = self._run_git_command(
            ["diff", tag_a, tag_b, "--", ".webnovel/state.json"],
            check=False,
        )

        if success and state_diff:
            print(state_diff[:2000])  # Giới hạn độ dài đầu ra
            if len(state_diff) > 2000:
                print("\n...(đầu ra quá dài, đã cắt bớt)")
        else:
            print("(không có thay đổi)")

    def list_backups(self):
        """Liệt kê mọi bản sao lưu (Git log + tags)"""

        print("\n📚 Danh sách bản sao lưu (Git tags):\n")

        # Lấy mọi tag
        success, tags_output, _ = self._run_git_command(["tag", "-l", "ch*"], check=False)

        if not success or not tags_output:
            print("⚠️  Chưa có bản sao lưu nào")
            return

        tags = sorted(tags_output.strip().split('\n'))

        for tag in tags:
            # Tách số chương
            chapter_num = int(tag[2:])

            # Lấy thông tin commit của tag này
            success, commit_info, _ = self._run_git_command(
                ["log", tag, "-1", "--format=%h %ci %s"],
                check=False,
            )

            if success:
                print(f"📖 {tag} | {commit_info.strip()}")

        print(f"\nTổng cộng: {len(tags)} bản sao lưu")

        # Hiển thị 5 commit gần nhất
        print("\n📜 Lịch sử commit gần đây:\n")
        success, log_output, _ = self._run_git_command(
            ["log", "--oneline", "-5"],
            check=False,
        )

        if success:
            print(log_output)

    def create_branch(self, chapter_num: int, branch_name: str) -> bool:
        """Tạo nhánh từ chương chỉ định (Git branch)"""

        tag_name = f"ch{chapter_num:04d}"

        print(f"🌿 Tạo nhánh từ chương {chapter_num}: {branch_name}")

        # Kiểm tra tag có tồn tại không
        success, _, _ = self._run_git_command(["rev-parse", tag_name], check=False)

        if not success:
            print(f"❌ Tag '{tag_name}' không tồn tại")
            return False

        # Tạo nhánh
        success, output, error = self._run_git_command(["branch", branch_name, tag_name], check=False)

        if not success:
            print(f"❌ Tạo nhánh thất bại: {self._format_git_output(output, error)}")
            return False

        print(f"✅ Đã tạo nhánh: {branch_name}")
        print("\n💡 Chuyển sang nhánh:")
        print(f"  git checkout {branch_name}")

        return True

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Hệ thống quản lý sao lưu tích hợp Git",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ví dụ:
  # Tự động sao lưu sau khi hoàn thành chương 45
  python backup_manager.py --chapter 45

  # Khôi phục về chương 30 (nguyên tử: state.json + mọi tệp .md)
  python backup_manager.py --rollback 30

  # Xem khác biệt giữa chương 20 và chương 40
  python backup_manager.py --diff 20 40

  # Tạo nhánh từ chương 50
  python backup_manager.py --create-branch 50 --branch-name "alternative-ending"

  # Liệt kê tất cả bản sao lưu
  python backup_manager.py --list
        """
    )

    parser.add_argument('--chapter', type=int, help='Số chương cần sao lưu')
    parser.add_argument('--chapter-title', help='Tiêu đề chương (tùy chọn)')
    parser.add_argument('--rollback', type=int, metavar='CHAPTER', help='Khôi phục về chương chỉ định')
    parser.add_argument('--diff', nargs=2, type=int, metavar=('A', 'B'), help='So sánh hai phiên bản')
    parser.add_argument('--create-branch', type=int, metavar='CHAPTER', help='Tạo nhánh từ chương chỉ định')
    parser.add_argument('--branch-name', help='Tên nhánh')
    parser.add_argument('--list', action='store_true', help='Liệt kê tất cả bản sao lưu')
    parser.add_argument('--project-root', default='.', help='Thư mục gốc dự án')

    args = parser.parse_args()

    # Phân giải thư mục gốc dự án (cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện)
    try:
        project_root = str(resolve_project_root(args.project_root))
    except FileNotFoundError as exc:
        print(f"❌ Không thể định vị thư mục gốc dự án (cần chứa .webnovel/state.json): {exc}", file=sys.stderr)
        sys.exit(1)

    # Tạo trình quản lý
    manager = GitBackupManager(project_root)

    # Thực hiện thao tác
    if args.chapter:
        manager.backup(args.chapter, args.chapter_title or "")

    elif args.rollback:
        manager.rollback(args.rollback)

    elif args.diff:
        manager.diff(args.diff[0], args.diff[1])

    elif args.create_branch:
        if not args.branch_name:
            print("❌ Tạo nhánh cần có tham số --branch-name")
            sys.exit(1)
        manager.create_branch(args.create_branch, args.branch_name)

    elif args.list:
        manager.list_backups()

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
