---
name: webnovel-doctor
description: Khám sức khỏe và chẩn đoán chỉ đọc cho dự án truyện mạng (`/webnovel-doctor`) — kiểm tra thư mục, tệp, JSON, SQLite, cấu hình RAG, thư viện phụ thuộc và sản phẩm build Dashboard có đầy đủ không.
version: 0.1.0
allowed-tools: Read Bash
argument-hint: "[--chapter N] [--deep]"
---

# Webnovel Doctor

## Mục tiêu

Chẩn đoán chỉ đọc cho dự án truyện hiện tại: xác nhận thư mục, tệp, JSON, SQLite, cấu hình RAG, gói phụ thuộc Python và sản phẩm build Dashboard cần có ở giai đoạn hiện tại có đầy đủ hay không.

## Nguyên tắc

1. Chẩn đoán chỉ đọc: không ghi tệp dự án, không tự động sửa, không tự cài đặt gói phụ thuộc, không khởi chạy Dashboard.
2. Chạy `project-status` lấy trạng thái rút gọn trước, rồi chạy `doctor` để kiểm tra theo đúng giai đoạn của dự án.
3. Thống nhất dùng `python -X utf8` để tránh lỗi mã hóa đường dẫn chứa ký tự Unicode/tiếng Việt/tiếng Trung.
4. Giải thích tác động và gợi ý sửa cho từng mục bị thiếu theo đúng giai đoạn do `runtime` suy ra, không lấy chuẩn của bộ truyện đã viết nhiều chương để soi bộ truyện vừa `init` xong.

## Thực thi

Chuẩn bị đường dẫn:

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT:?}/scripts"
```

Trạng thái rút gọn:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" project-status --format summary
```

Chẩn đoán tiêu chuẩn:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" doctor --format text
```

Kiểm tra riêng một chương thì thêm `--chapter {chapter_num}`, kiểm tra chuyên sâu thì thêm `--deep`.

## Cách xuất kết quả

Báo cáo gồm: `phase` và `target_chapter` hiện tại, có `blocker` nào không, đường dẫn tệp bị thiếu hoặc bất thường, cấu hình RAG / Python / Dashboard có thiếu gì không, tác động của từng vấn đề và thao tác khắc phục đề xuất.

Không thực hiện sửa trực tiếp lên dự án, không hiển thị hoặc yêu cầu bạn dán `API key`.
