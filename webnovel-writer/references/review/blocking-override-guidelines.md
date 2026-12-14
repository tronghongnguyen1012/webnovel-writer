---
name: blocking-override-guidelines
purpose: Tài liệu tham chiếu cho người dùng phán quyết blocking issue ở webnovel-review Step 6
---

# Hướng dẫn miễn trừ lỗi gây chặn (Blocking Override Guidelines)

> Skill phục vụ chính: `webnovel-review` Step 6
> Skill phục vụ phụ: `webnovel-write` Step 3 (tham chiếu khi lặp vòng xử lý `blocking`)
> Tầng nội dung: Tầng nhắc nhở / Tầng bù đắp khuyết điểm / Tầng bổ sung tri thức

---

## Tầng nhắc nhở

- Chỉ được phép `override` một `blocking issue` khi tác giả đã xác nhận rõ ràng là chấp nhận rủi ro.
- `override` không có nghĩa là "vấn đề không tồn tại", mà là "tác giả quyết định chấp nhận hệ quả".
- Sau khi `override`, vẫn phải giữ lại bản ghi `issue` gốc trong báo cáo thẩm định.

## Tầng bù đắp khuyết điểm

Các trường hợp sau **cấm đề xuất `override`**:

- `issue` liên quan tới **xung đột thiết lập** (năng lực nhân vật, quy tắc thế giới, quan hệ thế lực mâu thuẫn với bộ thiết lập).
- `issue` liên quan tới **xung đột dòng thời gian** (trình tự sự kiện, khoảng thời gian mâu thuẫn với các chương đã viết).
- `issue` liên quan tới **sai lệch sự thật** (nhân vật đã chết lại sống lại, vật phẩm đã hủy lại xuất hiện...).
- `issue` liên quan tới **đứt gãy tính liền mạch** (cuối chương trước và đầu chương này không khớp nối được với nhau).

Các trường hợp sau **có thể cân nhắc `override`** (nhưng vẫn phải hỏi ý kiến tác giả xác nhận):

- `issue` là **sai lệch nhịp truyện** (chương này hơi chậm hoặc hơi nhanh, nhưng không ảnh hưởng tính đúng đắn của cốt truyện).
- `issue` là **lệch nhẹ văn phong nhân vật** (ví dụ thoại hơi thiên về văn viết, nhưng hợp với thiết lập nhân vật).
- `issue` là **chưa phủ hết nút cấu trúc tùy chọn** (nút tùy chọn chưa thể hiện hết, nhưng toàn bộ nút bắt buộc đã phủ đủ).

## Tầng bổ sung tri thức

### Các tình huống điển hình có thể `override`

1. **Nhịp chương chuyển tiếp hơi chậm**: `reviewer` báo `pacing_score` thấp, nhưng chương này cố ý dọn đường lót nền, tác giả xác nhận rồi `override`.
2. **Phong cách thoại hơi thiên văn viết**: `reviewer` gắn nhãn `character` (lệch kiểu thoại), nhưng thiết lập nhân vật là học giả hoặc quan lại nên dùng văn phong trang trọng là hợp lý.
3. **Nút tùy chọn chưa phủ rõ**: Một nút tiến triển tùy chọn trong `CPN` được thể hiện ngầm trong chính văn thay vì viết thẳng ra.

### Các tình huống điển hình không được `override`

1. **Năng lực nhân vật vượt quá cảnh giới hiện tại**: Nhân vật chính dùng kỹ năng mà theo hồ sơ vẫn chưa thức tỉnh.
2. **Nhảy cóc địa điểm vô lý**: Chương trước đang ở thành A, chương này không giải thích gì đã xuất hiện ở thành B.
3. **Nhân vật đã chết bỗng nhiên xuất hiện lại**: Nhân vật đã viết chết dứt khoát ở chương trước lại góp mặt bình thường ở chương sau mà không có cơ chế giải thích.
