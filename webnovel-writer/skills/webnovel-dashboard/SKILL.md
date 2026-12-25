---
name: webnovel-dashboard
description: Khởi chạy bảng điều khiển quản lý tiểu thuyết chỉ đọc để xem tiến độ dự án, đồ thị thực thể và nội dung chương truyện.
allowed-tools: Bash Read
---

# Webnovel Dashboard

## Mục tiêu

- Khởi chạy bảng điều khiển Web chỉ đọc ở máy cục bộ để xem tiến độ sáng tác, từ điển thiết lập, đồ thị quan hệ, nội dung chương (`Chính-văn/`, `Dàn-ý/`, `Thiết-lập/`) và dữ liệu sức hút đọc tiếp.
- Hiển thị trạng thái luồng chính Story Runtime: `/api/story-runtime/health`, `latest commit` và tình trạng `fallback`.
- Theo dõi thay đổi trong `.webnovel/`, nhưng không sửa đổi bất kỳ tệp dự án nào.

## Quy trình thực thi

### Step 1: Xác nhận môi trường và thư mục mô-đun

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"

if [ -z "${CLAUDE_PLUGIN_ROOT}" ] || [ ! -d "${CLAUDE_PLUGIN_ROOT}/dashboard" ]; then
  echo "ERROR: Không tìm thấy mô-đun dashboard: ${CLAUDE_PLUGIN_ROOT}/dashboard" >&2
  exit 1
fi

export DASHBOARD_DIR="${CLAUDE_PLUGIN_ROOT}/dashboard"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT}/scripts"
```

### Step 2: Phân giải thư mục gốc dự án

```bash
export PROJECT_ROOT="$(python "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"
echo "Đường dẫn dự án: ${PROJECT_ROOT}"
```

`PROJECT_ROOT` bắt buộc phải phân giải thành công.

### Step 3: Kiểm tra sản phẩm build frontend và thư viện phụ thuộc

```bash
if [ -n "${PYTHONPATH:-}" ]; then
  export PYTHONPATH="${CLAUDE_PLUGIN_ROOT}:${PYTHONPATH}"
else
  export PYTHONPATH="${CLAUDE_PLUGIN_ROOT}"
fi

if [ ! -f "${DASHBOARD_DIR}/frontend/dist/index.html" ]; then
  echo "ERROR: Thiếu sản phẩm build frontend ${DASHBOARD_DIR}/frontend/dist/index.html (dist phải được đóng gói kèm plugin, hãy kiểm tra cài đặt plugin đầy đủ)" >&2
  exit 1
fi
```

Không mặc định cài thêm gói phụ thuộc. Chỉ khi Step 4 khởi chạy thất bại do thiếu thư viện mới gợi ý bạn tự chạy thủ công:

```bash
python -m pip install -r "${DASHBOARD_DIR}/requirements.txt"
```

### Step 4: Khởi chạy Dashboard

```bash
python -m dashboard.server --project-root "${PROJECT_ROOT}"
```

Nếu không muốn tự động mở trình duyệt thì thêm `--no-browser`; nếu muốn đổi cổng thì thêm `--port 9000`.

Sau khi khởi chạy, ưu tiên kiểm tra các endpoint sẵn sàng: `/api/story-runtime/health`, `/api/preflight`.

## Tiêu chí thành công

- Tiến trình Dashboard đã chạy và in ra URL truy cập được; trang web hiển thị dữ liệu dự án (danh sách chương, đồ thị thực thể, v.v.).

## Khôi phục khi lỗi

| Sự cố | Cách khôi phục |
|---|---|
| Khởi chạy báo thiếu thư viện | Chạy thủ công `pip install -r "${DASHBOARD_DIR}/requirements.txt"`, kiểm tra phiên bản Python và mạng |
| Thiếu `dist/` frontend | Kiểm tra gói plugin đã cài đầy đủ chưa; `dist` phải đi kèm plugin |
| Phân giải thư mục gốc dự án thất bại | Kiểm tra `.webnovel/state.json` có tồn tại không và `WORKSPACE_ROOT` có đúng không |
| Cổng bị chiếm | Dùng `--port <cổng_khác>` hoặc tắt tiến trình đang chiếm cổng |
| Trang trắng / thiếu dữ liệu | Kiểm tra trong `.webnovel/` đã có `state.json`, `index.db` và các tệp dữ liệu chưa |

## Ranh giới an toàn

- Bảng điều khiển thuần chỉ đọc, không cung cấp API chỉnh sửa, không sửa bất kỳ tệp dự án nào.
- Phạm vi truy cập tệp bị giới hạn trong `PROJECT_ROOT`, mặc định chỉ lắng nghe trên `localhost`.
