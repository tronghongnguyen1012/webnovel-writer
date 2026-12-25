---
name: common-mistakes
purpose: Tải để rà soát nhanh khi thẩm định chất lượng, nhận diện các lỗi thường gặp
---

<context>
Tệp này dùng để tự kiểm tra nhanh chất lượng chương truyện. Mô hình đã nắm sẵn các lỗi viết lách thông thường, nên ở đây chỉ liệt kê những lỗi đặc thù khi sáng tác truyện mạng.
</context>

<instructions>

## Danh sách tự kiểm tra nhanh

| Hạng mục kiểm tra | Tiêu chuẩn đạt | Hậu quả nếu vi phạm |
|---|---|---|
| Chiến lực hợp lý | Thực lực nhân vật chính ≤ `state.json` | Phá vỡ hệ thống sức mạnh |
| Có điểm sảng | Tối thiểu 1 điểm sảng/chương | Độc giả bỏ truyện |
| Nhận diện thực thể | Thực thể mới có thể được Data Agent tự động trích xuất | Loạn bộ thiết lập |
| Nhất quán nhân vật | Đối thoại/hành vi khớp thiết lập nhân vật | OOC (lệch tính cách), tụt cảm xúc |
| Cân bằng nhịp truyện | Không kéo dài liên tiếp 5+ chương cùng một Strand | Gây ngán, mệt mỏi khi đọc |
| Theo dõi phục bút | Phục bút được nhận diện và ghi nhận đầy đủ | Bỏ quên phục bút |

</instructions>

<examples>

<example>
<input>Lỗi: Nhân vật chính Trúc Cơ tầng 3 lại đánh bại kẻ địch kỳ Kim Đan</input>
<output>
❌ **Vỡ khung sức mạnh**

✅ Cách sửa: Nếu bắt buộc phải vượt cấp chiến đấu, cần có:
- Bàn tay vàng / bí pháp gia trì
- Đối thủ đang bị thương / bị suy yếu
- Lợi thế địa hình / cạm bẫy hỗ trợ
</output>
</example>

<example>
<input>Lỗi: Cả chương nhân vật chính chỉ đi đường, không xung đột không điểm sảng</input>
<output>
❌ **Thiếu điểm sảng**

✅ Cách sửa: Trên đường di chuyển hãy cài thêm:
- Sự kiện bất ngờ (cướp bóc / yêu thú / kỳ ngộ)
- Tình cờ gặp nhân vật (đồng đội / kẻ địch / nữ chính)
- Phát hiện địa điểm ẩn / bảo vật
</output>
</example>

<example>
<input>Lỗi: Đột ngột xuất hiện "Tử Tiêu Tông", trong bộ thiết lập chưa hề có thế lực này</input>
<output>
❌ **Tự ý bịa thêm thiết lập**

✅ Cách sửa:
- Đảm bảo thế lực mới có tên gọi và miêu tả rõ ràng
- Data Agent sẽ tự động trích xuất và hỏi có đưa vào bộ thiết lập hay không
</output>
</example>

<example>
<input>Lỗi: Tính cách nhân vật chính "nhẫn nhịn điềm tĩnh", tự dưng nổi điên mất kiểm soát</input>
<output>
❌ **Nhân vật OOC (lệch tính cách)**

✅ Cách sửa:
- Đối chiếu tính cách trong hồ sơ nhân vật
- Nếu cần chuyển biến tâm lý phải có dọn đường trước (chạm giới hạn hành vi / kích thích cực lớn)
- Ghi rõ nguyên nhân thay đổi tính cách
</output>
</example>

<example>
<input>Lỗi: Lời thoại phản diện toàn mấy câu khuôn mẫu như "Tên sâu kiến như ngươi!", "Không tự lượng sức!"</input>
<output>
❌ **Đối thoại khuôn mẫu (một màu)**

✅ Cách sửa:
- Phản diện cấp C có thể hơi khuôn mẫu
- Từ cấp B trở lên phải có đầu óc và cá tính riêng
- Lời chế giễu cần tự nhiên và mang theo thông tin
</output>
</example>

</examples>

<errors>
❌ Vỡ khung sức mạnh (vượt cấp giết gọn không lý do) → ✅ Kiểm tra `state.json`, thiết lập đối thủ hợp lý
❌ Thiếu điểm sảng (cả chương không có xung đột) → ✅ Tối thiểu 1 điểm sảng; chương chuyển tiếp cũng phải có
❌ Tự ý bịa thêm thiết lập (miêu tả thực thể mới mập mờ) → ✅ Đảm bảo thực thể mới có tên gọi và miêu tả rõ ràng
❌ Nhân vật OOC (tính cách biến đổi đột ngột không lót nền) → ✅ Đối chiếu hồ sơ nhân vật, muốn chuyển biến phải dọn đường
❌ Nhịp truyện đơn điệu (10 chương liên tiếp chỉ đánh đấm) → ✅ Kiểm tra `strand_tracker`, luân chuyển Strand
❌ Quên phục bút (quá 100 chương chưa thu hồi) → ✅ Phục bút cốt lõi nên thu hồi trong vòng 50 chương
❌ Đối thoại khuôn mẫu (phản diện chỉ biết hô khẩu hiệu) → ✅ Phản diện cấp B trở lên phải có mưu lược
</errors>
