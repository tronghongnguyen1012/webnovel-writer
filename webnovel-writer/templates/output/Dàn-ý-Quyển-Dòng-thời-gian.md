# Quyển {volume_id} - Bảng Dòng thời gian

> Bảng này là nguồn sự thật duy nhất cho trục thời gian của quyển; các trường thời gian trong dàn ý chương (`Mốc thời gian`, `Khoảng thời gian trong chương`, `Trạng thái đếm ngược`) phải nhất quán với bảng này.

## Thiết lập thời gian cấp quyển

| Hạng mục | Giá trị |
|------|-----|
| Mốc chuẩn thời gian | {Ví dụ: Ngày 1 Mạt thế / Tiên lịch năm 3021 - Mùa xuân / Hiện đại tháng 3 năm 2026} |
| Khoảng thời gian toàn quyển | {Ví dụ: Ngày 1-30 Mạt thế / Khoảng 1 tháng} |
| Sự kiện đếm ngược then chốt | {Ví dụ: Cạn kiệt vật tư D-7 / Đại tỷ tông môn D-10 / Không có} |

## Trục thời gian theo chương

| Chương | Mốc thời gian | Khoảng thời gian trong chương | Khoảng cách với chương trước | Trạng thái đếm ngược | Ghi chú |
|------|---------|---------|-----------|-----------|------|
| Chương 1 | {Ngày 1 Mạt thế - Sáng sớm} | {4 giờ} | {-} | {Cạn kiệt vật tư D-7} | {Mở đầu} |
| Chương 2 | {Ngày 1 Mạt thế - Trưa} | {3 giờ} | {0 (nối tiếp)} | {D-7} | {} |
| Chương 3 | {Ngày 1 Mạt thế - Chiều tối} | {2 giờ} | {2 giờ} | {D-7} | {} |
| Chương 4 | {Ngày 2 Mạt thế - Sáng sớm} | {6 giờ} | {Qua đêm} | {D-6} | {Cần giải thích quãng ban đêm} |
| ... | ... | ... | ... | ... | ... |

## Quy tắc nhảy thời gian

### Bước tiến thời gian được phép
- Liên tục trong cùng ngày: không cần giải thích đặc biệt
- Qua đêm (6-12 giờ): cần 1-2 câu chuyển tiếp (như "Một đêm không chuyện" / "Nghỉ ngơi một đêm")
- Qua ngày (1-3 ngày): cần đoạn chuyển tiếp hoặc chương chuyển tiếp giải thích những gì xảy ra trong khoảng thời gian đó
- Bước nhảy lớn (>3 ngày): bắt buộc có chương chuyển tiếp hoặc mốc thời gian rõ ràng ("Ba ngày sau")

### Thao tác thời gian bị cấm
- ❌ Nhảy ngược thời gian (trừ khi là hồi tưởng / flashback có đánh dấu rõ ràng)
- ❌ Nhảy cóc đếm ngược (D-5 không được nhảy thẳng sang D-2)
- ❌ Đẩy thời gian qua quãng dài mà không có lời giải thích

## Theo dõi sự kiện đếm ngược

| Tên sự kiện | Khởi điểm | Trạng thái hiện tại | Chương kích hoạt | Kết quả |
|---------|------|---------|---------|------|
| {Cạn kiệt vật tư} | {D-7} | {Đang diễn ra / Đã kích hoạt / Đã hóa giải} | {Chương N} | {} |
| {Đại tỷ tông môn} | {D-10} | {} | {} | {} |

## Danh sách kiểm tra xác minh

Sau khi hoàn thành dàn ý chương của quyển này, hãy kiểm tra các hạng mục sau:

- [ ] Đã điền mốc thời gian cho mọi chương
- [ ] Thời gian tăng đơn điệu (không nhảy ngược)
- [ ] Các chương qua đêm / qua ngày đều có đoạn chuyển tiếp rõ ràng
- [ ] Đếm ngược tiến triển chính xác (mỗi ngày trôi qua D-N → D-(N-1))
- [ ] Mọi bước nhảy thời gian lớn đều có giải thích hợp lý
