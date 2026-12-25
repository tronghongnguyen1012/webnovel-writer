# Spec cải tạo kiến trúc Story System Pro Max của Webnovel Writer

> Ngày: 2026-04-12
> Trạng thái: bản thảo v1
> Mục tiêu: không phá `reference_search.py` hiện có và hợp đồng tìm kiếm CSV, thêm cho Webnovel Writer năng lực "suy luận thể loại + tổng hợp nhiều bảng + ghi đè Master/Chapter lưu bền".

---

## 1. Định vị tài liệu

### 1.1 Quan hệ với các spec đã có

Spec này bổ sung cho các tài liệu sau, không thay thế chúng:

- `2026-04-02-harness-v6-design.md`
- `2026-04-09-skills-restructure-and-reference-gaps.md`

Trong đó:

- `2026-04-02-harness-v6-design.md` lo quy trình chính và kiến trúc harness.
- `2026-04-09-skills-restructure-and-reference-gaps.md` lo ranh giới trách nhiệm của `skills / references / scripts` và nguyên tắc thiết kế reference.
- **Spec này** lo bổ sung một tầng hệ thống mới trên kho tri thức CSV hiện có: `Story System`.

### 1.2 Vấn đề spec này giải quyết

Hệ thống hiện đã tìm kiếm rời rạc được, nhưng vẫn có ba vấn đề cấu trúc:

1. Kết quả tìm kiếm là "mục rời", không phải "thiết lập hệ thống".
2. LLM đọc xong kết quả một lần tìm thì dễ quên ràng buộc toàn cục và độc điểm.
3. Các chương khác nhau thiếu cách chở lưu bền ổn định cho việc "cục bộ ghi đè toàn cục".

Vì vậy cần đưa vào một năng lực tầng trên mới:

- Định tuyến toàn cục ở tầng thể loại/dòng truyện trước
- Rồi tổng hợp nhiều bảng
- Cuối cùng lưu bền thành `MASTER + Chapter Overrides`

---

## 2. Mục tiêu và phi mục tiêu

### 2.1 Mục tiêu

Lượt cải tạo này chỉ có năm mục tiêu:

1. Thêm một bảng định tuyến "suy luận thể loại và tông truyện", chuyển đầu vào thể loại mơ hồ thành hướng viết có cấu trúc.
2. Thêm `story_system.py` làm bộ tổng hợp phía trên việc tìm kiếm CSV hiện có.
3. Định nghĩa hợp đồng dữ liệu ổn định của `StorySystemDict`.
4. Lập quy chuẩn lưu bền `.story-system/`, và nêu rõ quy tắc ghi đè `Master + Overrides`.
5. Chừa sẵn điểm móc ổn định cho việc tích hợp skills / prompt về sau.

### 2.2 Phi mục tiêu

Lượt này **không làm** các việc sau:

1. Không thay thế hay viết lại trách nhiệm của `reference_search.py` hiện có.
2. Không chuyển toàn bộ md reference vào CSV.
3. Không ép đổi trường độc điểm của mọi bảng CSV hiện có thành cùng một tên cột.
4. Không giả định trong spec này rằng một tệp `SKILL.md` cụ thể nào đó chắc chắn có trong repo hiện tại.
5. Không đòi ma trận test nặng, cũng không đòi viết test cho từng điểm tri thức.

---

## 3. Nguyên tắc thiết kế

### 3.1 Giữ primitive tìm kiếm tầng dưới

[`reference_search.py`](D:/wk/novel%20skill/webnovel-writer/webnovel-writer/scripts/reference_search.py) hiện đã gánh ổn định các trách nhiệm sau:

- Đọc CSV
- Lọc theo `skill / table / query / genre`
- Chấm điểm BM25-lite
- Trả về JSON envelope ổn định

Script này đã có test hồi quy bảo vệ, xem:

- [`test_reference_search.py`](D:/wk/novel%20skill/webnovel-writer/webnovel-writer/scripts/tests/test_reference_search.py)

Vì vậy lượt này không nên cải tạo nó thành bộ tổng hợp cấp hệ thống. Phân tầng đúng phải là:

- `reference_search.py`: primitive tìm kiếm một lần ở tầng dưới
- `story_system.py`: orchestration cấp hệ thống và cửa lưu bền

### 3.2 Không ép đại tu cấu trúc bảng hiện có

Hợp đồng CSV hiện có đã nêu rõ trong [`README.md`](D:/wk/novel%20skill/webnovel-writer/webnovel-writer/references/csv/README.md), lượng nội dung hiện tại cũng đã khá lớn.

Lượt này phải kiên trì:

- **Thêm mới tốt hơn viết lại**
- **Ánh xạ tốt hơn đổi tên cột hàng loạt**
- **Chỉ thêm cấu trúc mới cho năng lực thật sự thiếu**

### 3.3 Master và Chapter bắt buộc máy đọc được

Nếu `.story-system/` chỉ lưu "markdown cho người xem", agent về sau vẫn phải phân tích lại văn bản bán cấu trúc, dễ mong manh.

Vì vậy lưu bền ở lượt này bắt buộc dùng **sản phẩm đôi**:

- Markdown: cho người đọc
- JSON: cho script và agent đọc

### 3.4 Quy tắc ghi đè bắt buộc tường minh, không cho ghi đè mơ hồ

Không được chỉ viết "chapter ghi đè master".

Bắt buộc chia trường thành ba loại:

1. `locked`: cấm ghi đè cục bộ
2. `append_only`: cục bộ chỉ được bổ sung
3. `override_allowed`: cục bộ được phép ghi đè

Nếu không, thiết lập cục bộ sẽ dễ dàng cuốn trôi thiết lập toàn cục và lằn ranh đỏ toàn cục.

### 3.5 Anti-Patterns chỉ làm tổng hợp chuẩn hóa, không ép trùng tên

Trường "độc điểm/lỗi thường gặp" của các bảng hiện có không thống nhất, ví dụ:

- `Cách-viết-cảnh.csv`: `Cách viết sai mẫu`
- `Kỹ-thuật-viết.csv`: `Lỗi thường gặp`
- `Điểm-sảng-và-nhịp-truyện.csv`: `Lỗi sập nhịp thường gặp`
- `Nhân-vật-và-quan-hệ.csv`: `Cách viết cần tránh`

Bản thân việc này không sao.

Cách làm đúng ở lượt này là:

- Lập ánh xạ anti-pattern source field trong `story_system.py`
- Ở giai đoạn kết xuất chuẩn hóa thống nhất thành `Anti-Patterns`
- Chỉ thêm trường chuyên dùng cho bảng thật sự thiếu chỗ chở độc điểm

---

## 4. Đường cơ sở hiện tại

### 4.1 Các bảng CSV hiện dùng được

Trong `references/csv` hiện đã có:

- `Quy-tắc-đặt-tên.csv`
- `Cách-viết-cảnh.csv`
- `Kỹ-thuật-viết.csv`
- `Môtíp-tình-tiết.csv`
- `Nhân-vật-và-quan-hệ.csv`
- `Điểm-sảng-và-nhịp-truyện.csv`
- `Bàn-tay-vàng-và-thiết-lập.csv`

### 4.2 Hợp đồng chung của CSV hiện tại

Các cột chung hiện có đã ổn định:

- `Mã số`
- `Skill áp dụng`
- `Phân loại`
- `Tầng`
- `Từ khóa`
- `Ý định và từ đồng nghĩa`
- `Thể loại áp dụng`
- `Chỉ dẫn cho LLM`
- `Tóm tắt cốt lõi`
- `Triển khai chi tiết`

Vì vậy bảng mới phải tiếp tục tuân theo hợp đồng này, không phát minh lại một hệ cột khác.

### 4.3 Năng lực hiện còn thiếu

Thứ hệ thống hiện thiếu không phải "lượng tri thức", mà là các năng lực sau:

1. Năng lực định tuyến toàn cục cho đầu vào thể loại mơ hồ
2. Năng lực tổng hợp phân tầng giữa nhiều bảng
3. Năng lực ghi kết quả tổng hợp ổn định thành tài liệu ghi đè cấp chương

---

## 5. Cấu trúc dữ liệu mới: Suy-luận-thể-loại-và-tông-truyện.csv

### 5.1 Vị trí tệp

Tệp mới:

- `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`

Tiền tố đề nghị:

- `GR-`

### 5.2 Trách nhiệm của tệp

Đây không phải bảng mục tri thức thông thường, mà là **bảng định tuyến**.

Trách nhiệm của nó không phải cung cấp một môtíp/một kỹ pháp nào đó, mà trả lời:

- Tông lớn của thể loại này là gì
- Nhịp của thể loại này nên khởi thế nào
- Thể loại này ưu tiên tra bảng cơ bản nào
- Thể loại này ưu tiên tra bảng động nào
- Thể loại này tuyệt đối không được chạm độc điểm nào

### 5.3 Thiết kế cột

Ngoài cột chung, thêm các cột riêng sau:

| Tên cột | Bắt buộc | Giải thích |
|------|------|------|
| `Thể loại/Dòng truyện` | Có | Nhãn chính, như "dòng ở rể", "dòng hacker cyberpunk", "vườn thú quy tắc" |
| `Tên gọi khác` | Có | Từ đồng nghĩa, tiếng lóng nền tảng, tên thường gọi, dùng `|` |
| `Tông truyện cốt lõi` | Có | Cảm xúc và khí chất toàn cục |
| `Chiến lược nhịp` | Có | Nhịp mở đầu, nhịp trả thưởng, nhịp chương |
| `Mẫu xung đột chính` | Không | Khung xung đột mặc định |
| `Điểm sảng bắt buộc` | Không | Phần giao cho độc giả bắt buộc, tần suất cao của thể loại |
| `Điều cấm/Độc điểm` | Có | Lằn ranh đỏ toàn cục cấp thể loại |
| `Bảng tra cơ bản` | Có | Như `Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập` |
| `Bảng tra động` | Có | Như `Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh` |
| `Trọng số bảng cơ bản` | Không | Gợi ý thứ tự cho bảng cơ bản |
| `Trọng số bảng động` | Không | Gợi ý thứ tự cho bảng động |
| `Từ khóa mặc định` | Không | Từ tìm kiếm mở rộng mặc định khi đầu vào người dùng quá mơ hồ |

### 5.4 Giải thích thiết kế

Bảng này phải phục vụ được cùng lúc ba loại đầu vào:

1. Đầu vào thể loại rõ ràng
   Ví dụ: `dòng ở rể`

2. Đầu vào thể loại tổ hợp
   Ví dụ: `dòng hacker cyberpunk`

3. Đầu vào phong cách mơ hồ
   Ví dụ: `kìm nén một chút, sau bùng nổ`

Vì vậy `Tên gọi khác` và `Từ khóa mặc định` là trường cần thiết, không phải có cũng được không có cũng được.

---

## 6. Quy tắc chuẩn hóa Anti-Patterns

### 6.1 Ánh xạ chuẩn hóa của các bảng hiện có

Lượt này không ép đổi tên toàn bộ bảng, dùng tầng ánh xạ:

```python
ANTI_PATTERN_SOURCE_FIELDS = {
    "Cách-viết-cảnh": ["Cách viết sai mẫu"],
    "Kỹ-thuật-viết": ["Lỗi thường gặp"],
    "Điểm-sảng-và-nhịp-truyện": ["Lỗi sập nhịp thường gặp"],
    "Nhân-vật-và-quan-hệ": ["Cách viết cần tránh"],
    "Môtíp-tình-tiết": ["Cách viết cần tránh"],
    "Suy-luận-thể-loại-và-tông-truyện": ["Điều cấm/Độc điểm"],
}
```

### 6.2 Xử lý Môtíp-tình-tiết.csv

`Môtíp-tình-tiết.csv` hiện chỉ có:

- `Tên tình tiết`
- `Dọn đường`
- `Điểm sảng cốt lõi`
- `Thiết kế bước ngoặt`
- `Biến thể phá sáo lộ`

Trong đó `Biến thể phá sáo lộ` không phải trường anti-pattern, không được lấy thẳng làm "độc điểm".

Vì vậy lượt này đề nghị:

- **Thêm** cột `Cách viết cần tránh` cho `Môtíp-tình-tiết.csv`
- Mục mới nhập bổ sung dần cho đủ
- Mục cũ cho phép tạm để trống

### 6.3 Quy tắc tổng hợp cuối cùng

`Anti-Patterns` khi hệ thống kết xuất là hợp của các nội dung sau:

1. Độc điểm toàn cục của `Suy-luận-thể-loại-và-tông-truyện.csv`
2. Độc điểm cấp mục trúng khi tìm kiếm động
3. Độc điểm bổ sung cục bộ của Chapter

Lưu ý:

- Chapter được **thêm** độc điểm cục bộ
- Chapter không được xóa độc điểm toàn cục của Master

---

## 7. Script mới: story_system.py

### 7.1 Vị trí tệp

Thêm mới:

- `webnovel-writer/scripts/story_system.py`

### 7.2 Định vị vai trò

`story_system.py` là tầng tổng hợp hệ thống, không phải tầng tìm kiếm phía dưới.

Nó phụ trách:

1. Định tuyến thể loại
2. Điều phối truy vấn nhiều bảng
3. Tổng hợp kết quả
4. Xuất hai định dạng Markdown / JSON
5. Lưu bền `.story-system/`

Nó không phụ trách:

1. Thay `reference_search.py`
2. Sinh thẳng chính văn
3. Phân tích hay thực thi quy trình chính của skill cụ thể

### 7.3 Thiết kế CLI

CLI đề nghị:

```bash
python story_system.py "huyền huyễn dòng từ hôn"
python story_system.py "huyền huyễn dòng từ hôn" --persist
python story_system.py "tát mặt ở phiên đấu giá" --persist --chapter chapter_015
python story_system.py "kìm nén một chút, sau bùng nổ" --genre "Ngôn tình hiện đại" --persist
python story_system.py "vườn thú quy tắc" --format json
```

Tham số đề nghị:

| Tham số | Bắt buộc | Giải thích |
|------|------|------|
| Tham số vị trí `query` | Có | Ý định hiện tại của người dùng hoặc mô tả thể loại |
| `--genre` | Không | Chỉ định thể loại bằng tay |
| `--chapter` | Không | Tên override của chương, như `chapter_015` |
| `--persist` | Không | Có ghi vào `PROJECT_ROOT/.story-system/` không |
| `--format` | Không | `markdown` / `json` / `both` |
| `--csv-dir` | Không | Tương thích test và thư mục tùy chỉnh |
| `--story-root` | Không | Chỉ định tường minh thư mục `.story-system/`; chỉ dùng khi phát triển/kiểm thử, runtime mạch chính mặc định phân giải theo `PROJECT_ROOT` |

### 7.4 Quy trình chính

Thứ tự thực thi của `story_system.py` cố định là:

#### Step 1: suy luận thể loại

Nhập `query` xong, ưu tiên tra `Suy-luận-thể-loại-và-tông-truyện.csv`:

- Nếu trúng thể loại rõ ràng → dùng kết quả định tuyến thể loại
- Nếu trúng nhiều thể loại → xếp hạng có trọng số và trả về định tuyến chính + định tuyến ứng viên
- Nếu không trúng → vào fallback

#### Step 2: định tuyến fallback

Khi không trúng, hạ cấp theo thứ tự sau:

1. Người dùng truyền tay `--genre` thì lấy `--genre` làm chính
2. Trích từ `query` tên thể loại gần nhất với từ khóa tần suất cao của các bảng hiện có
3. Vẫn thất bại thì vào "định tuyến viết chung":
   - Bảng cơ bản mặc định tra: `Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ|Bàn-tay-vàng-và-thiết-lập`
   - Bảng động mặc định tra: `Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện|Cách-viết-cảnh`

#### Step 3: tìm kiếm bảng cơ bản

Theo `Bảng tra cơ bản` do bảng định tuyến thể loại đưa ra:

- Mỗi bảng cơ bản lấy Top 1
- Bảng cơ bản mặc định gồm:
  - `Quy-tắc-đặt-tên`
  - `Nhân-vật-và-quan-hệ`
  - `Bàn-tay-vàng-và-thiết-lập`
  - Tương lai mở rộng được: `Suy-luận-thể-loại-và-tông-truyện`

#### Step 4: tìm kiếm bảng động

Theo `Bảng tra động` do bảng định tuyến thể loại đưa ra:

- Mỗi bảng động lấy Top 2
- Bảng động mặc định gồm:
  - `Môtíp-tình-tiết`
  - `Điểm-sảng-và-nhịp-truyện`
  - `Cách-viết-cảnh`
  - Bổ sung tùy chọn: `Kỹ-thuật-viết`

#### Step 5: tổng hợp Anti-Patterns

Gộp thống nhất độc điểm cấp thể loại và trường lỗi thường gặp cấp mục.

#### Step 6: kết xuất và lưu bền

Đầu ra:

- `StorySystemDict`
- Góc nhìn Markdown
- Tùy chọn ghi vào `.story-system/`

---

## 8. Hợp đồng dữ liệu StorySystemDict

### 8.1 Cấu trúc cấp cao nhất

Cấu trúc dữ liệu đề nghị:

```json
{
  "meta": {},
  "route": {},
  "master_constraints": {},
  "base_context": {},
  "dynamic_context": {},
  "anti_patterns": [],
  "override_policy": {},
  "source_trace": []
}
```

### 8.2 Các trường chi tiết

#### `meta`

Ghi:

- Từ truy vấn
- Thể loại tường minh
- Thể loại suy luận trúng
- Có phải chế độ chapter không
- Thời gian sinh

#### `route`

Ghi:

- Thể loại định tuyến chính
- Thể loại ứng viên
- Căn cứ trúng định tuyến
- Bảng cơ bản gợi ý
- Bảng động gợi ý

#### `master_constraints`

Ghi nội dung toàn cục không được sửa tùy tiện:

- Tông truyện cốt lõi
- Chiến lược nhịp
- Mẫu xung đột chính
- Giới hạn cứng của bàn tay vàng
- Ràng buộc cứng của nhân vật chính
- Độc điểm toàn cục

#### `base_context`

Lưu kết quả tìm kiếm bảng cơ bản:

- `Quy-tắc-đặt-tên`
- `Nhân-vật-và-quan-hệ`
- `Bàn-tay-vàng-và-thiết-lập`
- Tùy chọn `Kỹ-thuật-viết`

#### `dynamic_context`

Lưu kết quả tìm kiếm bảng động:

- `Môtíp-tình-tiết`
- `Điểm-sảng-và-nhịp-truyện`
- `Cách-viết-cảnh`

#### `anti_patterns`

Định dạng thống nhất:

```json
[
  {
    "source_table": "Điểm-sảng-và-nhịp-truyện",
    "source_id": "PA-054",
    "text": "sự nghi ngờ quá yếu, không tạo được áp lực"
  }
]
```

#### `override_policy`

Viết ra tường minh:

- `locked`
- `append_only`
- `override_allowed`

#### `source_trace`

Ghi nguồn trúng của lần này:

- Tên bảng
- Mã số
- Tóm tắt
- Chỉ dẫn

Phần này chủ yếu dùng để gỡ lỗi và truy vết.

---

## 9. Quy chuẩn Markdown Formatter

### 9.1 Mục tiêu đầu ra

Markdown không phải dữ liệu gốc, mà là góc nhìn dễ đọc cho người và agent.

Nó bắt buộc đạt:

1. Có tầng lớp rõ rệt
2. Nhìn một lần thấy tông toàn cục
3. Nhìn một lần thấy mục ghi đè của chương này
4. Nhìn một lần thấy độc điểm tuyệt đối

### 9.2 Cấu trúc đề nghị

Cấu trúc đầu ra Markdown đề nghị:

```markdown
# Story System

## Meta

## Route

## Master Constraints

## Base Context

## Dynamic Context

## Anti-Patterns

## Source Trace
```

### 9.3 Yêu cầu của mục Anti-Patterns

Bắt buộc giữ một mục nổi bật:

```markdown
## Anti-Patterns (độc điểm tuyệt đối, cấm chạm)
```

Quy tắc trình bày:

- Mỗi lằn ranh đỏ thành một mục riêng
- Dùng dấu huyền ngược bọc câu ngắn
- Ghi rõ bảng nguồn và mã số

Ví dụ:

```markdown
- `Nghiêm cấm vai phụ cướp diễn liên tục quá 300 chữ` (nguồn: GR-003)
- `Nhịp tát mặt không được thiếu nhát bồi cuối cùng` (nguồn: PA-054)
```

### 9.4 Quan hệ giữa JSON và Markdown

Quy tắc phải rõ:

- JSON là dữ liệu nguồn thật
- Markdown là góc nhìn chiếu từ JSON
- Mọi logic gộp ghi đè lấy JSON làm chuẩn, không lấy việc phân tích ngược Markdown làm chuẩn

---

## 10. Kiến trúc lưu bền: .story-system

### 10.1 Cấu trúc thư mục

Ở đây phải tuân theo thuật ngữ thư mục lúc chạy hiện có của dự án, không suy đoán từ thư mục repo mã nguồn hiện tại:

1. `CLAUDE_PLUGIN_ROOT`
   - Thư mục cài plugin
   - Chứa `skills / scripts / references`
   - Không ghi dữ liệu dự án truyện
2. `WORKSPACE_ROOT`
   - Thư mục gốc workspace của Claude
   - Phân giải dự án truyện hiện tại qua con trỏ `.claude/.webnovel-current-project`
3. `PROJECT_ROOT`
   - Thư mục gốc dự án truyện thật
   - Định nghĩa là: thư mục chứa `.webnovel/state.json`

Vì vậy vị trí ghi đĩa mặc định của `.story-system/` phải là:

- `PROJECT_ROOT/.story-system/`

chứ không phải:

- Thư mục repo mã nguồn hiện tại
- `CLAUDE_PLUGIN_ROOT`
- `WORKSPACE_ROOT`

Thư mục đề nghị:

```text
PROJECT_ROOT/
  .webnovel/
  Chính-văn/
  Dàn-ý/
  Thiết-lập/
  .story-system/
    MASTER_SETTING.md
    MASTER_SETTING.json
    chapters/
      chapter_001.md
      chapter_001.json
      chapter_015.md
      chapter_015.json
```

Bổ sung ràng buộc lúc chạy:

1. skills mặc định xuất phát từ `WORKSPACE_ROOT`
2. Thống nhất qua `webnovel.py --project-root "${WORKSPACE_ROOT}" where` phân giải ra `PROJECT_ROOT` thật
3. `story_system` nếu vào mạch chính thì chỉ công nhận `PROJECT_ROOT` sau phân giải
4. `--story-root` chỉ là override lúc phát triển, không được thành đầu vào mặc định của skills

### 10.2 Trách nhiệm của MASTER

`MASTER_SETTING.*` phụ trách lưu:

- Định tuyến thể loại chính
- Tông truyện toàn cục
- Ràng buộc cứng của nhân vật chính
- Ràng buộc cứng của bàn tay vàng
- Ràng buộc cấp thế giới
- Chiến lược nhịp đường dài
- anti-patterns toàn cục

### 10.3 Trách nhiệm của Chapter

`chapters/chapter_xxx.*` phụ trách lưu:

- Môtíp của chương này
- Cảnh của chương này
- Nhịp cục bộ của chương này
- Độc điểm bổ sung cục bộ của chương này
- Mục nhấn mạnh đặc biệt của chương này

### 10.4 Phân loại ghi đè

#### 10.4.1 `locked`

Các nội dung sau chỉ được đọc từ Master, chapter không được ghi đè:

- Thể loại định tuyến chính
- Tông truyện cốt lõi
- Thiết lập nền của nhân vật chính
- Giới hạn cứng của bàn tay vàng
- Vòng khép kín của quy tắc thế giới
- anti-patterns toàn cục

#### 10.4.2 `append_only`

Các nội dung sau chapter chỉ được bổ sung, không được xóa nội dung master đã có:

- Hệ đặt tên
- Phục bút đường dài
- Nhắc nhở quan hệ đường dài
- Bổ sung vùng cấm toàn cục
- source trace quan trọng

Cách gộp:

- Lấy hợp
- Khử trùng

#### 10.4.3 `override_allowed`

Các nội dung sau chapter được ghi đè giá trị mặc định của master:

- Môtíp của chương này
- Cảnh của chương này
- Mục tiêu nhịp của chương này
- Trọng tâm cảm xúc cục bộ của chương này
- Trọng điểm đầu ra của chương này

### 10.5 Quy tắc gộp Anti-Patterns

Lằn ranh đỏ có hiệu lực khi viết cuối cùng là:

```text
Lằn ranh đỏ có hiệu lực = lằn ranh đỏ toàn cục của Master ∪ lằn ranh đỏ cục bộ của Chapter
```

Lưu ý:

- Chapter được thêm lằn ranh đỏ mới
- Chapter không được gỡ lằn ranh đỏ của Master

### 10.6 Chiến lược cập nhật tệp

Để tránh ghi đè phần người sửa tay, lượt này đề nghị chiến lược sau:

1. Tệp JSON do script quản lý hoàn toàn
2. Tệp Markdown có thể kèm vùng ghi chú thủ công
3. Script chỉ cập nhật khối tự sinh có marker

marker đề nghị:

```markdown
<!-- STORY-SYSTEM:BEGIN -->
... nội dung tự sinh ...
<!-- STORY-SYSTEM:END -->
```

Nội dung viết tay ngoài marker thì script không được đụng.

---

## 11. Hợp đồng tích hợp Prompt / Skill

### 11.1 Lượt này chỉ định nghĩa hợp đồng, không giả định điểm móc cụ thể

Repo hiện tại chưa phơi bày trực tiếp vị trí tệp `SKILL.md` sửa được của `webnovel-plan` / `webnovel-write`.

Vì vậy spec này không giả định:

- prompt chắc chắn ở repo này
- skill chắc chắn ở repo này
- Runtime chắc chắn tự đọc từ đường dẫn nào

Lượt này chỉ định nghĩa **hợp đồng tích hợp**.

### 11.2 Logic đọc tiêu chuẩn

Tầng tích hợp tương lai bắt buộc thỏa:

1. Nếu có `chapters/[chương hiện tại].json` thì ưu tiên đọc nó.
2. Với trường `override_allowed`, chapter ưu tiên.
3. Với trường `append_only`, gộp chapter và master.
4. Với trường `locked`, chỉ được đọc master.
5. Cuối cùng luôn kèm `Anti-Patterns` đã gộp toàn cục và cục bộ.

### 11.3 Đoạn prompt tiêu chuẩn

Tầng tích hợp đề nghị dùng ràng buộc sau:

```markdown
[Logic đọc trạng thái cốt lõi]
1. Nếu có `.story-system/chapters/[chương hiện tại].json` thì đọc chapter trước.
2. Trường `override_allowed` lấy chapter làm chuẩn.
3. Trường `append_only` gộp theo phép hợp.
4. Trường `locked` chỉ được phục tùng `.story-system/MASTER_SETTING.json`.
5. `Anti-Patterns` là hợp của toàn cục và cục bộ, không được vi phạm mục nào.
```

---

## 12. Các giai đoạn thực hiện

### Phase 1: tầng dữ liệu

Sản phẩm giao:

1. Thêm `Suy-luận-thể-loại-và-tông-truyện.csv`
2. Thêm `Cách viết cần tránh` cho `Môtíp-tình-tiết.csv`
3. Cập nhật `references/csv/README.md`

Giai đoạn này không đòi viết lại hàng loạt nội dung bảng đã có.

### Phase 2: script tổng hợp

Sản phẩm giao:

1. Thêm `story_system.py`
2. Giữ nguyên trách nhiệm của `reference_search.py`
3. Hiện thực `StorySystemDict`
4. Hiện thực đầu ra Markdown / JSON

### Phase 3: lưu bền

Sản phẩm giao:

1. Tự tạo `.story-system/`
2. Lưu bền `MASTER_SETTING.*`
3. Lưu bền `chapter_xxx.*`
4. Logic cập nhật khối marker

### Phase 4: tầng tích hợp

Sản phẩm giao:

1. Định vị điểm móc skill / prompt thật
2. Tích hợp theo thứ tự ưu tiên đọc của spec này
3. Kiểm chứng chapter override ghi đè đúng trường cục bộ

---

## 13. Chiến lược test

### 13.1 Nguyên tắc test

Dự án này không cần viết mỗi điểm tri thức thành một test.

Test ở lượt này chỉ bảo vệ hợp đồng hệ thống, không bảo vệ chi tiết nội dung.

### 13.2 Các test cần thiết

Ít nhất thêm các test nhẹ sau:

1. **Test định tuyến thể loại**
   - Nhập thể loại rõ ràng thì trúng `Suy-luận-thể-loại-và-tông-truyện.csv`
   - Nhập query mơ hồ thì đi được fallback

2. **Test cấu trúc tổng hợp**
   - Trường cấp cao nhất của `StorySystemDict` đầy đủ
   - Kết quả bảng cơ bản và bảng động rơi đúng section

3. **Test tổng hợp anti-pattern**
   - Trường lỗi thường gặp của các bảng khác nhau được trích thống nhất
   - Lằn ranh đỏ của Master và Chapter được lấy hợp

4. **Test quy tắc ghi đè**
   - `locked` không bị chapter ghi đè
   - `append_only` lấy hợp đúng
   - `override_allowed` ưu tiên chapter

5. **Test lưu bền**
   - `--persist` ghi ra md + json
   - Nội dung viết tay ngoài marker không bị ghi đè

6. **Hồi quy tìm kiếm tầng dưới**
   - Các test `reference_search.py` hiện có tiếp tục đạt

### 13.3 Các test không đòi hỏi

Lượt này không đòi:

1. Khẳng định từng điểm tri thức CSV
2. Test ảnh chụp chi tiết thị giác của Markdown kết xuất
3. Test agent đầu cuối phức tạp

---

## 14. Rủi ro và ràng buộc

### 14.1 Rủi ro lớn nhất

Rủi ro lớn nhất không phải độ phức tạp của mã, mà là lẫn lộn trách nhiệm.

Bắt buộc tránh:

1. Sửa hỏng `reference_search.py`
2. Coi Markdown là dữ liệu nguồn
3. Để Chapter cuốn trôi giới hạn cứng của Master
4. Lấy nhầm `Biến thể phá sáo lộ` làm trường độc điểm

### 14.2 Ràng buộc nhập dữ liệu

Lượt này vẫn theo nguyên tắc CSV hiện tại:

- Nội dung mới chủ yếu do người sắp xếp
- Không tự động chuyển toàn bộ md
- Không đòi bổ sung đủ mọi thể loại một lần

### 14.3 Ràng buộc thứ tự lên sóng

Thứ tự lên sóng đúng phải là:

1. Bổ sung bảng định tuyến trước
2. Rồi viết bộ tổng hợp
3. Rồi làm lưu bền
4. Cuối cùng mới tích hợp vào prompt / skill

Không được nhảy qua tầng giữa, để prompt tự ráp kết quả tìm kiếm CSV.

---

## 15. Kết luận cuối cùng

Cốt lõi của lần nâng cấp kiến trúc này không phải "làm tìm kiếm to hơn", mà là:

1. **Giữ độ ổn định của primitive tìm kiếm hiện có**
2. **Thêm một tầng tổng hợp Story System**
3. **Lưu bền ràng buộc toàn cục và ghi đè cục bộ**
4. **Để LLM phục tùng hệ thống có cấu trúc, thay vì mỗi lần hiểu lại kết quả rời rạc**

Mục tiêu cuối cùng không phải "tìm kiếm hoa mỹ hơn", mà là:

**Mở truyện có Master, viết chương có Override, lúc nào cũng có ngữ cảnh cấp hệ thống truy vết được, lưu bền được, phục tùng được.**
