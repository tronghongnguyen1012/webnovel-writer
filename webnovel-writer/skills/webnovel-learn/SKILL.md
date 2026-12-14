---
name: webnovel-learn
description: Rút trích mô thức viết thành công từ phiên trò chuyện hiện tại và ghi vào `project_memory.json`.
allowed-tools: Read Bash
argument-hint: "[kinh nghiệm viết cần ghi nhớ]"
---

# /webnovel-learn

## Bảo vệ thư mục gốc dự án (phải xác nhận trước)

- Phải thực thi tại thư mục gốc dự án (cần có `.webnovel/state.json`)
- Dùng đầu vào thống nhất để phân giải thư mục gốc dự án, tránh ghi nhầm thư mục:

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT:?}/scripts"
export PROJECT_ROOT="$(python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"
```

## Mục tiêu

Rút trích các mô thức viết tái sử dụng được (móc câu / nhịp truyện / đối thoại / vi trả thưởng...) và nối thêm vào `.webnovel/project_memory.json`.

## Quy trình thực thi

1. Đọc `progress.current_chapter` trong `"$PROJECT_ROOT/.webnovel/state.json"` làm số chương hiện tại; nếu thiếu thì dùng `source_chapter: null`, không chặn quy trình.
2. Phân tích đầu vào của bạn (phần kinh nghiệm sau lệnh `/webnovel-learn`; nếu rỗng thì lấy cách viết được bạn đồng ý trong phiên trò chuyện này), phân loại `pattern_type` (`hook`/`pacing`/`dialogue`/`payoff`/`emotion`/`format`/`other`, không xếp được thì dùng `other`).
3. Gọi `project-memory add-pattern` để ghi vào dữ liệu, không được tự viết tay hay ghép chuỗi JSON:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" project-memory add-pattern \
  --pattern-type "{pattern_type}" \
  --description "{đầu vào của bạn hoặc mô tả đầy đủ đã chắt lọc}" \
  --category "{phân loại, có thể để trống}" \
  --importance "{high|medium|low}"
```

## Ràng buộc

- Không xóa bản ghi cũ, chỉ nối thêm.
- Trước khi nối thêm, quét các `patterns` đã có; nếu trùng hệt cả `pattern_type` + `description` thì bỏ qua và báo cho bạn, chỉ giống một phần thì không khử trùng lặp.
- Cấm dùng `Write` hoặc sửa thủ công `.webnovel/project_memory.json`.

## Tiêu chí thành công

- `project_memory.json` tồn tại và đúng định dạng hợp lệ, `pattern` mới đã được nối vào mảng `patterns`.
- Đầu ra có `status: success` và đối tượng `learned` đầy đủ.

## Khôi phục khi lỗi

| Sự cố | Cách khôi phục |
|---|---|
| `project_memory.json` không tồn tại | Script tự động khởi tạo `{"patterns": []}` rồi tiếp tục |
| Lỗi phân tích JSON | Không ghi dữ liệu lỗi, thông báo tệp hỏng và gợi ý bạn tự sửa thủ công |
| Thiếu `state.json` không lấy được số chương | Dùng `source_chapter: null`, không chặn quy trình |
