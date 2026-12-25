---
name: polish-guide
purpose: Tải ở giai đoạn trau chuốt sau khi sinh chương nhằm sửa lỗi theo báo cáo thẩm định và tăng chất lượng hành văn truyện mạng
---

<context>
Tệp này dùng cho giai đoạn trau chuốt ở Step 4, mục tiêu là "sửa vấn đề" chứ không phải "viết lại cốt truyện".

Đầu vào đến từ hai nguồn:
1. Chính văn chương truyện (đầu ra Step 2)
2. Báo cáo thẩm định (kết quả tổng hợp Step 3)

Định nghĩa trách nhiệm:
- Step 4 đồng thời phụ trách điều chỉnh văn phong (xóa giọng khuôn mẫu, giọng thuyết minh, giọng máy móc) và sửa lỗi
- Bao gồm sửa vấn đề từ khâu thẩm định, kiểm tra cuối Anti-AI, và né tránh độc điểm
</context>

<instructions>

## 1. Hợp đồng đầu vào

```json
{
  "chapter_file": "Chính-văn/Chương-0123-Tiêu đề chương.md",
  "issues": [
    {"severity": "critical", "category": "setting", "location": "Đoạn 6", "description": "Vượt cấp cảnh giới", "evidence": "Đấu Giả hiện tại lại dùng kỹ năng cấp Đấu Sư", "fix_hint": "Đổi thành kỹ năng hợp lệ ở cảnh giới hiện tại", "blocking": true},
    {"severity": "high", "category": "character", "location": "Đoạn 9", "description": "Lệch giọng điệu nhân vật", "evidence": "Tiêu Viêm dùng văn phong quá sách vở", "fix_hint": "Đổi sang khẩu ngữ đúng tính cách nhân vật"}
  ],
  "summary": "1 lỗi gây chặn (blocking), 1 lỗi ưu tiên cao"
}
```

`chapter_file` bắt buộc phải là đường dẫn tệp thực tế của chương hiện tại trong `Chính-văn/` (thư mục chính văn); nếu dự án chưa chuyển sang tên tệp có kèm tiêu đề thì cũng có thể truyền `Chính-văn/Chương-0123.md`. Định dạng issue xem tại `review-schema.md`.

## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)

1. Sửa các vấn đề trong báo cáo thẩm định (ưu tiên `critical/high` trước)
2. Kiểm chứng các quy tắc truyện mạng `Hard/Soft/Style`
3. Thực hiện kiểm tra cuối Phase 1 Anti-AI và viết lại các đoạn dính lỗi
4. Thực hiện kiểm tra né tránh độc điểm `No-Poison`
5. Xuất kết quả trau chuốt và `deviation` (nếu có)

## 2A. Chi tiết kiểm tra Anti-AI (tương ứng bước 3 trong thứ tự thực hiện)

> Thống kê tần suất từ **chỉ đóng vai trò nhắc nhở**, không còn là ngưỡng chặn cứng. Tuy nhiên nếu vượt mức quá rõ rệt, bạn vẫn cần sửa và giải thích ngắn gọn.
> Lưu ý: Dù tần suất từ chỉ để nhắc nhở, nhưng nếu văn bản cuối vẫn còn dấu vết khuôn mẫu AI rõ ràng thì `anti_ai_force_check` vẫn phải đánh giá là `fail`.
> Mục này là bản tóm tắt thực thi; toàn bộ quy tắc 7 tầng và kho từ vựng tần suất cao nằm ở mục "Phase 1 bổ sung" bên dưới, hai phần này phối hợp thực thi cùng nhau.

### Dấu vết AI thường gặp

| Đặc trưng | Biểu hiện |
|---|---|
| Câu văn quá ngay ngắn | Độ dài các câu xấp xỉ nhau, cấu trúc lặp đi lặp lại |
| Từ ngữ khuôn mẫu | Trước tiên, thứ hai, cuối cùng, đáng chú ý là |
| Liên kết quá đà | Dùng dày đặc tuy nhiên, do đó, ngoài ra |
| Cảm xúc nhạt nhòa | Thiếu biểu đạt cảm xúc mang cá tính riêng |
| Thông tin dày đặc | Câu nào cũng nhồi thông tin, thiếu khoảng lặng (lưu bạch) |

### Danh sách nhắc từ tần suất cao

| Loại | Từ khóa |
|---|---|
| Từ tổng kết | tổng hợp lại / nói tóm lại / qua đó có thể thấy / tựu trung |
| Cấu trúc liệt kê | trước tiên / thứ hai / cuối cùng / thứ nhất / thứ hai là / thứ ba |
| Từ mang giọng học thuật | xét về mặt / ở một mức độ nào đó / về bản chất |
| Liên từ nhân quả | bởi vì / cho nên / do đó / vì vậy |

---

## Tiêu chuẩn mức độ tự nhiên (khuyến nghị)

| Chỉ số | Chưa đạt | Đạt |
|---|---|---|
| Từ đệm ngắt nhịp | < 0.5 lần / 500 chữ | 1–2 lần / 500 chữ |
| Diễn đạt bất định / ngập ngừng | 0 lần | >= 2 lần / chương |
| Tỷ lệ câu ngắn | < 20% | 30–50% |
| Từ khẩu ngữ | 0 lần / 1000 chữ | >= 2 lần / 1000 chữ |

> **Gợi ý**: Tự nhiên không có nghĩa là nhồi càng nhiều càng tốt, lạm dụng quá đà sẽ hóa gượng gạo.

### Giao thức cưỡng chế thực thi (bổ sung)

- Phải thực hiện trọn vẹn "Quy tắc 7 tầng + Kho từ tần suất cao + Danh sách kiểm tra cuối" của mục này, nghiêm cấm cắt giảm thành "mục tham khảo".
- Phải kiểm tra tuần tự từng đoạn trên toàn bộ chương, nghiêm cấm kiểm tra lấy mẫu ngẫu nhiên.
- Sau khi hoàn tất Step 4, bắt buộc phải xuất `anti_ai_force_check: pass/fail`.
- Nếu kết quả là `fail`, bắt buộc phải ở lại Step 4 để viết lại, tuyệt đối không được sang Step 5.
- Nếu chạm phải diễn đạt rủi ro cao nhưng bắt buộc phải giữ lại vì nhu cầu cốt truyện, phải ghi rõ vào `deviation` (vị trí + nguyên nhân + cái giá).

### Phạm vi kiểm tra toàn văn (bắt buộc rà soát)

- Rà soát từng đoạn toàn bộ chương truyện
- Rà soát từng lượt toàn bộ lời thoại
- Đầu chương / giữa chương / cuối chương đều phải vượt qua quy tắc Anti-AI
- Bất kỳ mục nào dính lỗi đều phải viết lại hoặc ghi nhận `deviation`

---

## Phase 1 bổ sung: Quy chuẩn Anti-AI (7 tầng, nguyên bản)

> Mục tiêu: Giảm giọng khuôn mẫu, giọng thuyết minh, giọng máy móc.
> Nguyên tắc: Ưu tiên "độ mượt khi đọc và tính chân thực của nhân vật", không thay thế máy móc từng chữ một.

### Tầng 1: Từ vựng rủi ro cao (kho 200+ từ, đợt đầu)

#### A. Từ ngữ tổng kết quy nạp (22)

Tổng hợp lại, nói tóm lại, tựu trung, qua đó có thể thấy, có thể nhận ra, không khó để phát hiện, suy cho cùng, xét đến cùng, nhìn chung, từ góc độ này mà xét, nói cách khác, ngắn gọn lại, khái quát mà nói, có thể nói, từ đó suy ra, kết luận là, cuối cùng có thể thấy, nói chung là, tóm gọn lại, xét trên tổng thể, về cơ bản mà nói, tóm lại.

#### B. Từ mẫu liệt kê (24)

Trước tiên, thứ hai, kế tiếp, cuối cùng, thứ nhất, thứ hai là, thứ ba, một là, hai là, ba là, một mặt, mặt khác, thêm nữa, ngoài ra, bên cạnh đó, đồng thời, tiếp theo, sau đó, ngay sau đó, kế đến, bước cuối cùng, bước tiếp theo, điểm thứ nhất, điểm thứ hai.

#### C. Giọng viết học thuật / công văn (24)

Ở một mức độ nào đó, về bản chất, xét về ý nghĩa, trên phương diện, ở tầng lớp, nằm ở chỗ, thể hiện ở, cấu thành nên, hình thành nên, thực hiện được, hoàn thành, tiến hành, triển khai, thúc đẩy, xúc tiến, cung cấp, trang bị, sở hữu, đạt được, phơi bày ra, biểu lộ ra, phản ánh, hàm chứa, khúc xạ.

#### D. Liên từ logic lạm dụng (22)

Vì vậy, do đó, cho nên, bởi vì, tuy nhiên, thế nhưng, nhưng mà, song song đó, tương tự như vậy, tương ứng với, theo đó, tiến thêm một bước, hơn thế nữa, từ đó dẫn đến, kéo theo đó, thế là, kết quả là, do vậy, bởi thế, từ đây, so với điều đó, nói ngược lại.

#### E. Từ gọi thẳng cảm xúc (22)

Vô cùng phẫn nộ, vô cùng vui sướng, vô cùng đau buồn, trong lòng trăm mối cảm xúc ngổn ngang, trăm cảm xúc đan xen, tâm trạng phức tạp, nội tâm chấn động, không khỏi cảm khái, cảm thấy bất lực, cảm thấy đau đớn, cảm thấy an ủi, cảm thấy sợ hãi, vô cùng xúc động, lòng dạ xốn xang, tâm trạng nặng nề, lòng rối như tơ vò, trong lòng ấm áp, lòng chợt chùng xuống, tim thắt lại, không khỏi sững sờ, bất giác ngẩn người, nội tâm rung chuyển.

#### F. Cụm hành động sáo rỗng (22)

Cau mày, thở dài một hơi, hít sâu một hơi, chậm rãi mở lời, trầm giọng nói, nhàn nhạt lên tiếng, lạnh lùng nói, khẽ nói, khóe môi nhếch lên, khóe miệng giật giật, ánh mắt ngưng lại, tia nhìn lóe lên, thân hình khựng lại, bước chân dừng hẳn, toàn thân chấn động, tim đập hụt một nhịp, bất giác lùi nửa bước, xoay người mạnh mẽ, vung tay lên, khẽ gật đầu, khẽ lắc đầu, vô thức lùi lại.

#### G. Cụm miêu tả môi trường sáo rỗng (22)

Không khí như đông cứng lại, bầu không khí đột ngột căng thẳng, áp suất tụt giảm đột ngột, màn đêm đen như mực, ánh trăng như nước, gió lạnh thấu xương, bốn bề tĩnh lặng, tĩnh lặng như tờ, thời gian như ngừng trôi, không gian như vặn vẹo, trong phòng tràn ngập, nguồn sáng duy nhất, lung lay sắp đổ, ngột ngạt đến mức không thở nổi, sự im lặng như thủy triều, trong không khí đầy ắp, mọi thứ đều có vẻ, thế giới dường như, ngay trong khoảnh khắc này, bỗng nhiên, trong chớp mắt, chỉ trong tích tắc.

#### H. Từ đệm tự sự sáo rỗng (22)

Trên thực tế, thực tế là, theo một nghĩa nào đó, nói một cách nghiêm khắc, xét một cách khách quan, về mặt chủ quan, thông thường mà nói, trong tình huống bình thường, trong hoàn cảnh này, vào thời điểm này, trên cơ sở đó, theo nghĩa này, từ một góc độ nào đó, đối với hắn mà nói, đối với nàng mà nói, điều này có nghĩa là, điều này chứng tỏ, điều này đại diện cho, điều này không có gì lạ, không phải ngẫu nhiên, không thể phủ nhận, không còn nghi ngờ gì nữa.

#### I. Từ trừu tượng sáo rỗng (22)

Vận mệnh, trưởng thành, lột xác, thăng hoa, giá trị, ý nghĩa, lựa chọn, kiên trì, niềm tin, tâm nguyện ban đầu, hy vọng, tuyệt vọng, dũng khí, chính nghĩa, tà ác, chân thực, giả dối, phức tạp, sâu sắc, vĩ đại, nhỏ bé, nặng nề.

#### J. Câu mở đầu / kết thúc máy móc (24)

Câu chuyện bắt đầu từ, hãy cùng hướng ánh nhìn về, ống kính chuyển sang, cùng lúc đó ở một bên khác, quay trở lại hiện tại, nói tiếp về, tất cả đều bắt nguồn từ, hắn không hề hay biết, bánh xe vận mệnh bắt đầu xoay chuyển, chương mới đã mở ra, còn tiếp, câu chuyện chỉ mới bắt đầu, thử thách thật sự vẫn còn ở phía sau, một cơn bão sắp ập tới, âm mưu lớn hơn đang âm thầm ủ mưu, đây chỉ là khởi đầu, đáp án vẫn chưa được hé lộ, tương lai sẽ ra sao, chẳng ai biết được, hắn hiểu rõ, nàng minh bạch, nhưng điều hắn không biết là, nhưng điều nàng không ngờ tới là, thế nhưng mọi chuyện mới chỉ bắt đầu.

#### K. Cụm miêu tả thần thái khuôn mẫu (15)

Trong mắt lóe lên, đáy mắt thoáng qua, đồng tử co rút nhẹ, khóe môi hơi nhếch lên, khóe miệng vẽ thành một đường cong, chân mày khẽ nhíu, giữa hai hàng lông mày cau nhẹ, sắc mặt hơi biến đổi, thần sắc ngưng trọng, ánh mắt khẽ lóe, ánh nhìn lay động, khóe môi khẽ cong, sắc mặt trầm xuống, nét mặt như thường, không lộ thanh sắc.

> Đặc trưng: AI dùng chung một bộ mẫu tả thần thái cho mọi nhân vật. Hướng thay thế — thiết kế tiểu tiết động tác riêng cho từng nhân vật (ví dụ: cắn nắp bút = lo âu, xoay đồng hồ = mất kiên nhẫn).

#### L. Phó từ vạn năng (10)

Chậm rãi, nhàn nhạt, hơi hơi, khẽ khàng, lặng lẽ, âm thầm, lén lút, từ từ, dần dần, ngấm ngầm.

> Đặc trưng: AI hầu như gắn những phó từ này trước mọi động tác, tạo thành mẫu cố định "phó từ + động từ" (chậm rãi mở lời, nhàn nhạt nói, khẽ gật đầu, nhẹ nhàng thở dài). Hướng thay thế — xóa bỏ phó từ, dùng động tác dẫn trước hoặc kết quả để gợi tốc độ/lực độ.

#### M. Cụm nội tâm sáo rỗng (10)

Thầm nghĩ trong lòng, trong lòng giật mình, âm thầm suy tính, trong lòng đã rõ, trong lòng bất giác, đáy lòng dâng lên một luồng, trong tim dấy lên một tia, âm thầm tính toán, âm thầm phỏng đoán, trong lòng đã có tính toán.

> Hướng thay thế — xóa bỏ "thầm nghĩ trong lòng", viết thẳng câu suy nghĩ nội tâm hoặc thay bằng hành vi bộc lộ ra ngoài (siết chặt nắm tay = quyết tâm, vô thức sờ cằm = suy tư).

#### N. Mẫu chuyển ý / tăng tiến (9)

Nói vậy chứ, ngay lúc này, thế nhưng ngay khoảnh khắc tiếp theo, đúng vào lúc..., nào ngờ đâu, đáng tiếc là, thế nhưng ngay lúc ấy, ngay khi mọi người tưởng rằng..., điều đáng kinh ngạc hơn nữa là.

> Đặc trưng: AI dùng các sáo ngữ cố định này để tạo "cảm giác đảo chiều", nhưng thực tế độc giả vừa nhìn thấy đã đoán ngay phía sau sắp lật kèo, mất sạch hồi hộp.

### Tầng 2: Quy tắc cấu trúc câu (chống khuôn mẫu)

- Cấm lối thuyết minh ba đoạn "trước tiên / thứ hai / cuối cùng".
- Cấm ba câu liên tiếp cùng cấu trúc "chủ ngữ + vị ngữ + tân ngữ".
- Cấm lối kể liệt kê kiểu "hắn nghĩ mình cần làm ba việc: một, hai, ba".
- Mỗi 3–5 đoạn phải có ít nhất một lần biến đổi độ dài câu (ngắt bằng câu ngắn / chèn hành động / câu thoại hỏi ngược).
- Cấm vòng khép kín 4 nhịp "nguyên nhân → diễn biến → kết quả → chiêm nghiệm" — xóa bỏ câu chiêm nghiệm, chừa lại dư vị chưa giải quyết.
- Cấm chuỗi cảm xúc 3 nhịp "hắn cảm thấy X, đồng thời lại hơi Y, tận sâu trong lòng còn có một tia Z" — dùng hành vi để phô bày cảm xúc, không chất đống nhãn dán.
- Cấm kết thúc mọi đoạn/mọi tiết bằng câu tổng kết ("qua đó có thể thấy", "cuối cùng hắn cũng hiểu ra") — hãy kết bằng hành động hoặc lời thoại.
- Cấm giải quyết trọn vẹn một xung đột ngay trong cùng một đoạn (vòng cung đè nén trước bùng nổ sau tiêu chuẩn) — tối thiểu phải kéo qua một cảnh hoặc một đoạn khác.
- Cấm lặp lại cùng một thông tin bằng 2–3 kiểu câu khác nhau (lặp nghĩa vô ích) — nói một lần, nói cho trúng.
- Cấm dùng liên tiếp các mẫu tăng tiến "điều quan trọng hơn là", "điều đáng kinh ngạc hơn là", "điều khiến hắn bận tâm nhất là".

### Tầng 3: Giới hạn tính từ và phó từ

- Có từ hai tính từ trở lên liên tiếp bổ nghĩa cho cùng một danh từ thì mặc định viết lại.
- Trong mỗi 300 chữ, tổng số các từ mức độ "rất / vô cùng / cực kỳ / hết sức / mười phần" khuyến nghị không quá 4 lần.
- Ưu tiên "hành động + kết quả + cái giá", làm mờ các "từ đánh giá trừu tượng".

### Tầng 4: Hạn chế thành ngữ / cụm bốn chữ sáo rỗng

- Cấm xếp chồng dày đặc các cụm bốn chữ Hán Việt sáo rỗng (như liên tiếp dùng "tâm triều bành trướng, trăm cảm xúc đan xen, ngũ vị tạp trần").
- Trong mỗi 500 chữ, các cụm thành ngữ / sáo ngữ bốn chữ khuyến nghị không quá 3 lần và không được xuất hiện liền kề nhau.
- Nếu dùng thành ngữ, bắt buộc phải gánh chức năng tự sự (đẩy thông tin / xung đột / thái độ nhân vật).

### Tầng 5: Khử AI trong đối thoại

- Cấm "đối thoại kiểu sách hướng dẫn" (giải thích trọn vẹn bối cảnh, logic tròn trịa quá mức).
- Đối thoại bắt buộc phải có ý đồ (thăm dò / né tránh / gây áp lực / dẫn dụ / phòng ngự).
- Cho phép ngập ngừng khẩu ngữ tự nhiên, ngắt lời, hỏi vặn lại, tránh tình trạng cả dàn nhân vật đều nói thứ "văn viết chuẩn mực".
- Cấm luân phiên phát biểu máy móc — cho phép cắt ngang, im lặng, hoặc một bên nói liền hai câu.
- Cấm ngay sau câu thoại lại dính lời giải thích của người kể chuyện ("hắn nói vậy là vì...") — hãy để độc giả tự hiểu.
- Tỷ lệ cụm dẫn thoại (said tag) khuôn mẫu như "X nói", "X nhàn nhạt đáp" không được vượt quá 30% — ưu tiên thay bằng hành động dẫn trước ("Hắn đặt đũa xuống bàn — \"Không đi.\"").
- Đối thoại phải có ẩn ý (lời ngầm) và sự bất nhất giữa lời nói với hành động — nhân vật không bao giờ trải hết ruột gan ra ngoài.

### Tầng 6: Cấu trúc đoạn văn

- Đoạn chỉ gồm một câu đơn khuyến nghị chiếm tỷ lệ 25%–45% (chương xung đột có thể tăng cao hơn).
- Độ dài đoạn khuyến nghị 20–100 chữ, tránh các đoạn giải thích lớn kéo dài liên tiếp.
- Chuyển cảnh ưu tiên dùng biến đổi hành động / âm thanh / vị trí, tuyệt đối không dán nhãn "Màn một / Màn hai".

### Tầng 7: Nhịp dấu câu

- Dùng đúng dấu câu tiếng Việt (ngoặc kép `"..."`, hai chấm `:`, phẩy `,`), nghiêm cấm để sót dấu câu toàn chiều rộng kiểu Trung (`，`, `。`, `：`, `「」`, `……`).
- Cấm lạm dụng chuỗi dấu kéo dài như `......`, `...!!!` hoặc `!!`.
- Dấu ba chấm (`...`) và dấu chấm than (`!`) mỗi đoạn tối đa 1 lần (trừ điểm bùng nổ cảm xúc đặc biệt).
- Câu dài có quá 4 dấu phẩy thì ưu tiên tách câu.

### Thuật toán viết lại Anti-AI (hành động thực thi)

1. Câu cảm xúc trừu tượng → `phản ứng sinh lý + ý đồ hiện tại + hành động kế tiếp`
2. Câu kết luận → `chi tiết sự thật + cái giá / rủi ro + quyết định`
3. Chuỗi câu thuyết minh liên tiếp (>=3) → đổi thành đan xen "thoại / hành động / câu hỏi vặn"
4. Chuỗi câu đồng cấu trúc liên tiếp (>=3) → ít nhất phải ngắt 1 câu thành câu ngắn hoặc chèn neo hành động
5. Cả đoạn thoại giải thích bối cảnh → đổi thành "đối thoại mang ý đồ đối đầu"
6. Nhãn cảm xúc ("hắn cảm thấy X") → phản ứng sinh lý + tiểu tiết hành vi + phản chiếu môi trường (ví dụ: "Tay hắn run lên bần bật, nước trà sánh ra ướt nửa mặt bàn.")
7. Chuyển đổi cảm xúc tức thì → thêm đoạn chuyển (dư âm, ngẫm lại, do dự — "Hắn nén cơn giận xuống, nhưng giọng nói vẫn khàn đi mất nửa nhịp.")
8. Phản ứng ngàn người như một → thiết kế phản ứng riêng theo tính cách nhân vật (người lão luyện kiềm chế, người trẻ bốc đồng, người cẩn trọng lùi lại quan sát)

### Ngưỡng đạt (phán đoán thủ công)

- Toàn văn không được sót câu mẫu liệt kê ba đoạn chưa xử lý.
- Toàn bộ các diễn đạt rủi ro cao bị trúng đều đã được viết lại hoặc ghi nhận `deviation`.
- Hoàn thành tối thiểu 3 chỗ viết lại theo hướng "câu trừu tượng → câu hành vi" (tính trên phạm vi toàn văn).
- Cuối chương có áp lực bước tiếp theo hoặc câu hỏi mở có thể cảm nhận rõ ràng.
- Nếu vẫn giữ lại diễn đạt rủi ro cao, phải giải thích lý do giữ lại trong `deviation`.

### Kiểm tra cuối Phase 1 (giữ nguyên bản)

- [ ] Đã kiểm tra toàn văn từ vựng rủi ro cao và thay thế những chỗ cần thiết.
- [ ] Không xuất hiện câu thuyết minh ba đoạn (trước tiên / thứ hai / cuối cùng).
- [ ] Đối thoại có ý đồ xung đột thật sự, không phải bài giảng truyền đạt thông tin.
- [ ] Kiểm tra lằn ranh đỏ độc điểm `No-Poison` theo mục 5 (danh sách này chỉ phủ phần Anti-AI).
- [ ] Sau khi chỉnh sửa không phá vỡ nguyên tắc "thiết lập là vật lý / dàn ý là pháp luật".

## 3. Thứ tự ưu tiên sửa vấn đề thẩm định

| Mức độ nghiêm trọng | Quy tắc xử lý |
|---|---|
| `critical` | Bắt buộc sửa; nếu không thể sửa phải ghi `deviation` kèm nguyên nhân |
| `high` | Bắt buộc ưu tiên xử lý; nếu không thể sửa phải ghi `deviation` |
| `medium` | Xử lý tùy dung lượng và lợi ích mang lại |
| `low` | Có thể chọn lọc xử lý để tối ưu thêm |

Hành động sửa tương ứng theo từng loại:
- `OOC`: Khôi phục khẩu khí, khẩu vị rủi ro và ranh giới ra quyết định của nhân vật
- `POWER_CONFLICT`: Hạ năng lực về đúng cảnh giới hợp pháp, hoặc bổ sung "con đường đạt được + cái giá"
- `TIMELINE_ISSUE`: Bổ sung neo trôi thời gian
- `LOCATION_ERROR`: Bổ sung quá trình di chuyển và neo không gian
- `PACING_IMBALANCE`: Bổ sung sự kiện đẩy tiến bị thiếu hoặc cắt bỏ đoạn thuyết minh dư thừa
- `CONTINUITY_BREAK`: Bổ sung câu nối và hành động chuyển tiếp

## 4. Quy tắc phân tầng truyện mạng

### Hard (bắt buộc đáp ứng)

1. Chương này có tối thiểu 1 điểm đẩy tiến rõ rệt (ít nhất một trong các mặt: thông tin / hành động / quan hệ / cục diện).
2. Đối thoại then chốt xác định được ý đồ (ít nhất một trong các kiểu: thăm dò / gây áp lực / né tránh / dẫn dụ).
3. Câu phán đoán trừu tượng được chuyển sang diễn đạt bằng "hành động / phản ứng / cái giá".

### Soft (khuyến nghị đáp ứng)

1. Đầu chương khuyến nghị vào xung đột / rủi ro / cảm xúc mạnh trong 200–400 chữ đầu tiên.
2. Giữa chương có xung nhịp (tham khảo 800–1400 chữ một nhịp; chương ngắn tối thiểu một lần).
3. Nửa sau hoặc cuối chương giữ lại câu hỏi mở hoặc neo kỳ vọng bước tiếp theo.

### Style (chọn lọc tối ưu theo loại chương)

1. Tránh để đoạn giải thích thuần túy kéo dài liên tục, ưu tiên xen kẽ "thông tin + hành động/phản ứng".
2. Cho phép kết chương êm dịu, nhưng không được cắt ngang máy móc.

## 5. Né tránh độc điểm No-Poison (5 loại)

1. Đẩy tiến hạ trí tuệ: Nhân vật bỏ qua lẽ thường chỉ để phục vụ cho cốt truyện đi tiếp.
2. Hiểu lầm gượng ép: Chuyện nói một câu là rõ lại kéo dài lê thê.
3. Thánh mẫu không cái giá: Tha thứ vô điều kiện cho đối tượng rủi ro cao.
4. Nhân vật phụ công cụ: Chỉ xuất hiện ở các nút chức năng, không có động cơ độc lập.
5. Phán xét tiêu chuẩn kép: Cùng một hành vi nhưng tiêu chuẩn đánh giá bất nhất mà không có lời giải thích tự sự.

Khi chạm phải bất kỳ độc điểm nào, bắt buộc phải bổ sung ít nhất hai trong ba yếu tố "động cơ / trở lực / cái giá".

## 6. Lằn ranh đỏ khi trau chuốt (không được vượt qua)

- Không đổi chiều hướng cốt truyện (dàn ý là pháp luật)
- Không đổi ranh giới vật lý của bộ thiết lập (thiết lập là vật lý)
- Không xóa phục bút then chốt
- Không cưỡng ép viết lại đường nền quan hệ nhân vật

## 7. Định dạng đầu ra (sau khi trau chuốt xong)

Bắt buộc xuất ra:
1. Chính văn chương truyện sau khi đã trau chuốt
2. Tóm tắt chỉnh sửa (cấu trúc như sau)

```text
[Báo cáo trau chuốt]
- Vấn đề nghiêm trọng đã sửa: N chỗ
- Vấn đề ưu tiên cao đã sửa: N chỗ
- Vấn đề trung bình/thấp đã sửa: N chỗ
- Viết lại Anti-AI: N chỗ
- anti_ai_force_check: pass/fail
- Rủi ro độc điểm: pass/fail
- Nhật ký sai lệch (deviation):
  - {vị trí}: {nguyên nhân}
```

Nếu `critical` chưa về 0, bắt buộc phải đánh dấu rõ "Chưa đạt" và quay lại Step 4 để tiếp tục sửa.

</instructions>

<examples>

<example>
<input>Phong cách AI: Trước tiên, hắn phải lấy được bằng chứng; thứ hai, hắn phải giữ ổn định đồng đội; cuối cùng, hắn mới công khai phản kích.</input>
<output>Hắn nhét chặt tập bằng chứng vào lòng bàn tay, quay người đi tìm đồng đội. Phải giữ yên được nội bộ trước, cú phản kích mới có thể một đao thấy máu.</output>
</example>

<example>
<input>Phong cách AI: Hắn vô cùng phẫn nộ, trong lòng trăm mối cảm xúc ngổn ngang.</input>
<output>Các đốt ngón tay hắn siết chặt đến trắng bệch, cổ họng nghẹn cứng một hơi thở nặng nề. Chỉ cần chậm thêm một giây nữa, hắn sẽ lập tức ra tay.</output>
</example>

</examples>

<errors>
❌ Bỏ qua `critical/high` mà nhảy thẳng sang chỉnh nhẹ văn phong
✅ Xử lý sạch lỗi trước, rồi mới điều chỉnh phong cách

❌ Chỉ thay mỗi từ vựng rủi ro cao mà không sửa cấu trúc cụm câu
✅ Viết lại cụm câu theo hướng "câu trừu tượng → câu hành vi"

❌ Đổi cả sự thật cốt truyện chỉ để xóa dấu vết AI
✅ Chỉ sửa cách diễn đạt, tuyệt đối không sửa kết quả sự kiện
</errors>

<checklist>
- [ ] Đã sửa `critical` hoặc ghi nhận `deviation`
- [ ] Đã sửa `high` hoặc ghi nhận `deviation`
- [ ] Đã vượt qua toàn bộ quy tắc `Hard`
- [ ] Đã vượt qua kiểm tra toàn văn Phase 1 Anti-AI
- [ ] `anti_ai_force_check=pass`
- [ ] Đã kiểm tra 5 loại độc điểm `No-Poison`
- [ ] Không chạm vào lằn ranh đỏ khi trau chuốt
</checklist>
