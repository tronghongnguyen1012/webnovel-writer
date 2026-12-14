"""
Công cụ phòng vượt đường dẫn (Path Traversal Guard)

Mọi API đọc tệp **bắt buộc** phải đi qua kiểm tra của mô-đun này trước khi truy cập đĩa.
"""

from pathlib import Path
from fastapi import HTTPException


def safe_resolve(project_root: Path, relative: str) -> Path:
    """Phân giải đường dẫn tương đối thành tuyệt đối và đảm bảo nằm trong project_root.

    Raises:
        HTTPException 403 nếu đường dẫn sau phân giải thoát ra ngoài project_root.
    """
    try:
        resolved = (project_root / relative).resolve()
    except (OSError, ValueError):
        raise HTTPException(status_code=403, detail="Đường dẫn không hợp lệ")

    # Yêu cầu chặt chẽ đường dẫn đích phải là thư mục con hoặc chính project_root
    try:
        resolved.relative_to(project_root.resolve())
    except ValueError:
        raise HTTPException(status_code=403, detail="Đường dẫn vượt phạm vi: cấm truy cập tệp ngoài PROJECT_ROOT")

    return resolved
