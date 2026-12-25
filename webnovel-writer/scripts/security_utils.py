#!/usr/bin/env python3
"""
Thư viện hàm tiện ích an toàn
Các hàm an toàn dùng chung cho hệ thống webnovel-writer

Ngày tạo: 2026-01-02
Lý do tạo: kiểm tra bảo mật phát hiện lỗ hổng vượt đường dẫn và chèn lệnh
Cách khắc phục: quản lý tập trung mọi hàm làm sạch đầu vào liên quan tới bảo mật
"""

import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from typing import Any, Dict, Optional, Union

# Thử import filelock (phụ thuộc tùy chọn)
try:
    from filelock import FileLock
    HAS_FILELOCK = True
except (ImportError, OSError):
    FileLock = None  # type: ignore[assignment]
    HAS_FILELOCK = False


def sanitize_filename(name: str, max_length: int = 100) -> str:
    """
    Làm sạch tên tệp, chống tấn công vượt đường dẫn (CWE-22)

    Hàm then chốt về bảo mật - vá lỗ hổng vượt đường dẫn của extract_entities.py

    Args:
        name: tên tệp gốc (có thể chứa ký tự vượt đường dẫn)
        max_length: độ dài tối đa của tên tệp (mặc định 100 ký tự)

    Returns:
        Tên tệp an toàn (chỉ gồm tên tệp cơ bản, đã bỏ mọi thông tin đường dẫn)

    Ví dụ:
        >>> sanitize_filename("../../../etc/passwd")
        'passwd'
        >>> sanitize_filename("C:\\Windows\\System32")
        'System32'
        >>> sanitize_filename("Tên nhân vật bình thường")
        'Tên_nhân_vật_bình_thường'

    Kiểm chứng an toàn:
        - ✅ Chống vượt thư mục (../, ..\\)
        - ✅ Chống đường dẫn tuyệt đối (/, C:\\)
        - ✅ Bỏ ký tự đặc biệt
        - ✅ Giới hạn độ dài
    """
    # Step 1: Chỉ giữ tên tệp cơ bản (bỏ mọi đường dẫn)
    safe_name = os.path.basename(name)

    # Step 2: Bỏ dấu phân cách đường dẫn (bảo hiểm hai lớp)
    safe_name = safe_name.replace('/', '_').replace('\\', '_')

    # Step 3: Chỉ giữ ký tự an toàn
    # Cho phép: chữ cái mọi ngôn ngữ (kể cả tiếng Việt có dấu), chữ số (0-9), gạch dưới (_), gạch nối (-)
    safe_name = re.sub(r'[^\w\u4e00-\u9fff-]', '_', safe_name)

    # Step 4: Gộp các gạch dưới liền nhau (cho đẹp)
    safe_name = re.sub(r'_+', '_', safe_name)

    # Step 5: Giới hạn độ dài
    if len(safe_name) > max_length:
        safe_name = safe_name[:max_length]

    # Step 6: Bỏ gạch dưới ở đầu và cuối
    safe_name = safe_name.strip('_')

    # Step 7: Bảo đảm không rỗng (lập trình phòng thủ)
    if not safe_name:
        safe_name = "unnamed_entity"

    return safe_name


def sanitize_commit_message(message: str, max_length: int = 200) -> str:
    """
    Làm sạch thông điệp commit Git, chống chèn lệnh (CWE-77)

    Hàm then chốt về bảo mật - vá lỗ hổng chèn lệnh của backup_manager.py

    Args:
        message: thông điệp commit gốc (có thể chứa cờ Git)
        max_length: độ dài tối đa của thông điệp (mặc định 200 ký tự)

    Returns:
        Thông điệp commit an toàn (đã bỏ cờ đặc biệt của Git và ký tự nguy hiểm)

    Ví dụ:
        >>> sanitize_commit_message("Test\\n--author='Attacker'")
        'Test  author Attacker'
        >>> sanitize_commit_message("--amend Chapter 1")
        'amend Chapter 1'

    Kiểm chứng an toàn:
        - ✅ Chống chèn nhiều dòng (ký tự xuống dòng)
        - ✅ Chống chèn cờ Git (--xxx)
        - ✅ Chống nhầm dấu ngăn tham số (dấu nháy)
        - ✅ Chống cờ một chữ cái (-x)
    """
    # Step 1: Bỏ ký tự xuống dòng (chống chèn tham số nhiều dòng)
    safe_msg = message.replace('\n', ' ').replace('\r', ' ')

    # Step 2: Bỏ cờ đặc biệt của Git (tham số bắt đầu bằng --)
    safe_msg = re.sub(r'--[\w-]+', '', safe_msg)

    # Step 3: Bỏ dấu nháy (chống nhầm dấu ngăn tham số)
    safe_msg = safe_msg.replace("'", "").replace('"', '')

    # Step 4: Bỏ dấu - ở đầu (chống cờ một chữ cái như -m)
    safe_msg = safe_msg.lstrip('-')

    # Step 5: Gộp khoảng trắng liền nhau (cho đẹp)
    safe_msg = re.sub(r'\s+', ' ', safe_msg)

    # Step 6: Giới hạn độ dài
    if len(safe_msg) > max_length:
        safe_msg = safe_msg[:max_length]

    # Step 7: Bỏ khoảng trắng đầu và cuối
    safe_msg = safe_msg.strip()

    # Step 8: Bảo đảm không rỗng
    if not safe_msg:
        safe_msg = "Untitled commit"

    return safe_msg


def create_secure_directory(path: str, mode: int = 0o700) -> Path:
    """
    Tạo thư mục an toàn (chỉ chủ sở hữu truy cập được)

    Hàm then chốt về bảo mật - vá lỗ hổng thiếu cấu hình quyền tệp

    Args:
        path: đường dẫn thư mục
        mode: chế độ quyền (mặc định 0o700, chỉ chủ sở hữu đọc ghi chạy)

    Returns:
        Đối tượng Path

    Ví dụ:
        >>> create_secure_directory('.webnovel')
        PosixPath('.webnovel')  # drwx------ (700)

    Kiểm chứng an toàn:
        - ✅ Chỉ chủ sở hữu truy cập được (0o700)
        - ✅ Chống người cùng nhóm đọc
        - ✅ Tương thích đa nền tảng (Windows/Linux/macOS)
    """
    path_obj = Path(path)

    # Truyền mode trên Windows sẽ gây hành vi ACL khó lường (đo thực tế: vừa tạo thư mục xong đã không truy cập được).
    # Vì vậy trên Windows không truyền mode, giữ quyền thừa kế mặc định; chỉ dùng mode trên hệ kiểu Unix.
    if os.name == 'nt':
        os.makedirs(path, exist_ok=True)
    else:
        os.makedirs(path, mode=mode, exist_ok=True)

    # Bảo hiểm hai lớp: đặt quyền tường minh (có hệ thống bỏ qua tham số mode của makedirs)
    if os.name != 'nt':  # Hệ Unix (Linux/macOS)
        os.chmod(path, mode)

    return path_obj


def create_secure_file(file_path: str, content: str, mode: int = 0o600) -> None:
    """
    Tạo tệp an toàn (chỉ chủ sở hữu đọc ghi)

    Args:
        file_path: đường dẫn tệp
        content: nội dung tệp
        mode: chế độ quyền (mặc định 0o600, chỉ chủ sở hữu đọc ghi)

    Kiểm chứng an toàn:
        - ✅ Chỉ chủ sở hữu đọc ghi được (0o600)
        - ✅ Chống người dùng khác truy cập
    """
    # Tạo tệp
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    # Đặt quyền (chỉ hệ Unix)
    if os.name != 'nt':
        os.chmod(file_path, mode)


def validate_integer_input(value: str, field_name: str) -> int:
    """
    Kiểm tra và chuyển đầu vào thành số nguyên (chế độ nghiêm ngặt)

    Hàm then chốt về bảo mật - vá lỗ hổng kiểm tra yếu của update_state.py

    Args:
        value: giá trị đầu vào (chuỗi)
        field_name: tên trường (dùng trong thông báo lỗi)

    Returns:
        Số nguyên sau khi chuyển

    Raises:
        ValueError: đầu vào không phải số nguyên hợp lệ

    Ví dụ:
        >>> validate_integer_input("123", "chapter_num")
        123
        >>> validate_integer_input("abc", "level")
        ValueError: ❌ Lỗi: level phải là số nguyên, nhận được: abc
    """
    try:
        return int(value)
    except ValueError:
        print(f"❌ Lỗi: {field_name} phải là số nguyên, nhận được: {value}", file=sys.stderr)
        raise ValueError(f"Invalid integer input for {field_name}: {value}")


# ============================================================================
# Dò môi trường Git (hỗ trợ hạ cấp êm)
# ============================================================================

# Đệm kết quả dò Git có dùng được không
_git_available: Optional[bool] = None


def is_git_available() -> bool:
    """
    Dò xem Git có dùng được không

    Returns:
        bool: Git có dùng được không

    Ghi chú:
        - Kết quả dò được đệm lại, tránh dò nhiều lần
        - Để hạ cấp êm trong môi trường không có Git
    """
    global _git_available

    if _git_available is not None:
        return _git_available

    import subprocess

    try:
        result = subprocess.run(
            ["git", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        _git_available = result.returncode == 0
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        _git_available = False

    return _git_available


def is_git_repo(path: Union[str, Path]) -> bool:
    """
    Dò xem thư mục chỉ định có phải kho Git không

    Args:
        path: đường dẫn thư mục

    Returns:
        bool: có phải kho Git không
    """
    if not is_git_available():
        return False

    path = Path(path)
    git_dir = path / ".git"
    return git_dir.exists() and git_dir.is_dir()


def git_graceful_operation(
    args: list,
    cwd: Union[str, Path],
    *,
    fallback_msg: str = "Git không khả dụng, bỏ qua thao tác kiểm soát phiên bản"
) -> tuple:
    """
    Chạy thao tác Git êm (không dùng được Git thì lặng lẽ hạ cấp)

    Args:
        args: tham số lệnh Git (không gồm 'git')
        cwd: thư mục làm việc
        fallback_msg: thông báo khi hạ cấp

    Returns:
        (success: bool, output: str, was_skipped: bool)
        - success: thao tác có thành công không
        - output: nội dung đầu ra
        - was_skipped: có bị bỏ qua vì không dùng được Git không

    Ví dụ:
        >>> success, output, skipped = git_graceful_operation(
        ...     ["add", "."], cwd="/path/to/project"
        ... )
        >>> if skipped:
        ...     print("Git not available, using fallback")
    """
    if not is_git_available():
        print(f"⚠️  {fallback_msg}", file=sys.stderr)
        return False, "", True

    import subprocess

    try:
        result = subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=60
        )
        return result.returncode == 0, result.stdout, False
    except subprocess.TimeoutExpired:
        print(f"⚠️  Thao tác Git quá thời gian chờ: git {' '.join(args)}", file=sys.stderr)
        return False, "", False
    except OSError as e:
        print(f"⚠️  Thao tác Git thất bại: {e}", file=sys.stderr)
        return False, "", False


# ============================================================================
# Ghi tệp nguyên tử (chống xung đột đồng thời và hỏng dữ liệu)
# ============================================================================


class AtomicWriteError(Exception):
    """Ngoại lệ khi ghi nguyên tử thất bại"""
    pass


def _replace_with_retry(
    temp_path: Union[str, Path],
    file_path: Union[str, Path],
    *,
    attempts: int = 10,
    first_delay: float = 0.02,
    max_delay: float = 0.5,
) -> None:
    """
    os.replace có thử lại giãn cách (chỉ với PermissionError).

    Trên Windows, khi tệp đích đang bị tiến trình khác mở trong chốc lát (file watcher của trình soạn thảo, phần mềm diệt virus,
    ổ đồng bộ, trình lập chỉ mục - đều không bật cờ chia sẻ FILE_SHARE_DELETE), os.replace báo
    WinError 5; việc chiếm giữ thường chỉ vài mili giây, giãn cách ngắn rồi thử lại là qua (issue #125).
    Thử hết số lần thì ném ra PermissionError của lần cuối.
    """
    delay = first_delay
    for attempt in range(attempts):
        try:
            os.replace(temp_path, file_path)
            return
        except PermissionError:
            if attempt == attempts - 1:
                raise
            time.sleep(delay)
            delay = min(delay * 2, max_delay)


def atomic_write_json(
    file_path: Union[str, Path],
    data: Dict[str, Any],
    *,
    use_lock: bool = True,
    backup: bool = True,
    indent: int = 2
) -> None:
    """
    Ghi tệp JSON nguyên tử, chống xung đột đồng thời và hỏng dữ liệu (CWE-362, CWE-367)

    Hàm then chốt về bảo mật - khắc phục nguy cơ ghi đồng thời state.json

    Chiến lược hiện thực:
    1. Ghi vào tệp tạm (cùng thư mục, bảo đảm cùng hệ thống tệp)
    2. Tùy chọn: dùng filelock lấy khóa độc quyền
    3. Tùy chọn: sao lưu tệp gốc
    4. Đổi tên nguyên tử (os.replace trên POSIX là nguyên tử)

    Args:
        file_path: đường dẫn tệp đích
        data: từ điển dữ liệu cần ghi
        use_lock: có dùng khóa tệp không (cần thư viện filelock)
        backup: có sao lưu tệp gốc trước khi ghi không
        indent: thụt lề JSON (mặc định 2)

    Raises:
        AtomicWriteError: ném ra khi ghi thất bại

    Ví dụ:
        >>> atomic_write_json('.webnovel/state.json', {'progress': {'chapter': 10}})

    Kiểm chứng an toàn:
        - ✅ Chống hỏng dữ liệu do ghi giữa chừng (ghi tệp tạm trước)
        - ✅ Chống xung đột ghi đồng thời (filelock)
        - ✅ Hỗ trợ quay lui (cơ chế sao lưu)
        - ✅ Tương thích đa nền tảng
    """
    file_path = Path(file_path)
    parent_dir = file_path.parent
    parent_dir.mkdir(parents=True, exist_ok=True)

    # Chuẩn bị nội dung JSON
    try:
        json_content = json.dumps(data, ensure_ascii=False, indent=indent)
    except (TypeError, ValueError) as e:
        raise AtomicWriteError(f"Tuần tự hóa JSON thất bại: {e}")

    # Đường dẫn tệp khóa
    lock_path = file_path.with_suffix(file_path.suffix + '.lock')
    backup_path = file_path.with_suffix(file_path.suffix + '.bak')

    # Tạo tệp tạm (cùng thư mục để cùng hệ thống tệp, os.replace mới nguyên tử được)
    fd, temp_path = tempfile.mkstemp(
        suffix='.tmp',
        prefix=file_path.stem + '_',
        dir=parent_dir
    )

    try:
        # Step 1: Ghi tệp tạm
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(json_content)
            f.flush()
            os.fsync(f.fileno())  # Bảo đảm đã ghi xuống đĩa

        # Step 2: Lấy khóa (nếu dùng được và đang bật)
        lock = None
        if use_lock and HAS_FILELOCK:
            lock = FileLock(str(lock_path), timeout=10)
            lock.acquire()

        try:
            # Step 3: Sao lưu tệp gốc (nếu có và đang bật sao lưu)
            if backup and file_path.exists():
                try:
                    import shutil
                    shutil.copy2(file_path, backup_path)
                except OSError:
                    pass  # Sao lưu thất bại không chặn việc ghi

            # Step 4: Đổi tên nguyên tử (trên Windows đích bị chiếm thoáng qua sẽ gây WinError 5, có thử lại giãn cách)
            try:
                _replace_with_retry(temp_path, file_path)
                temp_path = None  # Đánh dấu đã thành công, không cần dọn
            except PermissionError:
                if os.environ.get("WEBNOVEL_TEST_RELAX_ATOMIC_REPLACE") != "1":
                    raise
                # Sandbox kiểm thử có thể cho ghi nhưng không cho thay/xóa tệp đã có; môi trường thật không bật phương án hạ cấp này.
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(json_content)
                    f.flush()
                    os.fsync(f.fileno())

        finally:
            if lock is not None:
                lock.release()

    except Exception as e:
        raise AtomicWriteError(f"Ghi nguyên tử thất bại: {e}")

    finally:
        # Dọn dẹp: xóa tệp tạm (còn tồn tại nghĩa là ghi thất bại)
        if temp_path is not None:
            try:
                os.unlink(temp_path)
            except OSError:
                pass


def read_json_safe(
    file_path: Union[str, Path],
    default: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Đọc tệp JSON an toàn (có giá trị mặc định và xử lý lỗi)

    Args:
        file_path: đường dẫn tệp
        default: giá trị mặc định khi tệp không có hoặc phân tích thất bại

    Returns:
        Từ điển đã phân tích, hoặc giá trị mặc định

    Ví dụ:
        >>> state = read_json_safe('.webnovel/state.json', {})
    """
    file_path = Path(file_path)
    if default is None:
        default = {}

    if not file_path.exists():
        return default

    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError) as e:
        print(f"⚠️ Đọc JSON thất bại ({file_path}): {e}", file=sys.stderr)
        return default


def restore_from_backup(file_path: Union[str, Path]) -> bool:
    """
    Khôi phục tệp từ bản sao lưu

    Args:
        file_path: đường dẫn tệp gốc

    Returns:
        Có khôi phục thành công không

    Ví dụ:
        >>> restore_from_backup('.webnovel/state.json')
        True
    """
    file_path = Path(file_path)
    backup_path = file_path.with_suffix(file_path.suffix + '.bak')

    if not backup_path.exists():
        print(f"⚠️ Tệp sao lưu không tồn tại: {backup_path}", file=sys.stderr)
        return False

    try:
        import shutil
        shutil.copy2(backup_path, file_path)
        print(f"✅ Đã khôi phục từ bản sao lưu: {file_path}")
        return True
    except OSError as e:
        print(f"❌ Khôi phục thất bại: {e}", file=sys.stderr)
        return False


# ============================================================================
# Kiểm thử đơn vị (tự kiểm tra có sẵn)
# ============================================================================

def _run_self_tests():
    """Chạy các kiểm thử an toàn có sẵn"""
    print("🔍 Đang chạy tự kiểm tra các hàm tiện ích bảo mật...")

    # Test 1: sanitize_filename
    assert sanitize_filename("../../../etc/passwd") == "passwd", "Lỗi kiểm thử duyệt đường dẫn"
    assert sanitize_filename("C:\\Windows\\System32") == "System32", "Lỗi kiểm thử đường dẫn Windows"
    assert sanitize_filename("Tên nhân vật") == "Tên nhân vật", "Lỗi kiểm thử tên có dấu tiếng Việt"
    assert sanitize_filename("/tmp/../../../../../etc/hosts") == "hosts", "Lỗi kiểm thử duyệt đường dẫn phức tạp"
    assert sanitize_filename("test///file...name") == "file_name", "Lỗi kiểm thử ký tự đặc biệt"  # Dấu . sẽ bị thay thế
    print("  ✅ sanitize_filename: tất cả kiểm thử đều đạt")

    # Test 2: sanitize_commit_message
    result = sanitize_commit_message("Test\n--author='Attacker'")
    assert "\n" not in result, "Ký tự xuống dòng chưa bị loại bỏ"
    assert "--author" not in result, "Cờ Git chưa bị loại bỏ"
    assert "Attacker" in result, "Nội dung bị xóa nhầm"

    assert sanitize_commit_message("--amend Chapter 1") == "Chapter 1", "Lỗi kiểm thử cờ Git"  # --amend bị loại bỏ hoàn toàn
    assert "'" not in sanitize_commit_message("Test'message"), "Lỗi kiểm thử dấu nháy"
    assert sanitize_commit_message("-m Test") == "m Test", "Lỗi kiểm thử cờ một chữ cái"  # Sau khi bỏ -m sẽ còn "m Test"
    print("  ✅ sanitize_commit_message: tất cả kiểm thử đều đạt")

    # Test 3: validate_integer_input
    assert validate_integer_input("123", "test") == 123, "Lỗi kiểm thử xác thực số nguyên"
    try:
        validate_integer_input("abc", "test")
        assert False, "Đáng lẽ phải ném ra ValueError"
    except ValueError:
        pass
    print("  ✅ validate_integer_input: tất cả kiểm thử đều đạt")

    # Test 4: atomic_write_json
    import tempfile as tf
    test_dir = Path(tf.mkdtemp())
    test_file = test_dir / "test_state.json"

    # Kiểm thử ghi
    test_data = {"chapter": 10, "khóa tiếng Việt": "giá trị tiếng Việt"}
    atomic_write_json(test_file, test_data, use_lock=False, backup=False)
    assert test_file.exists(), "Ghi nguyên tử không tạo được tệp"

    # Kiểm chứng đọc
    with open(test_file, 'r', encoding='utf-8') as f:
        loaded = json.load(f)
    assert loaded == test_data, "Dữ liệu ghi nguyên tử không khớp"

    # Kiểm thử sao lưu
    atomic_write_json(test_file, {"updated": True}, use_lock=False, backup=True)
    backup_file = test_file.with_suffix('.json.bak')
    assert backup_file.exists(), "Không tạo được bản sao lưu"

    # Kiểm thử khôi phục
    restore_from_backup(test_file)
    with open(test_file, 'r', encoding='utf-8') as f:
        restored = json.load(f)
    assert restored == test_data, "Dữ liệu khôi phục không khớp"

    # Dọn dẹp
    import shutil
    shutil.rmtree(test_dir)
    print("  ✅ atomic_write_json: tất cả kiểm thử đều đạt")
    if HAS_FILELOCK:
        print("  ℹ️  filelock khả dụng, đã bật hỗ trợ khóa tệp")
    else:
        print("  ⚠️  Chưa cài filelock, chức năng khóa tệp không khả dụng")

    print("\n✅ Tất cả kiểm thử hàm tiện ích bảo mật đều đạt!")


if __name__ == "__main__":
    # Sửa lỗi mã hóa UTF-8 trên Windows (phải chạy trước khi in)
    if sys.platform == "win32":
        enable_windows_utf8_stdio()

    # Chạy kiểm thử tự kiểm tra
    _run_self_tests()
