# Thiết kế kiến trúc trí nhớ dài hạn hiện có

## Định vị tài liệu

Bài này chỉ mô tả kiến trúc trí nhớ dài hạn đã triển khai trong repo hiện tại và được mạch viết chính thật sự tiêu dùng.

Ở đây không giữ kế hoạch cải tạo lịch sử, cũng không trộn bản thiết kế trạng thái lý tưởng. Tiêu chuẩn phán đoán chỉ có một: trong mã hiện tại có tồn tại thật không, đã nối vào mạch chính chưa.

## Kết luận trong một câu

Hiện thực thật của trí nhớ dài hạn hiện nay là:

- Lấy `.webnovel/memory_scratchpad.json` làm bộ đệm trí nhớ ngữ nghĩa dài hạn
- Lấy `index.db`, `summaries/`, `state.json` làm tầng trạng thái gần và bằng chứng lịch sử
- `MemoryOrchestrator` lắp kết quả ba tầng `working / episodic / semantic`
- Rồi `ContextManager`, `extract_chapter_context.py` và `MemoryContractAdapter` tiêu dùng ra ngoài

Nó đã là một chuỗi dữ liệu chạy được, nhưng chưa phải hệ con trí nhớ hoàn toàn độc lập.

## Ranh giới cốt lõi

### Đã thuộc mạch chính trí nhớ dài hạn

- `scripts/data_modules/memory/schema.py`
- `scripts/data_modules/memory/store.py`
- `scripts/data_modules/memory/writer.py`
- `scripts/data_modules/memory/orchestrator.py`
- `scripts/data_modules/memory/bootstrap.py`
- `scripts/data_modules/memory/compactor.py`
- `scripts/data_modules/memory_contract_adapter.py`
- `scripts/memory_cli.py`
- Việc chèn `long_term_memory` trong `scripts/data_modules/context_manager.py`

### Vẫn là đường nhánh hoặc năng lực lân cận

- `.webnovel/project_memory.json`
- Trí nhớ kinh nghiệm dự án do `/webnovel-learn` tạo ra
- Section `memory` trong `ContextManager`

Phần này được đọc cùng ngữ cảnh, nhưng không đồng nhất với mạch chính trí nhớ dài hạn `memory_scratchpad.json`.

## Sơ đồ kiến trúc hiện có

```text
Kết quả chương / sản phẩm thẩm định
        │
        ▼
MemoryWriter
        │
        ├── ghi memory_scratchpad.json
        ├── duy trì active/outdated/contradicted/tentative
        └── kích hoạt nén và kiểm tra xung đột

state.json / index.db / summaries/ / memory_scratchpad.json
        │
        ▼
MemoryOrchestrator
        │
        ├── working_memory
        ├── episodic_memory
        ├── semantic_memory
        └── long_term_facts / active_constraints / warnings / stats

        ▼
ContextManager
        │
        ├── long_term_memory section
        ├── extract_chapter_context.py
        └── MemoryContractAdapter / memory CLI

        ▼
webnovel-write / review / query / các bên tiêu dùng khác
```

## Phân tầng dữ liệu

### 1. Working Memory

Hiện không lưu riêng, mà ghép tạm lúc chạy, nguồn chính gồm:

- Dàn ý của chương này
- Tóm tắt vài chương gần nhất
- Trạng thái nhân vật chính, tuyến tình tiết, mục chờ khử nhập nhằng trong `state.json`

Tầng này do `MemoryOrchestrator._build_working_memory()` tạo.

### 2. Episodic Memory

Hiện chủ yếu lấy từ bằng chứng có cấu trúc gần đây của `index.db`, không phải hệ tìm kiếm lịch sử đa dụng độc lập.

Nguồn chính:

- Thay đổi trạng thái gần đây
- Thay đổi quan hệ gần đây
- Bản ghi xuất hiện gần đây

Tầng này do `MemoryOrchestrator._build_episodic_memory()` tạo, đặc điểm là thiên về "bằng chứng gần đây", không phải gọi lại ngữ nghĩa toàn kho.

### 3. Semantic Memory

Kho lưu trữ cốt lõi của trí nhớ dài hạn hiện nay là `.webnovel/memory_scratchpad.json`.

Nó do `ScratchpadManager` đọc ghi, lưu theo ngăn phân loại:

- `character_state`
- `story_facts`
- `world_rules`
- `timeline`
- `open_loops`
- `reader_promises`
- `relationships`

Mỗi mục trí nhớ thống nhất dùng cấu trúc `MemoryItem`, các trường cốt lõi gồm:

- `id`
- `layer`
- `category`
- `subject`
- `field`
- `value`
- `payload`
- `status`
- `source_chapter`
- `evidence`
- `updated_at`

Các trạng thái được hỗ trợ:

- `active`
- `outdated`
- `contradicted`
- `tentative`

## Chuỗi ghi

### 1. Kết quả chương vào `MemoryWriter`

Sau khi mạch viết chính nộp chương, kết quả có cấu trúc được giao cho `MemoryWriter.update_from_chapter_result()`.

Các nguồn ghi đã hiện thực gồm:

- `state_changes`
- `entities_new`
- `relationships_new`
- `chapter_meta.hook`
- `memory_facts`

Trong đó `memory_facts` dùng cho ánh xạ có cấu trúc sâu hơn, hiện hỗ trợ:

- `timeline_events`
- `world_rules`
- `open_loops`
- `reader_promises`

### 2. `ScratchpadManager` bỏ trùng và hội tụ trạng thái

Quy tắc cốt lõi của `ScratchpadManager.upsert_item()`:

- Tính key bỏ trùng theo quy tắc khóa chính của từng loại
- Giá trị cũ cùng key hạ thành `outdated`
- Giá trị mới ghi thành mục đang hiệu lực
- Giữ giá trị cũ để kiểm toán và truy hồi

Quy tắc khóa chính của từng loại do `schema.py` định nghĩa thống nhất, ví dụ:

- `character_state`：`subject + field`
- `relationship`：`subject + field`
- `world_rule`：`subject + field`
- `open_loop`：`subject`

### 3. Vượt ngưỡng thì nén

`ScratchpadManager.save()` gọi `compactor.py` khi đạt ngưỡng.

Chiến lược nén hiện tại gồm:

- `outdated` cùng key chỉ giữ mục mới nhất
- Dọn phục bút đã thu hồi
- Dòng thời gian quá cũ gộp thành `story_fact` dạng tóm tắt
- Tổng lượng vẫn vượt thì cắt toàn cục theo trạng thái và độ mới

### 4. Dự án cũ nạp bù được

`memory bootstrap` nạp bù từ `index.db` và `summaries/` hiện có thành một bản trí nhớ dài hạn ban đầu.

Nội dung nạp bù được hiện gồm:

- Trạng thái hiện tại của nhân vật
- Thay đổi trạng thái trong lịch sử
- Quan hệ gần đây
- Khối "Phục bút" trong tóm tắt

## Chuỗi đọc và điều phối

### 1. `MemoryOrchestrator` phụ trách đóng gói thống nhất

`MemoryOrchestrator.build_memory_pack()` là cửa đọc thống nhất của trí nhớ dài hạn hiện nay.

Nó làm bốn việc:

1. Dựng `working_memory`
2. Dựng `episodic_memory`
3. Đọc các mục `active` trong `memory_scratchpad.json`
4. Lọc, giới hạn, bổ sung cảnh báo và thông tin thống kê

Các trường cốt lõi của đầu ra gồm:

- `working_memory`
- `episodic_memory`
- `semantic_memory`
- `long_term_facts`
- `active_constraints`
- `recent_changes`
- `warnings`
- `stats`

Trong đó:

- `semantic_memory` và `long_term_facts` hiện là cùng một nhóm dữ kiện ngữ nghĩa dài hạn chèn trực tiếp được
- `active_constraints` chủ yếu trích `world_rule` và `open_loop`
- `warnings` hiện chủ yếu dùng để phơi bày xung đột trí nhớ

### 2. Quy tắc lọc hiện tại

`semantic_memory` không chèn toàn bộ, mà lọc nhẹ một lượt trước.

Căn cứ lọc hiện có:

- `subject / field / value` của mục trí nhớ có xuất hiện trong dàn ý chương này không
- Chương nguồn có nằm trong cửa sổ mà cấu hình cho phép không

Rồi cắt theo ngân sách. Ngân sách hiện do `budget.py` và mục cấu hình cùng khống chế.

## Tầng tiêu dùng

### 1. `ContextManager`

`ContextManager` vẫn là bộ tổng lắp ráp ngữ cảnh viết.

Khi `context_use_memory_orchestrator=true`, nó sẽ:

- Gọi `MemoryOrchestrator.build_memory_pack()`
- Chèn kết quả vào section `long_term_memory`
- Rồi cùng `reader_signal / genre_profile / writing_guidance / plot_structure` lắp thành context cuối

Nên quan hệ thật hiện nay không phải "hệ trí nhớ thay hẳn ContextManager", mà là "hệ trí nhớ đã nối vào ContextManager".

### 2. `extract_chapter_context.py`

Script ngữ cảnh trước khi viết trích vài section then chốt từ `ContextManager`, trong đó đã có:

- `reader_signal`
- `genre_profile`
- `writing_guidance`
- `plot_structure`
- `long_term_memory`

Nghĩa là trí nhớ dài hạn đã vào ngữ cảnh viết chính, không còn nằm trong script thí nghiệm riêng.

### 3. `MemoryContractAdapter`

`MemoryContractAdapter` là tầng thích ứng mỏng hướng ra ngoài.

Nó bọc các module hiện có thành giao diện thống nhất, cung cấp:

- `commit_chapter()`
- `load_context()`
- `query_entity()`
- `query_rules()`
- `read_summary()`
- `get_open_loops()`
- `get_timeline()`

Ý nghĩa của tầng này: chuỗi trí nhớ hiện đã có giao diện ổn định, nhưng lưu trữ tầng dưới vẫn dùng lại `state / index / scratchpad / summaries` hiện có.

### 4. CLI

CLI liên quan tới trí nhớ dài hạn hiện chia hai loại:

- `webnovel.py memory ...`
- `memory_cli.py`

Các lệnh thường dùng gồm:

- `memory stats`
- `memory query`
- `memory dump`
- `memory conflicts`
- `memory bootstrap`
- `memory update`

## Phân chia trách nhiệm lưu trữ

### `state.json`

Phụ trách trạng thái lúc chạy, không phụ trách lắng đọng tri thức dài hạn.

Hiện chủ yếu chở:

- Ảnh chụp nhân vật chính
- Tiến độ
- Tuyến tình tiết
- Mục chờ khử nhập nhằng

### `index.db`

Phụ trách bằng chứng lịch sử có cấu trúc.

Khi đọc `episodic_memory`, trí nhớ dài hạn hiện chủ yếu lấy từ đây:

- Thay đổi trạng thái
- Quan hệ
- Bản ghi xuất hiện
- Một phần dữ liệu sức hút đọc tiếp và thẩm định

### `summaries/`

Phụ trách tóm tắt chương và ngữ cảnh viết gần đây.

Trong chuỗi trí nhớ dài hạn, nó có hai tác dụng:

- Làm nguồn tóm tắt gần nhất của `working_memory`
- Khi `bootstrap` thì dùng để nạp bù các câu hỏi mở loại "phục bút"

### `memory_scratchpad.json`

Phụ trách bộ đệm trí nhớ ngữ nghĩa dài hạn, là nguồn sự thật chính của trí nhớ dài hạn hiện nay.

### `project_memory.json`

Phụ trách lắng đọng kinh nghiệm/bài học của dự án, hiện vẫn là đường nhánh độc lập, không gộp với `memory_scratchpad.json`.

## Các năng lực then chốt đã hiện thực

- Trí nhớ dài hạn đã đọc ghi bền được
- Đã có schema thống nhất, enum trạng thái và cấu trúc chia ngăn
- Đã có phát hiện xung đột và hạ cấp trạng thái đơn giản
- Đã có bộ nén chống scratchpad phình mãi
- Đã chèn được trí nhớ dài hạn vào ngữ cảnh viết chính
- Đã có cửa CLI truy vấn, nạp bù và cập nhật tay
- Đã có `MemoryContractAdapter` làm giao diện ngoài ổn định

## Ranh giới và hạn chế hiện tại

### 1. Không phải memory runtime hoàn toàn độc lập

Hiện vẫn phụ thuộc:

- `ContextManager` làm lắp ráp cuối
- `index.db` cung cấp bằng chứng lịch sử gần
- `state.json` cung cấp ảnh chụp lúc chạy

### 2. `episodic_memory` thiên về gần đây, không gọi lại toàn bộ lịch sử

Hiện giống "tầng bằng chứng có cấu trúc gần nhất" hơn, chưa phải hệ hồi tưởng ngữ nghĩa thống nhất xuyên toàn truyện.

### 3. `semantic_memory` vẫn là JSON scratchpad

Hiện chưa có tầng vector ngữ nghĩa dài hạn riêng, cũng chưa có tầng cơ sở dữ liệu đồ thị.

### 4. `project_memory.json` chưa thống nhất với mạch chính trí nhớ dài hạn

Trí nhớ kinh nghiệm dự án và trí nhớ dài hạn của cốt truyện hiện là hai nguồn dữ liệu song song.

### 5. Phân xử xung đột vẫn là quy tắc nhẹ

Hiện chủ yếu là:

- Bỏ trùng theo khóa chính
- Hạ cấp giá trị cũ
- Thống kê xung đột

Chưa có quy trình phân xử ngữ nghĩa xuyên chương nặng hơn.

## Kết luận

Trí nhớ dài hạn trong repo hiện tại đã đi từ "bàn phương án" sang giai đoạn "kiến trúc chạy được", nhưng định vị thật của nó phải là:

- Đã nối vào mạch viết chính
- Đã có cửa lưu bền, điều phối, tiêu dùng và vận hành
- Vẫn xây trên hệ sinh thái `ContextManager + state/index/summaries` hiện có

Vì vậy, tài liệu này chỉ giữ phần "giải thích kiến trúc hiện trạng".

Tài liệu kế hoạch lịch sử đã gỡ bỏ; nếu về sau tiếp tục phát triển thì phải viết spec mới riêng theo trạng thái mã thật lúc đó.
