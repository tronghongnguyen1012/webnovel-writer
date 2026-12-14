## Định vị
Tài liệu tham khảo điều chỉnh văn phong ở Step 4, biên tập lại chính văn cho đúng chất truyện mạng và xóa sạch dấu vết AI.

**Nguyên tắc ưu tiên tiếng Việt**: Mọi giải thích biên tập, nhật ký biên tập và tóm tắt thay đổi ở bước này đều viết bằng tiếng Việt tự nhiên. Chỉ giữ nguyên tiếng Anh cho các mã định danh máy không thể sửa như CLI flag, checker id, tên khóa JSON.

**Trách nhiệm**: Chuyển đổi văn phong + xóa dấu vết AI — viết lại cấu trúc câu, biến trừu tượng → cụ thể, tạo vị truyện mạng, thay thế phó từ vạn năng và mẫu miêu tả thần thái rập khuôn.

## Đầu vào
- Bản thảo thô chính văn (đầu ra Step 2A)
- Loại chương (chiến đấu / đối thoại / chuyển tiếp / đột phá)
- Yêu cầu móc câu (hook) (loại + độ mạnh)

## Đầu ra
- Chính văn mang đậm phong vị truyện mạng (số chữ ±10%)
- Nhật ký biên tập (ghi nhận các điều chỉnh chính)

Mục tiêu số chữ mặc định:
- Chương thông thường mặc định 2000–2500 chữ (trừ khi dàn ý hoặc bạn có chỉ định khác).

## Hạng mục cấm sửa (lằn ranh đỏ)
- ❌ Chiều hướng cốt truyện
- ❌ Thứ tự sự kiện
- ❌ Kết quả hành vi nhân vật
- ❌ Mô tả thiết lập / năng lực
- ❌ Nội dung phục bút

## Ràng buộc cứng (bắt buộc)
- ✅ Tách câu dài (>40 chữ), tránh chuỗi câu dài liên tiếp làm nặng nhịp đọc
- ✅ Phán đoán trừu tượng → chuyển thành hành động / phản ứng / cái giá
- ✅ Xóa bỏ "lời dẫn tổng kết" và các đoạn giải thích thuần túy dài dòng
- ✅ Trong chương phải có tối thiểu 1 nút thúc đẩy rõ rệt (thông tin / hành động / quan hệ / cục diện)

## Gợi ý mềm (ưu tiên thực hiện)
- ✅ Mở đầu vào thẳng xung đột / rủi ro / cảm xúc mạnh càng sớm càng tốt (khuyến nghị trong 200–400 chữ đầu)
- ✅ Nửa sau hoặc cuối chương có câu hỏi mở / neo kỳ vọng (không gò bó vào khung số chữ cố định)
- ✅ Vi trả thưởng (micro-payoff) nên bố trí 1–3 lần tùy loại chương, tránh rải đều tăm tắp một cách máy móc
- ✅ Mỗi chương ưu tiên có 1 chỗ "biến đổi định lượng được" (địa vị / tài nguyên / quan hệ / rủi ro)
- ✅ Loại móc câu ưu tiên "móc câu lựa chọn / móc câu nguy cơ", nhưng cho phép linh hoạt đổi theo thể loại
- ✅ Đối thoại giữ được "xung đột ý đồ", cắt giảm chào hỏi xã giao vô ích

## Trọng số phong cách theo thể loại (bổ sung)
- **Huyền huyễn / Tu tiên / Cao võ**: Tỷ trọng hành động và kết quả cao hơn, phần giải thích thuật ngữ đẩy ra sau.
- **Đô thị / Livestream / Thể thao điện tử (eSports)**: Nhịp thông tin nhanh hơn, đẩy mạnh chuỗi 3 nhịp "phản hồi - phản ứng - phản chế".
- **Ngôn tình / Truyện thế thân / Ngôn tình cẩu huyết**: Đẩy đường cong cảm xúc lên trước, cảnh then chốt bắt buộc có dịch chuyển quan hệ.
- **Huyền nghi / Quy tắc quái đàm / Cthulhu (Kỳ bí cổ thần)**: Manh mối tung ra phải thu hồi được, nỗi sợ đến từ quy tắc chứ không phải nhồi nhét tính từ.

## Thay thế nhanh dấu vết AI (bổ sung)
- Đổi "hắn vô cùng phẫn nộ" thành biểu đạt 3 nhịp "hành động + sinh lý + quyết định".
- Đổi "nói tóm lại / có thể nói" thành hành động kết luận trực tiếp, không dùng lối tự sự siêu văn bản.
- Khi có 3 câu liên tiếp cùng cấu trúc, ít nhất phải sửa 1 chỗ thành câu ngắn tạo điểm nổ.
- Thay phó từ vạn năng: "chậm rãi nói" → bỏ phó từ, thêm động tác dẫn trước ("Hắn đặt ly xuống — \"Không được.\"").
- Thay mẫu miêu tả thần thái: "trong mắt lóe lên một tia X" → tiểu tiết cá nhân hóa ("Cô vô thức xoắn gấu tay áo").
- Thay cụm dẫn thoại (said tag): "X nhàn nhạt nói" → dẫn bằng hành động ("Hắn không ngẩng đầu — \"Tùy anh.\""), tỷ lệ cụm dẫn thoại toàn văn không vượt quá 30%.
- Thay câu sáo nội tâm: "thầm nghĩ trong lòng" → viết thẳng câu suy nghĩ, xóa cụm "thầm nghĩ trong lòng".

## Điểm kiểm tra (xác minh sau khi biên tập)
| Hạng mục kiểm tra | Tiêu chuẩn | Cách xử lý khi chưa đạt |
|---|---|---|
| Xung đột mở đầu | Khuyến nghị vào xung đột / rủi ro / cảm xúc mạnh trong 200–400 chữ đầu | Bổ sung một đoạn dẫn vào xung đột |
| Neo kỳ vọng | Nửa sau hoặc cuối chương có câu hỏi mở / động lực sang chương tiếp | Bổ sung "câu hỏi mở" |
| Nhịp vi trả thưởng | Có 1–3 điểm vi trả thưởng và không chia khoảng cách đều đặn máy móc | Gộp hoặc sắp xếp lại điểm trả thưởng |
| Tỷ lệ câu dài | Câu >40 chữ chiếm <10% | Tách bớt câu dài |
| Đoạn giải thích | Không có đoạn giải thích thuần túy liên tiếp >200 chữ | Đánh tơi ra hoặc xóa bỏ |

## Thích ứng theo loại chương (dựa theo dàn ý, không dựa theo số chữ)
- **Chương đẩy tiến thông thường (mặc định 2000–2500 chữ)**: Thực thi toàn bộ ràng buộc cứng + ưu tiên triển khai các gợi ý mềm
- **Chương chuyển tiếp (xác định theo dàn ý chương / dàn ý quyển)**:
  - Phần dẫn nhập xung đột có thể nới rộng tới 400 chữ đầu
  - Vi trả thưởng có thể giảm xuống 0–1 lần, nhưng vẫn phải có 1 nút thúc đẩy rõ rệt
  - Độ mạnh của neo kỳ vọng có thể ở mức `weak`
  - Tư cách chương chuyển tiếp do dàn ý chương / dàn ý quyển quyết định, nghiêm cấm dùng ngưỡng số chữ để tự phán đoán
