# Schema đầu ra thẩm định (v6)

> **Skill phục vụ chính**: `webnovel-write` Step 3, `webnovel-review` Step 4
> **Tầng nội dung**: Cổng kiểm soát quy trình / định nghĩa schema
> **Nguyên tắc cốt lõi**: JSON do `reviewer` xuất ra là nguồn sự thật duy nhất của bước thẩm định; `review-pipeline` chịu trách nhiệm lưu báo cáo và metrics; skill chính không được tự bịa `overall_score`.

Định dạng đầu ra thống nhất cho `reviewer` agent, thay thế cơ chế chấm điểm cũ trong `checker-output-schema.md`.

## Thay đổi cốt lõi

- **Không chấm tổng điểm**: Bỏ `overall_score`, chuyển sang danh sách vấn đề có cấu trúc.
- **Ngữ nghĩa `blocking`**: Thay thế `timeline_gate` cũ; mọi vấn đề có `severity=critical` mặc định gây chặn (`blocking=true`).
- **Một agent duy nhất**: Không tách thành 6 checker riêng lẻ nữa, thống nhất do `reviewer` agent xuất kết quả.

## Issue Schema

| Trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
|---|---|---|---|
| `severity` | `critical`/`high`/`medium`/`low` | ✅ | Mức độ nghiêm trọng |
| `category` | `continuity`/`setting`/`character`/`timeline`/`ai_flavor`/`logic`/`pacing`/`other` | ✅ | Phân loại vấn đề |
| `location` | `string` | ✅ | Vị trí (ví dụ: `"Đoạn 3"`) |
| `description` | `string` | ✅ | Mô tả vấn đề |
| `evidence` | `string` | ❌ | Trích dẫn nguyên văn hoặc đối chiếu với trí nhớ/dữ liệu trước |
| `fix_hint` | `string` | ❌ | Gợi ý hướng sửa |
| `blocking` | `bool` | ❌ | Có gây chặn hay không (`critical` mặc định là `true`) |

## Quy tắc gây chặn (Blocking)

- Có bất kỳ issue nào mang `blocking=true` → không được bắt đầu Step 4.
- `severity=critical` tự động gán `blocking=true`.
- Các mức `severity` còn lại do `reviewer` agent tự đánh giá theo ngữ cảnh.

## Lưu vết chỉ số (Metrics)

Kết quả gốc do `reviewer` agent xuất ra được lưu thành `review_results.json`, giữ nguyên toàn bộ danh sách `issues`.

Sau đó `review-pipeline` tạo `review_metrics.json` để ghi vào bảng `index.db.review_metrics`. Tệp này gồm hai nhóm trường:

- **Các trường tương thích khi lưu DB**:
  - `start_chapter`
  - `end_chapter`
  - `overall_score` (điểm quy đổi tương thích suy từ mức độ nghiêm trọng của các issue)
  - `dimension_scores`
  - `severity_counts`
  - `critical_issues`
  - `report_file`
  - `notes`
- **Các trường quan sát của v6**:
  - `chapter`
  - `issues_count`
  - `blocking_count`
  - `categories`
  - `timestamp`

Lưu ý:
- Bảng `review_metrics` vẫn giữ nguyên schema tương thích để Dashboard, biểu đồ xu hướng và ngữ cảnh có thể đọc lại.
- `overall_score` chỉ dùng để theo dõi xu hướng và sắp xếp, không thay thế danh sách `issues` gốc.
- Quyết định đóng/mở cổng kiểm soát (`gate`) vẫn căn cứ vào `blocking=true` và chi tiết từng issue.
