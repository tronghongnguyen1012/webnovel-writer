"""
Script khởi động Dashboard

Cách dùng:
    python -m dashboard.server --project-root /path/to/novel-project
    python -m dashboard.server                   # Tự động đọc từ con trỏ .claude
"""

import argparse
import os
import sys
import webbrowser
from pathlib import Path


def _resolve_project_root(cli_root: str | None) -> Path:
    """Phân giải PROJECT_ROOT theo thứ tự ưu tiên: CLI > biến môi trường > con trỏ .claude > CWD."""
    if cli_root:
        return Path(cli_root).resolve()

    env = os.environ.get("WEBNOVEL_PROJECT_ROOT")
    if env:
        return Path(env).resolve()

    # Thử đọc từ con trỏ .claude
    cwd = Path.cwd()
    pointer = cwd / ".claude" / ".webnovel-current-project"
    if pointer.is_file():
        target = pointer.read_text(encoding="utf-8").strip()
        if target:
            p = Path(target)
            if p.is_dir() and (p / ".webnovel" / "state.json").is_file():
                return p.resolve()

    # Dự phòng cuối cùng: thư mục hiện tại
    if (cwd / ".webnovel" / "state.json").is_file():
        return cwd.resolve()

    print("ERROR: Không xác định được PROJECT_ROOT (cần thư mục có chứa .webnovel/state.json)", file=sys.stderr)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Webnovel Dashboard Server")
    parser.add_argument("--project-root", type=str, default=None, help="Thư mục gốc dự án truyện")
    parser.add_argument("--host", default="127.0.0.1", help="Địa chỉ lắng nghe")
    parser.add_argument("--port", type=int, default=8765, help="Cổng lắng nghe")
    parser.add_argument("--no-browser", action="store_true", help="Không tự động mở trình duyệt")
    args = parser.parse_args()

    project_root = _resolve_project_root(args.project_root)
    print(f"Đường dẫn dự án: {project_root}")

    # Import trễ để xử lý đường dẫn trước
    import uvicorn
    from .app import create_app

    app = create_app(project_root)

    url = f"http://{args.host}:{args.port}"
    print(f"Khởi động Dashboard: {url}")
    print(f"Tài liệu API: {url}/docs")

    if not args.no_browser:
        webbrowser.open(url)

    uvicorn.run(app, host=args.host, port=args.port, log_level="info")


if __name__ == "__main__":
    main()
