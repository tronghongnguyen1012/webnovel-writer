# Thiết kế tái cấu trúc Skills và các khoảng thiếu Reference của Webnovel Writer

> Ngày: 2026-04-09
> Trạng thái: bản thảo v4.3 (v4.2 + sửa 3 chỗ theo lượt review thứ hai của Codex)
> Mục tiêu: với tiền đề Claude đã có trí tuệ chung và năng lực viết chung, tái cấu trúc hệ `skills/`, và đưa danh sách khoảng thiếu cho việc bổ sung `references/` về sau.

---

## 1. Vì sao phải viết một spec mới

### 1.1 Quan hệ với spec v6

Spec này là phần **bổ sung** cho `2026-04-02-harness-v6-design.md` (v7), không thay thế.

- **spec v6** giải quyết kiến trúc quy trình chính: bỏ/gộp, máy trạng thái, memory contract, quy trình thẩm định, tiêu chuẩn kết thúc chuyển đổi. Phase 1/2A/3/4 đã hoàn thành.
- **Spec này** giải quyết việc gom hệ tài liệu sau khi v6 xong: skills rút gọn thế nào, references thiết kế và bổ sung ra sao.
- **Về nguyên tắc thiết kế reference** (hé lộ dần, nội dung ba tầng, nạp khi cần, kho tri thức hai đường ray, v.v.), lấy spec này làm chuẩn.

Các quyết định thiết kế sau của spec v6 được spec này kế thừa, không đổi:
- Quy trình Write Step 0.5-6 và máy trạng thái
- Một agent reviewer + vòng lặp sửa blocking
- Giao diện memory contract v0/v1
- Bản thảo trường dàn ý chương và phân tầng `writer_exposure_policy`

### 1.2 Vấn đề hiện tại

Spec harness v6 cũ chủ yếu giải quyết việc chuyển đổi (nay phần lớn đã xong). Vấn đề thật sự hiện nay đã chuyển từ "thiếu năng lực quy trình chính" sang "hệ tài liệu chưa đủ gom gọn":

1. Phong cách cấu trúc của `skills/` lẫn lộn, có cái như SOP mạch chính, có cái như sổ tay lệnh, có cái như spec nhỏ.
2. Trách nhiệm của `references/` không ổn định: có phần lặp lại thường thức Claude vốn đã biết, có phần lại thiếu ràng buộc then chốt nhắm vào khuyết điểm của mô hình.
3. Ranh giới giữa `skills`, `references`, `scripts` chưa đủ rõ, dẫn tới thông tin trùng lặp, chi phí bảo trì cao, hướng bổ sung mơ hồ.
4. Bù khuyết điểm mô hình trong bối cảnh truyện mạng chưa đủ, như dùng lại tên nhân vật, dùng lại môtíp rập khuôn, từ vựng thể loại trôi dạt, giọng đối thoại na ná nhau.

Vì vậy cần một spec mới, không kéo dài câu chuyện "chuyển đổi" nữa, mà trả lời một câu hỏi trực tiếp hơn:

**Với tiền đề Claude đã đủ thông minh, hệ thống này còn cần những skills tối thiểu nào, và những khoảng thiếu references nào đáng bổ sung?**

---

## 2. Triết lý thiết kế cốt lõi

### 2.1 Claude đủ thông minh

Tiền đề mặc định: Claude đã có các năng lực sau, không cần dạy lại trong tài liệu skill:
- Năng lực viết chung
- Năng lực tổng kết, chắt lọc, trau chuốt chung
- Kỹ thuật tự sự và thường thức xây dựng nhân vật phổ biến
- Năng lực kỹ thuật phần mềm và đọc ghi tệp thông thường
- Năng lực chung kiểu "hỏi người dùng thế nào", "tổ chức bước ra sao", "kiểm tra thế nào"

Vì vậy `skills` và `references` không nên chở những thường thức này.

### 2.2 Tài liệu chỉ bù phần "Claude không ổn định, không biết, dễ làm sai"

Nội dung nên giữ trong tài liệu phải thỏa ít nhất một điều sau:
- **Tri thức riêng của dự án**: trường trạng thái, CLI, đường dẫn tệp, hợp đồng, vị trí sản phẩm riêng của repo này.
- **Bù khuyết điểm mô hình**: điểm Claude hay sai với tần suất cao, không thể giải quyết ổn định bằng thường thức.
- **Ràng buộc riêng của thể loại/nền tảng**: yêu cầu đặc thù, sở thích văn phong, vùng cấm trong bối cảnh truyện mạng.
- **Cổng quy trình**: thứ tự bước, điều kiện kiểm chứng, khôi phục lỗi bắt buộc phải thỏa tường minh.
- **Tham khảo giá trị cao**: ví dụ thật, phản ví dụ, quy tắc đặt tên, ràng buộc chống khuôn mẫu, v.v.

Thông tin không thỏa các điều trên thì về nguyên tắc không nên xuất hiện trong `skills` hay `references`.

### 2.3 Bốn nguyên tắc thiết kế Reference

Bốn nguyên tắc sau là ràng buộc cốt lõi của thiết kế hệ reference, mọi quyết định thêm, giữ, xóa reference đều phải căn cứ vào đây.

#### Nguyên tắc 1: hé lộ dần

Reference không tổ chức theo "chủ đề tri thức", mà theo "skill nào, step nào khi chạy cần chỉ dẫn gì".

- Mỗi reference **cố gắng** ánh xạ được tới ít nhất một skill + step cụ thể.
- Nếu là bù khuyết điểm chung cho nhiều skill, phải nêu rõ **bối cảnh phục vụ chính** và **bối cảnh phục vụ phụ**.
- Chiến lược nạp tham chiếu của skill phải viết rõ "Step N gặp điều kiện X thì nạp reference Y".

#### Nguyên tắc 2: phân cấp nội dung ba tầng

Trong cùng một tệp reference, nội dung tổ chức theo ba tầng:

| Tầng | Tính chất | Giải thích | Ví dụ |
|------|------|------|------|
| **Tầng nhắc nhở** | Claude biết, nhưng khi viết dài dễ quên hoặc thực hiện không ổn định | Mục nhẹ, có tác dụng "đừng quên" | "Đừng để cả dàn nhân vật nói văn viết", "đừng kết đoạn nào cũng bằng câu tổng kết" |
| **Tầng bù khuyết điểm** | Điểm yếu có hệ thống của Claude, không giải quyết được bằng thường thức | Cần điều cấm, phương án thay thế, tiêu chuẩn phán đoán rõ ràng | Chống tên na ná nhau, thay mẫu cố định "chậm rãi/nhàn nhạt/khẽ", phát hiện cấu trúc bốn khúc khép kín |
| **Tầng bổ sung tri thức** | Claude biết nhưng chưa đủ sâu/đủ toàn diện, cần nạp tri thức lĩnh vực | Cung cấp kỹ pháp, mô thức, ví dụ đạt/tránh riêng của truyện mạng | Kỹ pháp móc câu sức hút đọc tiếp, mô thức nhịp theo thể loại, trích đoạn truyện thật |

Ba tầng xếp từ trên xuống trong tệp, khi nạp có thể cắt độ sâu theo ngân sách token.

#### Nguyên tắc 3: nạp có điều kiện, khi cần

Reference chỉ nạp khi chương/nhiệm vụ hiện tại thật sự kích hoạt bối cảnh tương ứng.

- Chương này không có chiến đấu → không nạp tham khảo miêu tả chiến đấu
- Chương này không có nhân vật mới ra sân lần đầu → không nạp tham khảo đặt tên
- Chương này không có nhảy thời gian → không nạp tham khảo chuyển tiếp thời gian

Chiến lược nạp tham chiếu của skill phải viết rõ **điều kiện kích hoạt**, không phải "lần nào cũng nạp hết".

#### Nguyên tắc 4: độ mịn ưu tiên khớp miền vấn đề ổn định

**Tệp md**: ưu tiên tổ chức theo miền vấn đề ổn định, điểm quyết định ổn định, không cắt máy móc thành mảnh cực nhỏ. Chỉ khi các bối cảnh thật sự xung đột mới tách nhỏ thêm.

**Tìm kiếm CSV**: tập kết quả một lần tìm bằng độ mịn của một nhiệm vụ con (một bảng CSV chứa được mục của nhiều nhiệm vụ con, lọc bằng tìm kiếm).

- Step này cần đặt tên → chỉ trả về mục liên quan đặt tên
- Step này cần miêu tả chiến đấu → chỉ trả về mục liên quan chiến đấu
- Không mở rộng tới tri thức "có liên quan nhưng hiện chưa cần"

### 2.4 references không phải càng ít càng tốt, mà càng "bù khoảng thiếu" càng tốt

Lượt này không theo đuổi việc ép số lượng references. Tiêu chuẩn phán đoán không phải "tệp có giảm không", mà là:

**Reference đó có thật sự bù đúng khoảng thiếu về độ ổn định của Claude hoặc khoảng thiếu tri thức riêng của dự án không.**

Vì vậy:
- Nếu references hiện có thừa thì xóa hoặc gộp.
- Nếu references hiện có thiếu, mà sự thiếu đó gây lỗi một cách ổn định, thì thêm mới.
- Lý do thêm reference phải nói rõ "nó bù khoảng thiếu nào".

Ví dụ:
- Quy tắc đặt tên nhân vật
- Vùng cấm đặt tên riêng của thể loại
- Khác biệt giọng đối thoại trong truyện mạng
- Giọng khuôn mẫu thường gặp của thể loại cụ thể và danh sách né hố

Những thứ này đều là thêm mới hợp lý.

### 2.5 skills là cửa vào luồng công việc, không phải bách khoa

`SKILL.md` phụ trách:
- Định nghĩa bối cảnh áp dụng
- Tổ chức thứ tự thực thi
- Chỉ định đầu vào đầu ra cần thiết
- Chỉ rõ lúc nào đọc reference nào
- Định nghĩa quy tắc kiểm chứng và khôi phục

`SKILL.md` không phụ trách:
- Trải ra lượng lớn phương pháp luận thường thức
- Chở trọn kho ví dụ mẫu
- Giảng kỹ hiện thực bên trong của script
- Biến thành "giáo trình toàn thư cỡ nhỏ"

### 2.6 Ưu tiên bản địa hóa và ngôn ngữ truyện mạng

Hệ thống này phục vụ việc viết truyện mạng, ngôn ngữ tài liệu ưu tiên từ vựng của lĩnh vực truyện mạng. Nguyên tắc như sau:
- Phần trình bày trong thân tài liệu mặc định dùng ngôn ngữ của người viết.
- Ưu tiên danh từ chuyên dùng của truyện mạng: dàn ý chương, dàn ý quyển, móc câu, điểm sảng, vi trả thưởng, sức hút đọc tiếp, quên thiết lập, độc điểm, xung đột thiết lập, v.v.
- Tên trường, lệnh con CLI, frontmatter, JSON key, tên giao thức giữ tiếng Anh cần thiết.
- Cùng một khái niệm cố gắng chỉ giữ một tên gọi chính.

#### Bản địa hóa phân loại thể loại

Thư mục `genres/` hiện dùng tên tiếng Anh (`xuanhuan`, `realistic`, v.v.), lượt này cần thống nhất thành tên thể loại bản địa. **Bản đầu tiên hiện mặc định lấy phân loại thể loại của Cà Chua (Tomato Novel) làm chuẩn ánh xạ**, về sau cho phép mở rộng tầng ánh xạ nền tảng.

**Nam tần:** Đô thị, Huyền huyễn, Tiên hiệp, Kỳ huyễn, Võ hiệp, Lịch sử, Quân sự, Khoa huyễn, Huyền nghi, Trò chơi, Thể thao, Light novel
**Nữ tần:** Hiện ngôn, Cổ ngôn, Huyễn ngôn, Huyền nghi, Light novel

Cột `Thể loại áp dụng` trong kho tri thức CSV dùng các tên trên. `Tất cả` nghĩa là không giới hạn thể loại.

Quan hệ ánh xạ của thư mục `genres/` hiện có:

| Tên thư mục hiện có | Thể loại Cà Chua tương ứng |
|-----------|------------|
| `xuanhuan/` | Huyền huyễn |
| `realistic/` | Đô thị |
| `dog-blood-romance/` | Hiện ngôn |
| `rules-mystery/` | Huyền nghi |
| `period-drama/` | Cổ ngôn, Lịch sử |
| `zhihu-short/` | Truyện ngắn / Light novel (ánh xạ tạm) |

---

## 3. Trách nhiệm phân tầng tài liệu

Lượt này chỉ tái cấu trúc ba tầng:
- `skills/`
- `references/`
- `scripts/`

### 3.1 skills phụ trách gì

`skills` phụ trách:
- Cửa vào nhiệm vụ và bối cảnh áp dụng
- Các bước của quy trình chính
- Điều kiện đi trước
- Chiến lược nạp references cần thiết
- Sản phẩm giao và tiêu chuẩn thành công
- Quy tắc khôi phục lỗi và chạy bù

`skills` không phụ trách:
- Giảng dạy phương pháp luận dài dòng
- Kho tình huống đầy đủ
- Dạy bù thường thức cho mô hình
- Giải thích lặp lại hiện thực script tầng dưới

### 3.2 references phụ trách gì

`references` phụ trách (tuân theo bốn nguyên tắc ở §2.3):
- Chỉ dẫn nhiệm vụ con gắn với skill + step cụ thể
- Bù khuyết điểm tần suất cao mà Claude không ổn định (tầng bù khuyết điểm)
- Điểm thực thi Claude biết nhưng dễ quên (tầng nhắc nhở)
- Bổ sung tri thức lĩnh vực Claude biết nhưng chưa đủ sâu (tầng bổ sung tri thức)
- Quy chuẩn riêng của dự án (CLI, trường, đường dẫn, v.v.)
- Ví dụ đạt/tránh giá trị cao (trích đoạn truyện thật)
- Quy tắc riêng theo thể loại và danh sách vùng cấm

`references` không phụ trách:
- Thường thức viết chung (phần Claude đã biết và thực hiện ổn định)
- Khái quát phương pháp luận to mà rỗng
- Mẫu cấu trúc không kèm tiêu chuẩn phán đoán
- Chất đống tri thức không gắn với step nào

### 3.3 scripts phụ trách gì

`scripts` phụ trách:
- Thao tác ổn định dễ sai, thực thi được, kiểm chứng được
- Các bước lập trình được như xử lý dữ liệu, kiểm chứng, sinh, chuyển đổi, lập chỉ mục

`scripts` không phụ trách:
- Thay thiết kế quy trình của skill
- Chở phần giải thích nghiệp vụ chính
- Thay phần diễn giải quy tắc lĩnh vực của reference

### 3.4 Điều kiện kích hoạt script hóa

Khi gặp bất kỳ tình huống nào sau đây, ưu tiên đánh giá xem có nên script hóa không, thay vì viết thêm skill hay reference:

1. Cùng một thao tác được nhiều skill gọi lặp lại
2. Thành bại phán đoán được bằng chương trình
3. Mô tả bằng tay quá dài và dễ hiểu lầm
4. Cần lọc / tìm kiếm / kiểm tra ổn định
5. Cái giá khi sai khá cao, và muốn tránh dựa vào trí nhớ thực thi thủ công

---

## 4. Nguyên tắc viết lại của lượt này

### 4.1 Không viết tài liệu mẫu trừu tượng trước, thiết kế thẳng từng skill

Lượt này không cho ra "mẫu skill thống nhất" trước. Lý do:
- Chức năng các skill khác nhau rất nhiều.
- Viết mẫu trừu tượng trước dễ hội tụ quá sớm, ngược lại bó buộc thiết kế.
- Hiện phù hợp hơn là tái cấu trúc skill hiện có theo hướng vấn đề.

Nhưng mọi skill sau khi viết lại đều phải đạt các yêu cầu chung sau:
- Bối cảnh áp dụng rõ
- Điều kiện đi trước rõ
- Tuyến chính của quy trình rõ
- Chiến lược nạp references rõ
- Quy tắc kiểm chứng và khôi phục rõ
- Thân tài liệu bản địa hóa, dùng ngôn ngữ truyện mạng

### 4.2 Skill trước, thân reference sau

Thứ tự lượt này cố định là:
1. Nêu rõ trách nhiệm và cấu trúc từng skill trước.
2. Rồi liệt kê nó thiếu tệp reference nào.
3. Thân references bổ sung từng cái ở giai đoạn sau.

Vì vậy trong spec này, references chỉ viết:
- Tên tệp
- Tác dụng
- Loại khuyết điểm giải quyết
- Skill sở hữu

Không trải ra thiết kế nội dung toàn văn.

### 4.3 Tiêu chuẩn phán đoán khi thêm reference

Thêm reference phải thỏa đồng thời:

1. **Kiểm tra gắn kết**: chỉ ra được "skill nào, step nào, với điều kiện gì thì nạp nó"; nếu là reference chung nhiều skill, phải viết rõ bối cảnh phục vụ chính và phụ.
2. **Kiểm tra khoảng thiếu**: trong nhiệm vụ con này Claude hiện sai một cách ổn định (bù khuyết điểm), dễ quên (nhắc nhở), hay thiếu tri thức (bổ sung); ít nhất trúng một loại.
3. **Kiểm tra độc lập**: chỉ dẫn này có đúng là không thể phủ tự nhiên bằng một hai câu trong quy trình chính của skill không; giải quyết nội tuyến được thì không lập tệp riêng.
4. **Kiểm tra cần thiết**: nếu không thêm reference này, lỗi có lặp lại ổn định không; nếu không thì ưu tiên giải quyết bằng quy trình skill, script hoặc cơ chế kiểm chứng.

Qua cả bốn mới thêm.

### 4.4 Yếu tố cấu trúc thân Skill bắt buộc có

Ngoài yêu cầu chung ở §4.1, phân tầng theo ưu tiên:

- **Skills P0**: bắt buộc có ba mục cờ đỏ / lỗi thường gặp, chuỗi ưu tiên, cửa cây quyết định
- **Skills P1**: ít nhất có tường minh 1-2 mục trong đó
- **Skills P2**: dùng khi cần, không ép

#### Khối cờ đỏ / lỗi thường gặp

Mỗi skill mạch chính phải có một danh sách "lỗi thường gặp" riêng, mô tả **lỗi tư duy thật Claude sẽ mắc** chứ không phải lệnh cấm trừu tượng.

Ví dụ (`webnovel-write`):

```text
## Lỗi thường gặp
- ❌ Thấy chương này đơn giản thì bỏ qua thẩm định Step 3
- ❌ Step 5 thất bại mà bắt đầu ngay chương sau (trạng thái vẫn ở chapter_reviewed)
- ❌ Đọc một lần hết mọi reference rồi mới bắt đầu viết
- ❌ Có blocking issue nhưng thấy "không nghiêm trọng" thì bỏ qua
- ❌ Lấy việc tệp tồn tại thay cho phán đoán chapter_status
- ❌ Khi trau chuốt lại đổi thứ tự sự kiện hoặc thiết lập
```

#### Chuỗi ưu tiên

Khi nhiều nguồn chỉ thị xung đột, skill phải viết rõ thứ tự phân xử:

```text
1. Yêu cầu rõ ràng của người dùng (cao nhất)
2. Máy trạng thái / cổng cứng của quy trình (chapter_status, blocking)
3. Ràng buộc riêng của dự án (bộ thiết lập, cốt truyện đã có)
4. Luồng công việc mặc định của skill
5. Đề nghị của reference (thấp nhất)
```

#### Cửa cây quyết định

Thân skill không chỉ là danh sách bước tuyến tính, mà phải có phán đoán quyết định ở đầu quy trình hoặc nhánh then chốt. Ít nhất phủ:
- Trường hợp nào đi tiếp bước sau
- Trường hợp nào chặn
- Trường hợp nào lùi về bước trước
- Trường hợp nào cần người dùng phân xử

---

## 5. Ma trận tổng quan kỹ năng

| Skill | Vấn đề chính hiện tại | Mục tiêu viết lại | Cần bổ sung references | Ưu tiên |
|------|--------------|----------|-----------------|--------|
| `webnovel-write` | Mạch chính quá nặng, đã chồng rất nhiều quy tắc; cần nêu rõ hơn ranh giới quy trình chính và tham chiếu | Làm skill tổng điều khiển mạch chính, chỉ giữ quy trình chính, cổng, sản phẩm giao, quy tắc khôi phục | Cao | P0 |
| `webnovel-review` | Cấu trúc khá gọn, nhưng cần nối rõ hơn với reviewer / review-pipeline / máy trạng thái | Thành cửa vào quy trình thẩm định độc lập, gom báo cáo và xử lý chặn | Trung bình | P0 |
| `webnovel-plan` | Nhiều nội dung, tầng lớp lẫn lộn, vừa quy tắc vừa giải thích tham khảo | Gom thành cửa vào quy trình quy hoạch, rõ nút có cấu trúc và quy hoạch cấp quyển | Cao | P0 |
| `webnovel-init` | Quá nặng, như mini-spec; thu thập tương tác, quy tắc, tư liệu trộn chung | Gom thành skill luồng khởi tạo, tri thức phức tạp hạ xuống reference | Cao | P1 |
| `webnovel-query` | Logic truy vấn rõ, nhưng tài liệu như sổ tay thao tác; có thể giảm phơi bày lệnh tầng thấp | Gom thành skill truy vấn / phân tích | Trung bình | P1 |
| `webnovel-dashboard` | Quá nhẹ, như giải thích lệnh khởi động; thiếu cấu trúc kiểm chứng và khôi phục lỗi | Gom thành skill khởi động công cụ | Thấp | P2 |
| `webnovel-learn` | Quá nhẹ, như giải thích lệnh; thiếu ranh giới và quy tắc khôi phục | Gom thành skill ghi nhận nhẹ | Thấp | P2 |

---

## 6. Phương án cải tạo từng skill

### 6.1 `webnovel-write`

#### Vấn đề hiện tại
- Chở quá nhiều chi tiết, dễ tiếp tục phình ra.
- Một số nội dung reference vẫn nghiêng về "giải thích phương pháp luận", chưa hạ xuống hết.
- Đã có cổng máy trạng thái, nhưng cấu trúc vẫn nghiêng về to và đủ thứ.

#### Mục tiêu viết lại
- Nêu rõ nó là **skill tổng điều khiển mạch chính**.
- Giữ: quy trình chính, đẩy trạng thái, quy tắc chặn, references cần thiết, sản phẩm giao, quy tắc khôi phục.
- Nêu rõ không chở: chi tiết đặt tên, phương pháp luận phong cách đối thoại, kho tên theo thể loại, kho ví dụ môtíp; những thứ này phải hạ xuống references.

#### Thay đổi cấu trúc
Đề nghị thân chỉ giữ các khối sau:
1. Mục tiêu và bối cảnh áp dụng
2. Lỗi thường gặp (khối cờ đỏ §4.4)
3. Chuỗi ưu tiên (§4.4)
4. Điều kiện đi trước và chuẩn bị môi trường
5. Chiến lược nạp tham chiếu (cấp Step, gồm điều kiện kích hoạt tìm kiếm CSV)
6. Quy trình chính (Step 0.5-6, gồm cửa cây quyết định)
7. Quy tắc đẩy trạng thái và chặn
8. Cổng kiểm tra đủ điều kiện
9. Kiểm chứng và bàn giao
10. Khôi phục khi lỗi

#### Bảng đi/ở của từng đoạn trong SKILL.md hiện tại

| Đoạn hiện tại | Xử lý | Lý do |
|---------|------|------|
| Mục tiêu | Giữ | Định nghĩa cốt lõi |
| Nguyên tắc thực thi | Giữ | Ràng buộc cứng của cổng |
| Định nghĩa chế độ | Giữ | Phân biệt tiêu chuẩn / fast / minimal |
| Cấp nạp tham chiếu (L0/L1/L2) | Giữ | Chiến lược nạp khi cần |
| Danh sách References | Viết lại | Tổ chức theo điều kiện kích hoạt của Step, thêm giải thích nạp có điều kiện |
| Chiến lược công cụ | Giữ, tinh giản | Chỉ giữ cửa CLI, không trải chi tiết tham số |
| Giai đoạn chuẩn bị | Giữ | preflight + biến môi trường |
| Step 0.5-6 | Giữ | Quy trình cốt lõi |
| Danh sách tham khảo theo vấn đề | Hạ xuống | Chuyển sang reference index hoặc điều kiện kích hoạt trong Step |
| Cổng kiểm tra đủ điều kiện | Giữ | Đã chuyển sang máy trạng thái |
| Kiểm chứng và bàn giao | Giữ | Đã dùng chapter_status |
| Xử lý lỗi | Giữ | Quy tắc chạy bù |

#### Gắn kích hoạt references

Lấy bốn nguyên tắc ở §2.3 làm chuẩn, tổ chức theo Step + điều kiện kích hoạt. **Tệp md thì Read trực tiếp, CSV thì lấy khi cần qua script tìm kiếm.**

##### md bắt buộc đọc (Read trực tiếp)

| Step | Điều kiện kích hoạt | Reference nạp |
|------|---------|-----------------|
| Step 1 | Mỗi lần chạy | `references/reading-power-taxonomy.md`, `references/genre-profiles.md`, `skills/webnovel-write/references/style-variants.md` |
| Step 2 | Mỗi lần chạy | `references/shared/core-constraints.md`, `skills/webnovel-write/references/anti-ai-guide.md` |
| Step 4 | Mỗi lần chạy | `skills/webnovel-write/references/polish-guide.md`, `skills/webnovel-write/references/writing/typesetting.md`, `skills/webnovel-write/references/style-adapter.md` |

##### Tìm kiếm CSV (gọi `reference_search.py`)

| Step | Điều kiện kích hoạt | Tham số tìm kiếm |
|------|---------|---------|
| Step 2 | Chương này có nhân vật mới ra sân lần đầu | `--skill write --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre {thể loại}` |
| Step 2 | Chương này có cảnh chiến đấu / đối đầu | `--skill write --query "miêu tả chiến đấu" --genre {thể loại}` |
| Step 2 | Chương này có đối thoại nhiều nhân vật | `--skill write --query "giọng đối thoại phân biệt khẩu khí"` |
| Step 2 | Chương này có miêu tả tình cảm / tâm lý | `--skill write --query "miêu tả tình cảm tâm lý"` |
| Step 2 | Chương này chạm môtíp tần suất cao | `--skill write --table Cách-viết-cảnh --query "{loại môtíp}"` |
| Step 4 | Có ai_flavor issue | `--skill write --query "mùi AI phản ví dụ thay thế"` |

#### Nhu cầu scripts
- Tạm chưa thêm script làm điều kiện đi trước.
- Nếu sau này thấy kiểm tra đặt tên lập trình được, có thể thêm script kiểm tra tên nhẹ.

#### Điểm nghiệm thu
- Đường đọc quy trình chính ngắn đi rõ rệt
- Mỗi bước chỉ nạp references tương ứng khi thỏa điều kiện kích hoạt
- Logic máy trạng thái và sản phẩm giao không bị yếu đi
- Thân skill không còn trải ra đoạn dài đề nghị viết mang tính thường thức

---

### 6.2 `webnovel-review`

#### Vấn đề hiện tại
- Quy trình rõ, nhưng ranh giới với `reviewer` / `review-pipeline` / ghi báo cáo xuống đĩa còn rõ hơn được.
- Logic chặn và làm lại có thể nêu rõ hơn thành "workflow kiểu thẩm định".

#### Mục tiêu viết lại
- Thành skill thẩm định độc lập: từ nhập chương tới xuất báo cáo thẩm định, ghi vào kho, ghi ngược bản ghi.
- Không chở quá nhiều lý thuyết thẩm định; lý thuyết giao cho reviewer và references.

#### Thay đổi cấu trúc
Giữ:
1. Bối cảnh áp dụng
2. Lỗi thường gặp (§4.4)
3. Chuỗi ưu tiên (§4.4)
4. Phân giải gốc dự án
5. Nạp tham chiếu
6. Gọi reviewer (gồm cây quyết định: blocking → làm lại / override)
7. Sinh báo cáo và ghi vào kho
8. Xử lý blocking và quyết định của người dùng
9. Tiêu chuẩn thành công và quy tắc khôi phục

#### Gắn kích hoạt references

##### md bắt buộc đọc

| Step | Điều kiện kích hoạt | Reference nạp |
|------|---------|-----------------|
| Step 2 (nạp tham khảo) | Mỗi lần chạy | `references/shared/core-constraints.md`, `references/review-schema.md` |
| Step 6 (xử lý chặn) | Có blocking issue cần người dùng quyết | `references/review/blocking-override-guidelines.md` |

##### Tìm kiếm CSV

| Step | Điều kiện kích hoạt | Tham số tìm kiếm |
|------|---------|---------|
| Step 4 (gọi reviewer) | Số ai_flavor issue ≥ 3 | `--skill review --query "mùi AI phản ví dụ thay thế"` |

#### Nhu cầu scripts
- Không thêm script cho quy trình chính.
- Về sau nếu việc kiểm lại độc lập cần giao diện ổn định, có thể xét thêm `review-ai-flavor-check.py`.

#### Điểm nghiệm thu
- Đường xử lý chặn rõ
- Đường dẫn sản phẩm thẩm định ổn định
- Không lặp lại các chiều kiểm tra chi tiết của chính reviewer

---

### 6.3 `webnovel-plan`

#### Vấn đề hiện tại
- Tài liệu cùng lúc gánh: bổ sung thiết lập, tiết tấu quyển, dòng thời gian, dàn ý chương, quy chuẩn nút, ghi ngược thiết lập.
- Nhiều quy tắc hợp làm reference, không hợp ở thân skill chính.

#### Mục tiêu viết lại
- Thành **cửa vào quy trình quy hoạch chính**, nhấn mạnh:
  - Mục tiêu cấp quyển
  - Ràng buộc cứng về dòng thời gian
  - Quy trình tách chương theo lô
  - Sản phẩm nút có cấu trúc
- Hạ nhịp theo thể loại, thiết kế xung đột, v.v. xuống reference.

#### Thay đổi cấu trúc
Đề nghị cấu trúc chính là:
1. Mục tiêu và phạm vi áp dụng
2. Lỗi thường gặp (khối cờ đỏ §4.4)
3. Chuỗi ưu tiên (§4.4)
4. Điều kiện đi trước
5. Chiến lược nạp tham chiếu
6. Quy trình quy hoạch chính (Step 1-9, gồm cửa cây quyết định)
7. Yêu cầu sản phẩm nút có cấu trúc
8. Điều kiện thất bại cứng
9. Quy tắc khôi phục

#### Gắn kích hoạt references

##### md bắt buộc đọc

| Step | Điều kiện kích hoạt | Reference nạp |
|------|---------|-----------------|
| Tách dàn ý chương | Mỗi lần chạy | `references/outlining/plot-signal-vs-spoiler.md` |

##### Tìm kiếm CSV

| Step | Điều kiện kích hoạt | Tham số tìm kiếm |
|------|---------|---------|
| Quy hoạch cấp quyển | Mỗi lần chạy | `--skill plan --table Cách-viết-cảnh --query "cấu trúc cấp quyển chức năng tự sự"` |
| Tách dàn ý chương | Có nhân vật mới | `--skill plan --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre {thể loại}` |

#### Nhu cầu scripts
- Tạm chưa thêm.
- Về sau nếu kiểm chứng dòng thời gian tiếp tục phức tạp, có thể xét bổ sung script kiểm tra độc lập.

#### Điểm nghiệm thu
- Quy trình chính giống "cửa vào quy hoạch" hơn, không phải "giáo trình toàn tập"
- Tri thức thể loại và xung đột hạ rõ rệt xuống references
- Quy tắc lô, nút, dòng thời gian rõ và tập trung

---

### 6.4 `webnovel-init`

#### Vấn đề hiện tại
- Khối lượng quá lớn, gần như mini-spec.
- Thu thập từ người dùng, chiến lược thể loại, ràng buộc sáng tạo, chỉ mục tư liệu trộn chung.

#### Mục tiêu viết lại
- Thành **luồng phỏng vấn và sinh khi khởi tạo**.
- Skill chính chỉ giữ quy trình thu thập thông tin, cổng đủ điều kiện, sinh và kiểm chứng.
- Tri thức thể loại, đặt tên, điểm bán, ràng buộc sáng tạo hạ xuống references.

#### Thay đổi cấu trúc
Đề nghị cấu trúc chính là:
1. Mục tiêu và bối cảnh áp dụng
2. Nguyên tắc tương tác
3. Quy trình thu thập theo bước
4. Cổng đủ điều kiện
5. Các bước sinh
6. Kiểm chứng và bàn giao
7. Quay lui tối thiểu

#### Gắn kích hoạt references

##### md bắt buộc đọc

| Step | Điều kiện kích hoạt | Reference nạp |
|------|---------|-----------------|
| Thu thập điểm bán / thể loại | Mỗi lần chạy | `references/genre-profiles.md` |

##### Tìm kiếm CSV

| Step | Điều kiện kích hoạt | Tham số tìm kiếm |
|------|---------|---------|
| Thu thập tên | Người dùng bắt đầu đặt nhân vật / tên truyện / tên thế lực | `--skill init --table Quy-tắc-đặt-tên --query "{đối tượng đặt tên} {thể loại}" --genre {thể loại}` |

Ghi chú: `title-patterns-and-anti-patterns.md` và `protagonist-flaw-patterns.md` ban đầu không đưa trực tiếp vào danh sách khoảng thiếu lượt này, về sau đo thực tế thấy khuyết điểm ổn định thì bù lại.

#### Nhu cầu scripts
- Tạm chưa thêm, vẫn dùng `init_project.py` hiện có là chính.

#### Điểm nghiệm thu
- Thân skill gọn đi rõ rệt
- Quy trình tương tác rõ hơn
- Chi tiết sáng tạo / thể loại / đặt tên hạ xuống

---

### 6.5 `webnovel-query`

#### Vấn đề hiện tại
- Bản thân quy trình truy vấn hợp lý, nhưng phong cách tài liệu nghiêng về sổ tay thao tác.
- Phơi bày khá nhiều bước tầng thấp, có thể nhấn mạnh hơn "nhận diện loại truy vấn + chọn nguồn dữ liệu + định dạng đầu ra".

#### Mục tiêu viết lại
- Thành **skill truy vấn / phân tích**.
- Nhấn mạnh:
  - Nhận diện ý định truy vấn
  - Nạp reference khi cần
  - Đọc lượng dữ liệu tối thiểu cần thiết
  - Xuất câu trả lời có cấu trúc

#### Thay đổi cấu trúc
Đề nghị giữ:
1. Use when
2. Bảo vệ gốc dự án
3. Nhận diện loại truy vấn
4. Cấp nạp tham chiếu
5. Quy trình truy vấn
6. Định dạng đầu ra
7. Ranh giới

#### Gắn kích hoạt references

Không có nhu cầu cứng phải thêm. Nhu cầu tham khảo của skill query hiện nay chủ yếu là tri thức riêng của dự án (cách dùng CLI, nguồn dữ liệu), đã đưa nội tuyến vào skill.

Ghi chú: `entity-alias-resolution.md`, `foreshadowing-urgency-rules.md` tạm xếp làm ứng viên, chờ đo thực tế nếu đầu ra không ổn định thì bù lại.

#### Nhu cầu scripts
- Không có nhu cầu cứng phải thêm.

#### Điểm nghiệm thu
- Giống luồng truy vấn hơn, không phải bản hướng dẫn dài
- Phong cách đầu ra thống nhất

---

### 6.6 `webnovel-dashboard` (P2, tóm tắt hướng)

Gom thành **skill khởi động công cụ**: bổ sung đủ kiểm tra môi trường, các bước khởi động, phán định thành công, xử lý sự cố thường gặp. P2 không ép bộ ba, không gắn reference riêng, tính năng hiện có cơ bản đã tự khép kín.

---

### 6.7 `webnovel-learn` (P2, tóm tắt hướng)

Gom thành **skill ghi nhận nhẹ**: trọng điểm nêu rõ lúc nào ghi, cấu trúc đầu vào, lũy đẳng / khử trùng, định dạng ghi ngược, xử lý lỗi. P2 không ép bộ ba, có bổ sung `pattern-taxonomy` hay không tùy đo thực tế.

---

## 7. Thiết kế hệ Reference (hai đường ray)

Reference lượt này dùng **hai đường ray**: loại quy trình bắt buộc đọc (md) + loại kho tri thức viết (CSV + script tìm kiếm).

### 7.1 Phân công hai đường ray

| Đường ray | Định dạng | Cách nạp | Nội dung chở | Ví dụ |
|------|------|---------|---------|------|
| **Loại quy trình bắt buộc đọc** | Tệp `.md` | Skill chỉ định step rồi `Read` trực tiếp | Quy tắc cổng, định nghĩa schema, ràng buộc cốt lõi, tiêu chuẩn thẩm định | `core-constraints.md`, `review-schema.md`, `polish-guide.md` |
| **Loại kho tri thức viết** | `.csv` + script tìm kiếm Python | Step gặp bối cảnh cụ thể thì gọi script, chỉ trả về mục trúng | Kỹ thuật viết, cách viết theo thể loại, linh cảm cảnh, quy tắc đặt tên, ví dụ đạt/tránh | `Kỹ-thuật-viết.csv`, `Quy-tắc-đặt-tên.csv`, `Cách-viết-cảnh.csv` |

Tiêu chuẩn phân ranh:
- **Quy trình/hợp đồng/cổng/schema** → md (bắt buộc đọc trọn, không được chỉ xem một đoạn)
- **Tri thức viết/kỹ pháp/linh cảm/ví dụ đạt, tránh** → CSV (nhiều mục, tìm khi cần, chỉ lấy vài mục liên quan)

### 7.2 Thiết kế kho tri thức CSV

#### Vị trí tệp

```
webnovel-writer/
  data/                          # Thư mục gốc kho tri thức CSV
    Kỹ-thuật-viết.csv
    Quy-tắc-đặt-tên.csv
    Cách-viết-cảnh.csv
  scripts/
    reference_search.py          # Script tìm kiếm thống nhất (BM25)
```

#### Mã hóa

Mọi tệp CSV dùng **UTF-8 with BOM** (`utf-8-sig`), bảo đảm Excel trên Windows mở đúng chữ có dấu.

#### Cột chung (mọi CSV đều có)

| Tên cột | Kiểu | Giải thích | Giá trị ví dụ |
|------|------|------|-------|
| `Mã số` | string | ID duy nhất, tiền tố phân biệt bảng | `WT-001`, `NR-012`, `SP-003` |
| `Skill áp dụng` | string | Lọc thô, ngăn cách bằng dấu phẩy | `write` hoặc `init,plan` hoặc `init,plan,write` |
| `Phân loại` | string | Nhóm bối cảnh lớn | `chiến đấu`, `đối thoại`, `đặt tên`, `tình cảm`, `cảnh` |
| `Tầng` | string | Nhãn ba tầng | `nhắc nhở` / `bù khuyết điểm` / `bổ sung tri thức` |
| `Từ khóa` | string | Dùng cho tìm kiếm BM25, ngăn cách bằng dấu phẩy | `đánh nhau,võ đấu,quyết đấu,áp chế cảnh giới` |
| `Thể loại áp dụng` | string | Tên thể loại theo Cà Chua, ngăn cách bằng dấu phẩy | `Tất cả` hoặc `Huyền huyễn,Tiên hiệp` |

#### Bảng kỹ thuật viết (`Kỹ-thuật-viết.csv`)

| Tên cột | Giải thích |
|------|------|
| (cột chung) | |
| `Tên kỹ thuật` | Tên ngắn của kỹ thuật |
| `Giải thích` | Mô tả kỹ thuật |
| `Ví dụ đạt` | Làm mẫu đúng, đặt được trích đoạn dài (200-500 chữ) |
| `Phản ví dụ` | Làm mẫu sai, đặt được trích đoạn dài |
| `Đề nghị sửa` | Hướng sửa từ phản ví dụ sang ví dụ đạt |

Dòng ví dụ:

```
Mã số,Skill áp dụng,Phân loại,Tầng,Từ khóa,Thể loại áp dụng,Tên kỹ thuật,Giải thích,Ví dụ đạt,Phản ví dụ,Đề nghị sửa
WT-001,write,đối thoại,bù khuyết điểm,"giọng na ná nhau,phân biệt đối thoại,chất giọng nhân vật",Tất cả,Phân hóa giọng đối thoại,Lời thoại của các nhân vật phải có đặc trưng khẩu ngữ và khác biệt nhịp nhận ra được,"Lão Trương ngậm tẩu thuốc, ""Hê, thằng nhóc nhà mi lại tới ăn chực hả?""...","Hai người nói phong cách y hệt nhau, đều là văn viết chuẩn mực",Đặt cho mỗi nhân vật 1-2 từ khẩu ngữ đánh dấu và thói quen câu
```

#### Bảng quy tắc đặt tên (`Quy-tắc-đặt-tên.csv`)

| Tên cột | Giải thích |
|------|------|
| (cột chung) | |
| `Đối tượng đặt tên` | `nhân vật` / `địa điểm` / `thế lực` / `công pháp` / `vật phẩm` / `tên truyện` |
| `Quy tắc` | Mô tả quy tắc |
| `Ví dụ đạt` | |
| `Phản ví dụ` | |

#### Bảng cách viết cảnh (`Cách-viết-cảnh.csv`)

| Tên cột | Giải thích |
|------|------|
| (cột chung) | |
| `Loại cảnh` | `tỏ tình`, `tát mặt`, `thức tỉnh`, `chiến đấu`, `đàm phán`, `rượt đuổi`, `đời thường`, `ly biệt`, v.v. |
| `Tên mô thức` | Tên của cách viết này |
| `Giải thích` | Mô tả mô thức |
| `Đoạn ví dụ` | Đặt được trích đoạn dài (200-500 chữ) |
| `Cách viết sai mẫu` | Cách viết cần tránh |

### 7.3 Thiết kế script tìm kiếm

#### Giao diện CLI

```bash
# Cách dùng cơ bản: tìm theo skill hiện tại và từ khóa
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" \
  --skill write \
  --query "miêu tả chiến đấu áp chế cảnh giới" \
  --max-results 3

# Chỉ định lọc thể loại
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" \
  --skill write \
  --query "đặt tên nhân vật" \
  --genre "Huyền huyễn" \
  --max-results 5

# Chỉ định bảng
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" \
  --skill plan \
  --table Quy-tắc-đặt-tên \
  --query "đặt tên nhân vật xuyên quyển" \
  --max-results 3
```

#### Quy trình tìm kiếm

```
1. Lọc theo cột `Skill áp dụng` (lọc thô)
2. Lọc theo cột `Thể loại áp dụng` (tùy chọn, nếu có --genre)
3. Tìm từ khóa BM25 trong tập kết quả đã lọc
4. Trả về top N mục, xuất có định dạng
```

#### Định dạng đầu ra

```
## Kết quả tìm kiếm (Kỹ-thuật-viết)
Truy vấn: miêu tả chiến đấu áp chế cảnh giới | Skill: write | Thể loại: Huyền huyễn | Trúng: 3 mục

### [WT-023] Miêu tả cảm giác cơ thể khi bị áp chế cảnh giới
- Tầng: bổ sung tri thức
- Giải thích: thể hiện chênh lệch cảnh giới qua phản ứng cơ thể thay vì so sánh số liệu
- Ví dụ đạt: (trích đoạn...)
- Phản ví dụ: (trích đoạn...)
- Đề nghị sửa: ...

### [WT-045] ...
```

### 7.4 Reference loại quy trình bắt buộc đọc (tệp md, giữ/thêm)

Các md reference sau giữ hoặc thêm mới, Skill `Read` trực tiếp ở step chỉ định:

| Tệp | Loại | Skill phục vụ | Thời điểm nạp |
|------|------|-----------|---------|
| `references/shared/core-constraints.md` | Giữ | write/Step 2 | Mỗi lần chạy |
| `references/review-schema.md` | Giữ | write/Step 3, review/Step 4 | Mỗi lần chạy |
| `references/shared/cool-points-guide.md` | Giữ | review | Khi cần |
| `references/shared/strand-weave-pattern.md` | Giữ | review | Khi cần |
| `references/reading-power-taxonomy.md` | Giữ | write/Step 1 | Mỗi lần chạy |
| `references/genre-profiles.md` | Giữ | write/Step 1, init | Mỗi lần chạy |
| `skills/webnovel-write/references/style-variants.md` | Giữ | write/Step 1 | Mỗi lần chạy (thiết kế khác biệt hóa) |
| `skills/webnovel-write/references/polish-guide.md` | Giữ | write/Step 4 | Mỗi lần chạy |
| `skills/webnovel-write/references/anti-ai-guide.md` | Giữ | write/Step 2 | Mỗi lần chạy |
| `skills/webnovel-write/references/style-adapter.md` | Giữ | write/Step 4 | Mỗi lần chạy |
| `skills/webnovel-write/references/writing/typesetting.md` | Giữ | write/Step 4 | Mỗi lần chạy |
| `references/review/blocking-override-guidelines.md` | **Thêm mới** | review/Step 6 | Khi có blocking issue cần người dùng quyết |
| `references/outlining/plot-signal-vs-spoiler.md` | **Thêm mới** | plan/tách dàn ý chương | Mỗi lần chạy |

### 7.5 Reference loại kho tri thức viết (tệp CSV, thêm mới)

Các tri thức sau chuyển từ tệp md hiện có hoặc tạo mới trong CSV:

| Tệp md hiện có | Chuyển sang CSV | Xử lý md sau khi chuyển |
|-------------|-----------|--------------|
| `writing/combat-scenes.md` | `Cách-viết-cảnh.csv` (loại cảnh=chiến đấu) | Xóa hoặc giữ làm vỏ rỗng trỏ tới CSV |
| `writing/dialogue-writing.md` | `Kỹ-thuật-viết.csv` (phân loại=đối thoại) | Như trên |
| `writing/emotion-psychology.md` | `Kỹ-thuật-viết.csv` (phân loại=tình cảm) | Như trên |
| `writing/scene-description.md` | `Kỹ-thuật-viết.csv` (phân loại=cảnh) | Như trên |
| `writing/desire-description.md` | `Kỹ-thuật-viết.csv` (phân loại=tình cảm) | Như trên |
| `writing/genre-hook-payoff-library.md` | `Cách-viết-cảnh.csv` (loại cảnh=móc câu/trả thưởng) | Như trên |
| (thêm mới) quy tắc đặt tên | `Quy-tắc-đặt-tên.csv` | Chưa có tệp |
| (thêm mới) phân hóa giọng đối thoại | `Kỹ-thuật-viết.csv` (phân loại=đối thoại, tầng=bù khuyết điểm) | Chưa có tệp |
| (thêm mới) môtíp chống khuôn mẫu | `Cách-viết-cảnh.csv` (tầng=bù khuyết điểm) | Chưa có tệp |
| (thêm mới) ví dụ đạt/tránh về mùi AI | `Kỹ-thuật-viết.csv` (phân loại=mùi AI, tầng=bù khuyết điểm) | Chưa có tệp |
| (thêm mới) mô thức chức năng tự sự cấp quyển | `Cách-viết-cảnh.csv` (loại cảnh=cấu trúc cấp quyển, skill áp dụng=plan) | Chưa có tệp |

### 7.6 Các đề xuất gốc bị lọc bỏ

Các đề xuất sau hiện không đưa vào, nhưng không phải loại vĩnh viễn. Tiêu chuẩn phán đoán: nếu đo thực tế thấy đầu ra của Claude trong bối cảnh truyện mạng chưa đủ ổn định thì về sau vẫn bù lại được.

| Đề xuất gốc | Lý do lọc bỏ hiện tại | Điều kiện khôi phục |
|--------|------------|---------|
| `init/title-patterns-and-anti-patterns.md` | Đặt tên truyện làm được bằng vài dòng trong `Quy-tắc-đặt-tên.csv` (`Đối tượng đặt tên=tên truyện`) | Nếu vài dòng CSV không đủ phủ, đo thực tế thấy tên truyện rập khuôn nặng, nâng thành nhóm mục riêng |
| `init/protagonist-flaw-patterns.md` | Năng lực chung của Claude phủ được | Nếu đo thực tế thấy thiết kế khuyết điểm nhân vật trong truyện mạng bị rỗng, dán nhãn nặng, bù thành mục CSV |
| `query/entity-alias-resolution.md` | Phân giải biệt danh là logic mã (entity_linker.py) | Nếu nhập nhằng ngữ nghĩa mà mã không phủ được xảy ra thường xuyên, bù reference |
| `query/foreshadowing-urgency-rules.md` | Xếp độ khẩn đã hiện thực trong context-agent | Nếu phần giải thích đầu ra không ổn định, bù reference |
| `learn/pattern-taxonomy.md` | Skill learn dùng ít, quy tắc phân loại đưa nội tuyến vào skill là đủ | Nếu chất lượng phân loại kéo dài không ổn, bù mục CSV |

---

## 8. Thứ tự thực hiện theo lô

### Lô 0: hạ tầng
- Hiện thực `reference_search.py` (script tìm kiếm BM25)
- Lập thư mục `data/` và khung 3 tệp CSV (dòng tiêu đề + ít dữ liệu hạt giống)
- Bổ sung test: xác nhận script tìm kiếm chạy thông quy trình lọc thô → lọc thể loại → BM25
- Ánh xạ bản địa hóa tên thư mục `genres/` hiện có

Mục tiêu: hạ tầng kho tri thức CSV sẵn sàng, các lô sau điền dữ liệu thẳng vào.

### Lô 1: skills mạch chính (P0)
- `webnovel-write`
- `webnovel-review`
- `webnovel-plan`
- Thêm md reference mà skill P0 phụ thuộc: `blocking-override-guidelines.md` (review), `plot-signal-vs-spoiler.md` (plan)

Mục tiêu: gom cửa vào luồng công việc mạch chính trước, thân skill chuyển sang nạp reference hai đường ray.

**Điểm đóng băng:** xong lô 1 thì review xác nhận cấu trúc skill mạch chính ổn định, bảng gắn kích hoạt md/CSV không sót, rồi mới vào lô 2.

### Lô 2: khởi tạo và truy vấn (P1)
- `webnovel-init`
- `webnovel-query`

Mục tiêu: gom tài liệu thu thập đầu vào và truy vấn phân tích.

### Lô 3: điền nội dung + nhóm hỗ trợ (P2)
- `webnovel-dashboard`
- `webnovel-learn`
- Chuyển tri thức viết trong md reference hiện có sang CSV
- Mở rộng dần mục CSV (làm liên tục được, không chặn mạch chính)

Mục tiêu: xong việc sắp xếp kỹ năng nhẹ, kho tri thức CSV vào giai đoạn điền liên tục.

---

## 9. Tiêu chuẩn nghiệm thu

Khi lượt tái cấu trúc này hoàn thành, phải đạt:

1. Mọi `skills` đều có định vị chức năng chính rõ ràng, không còn trộn thành "sổ tay + giáo trình + spec".
2. Thân `skills` gom rõ rệt về: quy trình, cổng, sản phẩm giao, quy tắc khôi phục.
3. **Triển khai yếu tố cấu trúc skill theo tầng**: skill P0 có đủ ba mục cờ đỏ/chuỗi ưu tiên/cây quyết định, P1 ít nhất 1-2 mục, P2 khi cần (§4.4).
4. **Triển khai hai đường ray reference**: loại quy trình bắt buộc đọc md + loại kho tri thức viết CSV, trách nhiệm không lẫn.
5. `reference_search.py` tìm kiếm bình thường, chạy thông cả chuỗi lọc thô (skill áp dụng) → lọc thể loại → BM25.
6. Các tệp CSV đều mã hóa UTF-8 with BOM, Excel trên Windows mở đúng.
7. Phân loại thể loại đã bản địa hóa (hiện mặc định lấy phân loại Cà Chua làm chuẩn), thư mục `genres/` hiện có đã ánh xạ xong.
8. Không còn lấy "giảm số lượng reference" làm mục tiêu, mà lấy "bù khoảng thiếu giá trị cao" làm mục tiêu.
9. Ngôn ngữ thân kỹ năng đã bản địa hóa/dùng ngôn ngữ truyện mạng, trường và giao thức giữ tiếng Anh cần thiết.
10. Skill thêm mới hoặc viết lại qua được kiểm tra prompt integrity và đọc duyệt bằng người.

---

## 10. Ranh giới của spec này

Spec này không xử lý:
- Viết lại `agents/` (agent chỉ có bản thân prompt, không gắn tệp reference)
- Viết nội dung cụ thể của thân references (chỉ định nghĩa tên tệp, gắn kích hoạt, tầng nội dung)
- Chi tiết hiện thực đầy đủ của scripts
- Các quyết định kiến trúc đã xác nhận trong spec chuyển đổi v6 (máy trạng thái, memory contract, quy trình reviewer, v.v.)

Spec này chỉ trả lời:
**Bước tới skills nên viết lại thế nào, và bước tới references nên bổ sung tệp nào, nạp trong điều kiện gì.**
