---
name: system-data-flow-redirect
purpose: Chuyển hướng tới phiên bản chuẩn chính thức
---

<context>
Tệp này đã được chuyển về một vị trí thống nhất để tránh tình trạng nhiều phiên bản không đồng bộ.
</context>

<instructions>

## Vị trí phiên bản chuẩn chính thức

`${CLAUDE_PLUGIN_ROOT}/skills/webnovel-query/references/system-data-flow.md`

## Cách tải

```bash
cat "${CLAUDE_PLUGIN_ROOT}/skills/webnovel-query/references/system-data-flow.md"
```

## Tham khảo nhanh

### Cấu trúc thư mục
```text
Thư mục gốc dự án/
├── Chính-văn/           # Tệp chương truyện [Chính văn]
├── Dàn-ý/           # Dàn ý quyển / dàn ý chương [Dàn ý]
├── Thiết-lập/         # Thế giới quan / hệ thống sức mạnh / hồ sơ nhân vật [Bộ thiết lập]
└── .webnovel/
    ├── state.json          # Trạng thái chuẩn tinh gọn
    ├── workflow_state.json # Điểm dừng quy trình (legacy)
    ├── index.db            # Chỉ mục SQLite
    └── archive/            # Dữ liệu lưu trữ dài hạn
```

### Thay đổi cốt lõi của cấu trúc hiện tại
- **Kiến trúc hai Agent**: Context Agent (Đọc) + Data Agent (Ghi)
- **Không dùng XML tag**: Viết chính văn thuần túy, Data Agent AI tự động trích xuất thực thể
- **Lưu trữ SQLite**: `entities`/`aliases`/`state_changes` đã chuyển sang `index.db`
- **Tinh gọn `state.json`**: Giữ kích thước < 5KB, chủ yếu chứa `progress`/`protagonist_state`/`strand_tracker`/`disambiguation`

</instructions>
