# Báo cáo chẩn đoán kiến trúc hệ thống hiện tại (Current System Diagnosis)

> **Trạng thái tài liệu**: báo cáo chẩn đoán (trước khi đưa vào Story Intelligence System Spec)
> **Tiền đề chẩn đoán**: giả định mô hình ngôn ngữ lớn (như Opus 4.6) có khả năng tuân thủ chỉ thị hoàn hảo, phân tích và thực thi trọn vẹn mọi lệnh Bash cùng yêu cầu định dạng.
> **Kết luận cốt lõi**: điểm đau của hệ thống không nằm ở chỗ model viết không hay hay thực thi sai, mà ở chỗ **cấu trúc thông tin, thời điểm kiểm tra và cơ chế luân chuyển dữ liệu mà hệ thống cung cấp cho model có thương tích cứng từ gốc**. Hệ thống cố dùng một bộ script dây chuyền (Pipeline) lỏng lẻo để quản lý máy trạng thái (State Machine) cực kỳ phức tạp của thế giới truyện mạng, cuối cùng không tránh khỏi việc khiến truyện dài kỳ sụp đổ.
> Đồng thời cần thêm một lớp hiệu chỉnh chính xác hơn: hệ thống hiện tại không hoàn toàn thiếu năng lực cấu trúc hóa, mà **đã có nhiều trung tâm bán thành phẩm, nhưng vẫn thiếu hợp đồng truyện thống nhất (SSOT) và mạch chính nộp chương thống nhất**.

---

## I. Khiếm khuyết về kiến trúc cốt lõi và nguồn chân lý (Architecture & Single Source of Truth)

### 1. Nhiều nguồn chân lý (Multiple Sources of Truth) gây xé rách nhận thức

* **Hiện tượng**: thiết lập của hệ thống nằm rải rác trong `state.json` (trạng thái động), `genre-profiles.md` (tông truyện tĩnh), `index.db` (thực thể phân mảnh) và `memory` (dữ kiện dài hạn). Dù `context_manager`, `genre_*` đã cố tổng hợp các thông tin này, về bản chất chúng vẫn là bộ lắp ráp lúc chạy và trung tâm cục bộ, không phải nguồn chân lý duy nhất (SSOT).
* **Tác hại**: khi cốt truyện đảo chiều hợp lý hoặc thiết lập được nâng cấp, hệ thống không đồng bộ toàn cục được. Model nhận cùng lúc các chỉ thị xung đột (ví dụ md đòi nhân vật chính phế vật nhẫn nhịn, còn state cho thấy đã thiên hạ vô địch). Model càng thông minh càng cố chiều cả hai bên, thành ra viết ra cốt truyện xé rách như tâm thần phân liệt.

### 2. Sổ cái tiến hóa thiết lập mới chỉ có phôi thai, chưa phủ thiết lập thế giới cốt lõi (Override Ledger Gap)

* **Hiện tượng**: quy tắc cốt lõi của truyện mạng sẽ bị phá vỡ theo tiến triển cốt truyện (như nhân vật chính phá một giới hạn của thế giới). Hệ thống hiện tại đã đưa vào bảng `override_contracts` ở v5.3 (xem `index_debt_mixin.py`), có đủ thao tác CRUD (gồm `constraint_type`, `rationale_type`, `rationale_text`, `payback_plan`, `due_chapter`, `status`). Nhưng cơ chế này hiện **chỉ phục vụ việc ghi nhận vi phạm đề nghị mềm của hệ thống nợ sức hút đọc tiếp**, chưa mở rộng thành sổ cái tiến hóa của thiết lập thế giới cốt lõi (hệ thống sức mạnh, số phận nhân vật, quy tắc thế giới). Với việc sửa các thiết lập cốt lõi này, hệ thống về bản chất vẫn chỉ có ghi đè im lặng (Overwrite) hoặc cập nhật projection cục bộ.
* **Tác hại**: không có cơ chế nào nói rõ với AI rằng "chú ý, quyển năm đã hợp pháp lật đổ thiết lập nhẫn nhịn của quyển một, chuẩn tối cao bây giờ là truyện sảng vô địch". Hệ thống dồn toàn bộ quy tắc cũ và trạng thái mới vào một nồi cho AI, gây ô nhiễm ngữ cảnh và khóa chết logic nghiêm trọng. Hạ tầng Override Contract đã có, nhưng phạm vi áp dụng hẹp khiến nó không giải được vấn đề cốt lõi này.

---

## II. Điểm đau về lắp ráp ngữ cảnh và cung cấp tri thức (Context & Knowledge Assembly)

### 3. Hố đen thông tin do cắt cơ học (The Blind Spot of Context Truncation)

* **Hiện tượng**: `context_manager.py` đúng là đang tổng hợp ngữ cảnh, và `context_ranker.py` đã sắp ưu tiên, lọc alerts và các thông tin khác (tức hệ thống không hoàn toàn nhồi ngữ cảnh vô tội vạ). Nhưng đầu ra cuối cùng vẫn lắp ngữ cảnh bằng cách cắt cứng chuỗi (`_compact_json_text`) theo trọng số (`TEMPLATE_WEIGHTS`) và ngân sách số chữ.
* **Tác hại**: model thông minh tới đâu cũng không tuân thủ được quy tắc nó không nhìn thấy. Độc điểm then chốt, giới hạn sức mạnh cốt lõi hay phục bút quan trọng rất dễ bị script tầng dưới âm thầm vứt đi chỉ vì vừa quá ngân sách chuỗi. Model đành lấp chỗ trống bằng ảo giác (Hallucination), khiến thiết lập sụp đổ. Vấn đề không phải "không tổng hợp", mà là **đầu vào sau khi tổng hợp vẫn có thể bị logic ngân sách biến thành hố đen thông tin**.

### 4. Ràng buộc tri thức muộn (Late-Binding) và sự đứt gãy do khái quát hóa

* **Hiện tượng**: hệ thống không chỉ tra CSV tạm giữa chừng, thật ra nó đã có hệ tư liệu song song `md bắt buộc đọc + tìm kiếm CSV + genre_profile`. Nhưng trong lúc viết, hệ thống vẫn đòi model gọi `reference_search.py` theo nhu cầu ở từng giai đoạn để tra các mục chung (như cách viết chiến đấu).
* **Tác hại**: thứ tra ra phần lớn là kỹ thuật truyện mạng chung chung, không phải thiết lập riêng của truyện này. Hệ thống thiếu một tầng tổng hợp đi trước để nhào trộn khuôn mẫu chung với đặc điểm nhân vật chính, tông thể loại, ranh giới hệ thống của truyện, nên cốt truyện viết ra tuy đúng khuôn nhưng nghìn bài một điệu, thiếu linh hồn và nét riêng.

---

## III. Lỗ hổng trong điều phối quy trình và cơ chế kiểm tra (Workflow & Verification)

### 5. Thiết kế phòng tuyến kiểu khám nghiệm sau khi chết thay vì tránh hố từ trước

* **Hiện tượng**: hệ thống lệ thuộc nặng vào Reviewer Agent ở Step 3 để thẩm định **chính văn đã viết xong**, phát hiện độc điểm Blocking rồi mới trả về Step 4 (trau chuốt) để sửa.
* **Tác hại**: phòng tuyến đặt quá muộn. Nếu lúc phác thảo model mắc lỗi về hướng hay cấu trúc (như viết chết nhân vật cốt lõi không nên chết, hoặc chạm độc điểm nghiêm trọng), thì dựa vào trau chuốt (đổi cách diễn đạt, không đổi dữ kiện) là không cứu nổi. Điều này dẫn tới vòng lặp chết không lời giải, hoặc chỉ tạo ra văn bản vá víu kém chất lượng.

### 6. Thiếu kiểm tra cưỡng chế việc thực hiện dàn ý (No Fulfillment Verification)

* **Hiện tượng**: hệ thống đã đọc được các thông tin kế hoạch như `chapter outline`, `plot_structure`, `mandatory_nodes`, `prohibitions`, nhưng ở giai đoạn nộp sau khi viết thì chỉ trích ghi thực tế đã viết gì (What is), không làm Diff có cấu trúc một cách nghiêm ngặt để so với dàn ý đòi viết gì (What was planned vs. achieved, như nút CBN/CEN).
* **Tác hại**: nếu model vì dung lượng mà viết sót một phục bút ám sát then chốt, hệ thống chỉ trích hoàn hảo phần đã viết mà không báo lỗi dàn ý chưa được thực hiện. Điều này âm thầm kéo theo sụp đổ dây chuyền của dàn ý các chương sau.

---

## IV. Hiểm họa trong ghi ngược dữ liệu và hậu xử lý (Data Write-back & Disambiguation)

### 7. Giao dịch đứt đoạn và trạng thái ma (Fragmented DB Transactions)

* **Hiện tượng**: Step 5 đòi ghi kết quả lần lượt vào bốn nơi khác nhau: `state.json`, `index.db`, `summaries` và `memory`. Cần hiệu chỉnh: `state_manager` hiện đã có ghi nguyên tử cục bộ và bảo vệ bằng ảnh chụp pending cho phần của mình, nhưng đó vẫn không phải tính nhất quán giao dịch cấp chương xuyên kho (ACID). Ngoài ra, bên trong `StateManager` còn duy trì **logic đồng bộ ghi đôi** `state.json` + SQLite (`index.db`) (`_sync_to_sqlite`, `_sync_pending_patches_to_sqlite`), gồm cơ chế khôi phục từ ảnh chụp pending, tức ngay trong một module đã thêm độ phức tạp về nhất quán.
* **Tác hại**: rủi ro nằm ở hai tầng. **Tầng trong**: ghi đôi JSON + SQLite của `StateManager` nếu lỗi một phần, dù có khôi phục từ ảnh chụp, bản thân logic khôi phục cũng có thể không trọn vẹn trong tình huống cực đoan. **Tầng ngoài**: thao tác ghi xuyên bốn kho hễ bị ngắt giữa chừng thì vẫn dẫn tới DB ghi nhân vật đã chết mà trong `state.json` còn sống, hoặc tóm tắt và trí nhớ dài hạn không cập nhật đồng bộ. Trạng thái ma này sẽ khiến model phát điên khi sinh chương sau.

### 8. Lỗi ảo giác bị việc khử nhập nhằng ở hậu kỳ khuếch đại thành rủi ro làm bẩn chỉ mục (Index Pollution via Disambiguation)

* **Hiện tượng**: nếu ở Step 2 model sinh ảo giác, viết nhầm nhân vật chính Lâm Thần thành Trương Thần, việc khử nhập nhằng ở hậu kỳ chưa chắc báo lỗi trả về ngay. Cần hiệu chỉnh: hệ thống hiện có phân tầng độ tin cậy khi khử nhập nhằng, không phải cứ lỗi nào cũng chốt cứng; nhưng đúng là tồn tại một cửa sổ rủi ro, **hễ lỗi rơi vào khoảng "chấp nhận được", việc khử nhập nhằng ở hậu kỳ có thể gộp thực thể sai rồi ghi vào chuỗi chỉ mục về sau.**
* **Tác hại**: nghĩa là một ảo giác viết thuần túy không hẳn bị chặn tại chỗ, trái lại có thể lắng xuống thành biệt danh, bản ghi xuất hiện, bản ghi quan hệ hoặc cập nhật trạng thái dưới dạng "độ tin cậy thấp nhưng vẫn được dùng". Về lâu dài nó vẫn làm bẩn cơ sở dữ liệu, khiến việc khử nhập nhằng về sau càng lúc càng loạn.

### 9. Cảnh báo khử nhập nhằng lây sang chương sau (Context Leaking)

* **Hiện tượng**: nếu Step 5 gặp tên mơ hồ không tự khử nhập nhằng được, nó ghi vào `disambiguation_pending` của `state.json`; cao hơn ngưỡng nhưng vẫn chưa ổn thì vào `disambiguation_warnings`, và tiếp tục bị đọc qua chuỗi lắp ráp ngữ cảnh khi viết **chương sau**.
* **Tác hại**: món nợ khử nhập nhằng của chương trước thành tiếng ồn khi phác thảo chương sau. Nó làm phân tán nặng sự chú ý của model dành cho cốt truyện mới, thậm chí xui model thêm cảnh gượng ép trong chương mới để giải thích vấn đề tên của chương trước, phá hỏng độ trôi chảy.

### 10. Projection trạng thái làm chủ, sự kiện ngữ nghĩa chỉ có dấu vết chứ không có mạch chính (State Overwrite vs. Delta Events)

* **Hiện tượng**: Data Agent và chuỗi dữ liệu không hoàn toàn thiếu sự kiện Delta, thực tế đã có:
  - `state_changes`
  - `relationship_events`
  - `timeline_events`
  - `world_rules`
  - `open_loops`
  - `reader_promises`

  Trong đó ở mặt sự kiện quan hệ, trong mã đã có bảng `relationship_events` đầy đủ hơn `relationships_new`, năng lực cấu trúc hóa khá mạnh; nhưng tổng thể các sự kiện này vẫn phân tán ở các tầng khác nhau như `state`, `index`, `memory`, không có canonical event log thống nhất. Mạch chính của hệ thống vẫn nghiêng về "cập nhật projection trạng thái" chứ không phải "cập nhật theo sự kiện".
* **Tác hại**: kết quả là hệ thống ghi được "đã thành Kim Đan", nhưng rất khó diễn đạt thống nhất "đột phá thế nào, tiêu hao tài nguyên gì, gây dị tượng gì, lần đột phá này nên sửa quy tắc thế giới tầng trên ra sao". Vì vậy hệ thống không tự nhận biết và kích hoạt được việc nâng cấp thiết lập hay mở rộng ngưỡng hệ thống sức mạnh, model vẫn phải đoán trần chiến lực hiện tại như thầy bói xem voi.

---

## Tổng kết

Trước khi có ràng buộc hợp đồng đi trước của `Story Intelligence System Spec`, hệ thống không hoàn toàn "chạy trần" nhờ model lớn, mà đã dựa vào nhiều trung tâm bán thành phẩm để **chắp vá**:

- `context_manager` + `context_ranker` lo tổng hợp ngữ cảnh và sắp ưu tiên
- `genre_*` lo chuẩn hóa thể loại và dựng chân dung
- `state_manager` lo ghi ngược trạng thái có cấu trúc (gồm đồng bộ ghi đôi JSON + SQLite)
- `memory writer / orchestrator` lo lắng đọng dữ kiện dài hạn
- `override_contracts` lo ghi nhận vi phạm nợ sức hút đọc tiếp (phôi thai của Override Ledger)

Nhưng các năng lực này chưa được gom thành một hệ dữ kiện truyện thống nhất.

Vì vậy, vấn đề căn bản nhất của hệ thống hiện tại không phải "model chưa đủ mạnh", mà là:

**Hệ thống đã có nhiều tầng cấu trúc cục bộ (gồm phôi thai Override Contract và nền sự kiện Delta), nhưng chưa có hợp đồng truyện thống nhất (Story Contract), mạch chính nộp chương thống nhất (Commit Chain) và sổ cái tiến hóa thống nhất phủ toàn bộ thiết lập thế giới (Override Ledger).**

Đây chính là giá trị cốt lõi của kiến trúc mới:

- Sinh hợp đồng JSON `Master / Volume / Chapter` có ràng buộc mạnh
- Lập sổ cái Override tường minh
- Cho đủ lằn ranh đỏ tuyệt đối, ranh giới hệ thống và miền khử nhập nhằng từ trước
- Hạ `state / index / summary / memory / RAG` từ "nguồn chân lý rải rác" xuống "tầng projection sau khi nộp hợp đồng"

Chỉ khi cung cấp đầu vào hoàn hảo, không nhập nhằng, truy được nguồn và nhất quán trước sau, model lớn mới tạo ra truyện dài kỳ chất lượng cao một cách liên tục và ổn định.
