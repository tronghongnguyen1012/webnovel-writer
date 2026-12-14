---
name: pacing-control
purpose: Tải khi thẩm định nhịp truyện, chẩn đoán lỗi câu chữ lan man rườm rà
---

<context>
Tệp này dùng để thẩm định nhịp truyện và chẩn đoán tình trạng câu chữ rườm rà. Mô hình đã nắm sẵn kỹ thuật nhịp tự sự, nên ở đây chỉ bổ sung tiêu chuẩn mật độ thông tin đặc thù của truyện mạng và lối viết nhịp nhanh.
</context>

<instructions>

## Tiêu chuẩn mật độ thông tin

**Chỉ số cốt lõi**: Mỗi 1000 chữ phải đẩy được tối thiểu 1 nút cốt truyện thực chất

Định nghĩa **nút cốt truyện thực chất**:
- ✅ Nhân vật chính thu được thông tin / manh mối / năng lực mới
- ✅ Biến động quan hệ nhân vật (thiện cảm ±10, cừu hận ±10)
- ✅ Tăng chiến lực / đột phá / lĩnh ngộ chiêu thức mới
- ✅ Bước ngoặt cốt truyện (xung đột mới / mục tiêu mới / nguy cơ mới)
- ✅ Cắm hoặc thu hồi phục bút
- ❌ Tả cảnh thuần túy (trừ khi gắn chặt với cốt truyện)
- ❌ Độc thoại nội tâm lặp đi lặp lại
- ❌ Đối thoại vô nghĩa (chào hỏi xã giao suông)

**Thang chấm điểm**:

| Mật độ thông tin | Số lượng điểm sảng | Nội dung vô ích | Đánh giá |
|---|---|---|---|
| < 800 chữ/nút | ≥ 2 điểm | Không có | Xuất sắc 90–100 |
| 800–1000 chữ/nút | 1 điểm | Rất ít | Tốt 70–89 |
| 1000–1500 chữ/nút | 1 điểm | Có | Đạt 50–69 |
| > 1500 chữ/nút | 0 điểm | Rất nhiều | Không đạt, cần viết lại |

## Nhịp nhanh vs Nhịp chậm

| Phương diện | Nhịp chậm (Tiểu thuyết truyền thống) | Nhịp nhanh (Truyện mạng) |
|---|---|---|
| Tu luyện | Tả quá trình tu luyện suốt 3 chương | Kể gọn trong 3 đoạn, đoạn thứ 4 đột phá ngay |
| Dọn đường | Lót nền cho phản diện hết 5000 chữ | Lót nền 500 chữ, vào thẳng xung đột |
| Ra quyết định | Nhân vật chính đắn đo suốt 2 chương | Đắn đo trong 2 đoạn rồi hành động ngay |
| Phó bản | 20 chương mới xong | 5–8 chương hoàn tất |

## Mẫu cấu trúc chương

**Chương tiêu chuẩn (3000–5000 chữ)**:
```
Mở đầu 300–500 chữ: Nối tiếp chương trước + dựng bối cảnh
Dọn đường 800–1200 chữ: Dẫn vào xung đột cốt lõi của chương
Phát triển 1000–1500 chữ: Đẩy tiến tình tiết + bước đệm trước điểm sảng
Cao trào 500–800 chữ: Điểm sảng của chương bùng nổ
Kết thúc 300–500 chữ: Dư âm + gợi mở huyền nghi chương sau
```

**Chương chuyển tiếp (tránh câu chữ lan man)**:
```
Nhìn lại 200–300 chữ: Thu hoạch của chặng trước
Mục tiêu mới 500–700 chữ: Xác lập kế hoạch bước tiếp theo
Chuẩn bị 1000–1500 chữ: Dọn đường cho phần truyện kế tiếp
Xung đột nhỏ 500–800 chữ: Cài điểm sảng nhỏ (bắt buộc phải có!)
Huyền nghi 200–300 chữ: Kéo sang phần truyện tiếp theo
```

## Tiêu chuẩn nhịp theo từng thể loại

| Thể loại | Mật độ điểm sảng | Mật độ thông tin | Độ dung thứ cho đoạn dọn đường |
|---|---|---|---|
| Huyền huyễn / Tu tiên | Mỗi 5–8 chương 1 đại điểm sảng | 500–1000 chữ/nút | Trung bình |
| Đô thị truyện sảng | Mỗi 3–5 chương 1 đại điểm sảng | 400–800 chữ/nút | Thấp |
| Huyền nghi suy luận | Mỗi 10–15 chương 1 đại điểm sảng | 600–1200 chữ/nút | Cao |
| Truyện ngắn kiểu Zhihu | Mỗi chương tối thiểu 1 tiểu điểm sảng | 300–500 chữ/nút | Cực thấp |

</instructions>

<examples>

<example>
<input>Chương tu luyện đột phá — Bản gốc 1200 chữ, 1 nút cốt truyện</input>
<output>
❌ **Bản câu chữ (nhồi nước)** (1200 chữ, 1 nút cốt truyện):
Lâm Thiên ngồi xếp bằng, bắt đầu vận chuyển công pháp... (500 chữ tả chi tiết)
Linh khí từ từ chảy vào cơ thể... (300 chữ tả quá trình)
Thời gian từng khắc từng khắc trôi qua... (200 chữ)
Cuối cùng cũng đột phá! (50 chữ)
→ Mật độ thông tin = 1200 chữ/nút → Quá lê thê

✅ **Bản tinh gọn** (90 chữ, 3 nút cốt truyện):
Lâm Thiên ngồi xếp bằng, hệ thống Thôn Phệ điên cuồng hút lấy linh năng từ quả Thiên Lôi.
Ba canh giờ sau — "Ầm!" Trúc Cơ tầng tám!
Lâm Thiên mở mắt, nắm tay siết chặt khiến không khí nổ vang.
Ngoài cửa vọng vào tiếng kinh hô: "Mới ba ngày đã đột phá rồi sao?"
→ Mật độ thông tin = 30 chữ/nút → Nhịp gọn, căng
</output>
</example>

<example>
<input>Cảnh chuyển tiếp đi đường</input>
<output>
❌ **Bản câu chữ (nhồi nước)** (800 chữ):
Lâm Thiên bước trên đường núi, ngắm nhìn hàng cây hai bên... (độc thoại nội tâm 300 chữ)
Giữa đường gặp một con thỏ... (quan sát con thỏ 200 chữ)
Trên trời trôi qua mấy cụm mây... (tả thời tiết 300 chữ)

✅ **Bản tinh gọn** (80 chữ):
Lâm Thiên đi ròng rã ba ngày, rốt cuộc cũng đến cửa vào bí cảnh Huyết Sát. Vừa đặt chân vào trong, một luồng khí tức nguy hiểm đã ập thẳng vào mặt.
</output>
</example>

<example>
<input>Phát hiện 500 chữ liên tiếp không đẩy cốt truyện</input>
<output>
🔴 **Đánh dấu rườm rà nghiêm trọng**

Phương án chỉnh sửa:
A) Xóa hẳn đoạn đó
B) Nén lại thành 1–2 câu kể lướt
C) Cài thêm vi xung đột (người qua đường khiêu khích / sự cố bất ngờ)
</output>
</example>

</examples>

<errors>
❌ Mật độ thông tin > 1500 chữ/nút → ✅ Nén gọn hoặc bổ sung nút cốt truyện
❌ Cả chương không có điểm sảng → ✅ Cài tối thiểu 1 tiểu điểm sảng
❌ Dọn đường hơn 2000 chữ vẫn chưa vào xung đột → ✅ Tăng tốc ngay
❌ Chương chuyển tiếp chỉ chuyển cảnh thuần túy, không xung đột → ✅ Bắt buộc có tiểu điểm sảng
❌ Tả cảnh thuần túy liên tiếp 500 chữ → ✅ Xóa hoặc nén lại
</errors>
