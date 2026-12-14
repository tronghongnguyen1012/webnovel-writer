# Tài liệu tham chiếu (References)

Thư mục này lưu toàn bộ tài liệu tham chiếu của `webnovel-writer` để các skill và script đọc khi chạy.

## Cấu trúc thư mục

| Thư mục / Tệp | Vai trò | Cách sử dụng |
|---|---|---|
| `csv/` | Các mục tri thức có cấu trúc (9 bảng CSV) | Truy vấn BM25 qua `reference_search.py` |
| `csv/README.md` | Quy chuẩn schema CSV và quy tắc nhập liệu | Tài liệu tham chiếu cho người biên tập |
| `csv/genre-canonical.md` | Bảng enum thể loại chuẩn (ánh xạ `canonical_genre` + `platform_tag`) | Tham chiếu + đối chiếu hằng số trong mã nguồn |
| `genre-profiles.md` | Hồ sơ thể loại (dự phòng; các thể loại phổ biến đã chuyển vào Story Contracts) | `ContextManager` đọc trực tiếp |
| `reading-power-taxonomy.md` | Phân loại học về sức hút đọc tiếp | Các skill đọc trực tiếp |
| `review-schema.md` | Định nghĩa định dạng đầu ra của bước thẩm định | `webnovel-review` đọc trực tiếp |
| `index/` | Chỉ mục metadata (`loading-map`, `gap-register`) | Tài liệu tham chiếu |
| `outlining/` | Tài liệu tham chiếu phần lập dàn ý | `webnovel-plan` đọc |
| `review/` | Tài liệu tham chiếu phần thẩm định | `webnovel-review` đọc |
| `shared/` | Tài liệu tham chiếu dùng chung giữa nhiều skill | Nhiều skill cùng đọc |

## Ranh giới giữa Markdown (`md`) và CSV

- **`md`**: Quy trình chuẩn, phương pháp luận, schema thẩm định, ràng buộc cứng, hướng dẫn trau chuốt câu chữ.
- **`CSV`**: Tri thức viết truyện có thể tách thành từng mục, quy tắc đặt tên, kỹ pháp viết cảnh, mẫu tình tiết.

Tệp `md` đóng vai trò cổng kiểm soát hành vi cho LLM, còn tệp `CSV` đóng vai trò kho tri thức cho công cụ tìm kiếm.

## Chuỗi tiêu thụ tài liệu

Luồng tiêu thụ đầy đủ từ `init -> plan -> write -> review` xem tại `index/reference-loading-map.md`.

## Kiểm tra hợp lệ

```bash
cd webnovel-writer/scripts
py -X utf8 validate_csv.py
py -X utf8 validate_csv.py --format json
```
