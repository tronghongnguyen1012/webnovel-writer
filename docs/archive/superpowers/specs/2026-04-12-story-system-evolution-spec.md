# Spec tiến hóa dần của Story System trong Webnovel Writer

> **Ngày**: 2026-04-12
> **Trạng thái**: bản thảo v1
> **Định vị**: spec gom kiến trúc superpowers dựa trên trạng thái thật của hệ thống hiện tại

---

## 1. Định vị tài liệu

### 1.1 Spec này giải quyết vấn đề gì

[`current-system-diagnosis.md`](../../architecture/current-system-diagnosis.md) đã chỉ rõ: vấn đề chính của hệ thống hiện tại không phải năng lực mô hình chưa đủ, mà là:

1. Nguồn chân lý phân tán
2. Thiếu hợp đồng truyện thống nhất
3. Thiếu mạch chính nộp chương thống nhất
4. Việc lắp ngữ cảnh và ghi ngược dữ liệu đều có khiếm khuyết cấu trúc

Nhưng báo cáo chẩn đoán chỉ trả lời "chỗ nào có vấn đề", chưa trả lời "tiến hóa ổn định từ hệ thống hiện tại sang hệ thống mới thế nào".

Spec này bổ sung đúng tầng ở giữa:

- Không viết lại lịch sử dự án hiện có
- Không giả vờ hệ thống hiện tại chưa có gì
- Không lấy thẳng bản thiết kế lý tưởng làm phương án thực hiện
- Mà định nghĩa một lộ trình tiến hóa **xuất phát từ hiện trạng, gom dần thành mạch chính Story Contract**

### 1.2 Quan hệ với các tài liệu khác

Quan hệ của tài liệu này với các tài liệu hiện có như sau:

- [`current-system-diagnosis.md`](../../architecture/current-system-diagnosis.md)
  - Phụ trách chẩn đoán vấn đề cấu trúc của hệ thống hiện tại
- [`2026-04-12-story-system-pro-max-retrofit-spec.md`](./2026-04-12-story-system-pro-max-retrofit-spec.md)
  - Phụ trách hướng cải tạo dè dặt
- [`2026-04-12-webnovel-story-intelligence-system-spec.md`](./2026-04-12-webnovel-story-intelligence-system-spec.md)
  - Phụ trách kiến trúc mục tiêu ở trạng thái lý tưởng

Định vị của spec này là:

- **Chiếc cầu giữa ba tài liệu trên**
- Nối chẩn đoán, retrofit và trạng thái lý tưởng bằng cách "đường cơ sở hiện trạng -> gom theo giai đoạn -> hệ thống hợp đồng cuối cùng"

### 1.2.1 Ranh giới với diagnosis / retrofit / ideal spec

Để tài liệu này không đánh nhau với hai spec story system còn lại, ở đây nêu rõ ranh giới:

#### `current-system-diagnosis`

Phụ trách trả lời:

- Rốt cuộc hệ thống hiện tại khiếm khuyết cấu trúc ở đâu
- Vấn đề nào là vấn đề thật
- Chỗ nào thật ra đã có đế bán thành phẩm

Nó không phụ trách đưa ra lộ trình thực hiện tiến hóa.

#### `retrofit spec`

Phụ trách trả lời:

- Làm sao bổ sung `story_system` tối thiểu dùng được mà cố gắng không phá mạch chính hiện có

Nó thiên về:

- phase 1
- Triển khai dè dặt
- Xâm lấn tối thiểu

#### `Spec trạng thái lý tưởng`

Phụ trách trả lời:

- Nếu không xét nguyên tắc thay đổi tối thiểu, kiến trúc tốt nhất cuối cùng phải trông thế nào

Nó thiên về:

- Từ phase 2 về sau
- Mục tiêu cuối cùng
- Hệ thống hợp đồng đầy đủ

#### Spec này

Phụ trách trả lời:

- Làm sao xuất phát từ hiện trạng thật, gom dần các trung tâm bán thành phẩm thành mạch chính hợp đồng
- Chuỗi cũ nào nối vào trước, chuỗi nào hạ cấp sau, chuỗi nào thay thế cuối cùng

Nói cách khác:

- Tài liệu chẩn đoán định nghĩa vấn đề
- retrofit spec định nghĩa cách vá dè dặt
- Spec trạng thái lý tưởng định nghĩa mục tiêu chung cuộc
- **Spec này định nghĩa con đường đi dần từ hiện trạng tới chung cuộc**

### 1.3 Kết luận một câu

Hệ thống hiện tại không phải loại vấn đề "đập đi làm lại", mà là loại "nhiều trung tâm bán thành phẩm cần gom thành một mạch chính".

Vì vậy chiến lược tối ưu không phải:

- Chồng thêm một script mới
- Thêm một lớp vá prompt
- Thêm vài quy tắc ngân sách cho `context_manager`

Mà là lập:

- **Tầng hợp đồng truyện thống nhất**
- **Mạch chính nộp chương thống nhất**
- **Sổ cái ghi đè thống nhất**
- **Mạch chính sự kiện thống nhất**

Rồi hạ cấp tất cả `state / index / summary / memory / RAG` thành tầng projection sau khi nộp hợp đồng.

---

## 2. Đường cơ sở hiện tại

### 2.1 Các trung tâm bán thành phẩm hệ thống hiện đã có

Theo chẩn đoán hiện trạng, hệ thống hiện tại không hoàn toàn thiếu cấu trúc, mà đã có các đế tái dùng được sau:

1. `context_manager + context_ranker`
   - Đã làm được tổng hợp ngữ cảnh, kiểm soát ngân sách, xếp ưu tiên
2. `genre_aliases.py + genre_profile_builder.py + genre-profiles.md`
   - Đã làm được chuẩn hóa thể loại, sinh hints thể loại, dựng chân dung thể loại
3. `reference_search.py + references/csv`
   - Đã làm được tìm kiếm mục và chấm điểm nhẹ
4. `state_manager`
   - Đã làm được ghi ngược trạng thái có cấu trúc, và gánh việc đồng bộ ghi đôi `state.json + SQLite`
5. `index.db`
   - Đã chở các dữ kiện có cấu trúc như thực thể, quan hệ, sự kiện, chỉ mục
6. `memory writer / orchestrator / summaries`
   - Đã gánh việc lắng đọng dữ kiện dài hạn và tóm tắt chương
7. `override_contracts`
   - Đã có cơ chế sơ khai của "bản ghi vi phạm"

### 2.2 Phần thiếu căn bản nhất của hệ thống hiện tại

Thứ thật sự thiếu không phải một module nào, mà là bốn năng lực mạch chính:

1. **Nguồn chân lý truyện thống nhất**
   - Hiện chưa có họ hợp đồng `MASTER / VOLUME / CHAPTER` làm nguồn chân lý duy nhất
2. **Mạch chính nộp chương thống nhất**
   - Việc ghi ngược trạng thái sau khi viết vẫn rải nhiều chỗ, không phải một lần nộp chương rồi phân phối nhiều projection
3. **Sổ cái tiến hóa thiết lập thống nhất**
   - Hiện chỉ có override sơ khai cho nợ sức hút đọc tiếp, chưa có sổ cái tiến hóa thiết lập toàn cục
4. **Mạch chính sự kiện thống nhất**
   - Hiện đã có nhiều dấu vết sự kiện Delta, nhưng chưa có canonical event log

### 2.3 Phán đoán tiến hóa

Điều này nghĩa là tiến hóa không thể làm theo kiểu "thêm một module lớn, chuỗi cũ tạm mặc kệ".

Bắt buộc tuân thủ:

1. Lập hợp đồng thống nhất trước
2. Rồi để runtime tiêu dùng hợp đồng
3. Rồi biến việc nộp chương thành mạch chính
4. Cuối cùng hạ cấp chuỗi cũ thành projection và nguồn lùi

Nếu đảo thứ tự, hệ thống chỉ có thêm một trung tâm song song, chứ không gom gọn hơn.

---

## 3. Mục tiêu và phi mục tiêu thiết kế

### 3.1 Mục tiêu

Spec tiến hóa này đạt 8 mục tiêu:

1. Lập hệ hợp đồng truyện thống nhất dựa trên hệ thống hiện tại
2. Lập thứ tự lắp ngữ cảnh ưu tiên hợp đồng
3. Lập đầu vào ràng buộc mạnh trước khi viết chứ không phải sau khi viết
4. Lập kiểm tra thực hiện dàn ý và review contract
5. Lập mạch chính nộp chương thống nhất
6. Lập override ledger thống nhất
7. Lập canonical event log thống nhất
8. Định vị lại các module hiện có thành khung gầm và tầng projection của hệ thống hợp đồng

### 3.2 Phi mục tiêu

Spec này nêu rõ không cam kết các điều sau:

1. Không đòi thay toàn bộ chuỗi cũ một lần
2. Không đòi bỏ một lần `context_manager`, `genre_*`, `reference_search.py`
3. Không đòi nội dung tri thức tự động chuyển từ md sang csv
4. Không đòi viết test cho từng mục CSV
5. Không đòi hiện thực kiến trúc hoàn toàn dẫn dắt bằng sự kiện ngay giai đoạn đầu

### 3.3 Ràng buộc cứng

Suốt quá trình tiến hóa phải liên tục tuân thủ các ràng buộc sau:

1. Quy tắc `mùi AI`, anti-AI, thay thế khi trau chuốt tiếp tục giữ ở md, không vào CSV
2. Việc chuyển tri thức sang CSV chỉ cho phép người sắp xếp và nhập tay
3. Tiến hóa không được tạo ra hai nguồn chân lý mới
4. Implementation plan của bất kỳ giai đoạn nào cũng phải có **cập nhật tài liệu** làm nhiệm vụ tường minh

---

## 4. Nguyên tắc thiết kế cốt lõi

### 4.1 Gom lại, không đứng ngang hàng

Trách nhiệm của hệ thống mới phải là **gom các trung tâm cũ**, không phải đứng ngang hàng cạnh tranh với chúng.

Anti-pattern:

- Thêm `story_system`, nhưng `context_manager` vẫn xuất riêng một bộ phán đoán thể loại khác
- Thêm tệp hợp đồng, nhưng `genre-profiles.md` vẫn tham gia đầu vào viết như nguồn sự thật cùng cấp
- Thêm đối tượng nộp chương, nhưng việc ghi ngược trạng thái vẫn đi vòng qua nó để ghi rải rác thẳng

### 4.2 Hợp đồng ưu tiên, runtime bổ sung

Đầu vào lúc chạy nên tách hai tầng:

1. **Tầng hợp đồng**
   - Tông truyện của thể loại, lằn ranh đỏ độc điểm, ranh giới hệ thống, mục tiêu quyển/chương
2. **Tầng dữ kiện**
   - state、recent summaries、entity facts、reader signals

Về nguyên tắc:

- Hợp đồng lo "phải viết thế nào"
- Dữ kiện lo "đã xảy ra chuyện gì"

### 4.3 Nộp trước, projection sau

Thứ tự đúng sau khi xong chương phải là:

1. Hình thành đối tượng nộp chương có cấu trúc
2. Kiểm tra nó có thỏa hợp đồng và dàn ý không
3. Chỉ khi nộp qua mới chiếu sang `state / index / summary / memory`

Chứ không phải:

- Ghi rải rác trước
- Rồi mỗi module tự cố chống chế cho khớp lại

### 4.4 Ghi đè tường minh, cấm trôi dạt âm thầm

Mọi thay đổi thiết lập phải trả lời bốn câu hỏi:

1. Đã đổi gì
2. Đổi dựa trên tầng nào
3. Vì sao đổi
4. Có ảnh hưởng hợp đồng tầng trên không

Không trả lời được thì không được coi đó là tiến hóa thiết lập hợp lệ.

### 4.5 Bổ sung mạch chính trước, rồi mới bổ sung độ chính xác

Dự án này hiện thiếu nhất là mạch chính, không phải độ chính xác.

Vì vậy thứ tự tiến hóa phải là:

1. Bổ sung mạch chính hợp đồng trước
2. Rồi bổ sung mạch chính nộp chương
3. Rồi bổ sung mạch chính sự kiện
4. Cuối cùng mới nâng độ chính xác của tìm kiếm, suy luận, dung hợp nhiều nhãn

---

## 5. Ánh xạ từ vấn đề chẩn đoán sang luồng công việc tiến hóa

10 vấn đề trong chẩn đoán hiện trạng gom được thành 5 luồng công việc tiến hóa.

### 5.1 Luồng gom nguồn chân lý

Vấn đề tương ứng:

- 1. Chân lý nhiều đầu
- 2. Khoảng thiếu Override Ledger

Việc cần giải quyết:

- Đưa họ hợp đồng vào làm nguồn chân lý truyện duy nhất
- Mở rộng `override_contracts` từ chuyên cho nợ sức hút đọc tiếp thành sổ cái tiến hóa thiết lập truyện

### 5.2 Luồng hợp đồng hóa ngữ cảnh

Vấn đề tương ứng:

- 3. Hố đen cắt ngữ cảnh
- 4. Tri thức gắn kết trễ và đứt gãy khái quát hóa

Việc cần giải quyết:

- Để `context_manager` ưu tiên hợp đồng
- Tổng hợp sẵn tri thức chung thành hợp đồng riêng của truyện hiện tại, thay vì để lúc viết tra rải rác tạm thời

### 5.3 Luồng kiểm tra trước khi viết

Vấn đề tương ứng:

- 5. Khám nghiệm sau sự việc
- 6. Thiếu kiểm tra thực hiện dàn ý

Việc cần giải quyết:

- Lập review contract
- Lập vùng cấm trước khi viết, miền khử nhập nhằng trước khi viết, diff thực hiện sau khi viết

### 5.4 Luồng nộp chương

Vấn đề tương ứng:

- 7. Giao dịch xuyên kho lưu trữ bị đứt gãy
- 8. Rủi ro ô nhiễm do khử nhập nhằng đặt sau
- 9. Cảnh báo khử nhập nhằng lây về sau

Việc cần giải quyết:

- Đưa vào đối tượng nộp chương thống nhất
- Dời khử nhập nhằng và trích dữ kiện lên chuỗi kiểm tra khi nộp, thay vì đỡ ở đuôi ghi ngược

### 5.5 Luồng mạch chính sự kiện

Vấn đề tương ứng:

- 10. Sự kiện chỉ có dấu vết, không có mạch chính

Việc cần giải quyết:

- Định nghĩa canonical event log
- Để "sự kiện" chứ không phải "trạng thái sau khi ghi đè" làm bộ kích hoạt tiến hóa

---

## 6. Kiến trúc tổng thể sau tiến hóa

### 6.1 Phân tầng tổng thể

Hệ thống sau tiến hóa chia sáu tầng:

1. `Knowledge Layer`
2. `Reasoning Layer`
3. `Contract Layer`
4. `Runtime Assembly Layer`
5. `Chapter Commit Layer`
6. `Projection Layer`

### 6.2 Chuỗi tổng thể

```text
Ý định người dùng / đòi hỏi thể loại của truyện
        ↓
Reasoning Layer
        ↓
Story Contract Generator
        ↓
MASTER / VOLUME / CHAPTER / REVIEW / ANTI_PATTERNS
        ↓
context_manager(contract-first)
        ↓
Quy hoạch / viết / thẩm định
        ↓
CHAPTER_COMMIT
        ↓
Projection Writers
        ↓
state / index / summaries / memory / rag
```

### 6.3 Phán đoán cuối cùng

Mạch chính của hệ thống tương lai không nên là:

- `reference_search -> prompt -> reviewer -> data agent -> state`

mà nên là:

- `knowledge -> reasoning -> contract -> runtime pack -> chapter commit -> projections`

---

## 7. Nguồn chân lý duy nhất và quy tắc ưu tiên

### 7.1 Nguồn chân lý của truyện

Nguồn chân lý duy nhất của hệ thống truyện nên là họ hợp đồng:

1. `MASTER_SETTING.json`
2. `VOLUME_BRIEF.json`
3. `CHAPTER_BRIEF.json`
4. `REVIEW_CONTRACT.json`
5. `anti_patterns.json`

Trong đó:

- Nguồn sự thật phân tầng là `MASTER / VOLUME / CHAPTER`
- `anti_patterns.json` là góc nhìn phái sinh, không ngược lại thành nguồn sự thật
- `REVIEW_CONTRACT.json` là hợp đồng phái sinh dùng cho thẩm định

### 7.2 Thứ tự ưu tiên lúc chạy

Khi ráp ngữ cảnh lúc chạy, thứ tự ưu tiên cố định là:

1. `chapter contract`
2. `volume contract`
3. `master contract`
4. `Suy-luận-thể-loại-và-tông-truyện.csv`
5. `genre-profiles.md`
6. `templates/genres/*.md`
7. Các reference cục bộ khác

Một khi hợp đồng tồn tại:

- `context_manager`
- `webnovel-plan`
- `webnovel-write`
- `webnovel-review`

đều không được xuất phán đoán toàn cục của hệ thống mâu thuẫn với hợp đồng nữa.

### 7.3 Nguồn chân lý sau khi viết

Sau khi xong chương, chuỗi chân lý cố định là:

1. `CHAPTER_COMMIT`
2. Chiếu sang `state`
3. Chiếu sang `index`
4. Chiếu sang `summaries`
5. Chiếu sang `memory`

Tức là:

- `state / index / summary / memory` không còn là các nguồn sự thật ngang hàng của dữ kiện chương
- Chúng là projection phái sinh từ `CHAPTER_COMMIT`

---

## 8. Thiết kế hệ hợp đồng

### 8.1 Họ hợp đồng

Họ hợp đồng đầy đủ định nghĩa như sau:

1. `MASTER_SETTING`
2. `VOLUME_BRIEF`
3. `CHAPTER_BRIEF`
4. `REVIEW_CONTRACT`
5. `ANTI_PATTERNS`
6. `CHAPTER_COMMIT`

Ở đây thêm `CHAPTER_COMMIT`, lý do rất đơn giản:

- Năm loại hợp đồng đầu lo "trước khi viết"
- `CHAPTER_COMMIT` lo "sau khi viết"

Nếu không có nó, hệ thống không thể thật sự sửa các vấn đề trong chẩn đoán về ghi ngược đứt gãy, mất theo dõi thực hiện, đứt chuỗi sự kiện.

### 8.2 Trách nhiệm của hợp đồng

#### `MASTER_SETTING`

Phụ trách hệ thống ổn định cấp toàn truyện:

- Thể loại và tông truyện
- Quy tắc thế giới
- Thiết lập nhân vật cốt lõi
- Ranh giới bàn tay vàng
- Độc điểm toàn cục
- Override policy toàn cục

#### `VOLUME_BRIEF`

Phụ trách hệ thống cấp quyển:

- Trục xung đột của quyển
- Mục tiêu trả thưởng của quyển
- Quan hệ nhân vật mang tính giai đoạn của quyển
- Dạng sóng nhịp của quyển
- Lằn ranh đỏ bổ sung của quyển

#### `CHAPTER_BRIEF`

Phụ trách thực thi chương này:

- Mục tiêu chương này
- Chiến lược cảnh của chương này
- Hook của chương này
- Nút must cover
- Vùng cấm của chương này
- Override cục bộ của chương này

#### `REVIEW_CONTRACT`

Phụ trách các hạng mục lần thẩm định này bắt buộc kiểm:

- blocking rules
- Rủi ro riêng của thể loại
- Hạng mục kiểm tra thực hiện dàn ý
- Hạng mục kiểm tra khử nhập nhằng
- Hạng mục kiểm tra dữ kiện rủi ro cao

#### `ANTI_PATTERNS`

Phụ trách tổng hợp mọi lằn ranh đỏ của các tầng nhìn thấy được thành góc nhìn phẳng lúc chạy.

#### `CHAPTER_COMMIT`

Phụ trách chở kết quả nộp cuối cùng của chương này:

- Đã dùng những hợp đồng nào
- Thực tế xảy ra những dữ kiện nào
- Thực tế sinh ra những sự kiện nào
- Đã hoàn thành outline/mandatory nodes chưa
- Khử nhập nhằng có đạt không
- Review có đạt không
- Những projection nào đã hoàn thành

### 8.3 Loại trường

Vẫn dùng chiến lược ba loại trường:

1. `locked`
2. `append_only`
3. `override_allowed`

Và giữ `lock_policy`:

1. `system_locked`
2. `user_locked`
3. `story_locked`

### 8.4 Quy tắc ghi đè

Thứ tự ưu tiên cố định là:

1. `chapter`
2. `volume`
3. `master`

Nhưng đây không phải ghi đè âm thầm, mà bắt buộc ghi lại:

- `field`
- `base_value`
- `override_value`
- `source_level`
- `reason`
- `reason_tag`
- `approved_by`

### 8.5 Định vị mới của override ledger

`override_contracts` hiện tại không được bỏ, mà phải tiến hóa thành đế của override ledger thống nhất.

Trách nhiệm sau tiến hóa:

1. Ghi các vi phạm mềm ở tầng nợ sức hút đọc tiếp
2. Ghi việc quyển/chương ghi đè có kiểm soát lên hợp đồng truyện tầng trên
3. Ghi các đề xuất cần đưa lên `amend-master / amend-volume`

Cuối cùng phải phân biệt ba loại bản ghi:

1. `soft_deviation`
2. `contract_override`
3. `amend_proposal`

---

## 9. Thiết kế mạch chính nộp chương

### 9.1 Vì sao bắt buộc thêm mạch chính nộp chương

Vấn đề của hệ thống hiện tại không phải "viết xong không lưu", mà là "viết xong bị tách ra ghi rải rác bất đồng bộ nhiều chỗ".

Điều này dẫn tới:

- Trạng thái không đồng bộ
- Ô nhiễm do khử nhập nhằng đặt sau
- Mất theo dõi thực hiện dàn ý
- Đứt chuỗi sự kiện

Nên bắt buộc đổi việc nộp sau khi xong chương thành:

- Hình thành một đối tượng nộp thống nhất trước
- Rồi bộ chiếu phân phối nó tới từng kho lưu trữ

### 9.2 Cấu trúc tối thiểu của `CHAPTER_COMMIT`

Tối thiểu phải gồm:

- `meta`
- `contract_refs`
- `outline_snapshot`
- `review_result`
- `fulfillment_result`
- `disambiguation_result`
- `accepted_events`
- `state_deltas`
- `entity_deltas`
- `projection_status`

### 9.3 Quy trình nộp

Chuỗi tiêu chuẩn phải là:

1. Đọc `CHAPTER_BRIEF`
2. Viết xong
3. Sinh `REVIEW_CONTRACT`
4. Thẩm định xong
5. Sinh bản thảo `CHAPTER_COMMIT`
6. Kiểm tra thực hiện dàn ý, khử nhập nhằng, blocking rules
7. Qua thì đánh dấu commit accepted
8. Chiếu sang từng kho lưu trữ

### 9.4 Trách nhiệm tầng projection

Tầng projection ít nhất chia bốn writer:

1. `state_projection_writer`
2. `index_projection_writer`
3. `summary_projection_writer`
4. `memory_projection_writer`

Tùy chọn trong tương lai:

5. `rag_projection_writer`

### 9.5 Ngữ nghĩa thất bại

Một khi `CHAPTER_COMMIT` chưa qua, không cho phép:

1. Ghi một phần vào `state`
2. Ghi một phần vào `index`
3. Viết tóm tắt trước rồi quay lại bù trạng thái
4. Để chương sau đọc dữ kiện chưa xác nhận

Tức là:

- "Đã sinh chương" không bằng "đã nộp chương"
- Chỉ `commit accepted` mới được vào mạch chính dữ kiện

---

## 10. Thiết kế canonical event log

### 10.1 Vấn đề hiện tại

Hệ thống hiện đã có:

- `state_changes`
- `relationship_events`
- `timeline_events`
- `world_rules`
- `open_loops`
- `reader_promises`

Nhưng tất cả vẫn là sự kiện cục bộ, chưa có mạch chính sự kiện thống nhất.

### 10.2 Mục tiêu tiến hóa

Nên thêm góc nhìn sự kiện thống nhất:

- Mọi lần nộp chương đều phải cho ra `accepted_events`
- Tầng projection cập nhật trạng thái dựa trên sự kiện, không chỉ ghi đè theo giá trị cuối cùng

### 10.3 Loại sự kiện

Họ sự kiện tối thiểu đề nghị gồm:

1. `character_state_changed`
2. `relationship_changed`
3. `world_rule_revealed`
4. `world_rule_broken`
5. `power_breakthrough`
6. `artifact_obtained`
7. `promise_created`
8. `promise_paid_off`
9. `open_loop_created`
10. `open_loop_closed`

### 10.4 Quan hệ giữa sự kiện và hợp đồng

Sự kiện không sửa trực tiếp `MASTER / VOLUME / CHAPTER`.

Cách đúng là:

1. Sự kiện vào `CHAPTER_COMMIT.accepted_events` trước
2. Nếu sự kiện kích hoạt điều kiện thay đổi thiết lập tầng trên thì sinh `amend proposal`
3. Người xác nhận xong mới cập nhật hợp đồng tầng trên

Như vậy mới vẹn được cả hai:

- Độ linh hoạt của cú lật văn chương
- Độ ổn định của hệ thống hợp đồng

---

## 11. Kiểm tra trước khi viết và sau khi viết

### 11.1 Kiểm tra trước khi viết

Trước khi viết bắt buộc kiểm tường minh:

1. Hợp đồng nhìn thấy được của chương hiện tại có tồn tại không
2. Vùng cấm của chương này có đầy đủ không
3. Có mục khử nhập nhằng pending ưu tiên cao không
4. must cover có rõ không
5. Chương hiện tại có cần tóm tắt override cục bộ không

### 11.2 Kiểm tra sau khi viết

Sau khi viết bắt buộc kiểm tường minh:

1. `blocking rules`
2. `mandatory_nodes` có được thực hiện không
3. `anti_patterns` có bị trúng không
4. Tên thực thể then chốt có ổn định không
5. Có sinh ra sửa đổi thiết lập cần đưa lên tầng trên không

### 11.3 Cơ chế thực hiện dàn ý

Một khoảng thiếu của hệ thống hiện tại là chỉ ghi "đã viết gì", không kiểm "thứ phải viết đã viết chưa".

Vì vậy `CHAPTER_COMMIT` bắt buộc thêm:

- `planned_nodes`
- `covered_nodes`
- `missed_nodes`
- `extra_nodes`

Yêu cầu tối thiểu:

- Khi `missed_nodes` không rỗng thì không cho nộp thành công một cách âm thầm

### 11.4 Dời cơ chế khử nhập nhằng lên trước

Khử nhập nhằng không thể chỉ đỡ ở giai đoạn ghi ngược phần đuôi.

Phải tách hai đoạn:

1. Trước khi viết cung cấp `disambiguation domain`
   - Tập thực thể, biệt danh, xưng hô tần suất cao được phép xuất hiện ở chương hiện tại
2. Sau khi viết, ở giai đoạn `CHAPTER_COMMIT` kiểm tra khi nộp lần nữa

Chỉ khi hai đoạn cơ chế không giải quyết được mới vào `disambiguation_pending`.

---

## 12. Lộ trình tiến hóa của các module hiện có

### 12.1 `reference_search.py`

Định vị mới:

- Primitive tầng dưới
- Lõi tìm kiếm CSV
- Không gánh trách nhiệm tổng hợp hệ thống nữa

### 12.2 `context_manager.py`

Định vị mới:

- Bộ lắp ráp runtime ưu tiên hợp đồng

Thứ tự tiến hóa:

1. phase 1 giữ cấu trúc cũ
2. phase 1 thêm section `story_contract`
3. phase 2 cố định thứ tự ưu tiên của pack là `chapter -> volume -> master -> old profile`
4. phase 3 gỡ logic chồng lấn với "sinh hệ thống toàn cục"

### 12.3 `genre_aliases.py / genre_profile_builder.py / genre-profiles.md`

Định vị mới:

- Nguồn hạt giống còn hoạt động trong thời gian xây route table

Thứ tự tiến hóa:

1. Người chuyển tay các trường ổn định vào `Suy-luận-thể-loại-và-tông-truyện.csv`
2. `story_system` ưu tiên đọc CSV
3. `genre-profiles.md` lùi thành nguồn lùi và nguồn tham khảo

### 12.4 `state_manager`

Định vị mới:

- Tầng điều phối bộ ghi projection của `CHAPTER_COMMIT`

Nó không còn đóng vai "nguồn sự thật của dữ kiện chương", mà chỉ lo:

- Ghi projection trạng thái của commit đã nhận vào `state.json`
- Đồng bộ với SQLite
- Bảo trì ghi nguyên tử cục bộ và cơ chế khôi phục

### 12.5 `index.db`

Định vị mới:

- Tầng tìm kiếm dữ kiện
- Tầng chỉ mục sự kiện
- Tầng kiểm toán truy vết

Không còn gánh trách nhiệm "nguồn chính của quy tắc truyện".

### 12.6 `memory writer / orchestrator / summaries`

Định vị mới:

- Tầng bổ sung dữ kiện
- Tầng nhìn lại lịch sử
- Tầng thu hồi phục bút

Yêu cầu theo giai đoạn:

1. phase 1 được tiếp tục như hiện trạng
2. Từ phase 2 chỉ tiêu dùng `CHAPTER_COMMIT` đã accepted
3. phase 3 khớp với canonical event log

### 12.7 `override_contracts`

Định vị mới:

- Đế của override ledger thống nhất

Không được tiếp tục chỉ phục vụ nợ sức hút đọc tiếp.

### 12.8 `scripts/data_modules/config.py`

Định vị mới:

- Tiếp tục làm cửa cấu hình thống nhất cấp dự án

Ràng buộc tiến hóa:

1. phase 1 tái dùng thẳng `DataModulesConfig` hiện có
2. Cấu hình mới của `story_system` phải treo dưới không gian tên rõ ràng
3. Cấm dựng song song cho `story_system` một cây cấu hình hoàn toàn độc lập

Nếu không hậu quả sẽ rất trực tiếp:

- runtime một bộ ngân sách
- contract một bộ ngân sách
- projection một bộ đường dẫn

Ba bộ cấu hình rẽ nhánh xong, hệ thống hợp đồng sẽ lại méo mó ở tầng kỹ thuật.

---

## 13. Kế hoạch tiến hóa theo giai đoạn

### 13.1 Phase 0: chuẩn bị gom hiện trạng

Mục tiêu:

- Không đổi quy trình chính, chỉ nêu rõ nguồn sự thật và thứ tự ưu tiên

Sản phẩm giao:

1. Thống nhất ghi tài liệu thứ tự ưu tiên nguồn sự thật hiện tại
2. Nêu rõ cửa chèn contract của `context_manager`
3. Nêu rõ định vị thời kỳ chuyển tiếp của `genre-profiles.md`
4. Nêu rõ hướng mở rộng `override_contracts`

### 13.2 Phase 1: tầng hạt giống hợp đồng

Mục tiêu:

- Để hệ thống lần đầu có hợp đồng ổn định

Sản phẩm giao:

1. `Suy-luận-thể-loại-và-tông-truyện.csv`
2. `MASTER_SETTING` tối thiểu
3. `CHAPTER_BRIEF` tối thiểu
4. `anti_patterns.json`
5. `context_manager` đọc hợp đồng

Giai đoạn này vẫn cho phép:

- Giữ chuỗi viết cũ
- Giữ đường lùi `genre-profiles.md`
- Không đưa vào `VOLUME_BRIEF`

### 13.3 Phase 2: runtime ưu tiên hợp đồng

Mục tiêu:

- Để viết, quy hoạch, thẩm định đều lấy hợp đồng làm đầu vào chính

Sản phẩm giao:

1. `VOLUME_BRIEF`
2. `REVIEW_CONTRACT`
3. Vùng cấm và miền khử nhập nhằng trước khi viết
4. Diff thực hiện dàn ý
5. `context_manager` contract-first pack

Thay đổi then chốt của giai đoạn này:

- "Ráp tư liệu tạm thời" không còn là đường mặc định
- "Hợp đồng ưu tiên + reference cục bộ nạp khi cần" thành đường mặc định

### 13.4 Phase 3: mạch chính nộp chương

Mục tiêu:

- Để mọi việc ghi ngược dữ kiện đi qua đối tượng nộp chương thống nhất

Sản phẩm giao:

1. `CHAPTER_COMMIT`
2. Bốn loại projection writers
3. Ngữ nghĩa accepted / rejected commit
4. Ghi ngược sau khi viết đổi sang dẫn dắt bằng commit

Xong giai đoạn này:

- Nguồn sự thật của dữ kiện chương chuyển từ ghi rải rác sang đối tượng nộp thống nhất

### 13.5 Phase 4: mạch chính sự kiện thống nhất

Mục tiêu:

- Để sự kiện thành đầu vào chính thức cho tiến hóa hệ thống

Sản phẩm giao:

1. canonical event log
2. Ánh xạ ổn định từ sự kiện sang projection
3. Quy tắc kích hoạt từ sự kiện sang amend proposal

### 13.6 Phase 5: hạ cấp chuỗi cũ

Mục tiêu:

- Hạ các trung tâm cũ từ mạch chính xuống tầng lùi hoặc tầng projection

Điều kiện kết thúc:

1. Hợp đồng đã thành đầu vào chính mặc định
2. `CHAPTER_COMMIT` đã thành mạch chính nộp mặc định
3. `genre-profiles.md` đã chuyển xong thể loại tần suất cao
4. `context_manager` không còn tự sinh phán đoán toàn cục mâu thuẫn với hợp đồng

---

## 14. Đề nghị về dữ liệu và thư mục

### 14.1 Thư mục hợp đồng

Dự án này đã có thuật ngữ thư mục **lúc chạy** chính thức, story system về sau bắt buộc tái dùng, không được tự đặt cách gọi mới.

Cần nêu rõ một điều trước:

- Repo hiện tại chỉ là **thư mục phát triển mã nguồn plugin**
- Nó không phải thư mục gốc lúc chạy sau khi cài plugin
- Đường dẫn ghi đĩa của story system phải định nghĩa dựa trên **mô hình thư mục chạy thật sau khi cài vào Claude Code**

Vì vậy mọi giải thích đường dẫn về sau đều phải dựa trên ba tầng thư mục lúc chạy:

1. `CLAUDE_PLUGIN_ROOT`
   - Thư mục cài plugin của Claude Code
   - Chứa `skills/ agents/ scripts/ references/`
   - **Không cho phép** ghi dữ liệu dự án truyện vào đây
2. `WORKSPACE_ROOT`
   - Thư mục gốc workspace hiện tại, có thể phân giải dự án truyện hiện tại qua con trỏ `.claude/.webnovel-current-project`
3. `PROJECT_ROOT`
   - **Thư mục gốc dự án truyện**
   - Định nghĩa là: **thư mục chứa `.webnovel/state.json`**

`Story Contract` và `CHAPTER_COMMIT` đều là sản phẩm lưu bền của **một cuốn truyện cụ thể**, nên phải nằm ở `PROJECT_ROOT`, chứ không phải:

- Thư mục repo mã nguồn hiện tại
- `CLAUDE_PLUGIN_ROOT`
- `WORKSPACE_ROOT`

Dựa trên thư mục thật hiện đã có, có thể tham khảo trực tiếp:

- `WORKSPACE_ROOT = D:\wk\xiaoshuo`
- `PROJECT_ROOT = D:\wk\xiaoshuo\Phàm-Nhân-Tư-Bản-Luận`
- Tệp con trỏ = `D:\wk\xiaoshuo\.claude\.webnovel-current-project`

Ví dụ này cũng cho thấy hai điều:

1. `PROJECT_ROOT` là thư mục của một cuốn truyện trong workspace
2. Bản thân `PROJECT_ROOT` có thể là một repo git độc lập (như trong ví dụ hiện tại có `.git/`)

Đề nghị thư mục như sau:

```text
WORKSPACE_ROOT/
├── .claude/
│   └── .webnovel-current-project
├── Truyện-A/
├── Truyện-B/
└── ...

PROJECT_ROOT/
├── .git/                  # tùy chọn: dự án truyện tự quản lý phiên bản riêng được
├── Chính-văn/
├── Dàn-ý/
├── Thiết-lập/
├── Báo-cáo-thẩm-định/
├── .webnovel/
└── .story-system/
    ├── MASTER_SETTING.json
    ├── MASTER_SETTING.md
    ├── anti_patterns.json
    ├── anti_patterns.md
    ├── volumes/
    │   ├── volume_001.json
    │   └── volume_001.md
    ├── chapters/
    │   ├── chapter_001.json
    │   └── chapter_001.md
    ├── reviews/
    │   ├── chapter_001.review.json
    │   └── chapter_001.review.md
    └── commits/
        ├── chapter_001.commit.json
        └── chapter_001.commit.md
```

`.story-system/` ở đây phải nêu rõ là:

- **Tương đối so với `PROJECT_ROOT`**

Chứ không phải:

- Thư mục repo mã nguồn hiện tại
- `CLAUDE_PLUGIN_ROOT`
- `WORKSPACE_ROOT`
- Thư mục làm việc hiện tại bất kỳ

Nếu implementation plan về sau có chữ "thư mục gốc" thì phải phân biệt tường minh:

1. `CLAUDE_PLUGIN_ROOT`
2. `WORKSPACE_ROOT`
3. `PROJECT_ROOT`

### 14.1.1 Ràng buộc phân giải đường dẫn

Mọi cửa vào lúc chạy đều phải theo quy tắc thống nhất hiện có:

1. Cho phép bên ngoài truyền `WORKSPACE_ROOT`
2. Thống nhất qua `resolve_project_root(...)` phân giải ra `PROJECT_ROOT` thật
3. Mọi đọc ghi `.story-system` đều dựa trên `PROJECT_ROOT` sau phân giải

Nghĩa là:

- CLI nhận `--project-root`, nhưng thực tế cho phép truyền "thư mục gốc dự án truyện hoặc thư mục gốc workspace"
- Tầng cửa vào lo phân giải
- Tầng hợp đồng và tầng nộp chỉ công nhận `PROJECT_ROOT` sau phân giải cuối
- Nếu người dùng hiện chỉ đứng ở `WORKSPACE_ROOT` thì cũng phải qua cửa thống nhất để phân giải ra dự án truyện thật rồi mới thao tác `.story-system/`

### 14.2 Quy tắc nguồn sự thật

Quy tắc cố định là:

1. `*.json` là nguồn sự thật
2. `*.md` là sản phẩm kết xuất chỉ đọc
3. `reviews/` và `commits/` cũng theo cùng quy tắc

### 14.3 Quy chuẩn đặt tên

Thống nhất dùng số đệm 0:

- `volume_001`
- `chapter_001`

Đừng viết tiêu đề ngôn ngữ tự nhiên vào tên tệp.

---

## 15. Chiến lược tiếp nhận của tầng tri thức

### 15.1 Trách nhiệm của CSV

CSV tiếp tục gánh:

- Tri thức dạng mục
- Tri thức định tuyến
- Lằn ranh đỏ có cấu trúc
- Từ kích hoạt tìm kiếm và từ đồng nghĩa

### 15.2 Trách nhiệm của MD

MD tiếp tục gánh:

- Phương pháp luận
- Quy tắc thẩm định
- anti-AI
- Quy chuẩn trau chuốt, giọng điệu, dàn trang

### 15.3 Kết luận ở giai đoạn hiện tại

Trước khi tiến hóa xong, không nên nói "CSV đã thay hoàn toàn MD".

Cách nói đúng là:

- CSV gánh quy tắc và định tuyến
- MD gánh phương pháp luận và sổ tay thực thi
- Hợp đồng lo gom trước phần tri thức có cấu trúc mà truyện hiện tại thật sự cần

---

## 16. Chiến lược test và kiểm chứng

### 16.1 Nguyên tắc chung

Không làm phương án nặng nề kiểu "mỗi điểm tri thức một test".

### 16.2 Nội dung bắt buộc kiểm chứng

Bộ kiểm chứng tối thiểu phải phủ:

1. Sinh hợp đồng thành công
2. Quy tắc ghi đè đúng
3. Tổng hợp `anti_patterns` đúng
4. `context_manager` đọc đúng hợp đồng
5. `REVIEW_CONTRACT` diễn đạt đúng blocking rules
6. `CHAPTER_COMMIT` chặn được việc ghi ngược chưa qua kiểm tra
7. projection writers chỉ tiêu dùng accepted commit
8. Sự kiện vào được canonical event log

### 16.3 Việc không cần làm

Không cần:

1. Khẳng định riêng cho từng nội dung CSV
2. Làm test ngữ nghĩa máy móc cho từng điểm tri thức
3. Biến test nội dung dữ liệu thành khối lượng công việc chính

---

## 17. Yêu cầu về tài liệu và vận hành

### 17.1 Yêu cầu cập nhật tài liệu

Bất kỳ implementation plan nào về sau cũng phải có tường minh:

1. Cập nhật tài liệu schema hợp đồng
2. Cập nhật tài liệu cấu trúc thư mục
3. Cập nhật tài liệu quy trình chạy
4. Cập nhật tài liệu giải thích chuyển đổi

### 17.2 Yêu cầu nối vào vận hành

`.story-system` không được thành điểm mù của vận hành.

Ít nhất phải nối vào:

1. preflight
2. dashboard
3. health check
4. backup / restore

### 17.3 Hạng mục tối thiểu của kiểm tra sức khỏe

Tối thiểu phải kiểm:

1. `MASTER_SETTING.json` có tồn tại không
2. Schema hợp đồng có đọc được không
3. `chapter commit` có tồn đọng rejected chưa xử lý không
4. projection status có mục lâu chưa hoàn thành không

---

## 18. Kết luận kiến trúc cuối cùng

Phán đoán cuối cùng của spec tiến hóa này nén được thành bốn câu:

1. Vấn đề chính của hệ thống hiện tại không phải quá ít module, mà là thiếu mạch chính
2. `context_manager / genre_* / state_manager / memory / override_contracts` hiện có đều nên giữ, nhưng phải định vị lại
3. Cốt lõi thật sự cần thêm không phải một cửa tìm kiếm nữa, mà là `Story Contract + Chapter Commit + Override Ledger + Canonical Event Log`
4. Khi hợp đồng thành nguồn sự thật trước khi viết, việc nộp thành nguồn sự thật sau khi viết, hệ thống mới thật sự tiến hóa từ "chắp vá nhiều trung tâm" thành "hệ điều hành truyện thống nhất"

---

## 19. Đề nghị thực hiện

Nếu về sau vào phát triển, không đề nghị khởi công thẳng từ "event bus".

Thứ tự đúng phải là:

1. Chạy thông tầng hạt giống hợp đồng trước
2. Rồi để runtime contract-first
3. Rồi lập `CHAPTER_COMMIT`
4. Cuối cùng thống nhất mạch chính sự kiện

Nếu không dự án sẽ rơi vào tiến triển giả "mô hình hóa sự kiện rất đầy đủ, nhưng mạch chính viết vẫn rối".

Sản phẩm trực tiếp tiếp theo của spec này phải là:

- implementation plan

Và plan đó bắt buộc có tường minh:

1. Nhiệm vụ cập nhật tài liệu
2. Nhiệm vụ cập nhật ngữ nghĩa thư mục và đường dẫn
3. Nhiệm vụ cập nhật điểm nối runtime
