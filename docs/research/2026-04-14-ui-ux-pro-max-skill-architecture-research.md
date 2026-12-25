# Báo cáo khảo sát kiến trúc Skill UI/UX Pro Max

> Trạng thái tài liệu: `draft` (2026-04-14)

## Mục tiêu tài liệu

Tài liệu này khảo sát cấu trúc kỹ thuật thật của skill `ui-ux-pro-max`, trọng tâm trả lời bốn câu hỏi:

- Nó không phải prompt một tệp, vậy rốt cuộc là cấu trúc gì
- Vì sao nó chạy ổn định chứ không chỉ dựa vào chất đống câu chữ
- Tư tưởng và kiến trúc nào trong đó đáng để `webnovel-writer` học
- Cách làm nào mượn được, cách nào không bê nguyên được

Ghi chú:

- Lần khảo sát này dựa trên thư mục mã nguồn trên máy  
  `C:\Users\lcy\.gemini\tmp\webnovel-writer\ui-ux-pro-max-skill\src\ui-ux-pro-max`
- Mục tiêu khảo sát không phải thuật lại từng tệp, mà là chắt ra thiết kế hệ thống chuyển giao được
- Kết luận sẽ phục vụ spec hội tụ của `references/csv` và `story-system` về sau

## Kết luận trong một câu

Cốt lõi khiến `ui-ux-pro-max` hoạt động được không phải "prompt viết dài", mà là nó biến skill thành một hệ thống tri thức nhỏ gồm **kho tri thức để ngoài + nhân tìm kiếm dùng chung + bộ tổng hợp suy luận tầng trên + tệp chính/tệp ghi đè bền vững + thích ứng phân phối nền tảng**.

Thứ chúng ta thật sự thiếu không phải bộ tổng hợp (`StorySystemEngine` đã gánh vai này), mà là một **tầng phán quyết tường minh, có cấu trúc, rà soát được** — hiện nhiều logic phán quyết vẫn rải rác trong mã engine, CSV, context_manager và văn bản skill, chưa được gom thành tầng cấu hình riêng.

Điều đáng học nhất với chúng ta không phải bản thân dữ liệu UI, mà là năm động tác kiến trúc này:

1. Tách tri thức khỏi văn bản prompt đưa vào bảng có cấu trúc
2. Dùng một primitive tìm kiếm thống nhất để truy vấn các miền tri thức khác nhau
3. Dùng tầng reasoning tường minh để biến "tra được gì" thành "cuối cùng nên phán quyết thế nào"
4. Đưa kết quả lúc chạy thành nguồn sự thật phân tầng `Master + Override`
5. Gom khác biệt nền tảng về tầng mẫu/siêu dữ liệu, không làm bẩn tầng tri thức chính

Nhưng phải nêu trước một khác biệt then chốt: `ui-ux-pro-max` về bản chất là hệ thống tri thức gần như tĩnh kiểu "tổng hợp lúc truy vấn", các miền tri thức của nó (phong cách, phối màu, phông chữ, best practices của tech stack) không tiến hóa theo sự kiện lúc chạy. Còn hệ thống truyện của chúng ta thì có — trạng thái nhân vật, quan hệ, thiết lập, quy tắc thế giới đều đổi liên tục theo từng lần nộp chương. Nghĩa là dù sao chép trọn vẹn bốn tầng đầu của nó, vẫn phải giải thêm bài toán tiến hóa lúc chạy của `Chapter Commit Layer` và `Projection Layer`.

## Phạm vi khảo sát

Lần này trọng tâm xem các nội dung sau:

- `scripts/core.py`
- `scripts/design_system.py`
- `scripts/search.py`
- `data/*.csv`
- `data/stacks/*.csv`
- `data/_sync_all.py`
- `templates/base/*.md`
- `templates/platforms/*.json`

## Phân tầng hệ thống thật của nó

Nhìn từ cấu trúc thư mục, `ui-ux-pro-max` có ít nhất ba tầng vật lý, cộng một đường chạy độc lập:

```text
ui-ux-pro-max/
├── data/        # kho tri thức có cấu trúc
├── scripts/     # tìm kiếm, suy luận, tổng hợp, lưu bền
└── templates/   # mẫu nội dung skill, siêu dữ liệu cài đặt nền tảng
```

Đường chạy thì là:

```text
query
  -> search.py
  -> core.py / design_system.py
  -> đầu ra có cấu trúc hoặc sản phẩm lưu bền
```

### 1. Tầng dữ liệu: không phải một bảng lớn, mà là "bảng chủ đề + bảng suy luận + bảng tech stack"

Tầng dữ liệu của nó chia rõ ba loại:

#### 1.1 Bảng tri thức chủ đề

Ví dụ:

- `styles.csv`
- `colors.csv`
- `charts.csv`
- `landing.csv`
- `products.csv`
- `ux-guidelines.csv`
- `typography.csv`
- `icons.csv`
- `react-performance.csv`
- `app-interface.csv`
- `google-fonts.csv`

Các bảng này không theo đuổi việc gộp thành một bảng siêu lớn, mà tách theo "miền tri thức".  
Bằng chứng tương ứng xem:

- `scripts/core.py:17`
- `scripts/core.py:18`
- `scripts/core.py:68`

Đặc điểm then chốt:

- Mỗi domain có `file` riêng
- Mỗi domain có `search_cols` riêng
- Mỗi domain có `output_cols` riêng

Tức là nó không "tra cả bảng", mà định nghĩa **trường tìm kiếm** và **trường hiển thị** cho từng loại tri thức.

#### 1.2 Bảng suy luận

Nó có thêm một bảng `ui-reasoning.csv`, không gánh trách nhiệm mục tri thức gốc, mà gánh:

- Ánh xạ từ nhóm sang mô thức
- Thứ tự ưu tiên phong cách
- Các effect then chốt
- Phản mô thức
- decision rules

Bằng chứng xem:

- `scripts/design_system.py:24`
- `scripts/design_system.py:43`
- `scripts/design_system.py:88`

Điều này rất then chốt:  
nó tách "kết quả tìm kiếm" khỏi "phán quyết cuối cùng".

#### 1.3 Bảng tech stack

Nó còn duy trì riêng:

- `data/stacks/react.csv`
- `data/stacks/nextjs.csv`
- `data/stacks/vue.csv`
- `data/stacks/react-native.csv`
- `data/stacks/threejs.csv`
  và các bảng khác, tổng 16 bảng

Đây không phải tri thức sản phẩm, mà là **best practices ở tầng hiện thực**.

Bằng chứng xem:

- `scripts/core.py:75`
- `scripts/core.py:95`
- `data/stacks/react.csv`

Điều này cho thấy dữ liệu của nó không phân tầng theo loại tệp, mà theo trách nhiệm:

- "Tri thức thiết kế" như sản phẩm/phong cách/màu/phông chữ
- "Tri thức phán quyết" reasoning
- "Tri thức hiện thực" stack

## Kiến trúc lúc chạy

### 2. Nhân tìm kiếm dùng chung: một BM25 primitive phục vụ mọi domain

Lõi của `core.py` không phức tạp, nhưng kiến trúc rất sạch:

1. `CSV_CONFIG` đăng ký domain
2. `_load_csv()` đọc bảng thống nhất
3. `_search_csv()` thống nhất đi qua BM25
4. `search()` truy vấn domain
5. `search_stack()` truy vấn stack

Bằng chứng xem:

- `scripts/core.py:17`
- `scripts/core.py:166`
- `scripts/core.py:221`
- `scripts/core.py:243`

Điều đáng học nhất ở đây không phải bản thân BM25, mà là:

- Mọi domain dùng chung một primitive tìm kiếm
- Điểm biến đổi đều hạ xuống bảng cấu hình
- Tầng script chỉ quan tâm "đọc bảng nào, tra cột nào, nhả cột nào"

Nhờ vậy bảng dữ liệu của nó tăng mãi được, không phải viết lại một bộ logic mỗi khi thêm bảng.

Trích đoạn then chốt:

```python
CSV_CONFIG = {
    "style": {
        "file": "styles.csv",
        "search_cols": [...],
        "output_cols": [...]
    },
    "color": {
        "file": "colors.csv",
        "search_cols": [...],
        "output_cols": [...]
    },
}
```

Ở đây cũng nên tiện hiệu chỉnh khoảng cách thật giữa hiện thực hiện tại của ta và nó.  
`webnovel-writer/scripts/reference_search.py` hiện vẫn **viết cứng trường ở mức toàn cục**, chưa đăng ký theo từng domain:

```python
_SEARCH_FIELD_WEIGHTS = {
    "Ý định và từ đồng nghĩa": 4,
    "Từ khóa": 3,
    "Tóm tắt cốt lõi": 2,
    "Triển khai chi tiết": 1,
}

_CONTENT_COLUMNS = [
    "Tên kỹ thuật", "Tên tình tiết", "Loại nhân vật", ...
]
```

Nghĩa là quan hệ tương ứng chính xác hơn lúc này không phải  
`core.py -> reference_search.py`, mà là:

- `core.py -> reference_search.py + tầng đăng ký CSV_CONFIG chưa tồn tại`

### 3. Tự nhận diện miền: phán trước "tra loại tri thức nào"

`detect_domain()` dùng bảng từ khóa để đoán domain trước, rồi quyết mặc định tra gì.

Bằng chứng xem:

- `scripts/core.py:198`
- `scripts/core.py:202`
- `scripts/core.py:216`

Bước này tuy đơn giản nhưng rất gợi mở:

- skill không đòi bên gọi lúc nào cũng chỉ định bảng
- Hệ thống quy câu hỏi tự nhiên về miền tri thức trước
- Rồi mới vào tìm kiếm thống nhất

Với chúng ta, điều này tương ứng:

- Định tuyến đầu vào thể loại
- Ánh xạ ý định nhiệm vụ sang bảng tri thức
- Chọn bảng cho từng step trước khi viết

### 4. Bộ tổng hợp tầng trên: không phải "tra xong là trả", mà "tra xong rồi suy luận rồi lắp ráp"

`design_system.py` mới thật sự là trung tâm của skill này.

Thứ tự logic của nó:

1. Tra `product` trước
2. Từ kết quả `product` lấy category
3. Dùng `ui-reasoning.csv` tìm reasoning rule tương ứng
4. Mang theo `style_priority` để tìm kiếm nhiều domain
5. Chọn mục tốt nhất trong style / color / typography / landing
6. Lắp thành từ điển `design_system` thống nhất

Bằng chứng xem:

- `scripts/design_system.py:51`
- `scripts/design_system.py:64`
- `scripts/design_system.py:88`
- `scripts/design_system.py:163`
- `scripts/design_system.py:197`

Nó cao hơn `reference_search` đơn thuần một tầng, vì không còn là "trả về các mục trúng tìm kiếm", mà là:

- Có định tuyến
- Có phán quyết
- Có thứ tự ưu tiên
- Có đối tượng đầu ra thống nhất cuối cùng

Thật ra điều này đã rất gần với một bộ sinh contract gọn nhẹ.

## Kiến trúc lưu bền

### 5. Master + Overrides: đưa kết quả lúc chạy thành nguồn sự thật phân tầng

Một thiết kế then chốt khác của nó là:  
hệ thiết kế sinh ra lúc chạy có thể lưu bền thành:

- `design-system/<project>/MASTER.md`
- `design-system/<project>/pages/<page>.md`

Bằng chứng xem:

- `scripts/search.py:13`
- `scripts/design_system.py:561`
- `scripts/design_system.py:589`
- `scripts/design_system.py:612`
- `scripts/design_system.py:886`

Ý nghĩa của mô thức này rất lớn:

- `MASTER.md` gánh nguồn sự thật toàn cục
- `pages/*.md` chỉ ghi phần lệch cục bộ
- Quan hệ ghi đè là tường minh, không phải ghép nối ngầm

Điều này thật ra đồng cấu với Story System hiện nay của chúng ta:

- `MASTER_SETTING` ≈ `MASTER.md`
- `VOLUME / CHAPTER / REVIEW contract` ≈ `page override`

Tức là tư tưởng cốt lõi của `ui-ux-pro-max` không riêng của UI, mà là:

- Thống nhất nguồn sự thật chính trước
- Rồi mới cho phép ghi đè cục bộ
- Ghi đè phải được diễn đạt tường minh

## Phân phối và thích ứng nền tảng

### 6. Siêu dữ liệu nền tảng tách khỏi nội dung skill

`templates/platforms/*.json` cho thấy nó không chỉ chuẩn bị cho một nền tảng agent.

Ví dụ:

- `templates/platforms/claude.json`
- `templates/platforms/codex.json`
- `templates/platforms/gemini.json`

Các JSON này phụ trách định nghĩa:

- Thư mục gốc cài đặt
- skillPath
- frontmatter
- title / description
- Có kèm quickReference không

Bằng chứng xem:

- `templates/platforms/claude.json`
- `templates/platforms/codex.json`
- `templates/platforms/gemini.json`

Nghĩa là nó tách hẳn ba loại:

1. **Nội dung tri thức**
2. **Logic lúc chạy**
3. **Lớp vỏ thích ứng nền tảng**

Đây là ranh giới rất đáng chép.

## Chiến lược duy trì dữ liệu

### 7. Nó cho phép script kỹ thuật duy trì tính nhất quán, nhưng không lấy script làm logic chính lúc chạy

Tác dụng của `data/_sync_all.py` rất rõ:

- Đồng bộ `products.csv`, `colors.csv`, `ui-reasoning.csv`
- Xử lý rename / remove / add
- Phái sinh một số dòng phối màu và reasoning mặc định

Bằng chứng xem:

- `data/_sync_all.py:1`
- `data/_sync_all.py:63`
- `data/_sync_all.py:136`

Script này cho thấy nó có "dây chuyền duy trì dữ liệu ngoại tuyến", chứ không patch dữ liệu tạm lúc chạy.

Nhưng phần này chúng ta phải học một cách thận trọng:

- **Học được tư tưởng "kiểm tra/đồng bộ ngoại tuyến" của nó**
- **Không chép nguyên cách "chương trình sinh nội dung" của nó**

Vì ràng buộc cứng của chúng ta là:

- Chuyển tri thức `md -> csv` phải làm thủ công
- Cấm tự trích xuất, tự dịch, tự tách câu đưa vào kho

Nên với chúng ta, cần giữ:

- Script kiểm tra schema
- Kiểm tra mã số duy nhất
- Kiểm tra độ bao phủ biệt danh
- Kiểm tra nhất quán giữa bảng định tuyến và bảng quy tắc

Nhưng không được viết:

- Tự sinh hàng loạt mục tri thức truyện từ md

## Tư tưởng đáng chuyển giao nhất với chúng ta

### 8. Thứ nên học không phải dữ liệu UI, mà là ánh xạ nó vào mạch chính sáu tầng của ta

Để tránh đánh nhau với thuật ngữ sáu tầng trong `story-system-evolution-spec.md`, phần sau thống nhất mô tả việc chuyển giao theo sáu tầng ở `evolution-spec 6.1`:

```text
Knowledge Layer
    -> Reasoning Layer
        -> Contract Layer
            -> Runtime Assembly Layer
                -> Chapter Commit Layer
                    -> Projection Layer
```

`ui-ux-pro-max` chủ yếu phủ bốn tầng đầu, cộng một bộ nguồn sự thật bền vững `MASTER.md + page override`;  
còn hệ thống truyện của chúng ta phải bổ sung thêm `Chapter Commit` và `Projection`, vì tri thức tiến hóa lúc chạy theo chương.

Ánh xạ vào dự án của ta, đối chiếu chính xác hơn phải là:

| Sáu tầng của `evolution-spec` | Vật tham chiếu trong `ui-ux-pro-max` | Hiện trạng / mục tiêu của `webnovel-writer` | Mức hoàn thành hiện tại |
|------|------|------|------|
| `Knowledge Layer` | `products.csv`, `styles/colors/...`, stack tables | Bảng cơ bản, bảng động, bảng nền định tuyến của `references/csv` | Đã có khung cơ bản: 7 bảng quy tắc, bảng định tuyến, README schema đã có mặt |
| `Reasoning Layer` | `CSV_CONFIG + detect_domain()` của `core.py`, và reasoning rule của `design_system.py` | `Suy-luận-thể-loại-và-tông-truyện.csv`, `StorySystemEngine._route()`, `CSV_CONFIG` và reasoning config tường minh về sau | Bán thành phẩm: đã có route và phán quyết trong engine, nhưng chưa tách thành tầng cấu hình tường minh |
| `Contract Layer` | Đối tượng `design_system` thống nhất và `MASTER.md/pages/*.md` | `MASTER_SETTING / VOLUME_BRIEF / CHAPTER_BRIEF / REVIEW_CONTRACT / anti_patterns` | Đã nối khung chính: `engine.build()` tạo được `MASTER/CHAPTER/ANTI`, `RuntimeContractBuilder` tạo được `VOLUME/REVIEW` |
| `Runtime Assembly Layer` | Logic lắp ráp "page override trước, rồi MASTER" khi sinh trang | `context_manager(contract-first)` và lắp ráp ngữ cảnh lúc chạy | Bán thành phẩm: `context_manager` đã đọc runtime contracts, nhưng tổng thể vẫn là bộ lắp ráp lúc chạy, chưa hội tụ hẳn về contract-first SSOT |
| `Chapter Commit Layer` | Không có đối ứng đầy đủ; UI/UX skill không có mạch chính nộp sự kiện | `CHAPTER_COMMIT` + `override ledger` | Đã nối dây chờ quản trị: `ChapterCommitService` đã sinh được commit, ghi event log, kích hoạt amend proposal và projection writers, nhưng quản trị rejected/backlog chưa khép kín hẳn |
| `Projection Layer` | Không có đối ứng đầy đủ; không có chuỗi projection trạng thái | `state / index / summaries / memory / dashboard` | Đã nối dây chờ hạ cấp: đã có bốn loại projection writer, nhưng các đường ghi rải rác và ghi đôi cũ của state/index/memory chưa lui hẳn về tầng projection |

Nếu chỉ xét primitive tìm kiếm và bộ tổng hợp, quan hệ đối ứng phải viết chặt hơn:

- `core.py` ≈ `reference_search.py + tầng đăng ký CSV_CONFIG chưa tồn tại`
- `design_system.py` ≈ `StorySystemEngine + story_system.py + RuntimeContractBuilder`

### 8.1 Thứ ta thật sự thiếu không phải "bộ tổng hợp", mà là "tầng phán quyết tường minh rà soát được"

Hiện chúng ta đã có:

- `Suy-luận-thể-loại-và-tông-truyện.csv`
- 7 bảng quy tắc
- `reference_search.py`
- `story_system_engine.py`

Và hệ thống hiện tại không còn là "chỉ có tìm kiếm, không có tổng hợp".  
`story_system.py` đã xâu chuỗi mạch chính `build -> persist story seed -> build runtime contracts -> persist runtime contracts`:

```python
contract = engine.build(...)
persist_story_seed(...)
volume_brief, review_contract = RuntimeContractBuilder(project_root).build_for_chapter(...)
persist_runtime_contracts(project_root, args.chapter, volume_brief, review_contract)
```

`StorySystemEngine.build()` cũng đã trực tiếp tạo `MASTER_SETTING` / `CHAPTER_BRIEF` / `anti_patterns`:

```python
return {
    "master_setting": {
        "meta": {"contract_type": "MASTER_SETTING"},
        ...
    },
    "chapter_brief": {
        "meta": {"contract_type": "CHAPTER_BRIEF"},
        ...
    },
    "anti_patterns": anti_patterns,
}
```

Nghĩa là `StorySystemEngine + RuntimeContractBuilder` hiện nay thực tế đã cùng gánh
phần lớn trách nhiệm trong mạch chính route / aggregate / persist.

Nên hiện trạng không phải "còn thiếu một bộ tổng hợp như `design_system.py`", mà là:

- Đã có bộ tổng hợp
- Nhưng logic phán quyết khi tổng hợp vẫn rải rác trong mã engine, CSV, `context_manager.py` và văn bản skill
- Chưa được chắt thành một tầng quy tắc tường minh, có cấu trúc, rà soát được, kiểm thử được như `ui-reasoning.csv`

Hiện nhiều phán quyết vẫn rải rác ở:

- `story_system_engine.py`
- `context_manager.py`
- Văn bản skill
- Prompt theo kinh nghiệm

Về sau đề nghị gom loại quy tắc này tường minh vào tầng cấu hình Python, hoặc thành một bảng reasoning riêng.

Không nhất thiết phải là CSV, nhưng phải **có cấu trúc, rà soát được, kiểm thử được**.

### 8.2 Chúng ta cũng nên tiếp tục củng cố tư duy "Master + Override"

Điểm này thật ra đã làm được một phần, nhưng ở tầng spec cần viết cứng hơn:

- `MASTER_SETTING` là nguồn sự thật toàn cục
- `VOLUME_BRIEF` là phần lệch cấp quyển
- `CHAPTER_BRIEF` / `REVIEW_CONTRACT` là phần lệch cấp chương
- `CHAPTER_COMMIT` đã accepted là nguồn sự thật dữ kiện sau khi viết

Đây là cùng loại tư tưởng với `MASTER.md + page override` của `ui-ux-pro-max`.

Nhưng phải bổ sung một hiệu chỉnh then chốt:  
`ui-ux-pro-max` thực tế là **ghi đè hai tầng**:

- `MASTER.md`
- `pages/*.md`

còn chúng ta đã là **ghi đè hợp đồng bốn tầng + tầng dữ kiện sau khi viết**:

- `MASTER_SETTING`
- `VOLUME_BRIEF`
- `CHAPTER_BRIEF`
- `REVIEW_CONTRACT`
- accepted `CHAPTER_COMMIT`

Nghĩa là cùng một field có thể bị ghi đè ở nhiều tầng, độ phức tạp cao hơn hẳn  
quy tắc hai tầng kiểu `page override trumps master`.  
Nên không thể bê nguyên logic phán định ghi đè của nó, mà phải thiết kế cùng `override ledger` của `evolution-spec 8.5`.

### 8.3 Ta học "cấu hình kiểu đăng ký" của nó, không học khối lượng dữ liệu của nó

Điều thật sự quan trọng với chúng ta là lập một sổ đăng ký thống nhất, nêu rõ:

- Trách nhiệm của từng bảng
- Cột tìm kiếm
- Cột đầu ra
- Cột độc điểm
- Thuộc bảng cơ bản / bảng động / bảng định tuyến
- Có được vào mạch chính contract không

Tức là làm ra `CSV_CONFIG` của riêng mình.

Nhưng điểm xuất phát của bước này phải là: thừa nhận `reference_search.py` hiện chỉ là một **BM25 primitive dùng chung**, chưa phải tầng cấu hình kiểu đăng ký.  
Cột tìm kiếm và cột hiển thị hiện nay của nó đều viết cứng toàn cục, không phân biệt domain:

```python
_SEARCH_FIELD_WEIGHTS = {
    "Ý định và từ đồng nghĩa": 4,
    "Từ khóa": 3,
    "Tóm tắt cốt lõi": 2,
    "Triển khai chi tiết": 1,
}
_CONTENT_COLUMNS = [...]
```

Vì vậy bước tiếp theo không phải viết lại thuật toán tìm kiếm, mà là bổ sung phía trên nó một tầng đăng ký siêu dữ liệu theo từng bảng / từng domain.

### 8.4 Ta học việc "cách ly tầng thích ứng tiêu dùng" của nó

Về sau hệ thống CSV / contract của ta không nên phơi thẳng cấu trúc bảng cho mọi bên tiêu dùng.

Hướng đúng là:

- `story-system` phụ trách tạo contract thống nhất
- `context-agent` / `webnovel-write` / `webnovel-query` / `dashboard` chỉ tiêu dùng contract
- Khác biệt nền tảng/skill chỉ dừng ở tầng cửa vào tiêu dùng

### 8.5 Chi phí cửa sổ ngữ cảnh là khác biệt bị đánh giá thấp

Kết quả tìm kiếm CSV của `ui-ux-pro-max` đi thẳng vào prompt, cửa sổ ngữ cảnh của một lượt tương tác đủ để tiêu hóa. Nhưng phiếu nhiệm vụ viết của ta phải đan vào tóm tắt phần trước, trí nhớ dài hạn, manh mối RAG, trạng thái hiện tại, tín hiệu đọc tiếp và nhiều nguồn khác, riêng giai đoạn research của context-agent đã tốn lượng lớn ngữ cảnh.

Nghĩa là tầng reasoning không thể bê nguyên mô thức "tra hết rồi suy luận" của nó, mà phải cân nhắc:

- Nguồn dữ liệu nào tra theo nhu cầu ở giai đoạn research (thay vì đổ toàn bộ vào)
- Mật độ thông tin của phiếu nhiệm vụ cuối phải có chọn lọc, không phải "tra được gì nhét hết"
- Bản thân quy tắc reasoning cũng phải nhẹ, không được chiếm thêm mảng ngữ cảnh lớn

Khác biệt này ảnh hưởng trực tiếp quyết định thiết kế "tầng reasoning nên nặng tới đâu": tầng reasoning của ta nên là cấu hình nhẹ + định tuyến theo nhu cầu, thay vì xâu kết quả tìm kiếm của năm sáu domain trong một lần gọi như `design_system.py`.

## Những chỗ không chép nguyên được

### 9.1 Không chép việc tự sinh dữ liệu

`_sync_all.py` của `ui-ux-pro-max` có phần nghiêng về "chương trình sinh dữ liệu phái sinh".  
Với dữ liệu phối màu UI thì chấp nhận được, nhưng không hợp với kho tri thức truyện.

Ranh giới cứng của ta vẫn phải giữ:

- Nội dung mục tri thức phải do người chỉnh lý
- Script chỉ được kiểm tra, điền chỗ trống, căn chỉnh, bỏ trùng, kiểm tra mã số
- Không được tự chuyển nội dung từ md

### 9.2 Không coi việc tự nhận diện domain là chân lý duy nhất

`detect_domain()` của nó chủ yếu dựa vào phỏng đoán theo từ khóa.  
Ở tình huống UI thì dùng được, nhưng hệ thống truyện không thể chỉ dựa vào đó.

Thứ tự hợp với ta hơn là:

1. Thể loại người dùng nêu rõ / contract `.story-system`
2. `Suy-luận-thể-loại-và-tông-truyện.csv`
3. alias / fallback
4. Cuối cùng mới là phỏng đoán heuristic

Lưu ý: ở đây nói về **thứ tự phán định định tuyến thể loại**, khác với **thứ tự ưu tiên lắp ráp ngữ cảnh lúc chạy** của `evolution-spec 7.2`.  
Cái sau là khi hợp đồng đã có, lắp đầu vào theo `chapter -> volume -> master -> Suy-luận-thể-loại-và-tông-truyện.csv -> genre-profiles.md -> templates/genres/*.md`.

### 9.3 Không để mẫu nền tảng quay ngược chi phối cấu trúc tri thức

Tầng thích ứng nền tảng phải là lớp vỏ, không được quyết ngược cấu trúc CSV.

## Gợi mở trực tiếp cho spec bước sau của ta

Nếu đưa lần khảo sát này thành một spec thực thi được, điều đáng viết nhất không phải "thêm vài trăm mục CSV nữa", mà là các yêu cầu cấu trúc sau:

### 10.1 Lập `CSV_CONFIG` của ta

`CSV_CONFIG` ở đây không thay thế `references/csv/README.md`, hai bên phải phân công rõ:

- `CSV_CONFIG`: từ điển đăng ký ở tầng mã Python, cho runtime tiêu dùng trực tiếp khi tìm kiếm, định tuyến, chèn contract
- `README.md`: giải thích schema / quy chuẩn nhập liệu / ranh giới bảng cho người đọc
- Script kiểm tra: bảo đảm định nghĩa cột, vai trò bảng, quy ước tiền tố của `CSV_CONFIG` và `README.md` khớp nhau

`README.md` hiện tại đã gánh trách nhiệm tài liệu schema, ví dụ:

```md
| `Từ khóa` | Có | Từ kích hoạt trọng số cao, trường nhiều giá trị, thống nhất dùng `|` |
| `Tóm tắt cốt lõi` | Có | Tóm tắt ngắn gọn dùng cho gọi lại trọng số cao và hiển thị kết quả |

### Quy-tắc-đặt-tên.csv
| `Đối tượng đặt tên` | Nhân vật, tên truyện, địa điểm, thế lực, công pháp, đạo cụ, v.v. |
```

Vì vậy hướng triển khai hợp lý hơn không phải "chọn một trong README hay `CSV_CONFIG`", mà là:

- README nói tiếng người
- `CSV_CONFIG` nói tiếng máy
- **Ràng buộc cứng**: phải có script kiểm tra trong CI bảo đảm hai bên khớp. Hai bộ định nghĩa schema mà không có kiểm tra tự động thì sẽ nhanh chóng trôi lệch — đây không phải đề nghị, mà là việc bắt buộc làm

Ít nhất phải nêu rõ:

- Tên bảng / tên tệp
- Vai trò
- Trường tìm kiếm
- Trường đầu ra
- Trường độc điểm
- Thuộc bảng cơ bản / bảng động / bảng định tuyến
- Vị trí chèn contract
- Có được vào mạch chính không
- Mục schema tương ứng trong README

### 10.2 Làm rõ dây chuyền "route -> reasoning -> rule tables -> contract"

Bước này là kết luận chuyển giao then chốt nhất của lần khảo sát.

### 10.3 Bổ sung vòng khép kín "nghiên cứu-nhập liệu-kiểm tra-nghiệm thu" cho tuyến chính CSV

Tức là:

- Người chọn đề
- Người chắt lọc
- Nhập CSV
- Kiểm tra schema / alias / route
- Kiểm chứng mẫu contract

### 10.4 Hạ skills / agents / dashboard thành tầng tiêu dùng

Tiêu dùng contract thống nhất, thay vì mỗi bên tự ráp lại tri thức.

## Phán đoán cuối cùng

Thành công của `ui-ux-pro-max` về bản chất nói lên một điều:

> Cốt lõi của một skill mạnh không phải viết sổ hướng dẫn dài hơn, mà là phân tầng rõ ràng tri thức, tìm kiếm, suy luận, lưu bền và ranh giới tiêu dùng.

Với `webnovel-writer`, điều đáng học nhất cuối cùng không phải:

- Tiếp tục viết văn bản skill dài hơn
- Tiếp tục chất thêm md rời rạc
- Tiếp tục để mỗi cửa vào tự quyết tra reference nào

Mà là:

- Dùng `references/csv` gánh `Knowledge Layer` (xem `evolution-spec 6.1`, `12.3`)
- Dùng `story_system + cấu hình reasoning tường minh` gánh `Reasoning / Contract Layer` (xem `evolution-spec 6.1`, `7`)
- Dùng `.story-system` gánh nguồn sự thật chính và tầng ghi đè (xem `evolution-spec 7`, `8.5`)
- Dùng `CHAPTER_COMMIT + override ledger + canonical event log` gánh mạch chính tiến hóa lúc chạy (xem `evolution-spec 9`, `10`)
- Để skills / agents / dashboard chỉ tiêu dùng đầu ra thống nhất và góc nhìn projection (xem `evolution-spec 9.4`, `12`)

Đây mới là tư tưởng và kiến trúc thật sự đáng chuyển sang của nó.
