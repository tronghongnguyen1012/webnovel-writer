# Hệ thống ràng buộc sáng tạo (Creativity Constraints)

> **Định vị**: Xác định các ràng buộc có cấu trúc cho quá trình tạo ý tưởng, thúc đẩy việc sinh ra những ý tưởng thoát khỏi lối mòn sáo lộ.
> **Nguyên tắc**: Ràng buộc không phải sự gò bó, mà là chất xúc tác cho sáng tạo; ràng buộc có cấu trúc giúp nâng cao độ mới mẻ và tính khác biệt.

## Mục lục
- I. Schema gói ý tưởng (Idea Package)
- II. Phương pháp phối ba trục (Three-Axis Mashup)
- III. Bộ kích hoạt phá sáo lộ (Anti-Trope Triggers)
- IV. Thiết kế đối xứng phản chiếu với phản diện (Antagonist Mirror)
- V. Phương pháp ưu tiên móc câu mở đầu (Hook-First Design)
- VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)
- VII. Phép lọc ba câu hỏi (Three-Question Filter)
- VIII. Hệ thống chấm điểm (Scoring System)
- IX. Định dạng đầu ra

---

## I. Schema gói ý tưởng (Idea Package)

Mỗi ý tưởng bắt buộc phải có đầy đủ các trường sau:

```json
{
  "id": "uuid",
  "title": "Tên truyện",
  "one_liner": "Điểm bán một câu (bài giới thiệu 10 giây)",
  "genre": "Thể loại",
  "novelty_axes": {
    "genre_base": "Nền tảng thể loại",
    "rule_constraint": "Giới hạn quy tắc (tối thiểu 1 điều phản thông lệ)",
    "character_conflict": "Mâu thuẫn nhân vật"
  },
  "anti_trope": "Quy tắc phá sáo lộ đã chọn",
  "protagonist": {
    "flaw": "Khuyết điểm nhân vật chính (bắt buộc)",
    "desire": "Khát vọng cốt lõi"
  },
  "antagonist_mirror": {
    "shared_trait": "Khát vọng / khuyết điểm chung với nhân vật chính",
    "opposite_path": "Con đường trái ngược đã chọn"
  },
  "opening_hook": {
    "hook_sentence": "Một câu móc câu",
    "opening_scene": "Tóm tắt cảnh mở màn",
    "chapter_end_suspense": "Huyền nghi cuối Chương 1"
  },
  "hard_constraints": ["Ràng buộc cứng 1", "Ràng buộc cứng 2"],
  "score": {
    "novelty": 0,
    "market_fit": 0,
    "writability": 0,
    "cool_point_density": 0,
    "long_term_potential": 0,
    "total": 0
  },
  "three_questions": {
    "q1_why_this_way": "Vì sao thể loại này chỉ có thể viết theo hướng này?",
    "q2_protagonist_swap": "Nếu đổi nhân vật chính sang hình mẫu thông thường thì truyện có sụp đổ không?",
    "q3_one_liner_unique": "Điểm bán có thể nói gọn trong một câu mà không đụng hàng sáo lộ không?"
  },
  "status": "pending|selected|rejected",
  "created_at": "Ngày giờ định dạng ISO"
}
```

---

## II. Phương pháp phối ba trục (Three-Axis Mashup)

### 2.1 Định nghĩa ba trục

| Trục | Giải thích | Ví dụ |
|---|---|---|
| **Nền tảng thể loại** | Loại hình thế giới quan của câu chuyện | Tu tiên, Đô thị, Quy tắc quái đàm |
| **Giới hạn quy tắc** | Ràng buộc cứng của thế giới / năng lực / hành vi | Tài nguyên khan hiếm, bàn tay vàng có cái giá, cấm chiến đấu trực diện |
| **Mâu thuẫn nhân vật** | Xung đột nội tâm của nhân vật chính hoặc xung đột với thế giới | Phản sảng (không chạy theo nghiền ép), thế lưỡng nan đạo đức, bản sắc thân phận |

### 2.2 Quy tắc phối trộn

**Tối thiểu 2/3 trục bắt buộc phải là "lựa chọn phi mặc định của thể loại đó"**

| Thể loại | Lựa chọn mặc định | Lựa chọn phi mặc định (khuyến nghị) |
|---|---|---|
| Tu tiên | Tài nguyên dồi dào, bàn tay vàng miễn phí, thích nghiền ép | Tài nguyên khan hiếm, bàn tay vàng có cái giá, phản sảng / cẩu đạo |
| Đô thị | Công nghệ hiện đại, giấu thân phận, ra vẻ tát mặt | Quy tắc xâm thực, công khai thân phận, đấu trí cân não |
| Ngôn tình | Nam cường nữ nhược, hiểu lầm đẩy cốt truyện, kết HE | Ngang tài ngang sức, minh bạch thông tin, kết mở |
| Quy tắc quái đàm | Quy tắc giải được, nhân vật chính có dị năng, thoát thân an toàn | Quy tắc bất khả nghịch, nhân vật chính không có dị năng, sinh tồn bằng trả giá |

### 2.3 Ví dụ phối trộn

```text
✅ Phối trộn tốt:
Tu tiên (thể loại) + Tài nguyên cực kỳ khan hiếm (quy tắc) + Nhân vật chính phản sảng (nhân vật)
→ 3/3 trục phi mặc định, không gian sáng tạo cực rộng

⚠️ Phối trộn trung bình:
Tu tiên (thể loại) + Bàn tay vàng có cái giá (quy tắc) + Chạy theo nghiền ép (nhân vật)
→ 2/3 trục phi mặc định, chấp nhận được

❌ Phối trộn sáo lộ:
Tu tiên (thể loại) + Tài nguyên dồi dào (quy tắc) + Chạy theo nghiền ép (nhân vật)
→ 0/3 trục phi mặc định, từ chối
```

---

## III. Bộ kích hoạt phá sáo lộ (Anti-Trope Triggers)

### 3.1 Quy tắc bắt buộc

**Mỗi dự án bắt buộc phải chọn tối thiểu 1 quy tắc phản thông lệ**

### 3.2 Kho phá sáo lộ dùng chung

| ID | Quy tắc phá sáo lộ | Thể loại áp dụng | Động lực sáng tạo |
|---|---|---|---|
| AT-001 | Bàn tay vàng có cái giá và bất khả nghịch | Mọi thể loại | Mỗi lần sử dụng đều là một lần cân não lựa chọn |
| AT-002 | Nhân vật chính không thể tát mặt trực diện, chỉ có thể phản sát thông qua quy tắc / hệ thống | Truyện sảng / Tu tiên | Đấu trí thay cho đấu sức |
| AT-003 | Ưu thế của nhân vật chính đồng thời là điểm yếu chí mạng | Mọi thể loại | Thiết kế con dao hai lưỡi |
| AT-004 | Phản diện và nhân vật chính dùng chung một bàn tay vàng / năng lực | Mọi thể loại | Đối xứng phản chiếu |
| AT-005 | Mục tiêu của nhân vật chính trái ngược với kỳ vọng thông thường của độc giả | Mọi thể loại | Tự sự ngược kỳ vọng |
| AT-006 | Quy tắc thế giới bất lợi cho nhân vật chính (không phải đặc quyền của riêng hắn) | Quy tắc quái đàm / Tu tiên | Cuộc đấu công bằng |
| AT-007 | Mỗi bước trưởng thành của nhân vật chính đều đánh đổi bằng việc đánh mất một thứ gì đó | Mọi thể loại | Sức nặng của sự trưởng thành |
| AT-008 | Thông tin đối xứng (nhân vật chính không biết nhiều hơn độc giả) | Huyền nghi / Quy tắc quái đàm | Độc giả cùng suy luận với nhân vật |
| AT-009 | "Lựa chọn đúng đắn" của nhân vật chính lại dẫn tới hậu quả tiêu cực | Mọi thể loại | Vùng xám đạo đức |
| AT-010 | Bàn tay vàng bị giới hạn số lần sử dụng / thời gian hồi chiêu | Dòng hệ thống | Quản lý tài nguyên |

### 3.3 Phá sáo lộ chuyên biệt theo thể loại

Xem chi tiết tại:
- `anti-trope-xianxia.md` — Phá sáo lộ Tu tiên / Huyền huyễn
- `anti-trope-urban.md` — Phá sáo lộ Đô thị / Lịch sử
- `anti-trope-game.md` — Phá sáo lộ Trò chơi / Khoa huyễn
- `anti-trope-rules-mystery.md` — Phá sáo lộ Quy tắc quái đàm

---

## IV. Thiết kế đối xứng phản chiếu với phản diện (Antagonist Mirror)

### 4.1 Nguyên tắc cốt lõi

**Phản diện và nhân vật chính chia sẻ cùng một "khát vọng / khuyết điểm", nhưng lại bước đi trên hai con đường trái ngược nhau**

### 4.2 Mẫu đối xứng phản chiếu

| Đặc tính chung | Con đường của nhân vật chính | Con đường của phản diện |
|---|---|---|
| Khát khao sức mạnh | Đạt được nhờ nỗ lực / hy sinh | Đạt được nhờ cướp đoạt / phản bội |
| Sợ mất mát | Học cách buông tay / chấp nhận | Kiểm soát / chiếm hữu tất cả |
| Tìm kiếm sự công nhận | Chứng minh giá trị bản thân | Cưỡng ép người khác phải công nhận |
| Trốn tránh quá khứ | Đối diện và hòa giải | Hủy diệt toàn bộ chứng cứ |
| Bảo vệ người thương | Để người thương tự trưởng thành | Giam cầm / kiểm soát người thương |

### 4.3 Ví dụ đối xứng phản chiếu

```text
Nhân vật chính: Lâm Thiên, khát khao sức mạnh để bảo vệ người nhà
Phản diện: Mộ Dung Chiến, khát khao sức mạnh để thống trị tất cả

Đặc tính chung: Khát vọng sức mạnh
Con đường nhân vật chính: Tu luyện và hy sinh để có được sức mạnh
Con đường phản diện: Thôn phệ kẻ khác để có được sức mạnh

Xung đột gương soi: Trận quyết chiến giữa hai người không chỉ là đọ thực lực, mà còn là cuộc tranh đấu về "cách thức đạt lấy sức mạnh"
```

---

## V. Phương pháp ưu tiên móc câu mở đầu (Hook-First Design)

### 5.1 Nguyên tắc cốt lõi

**Sinh móc câu trước, rồi mới chốt dàn ý**

Trước khi chốt toàn bộ dàn ý, bắt buộc phải thiết kế trước:
1. Một câu móc câu (ngắn gọn trong khoảng 10–15 chữ)
2. Một cảnh mở màn (trong vòng 50–80 chữ)
3. Một huyền nghi cuối Chương 1 (trong vòng 30–50 chữ)

### 5.2 Mẫu móc câu

| Loại móc câu | Công thức | Ví dụ |
|---|---|---|
| Móc câu tương phản | [Thân phận A] nhưng lại [Hành vi B] | Thiếu gia phế vật lại bắt Tông chủ phải quỳ gối |
| Móc câu huyền nghi | [Hiện tượng dị thường], [Nghi vấn] | Hắn đã chết ba lần, và lần nào cũng nhớ sạch mọi chuyện |
| Móc câu cái giá | [Có được X], cái giá là [Y] | Nhận được hệ thống cấp thần, cái giá phải trả là tuổi thọ |
| Móc câu lựa chọn | [Thế lưỡng nan], hắn chọn [Phương án bất ngờ] | Cứu vợ hay cứu thế giới, hắn chọn con đường thứ ba |
| Móc câu đảo chiều | [Dự đoán A], thực tế lại là [B] | Ai cũng tưởng hắn đã chết, kể cả chính bản thân hắn |

### 5.3 Mẫu cảnh mở màn

| Loại cảnh | Đặc điểm | Thể loại áp dụng |
|---|---|---|
| Mở màn nguy cơ | Nhân vật chính đứng ngay bên bờ sinh tử | Quy tắc quái đàm, Tu tiên |
| Mở màn tương phản | Thân phận / năng lực của nhân vật chính đối lập với biểu hiện bên ngoài | Giả heo ăn thịt hổ, Đô thị |
| Mở màn huyền nghi | Tung ngay một bí ẩn chưa có lời giải | Huyền nghi, Quy tắc quái đàm |
| Mở màn xung đột | Nhân vật chính va chạm trực diện với kẻ khác | Truyện sảng, Ngôn tình |
| Mở màn phá vỡ đời thường | Nhịp sống bình yên bỗng chốc bị xé nát | Mọi thể loại |

---

## VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)

### 6.1 Nguyên tắc cốt lõi

**Định nghĩa 2–3 ràng buộc cứng để ép nảy sinh lời giải cốt truyện độc đáo**

### 6.2 Các loại ràng buộc cứng

| Loại | Giải thích | Ví dụ |
|---|---|---|
| Ràng buộc thế giới quan | Quy tắc vận hành thế giới không được phép vi phạm | "Tu tiên giả không được giết phàm nhân" |
| Ràng buộc năng lực | Giới hạn cứng đối với năng lực của nhân vật chính | "Bàn tay vàng mỗi ngày chỉ dùng được đúng một lần" |
| Ràng buộc hành vi | Vùng cấm trong hành động của nhân vật chính | "Nhân vật chính không được phép chủ động tấn công" |
| Ràng buộc thông tin | Ranh giới biết / không biết của nhân vật chính | "Nhân vật chính không biết mình là người xuyên không" |
| Ràng buộc tài nguyên | Giới hạn cứng đối với tài nguyên khan hiếm | "Cả thế giới chỉ có đúng 100 viên linh thạch" |

### 6.3 Ví dụ tổ hợp ràng buộc

```text
Dự án: "Lồng Giam Quy Tắc"

Ràng buộc cứng 1 (Thế giới quan): Quy tắc một khi đã kích hoạt thì không thể hoàn tác
Ràng buộc cứng 2 (Năng lực): Nhân vật chính chỉ có thể "nhìn thấy" quy tắc, không thể "sửa đổi" quy tắc
Ràng buộc cứng 3 (Hành vi): Mỗi lần nhân vật chính nhắc nhở người khác về quy tắc, bản thân sẽ mất một đoạn ký ức

Động lực sáng tạo:
- Làm sao nhân vật chính giúp được người khác khi không thể sửa đổi quy tắc?
- Nhân vật chính đưa ra lựa chọn thế nào dưới cái giá đánh mất ký ức?
- Tính bất khả nghịch của quy tắc tạo ra cảm giác nghẹt thở ra sao?
```

---

## VII. Phép lọc ba câu hỏi (Three-Question Filter)

### 7.1 Các câu hỏi sàng lọc

| # | Câu hỏi | Tiêu chuẩn đạt |
|---|---|---|
| Q1 | Vì sao thể loại này "chỉ có thể viết như vậy"? | Nêu được ít nhất 1 lý do độc đáo |
| Q2 | Nếu thay nhân vật chính bằng thiết lập đại trà thông thường thì truyện có sụp không? | Có (chứng tỏ thiết kế nhân vật chính gắn chặt với cốt truyện) |
| Q3 | Điểm bán này có nói gọn trong một câu mà không đụng sáo lộ quen thuộc không? | Có (chứng tỏ điểm bán rõ ràng và có độ khác biệt) |

### 7.2 Quy trình sàng lọc

```text
Sinh ra 3–5 ý tưởng
    ↓
Lọc qua ba câu hỏi
    ↓
Đạt 3/3 → Chuyển sang chấm điểm
Đạt 2/3 → Chỉnh sửa rồi lọc lại
Đạt 1/3 hoặc 0/3 → Loại bỏ
```

---

## VIII. Hệ thống chấm điểm (Scoring System)

### 8.1 Chấm điểm 5 chiều

| Chiều đánh giá | Trọng số | 1 điểm | 3 điểm | 5 điểm |
|---|---|---|---|---|
| Độ mới mẻ | 25% | Mòn nhẵn cũ rích | Vi sáng tạo | Mở ra dòng truyện mới |
| Tính thị trường | 20% | Kén người đọc, ít ai xem | Độc giả tầm trung | Đại chúng, cực hút người xem |
| Khả năng viết dài | 20% | Cực kỳ khó cầm lái | Độ khó trung bình | Dễ triển khai chắc tay |
| Mật độ điểm sảng | 20% | Điểm sảng thưa thớt | Mật độ trung bình | Mật độ dày đặc |
| Tiềm năng đường dài | 15% | Khó viết tiếp về sau | Viết tiếp được | Mở rộng gần như vô hạn |

### 8.2 Công thức tính điểm

```text
Tổng điểm = Độ mới mẻ × 2.5 + Tính thị trường × 2 + Khả năng viết dài × 2 + Mật độ điểm sảng × 2 + Tiềm năng đường dài × 1.5
Điểm tối đa = 50 điểm
Ngưỡng đạt = 30 điểm
Ngưỡng khuyến nghị = 40 điểm
```

---

## IX. Định dạng đầu ra

### 9.1 Định dạng thẻ ý tưởng

```markdown
## Ý tưởng #{N}: {title}

**Điểm bán một câu**: {one_liner}

**Phối ba trục**:
- Nền tảng thể loại: {genre_base}
- Giới hạn quy tắc: {rule_constraint}
- Mâu thuẫn nhân vật: {character_conflict}

**Quy tắc phá sáo lộ**: {anti_trope}

**Thiết kế nhân vật chính**:
- Khuyết điểm: {flaw}
- Khát vọng: {desire}

**Đối xứng phản diện**:
- Đặc tính chung: {shared_trait}
- Con đường trái ngược: {opposite_path}

**Móc câu mở màn**:
- Móc câu: {hook_sentence}
- Mở cảnh: {opening_scene}
- Huyền nghi: {chapter_end_suspense}

**Ràng buộc cứng**:
1. {constraint_1}
2. {constraint_2}

**Lọc ba câu hỏi**:
- Q1: {answer_1}
- Q2: {answer_2}
- Q3: {answer_3}

**Điểm số**: {total}/50
- Độ mới mẻ: {novelty}/5
- Tính thị trường: {market_fit}/5
- Khả năng viết dài: {writability}/5
- Mật độ điểm sảng: {cool_point_density}/5
- Tiềm năng đường dài: {long_term_potential}/5
```
