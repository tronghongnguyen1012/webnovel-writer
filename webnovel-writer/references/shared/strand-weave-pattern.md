---
name: strand-weave-pattern
purpose: Kiểm tra cân bằng ba tuyến truyện khi lập dàn ý chương để tránh nhịp truyện đơn điệu
---

<context>
Tệp này dùng để kiểm soát cân bằng các tuyến cốt truyện. LLM đã biết kỹ thuật tự sự đa tuyến cơ bản, ở đây chỉ bổ sung cơ chế đan xen ba tuyến đặc thù của truyện mạng và cấu trúc bộ theo dõi trong `state.json`.
Lưu ý: Tệp này là nguồn chuẩn duy nhất (single source of truth) dùng chung; cấm sao chép và sửa riêng trong thư mục `references` của từng Skill. Nếu cần cập nhật, hãy sửa trực tiếp tệp này.
</context>

<instructions>

## Định nghĩa và tỷ trọng ba tuyến truyện

| Tuyến (`Strand`) | Tỷ trọng | Định nghĩa | Tình tiết điển hình |
|---|---|---|---|
| **Quest (Tuyến chính)** | 55–65% | Nhiệm vụ cốt lõi, thăng cấp, chiến đấu, đoạt bảo | Đại hội tông môn, thám hiểm bí cảnh, đột phá cảnh giới, báo thù tát mặt |
| **Fire (Tuyến tình cảm)** | 20–30% | Phát triển quan hệ tình cảm (tình yêu / tình bạn / sư đồ) | Gặp gỡ mập mờ, anh hùng cứu mỹ nhân, xác nhận quan hệ |
| **Constellation (Tuyến thế giới quan)** | 10–20% | Mở rộng thiết lập, hé lộ thế lực/địa điểm mới, mạng lưới quan hệ xã hội | Tiết lộ thế lực ẩn giấu, giới thiệu đại lục mới, thân thế nhân vật chính |

## Quy tắc đan xen (tự do thấp — bắt buộc thực thi)

| Quy tắc | Điều kiện cảnh báo | Thao tác gợi ý |
|---|---|---|
| `Quest` không chạy liên tục quá 5 chương | `chapters_since_switch >= 5` | Chuyển sang `Fire` hoặc `Constellation` |
| `Fire` không vắng mặt quá 10 chương | `current - last_fire > 10` | Sắp xếp cảnh tình cảm (tương tác ngọt / ghen tuông nhỏ) |
| `Constellation` không vắng mặt quá 15 chương | `current - last_constellation > 15` | Mở ra thiết lập mới / thế lực mới / phục bút |

## Cấu trúc `strand_tracker` trong `state.json`

```json
{
  "strand_tracker": {
    "last_quest_chapter": 45,
    "last_fire_chapter": 43,
    "last_constellation_chapter": 40,
    "current_dominant": "quest",
    "chapters_since_switch": 3,
    "history": [{"chapter": 46, "dominant": "quest"}, ...]
  }
}
```

Ghi chú tương thích:
- `history[].dominant` là trường chuẩn hiện tại (do `update_state.py` ghi).
- Nếu dự án còn dữ liệu cũ dùng `history[].strand`, khi đọc cần ánh xạ tương thích sang `dominant`.

## Mẫu đan lưới 30 chương đầu

```
Chương 1–5:   Quest ×5 (khởi đầu đẩy nhanh tuyến chính)
Chương 6:     Fire (lần đầu gặp nữ chính)
Chương 7–10:  Quest ×4 (đại hội tông môn)
Chương 11:    Fire (anh hùng cứu mỹ nhân)
Chương 12–14: Quest ×3 (bí cảnh đoạt bảo)
Chương 15:    Constellation (hé lộ sự tồn tại của "Thánh Địa")
Chương 16–19: Quest ×4 (đánh bại cường địch)
Chương 20:    Fire (xác nhận quan hệ)
Chương 21–24: Quest ×4 (đột phá cảnh giới)
Chương 25:    Constellation (phát hiện manh mối thân thế nhân vật chính)
Chương 26–30: Quest ×5 (cao trào cuối quyển)
```

</instructions>

<examples>

<example>
<input>Hiện ở chương 46, last_quest=45, last_fire=43, last_constellation=40, current_dominant="quest", chapters_since_switch=3</input>
<output>
**Đánh giá cảnh báo**:
- `Quest` liên tiếp 3 chương `< 5` chương → chưa có cảnh báo
- Cách `Fire` 3 chương `< 10` chương → chưa có cảnh báo
- Cách `Constellation` 6 chương `< 15` chương → chưa có cảnh báo

**Gợi ý chương này**: Có thể tiếp tục `Quest`, nhưng nên cài một nhịp `Fire` trong 1–2 chương tới để điều tiết nhịp truyện.
</output>
</example>

<example>
<input>Hiện ở chương 55, last_fire=42, đã 13 chương liên tiếp không có tuyến tình cảm</input>
<output>
⚠️ **Cảnh báo**: Đã quá 10 chương chưa có tuyến tình cảm!

**Gợi ý**: Chương này sắp xếp tuyến `Fire`:
- Phương án A: Nữ chính xuất hiện, tương tác ngọt ngào nhẹ
- Phương án B: Cảnh anh hùng cứu mỹ nhân
- Phương án C: Tình huống ghen tuông / hiểu lầm nhỏ
</output>
</example>

<example type="edge_case">
<input>10 chương đầu cần dựng nhanh tuyến chính, tuyến tình cảm ít đi một chút có được không?</input>
<output>
✅ Được. Trong 10 chương đầu có thể chỉnh tỷ trọng thành:
- `Quest`: 70–80%
- `Fire`: 10–15%
- `Constellation`: 5–10%

Nhưng trong khoảng chương 6–8 bắt buộc phải có ít nhất 1 nhịp `Fire` (lần đầu gặp gỡ / tạo ấn tượng ban đầu).
</output>
</example>

</examples>

<errors>
❌ Chạy thuần `Quest` liên tục 10 chương → ✅ Chuyển tuyến sau tối đa 5 chương
❌ Tuyến tình cảm vắng bóng quá 10 chương → ✅ Bố trí ít nhất 1 nhịp mỗi 5–10 chương
❌ Tuyến thế giới quan vắng bóng quá 15 chương → ✅ Hé lộ thiết lập mới mỗi 10–15 chương
❌ Đổi `Strand` xong quên cập nhật `strand_tracker` → ✅ Tự động cập nhật sau khi kết thúc mỗi chương
</errors>
