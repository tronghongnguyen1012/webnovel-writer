---
name: foreshadowing
purpose: Tải khi phân tích độ khẩn cấp và quản lý phục bút
---

<context>
Tệp này dùng để tham khảo quản lý phục bút. Mô hình đã nắm sẵn kỹ thuật cài cắm phục bút tự sự thông thường, nên ở đây chỉ bổ sung phân tầng phục bút đặc thù của truyện mạng, chu kỳ thu hồi và công thức tính độ khẩn cấp.
</context>

<instructions>

## Phân loại tầng phục bút

| Tầng (giữ nguyên enum) | Chu kỳ thu hồi | Trọng số | Ví dụ |
|---|---|---|---|
| **`核心`** (cốt lõi) | 50–300 chương | 3.0x | Thân thế nhân vật chính, trùm cuối, lai lịch bàn tay vàng |
| **`支线`** (tuyến phụ) | 30–100 chương | 2.0x | Động cơ nhân vật phụ, vật phẩm bí ẩn, bí mật sư môn |
| **`装饰`** (trang trí) | 10–30 chương | 1.0x | Chi tiết bối cảnh, thói quen nhỏ, câu nhắc của người qua đường |

## Công thức tính độ khẩn cấp

```text
Độ khẩn cấp = (Số chương đã trôi qua / Số chương mục tiêu) × Trọng số tầng
```

**Đánh giá trạng thái**:
- 🔴 Critical: Vượt quá chương mục tiêu HOẶC phục bút `核心` (cốt lõi) quá 50 chương chưa thu hồi
- 🟡 Warning: >80% chương mục tiêu HOẶC phục bút `支线` (tuyến phụ) quá 80 chương chưa thu hồi
- 🟢 Normal: Đang nằm trong kế hoạch

## Kỹ thuật cắm phục bút

| Kỹ thuật | Phương pháp | Ví dụ |
|---|---|---|
| Cắm thuận tay | Nhắc lướt tự nhiên giữa mạch truyện bình thường | Lúc lật sách ở Tàng Thư Các thấy truyền thuyết "Thôn Thiên Ma Công" |
| Cắm qua thoại | Hé lộ khéo qua lời nói của nhân vật | "Thể chất của ngươi rất đặc biệt..." |
| Cắm qua tiểu tiết | Chi tiết nhỏ ít ai để ý | Tượng thần trong miếu đổ bị thiếu một cánh tay |
| Cắm qua giấc mơ | Gợi báo tương lai qua mộng cảnh | Mơ thấy thế giới nhuốm máu và một bóng lưng mờ ảo |

## Cách thức thu phục bút

| Cách thức | Tầng áp dụng | Hiệu ứng |
|---|---|---|
| Hé lộ trực tiếp | Tầng nông | Giải đáp nhanh gọn |
| Bóc tách từng lớp | Tầng trung | Dần dần phơi bày chân tướng |
| Đảo chiều bất ngờ | Tầng sâu | Tạo chấn động và kinh ngạc lớn |

## Khuyến nghị mật độ phục bút

| Độ dài tác phẩm | Tầng nông | Tầng trung | Tầng sâu |
|---|---|---|---|
| Truyện ngắn (~10 vạn chữ) | 5–10 đường | 2–3 đường | 1 đường |
| Truyện vừa (~50 vạn chữ) | 20–30 đường | 5–10 đường | 2–3 đường |
| Truyện dài (200 vạn chữ+) | 50+ đường | 20+ đường | 5–10 đường |

**Nguyên tắc**: Không triển khai quá 5 phục bút song song cùng lúc

## Điều kiêng kỵ

- Cắm rồi bỏ xó không thu (làm hụt hẫng kỳ vọng của độc giả)
- Gượng ép bịa lý do thu hồi (lộ rõ là chắp vá về sau)
- Phục bút lộ liễu quá mức (nhìn phát đoán ra ngay)
- Cắm quá nhiều phục bút cùng lúc (độc giả không nhớ nổi)

</instructions>

<examples>

<example>
<input>Thiết kế phục bút thân thế nhân vật chính (tầng cốt lõi)</input>
<output>
**Chương 1 (cắm)**: Cha của nhân vật chính mất tích bí ẩn
**Chương 50 (manh mối)**: Phát hiện bức thư cha để lại, nhắc tới Bắc Vực
**Chương 100 (manh mối)**: Tìm thấy tung tích của cha tại Bắc Vực
**Chương 200 (thu hồi)**: Người cha lộ diện — hóa ra ông đi phong ấn Ma Thần!

**Cách thu**: Bóc tách từng lớp
**Kỹ thuật cắm**: Cắm qua thoại (lời trăn trối của mẹ) + Cắm qua tiểu tiết (miếng ngọc bội cha để lại)
</output>
</example>

<example>
<input>Phân tích độ khẩn cấp phục bút</input>
<output>
**Chương hiện tại**: 80
**Phục bút F-001**: Ngọc bội bí ẩn (`核心` [cốt lõi], target=50)
  Độ khẩn cấp = (80/50) × 3.0 = 4.8
  Trạng thái: 🔴 Critical (Đã quá hạn mục tiêu!)

**Phục bút F-002**: Thân phận sư muội (`支线` [tuyến phụ], target=100)
  Độ khẩn cấp = (80/100) × 2.0 = 1.6
  Trạng thái: 🟡 Warning (>80%)

**Phục bút F-003**: Chi tiết miếu đổ (`装饰` [trang trí], target=120)
  Độ khẩn cấp = (80/120) × 1.0 = 0.67
  Trạng thái: 🟢 Normal
</output>
</example>

<example>
<input>Thiết kế mạch ngầm dẫn dắt từ xa</input>
<output>
**Chương 10**: Nhân vật chính gặp một ông lão ăn mày, bèn tặng ông một viên đan dược
**Chương 30**: Nhân vật chính lại gặp ông lão ấy, ông chỉ cười không nói
**Chương 50**: Vào thời khắc sinh tử, ông lão bất ngờ ra tay cứu nguy
**Chương 100**: Thân phận thật sự của ông lão được hé lộ — Đại năng thượng cổ!

**Kỹ thuật**: Mỗi lần xuất hiện đều để lại một chút huyền nghi, tuyệt đối không nói toẹt ra
</output>
</example>

</examples>

<errors>
❌ Cắm rồi bỏ quên không thu (độc giả chửi "đào hố không lấp") → ✅ Lập danh sách phục bút, định kỳ thu hồi
❌ Gượng ép bẻ lái để thu (khiên cưỡng, chắp vá) → ✅ Cắm càng sớm thì lúc thu càng phải hợp lý chặt chẽ
❌ Phục bút quá lộ liễu (nhìn một cái là biết tỏng) → ✅ Nửa ẩn nửa hiện, đừng viết quá phơi bày
❌ Mở cùng lúc 10+ phục bút → ✅ Chạy song song tối đa 5 phục bút
❌ Phục bút cốt lõi quá 50 chương chưa thu → ✅ Kiểm tra độ khẩn cấp, thu hồi kịp thời
</errors>
