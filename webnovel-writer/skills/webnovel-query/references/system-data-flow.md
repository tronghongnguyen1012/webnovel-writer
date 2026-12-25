---
name: system-data-flow
purpose: Tải khi khởi tạo dự án và truy vấn trạng thái để hiểu cấu trúc dữ liệu
---

<context>
Tệp này dùng để tham khảo cấu trúc dữ liệu của dự án. Mô hình đã nắm sẵn cách tổ chức tệp thông thường, nên ở đây chỉ bổ sung các quy ước thư mục và nhiệm vụ script đặc thù của quy trình sáng tác truyện mạng.
</context>

<instructions>

> ⚠️ Tệp này mô tả cấu trúc dữ liệu tầng chiếu (projection) `.webnovel/` và quy trình viết giai đoạn đầu để phục vụ việc hiểu read-model khi truy vấn. Từ v6.0.0, luồng chính nguồn chuẩn sau khi viết đã chuyển sang Story System (cây khế ước `.story-system/` + `CHAPTER_COMMIT` đã `accepted`); các mô tả "Kiến trúc hai Agent / Chuỗi dữ liệu mỗi chương / Data Agent ghi trực tiếp" bên dưới là quy trình lịch sử, mọi sự thật dữ liệu lấy Story System làm chuẩn.

## Quy ước thư mục

```text
Thư mục gốc dự án/
├── Chính-văn/           # Tệp chương truyện (Chương-0001.md hoặc Quyển-1/Chương-001-Tiêu đề.md) [Chính văn]
├── Dàn-ý/           # Dàn ý quyển / dàn ý chương / dàn ý cảnh [Dàn ý]
├── Thiết-lập/         # Thế giới quan / hệ thống sức mạnh / hồ sơ nhân vật / vật phẩm [Bộ thiết lập]
└── .webnovel/
    ├── state.json          # Trạng thái tinh gọn (< 5KB): tiến độ / nhân vật chính / strand_tracker / khử nhập nhằng
    ├── index.db            # Kho lưu trữ SQLite chính: thực thể / biệt danh / quan hệ / biến đổi trạng thái / chương / cảnh
    ├── workflow_state.json # Điểm dừng quy trình (legacy; v6 chuyển luồng chính sang Story System chapter-commit)
    ├── vectors.db          # Cơ sở dữ liệu vector RAG
    ├── summaries/          # Tóm tắt chương (chNNNN.md)
    └── archive/            # Dữ liệu lưu trữ (nhân vật ít xuất hiện / phục bút đã thu hồi)
```

## Giải thích thay đổi kiến trúc

**Thay đổi cốt lõi**: Giải quyết vấn đề phình to của `state.json` (bùng nổ token sau 20 chương)

| Loại dữ liệu | Nơi lưu bản cũ | Nơi lưu hiện tại |
|---|---|---|
| `entities_v3` | `state.json` | **`index.db`** (bảng `entities`) |
| `alias_index` | `state.json` | **`index.db`** (bảng `aliases`) |
| `state_changes` | `state.json` | **`index.db`** (bảng `state_changes`) |
| `structured_relationships` | `state.json` | **`index.db`** (bảng `relationships`) |
| `progress` | `state.json` | `state.json` (giữ lại) |
| `protagonist_state` | `state.json` | `state.json` (giữ lại) |
| `strand_tracker` | `state.json` | `state.json` (giữ lại) |
| `disambiguation_*` | `state.json` | `state.json` (giữ lại) |

## Kiến trúc hai Agent

```text
Trước khi viết: Context Agent đọc dữ liệu → lắp ghép gói ngữ cảnh
                ├── Đọc dữ liệu tinh gọn từ state.json (tiến độ / cấu hình)
                └── Truy vấn SQL theo nhu cầu từ index.db (thực thể / quan hệ)

Trong khi viết: Writer dùng gói ngữ cảnh để viết chính văn thuần túy (không XML tag)

Sau khi viết:   Data Agent xử lý chính văn → AI trích xuất thực thể → ghi vào chuỗi dữ liệu
                ├── Ghi vào index.db (thực thể / biệt danh / biến đổi trạng thái / quan hệ)
                ├── Cập nhật state.json (tiến độ / ảnh chụp nhân vật chính + chapter_meta)
                └── Ghi vào summaries/chNNNN.md (tóm tắt chương)

Context Agent (Đọc) ←→ index.db + state.json ←→ Data Agent (Ghi)
```

## Tra cứu nhanh nhiệm vụ Script / Module

### Các script cốt lõi

| Script | Đầu vào | Đầu ra |
|---|---|---|
| `init_project.py` | Thông tin dự án | Tạo `.webnovel/state.json` + khởi tạo `index.db` |
| `update_state.py` | Tham số | Cập nhật nguyên tử các trường `state.json` (tiến độ / nhân vật chính / `strand_tracker`) |
| `backup_manager.py` | Số chương | Tự động sao lưu Git |
| `status_reporter.py` | Không | Sinh báo cáo sức khỏe dự án / độ khẩn cấp phục bút |
| `archive_manager.py` | Không | Lưu trữ dài hạn dữ liệu ít hoạt động |
| `data_modules/migrate_state_to_sqlite.py` | Đường dẫn dự án | Di trú `state.json` bản cũ sang SQLite |

### Các module trong `data_modules`

| Module | Trách nhiệm |
|---|---|
| `state_manager.py` | Quản lý trạng thái thực thể (tinh gọn `state.json` + đồng bộ SQLite) |
| `sql_state_manager.py` | Quản lý trạng thái SQLite (thay thế ghi thẳng JSON) |
| `index_manager.py` | Quản lý chỉ mục SQLite (thực thể / biệt danh / quan hệ / biến đổi trạng thái / chương / cảnh) |
| `entity_linker.py` | Đăng ký biệt danh và khử nhập nhằng (giải mơ hồ) |
| `rag_adapter.py` | Nhúng vector và truy xuất ngữ nghĩa |
| `style_sampler.py` | Trích xuất và quản lý mẫu văn phong |
| `api_client.py` | Đóng gói lời gọi LLM API |
| `config.py` | Quản lý cấu hình |

## Chuỗi dữ liệu mỗi chương

```text
1. Context Agent lắp ghép phiếu nhiệm vụ sáng tác
   → Đọc state.json (bản tinh gọn: tiến độ / cấu hình)
   → Truy vấn SQL index.db (thực thể cốt lõi / thực thể theo nhu cầu)
   → Truy xuất RAG (cảnh liên quan)

2. Step 1.5 Thiết kế chương
   → Chọn mở đầu / móc câu / mẫu điểm sảng (tránh trùng 3 chương gần nhất)

3. Writer tạo nội dung chương
   → 2A Bản thảo thô (chính văn thuần)
   → 2B Điều chỉnh văn phong (tùy chọn)

4. Thẩm định (reviewer agent thống nhất)
   → Kiểm tra 5 chiều: tính nhất quán thiết lập / dòng thời gian / mạch lạc tự sự / nhất quán nhân vật / logic
   → Xuất báo cáo thẩm định

5. Trau chuốt đậm chất truyện mạng
   → Sửa lỗi dựa trên báo cáo thẩm định
   → Gia cố quy tắc hương vị truyện mạng

6. Data Agent xử lý chuỗi dữ liệu
   → AI trích xuất thực thể (thay thế phân tích XML tag)
   → Khử nhập nhằng thực thể (chiến lược độ tin cậy)
   → Ghi vào index.db (thực thể / biệt danh / biến đổi trạng thái / quan hệ)
   → Cập nhật state.json (tiến độ / ảnh chụp nhân vật chính + chapter_meta)
   → Ghi vào summaries/chNNNN.md (tóm tắt chương)
   → Nhúng vector (RAG)
   → Đánh giá mẫu văn phong

7. Sao lưu Git (bắt buộc)
```

> `update_state.py` dùng để cập nhật thủ công hoặc qua script các trường `progress`/`protagonist_state`/`strand_tracker`; luồng chính thường do Data Agent đồng bộ đẩy tiến độ khi xử lý chuỗi dữ liệu.

## Cấu trúc tinh gọn của `state.json`

```json
{
  "project_info": {"title": "", "genre": ""},
  "progress": {"current_chapter": N, "total_words": W, "current_volume": 1},
  "protagonist_state": {
    "name": "",
    "power": {"realm": "", "layer": 1, "bottleneck": ""},
    "location": {"current": "", "last_chapter": 0},
    "golden_finger": {"name": "", "level": 1, "skills": []}
  },
  "strand_tracker": {
    "last_quest_chapter": 0,
    "last_fire_chapter": 0,
    "last_constellation_chapter": 0,
    "current_dominant": "quest",
    "chapters_since_switch": 0,
    "history": []
  },
  "relationships": {},
  "plot_threads": {"active_threads": [], "foreshadowing": []},
  "world_settings": {},
  "disambiguation_warnings": [],
  "disambiguation_pending": [],
  "review_checkpoints": [],
  "chapter_meta": {},
  "_migrated_to_sqlite": true
}
```

> **Giải thích cấu trúc hiện tại**: `entities_v3`, `alias_index`, `state_changes`, `structured_relationships` đã chuyển sang `index.db`, không còn lưu trong `state.json`.

## Cấu trúc bảng `index.db`

```sql
-- Bảng thực thể (entities)
CREATE TABLE entities (
    id TEXT PRIMARY KEY,
    type TEXT NOT NULL,           -- nhân vật / địa điểm / vật phẩm / thế lực / chiêu thức
    canonical_name TEXT NOT NULL,
    tier TEXT DEFAULT 'trang trí',     -- cốt lõi / quan trọng / thứ yếu / trang trí
    desc TEXT,
    current_json TEXT,            -- JSON: {realm, location, ...}
    first_appearance INTEGER,
    last_appearance INTEGER,
    is_protagonist INTEGER DEFAULT 0,
    is_archived INTEGER DEFAULT 0
);

-- Bảng biệt danh (aliases - một-nhiều)
CREATE TABLE aliases (
    alias TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    PRIMARY KEY (alias, entity_id, entity_type)
);

-- Bảng biến đổi trạng thái (state_changes)
CREATE TABLE state_changes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_id TEXT NOT NULL,
    field TEXT NOT NULL,
    old_value TEXT,
    new_value TEXT,
    reason TEXT,
    chapter INTEGER NOT NULL
);

-- Bảng quan hệ (relationships)
CREATE TABLE relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_entity TEXT NOT NULL,
    to_entity TEXT NOT NULL,
    type TEXT NOT NULL,
    description TEXT,
    chapter INTEGER NOT NULL,
    UNIQUE(from_entity, to_entity, type)
);

-- Các bảng gốc (giữ nguyên)
CREATE TABLE chapters (...);
CREATE TABLE scenes (...);
CREATE TABLE appearances (...);
```

## Quy trình AI trích xuất của Data Agent

Luồng chính hiện tại không bắt buộc gắn XML tag, do Data Agent trích xuất thông minh:

1. **Nhận diện thực thể**: Nhận diện nhân vật / địa điểm / vật phẩm / thế lực từ ngữ nghĩa chính văn
2. **Khớp thực thể**: Ưu tiên khớp thực thể đã có (qua `alias_index`)
3. **Xử lý khử nhập nhằng (giải mơ hồ)**:
   - Độ tin cậy > 0.8: Tự động áp dụng
   - Độ tin cậy 0.5–0.8: Áp dụng nhưng ghi `warning`
   - Độ tin cậy < 0.5: Đánh dấu chờ xác nhận thủ công
4. **Nhận diện biến đổi trạng thái**: Đột phá cảnh giới / dịch chuyển địa điểm / biến đổi quan hệ
5. **Ghi vào kho lưu trữ**: Ghi trực tiếp vào `index.db` (thực thể / biệt danh / quan hệ / biến đổi trạng thái)

## Quy chuẩn trường phục bút

| Trường | Giá trị chuẩn (giữ nguyên enum) | Giá trị tương thích (lịch sử) |
|---|---|---|
| `status` | `chưa thu hồi` / `đã thu hồi` | `chờ thu hồi` / `đang diễn ra` / `active` / `pending` |

**Các trường khuyến nghị**: `content`, `status`, `planted_chapter`, `target_chapter`, `tier`

## Định dạng `alias_index` (một-nhiều)

```json
{
  "Lâm Thiên": [{"type": "nhân vật", "id": "lintian"}],
  "Thiên Vân Tông": [
    {"type": "địa điểm", "id": "loc_tianyunzong"},
    {"type": "thế lực", "id": "faction_tianyunzong"}
  ]
}
```

Cùng một biệt danh có thể ánh xạ tới nhiều thực thể; khi khử nhập nhằng sẽ dựa theo `type` hoặc ngữ cảnh để phán đoán (giữ nguyên giá trị enum `"nhân vật"`, `"địa điểm"`, `"thế lực"` trong dữ liệu).

</instructions>

<examples>

<example>
<input>Truy vấn tiến độ hiện tại</input>
<output>
```bash
cat "$PROJECT_ROOT/.webnovel/state.json" | jq '.progress'
# Đầu ra: { "current_chapter": 45, "total_words": 135000 }
```
</output>
</example>

<example>
<input>Truy vấn thực thể (SQL)</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index get-entity --id "xiaoyan"
# Đầu ra: {"id": "xiaoyan", "type": "nhân vật", "canonical_name": "Tiêu Viêm", ...}

python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index get-core-entities
# Đầu ra: Toàn bộ thực thể cốt lõi (nhân vật chính + tier=cốt lõi/quan trọng)
```
</output>
</example>

<example>
<input>Tìm thực thể theo biệt danh (một-nhiều)</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index get-by-alias --alias "Thiên Vân Tông"
# Đầu ra: [{"id": "loc_tianyunzong", "type": "địa điểm"}, {"id": "faction_tianyunzong", "type": "thế lực"}]
```
</output>
</example>

<example>
<input>Truy vấn biến đổi trạng thái</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index get-state-changes --entity "xiaoyan" --limit 10
# Đầu ra: [{entity_id, field, old_value, new_value, reason, chapter}, ...]
```
</output>
</example>

<example>
<input>Truy vấn quan hệ</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index get-relationships --entity "xiaoyan"
# Đầu ra: [{from_entity, to_entity, type, description, chapter}, ...]
```
</output>
</example>

<example>
<input>Kiểm tra độ khẩn cấp phục bút</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" status -- --focus urgency
```
</output>
</example>

<example>
<input>Truy vấn lịch sử xuất hiện của thực thể</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" index entity-appearances --entity "lintian"
```
</output>
</example>

<example>
<input>Di trú `state.json` cũ sang SQLite</input>
<output>
```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" migrate -- --backup
# Tự động sao lưu state.json, di trú dữ liệu sang index.db, tinh gọn state.json
```
</output>
</example>

</examples>

<errors>
❌ Ghi trạng thái phục bút là `"chờ thu hồi"` → ✅ Dùng giá trị chuẩn `"chưa thu hồi"`
❌ Cập nhật thủ công quên thêm `planted_chapter` → ✅ Script đã tự động điền bổ sung
❌ Nhầm lẫn đường dẫn lưu trữ → ✅ Cố định là `.webnovel/archive/*.json`
❌ Kỳ vọng `alias_index` trả về một đối tượng đơn → ✅ Cấu trúc hiện tại dùng định dạng mảng (một-nhiều)
❌ Trông chờ trích xuất bằng XML tag → ✅ Luồng chính hiện nay do Data Agent AI tự động trích xuất
❌ Dùng schema `data_modules.state_manager` bản cũ → ✅ Thống nhất dùng cấu trúc `entities_v3`
❌ Vẫn đọc `entities_v3` từ `state.json` → ✅ Chuyển sang truy vấn SQL trên `index.db`
❌ Vẫn ghi dữ liệu lớn vào `state.json` → ✅ Chuyển sang ghi tăng dần vào SQLite
❌ Để `state.json` phình to liên tục → ✅ Chạy script di trú: `python "${SCRIPTS_DIR}/webnovel.py" migrate`
</errors>
