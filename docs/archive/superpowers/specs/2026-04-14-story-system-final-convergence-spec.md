# Spec gom cuối cùng của Story System

> **Ngày**: 2026-04-14
> **Trạng thái**: bản thảo v1
> **Định vị**: spec cuối cùng, dựa trên trạng thái mã thật hiện tại, gom Story System từ "các bán thành phẩm cùng tồn tại" về "mạch chính sáu tầng + đồng bộ phía tiêu thụ"

---

## 1. Định vị tài liệu

### 1.1 Spec này giải quyết vấn đề gì

Các tài liệu trước đã lần lượt trả lời ba câu hỏi:

- [`current-system-diagnosis.md`](../../architecture/current-system-diagnosis.md)
  - Hệ thống hiện tại rời ở đâu, trùng ở đâu, bán thành phẩm ở đâu
- [`2026-04-12-story-system-evolution-spec.md`](./2026-04-12-story-system-evolution-spec.md)
  - Mạch chính sáu tầng phải trông thế nào
- [`2026-04-14-context-agent-writing-brief-design.md`](./2026-04-14-context-agent-writing-brief-design.md)
  - Cửa phiếu nhiệm vụ trước khi viết gom lại ra sao

Spec này giải quyết câu hỏi trực tiếp hơn:

> Không xét tương thích ngược, làm sao gom một lần mã, CSV, hợp đồng, chuỗi nộp, chuỗi projection và phía tiêu thụ hiện tại về trạng thái dùng được cuối cùng.

### 1.2 Kết luận một câu

Mục tiêu của lần gom này không phải "bổ sung thêm một module", mà là:

- Làm đủ sáu tầng
- Xóa thẳng đường ghi rải rác cũ
- `context_manager` hạ thành bộ lắp JSON thuần
- `CSV_CONFIG + bảng phán quyết + cây hợp đồng + commit/projection` thành mạch chính duy nhất
- Mọi bên tiêu dùng chỉ ăn hợp đồng và góc nhìn projection

---

## 2. Các quyết định then chốt đã xác nhận

Lượt brainstorming này đã xác nhận các quyết định sau, không dao động nữa:

### 2.1 Phạm vi

- Làm **phủ trọn sáu tầng**
- Không chỉ sửa tầng mã
- Bắt buộc đồng bộ sửa phía tiêu thụ như skill / agent / CLI / eval / docs

### 2.2 Tương thích ngược

- **Không xét tương thích ngược**
- Đường ghi rải rác cũ, đường đọc thẳng cũ, đường fallback cũ, xóa được là xóa
- Không giữ song song đường deprecated

### 2.3 `context_manager`

- Hạ thành **bộ lắp JSON payload thuần**
- Không còn lo kết xuất text
- Không giữ logic snapshot phục vụ đầu ra văn bản kiểu bản hướng dẫn cũ

### 2.4 `CSV_CONFIG`

- Đặt trong `reference_search.py`
- Hình thái mô phỏng `ui-ux-pro-max/core.py`
- Mỗi bảng khai báo tường minh `file / search_cols / output_cols / poison_cols / role`

### 2.5 Tầng phán quyết

- Tạo riêng `Quy-tắc-phán-quyết.csv`
- key là thể loại
- Nó trả lời "trúng rồi thì phân xử thế nào, ưu tiên ai, chèn tầng nào", không phải "tra bảng nào"

### 2.6 `anti-ai-guide.md` và `core-constraints.md`

- `anti-ai-guide.md` giữ làm nguồn sự thật dạng md
  - Không tách vào CSV
  - Không cho bên tiêu dùng đọc thẳng
  - Chỉ được viết lại sau khi thượng nguồn hấp thụ ở bước cần thiết
- `core-constraints.md` không đọc nguyên bài nữa
  - Tách thành ràng buộc cụ thể
  - Rải theo bước vào hợp đồng, runtime, review, kiểm tra commit và văn bản phía tiêu thụ

### 2.7 Nguồn sự thật của phía tiêu thụ

- Mọi bên tiêu dùng chỉ được ăn trực tiếp:
  - Cây hợp đồng
  - `CHAPTER_COMMIT`
  - Góc nhìn projection
- Không cho runtime đọc thẳng CSV / md / reference để vá lỗ nữa

### 2.8 Phạm vi thể loại đợt đầu

Lần này làm tốt trước 7 thể loại:

1. Kỳ huyễn phương Tây
2. Tiên hiệp phương Đông
3. Khoa huyễn mạt thế
4. Đô thị đời thường
5. Đô thị tu chân
6. Đô thị cao võ
7. Lịch sử cổ đại

Các thể loại còn lại không nằm trong phạm vi lượt gom này.

### 2.9 Thứ tự thực hiện

- Đẩy từ tầng dưới lên
- Đi tuần tự, không song song
- Gom chắc nền móng trước, rồi mới đồng bộ bên tiêu dùng

---

## 3. Chuỗi tổng thể

Chuỗi cuối cùng cố định là:

```text
Bảng tri thức / bảng phán quyết
        ↓
CSV_CONFIG + reference_search
        ↓
story_system_engine
        ↓
MASTER / VOLUME / CHAPTER / REVIEW
        ↓
context_manager (chỉ xuất JSON)
        ↓
context-agent (viết phiếu nhiệm vụ theo ví dụ)
        ↓
webnovel-write Step 2 (chỉ ăn phiếu nhiệm vụ)
        ↓
review / data-agent
        ↓
CHAPTER_COMMIT
        ↓
projection writers
        ↓
state / index / summaries / memory / vector
```

Ở đây có hai ranh giới cứng:

1. Phía tiêu thụ không đọc thẳng tầng tri thức lúc chạy nữa
2. Dữ kiện sau khi viết chỉ được vào các kho qua `CHAPTER_COMMIT -> projection`

---

## 4. Section 1: tầng đăng ký `CSV_CONFIG`

### 4.1 Phải làm gì

Đưa `CSV_CONFIG` kiểu đăng ký vào `reference_search.py`, thay phần viết cứng toàn cục hiện tại:

- `_SEARCH_FIELD_WEIGHTS`
- `_CONTENT_COLUMNS`

đổi thành mỗi bảng tự định nghĩa:

- `file`
- `search_cols`
- `output_cols`
- `poison_cols`
- `role`

### 4.2 Hình thái mục tiêu

```python
CSV_CONFIG = {
    "Quy-tắc-đặt-tên": {
        "file": "Quy-tắc-đặt-tên.csv",
        "search_cols": ["Từ khóa", "Ý định và từ đồng nghĩa", "Tóm tắt cốt lõi"],
        "output_cols": ["Mã số", "Đối tượng đặt tên", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_cols": ["Độc điểm"],
        "role": "base",
    },
    "Cách-viết-cảnh": {
        "file": "Cách-viết-cảnh.csv",
        "search_cols": ["Từ khóa", "Ý định và từ đồng nghĩa", "Tóm tắt cốt lõi"],
        "output_cols": ["Mã số", "Tên mô thức", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_cols": ["Độc điểm"],
        "role": "base",
    },
    "Suy-luận-thể-loại-và-tông-truyện": {
        "file": "Suy-luận-thể-loại-và-tông-truyện.csv",
        "search_cols": ["Từ khóa thể loại", "Biệt danh"],
        "output_cols": ["Thể loại", "Tông truyện mặc định", "Bảng cơ bản gợi ý", "Bảng động gợi ý"],
        "poison_cols": ["Độc điểm"],
        "role": "route",
    },
    "Quy-tắc-phán-quyết": {
        "file": "Quy-tắc-phán-quyết.csv",
        "search_cols": ["Thể loại"],
        "output_cols": [
            "Thể loại",
            "Ưu tiên văn phong",
            "Ưu tiên điểm sảng",
            "Chiến lược nhịp mặc định",
            "Trọng số độc điểm",
            "Phân xử xung đột",
            "Tầng chèn contract",
            "Anti-pattern",
        ],
        "poison_cols": [],
        "role": "reasoning",
    },
}
```

### 4.3 Yêu cầu thay đổi

- `reference_search.py`
  - Đổi sang đọc cấu hình per-table từ `CSV_CONFIG`
- `story_system_engine.py`
  - Không viết cứng vai trò bảng bên trong nữa
  - Đổi sang dùng `CSV_CONFIG`
- Thêm script kiểm tra
  - Kiểm tra `CSV_CONFIG`
  - Kiểm tra tiêu đề cột CSV
  - Kiểm tra `README.md`

### 4.4 Nghiệm thu

- Cùng một CLI trên các bảng khác nhau đúng là dùng `search_cols` khác nhau
- Trường của mỗi bảng trong `CSV_CONFIG` đều tìm được trong tiêu đề CSV
- Script kiểm tra đạt

---

## 5. Section 2: vá nội dung CSV

### 5.1 Phải làm gì

Kiểm toán và vá thống nhất một lượt các bảng hiện có, để tầng phán quyết và tầng hợp đồng tiêu dùng ổn định.

### 5.2 Vấn đề trọng điểm

- Tên cột độc điểm không thống nhất
- Bảng định tuyến thiếu trường
- Điền từ đồng nghĩa chưa đủ
- Độ phủ các thể loại không đều

### 5.3 Cải tạo cụ thể

#### 5.3.1 Thống nhất cột độc điểm

Đổi tên thống nhất các cột cũ sau thành `Độc điểm`:

- `Cách viết sai mẫu`
- `Cách viết cần tránh`
- `Lỗi thường gặp`
- `Lỗi sập nhịp thường gặp`

#### 5.3.2 Bổ sung trường cho bảng định tuyến

`Suy-luận-thể-loại-và-tông-truyện.csv` ít nhất bổ sung đủ:

- `Bảng cơ bản gợi ý`
- `Bảng động gợi ý`
- `Tông truyện mặc định`
- `Mỏ neo văn phong`

#### 5.3.3 Quy tắc bổ sung nội dung

Mọi việc bổ sung đều làm tay, không viết script chuyển tự động.

Yêu cầu tối thiểu:

- Mỗi bảng phủ ít nhất các cảnh thường gặp của 7 thể loại này
- Mỗi `Ý định và từ đồng nghĩa` ít nhất 3 cách diễn đạt đồng nghĩa
- Mỗi `Độc điểm` không rỗng

#### 5.3.4 Đồng bộ README

`README.md` phải cập nhật đồng bộ:

- Tên thống nhất của cột độc điểm
- Trường mới của bảng định tuyến
- Mô tả schema từng bảng

### 5.4 Nghiệm thu

- Cột độc điểm của mọi bảng thống nhất tên `Độc điểm`
- Bảng định tuyến trả về được bảng cơ bản và bảng động gợi ý
- `README` khớp với `CSV_CONFIG`

---

## 6. Section 3: bảng phán quyết

### 6.1 Phải làm gì

Tạo `Quy-tắc-phán-quyết.csv` làm `Reasoning Layer` độc lập.

Nó không lo "tra bảng nào", chỉ lo:

- Trúng nhiều mục thì chọn thế nào
- Loại điểm sảng nào ưu tiên
- Loại độc điểm nào chí mạng hơn
- Kết quả chèn vào tầng nào của cây hợp đồng

### 6.2 Ranh giới với bảng định tuyến

- Bảng định tuyến: trả lời "tra bảng nào"
- Bảng phán quyết: trả lời "tra được rồi thì dùng thế nào"

Đây đúng là quan hệ tương ứng trong `ui-ux-pro-max` giữa:

- `products.csv`
- `ui-reasoning.csv`

### 6.3 Trường

`Quy-tắc-phán-quyết.csv` ít nhất gồm:

- `Thể loại`
- `Ưu tiên văn phong`
- `Ưu tiên điểm sảng`
- `Chiến lược nhịp mặc định`
- `Trọng số độc điểm`
- `Phân xử xung đột`
- `Tầng chèn contract`
- `Anti-pattern`

### 6.4 Độ phủ đợt đầu

Phủ trước 7 thể loại, mỗi thể loại 1 dòng.

### 6.5 Nghiệm thu

- `source_trace` truy ngược được tới bảng phán quyết
- Khi trúng nhiều bảng, thứ tự đúng theo `Phân xử xung đột`
- Đầu ra cùng thể loại giải thích được "vì sao những mục này vào hợp đồng"

---

## 7. Section 4: nối bảng phán quyết vào engine

### 7.1 Vấn đề hiện tại

`story_system_engine.build()` hiện chỉ có:

1. Định tuyến
2. Tìm kiếm
3. Lắp ráp thẳng

Không có tầng phán quyết tường minh.

### 7.2 Quy trình mục tiêu

Đổi thành:

1. `_route()`
2. `_collect_tables()`
3. `_load_reasoning()`
4. `_apply_reasoning()`
5. `_rank_anti_patterns()`
6. `_assemble_contract()`

### 7.3 Phương thức mới

- `_load_reasoning(genre)`
- `_apply_reasoning(reasoning, base, dynamic)`
- `_rank_anti_patterns(reasoning, ...)`
- `_assemble_contract(ranked, anti_patterns, reasoning)`

### 7.4 `source_trace`

Nội dung cuối cùng vào hợp đồng đều phải kèm:

- `source_table`
- `source_id`
- `reasoning_rule`
- `priority_rank`
- `inject_target`

### 7.5 Nghiệm thu

- Thứ tự `writing_guidance` đúng theo bảng phán quyết
- `source_trace` đều có `reasoning_rule`
- Mục xung đột ưu tiên thấp được lọc hoặc hạ cấp

---

## 8. Section 5: rút gọn `context_manager`

### 8.1 Mục tiêu

Đưa `context_manager.py` từ:

- Lắp dữ liệu
- Kết xuất văn bản
- Bộ đệm snapshot
- Bản hướng dẫn checklist/chấm điểm

hạ thành:

- **Bộ lắp JSON payload thuần**

### 8.2 Trách nhiệm giữ lại

- Đọc contracts
- Đọc runtime sources
- Lắp `genre_profile`
- Lắp `writing_guidance`
- Lắp `reader_signal`
- Lắp `plot_structure`
- Lắp `prewrite_validation`
- Trả về dict thống nhất

### 8.3 Trách nhiệm bị xóa

- Mọi `_render_*`
- Mọi đầu ra text kiểu bản hướng dẫn cũ
- Quản lý snapshot phục vụ kết xuất text
- Logic nội tuyến trùng với builder đã tách

### 8.4 Hình thái đầu ra

`build_context()` chỉ trả về:

```json
{
  "meta": {"context_contract_version": "v3", "chapter": 12},
  "story_contract": {},
  "runtime_status": {},
  "latest_commit": {},
  "prewrite_validation": {},
  "plot_structure": {},
  "scene": {},
  "writing_guidance": {},
  "reader_signal": {},
  "genre_profile": {},
  "long_term_memory": {},
  "core": {}
}
```

### 8.5 Yêu cầu liên quan

- `snapshot_manager.py`
  - Nếu không còn bên tiêu dùng nào khác thì xóa cả tệp
- `extract_chapter_context.py`
  - Không còn gánh trách nhiệm bản hướng dẫn văn bản kiểu kiểm toán cũ
- Phiếu nhiệm vụ viết cuối cùng
  - Do `context-agent` sinh thẳng từ JSON payload + ví dụ

### 8.6 Nghiệm thu

- `context_manager.py` ép xuống dưới 400 dòng
- Không còn đầu ra bản hướng dẫn kiểu ghép chuỗi
- Đã xóa logic snapshot

---

## 9. Section 6: dọn đường ghi rải rác cũ

### 9.1 Vấn đề

Hiện vẫn có hai đường ghi cùng tồn tại:

- Chuỗi mới: `data-agent -> chapter-commit -> projection`
- Chuỗi cũ: skill / agent ghi thẳng `state / index / summaries / memory`

Bắt buộc gom thành một.

### 9.2 Các đường phải xóa

#### `webnovel-write`

- Step 2 gọi thẳng `state set-chapter-status`
- Step 4 gọi thẳng `state set-chapter-status`

#### Các cửa ghi thẳng khác

- Mọi `index process-chapter` trong skill / agent
- Mọi mô tả ghi thẳng `state/index/memory` trong data-agent

### 9.3 Các chỗ ghi thẳng hợp lệ được giữ

Chỉ giữ:

- `webnovel-init`
- `webnovel-plan`
- Lệnh sửa tay thuộc nhóm vận hành

đều không nằm trong mạch chính sáng tác.

### 9.4 `chapter_status`

Không để skill đẩy tay từng bước nữa.

Đổi thành:

- accepted commit -> projection đẩy tới `chapter_committed`
- rejected commit -> projection đẩy tới `chapter_rejected`

### 9.5 Nghiệm thu

- Trong `skills/` và `agents/` không còn `state set-chapter-status`
- Trong `skills/` và `agents/` không còn `index process-chapter`
- Mỗi kho chỉ do projection writer tương ứng ghi

---

## 10. Section 7: gom tầng projection

### 10.1 Mục tiêu

Xác nhận `CHAPTER_COMMIT -> projection` là chuỗi ghi duy nhất, và bổ sung đủ độ phủ định tuyến sự kiện.

### 10.2 Việc phải làm

#### 10.2.1 Bổ sung đủ `EventProjectionRouter`

Đối chiếu `story_event_schema.py`, bảo đảm phủ đủ loại sự kiện.

#### 10.2.2 `chapter_status` thống nhất do `state_projection_writer` đẩy

- accepted -> `chapter_committed`
- rejected -> `chapter_rejected`

#### 10.2.3 Ghi ngược `projection_status` vào commit

Trong tệp commit cuối cùng không được sót `pending`.

#### 10.2.4 Cô lập lỗi

Một writer thất bại:

- Không chặn writer khác
- Mục thất bại ghi `failed`
- Cho phép chỉ chạy bù writer thất bại

### 10.3 Nghiệm thu

- `projection_status` cuối cùng đều là `done / failed / skipped`
- Sau accepted commit trạng thái tự đẩy
- Một writer thất bại không kéo sập cả chuỗi

---

## 11. Section 8: đồng bộ phía tiêu thụ

### 11.1 Các tệp phải sửa

- `agents/context-agent.md`
- `agents/data-agent.md`
- `agents/reviewer.md` (khi cần)
- `skills/webnovel-write/SKILL.md`
- `skills/webnovel-review/SKILL.md`
- `skills/webnovel-query/SKILL.md`
- `skills/webnovel-plan/SKILL.md` (kiểm tra)
- `skills/webnovel-init/SKILL.md` (kiểm tra)
- `skills/webnovel-dashboard/SKILL.md`
- `skills/webnovel-write/evals/evals.json`
- `docs/guides/commands.md`

### 11.2 Thay đổi then chốt

#### `webnovel-write`

- Xóa chỗ ghi thẳng trạng thái ở Step 2/4
- Xóa chỗ Step 2 nạp thẳng `core-constraints` / `anti-ai-guide`
- Step 1 sinh phiếu nhiệm vụ
- Step 2 chỉ ăn phiếu nhiệm vụ
- Step 5 rút gọn thành:
  - Gọi data-agent
  - Gọi chapter-commit
  - Xác nhận projection hoàn thành

#### `context-agent`

- research dùng bản nền
- Cuối cùng viết phiếu nhiệm vụ theo ví dụ
- Không xuất cấu trúc ba tầng của gói thực thi cũ nữa

#### `data-agent`

- Chỉ trích dữ kiện
- Chỉ cho ra commit artifacts
- Không ghi thẳng `state/index/memory` nữa

#### `webnovel-query`

- Đường truy vấn đổi sang commit / projection
- Không ráp thẳng nguồn sự thật cũ lúc chạy nữa

### 11.3 Test tĩnh

`test_prompt_integrity.py` ít nhất thêm:

- skill / agent không được nhắc tới lệnh ghi rải rác đã xóa
- `data-agent` không ghi thẳng
- Mọi lệnh con CLI được nhắc tới đều có trong bảng đăng ký

### 11.4 Nghiệm thu

- skills / agents không còn nhắc tới đường ghi rải rác cũ
- Test tĩnh đạt
- eval và tài liệu lệnh đã đồng bộ

---

## 12. Section 9: tăng cường chỉ mục vector + giao diện truy vấn theo thời gian

### 12.1 Lượt này chỉ làm tăng cường nhẹ

Không đưa vào engine đồ thị thật sự, không làm hệ thống đồ thị cấp dự án mới.

Lượt này chỉ làm hai việc nhẹ:

1. Sau commit ghi thực thể/sự kiện vào chỉ mục vector
2. Thêm giao diện truy vấn theo thời gian thống nhất cho các bảng SQLite hiện có

### 12.2 Bổ sung ngữ nghĩa thực thể cho chỉ mục vector

#### `EventProjectionRouter`

Thêm định tuyến `vector` cho sự kiện then chốt:

- `character_state_changed`
- `power_breakthrough`
- `relationship_changed`
- `world_rule_revealed`
- `world_rule_broken`
- `artifact_obtained`

#### Thêm `vector_projection_writer.py`

Trách nhiệm:

- Lấy `accepted_events`
- Lấy `entity_deltas`

chuyển thành câu ngôn ngữ tự nhiên rồi ghi vào kho vector.

Ví dụ:

- `Chương 47: Hàn Lập đột phá lên Trúc Cơ sơ kỳ`
- `Chương 47: quan hệ giữa Hàn Lập và Trần Xảo Thiến đổi thành hợp tác`

### 12.3 Giao diện truy vấn theo thời gian

Tạo `knowledge_query.py`, cung cấp:

- `entity_state_at_chapter(entity_id, chapter)`
- `entity_relationships_at_chapter(entity_id, chapter)`

cho giai đoạn research của `context-agent` gọi.

### 12.4 Những việc không làm

- Không đưa vào `neo4j`
- Không đưa vào `petgraph`
- Không duyệt đồ thị
- Không trực quan hóa quan hệ

### 12.5 Nghiệm thu

- Chunk sự kiện vào được kho vector
- Truy vấn trạng thái ở chương chỉ định dùng được
- Truy vấn quan hệ ở chương chỉ định dùng được
- RAG trúng được cùng lúc chunk chính văn và chunk sự kiện

---

## 13. Thứ tự thực hiện

Lượt này đi nghiêm ngặt tuần tự:

1. `CSV_CONFIG`
2. Vá nội dung CSV
3. Bảng phán quyết
4. Nối bảng phán quyết vào engine
5. Rút gọn `context_manager`
6. Dọn đường ghi rải rác cũ
7. Gom tầng projection
8. Đồng bộ phía tiêu thụ
9. Tăng cường chỉ mục vector + truy vấn theo thời gian

Lý do rất đơn giản:

- Đây không phải vòng lặp thường ngày
- Đây là lần gom hệ thống một lần
- Trạng thái trung gian tồn tại bao lâu không quan trọng
- Quan trọng là tiêu chuẩn nghiệm thu từng bước rõ ràng, trạng thái cuối đúng

---

## 14. Phán đoán cuối cùng

Phán đoán cuối cùng của spec này nén được thành năm câu:

1. Sáu tầng phải gom cùng nhau, không thể chỉ vá bốn tầng đầu
2. Phía tiêu thụ không được đọc thẳng tầng tri thức nữa, chỉ được ăn hợp đồng và góc nhìn projection
3. `core-constraints` phải tách thành ràng buộc cụ thể, không đọc nguyên bài nữa
4. `anti-ai-guide` giữ lại, nhưng chỉ do thượng nguồn hấp thụ rồi viết lại
5. `CHAPTER_COMMIT -> projection` là đường nguồn sự thật duy nhất sau khi viết

Làm tới bước này, `webnovel-writer` mới thật sự từ "các bán thành phẩm cùng tồn tại" bước vào trạng thái "mạch chính thống nhất".
