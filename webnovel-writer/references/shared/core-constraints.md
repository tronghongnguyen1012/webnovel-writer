---
name: core-constraints
purpose: Nạp trước mỗi lần viết chương để bảo đảm ba thiết luật cốt lõi được thực thi đúng
---

> **Skill phục vụ chính**: `webnovel-write` Step 2
> **Skill phục vụ phụ**: `webnovel-review` Step 2
> **Tầng nội dung**: Tầng bù đắp khuyết điểm (giao thức chống ảo giác đặc thù cho truyện mạng)

<context>
Tệp này dùng để kiểm tra các ràng buộc cốt lõi khi sáng tác chương. LLM đã biết các quy tắc viết văn nói chung, ở đây chỉ bổ sung giao thức chống ảo giác đặc thù của truyện mạng.
Lưu ý: Tệp này là nguồn chuẩn duy nhất (single source of truth) dùng chung; cấm sao chép và sửa riêng trong thư mục `references` của từng Skill. Nếu cần cập nhật, hãy sửa trực tiếp tệp này.
</context>

<instructions>

## Ba thiết luật (tự do thấp — bắt buộc thực thi chính xác)

| Thiết luật | Quy tắc | Cách kiểm tra |
|---|---|---|
| **Dàn ý là pháp luật** | Tuân thủ nghiêm ngặt dàn ý chương, không tự ý viết chệch hướng | Đối chiếu dàn ý khi thẩm định |
| **Thiết lập là vật lý** | Thực lực / chiêu thức / vật phẩm `≤` dữ liệu ghi trong `index.db` | Tra cứu xác nhận trước khi viết |
| **Phát minh phải nhận diện** | Thực thể mới do Data Agent tự động trích xuất | Xử lý sau khi viết xong chương |

## Quy trình xử lý thực thể mới

Quy tắc hiện hành: chính văn không còn yêu cầu gắn thẻ XML nữa:

1. **Khi viết**: Viết thẳng chính văn thuần túy; nhân vật, địa điểm và vật phẩm mới được miêu tả bình thường trong câu văn.
2. **Sau khi viết xong**: Data Agent tự động nhận diện thực thể mới và ghi vào `index.db`.
3. **Thực thể chưa chắc chắn**: Data Agent gắn nhãn `uncertain` để tác giả xác nhận thủ công.

## Phân tầng ràng buộc chương

### Hard (Bắt buộc)

- Đạt ngưỡng dễ hiểu: độc giả phải trả lời được "chuyện gì vừa xảy ra / ai đang làm gì / vì sao".
- Chương phải có tiến triển rõ ràng: nhận diện được ít nhất một trong các yếu tố gồm vấn đề, mục tiêu, cái giá, thay đổi quan hệ hoặc thay đổi thông tin.
- Nếu chương trước có lời hứa rõ ràng (móc câu / câu hỏi mở cuối chương), chương này bắt buộc phải đáp lại (có thể trả thưởng một phần, không nhất thiết giải quyết dứt điểm một lần).
- Cấm xuất chính văn giữ chỗ (như `[待补充]`, `[Cần bổ sung]`, `[TODO]`, `...（省略）...`, `...(lược bỏ)...`).

### Soft (Khuyến khích)

- Vào xung đột / rủi ro / cảm xúc mạnh càng sớm càng tốt (gợi ý trong 200–400 từ đầu chương, không đóng cứng ở mốc 120 từ).
- Câu hỏi mở hoặc neo kỳ vọng cho chương sau nên đặt ở cuối hoặc đoạn sau của chương (không ép cứng vào 80–150 từ cuối).
- Biến động cục diện nên giữ được nhịp độ (tham khảo một xung nhịp mỗi 800–1.400 từ; chương ngắn cần ít nhất một thay đổi thực chất).
- Tần suất vi trả thưởng bám theo gợi ý của profile thể loại, không bắt buộc cách đều máy móc.

### Style (Tăng cường tùy chọn)

- Đối thoại nên mang ý đồ rõ ràng (thăm dò / né tránh / gây áp lực / dẫn dụ), giảm câu thoại thuần giải thích.
- Tránh viết liên tiếp nhiều đoạn dài chỉ để giải thích; nếu buộc phải giải thích, nên cắt nhỏ theo nhịp "thông tin + hành động/phản ứng".
- Tránh kiểu kết chương máy móc như "rồi về phòng nghỉ ngơi"; nếu chọn nhịp kết lắng xuống, vẫn phải giữ lại một kỳ vọng chưa khép kín.

### Anti-AI (Phòng ngừa ngay khi viết)

- Cấm lặp lại cùng một cấu trúc câu từ 3 đoạn liên tiếp trở lên.
- Miêu tả cảm xúc phải đi qua hành vi hoặc phản ứng sinh lý, cấm dán nhãn trực tiếp (kiểu `"hắn cảm thấy X"`).
- Mỗi ~500 từ nên có ít nhất một lần đổi nhịp (chuỗi câu ngắn bùng nổ, chèn đối thoại, chuyển cảnh).
- Đối thoại phải có va chạm ý đồ, cấm biến hội thoại thành truyền tin một chiều.
- Cấm kết chương kiểu "hạ cánh an toàn" — bắt buộc giữ lại ít nhất một vấn đề chưa giải quyết hoặc cảm giác bất an.
- Cắt bỏ các phó từ sáo rỗng vạn năng (`từ từ` / `nhàn nhạt` / `khẽ` / `nhẹ nhàng` lặp dày đặc), thay bằng hành động cụ thể.

## Điểm sảng và nhịp truyện (điều chỉnh theo profile thể loại)

- Mật độ điểm sảng do thể loại và loại chương cùng quyết định: chương chuyển tiếp được phép mật độ thấp, nhưng không được phép "cả chương trắng tay không thu hoạch".
- Điểm sảng tổ hợp và điểm sảng cột mốc đánh giá theo cửa sổ trượt (5 chương / 10–15 chương) để cảnh báo sớm, không phán cứng từng chương đơn lẻ.
- Nếu cùng một loại điểm sảng lặp liên tiếp tới chương thứ 3, ghi nhận cảnh báo rủi ro; ưu tiên đổi biến thể hoặc cách triển khai khác.

## Cảnh báo cân bằng Strand

| Tuyến cốt truyện | Điều kiện cảnh báo |
|---|---|
| `Quest` (Tuyến chính) | Liên tiếp `5+` chương |
| `Fire` (Tuyến tình cảm) | Vắng mặt `> 10` chương |
| `Constellation` (Tuyến thế giới quan) | Vắng mặt `> 15` chương |

## Các điều cấm

- Giữ nguyên khối giữ chỗ như `[待补充]`, `[Cần bổ sung]`, `[TODO]`, `...（省略）...` → phải viết đầy đủ thành văn hoàn chỉnh.
- Đánh xong trận không có đoạn thu dọn hậu chiến (đặc biệt với thể loại đô thị dị năng).

</instructions>

<examples>

<example>
<input>Nhân vật chính cần dùng "Thiên Lôi Chưởng" để đánh bại kẻ địch</input>
<output>
1. Tra cứu `index.db` xem đã có kỹ năng "Thiên Lôi Chưởng" chưa.
2. Nếu đã có: dùng trực tiếp.
3. Nếu chưa có: viết rõ quá trình lĩnh hội hoặc thu nhận trong chính văn (bái sư / ngộ ra / nhận truyền thừa), Data Agent sẽ tự động trích xuất.
</output>
</example>

<example type="edge_case">
<input>Cốt truyện cần nhân vật chính lộ thực lực Trúc Cơ kỳ, nhưng index.db đang ghi Luyện Khí kỳ</input>
<output>
❌ Viết thẳng chiến lực Trúc Cơ kỳ → Vi phạm "Thiết lập là vật lý"
✅ Sắp xếp cảnh đột phá trước, để Data Agent cập nhật `index.db`, rồi mới thể hiện thực lực mới
</output>
</example>

</examples>

<errors>
❌ Miêu tả thực thể mới quá mơ hồ (không tự động nhận diện được) → ✅ Bảo đảm thực thể mới có tên gọi và miêu tả rõ ràng
❌ Nhân vật chính bỗng nhiên biết chiêu thức mới → ✅ Miêu tả con đường học/nhận chiêu thức trước khi dùng
❌ Thiết lập thực lực trước sau bất nhất → ✅ Tra `index.db` xác nhận trước khi viết
❌ Cả chương không có điểm tiến triển (không mục tiêu / không cái giá / không biến chuyển) → ✅ Bổ sung ít nhất một bước tiến nhận diện được
</errors>
