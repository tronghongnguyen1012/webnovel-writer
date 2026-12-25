# Spec tái cấu trúc trạng thái lý tưởng: Story Intelligence System của Webnovel Writer

> Ngày: 2026-04-12
> Trạng thái: bản thảo v2
> Định vị: bản thiết kế kiến trúc tổng thể ở trạng thái lý tưởng

---

## 1. Định vị tài liệu

### 1.1 Spec này giải quyết vấn đề gì

`webnovel-writer` hiện đã có các năng lực sau:

- `references/csv/` cung cấp tìm kiếm tri thức dạng mục
- `references/*.md` cung cấp phương pháp luận và ràng buộc quy trình
- `scripts/data_modules/` cung cấp năng lực runtime cho state / index / memory / context
- `skills/webnovel-*` cung cấp cửa thực thi khởi tạo, quy hoạch, viết, thẩm định

Nhưng trạng thái chính xác hơn của hệ thống hiện tại là:

- Đã có năng lực nạp theo bước `L0 / L1 / L2`
- Đã có hệ reference hai đường ray `md bắt buộc đọc + tìm kiếm CSV`
- Đã có năng lực tổng hợp bán thành phẩm kiểu `context_manager + genre_*`

Thứ thật sự thiếu không phải "có biết đọc tư liệu khi cần không", mà là:

1. Thiếu **tầng trung gian tổng hợp** thống nhất, để ráp thể loại, nhịp, môtíp, độc điểm, nhân vật, bàn tay vàng thành một hệ thống
2. `reference_search.py` chỉ trả về mục rời, không sinh được hợp đồng hệ thống truyện ổn định
3. `context_manager / genre_*` chưa tiến hóa thành `Story Contract` lưu bền được
4. Thiết lập toàn cục và yêu cầu cục bộ của chương chưa có cấu trúc chở `Master + Overrides` ổn định

Mục tiêu của spec này không phải tiếp tục tăng cường "tìm kiếm", mà là nâng dự án thành một hệ:

- Suy luận trước
- Rồi tổng hợp
- Rồi lưu bền
- Cuối cùng skill tiêu dùng hợp đồng

tức là `Story Intelligence System`.

### 1.2 Quan hệ với các spec hiện có

Trong repo đã có:

- `2026-04-09-skills-restructure-and-reference-gaps.md`
- `2026-04-12-story-system-pro-max-retrofit-spec.md`

Chúng lần lượt giải quyết:

- `2026-04-09`: ranh giới trách nhiệm của `skills / references / scripts` và khoảng thiếu tư liệu
- `2026-04-12 retrofit`: không sửa lớn chuỗi hiện có mà vẫn bổ sung cho hệ thống một `story_system` khá dè dặt

Spec này khác chúng ở chỗ:

- Spec này **không lấy việc tương thích cửa vào cũ làm tiền đề**
- Spec này **không theo nguyên tắc thay đổi tối thiểu**
- Spec này bàn về **mục tiêu tái cấu trúc ở trạng thái lý tưởng** của dự án

Nói cách khác:

- `retrofit spec` là "vá sao cho chắc"
- Spec này là "nếu làm lại một bản, kiến trúc tối ưu phải trông thế nào"

### 1.2.1 Ranh giới tái dùng / thay thế với retrofit spec

Để tránh hai spec đánh nhau khi thực hiện về sau, ở đây nêu rõ ranh giới:

#### Phần tái dùng thẳng được

- Hợp đồng cột chung của CSV
- Định vị `reference_search.py` làm primitive tầng dưới
- Hướng cơ bản dùng `.story-system/` làm thư mục lưu bền
- Nguyên tắc "ưu tiên trường phủ định tường minh" của anti-pattern
- `StorySystemDict` làm cấu trúc hạt giống cho JSON contract ở phase 1

#### Phần spec này mở rộng bao trùm retrofit

- Mở rộng lưu bền hai tầng thành ba tầng `Master / Volume / Chapter`
- Mở rộng `StorySystemDict` thành họ hợp đồng, không còn chỉ là một kết quả tổng hợp
- Nâng định vị của `skills` từ "đọc thẳng reference" thành "ưu tiên hợp đồng + nạp cục bộ khi cần"
- Hạ `state / memory / index` rõ ràng xuống tầng dữ kiện lúc chạy

#### Quyết định của spec này thay thế retrofit

- `story_system.py` không còn chỉ là script phụ thêm, mà là trung tâm tuyến đầu của tương lai
- `genre-profiles.md` không còn giữ vai trung tâm cấu hình cốt lõi
- `templates/genres/*.md` không còn giữ vai nguồn tri thức chính về thể loại

Nếu hai spec xung đột, nguyên tắc phân xử là:

1. Triển khai kỹ thuật ở phase 1 ưu tiên theo `retrofit spec`
2. Mục tiêu tái cấu trúc từ phase 2 trở đi ưu tiên theo spec này

### 1.3 Đối tượng tham khảo

Spec này tham khảo rõ ràng chuỗi cốt lõi của `ui-ux-pro-max-skill`, không phải chép tên tệp của nó:

1. Kho dữ liệu nhiều miền
2. reasoning engine
3. Bộ tổng hợp
4. Tổng hợp anti-patterns
5. Xuất contract ổn định
6. skill lấy contract làm chính khi tiêu dùng thông tin hệ thống

Với `webnovel-writer`, thứ thật sự cần học là chuỗi hệ thống này, không phải "thêm vài CSV".

---

## 2. Kết luận thiết kế

### 2.1 Kết luận một câu

Trạng thái lý tưởng của `webnovel-writer` không nên còn là:

- `md reference + csv search + skill ráp tay`

mà nên tái cấu trúc thành:

- `Reasoning Layer + Multi-domain Knowledge Layer + Story System Generator + Persistence Contracts + Skill Runtime`

### 2.2 Phán đoán cốt lõi

#### Phán đoán 1: CSV phải thành tầng tri thức chính

`references/csv/` đã có hướng tách mục tốt, ở trạng thái lý tưởng nó phải nâng thành:

- Tầng tri thức chính
- Tầng tìm kiếm chính
- Tầng quy tắc chính

chứ không phải "tư liệu bổ sung".

#### Phán đoán 2: MD phải hạ xuống tầng phương pháp luận

Phương pháp luận, quy tắc thẩm định, né mùi AI, quy chuẩn quy trình trong `references/*.md` vẫn nên giữ là md.

Nhưng chúng không còn gánh trực tiếp:

- Trung tâm cấu hình thể loại
- Thiết lập chính của hệ thống truyện
- Nguồn đầu vào chính của skill

#### Phán đoán 3: skill không nên đọc thẳng các reference rời rạc nữa

Trạng thái tốt nhất của `webnovel-init / plan / write / review` là:

- Không tự ráp nhiều reference
- Không tự quyết tra bảng nào trước, rồi tra md nào
- Chỉ tiêu dùng story contract được sinh thống nhất

Nhưng "chỉ tiêu dùng hợp đồng" ở đây không có nghĩa từ nay skill không nạp reference nào theo bước nữa, mà là:

- Thiết lập toàn cục, tông truyện thể loại, lằn ranh đỏ độc điểm, ranh giới hệ thống phải ưu tiên lấy từ contract
- Kỹ thuật viết cục bộ, mô thức cảnh, quy tắc đặt tên, quy chuẩn dàn trang và thẩm định vẫn nạp khi cần theo step

#### Phán đoán 4: data_modules vốn có không bị bỏ, mà hạ xuống làm khung gầm lúc chạy

Hiện có:

- `state.json`
- `memory_contract`
- `index.db / vectors / bm25`
- `context_manager`
- `query_router`

đều vẫn có giá trị.

Nhưng định vị của chúng nên đổi từ "bộ lắp ráp quy trình chính" thành:

- Tầng dữ kiện lúc chạy
- Tầng bằng chứng tìm kiếm
- Tầng hỗ trợ thực thi viết

### 2.3 Phân công giữa Contract và hé lộ dần

Spec này không lật đổ triết lý "hé lộ dần + hai đường ray + nạp khi cần" ở `2026-04-09`, mà phân chia lại ranh giới tiêu dùng.

#### Nội dung contract ưu tiên tiếp nhận

- Kết quả suy luận thể loại
- Tông truyện toàn cục và cam kết nhịp
- `anti_patterns`
- `system_constraints`
- Mục tiêu cấp quyển / cấp chương
- override ledger

Đặc điểm chung của các nội dung này là:

- Ảnh hưởng toàn cục
- Cần ổn định nhất quán xuyên step
- Không hợp để mỗi skill tạm ráp lại một lần

Nhưng runtime còn phải bổ sung một ranh giới tiêu dùng:

- Thứ skill tiêu dùng mặc định là **trạng thái quyết toán cuối cùng**
- Override ledger đầy đủ mặc định thuộc **dữ liệu kiểm toán / debug / dashboard**
- Prompt viết chỉ nên nhận "tóm tắt override liên quan chương này", không chèn toàn bộ sổ cái lịch sử

#### Nội dung tiếp tục do reference khi cần tiếp nhận

- Kỹ thuật viết
- Mô thức cảnh
- Quy tắc đặt tên
- Giọng đối thoại
- Quy chuẩn dàn trang
- Trau chuốt và sửa anti-ai
- review schema và quy tắc blocking override

Đặc điểm chung của các nội dung này là:

- Phụ thuộc mạnh vào step cụ thể
- Điều kiện kích hoạt rõ ràng
- Giống "sổ tay thực thi cục bộ" hơn là "hợp đồng truyện toàn cục"

Vì vậy trạng thái lý tưởng không phải "contract thay mọi reference", mà là:

- contract tiếp quản thông tin hệ thống toàn cục
- step-bound reference giữ tri thức thực thi cục bộ

---

## 3. Mục tiêu và phi mục tiêu

### 3.1 Mục tiêu

Tái cấu trúc trạng thái lý tưởng phải đạt 8 mục tiêu:

1. Lập tầng suy luận thể loại thống nhất
2. Lập kho tri thức nhiều miền thống nhất
3. Lập bộ sinh hệ thống truyện thống nhất
4. Lập cơ chế tổng hợp anti-pattern thống nhất
5. Lập cấu trúc hợp đồng `Master / Volume / Chapter` thống nhất
6. Lập thư mục lưu bền thống nhất `.story-system/`
7. Để `skills` chỉ tiêu dùng hợp đồng, không tự ráp reference nữa
8. Để chuỗi dữ liệu state / index / memory hiện có tiếp tục làm tầng dữ kiện lúc chạy

### 3.2 Phi mục tiêu

Spec này nêu rõ không theo đuổi các việc sau:

1. Không giữ cách gọi tương thích hoàn toàn của CLI cũ
2. Không đòi `reference_search.py` tiếp tục làm cửa tuyến đầu
3. Không đòi `genre-profiles.md` tiếp tục giữ vai trung tâm cấu hình cốt lõi
4. Không đòi mỗi mẫu cũ đều được giữ trách nhiệm ban đầu
5. Không đòi viết test cho từng điểm tri thức

### 3.3 Ranh giới chuyển tri thức

Việc chuyển tri thức phải theo các quy tắc cứng sau:

1. Quy tắc `mùi AI`, khử giọng AI, thay thế khi trau chuốt không vào CSV
2. Loại nội dung này tiếp tục giữ trong tệp md độc lập
3. Chuyển tri thức chỉ cho phép người sắp xếp và nhập tay
4. Cấm viết script chuyển đổi kiểu "tự rút md thành mục csv"

"Cấm chuyển bằng script" ở đây nhắm vào việc chuyển nội dung tri thức, không nhắm vào việc phát triển script kỹ thuật bình thường.

---

## 4. Kiến trúc tổng thể trạng thái lý tưởng

### 4.1 Phân tầng tổng thể

Hệ thống trạng thái lý tưởng chia năm tầng:

1. `Reasoning Layer`
2. `Knowledge Layer`
3. `Contract Layer`
4. `Persistence Layer`
5. `Skill Runtime Layer`

### 4.2 Quan hệ phân tầng

```text
Ý định người dùng / đòi hỏi thể loại
        ↓
Reasoning Layer
        ↓
Knowledge Layer
        ↓
Story System Generator
        ↓
Contract Layer
        ↓
Persistence Layer
        ↓
Skill Runtime Layer
        ↓
Chính văn / dàn ý / thẩm định / ghi ngược trạng thái
```

### 4.3 Thư mục đề nghị

```text
${CLAUDE_PLUGIN_ROOT}/
├── story_system/
│   ├── data/
│   │   ├── reasoning/
│   │   ├── rules/
│   │   ├── tropes/
│   │   ├── characters/
│   │   ├── pacing/
│   │   └── naming/
│   ├── engine/
│   │   ├── search_engine.py
│   │   ├── reasoning_engine.py
│   │   ├── aggregator.py
│   │   ├── anti_pattern_engine.py
│   │   ├── contract_builder.py
│   │   ├── renderer.py
│   │   └── persistence.py
│   ├── runtime/
│   │   ├── memory_bridge.py
│   │   ├── state_bridge.py
│   │   ├── index_bridge.py
│   │   └── review_bridge.py
│   ├── templates/
│   │   ├── master_setting.md.j2
│   │   ├── volume_brief.md.j2
│   │   ├── chapter_brief.md.j2
│   │   ├── anti_patterns.md.j2
│   │   └── review_contract.md.j2
│   └── cli.py
├── references/
│   ├── csv/
│   ├── shared/
│   ├── outlining/
│   └── review/
├── skills/
└── scripts/

${PROJECT_ROOT}/
├── .webnovel/
└── .story-system/
```

Giải thích:

- Ở đây dùng **mô hình thư mục lúc chạy của plugin**, không phải mô hình thư mục repo mã nguồn hiện tại
- Repo phát triển hiện tại chỉ dùng để cho ra plugin, không tham gia phán định đường ghi đĩa của story contract lúc chạy
- `CLAUDE_PLUGIN_ROOT` là thư mục cài plugin, chở mã, skills, scripts, references
- `PROJECT_ROOT` là thư mục gốc dự án truyện thật, định nghĩa là thư mục chứa `.webnovel/state.json`
- `.story-system/` phải nằm dưới `PROJECT_ROOT`, không nằm ở `CLAUDE_PLUGIN_ROOT`
- `story_system/` là trung tâm tuyến đầu mới
- `scripts/reference_search.py` và `scripts/data_modules/` cũ tiếp tục tồn tại được, nhưng không còn là tâm thiết kế chính
- Nhiều tệp dưới `engine/` thể hiện "mục tiêu phân tầng trách nhiệm", không phải ngay day 1 phải tách thành 7 tệp

### 4.4 Độ mịn hiện thực ban đầu

Trạng thái lý tưởng cần ranh giới trách nhiệm rõ, nhưng không có nghĩa bản hiện thực đầu tiên phải tách mỗi trách nhiệm thành một tệp riêng.

Cách làm đề nghị:

1. phase 1 gộp trước thành `search_reasoning.py + contract_runtime.py + persistence.py`
2. phase 2 mới tách thành module mịn hơn theo trách nhiệm

Tức là:

- Phân tầng kiến trúc phải chốt rõ trước
- Độ mịn tệp thì hội tụ dần được

---

## 5. Thiết kế Reasoning Layer

### 5.1 Trách nhiệm

`Reasoning Layer` là bộ não của cả hệ thống, phụ trách chuyển ý định sáng tác mơ hồ thành ràng buộc hệ thống thực thi được.

Nó không trả lời:

- "Kỹ xảo nào đó viết thế nào"

mà trả lời:

- Về bản chất cuốn truyện này thuộc thể loại gì
- Cam kết cốt lõi với độc giả là gì
- Nên ưu tiên giao điểm sảng nào
- Nhịp nên thiên nhanh hay thiên kìm nén
- Độc điểm nào tuyệt đối không được chạm
- Về sau nên ưu tiên tìm trong miền tri thức nào

### 5.2 Bảng dữ liệu cốt lõi

Thêm bảng định tuyến cốt lõi:

- Tên tệp: `Suy-luận-thể-loại-và-tông-truyện.csv`
- Tên hiển thị: `Suy luận thể loại và tông truyện`

### 5.3 Các trường đề nghị

`Suy-luận-thể-loại-và-tông-truyện.csv` vẫn phải tuân theo hợp đồng chung của CSV hiện có.

Liệt kê ở đây là **các cột riêng ngoài cột chung**:

| Trường | Giải thích |
|------|------|
| `Thể loại/Dòng truyện` | Tên thể loại chính |
| `Tên hiển thị` | Tên chuẩn cho người đọc |
| `Tên gọi khác` | Tiếng lóng, tên thường gọi, cách gọi quen dùng trên nền tảng |
| `Tông truyện cốt lõi` | Nghịch tập từ đáy, giằng co cực hạn, nén rồi nổ, áp lực quỷ dị, v.v. |
| `Chiến lược nhịp` | Ba chương vàng, nóng chậm tích thế, trả thưởng liên tục, bùng nổ ở điểm nút, v.v. |
| `Điểm sảng chính` | Loại trả thưởng cốt lõi nhất của thể loại |
| `Điểm sảng phụ` | Phần giao thứ cấp |
| `Động cơ xung đột` | Xung đột chủ yếu sinh ra thế nào |
| `Nhân vật phù hợp` | Khung thiết lập nhân vật đề nghị |
| `Bàn tay vàng phù hợp` | Loại ngoại quải hoặc thiết lập đề nghị |
| `Môtíp phù hợp` | Hướng môtíp tần suất cao |
| `Điều cấm/Độc điểm` | Lằn ranh đỏ cấp thể loại |
| `Bảng tra cơ bản` | Miền cơ bản ưu tiên tra khi sinh hệ thống |
| `Bảng tra động` | Miền động ưu tiên tra khi sinh brief quyển/chương |
| `Từ khóa mặc định` | Từ truy vấn mở rộng khi đầu vào người dùng mơ hồ |

### 5.4 Nguyên tắc suy luận thể loại

Thứ tự suy luận phải là:

1. Nhận diện thể loại chính
2. Nhận diện thể loại phụ
3. Nhận diện cam kết cốt lõi
4. Khóa tông truyện
5. Khóa nhịp
6. Khóa độc điểm
7. Sinh kế hoạch tìm kiếm nhiều miền về sau

Ở đây bắt buộc cho phép cấu trúc "thể loại chính - phụ", không chỉ nhận diện một nhãn đơn.

### 5.5 Quy tắc suy luận nhiều nhãn

Thể loại truyện mạng thường không phải một nhãn, mà là:

- `cyberpunk + Cthulhu`
- `tu tiên + livestream`
- `đô thị dị năng + tu la tràng tình ái`

Vì vậy reasoning engine không nên dùng logic trúng `Top 1` đơn giản, mà phải hỗ trợ dung hợp nhiều nhãn có trọng số.

Quy tắc đề nghị như sau:

1. Nhận diện `thể loại chính` trước
2. Rồi nhận diện `thể loại phụ`
3. `Tông truyện cốt lõi` lấy thể loại chính làm chủ, thể loại phụ chỉ được nêm nếm, không được lấn chủ
4. `Điều cấm/Độc điểm` dùng chiến lược lấy hợp
5. `Điểm sảng chính` xếp theo thể loại chính, `Điểm sảng phụ` được phép tới từ thể loại phụ
6. `Bảng tra cơ bản / Bảng tra động` dùng gộp có trọng số, không phải một dòng ghi đè

Nói gọn:

- Tông truyện cho phép chính phụ
- Độc điểm bắt buộc lấy hợp
- Kế hoạch tìm kiếm bắt buộc dung hợp

Quy tắc này phải viết vào hiện thực, không được chỉ dừng ở tầng khái niệm.

### 5.6 Ranh giới hiện thực của Reasoning Engine

reasoning engine không được đi về hai cực:

- Không được cố dùng mã quy tắc thuần để "hiểu mọi ngữ nghĩa văn chương"
- Cũng không được giao hết nhận diện thể loại, dung hợp tông truyện, phán đoán độc điểm cho hộp đen LLM

Đề nghị dùng ba tầng `L0 / L1 / L2`:

1. `L0 Deterministic Router`
2. `L1 Deterministic Fusion`
3. `L2 LLM Classifier / Synthesizer`

#### L0: định tuyến tất định

Phụ trách:

- Chuẩn hóa alias
- Trích nhãn tường minh
- Gọi lại ứng viên bằng BM25 / từ khóa
- Tính sơ bộ độ tin cậy

Trách nhiệm của tầng này là gom ý định ngôn ngữ tự nhiên thành **tập ứng viên**, không phải xuất thẳng phán đoán văn chương cuối cùng.

#### L1: dung hợp tất định

Phụ trách:

- Gán trọng số ứng viên thể loại chính phụ
- Lấy hợp độc điểm
- Dung hợp kế hoạch tìm kiếm cơ bản
- Sinh baseline contract "chạy ngoại tuyến được"

Tầng này bảo đảm: dù không có LLM, với đầu vào rõ ràng vẫn cho ra một `MASTER` dùng được nhưng hơi dè dặt.

#### L2: phân loại / dung hợp bằng LLM

Chỉ bật trong các trường hợp sau:

- Đầu vào độ tin cậy thấp
- Thể loại pha trộn rõ rệt
- Mô tả tông truyện rất mơ hồ
- Chênh lệch giữa nhiều ứng viên không đủ để phân xử ổn định

Trách nhiệm của LLM không phải tự do phát huy, mà là:

- Phân loại hoặc xếp lại trong tập ứng viên
- Giải thích vì sao một cách dung hợp hợp lý hơn
- Xuất JSON có cấu trúc nghiêm ngặt

Sau đó bắt buộc qua kiểm tra schema tại chỗ, thất bại thì lùi về baseline L1.

Yêu cầu mặc định:

- Chạy ngoại tuyến được
- Không phụ thuộc LLM vẫn sinh được `MASTER` dùng được
- LLM lo lấp chỗ trống ngữ nghĩa và dung hợp mơ hồ, không được đi vòng tầng quy tắc để sinh thẳng hợp đồng mang tính mệnh lệnh

Chiến lược fallback:

1. Nếu `L0 + L1` đã có kết quả độ tin cậy cao thì không gọi LLM
2. Nếu kết quả độ tin cậy thấp, xuất danh sách thể loại ứng viên và điểm xung đột trước
3. Nếu bật LLM hỗ trợ, để LLM chỉ dựa trên tập ứng viên mà xuất đề nghị dung hợp có cấu trúc
4. Nếu đầu ra LLM không qua kiểm tra thì bỏ kết quả đó và lùi về baseline tất định

Làm vậy là để kiểm soát:

- Chi phí
- Độ trễ
- Tính sẵn sàng
- Khả năng giải thích
- Khả năng kiểm thử

cùng lúc trong phạm vi kỹ thuật chấp nhận được

---

## 6. Thiết kế Knowledge Layer

### 6.1 Phân tầng tri thức

Ở trạng thái lý tưởng, tầng tri thức nên chia ba loại, không nhét chung tất cả:

1. `Reasoning Tables`
2. `Rule Tables`
3. `Methodology Docs`

### 6.2 Reasoning Tables

Các bảng này phụ trách "suy luận và định tuyến toàn cục":

| Tên tệp | Tên hiển thị | Vai trò |
|------|------|------|
| `Suy-luận-thể-loại-và-tông-truyện.csv` | Suy luận thể loại và tông truyện | Định tuyến thể loại và điều phối toàn cục |

### 6.3 Rule Tables

Các bảng này phụ trách "quy tắc có cấu trúc và tri thức dạng mục":

| Tên tệp | Tên hiển thị | Vai trò |
|------|------|------|
| `Quy-tắc-đặt-tên.csv` | Quy tắc đặt tên | Quy tắc đặt tên người, địa danh, thế lực, công pháp, v.v. |
| `Cách-viết-cảnh.csv` | Cách viết cảnh | Mô thức viết cảnh chiến đấu, đối thoại, xung đột, môtíp |
| `Kỹ-thuật-viết.csv` | Kỹ thuật viết | Kỹ pháp và lỗi thường gặp |
| `Môtíp-tình-tiết.csv` | Môtíp tình tiết | Môtíp, dọn đường, đảo chiều, biến thể |
| `Nhân-vật-và-quan-hệ.csv` | Nhân vật và quan hệ | Nguyên mẫu nhân vật, tương tác quan hệ, vùng cấm |
| `Điểm-sảng-và-nhịp-truyện.csv` | Điểm sảng và nhịp truyện | Giai đoạn nhịp, điều phối cảm xúc, lỗi sập nhịp |
| `Bàn-tay-vàng-và-thiết-lập.csv` | Bàn tay vàng và thiết lập | Bàn tay vàng, quy tắc thế giới, giới hạn, cái giá |

Đề nghị về sau bổ sung hai bảng:

| Tên tệp | Tên hiển thị | Vai trò |
|------|------|------|
| `Thiết-kế-xung-đột.csv` | Thiết kế xung đột | Nguồn kích hoạt xung đột, chuỗi leo thang, cách thu hồi |
| `Cơ-chế-phản-diện.csv` | Cơ chế phản diện | Logic phản diện, tầng bậc, cách thất bại, vùng cấm |

### 6.4 Methodology Docs

Các nội dung này tiếp tục giữ md, không vào csv:

- `review-schema.md`
- `reading-power-taxonomy.md`
- `shared/core-constraints.md`
- `webnovel-write/references/anti-ai-guide.md`
- `webnovel-write/references/polish-guide.md`
- `webnovel-write/references/style-adapter.md`

Lý do rất đơn giản:

- Chúng là quy trình và phương pháp luận
- Không phải mục tìm kiếm
- Cố nhét vào csv sẽ làm hỏng cách diễn đạt

---

## 7. Thiết kế Contract Layer

### 7.1 Tư tưởng cốt lõi

skill không nên tiêu dùng trực tiếp nữa:

- Kết quả CSV rời rạc
- Nhiều tham chiếu md
- Mẫu lẻ tẻ

skill chỉ nên tiêu dùng hợp đồng chuẩn.

### 7.2 Loại hợp đồng

Trạng thái lý tưởng có ít nhất năm loại hợp đồng:

1. `MASTER_SETTING`
2. `VOLUME_BRIEF`
3. `CHAPTER_BRIEF`
4. `ANTI_PATTERNS`
5. `REVIEW_CONTRACT`

### 7.3 Trách nhiệm của từng loại hợp đồng

#### MASTER_SETTING

Phụ trách thiết lập ổn định cấp toàn truyện:

- Thể loại và tông truyện
- Đường cơ sở của nhân vật chính và nhân vật cốt lõi
- Quy tắc thế giới và ranh giới bàn tay vàng
- Chiến lược nhịp toàn cục
- Độc điểm toàn cục

#### VOLUME_BRIEF

Phụ trách mục tiêu cấp quyển:

- Xung đột cốt lõi của quyển
- Mục tiêu trả thưởng của quyển
- Tầng bậc phản diện của quyển
- Môtíp then chốt của quyển
- Dạng sóng nhịp của quyển

#### CHAPTER_BRIEF

Phụ trách yêu cầu thực thi chương này:

- Mục tiêu chương này
- Môtíp chương này
- Chiến lược cảnh của chương này
- Kỳ vọng cảm xúc của chương này
- Vùng cấm của chương này

#### ANTI_PATTERNS

Phụ trách tổng hợp mọi độc điểm cấp thể loại, cấp môtíp, cấp nhân vật, cấp nhịp thành lằn ranh đỏ tường minh.

#### REVIEW_CONTRACT

Phụ trách cho khâu thẩm định biết:

- Chương này/quyển này bắt buộc kiểm gì
- Lằn ranh đỏ nào ưu tiên nhất
- Điểm rủi ro nào là rủi ro riêng của thể loại

### 7.4 Yêu cầu sản phẩm đôi và nguồn chân lý duy nhất

Mỗi hợp đồng được phép cùng lúc có hai sản phẩm:

1. Markdown
2. JSON

Nhưng bắt buộc nêu rõ:

- `JSON` là nguồn chân lý duy nhất
- `Markdown` chỉ là sản phẩm chỉ đọc kết xuất từ `JSON`

Lý do:

- Markdown cho người xem
- JSON cho chương trình và skill tiêu dùng ổn định
- Một khi cho phép người sửa tay Markdown là sẽ có hai nguồn chân lý

Vì vậy bắt buộc thực hiện các quy tắc cứng sau:

1. Mọi cập nhật lưu bền sửa JSON trước, rồi kết xuất Markdown
2. Đầu tệp Markdown phải ghi tường minh `GENERATED FILE / DO NOT EDIT`
3. skill, runtime, dashboard, test đều chỉ tiêu dùng JSON, không lấy Markdown làm giá trị thật
4. Người sửa đổi chỉ được làm qua CLI / Dashboard / cửa sửa JSON tường minh, không hỗ trợ "sửa tay Markdown rồi tự ghi ngược"

Nếu Markdown bị người sửa:

- Coi là thao tác không được hỗ trợ
- Lần kết xuất sau cho phép bị ghi đè

### 7.4.1 Phân xử việc chuyển Markdown với Retrofit Spec

Ở đây cần phân xử rõ với phương án marker của `retrofit spec`, tránh hai spec đánh nhau ở phase 1/2.

#### phase 1

- Theo `retrofit spec`
- Nếu trong Markdown có khối tự sinh `<!-- STORY-SYSTEM:BEGIN -->` / `END` thì script chỉ cập nhật nội dung trong marker
- Vùng ghi chú thủ công ngoài marker được tạm giữ

#### Từ phase 2 trở đi

- Theo spec này
- Markdown lùi thành sản phẩm kết xuất chỉ đọc dựng lại toàn bộ từ JSON
- Logic tương thích marker của phase 1 được phép bỏ

Dù phase 1 hay phase 2 đều phải kiên trì:

- `JSON` là nguồn chân lý duy nhất
- Ghi chú thủ công ngoài marker không phải giá trị thật của hợp đồng
- skill/runtime/test tuyệt đối không lấy Markdown làm đầu vào giá trị thật

### 7.5 Kiểm tra hợp đồng JSON

Đã lấy JSON làm đầu vào ổn định cho skill thì không thể chỉ "cố xuất cho đúng", mà bắt buộc kiểm tra cấu trúc.

Cách hiện thực đề nghị:

1. Định nghĩa schema tường minh cho `MASTER_SETTING / VOLUME_BRIEF / CHAPTER_BRIEF / REVIEW_CONTRACT`
2. Dùng `Pydantic` hoặc cơ chế kiểm tra schema tương đương
3. Sinh JSON xong thì kiểm tra tại chỗ trước rồi mới ghi đĩa
4. Kiểm tra thất bại thì không được sinh hợp đồng giả kiểu "trông có vẻ thành công nhưng cấu trúc không ổn định"

Yêu cầu tối thiểu:

- `anti_patterns` luôn phải là danh sách
- `overrides` luôn phải là đối tượng có cấu trúc
- `locked / append_only / override_allowed` phải máy đọc được
- `lock_policy` luôn phải máy đọc được
- Giá trị mặc định phải ổn định, không lúc là chuỗi rỗng, lúc là mảng rỗng

Đây không phải "tăng cường test", mà là ràng buộc toàn vẹn nền tảng của hệ thống hợp đồng.

### 7.5.1 Schema Version và chiến lược tương thích

Mọi JSON hợp đồng đều phải mang siêu dữ liệu phiên bản, yêu cầu tối thiểu:

- `schema_version`
- `contract_type`
- `generator_version`

Quy tắc đề nghị:

1. `schema_version` dùng chuỗi tường minh, ví dụ `story-system/v1`
2. Bên đọc phải kiểm `schema_version` trước rồi mới quyết:
   - Đọc thẳng
   - Chạy migrator tường minh
   - Báo lỗi và yêu cầu người nâng cấp
3. Cấm âm thầm bỏ qua trường khi schema không tương thích
4. Hợp đồng chuyển tiếp từ `StorySystemDict` ở phase 1 cũng phải ghi tường minh số phiên bản, không mặc định "không phiên bản"

Nếu không, hợp đồng cũ sinh ở phase 1 khi vào phase 2 sẽ bị "âm thầm mất trường" hoặc "kiểm tra thất bại mà không rõ lý do" dưới mã mới.

### 7.6 Đường cơ sở JSON của hợp đồng

Spec này không phát minh lại JSON contract từ số 0, mà dùng chiến lược sau:

1. phase 1 tái dùng `StorySystemDict` trong `retrofit spec` làm cấu trúc cơ sở
2. phase 2 mở rộng ở vòng ngoài thành năm loại hợp đồng `MASTER / VOLUME / CHAPTER / REVIEW / ANTI_PATTERNS`

Yêu cầu trường tối thiểu như sau.

#### `MASTER_SETTING.json`

Ít nhất gồm:

- `meta`
- `genre_reasoning`
- `core_rules`
- `anti_patterns`
- `system_constraints`
- `contracts`
- `overrides`

#### `VOLUME_BRIEF.json`

Ít nhất gồm:

- `meta`
- `volume_goal`
- `selected_tropes`
- `selected_pacing`
- `selected_scenes`
- `anti_patterns`
- `system_constraints`
- `overrides`

#### `CHAPTER_BRIEF.json`

Ít nhất gồm:

- `meta`
- `chapter_goal`
- `scene_strategy`
- `hook_strategy`
- `must_cover`
- `anti_patterns`
- `system_constraints`
- `overrides`

`system_constraints` và `anti_patterns` ở đây bắt buộc phân biệt:

- `anti_patterns`: điều bị cấm rõ ràng
- `system_constraints`: ranh giới năng lực, quy tắc thế giới, giới hạn số liệu

Một tiêu chí thực dụng là:

- Vi phạm xong khiến độc giả thấy ngay "có độc, sập, hạ trí tuệ" thì xếp vào `anti_patterns`
- Vi phạm xong gây vỡ tính tự nhất quán của thiết lập, lỗ hổng logic hoặc mất cân bằng số liệu trước thì xếp vào `system_constraints`

Ví dụ:

- `Bàn tay vàng mỗi ngày chỉ dùng được ba lần` thuộc `system_constraints`
- `Môtíp tát mặt chỉ đứng được nhờ ép phản diện hạ trí tuệ` thuộc `anti_patterns`

#### `REVIEW_CONTRACT.json`

Ít nhất gồm:

- `meta`
- `must_check`
- `blocking_rules`
- `genre_specific_risks`
- `anti_patterns`
- `system_constraints`
- `review_thresholds`
- `overrides`

Trong đó:

- `must_check`: hạng mục thẩm định mà chương/quyển này bắt buộc kiểm trọng điểm
- `blocking_rules`: quy tắc trúng là chặn ngay
- `genre_specific_risks`: điểm rủi ro cao riêng của thể loại
- `review_thresholds`: ngưỡng đạt tối thiểu của từng chiều hoặc điều kiện blocking

### 7.6.1 Ánh xạ từ `StorySystemDict` sang họ hợp đồng

Để tránh mơ hồ khi chuyển từ `StorySystemDict` ở phase 1 sang họ hợp đồng ở phase 2, ở đây đưa ánh xạ tối thiểu.

| Trường `StorySystemDict` | Vị trí đích ở phase 2 | Giải thích |
|------|------|------|
| `meta` | `MASTER_SETTING.meta` | Siêu thông tin như nguồn sinh, từ truy vấn, dấu thời gian |
| `route` | `MASTER_SETTING.genre_reasoning` | Định tuyến thể loại, thể loại ứng viên, căn cứ trúng |
| `master_constraints` | `MASTER_SETTING.core_rules` + `MASTER_SETTING.system_constraints` | Tông truyện, ranh giới thế giới, ràng buộc cứng tách vào quy tắc cốt lõi và ranh giới hệ thống |
| `base_context` | `MASTER_SETTING.contracts.base_context_seed` | Kết quả trúng bảng cơ bản làm ngữ cảnh hạt giống cấp toàn truyện |
| `dynamic_context` | `VOLUME_BRIEF.selected_*` + `CHAPTER_BRIEF.scene_strategy / hook_strategy / must_cover` | phase 2 tách "ngữ cảnh động" thành lựa chọn cấp quyển và yêu cầu thực thi cấp chương |
| `anti_patterns` | `anti_patterns` trong từng cấp hợp đồng + `anti_patterns.json` phái sinh | Độc điểm cấp mục và cấp thể loại vào từng hợp đồng, rồi sinh góc nhìn tổng hợp lúc chạy |
| `override_policy` | `MASTER_SETTING.contracts.override_policy` | Quy tắc ghi đè trường và policy mặc định |
| `source_trace` | `meta.source_trace` của từng hợp đồng hoặc vùng kiểm toán | Thông tin gỡ lỗi, kiểm toán và truy vết |

Tác dụng của bảng ánh xạ này không phải đóng băng tên trường cuối cùng, mà nêu rõ:

- Kết quả tổng hợp phẳng của phase 1 sẽ không biến mất ngay
- Nó sẽ được tách và lắng xuống họ hợp đồng mịn hơn
- Khi thực hiện không được dựa vào "đoán ngữ nghĩa" để quyết trường thuộc về đâu

---

## 8. Thiết kế Persistence Layer

### 8.1 Quy chuẩn thư mục

Lập dưới thư mục gốc dự án truyện thật `PROJECT_ROOT`:

```text
PROJECT_ROOT/
├── .webnovel/
└── .story-system/
    ├── MASTER_SETTING.md
    ├── MASTER_SETTING.json
    ├── anti_patterns.md
    ├── anti_patterns.json
    ├── volumes/
    │   ├── volume_001.md
    │   ├── volume_001.json
    │   └── ...
    └── chapters/
        ├── chapter_001.md
        ├── chapter_001.json
        └── ...
```

Quy tắc bổ sung:

- `*.json` là nguồn sự thật của hợp đồng
- `*.md` là sản phẩm kết xuất
- Bộ kết xuất phải hỗ trợ "dựng lại toàn bộ Markdown từ JSON"
- skills/agents mặc định xuất phát từ `WORKSPACE_ROOT`, nhưng phải phân giải thống nhất ra `PROJECT_ROOT` thật rồi mới đọc ghi `.story-system/`

### 8.1.1 Quan hệ giữa tệp `ANTI_PATTERNS` độc lập và hợp đồng các cấp

Ở đây bắt buộc tránh hai nguồn chân lý:

1. Trường `anti_patterns` của riêng `MASTER_SETTING / VOLUME_BRIEF / CHAPTER_BRIEF` mới là **nguồn sự thật phân tầng**
2. `anti_patterns.json` ở gốc `.story-system/` là **góc nhìn tổng hợp phái sinh**
3. `anti_patterns.md` chỉ kết xuất từ `anti_patterns.json`

Tức là:

- `MASTER_SETTING.json.anti_patterns` lo lằn ranh đỏ cấp toàn truyện
- `VOLUME_BRIEF.json.anti_patterns` lo lằn ranh đỏ bổ sung cấp quyển
- `CHAPTER_BRIEF.json.anti_patterns` lo lằn ranh đỏ bổ sung cấp chương
- `anti_patterns.json` lo gộp lằn ranh đỏ của "các tầng hiện nhìn thấy" thành góc nhìn phẳng thân thiện với runtime/kiểm toán

Nếu có xung đột, lấy trường phân tầng trong hợp đồng các cấp làm chuẩn, `anti_patterns.json` bắt buộc tính lại, không được ngược lại thành nguồn sự thật.

### 8.1.2 Ràng buộc đặt tên và quản lý phiên bản

Quy chuẩn đặt tên tệp:

- Tệp quyển thống nhất dùng số đệm 0: `volume_001.json`
- Tệp chương thống nhất dùng số đệm 0: `chapter_001.json`
- Tiêu đề cho người đọc đặt trong `meta.title`, không viết vào tên tệp

Đề nghị quản lý phiên bản:

- `.story-system/*.json` và tệp Markdown chính kết xuất tương ứng mặc định nên được git theo dõi
- Chúng là hợp đồng cấp dự án, không phải bộ đệm tạm
- Chỉ các diff gỡ lỗi, health report, ảnh chụp kiểm toán tạm mới được đưa vào `.gitignore`

### 8.2 Quy tắc ghi đè

Thứ tự ưu tiên ghi đè cố định là:

1. `chapter_xxx`
2. `volume_xxx`
3. `MASTER_SETTING`

Nhưng ghi đè không phải "thay thế âm thầm", mà phải ghi tường minh hành vi ghi đè.

### 8.2.1 Ma trận ghi đè ba tầng

Quan hệ ghi đè của `Master / Volume / Chapter` phải phân biệt theo loại trường, không thống nhất "tầng dưới ghi đè tầng trên".

| Loại trường | Master -> Volume | Volume -> Chapter | Giải thích |
|------|------|------|------|
| `locked` | Mặc định không được ghi đè trực tiếp | Mặc định không được ghi đè trực tiếp | Có được vượt qua bằng `amend-*` không tùy `lock_policy` |
| `append_only` | Được thêm, không được xóa | Được thêm, không được xóa | Giá trị cuối là phép hợp |
| `override_allowed` | Được ghi đè, cần ghi reason | Được ghi đè, cần ghi reason | Giá trị cuối lấy tầng gần nhất |

Quy tắc bổ sung:

1. `Master.locked` có hiệu lực với cả `Volume / Chapter`
2. `Volume.locked` chỉ ràng buộc các `Chapter` thuộc quyển đó
3. `Chapter` không được trực tiếp "mở khóa" trường tầng trên đã khóa
4. Giá trị cuối của trường `append_only` luôn là kết quả gộp `Master + Volume + Chapter`
5. Giá trị cuối của trường `override_allowed` lấy tầng gần nhất, nhưng bắt buộc giữ override ledger

### 8.2.1.1 `lock_policy`

Để tránh khóa chết cả "cú lật hợp lý" trong sáng tác, mọi trường `locked` đều phải kèm thêm một `lock_policy`:

1. `system_locked`
2. `user_locked`
3. `story_locked`

Ý nghĩa như sau:

- `system_locked`: schema hệ thống, ràng buộc vận hành cơ bản, hợp đồng hạ nguồn không được sửa
- `user_locked`: ràng buộc cứng người dùng đưa ra rõ ràng, runtime không được tự sửa, chỉ được sửa ở thượng nguồn sau khi người dùng xác nhận tường minh
- `story_locked`: thiết lập ổn định cốt lõi của hệ thống truyện hiện tại, `Volume / Chapter` không được ghi đè trực tiếp, nhưng cho phép viết lại ở thượng nguồn qua `amend-master / amend-volume proposal + người xác nhận`

Tức là:

- `locked` vẫn tồn tại
- Nhưng không phải `locked` nào cũng cùng cường độ
- Lối ra thật sự cho phép cốt truyện đảo chiều là "đưa đề nghị sửa trước, rồi sửa hợp đồng tầng trên", không phải để `Chapter` phá khóa trực tiếp

### 8.2.2 Ghi nhận ghi đè khi xung đột

Khi `chapter_xxx` hoặc `volume_xxx` xung đột với hợp đồng tầng trên, bộ sinh phải tạo nhãn override tường minh, không chỉ giữ giá trị cuối.

Tầng Markdown đề nghị dùng định dạng tương tự:

- `Nhịp chương này: [Override từ MASTER: nóng chậm tích thế -> bùng nổ cực hạn]`
- `Môtíp chương này: [Override từ VOLUME: thăm dò đối đầu -> tát mặt tại chỗ]`

Tầng JSON ít nhất phải ghi:

- `field`
- `base_value`
- `override_value`
- `source_level`
- `reason`

Mục đích không phải cho người ngắm, mà để mô hình và script về sau biết rõ:

- Ở đây đã xảy ra chuyển trạng thái
- Đây là ghi đè có kiểm soát, không phải trôi dạt ngẫu nhiên

### 8.2.3 Ranh giới tiêu dùng Override Ledger

override ledger bắt buộc giữ, nhưng mặc định không nên chèn nguyên gói vào prompt viết.

Đề nghị chia hai chế độ tiêu dùng:

1. `audit/debug mode`
2. `runtime prompt mode`

#### audit/debug mode

Cho phép đọc sổ cái đầy đủ, dùng cho:

- Kiểm toán trên dashboard
- Diff hợp đồng
- Kiểm tra sức khỏe
- Tra soát sự cố

#### runtime prompt mode

Chỉ nên phơi bày:

- Giá trị có hiệu lực cuối cùng của trường hiện tại
- Tóm tắt override liên quan trực tiếp chương / quyển này
- Câu ngắn nêu lý do ghi đè cần thiết

Mặc định cấm:

- Nhét thẳng toàn bộ override ledger lịch sử vào prompt `webnovel-write`
- Chèn đi chèn lại bản ghi ghi đè của mấy chục chương trước vào ngữ cảnh chương hiện tại

Lý do rất đơn giản:

- Việc này lãng phí token
- Tạo nhiễu
- Khiến mô hình chú ý "giải thích lịch sử" hơn là "ràng buộc thực thi hiện tại"

### 8.2.4 Trường lý do ghi đè

Mọi trường `override_allowed` khi bị ghi đè đều nên cố gắng kèm `reason`.

Nhãn lý do đề nghị:

- `ARC_ESCALATION`
- `CHAPTER_PAYOFF`
- `TWIST_REQUIREMENT`
- `POV_SWITCH`
- `CONFLICT_INTENSIFICATION`

Các nhãn này là giá trị đề nghị, không phải enum đóng.

Định dạng cho phép:

- `reason_tag + free_text`
- `free_text` thuần

Ghi đè không có lý do thì chỉ được coi là ghi đè độ tin cậy thấp.

### 8.3 Loại trường

Trường bắt buộc gắn nhãn một trong ba loại:

1. `locked`
2. `append_only`
3. `override_allowed`

Ví dụ:

- `Quy tắc thế giới`: `locked`
- `Độc điểm toàn cục`: `append_only`
- `Chiến lược môtíp của chương này`: `override_allowed`

Không có quy tắc cấp trường này, việc ghi đè cục bộ về sau sẽ mất kiểm soát.

Quy tắc bổ sung:

- Nếu trường là `locked` thì phải đồng thời khai báo `lock_policy`
- Khi chưa khai báo `lock_policy`, mặc định xử lý như `story_locked`, không cho nới lỏng âm thầm

Với trường `append_only` còn nên bổ sung một quy tắc:

- Cho phép thêm
- Không cho phép xóa ràng buộc tầng trên đã có

Đặc biệt là:

- `anti_patterns`
- `Giới hạn quy tắc thế giới`
- `Ranh giới bàn tay vàng`

Những trường này một khi tầng dưới xóa được nội dung tầng trên thì hệ hợp đồng sẽ mất độ cứng.

Ngoài ra bắt buộc nêu rõ chiến lược khử trùng của phase 1:

1. `append_only` mặc định **không tự gộp ở cấp ngữ nghĩa**
2. Với danh sách chuỗi, khóa khử trùng là văn bản sau chuẩn hóa:
   - Bỏ khoảng trắng đầu cuối
   - Gập khoảng trắng liên tiếp
   - Thống nhất các khác biệt dấu ngăn cách toàn góc/nửa góc thường gặp
3. Với đối tượng có cấu trúc, khóa khử trùng phải định nghĩa tường minh; chưa định nghĩa thì giữ lại và đánh dấu chờ kiểm toán
4. Với `anti_patterns`:
   - Văn bản giống hệt thì khử trùng
   - Văn bản khác nhau nhưng nghĩa gần nhau thì phase 1 mặc định **giữ cả hai**
   - Nếu tầng trên và tầng dưới chỉ khác ngưỡng số (như 300 chữ vs 200 chữ) thì không được âm thầm xóa bản nghiêm hơn

Tức là chiến lược của phase 1 là:

- Thà giữ mục chồng lấn
- Không được âm thầm làm yếu lằn ranh đỏ tầng trên
- Khử trùng ngữ nghĩa mạnh tay hơn để lại cho quy tắc tường minh hoặc kiểm toán bằng người về sau

### 8.4 Cửa lưu bền

**Cửa vào ổn định** mà skill / agent / hệ test nhìn thấy phải treo dưới CLI thống nhất `webnovel.py` hiện có, không đưa thẳng cửa song song thứ hai vào mạch chính.

CLI trạng thái lý tưởng phải hỗ trợ:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system generate-master --genre "tu tiên dòng từ hôn"
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system generate-volume --title "quyển đấu giá hội"
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system generate-chapter --query "tát mặt ở phiên đấu giá"
```

Nếu giữ `story_system/cli.py` thì nó cũng chỉ được làm:

- Cửa gỡ lỗi cục bộ lúc phát triển
- Cửa đóng gói nội bộ

chứ không được thành lệnh bên ngoài mà skill/prompt phụ thuộc trực tiếp.

Lý do:

- Dự án hiện đã có CLI thống nhất, phân giải project_root, workspace pointer, registry, kiểm tra toàn vẹn prompt
- Nếu story system dựng thêm một bộ CLI bên ngoài thì skills, tests, dashboard, tài liệu sẽ rẽ nhánh ngay
- Vì vậy đối ngoại chỉ giữ một cửa ổn định `webnovel.py story-system ...`

Quy tắc bổ sung khi thiết kế tham số:

- Ưu tiên tham số có tên, không dựa vào tham số vị trí có khoảng trắng
- Như vậy giảm được khác biệt escape giữa PowerShell / Bash / zsh
- Lệnh ví dụ phơi bày cho skill cũng phải theo ràng buộc này

Ngoài ra bắt buộc chừa sẵn cửa sửa hợp đồng tường minh:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system amend-master --event "nhân vật chính có bàn tay vàng cốt lõi thứ hai"
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system amend-volume --volume 2 --event "quan hệ phe phái đảo chiều"
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system refresh-chapter --chapter 15
```

Trách nhiệm của loại lệnh này không phải "tính lại tùy tiện", mà là:

1. Đọc hợp đồng hiện tại
2. Đọc sự kiện trọng đại lúc chạy
3. Chỉ sửa có kiểm soát trên trường được phép thay đổi
4. Ghi lý do sửa và thời gian sửa

### 8.4.1 Tính lũy đẳng và chiến lược ghi đè

Lệnh sinh và sửa hợp đồng bắt buộc theo quy tắc lũy đẳng.

#### `generate-*`

1. Nếu hợp đồng đích chưa có: tạo
2. Nếu hợp đồng đích đã có và dấu vân tay đầu vào giống nhau: trả thẳng hợp đồng hiện có, không ghi đè lặp
3. Nếu hợp đồng đích đã có và dấu vân tay đầu vào khác nhau: mặc định từ chối ghi đè âm thầm, và gợi ý dùng:
   - `amend-*`
   - Hoặc `--force-rebuild` tường minh

Tức là:

- `generate-master` không phải "ghi đè vô hạn lần"
- Nó là "sinh lần đầu + đầu vào giống nhau thì trả về lũy đẳng"

#### `amend-*`

- Là **cửa sửa đổi ngữ nghĩa** của hợp đồng
- Dùng để thêm hoặc sửa trường có kiểm soát trên nền hợp đồng đã có
- Không được giả dạng thành sinh lại

#### `--force-rebuild`

- Thuộc loại sinh lại có tính phá hủy, tường minh
- Bắt buộc bên gọi chủ động khai báo
- Trước khi chạy phải sao lưu JSON cũ hoặc ghi vào ảnh chụp lịch sử

### 8.4.2 Ràng buộc đồng thời ở phase 1

phase 1 không nên giả định `.story-system/*.json` đã có năng lực gộp đồng thời nhiều bên ghi phức tạp.

Vì vậy yêu cầu tối thiểu là:

1. `generate-* / amend-* / refresh-*` trên cùng một tệp đích phải chạy tuần tự
2. Hiện thực nên dùng khóa tệp hoặc cơ chế loại trừ tương đương
3. Nếu đích đang bị tiến trình khác giữ khóa ghi thì trả lỗi `BUSY / RETRY` tường minh, không ghi tiếp
4. Chiến lược gộp nhiều bên ghi thật sự để tới day 2+ thiết kế riêng

---

## 9. Thiết kế Skill Runtime Layer

### 9.1 Nguyên tắc chung

skill chỉ lo thực thi, không lo ráp hệ thống.

### 9.2 `webnovel-init`

Trách nhiệm nên gom thành:

1. Hiểu ý định mở truyện
2. Gọi `generate-master`
3. Ghi `.story-system/MASTER_SETTING.json` trước
4. Rồi kết xuất `.story-system/MASTER_SETTING.md`
5. Cuối cùng ghi kết quả vào khung bộ thiết lập

### 9.3 `webnovel-plan`

Trách nhiệm nên gom thành:

1. Đọc `MASTER_SETTING`
2. Gọi `generate-volume`
3. Gọi `generate-chapter`
4. Cho ra dàn ý quyển, dàn ý chương, dòng thời gian

Nếu giai đoạn quy hoạch phát hiện các sự kiện sau thì được phép đề xuất `amend-master / amend-volume`:

- Hình thành phe cốt lõi mới
- Quy tắc thế giới thêm giới hạn cứng
- Ranh giới bàn tay vàng mở rộng rõ rệt
- Cam kết thể loại lệch mang tính cấu trúc

Quy trình mặc định phải là:

1. plan skill nhận ra "có thể cần sửa"
2. Gọi `contract-auditor / diff analyzer` sinh đề nghị sửa có cấu trúc
3. Xuất tóm tắt sửa cho người đọc và các trường bị ảnh hưởng
4. Người dùng xác nhận xong mới chạy `amend-master / amend-volume`

Trừ khi hệ thống cấu hình rõ chiến lược tự sửa, plan skill không được tự viết lại `MASTER`

Nó không nên tự quyết nữa:

- Đọc trước md thể loại nào
- Rồi tra csv nào
- Rồi ráp quy tắc nào

Những việc này phải do story system xử lý thống nhất.

### 9.4 `webnovel-write`

Trách nhiệm nên gom thành:

1. Đọc `chapter brief`
2. Không có thì lùi về `volume brief`
3. Rồi lùi về `master`
4. Đọc trường có hiệu lực sau quyết toán cuối cùng của tầng đó
5. Chỉ chèn tóm tắt override liên quan trực tiếp chương này
6. Rồi kết hợp runtime memory/state/context để viết chính văn

Giai đoạn viết mặc định không cho sửa trực tiếp `MASTER_SETTING`.

Chỉ khi phát hiện "sự kiện cấu trúc trọng đại" mới được qua hook tường minh để vào:

- `amend-master`
- `amend-volume`

Ví dụ sự kiện cấu trúc trọng đại:

- Nhân vật chính thêm năng lực cốt lõi giữ lâu dài
- Thế giới quan thêm quy tắc không thể đảo ngược
- Quan hệ phe phái cốt lõi lật vĩnh viễn
- Cam kết tuyến chính được nâng cấp chứ không phải lệch tạm thời

Tức là:

- Dữ kiện lúc chạy có thể thúc đẩy sửa hợp đồng
- Nhưng phải qua cửa sửa tường minh
- Không được để `MASTER` trôi dạt liên tục theo biến động từng chương

Đề nghị thêm một hook độc lập:

- `contract-auditor`

Trách nhiệm của nó không phải sửa hợp đồng, mà là:

1. So sánh dữ kiện lúc chạy hiện tại với hợp đồng tầng trên
2. Phán đoán là "lệch chương tạm thời" hay "nên nâng thành sửa hợp đồng"
3. Sinh `amend proposal`
4. Chờ người dùng xác nhận

### 9.5 `webnovel-review`

Trách nhiệm nên gom thành:

1. Đọc `review contract`
2. Đọc `anti_patterns`
3. Thẩm định có cấu trúc theo hợp đồng
4. Ghi ngược kết quả vào review/index/state

---

## 10. Phương án tiếp nhận chuỗi dữ liệu vốn có

Đây là một trong những phần then chốt nhất của spec này: không vứt bỏ chuỗi dữ liệu cũ, mà định vị lại.

### 10.1 `references/csv/`

Định vị mới:

- Tầng tri thức chính
- Tầng quy tắc chính
- Tầng tìm kiếm chính

### 10.2 `references/*.md`

Định vị mới:

- Tầng phương pháp luận
- Tầng quy chuẩn quy trình
- Tầng quy tắc thẩm định
- Ở giai đoạn CSV chưa đủ phủ, vẫn làm nguồn tri thức hoạt động của thời kỳ chuyển tiếp

### 10.3 `templates/genres/*.md`

Định vị mới:

- Hạ thành "tầng mẫu ví dụ"
- Dùng được làm tham khảo cho người và bản nháp khởi tạo
- Khi route table chưa đủ phủ, vẫn làm nguồn thể loại bổ sung

### 10.4 `templates/output/*.md`

Định vị mới:

- Nâng thành nguồn mẫu kết xuất của story-system

### 10.5 `scripts/reference_search.py`

Định vị mới:

- Primitive tầng dưới
- Lõi tìm kiếm CSV tái dùng được
- Không còn làm cửa chính của skill

### 10.6 `scripts/data_modules/context_manager.py`

Định vị mới:

- Bộ lắp ngữ cảnh lúc chạy
- Tiêu dùng `story-system contract + memory/state/index`
- Không còn lo "sinh hệ thống truyện toàn cục"

Lộ trình tiến hóa phải là:

1. phase 1 giữ `context_manager`, không viết lại từ đất bằng
2. phase 1 để nó ưu tiên tiêu dùng contract, đồng thời tiếp tục tổng hợp state / summaries / reader_signal / plot_structure
3. phase 2 rút dần logic chồng lấn với "sinh hệ thống toàn cục" sang `story_system`
4. phase 3 mới gom `context_manager` thành bộ lắp ngữ cảnh lúc chạy thuần túy

Tức là:

- Không phải bỏ ngay
- Mà nối vào trước, rồi rút ra, rồi gom lại

### 10.6.1 Cửa chèn Contract

Từ Day 2 trở đi, `context_manager` phải có cửa chèn contract rõ ràng, không chỉ nói "ưu tiên hợp đồng" ở tầng tài liệu.

Yêu cầu tối thiểu:

1. `_build_pack()` đọc các hợp đồng chương hiện tại nhìn thấy trong `.story-system/`
2. Trong pack thêm section tường minh, ví dụ `story_contract`
3. `story_contract` ưu tiên cao hơn tóm tắt `genre_profile` cũ và kết quả ráp tạm toàn cục
4. Nếu thiếu hợp đồng thì lùi về chuỗi lắp ráp `genre_profile + global + reader_signal` hiện có

Thứ tự đề nghị:

1. `chapter contract`
2. `volume contract`
3. `master contract`
4. `genre_profile / global / references` hiện có

Nói cách khác, contract-first phải thành thứ tự lắp pack thật, không dừng ở văn bản skill.

### 10.6.2 `genre_aliases.py` / `genre_profile_builder.py` / `genre-profiles.md`

Các module và tài liệu này không phải "gánh nặng cũ", mà là nguồn hạt giống quan trọng trước khi xây route table.

Định vị mới:

- `genre_aliases.py`: tiếp tục làm nguồn đang dùng của từ điển chuẩn hóa thể loại
- `genre_profile_builder.py`: tiếp tục làm nguồn đang dùng của hints thể loại kết hợp
- `genre-profiles.md`: trong phase 1 / phase 2 tiếp tục làm nguồn tham khảo thể loại có cấu trúc

Cách rút lui của chúng không nên là "hạ cấp một nhát", mà nên là:

1. Người chuyển tay các trường ổn định trong đó vào `Suy-luận-thể-loại-và-tông-truyện.csv` trước
2. Rồi để `story_system` ưu tiên đọc CSV, thiếu thì lùi về md
3. Chỉ khi độ phủ CSV đạt ngưỡng, `genre-profiles.md` mới hạ từ nguồn chính thành nguồn tham khảo

### 10.6.3 Thứ tự ưu tiên nguồn sự thật thể loại trong thời kỳ chuyển tiếp

Trong phase 1 / phase 2, thông tin thể loại không được có "hai nguồn sự thật ngang hàng".

Thứ tự ưu tiên bắt buộc cố định là:

1. contract trong `.story-system`
2. `Suy-luận-thể-loại-và-tông-truyện.csv`
3. `genre-profiles.md`
4. `templates/genres/*.md`

Ràng buộc:

- Một khi contract đã có, `context_manager` không được tự xuất kết luận thể loại mâu thuẫn với contract
- `genre-profiles.md` trong thời kỳ chuyển tiếp chỉ được làm nguồn lùi hoặc nguồn giải thích bổ sung
- `templates/genres/*.md` trong thời kỳ chuyển tiếp chỉ được làm ví dụ/nguồn thể loại bổ sung

Nếu không sẽ xuất hiện:

- contract nói A
- context pack vẫn nhét B
- skill cuối cùng lại trộn dùng C

Việc này phá thẳng mục tiêu contract-first

### 10.7 `state.json`

Định vị mới:

- Máy trạng thái của quá trình viết
- Trạng thái hiện tại của nhân vật
- Trạng thái đẩy tiến chương

Nó không phải trung tâm tổng thiết lập của truyện.

### 10.8 `index.db / vectors / bm25`

Định vị mới:

- Tầng bằng chứng tìm kiếm lúc chạy
- Tầng truy vết dữ kiện cốt truyện
- Không phải tầng tri thức quy tắc

### 10.9 `memory_contract / orchestrator / summaries`

Định vị mới:

- Tầng trí nhớ dài hạn
- Tầng dữ kiện đã xảy ra
- Tầng theo dõi phục bút và thu hồi

Quan hệ giữa tầng này và CSV phải là:

- `CSV` cho quy tắc
- `memory` cho dữ kiện
- `story_system` lo ráp quy tắc và dữ kiện cùng vào hợp đồng

### 10.9.1 Tiêu chuẩn dùng được tối thiểu của Memory

Hệ thống hợp đồng trạng thái lý tưởng không được giả định mọi module con của memory đã hoàn thiện ở mức công nghiệp.

Tiêu chuẩn đầu vào dữ kiện tối thiểu của phase 1 phải là:

1. `state.json`
2. Tóm tắt các chương gần nhất
3. Thực thể, quan hệ, thay đổi trạng thái đọc trực tiếp được trong `index.db`

`MemoryOrchestrator` có thể làm phần tăng cường, nhưng không phải phụ thuộc cứng của phase 1.

Nếu một số thành phần của hệ con memory không dùng được, chiến lược hạ cấp của hệ thống hợp đồng phải là:

- Tiếp tục sinh hợp đồng quy tắc
- Với hợp đồng dữ kiện, hạ thành "state + summaries + index facts"
- Không để trạng thái bán thành phẩm của memory chặn `generate-master / generate-volume`

### 10.10 Phân chia giai đoạn chuyển đổi

Phần này tuy là spec trạng thái lý tưởng, cũng cần đưa tiêu chuẩn phán đoán chuyển đổi cơ bản nhất.

#### Thay đổi ở Day 1

- Thêm `Suy-luận-thể-loại-và-tông-truyện.csv`
- Thêm `generate-master` tối thiểu
- Giữ `reference_search.py` hiện có
- Giữ `context_manager` hiện có
- Giữ `genre-profiles.md` làm nguồn thể loại hoạt động
- skill tiếp tục chạy theo chiến lược L0/L1/L2 ở `2026-04-09`
- `story-system` tồn tại dạng module lõi trước, chưa ép phơi bày cho skill
- Nếu có CLI thì chỉ nối vào cửa thống nhất dưới dạng `webnovel.py story-system ...` trước

#### Thay đổi ở Day 2

- Đưa vào hợp đồng tầng `Volume`
- skill đổi thành "ưu tiên hợp đồng + reference cục bộ nạp khi cần"
- `genre-profiles.md` vẫn làm nguồn lùi được, không nên hạ cấp sớm
- `context_manager` chính thức chèn `story_contract`
- dashboard / preflight / health / backup bắt đầu nhận diện `.story-system`

#### Từ Day 3 trở đi

- Khi đạt ngưỡng mật độ tri thức, `templates/genres/*.md` rút dần khỏi mạch chính
- `reference_search.py` chỉ làm primitive tầng dưới
- `story_system` thành cửa hệ thống duy nhất của tầng kỹ năng

### 10.10.1 Ngưỡng chuyển theo mật độ tri thức

Trước khi thỏa các điều kiện sau, không nên hạ cấp sớm `genre-profiles.md` và `templates/genres/*.md`:

1. `Suy-luận-thể-loại-và-tông-truyện.csv` đã phủ các thể loại chính chủ lưu mà hệ thống hiện hỗ trợ
2. Các biệt danh tần suất cao trong `genre_aliases.py` tìm được đích chuẩn hóa ổn định trong route table
3. Đầu vào thể loại tiêu biểu của init / plan / write, qua kiểm chứng lấy mẫu bằng người, phần lớn sinh thẳng được kết quả dùng được từ `CSV + contract`
4. Với các họ thể loại đang hoạt động, ít nhất đã có một lượt kiểm chứng trên dự án thật, không chỉ dựa vào nhập liệu tĩnh

Nói đơn giản:

- Không phải CSV vừa xuất hiện là thay md
- Mà khi CSV đạt mật độ tri thức "tiếp nhận mạch chính ổn định" rồi mới chuyển dần

### 10.10.2 Ranh giới tiếp quản của Contract

Từ Day 2 trở đi, contract nên ưu tiên tiếp quản:

- Tông truyện của thể loại
- Lằn ranh đỏ độc điểm
- Ranh giới hệ thống toàn cục
- Mục tiêu thực thi cấp quyển / cấp chương

Tiếp tục do step-bound reference giữ:

- Kỹ thuật viết cục bộ
- Mô thức cảnh cục bộ
- Đặt tên và từ vựng
- Trau chuốt, dàn trang, anti-ai, review schema

Runtime còn phải bổ sung một điều:

- `context_manager` và `webnovel-write` mặc định đọc **hợp đồng ở trạng thái quyết toán cuối cùng**
- Override ledger đầy đủ chỉ mặc định mở ra trong debug / dashboard / health report

### 10.11 `scripts/data_modules/config.py`

`DataModulesConfig` hiện đã là cửa cấu hình thống nhất trên thực tế ở cấp dự án, phủ:

- Đường dẫn
- Tham số tìm kiếm
- Ngân sách ngữ cảnh
- Tinh chỉnh liên quan memory / index / review

`story_system` ở trạng thái lý tưởng không nên phát minh song song một cây cấu hình hoàn toàn độc lập thứ hai.

Chiến lược đề nghị:

1. phase 1 tái dùng thẳng `DataModulesConfig`
2. Cấu hình mới thống nhất dùng không gian tên `story_system_*`
3. Nếu về sau tách riêng `StorySystemConfig` thì cũng chỉ là lớp bọc mỏng hoặc góc nhìn con của `DataModulesConfig`, không tách nhà hoàn toàn

Các anti-pattern bắt buộc tránh:

- Một bộ cấu hình cho runtime dùng
- Một bộ cấu hình khác cho story system dùng
- Hai bên trùng tên trường nhưng khác ngữ nghĩa

Như vậy sẽ khiến ba chuỗi contract, context, memory lại rẽ nhánh.

### 10.12 Nối `.story-system` vào vận hành

Đã định nghĩa `.story-system` là nguồn sự thật lưu bền mới thì nó không được nằm trong điểm mù của chuỗi vận hành hiện có.

Ít nhất cần nối vào bốn loại hệ thống sau:

#### preflight

Từ Day 2 trở đi, `preflight` ít nhất phải thêm:

- `.story-system/MASTER_SETTING.md` có tồn tại không
- `.story-system/MASTER_SETTING.json` có tồn tại không
- JSON hợp đồng có đọc được không

#### dashboard / watcher

dashboard không nên chỉ lắng nghe `.webnovel/`.

Ít nhất còn phải để ý:

- `.story-system/MASTER_SETTING.*`
- `.story-system/volumes/*.json`
- `.story-system/chapters/*.json`

Nếu không, sau khi hợp đồng thay đổi frontend sẽ không làm mới.

#### health / status report

Báo cáo trạng thái không nên chỉ phủ `.webnovel/state.json` và dữ liệu runtime hiện có.

Còn phải thêm:

- Kiểm tra sự tồn tại của hợp đồng
- Kiểm tra độ mới của hợp đồng
- Tóm tắt override ledger
- Nhắc nhở sức khỏe khi contract / state xung đột rõ rệt

#### backup / fallback backup

Ở chế độ Git thường tự nhiên phủ `.story-system/`, nhưng bản sao lưu hạ cấp tại chỗ cũng bắt buộc phủ nó.

Yêu cầu tối thiểu:

- Khi Git không dùng được, fallback backup không được chỉ sao lưu `.webnovel/state.json`
- Ít nhất phải sao lưu đồng thời các tệp hợp đồng hiện tại của `.story-system/`

Nếu không, điểm khôi phục sẽ mất nguồn sự thật hệ thống mới.

---

## 11. Quyết định đi hay ở của module cũ

### 11.1 Giữ và hạ cấp

Các module sau giữ lại, nhưng hạ thành năng lực tầng dưới:

- `reference_search.py`
- `query_router.py`
- `context_manager.py`
- `genre_aliases.py`
- `genre_profile_builder.py`

Trong đó:

- Lộ trình chính xác hơn của `context_manager.py` là "giữ, cho tiến hóa rồi gom lại"
- Lộ trình chính xác hơn của `genre_aliases.py / genre_profile_builder.py` là "giữ và chuyển tri thức của chúng sang route table"

### 11.2 Giữ và định vị lại

Các thư mục sau giữ lại, nhưng trách nhiệm thay đổi:

- `references/csv/`
- `references/shared/`
- `references/outlining/`
- `templates/output/`

### 11.3 Giữ nhưng không còn làm nguồn chính

Các nội dung sau tiếp tục giữ, nhưng không còn là đầu vào chính của hệ thống:

- `references/genre-profiles.md`
- `templates/genres/*.md`

### 11.4 Các module tuyến đầu nên thêm

Trạng thái lý tưởng nên thêm:

- `story_system/engine/search_engine.py`
- `story_system/engine/reasoning_engine.py`
- `story_system/engine/aggregator.py`
- `story_system/engine/anti_pattern_engine.py`
- `story_system/engine/contract_builder.py`
- `story_system/engine/renderer.py`
- `story_system/engine/persistence.py`

---

## 12. Cơ chế Anti-Patterns thống nhất

### 12.1 Nguyên tắc thống nhất

Trạng thái lý tưởng không đòi mọi bảng cũ thống nhất tên trường ngay, nhưng đòi story system trích thống nhất.

### 12.2 Ánh xạ đề nghị

```python
ANTI_PATTERN_SOURCE_FIELDS = {
    "Suy-luận-thể-loại-và-tông-truyện": ["Điều cấm/Độc điểm"],
    "Nhân-vật-và-quan-hệ": ["Cách viết cần tránh"],
    "Điểm-sảng-và-nhịp-truyện": ["Lỗi sập nhịp thường gặp"],
    "Cách-viết-cảnh": ["Cách viết sai mẫu"],
    "Kỹ-thuật-viết": ["Lỗi thường gặp"],
    "Môtíp-tình-tiết": ["Cách viết cần tránh"],
}
```

Giải thích:

- Nếu phase 1 theo `retrofit spec` đã thêm cột `Cách viết cần tránh` cho `Môtíp-tình-tiết.csv` thì phase 2 bắt buộc tiếp tục đọc cột đó, tránh hai spec lại rẽ nhánh
- `Môtíp-tình-tiết.Biến thể phá sáo lộ` là nguồn cảm hứng biến thể, mặc định không đưa vào tổng hợp anti-pattern
- `Bàn-tay-vàng-và-thiết-lập.Ranh giới kiểm soát số liệu` thuộc `system_constraints`, không nên coi thẳng là anti-pattern
- Chỉ trường phủ định tường minh mới vào `ANTI_PATTERN_SOURCE_FIELDS`

### 12.3 Yêu cầu đầu ra

Trong mọi hợp đồng được sinh, bắt buộc có khối nổi bật:

- `## Anti-Patterns`

Khối này là lằn ranh đỏ cứng không được vượt.

---

## 13. Luồng công việc lúc chạy

### 13.1 Giai đoạn mở truyện

Đầu vào:

- `Viết một truyện dòng hacker cyberpunk`

Quy trình:

1. reasoning engine khóa thể loại chính phụ
2. Tổng hợp nhiều miền từ bảng cơ bản
3. Sinh `MASTER_SETTING`
4. Ghi vào `.story-system/`
5. Khởi tạo bộ thiết lập

### 13.2 Giai đoạn quy hoạch

Đầu vào:

- `Quy hoạch quyển một: nghịch tập ở phiên đấu giá`

Quy trình:

1. Đọc `MASTER`
2. Tổng hợp bổ sung môtíp, nhịp, cảnh, nhân vật
3. Sinh `VOLUME_BRIEF`
4. Rồi tách `CHAPTER_BRIEF`

### 13.3 Giai đoạn viết

Đầu vào:

- `Viết chương 15`

Quy trình:

1. Đọc `chapter_015`
2. Không có thì lùi về `volume`
3. Rồi lùi về `master`
4. Đọc trường có hiệu lực sau quyết toán cuối cùng của tầng đó
5. Chỉ chèn tóm tắt override liên quan trực tiếp chương này, không chèn trọn sổ cái lịch sử
6. Kết hợp state / memory / recent context để phác thảo chính văn

### 13.4 Giai đoạn thẩm định

Đầu vào:

- `Thẩm định chương 15`

Quy trình:

1. Đọc `review contract`
2. Đọc `anti_patterns`
3. Kết hợp review schema xuất vấn đề có cấu trúc

---

## 14. Chiến lược test và kiểm chứng

### 14.1 Nguyên tắc chung

Cơ sở dữ liệu CSV này không cần phương án nặng nề "mỗi điểm tri thức một test".

Test chỉ cần phủ:

1. Sinh hợp đồng có thành công không
2. Quy tắc ghi đè có đúng không
3. Trường then chốt có được ghi không
4. anti-pattern có được tổng hợp không
5. runtime có đọc được hợp đồng không

### 14.2 Các test không khuyến nghị

Không khuyến nghị:

1. Viết test cho từng mục CSV
2. Viết khẳng định cho từng điểm tri thức
3. Viết unit test máy móc cho chất lượng ngữ nghĩa của nội dung

### 14.3 Các kiểm chứng nên giữ

Đề nghị giữ:

1. smoke test trúng reasoning
2. contract schema test
3. test quy tắc ghi đè của persistence
4. test chuỗi sinh tối thiểu qua CLI

Đề nghị bổ sung thêm hai loại kiểm chứng chi phí thấp giá trị cao:

5. test dung hợp suy luận nhiều nhãn
6. test sinh override ledger
7. test nhất quán kết xuất JSON -> Markdown
8. test hành vi `locked + lock_policy`

Trọng điểm kiểm chứng không phải "điểm tri thức đúng không", mà là:

- Cấu trúc hợp đồng có ổn định không
- Độc điểm nhiều nhãn có được lấy hợp không
- Ghi đè có được ghi nhận tường minh không
- JSON có qua kiểm tra schema không

---

## 15. Ràng buộc thực hiện

### 15.1 Ràng buộc chuyển tri thức

Chuyển tri thức bắt buộc do người hoàn thành.

Cấm:

- Tự rút md thành csv
- Tự dịch rồi nhập hàng loạt vào kho
- Tự tách câu sinh mục tri thức

Cho phép:

- Người đọc tư liệu cũ
- Người chắt tóm tắt, từ khóa, từ đồng nghĩa
- Người dịch prompt tiếng Anh rồi nhập

### 15.2 Ràng buộc hiện thực kỹ thuật

Tầng kỹ thuật được viết script, CLI, bộ kết xuất, bộ tổng hợp, module lưu bền.

Cấm chuyển tri thức bằng script không có nghĩa là cấm phát triển script kỹ thuật.

---

## 16. Quyết định kiến trúc cuối cùng

Các quyết định trạng thái lý tưởng mà spec này đưa ra như sau:

1. `references/csv` nâng thành kho tri thức chính
2. `references/*.md` giữ làm tầng phương pháp luận
3. `templates/genres` hạ thành tầng mẫu ví dụ
4. `templates/output` nâng thành tầng mẫu hợp đồng
5. `reference_search.py` rút khỏi tuyến đầu, hạ thành primitive tầng dưới
6. `genre-profiles.md` rút khỏi trung tâm cấu hình cốt lõi, trách nhiệm chuyển vào dữ liệu reasoning có cấu trúc
7. `skills/webnovel-*` đổi thành "ưu tiên contract + step-bound reference cục bộ nạp khi cần"
8. `state / index / memory` tiếp tục giữ, làm tầng dữ kiện và bằng chứng lúc chạy
9. `story_system` đối ngoại chỉ phơi bày cửa ổn định qua CLI thống nhất `webnovel.py story-system ...`
10. `.story-system` bắt buộc nối vào preflight / dashboard / health / backup, không được thành điểm mù vận hành
11. `.story-system/*.json` là nguồn chân lý duy nhất, `*.md` chỉ là sản phẩm kết xuất chỉ đọc
12. reasoning engine dùng `L0 / L1 / L2`, định tuyến tất định làm nền đỡ, LLM lo dung hợp ngữ nghĩa khi độ tin cậy thấp
13. Trường `locked` bắt buộc kèm `lock_policy`, thay đổi thiết lập cốt lõi cấp cốt truyện chỉ được đi `amend proposal + người dùng xác nhận`

---

## 17. Lời kết

Điều lần tái cấu trúc này thật sự phải hoàn thành không phải "tra tài liệu tham khảo chính xác hơn một chút".

Mục tiêu thật sự là:

- Không để mô hình mỗi chương lại tạm ráp thế giới từ tư liệu rời
- Mà lập trước một hệ thống truyện ổn định
- Rồi để quy hoạch, viết, thẩm định đều phục tùng hệ thống này một cách máy móc

Đây chính là bước nhảy then chốt để `webnovel-writer` nâng từ "công cụ tìm kiếm rời rạc" thành "nền tảng viết thông minh cấp hệ thống".
