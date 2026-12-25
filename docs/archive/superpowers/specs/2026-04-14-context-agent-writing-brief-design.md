# Thiết kế gom phiếu nhiệm vụ viết về Context Agent

> **Ngày**: 2026-04-14
> **Trạng thái**: bản thảo v1
> **Định vị**: gom cửa vào trước khi viết, cải tạo ranh giới đầu vào giữa `context-agent` và `writer`

---

## 1. Định vị tài liệu

### 1.1 Thiết kế này giải quyết vấn đề gì

Chuỗi trước khi viết hiện có ba vấn đề:

1. `Step 0.5` và `context-agent` chồng trách nhiệm
2. Gói sáng tác hiện có giống bảng kiểm toán, không giống phiếu nhiệm vụ mà tác giả muốn nhận
3. `writer` vẫn tiếp xúc gián tiếp quá nhiều tư liệu gốc, khiến mặt đầu vào chưa thật sự gom lại

Thiết kế này không dựng thêm một bộ bản nền mới, mà là:

- Để `context-agent` thành cửa lắp ráp duy nhất trước khi viết
- Để gói nhiệm vụ do research hiện ghép ra tiếp tục làm **bản nền nội bộ**
- Trên đó sinh một bản **phiếu nhiệm vụ viết** chỉ dành cho `writer` đọc

### 1.2 Kết luận một câu

Mạch chính về sau phải đổi thành:

```text
context-agent
  -> research
  -> gói nhiệm vụ hiện tại (bản nền nội bộ)
  -> phiếu nhiệm vụ viết
  -> writer
```

Trong đó:

- Bản nền nội bộ tiếp tục phục vụ chính agent
- `writer` chỉ nhận `phiếu nhiệm vụ viết`
- Việc này hiện thực như **dữ kiện ở tầng gọi**, không viết vào ràng buộc hiển thị của `writer`

---

## 2. Mục tiêu và phi mục tiêu thiết kế

### 2.1 Mục tiêu

Lần cải tạo này chỉ đạt 6 mục tiêu:

1. Thu hồi `Step 0.5`, nhập vào `context-agent`
2. Giữ gói nhiệm vụ hiện có làm bản nền nội bộ, không phát minh định dạng bản nền mới
3. Thêm sản phẩm cuối `phiếu nhiệm vụ viết`
4. Để mặt đầu vào của `writer` trên thực tế gom về một phiếu nhiệm vụ
5. Chuyển các quy tắc cứng nhắc thành giọng đặt bài tự nhiên
6. Giữ `anti-ai-guide.md` và `core-constraints.md` làm nguồn dữ kiện trước khi viết

### 2.2 Phi mục tiêu

Thiết kế này nêu rõ không làm:

1. Không làm lại schema `story_contract`
2. Không yêu cầu cho `writer` thấy hợp đồng, danh sách kiểm tra, nguồn quy tắc
3. Không yêu cầu lập bảng ánh xạ trường cho phiếu nhiệm vụ
4. Không tách `anti-ai-guide.md` vào CSV
5. Không chuyển hết mọi nội dung `core-constraints.md` cho `writer`

---

## 3. Nguyên tắc cốt lõi

### 3.1 Cô lập dữ kiện, không viết thành ràng buộc bằng lời

`writer` chỉ đọc phiếu nhiệm vụ, việc này phải hiện thực qua tầng gọi.

Nhưng đừng viết vào prompt của `writer`:

- "Bạn chỉ được xem phiếu nhiệm vụ"
- "Đừng đọc tư liệu khác"
- "Hợp đồng ở chỗ kia"

Lý do rất đơn giản:

- Một khi phải dựa vào prompt để nhấn mạnh ranh giới, tức là ranh giới chưa thật sự đứng vững ở tầng điều phối
- Nếu `writer` vẫn thấy thiếu thông tin, phải truy về chất lượng phiếu nhiệm vụ, chứ không phải nới quyền cho `writer`

### 3.2 Phiếu nhiệm vụ viết phải giống đặt bài, không giống bản hướng dẫn

Văn bản `writer` nhìn thấy không nên còn là:

- Điều khoản hợp đồng
- Danh sách kiểm tra
- Trải phẳng các điều cấm
- Triển khai trường kiểu kiểm toán

Mà phải giống một cộng sự hiểu sáng tác đang dặn dò về chương này:

- Chương này viết gì
- Ai có mặt
- Sẽ xảy ra chuyện gì
- Nên nắm cảm giác gì
- Khép ở đâu

### 3.3 Ưu tiên sinh theo ngữ nghĩa, không làm bảng ánh xạ cứng

`context-agent` phải dựa vào bản nền nội bộ để sinh phiếu nhiệm vụ theo ngữ nghĩa.

Nghĩa là:

- Không làm bảng ánh xạ kiểu "trường A bắt buộc sang đoạn B"
- Chỉ quy định phiếu nhiệm vụ phải nói rõ điều gì
- Không quy định phải ghép cứng theo thứ tự trường nào

### 3.4 Giữ toàn văn quy tắc chung, văn bản cuối viết tự nhiên

`anti-ai-guide.md` và `core-constraints.md` tiếp tục tồn tại làm nguồn dữ kiện trước khi viết.

Nhưng khi vào phiếu nhiệm vụ cuối cùng, chúng phải được chuyển thành giọng tự nhiên.

Trong thân phiếu không được xuất hiện:

- `Anti-AI`
- `kiểm tra`
- `ràng buộc`
- `hợp đồng`
- `blocking_rules`
- Tên tệp hoặc đường dẫn

---

## 4. Cấu trúc hai tầng

### 4.1 Bản nền nội bộ

Bản nền nội bộ không thêm cấu trúc mới, dùng thẳng gói nhiệm vụ do research của `context-agent` hiện ghép ra.

Nó tiếp tục gồm:

- Dàn ý chương
- Tóm tắt phần trước
- `story_contract`
- latest accepted `CHAPTER_COMMIT`
- `plot_structure`
- `prewrite_validation`
- `reader_signal`
- `genre_profile`
- `writing_guidance`
- `long_term_memory`
- Các kết quả research khác khi cần

Đồng thời, trước khi sinh phiếu nhiệm vụ, `context-agent` còn phải đọc toàn văn:

- `references/shared/core-constraints.md`
- `skills/webnovel-write/references/anti-ai-guide.md`

Hai tài liệu này vào bản nền nội bộ, nhưng không đưa nguyên dạng vào phiếu nhiệm vụ cuối.

### 4.2 Phiếu nhiệm vụ viết

`Phiếu nhiệm vụ viết` là đầu vào duy nhất cho `writer`.

Nó chỉ giữ thông tin có ích trực tiếp cho việc thành văn, và viết lại theo giọng đặt bài.

Nó không để lộ:

- Nguồn
- Tên tệp
- Tầng hợp đồng
- Quy trình kiểm tra
- Quy trình xử lý dữ liệu

---

## 5. Nội dung nào không vào CSV

### 5.1 Nêu rõ không vào CSV

Các nội dung sau tiếp tục giữ làm tài sản md hoặc tầng mẫu:

1. `anti-ai-guide.md`
2. Quy trình toàn cục và quy tắc chung trong `core-constraints.md`
3. Bản thân mẫu phiếu nhiệm vụ viết
4. Ranh giới vai trò của `context-agent` / `writer`
5. Chính văn mỏ neo văn phong đầy đủ

Lý do như nhau:

- Những nội dung này không phải mục tìm khi cần
- Không phải trúng vài mục là đủ
- Thứ tự, giọng điệu và cấu trúc tổng thể bản thân đã là thông tin

### 5.2 Nội dung về sau vào CSV được

Các nội dung sau vẫn hợp để tiếp tục cấu trúc hóa:

1. Loại điểm sảng theo thể loại
2. Rủi ro nhịp theo thể loại
3. Định hướng lại cách viết theo cảnh
4. Độc điểm và lỗi thường gặp riêng của thể loại
5. Cách đẩy môtíp tình tiết tái dùng được

Tức là:

- Quy tắc vận hành viết chung thì không vào CSV
- Tri thức theo thể loại, theo cảnh, tìm kiếm được thì tiếp tục vào CSV

---

## 6. Cách xử lý `core-constraints` và `anti-ai-guide`

### 6.1 `anti-ai-guide.md`

Quy tắc cố định là:

1. Đọc toàn văn
2. Không tách vào CSV
3. Không đưa nguyên dạng cho `writer`
4. Chỉ chuyển thành lời nhắc tự nhiên trong phiếu nhiệm vụ

### 6.2 `core-constraints.md`

Quy tắc cố định là:

1. Đọc toàn văn
2. Không đưa nguyên dạng cho `writer`
3. Chỉ chắt lọc phần ảnh hưởng trực tiếp tới việc thành văn của chương này

Các nội dung sau thường không nên vào phiếu nhiệm vụ cuối:

- Data Agent
- `index.db`
- Quy trình xử lý thực thể mới
- Đường dẫn, lệnh, quy trình hệ thống
- Quy tắc hậu trường chỉ có nghĩa với việc vận hành hệ thống

### 6.3 Cách thể hiện cuối cùng

Trong phiếu nhiệm vụ cuối, cả hai tài liệu này chỉ được thành kiểu diễn đạt như sau:

- "Chương này đẩy người và việc đi trước đã, đừng vội giải thích"
- "Cảm xúc cố đặt vào hành động và phản ứng, đừng vừa vào đã nói toạc ra"
- "Kết đừng san phẳng cục diện, để lại chút gì chưa hẳn chạm đất"

Mà không phải:

- "Thực hiện mục 3 của Anti-AI"
- "Tuân thủ ba định luật"
- "Kiểm tra blocking rules"

---

## 7. Cấu trúc cố định của phiếu nhiệm vụ viết

Phiếu nhiệm vụ cuối cố định năm đoạn.

### 7.1 Lời ủy thác mở đầu

Nói rõ trước đây là truyện gì, chương nào, chương này tóm một câu phải viết thành gì.

Nên giống như:

- Bây giờ bạn viết chương 12 "Tiêu đề nào đó" của truyện "Truyện nào đó"
- Chương này chủ yếu viết...
- Trọng điểm không phải... mà là...

### 7.2 Câu chuyện của chương này

Nói rõ:

- Chương này ai phải làm gì
- Vì sao không làm không được
- Chỗ khó thật sự nằm ở đâu
- Cục diện sẽ được đẩy đi thế nào

### 7.3 Nhân vật của chương này

Chỉ viết thông tin nhân vật có ích trực tiếp cho việc thành văn:

- Trạng thái hiện tại
- Động lực trước mắt
- Tác dụng chính trong chương này
- Khuynh hướng nói năng và hành động

### 7.4 Chương này viết thế nào cho thuận

Đoạn này phụ trách tiếp nhận:

- Lời nhắc về nhịp
- Cách viết cảm xúc
- Cách viết đối thoại
- Khí chất tham khảo
- Mỏ neo văn phong
- Lời nhắc tự nhiên chuyển từ `anti-ai-guide` và `core-constraints`

Đây là phần then chốt nhất của cả phiếu nhiệm vụ.

### 7.5 Chương này khép ở đâu

Chỉ nói kết nên dừng ở cảm giác nào:

- Một hành động nào đó
- Một hình ảnh nào đó
- Một câu thoại nào đó
- Một cảm giác dang dở nào đó

Không kể phẳng hết mọi việc.

---

## 8. Yêu cầu ngôn ngữ

Ngôn ngữ của `phiếu nhiệm vụ viết` phải đạt:

1. Ngắn gọn, dễ hiểu
2. Ưu tiên câu ngắn
3. Không làm màu
4. Không lên lớp
5. Không viết giọng nội quy
6. Không để lộ thuật ngữ hệ thống

Giọng điệu gợi ý:

- Giống một tác giả cộng sự hiểu sáng tác
- Giống đang dặn chương này viết thế nào cho thuận hơn
- Giống đặt bài, không giống sổ tay thao tác

---

## 9. Cải tạo quy trình

### 9.1 Quy trình mới

Mạch chính trước khi viết về sau đổi thành:

```text
Step 1: context-agent
  -> research
  -> sinh bản nền nội bộ
  -> sinh phiếu nhiệm vụ viết

Step 2: writer
  -> chỉ nhận phiếu nhiệm vụ viết
  -> phác thảo thẳng chính văn
```

### 9.2 Xử lý `Step 0.5`

Trách nhiệm của `Step 0.5` hiện có phải thu hồi hết về `context-agent`.

Không cho phép nữa:

- Một phần thông tin do `context-agent` làm
- Một phần thông tin do `writer` tự bổ sung
- Một phần lời nhắc lúc viết mới ghép tạm

### 9.3 Ngữ nghĩa thất bại

Nếu `writer` chỉ đọc phiếu nhiệm vụ mà vẫn cho thấy:

- Thiếu thông tin
- Sai cảm xúc
- Xung đột không rõ
- Nhịp bị cứng

thì ưu tiên phán đoán là:

- `context-agent` viết phiếu nhiệm vụ chưa đủ tốt

chứ không phải tiếp tục mở tư liệu gốc cho `writer`.

---

## 10. Tiêu chuẩn nghiệm thu

Xong lần cải tạo này, ít nhất phải đạt:

1. `context-agent` thành cửa lắp ráp duy nhất trước khi viết
2. Gói nhiệm vụ hiện có tiếp tục dùng làm bản nền nội bộ
3. Đầu vào cuối cùng của `writer` chỉ còn một phiếu nhiệm vụ viết
4. Trong thân phiếu không xuất hiện các từ "ràng buộc / kiểm tra / hợp đồng / Anti-AI"
5. Thân phiếu đọc như đặt bài, không như giải thích nội quy
6. Toàn văn `anti-ai-guide.md` tiếp tục tham gia sinh, nhưng không để lộ nguyên dạng
7. Toàn văn `core-constraints.md` tiếp tục tham gia sinh, nhưng chỉ chọn phần liên quan thành văn để chuyển

---

## 11. Đề nghị thực hiện

Thứ tự hiện thực đề nghị như sau:

1. Sửa phần giải thích trách nhiệm của `context-agent` trước
2. Rồi sửa mẫu sinh phiếu nhiệm vụ
3. Rồi thu dẹp trách nhiệm trùng lặp của `Step 0.5`
4. Cuối cùng chuyển mặt đầu vào của `writer` sang chỉ đọc phiếu nhiệm vụ

Lần này đừng đụng schema hợp đồng trước, cũng đừng mở rộng CSV trước.

Gom cửa vào trước khi viết và văn bản cuối lại trước, lợi ích lớn nhất, rủi ro nhỏ nhất.
