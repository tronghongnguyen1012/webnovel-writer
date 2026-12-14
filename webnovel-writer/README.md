# Webnovel Writer (Thư mục nguồn plugin)

Gói cài đặt Claude Code cho plugin sáng tác tiểu thuyết mạng dài kỳ. Bản giới thiệu đầy đủ, hướng dẫn cài đặt và điều hướng tài liệu xem tại [README ở thư mục gốc kho mã nguồn](../README.md).

> Đây là bản **Việt hóa** của `lingfengQAQ/webnovel-writer` (fork tại `https://github.com/tronghongnguyen1012/webnovel-writer`, nhánh `viet-hoa`), giữ nguyên giấy phép **GPL-3.0**. Tài liệu này dành cho người dùng và người bảo trì đang làm việc trực tiếp với gói plugin, liệt kê các thành phần bên trong và cách kiểm chứng tối thiểu.

## Thành phần trong gói

| Loại | Số lượng | Vị trí |
|------|------|------|
| Skills (lệnh gạch chéo) | 7 | `skills/<name>/SKILL.md` |
| Agents (subagent) | 4 | `agents/*.md` |
| Công cụ Python | Cổng thống nhất | `scripts/webnovel.py` |
| Dữ liệu thể loại / lối viết | 9 CSV | `references/csv/*.csv` |
| Mẫu thể loại | Theo từng thể loại | `templates/genres/*.md` |
| Frontend Dashboard | Đóng gói sẵn | `dashboard/frontend/dist/` (phát hành kèm gói, không cần build cục bộ) |

### 7 Skill

| Lệnh | Mục đích |
|------|------|
| `/webnovel-init` | Khởi tạo chuyên sâu bộ khung dự án, bộ thiết lập và tổng cương |
| `/webnovel-plan` | Tách dàn ý quyển, dòng thời gian, dàn ý chương và ghi ngược thiết lập mới phát sinh |
| `/webnovel-write` | Viết chương trọn gói: ngữ cảnh → phác thảo → thẩm định → trau chuốt → commit → sao lưu |
| `/webnovel-review` | Thẩm định chương theo nhiều chiều và lưu chỉ số vào cơ sở dữ liệu |
| `/webnovel-query` | Tra cứu thiết lập, nhân vật, phục bút và thông tin runtime (chỉ đọc) |
| `/webnovel-learn` | Kết tinh lối viết hiệu quả vào trí nhớ dài hạn của dự án |
| `/webnovel-dashboard` | Khởi chạy bảng điều khiển trực quan chỉ đọc |

### 4 Agent

| Agent | Nhiệm vụ | Được gọi bởi |
|-------|------|---------|
| `context-agent` | Nghiên cứu ngữ cảnh trước khi viết, xuất phiếu nhiệm vụ viết chương | `/webnovel-write` Step 1 |
| `reviewer` | Thẩm định sự kiện thực tế theo từng khía cạnh | `/webnovel-write` Step 3, `/webnovel-review` |
| `data-agent` | Trích xuất sự kiện từ chính văn, tạo commit artifacts | `/webnovel-write` Step 5 |
| `deconstruction-agent` | Phân tích sách tham khảo, rút trích kỹ thuật viết có thể chuyển giao | `/webnovel-init` Step 1.5 |

## Phụ thuộc và cài đặt

Cài đặt bản Việt hóa từ fork `tronghongnguyen1012/webnovel-writer` (nhánh `viet-hoa`) qua Claude Code Marketplace (khuyến nghị):

```bash
claude plugin marketplace add tronghongnguyen1012/webnovel-writer#viet-hoa --scope user
claude plugin install webnovel-writer@webnovel-writer-marketplace --scope user
```

Cài đặt gói phụ thuộc Python:

```bash
python -m pip install -r scripts/requirements.txt
```

Truy xuất RAG yêu cầu cấu hình `.env` tại thư mục gốc dự án truyện (nếu thiếu sẽ tự động lùi về tìm kiếm từ khóa BM25). Chi tiết xem tại [RAG và cấu hình](../docs/guides/rag-and-config.md).

## Kiểm chứng tối thiểu

```bash
# Kiểm tra sơ bộ đường dẫn / thư mục gốc dự án / sức khỏe Story System
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" preflight

# Kiểm thử prompt và chuỗi dữ liệu
python -m pytest -q --no-cov
```

> Khi kiểm thử cài đặt trong môi trường sạch (clean-room), nên dùng `git archive` hoặc bản clone sạch để tránh đưa các tệp sinh ra khi phát triển như `node_modules/`, `__pycache__/`, `.coverage` vào phép thử `--plugin-dir`.

## Giấy phép

[GPL-3.0](LICENSE). Điều hướng tài liệu đầy đủ xem tại [README gốc](../README.md) và [docs/](../docs/README.md).
