# Bảng enum thể loại chuẩn (Genre Canonical List)

> Trạng thái: `draft` (2026-04-16)
> Nguồn dữ liệu: Phân loại bảng xếp hạng thực tế của Cà Chua Tiểu Thuyết (Tomato Novel, thu thập 2026-04)

## Mục tiêu thiết kế

Xây dựng hệ thống thể loại 2 tầng để cột `Thể loại áp dụng` của toàn bộ 9 bảng CSV, cột `Thể loại/Dòng truyện` của bảng định tuyến và cột `Thể loại` của bảng quy tắc phán quyết dùng chung một bộ giá trị enum thống nhất.

## Thể loại và môtíp: Phân biệt cốt lõi

**Thể loại** trả lời câu hỏi *"câu chuyện diễn ra trong thế giới nào"* — đô thị, huyền huyễn, tiên hiệp, ngôn tình cổ đại...

**Môtíp** trả lời câu hỏi *"dùng khuôn mẫu nào để kể chuyện"* — từ hôn, hệ thống, vô hạn, trọng sinh, ở rể, nhiệm vụ xuyên nhanh...

Cùng một môtíp có thể đi qua nhiều thể loại: dòng hệ thống có thể nằm trong huyền huyễn, cũng có thể nằm trong đô thị. Vì vậy mọi nhãn dạng `"Dòng X"` (`Dòng từ hôn`, `Dòng hệ thống`, `Dòng vô hạn`, `Dòng ở rể`, `Dòng trọng sinh`, `Dòng phó bản`...) **không phải thể loại**, mà thuộc về `Môtíp-tình-tiết.csv`.

Khi người dùng nhập *"Tôi muốn viết truyện dòng từ hôn"*, bộ định tuyến cần làm hai việc:
1. **Xác định thể loại**: Môtíp từ hôn thường gặp nhất ở huyền huyễn truyền thống → `canonical_genre = Huyền huyễn`.
2. **Khớp môtíp**: Truy vấn các mục liên quan đến `"từ hôn"` trong `Môtíp-tình-tiết.csv`.

Cột `Tên gọi khác` trong bảng định tuyến `Suy-luận-thể-loại-và-tông-truyện.csv` có thể chứa tên môtíp làm cửa ngõ nhận diện, nhưng cột `Thể loại/Dòng truyện` chỉ điền `platform_tag` (tên phân loại gốc của nền tảng), không điền tên môtíp.

---

## Cấu trúc 2 tầng

```
Layer 1: canonical_genre  (15 thể loại chuẩn do hệ thống định nghĩa)
    ├── Dùng cho cột `Thể loại áp dụng` của tất cả các bảng CSV
    ├── Dùng cho cột `Thể loại` của `Quy-tắc-phán-quyết.csv` (mỗi thể loại chuẩn có ít nhất 1 dòng phán quyết)
    └── Dùng cho tham số `--genre` của `reference_search.py`

Layer 2: platform_tag  (37 nhãn phân loại gốc của nền tảng Tomato)
    ├── Dùng cho cột `Thể loại/Dòng truyện` của `Suy-luận-thể-loại-và-tông-truyện.csv` (mức hạt chi tiết làm đầu vào định tuyến)
    ├── Dùng cho cột `Tên gọi khác` của `Suy-luận-thể-loại-và-tông-truyện.csv` (nhận diện đầu vào, có thể kèm tên môtíp để tăng tỷ lệ trúng)
    └── Mỗi `platform_tag` ánh xạ tới đúng một `canonical_genre` duy nhất

Các khái niệm không thuộc hệ thống thể loại (nằm ở bảng khác):
    - Môtíp / khuôn mẫu (`Từ hôn`, `Hệ thống`, `Vô hạn`, `Trọng sinh`...) → `Môtíp-tình-tiết.csv`
    - Nhãn tông truyện (`Truyện sảng`, `Cốt truyện sâu`, `Hướng hiện thực`...) → cột `Ưu tiên văn phong` của `Quy-tắc-phán-quyết.csv`
    - Nhãn cảnh (`Chiến đấu`, `Suy luận`, `Đời thường`...) → `Cách-viết-cảnh.csv`
    - Nhãn hình thức (`Truyện ngắn`, `Truyện tương tác`...) → không đưa vào bộ thể loại
```

**Quy tắc**:
- Cột `Thể loại áp dụng` chỉ được điền giá trị trong enum `canonical_genre` hoặc `Tất cả`.
- Cột `Thể loại/Dòng truyện` của `Suy-luận-thể-loại-và-tông-truyện.csv` điền `platform_tag` (cấp tiểu mục nền tảng).
- Cột `Thể loại` của `Quy-tắc-phán-quyết.csv` điền `canonical_genre` (cấp đại loại).
- Khi người dùng nhập văn bản bất kỳ ở bước `init` → `_route()` khớp `platform_tag` trước → rồi ánh xạ sang `canonical_genre`.
- Một `canonical_genre` có thể tương ứng với nhiều `platform_tag`, nhưng một `platform_tag` chỉ thuộc về một `canonical_genre`.
- Tên môtíp có thể xuất hiện ở cột `Tên gọi khác` để nhận diện đầu vào, nhưng không dùng làm giá trị enum thể loại.

---

## Layer 1: Bảng enum `canonical_genre`

### Nam tần

| # | `canonical_genre` | Giải thích | Các `platform_tag` trực thuộc |
|---|---|---|---|
| 1 | `Đô thị` | **Đô thị** — bối cảnh thành thị hiện đại, gồm đời thường/tu chân/cao võ/ở rể/điền văn/não động | `Đô thị đời thường`, `Đô thị tu chân`, `Đô thị cao võ`, `Chiến thần ở rể`, `Đô thị điền văn`, `Đô thị não động` |
| 2 | `Huyền huyễn` | **Huyền huyễn** — thế giới quan huyền huyễn phương Đông, thăng cấp/chiến đấu/tranh bá đại lục | `Huyền huyễn truyền thống`, `Huyền huyễn não động` |
| 3 | `Tiên hiệp` | **Tiên hiệp** — hệ thống tu tiên Đạo gia, tông môn/thiên kiếp/phi thăng | `Tiên hiệp phương Đông` |
| 4 | `Kỳ huyễn` | **Kỳ huyễn** — hệ thống kỳ ảo phương Tây, ma pháp/chủng tộc/sử thi | `Kỳ huyễn phương Tây` |
| 5 | `Khoa huyễn` | **Khoa huyễn** — khoa học viễn tưởng / mạt thế / cyberpunk | `Khoa huyễn mạt thế` |
| 6 | `Lịch sử` | **Lịch sử** — lịch sử cổ đại / triều đại giá không / quân sự / điệp chiến | `Lịch sử cổ đại`, `Lịch sử não động`, `Kháng chiến điệp chiến` |
| 7 | `Huyền nghi` | **Huyền nghi** — trinh thám / suy luận / linh dị / kinh dị | `Huyền nghi não động`, `Huyền nghi linh dị` |
| 8 | `Trò chơi` | **Trò chơi** — game / thể thao điện tử (eSports) / thi đấu thể thao | `Game thể thao` |

### Nữ tần

| # | `canonical_genre` | Giải thích | Các `platform_tag` trực thuộc |
|---|---|---|---|
| 9 | `Ngôn tình cổ đại` | **Ngôn tình cổ đại (cổ ngôn)** — cung đình / trạch đấu / giang hồ | `Cổ phong thế tình`, `Cung đấu trạch đấu`, `Cổ ngôn não động` |
| 10 | `Ngôn tình hiện đại` | **Ngôn tình hiện đại (hiện ngôn)** — ngọt sủng / hào môn / công sở / giới giải trí | `Hiện ngôn não động`, `Ngọt sủng thanh xuân`, `Tinh quang rực rỡ`, `Chốn công sở hôn luyến`, `Hào môn tổng tài` |
| 11 | `Ngôn tình kỳ ảo` | **Huyễn ngôn** — huyền huyễn / tiên hiệp + ngôn tình | `Ngôn tình huyền huyễn` |
| 12 | `Niên đại` | **Niên đại** — dân quốc / niên đại / ngôn tình lịch sử cận hiện đại | `Niên đại`, `Ngôn tình dân quốc` |
| 13 | `Điền văn` | **Điền văn** — làm ruộng / kinh doanh / kiến thiết / nhịp sống chậm | `Điền văn` |
| 14 | `Xuyên nhanh` | **Xuyên nhanh** — xuyên qua nhiều thế giới / làm nhiệm vụ | `Xuyên nhanh` |

### Xuyên kênh

| # | `canonical_genre` | Giải thích | Các `platform_tag` trực thuộc |
|---|---|---|---|
| — | `Khoa huyễn` | **Khoa huyễn** — dùng chung cho cả nam tần và nữ tần | `Khoa huyễn mạt thế` (nữ tần trùng tên) |
| — | `Huyền nghi` | **Huyền nghi** — dùng chung cho cả nam tần và nữ tần | `Huyền nghi não động` (nữ tần trùng tên), `Huyền nghi nữ tần` |
| — | `Trò chơi` | **Trò chơi** — dùng chung cho cả nam tần và nữ tần | `Game thể thao` (nữ tần trùng tên) |
| 15 | `Đồng nhân` | **Đồng nhân** — sáng tác phái sinh (độ ưu tiên thấp) | `Phái sinh anime`, `Đồng nhân nam tần`, `Đồng nhân nữ tần` |

### Giá trị bảo lưu

| Giá trị | Ý nghĩa |
|---|---|
| `Tất cả` | **Tất cả** — mục này áp dụng cho mọi thể loại, không lọc theo thể loại |

---

## Layer 2: Ánh xạ đầy đủ `platform_tag` → `canonical_genre`

### Nam tần (19 `platform_tag`)

| `platform_tag` | `canonical_genre` | Kênh | Đặc trưng tông truyện (dùng để phân biệt trong bảng định tuyến) |
|---|---|---|---|
| `Đô thị đời thường` | `Đô thị` | Nam | Đời thường nhẹ nhàng, ít xung đột, ấm áp/hài hước |
| `Đô thị tu chân` | `Đô thị` | Nam | Bối cảnh hiện đại + hệ thống tu luyện, tu sĩ ẩn mình |
| `Đô thị cao võ` | `Đô thị` | Nam | Bối cảnh hiện đại + võ đạo/dị năng, mật độ chiến đấu cao |
| `Chiến thần ở rể` | `Đô thị` | Nam | Chênh lệch thân phận, trước bị đè sau bùng nổ, tuyến chính tát mặt |
| `Đô thị điền văn` | `Đô thị` | Nam | Bối cảnh đô thị + kinh doanh/tích lũy/trưởng thành chậm |
| `Đô thị não động` | `Đô thị` | Nam | Bối cảnh đô thị + high-concept/thiết lập kỳ lạ |
| `Huyền huyễn truyền thống` | `Huyền huyễn` | Nam | Đại lục kinh điển/thăng cấp/tông môn/tranh bá |
| `Huyền huyễn não động` | `Huyền huyễn` | Nam | Bối cảnh huyền huyễn + thiết lập phi truyền thống/phá sáo lộ |
| `Tiên hiệp phương Đông` | `Tiên hiệp` | Nam | Tu tiên Đạo gia, tông môn/thiên kiếp/phi thăng/nhân quả |
| `Kỳ huyễn phương Tây` | `Kỳ huyễn` | Nam | Ma pháp/chủng tộc/kỵ sĩ/tự sự sử thi |
| `Khoa huyễn mạt thế` | `Khoa huyễn` | Nam | Công nghệ/mạt thế/sinh tồn/tinh tế |
| `Lịch sử cổ đại` | `Lịch sử` | Nam | Lịch sử chính thống/triều đại giá không/tranh quyền/điền văn |
| `Lịch sử não động` | `Lịch sử` | Nam | Bối cảnh lịch sử + xuyên không/hệ thống/high-concept |
| `Kháng chiến điệp chiến` | `Lịch sử` | Nam | Chiến tranh cận đại/tình báo/hành động quân sự |
| `Huyền nghi não động` | `Huyền nghi` | Nam | Huyền nghi + thiết lập não động/dòng quy tắc |
| `Huyền nghi linh dị` | `Huyền nghi` | Nam | Linh dị/quỷ quái/kinh dị dân gian |
| `Game thể thao` | `Trò chơi` | Nam | eSports/thế giới game/thi đấu thể thao |
| `Phái sinh anime` | `Đồng nhân` | Nam | Phái sinh từ IP anime/manga |
| `Đồng nhân nam tần` | `Đồng nhân` | Nam | Phái sinh từ IP khác phía nam tần |

### Nữ tần (18 `platform_tag`)

| `platform_tag` | `canonical_genre` | Kênh | Đặc trưng tông truyện |
|---|---|---|---|
| `Cổ phong thế tình` | `Ngôn tình cổ đại` | Nữ | Đời sống cổ đại/gia tộc/nhân tình thế thái |
| `Cung đấu trạch đấu` | `Ngôn tình cổ đại` | Nữ | Quyền mưu hậu cung/nội trạch, đấu trí giữa các nhân vật nữ |
| `Cổ ngôn não động` | `Ngôn tình cổ đại` | Nữ | Bối cảnh cổ đại + xuyên không/trọng sinh/high-concept |
| `Hiện ngôn não động` | `Ngôn tình hiện đại` | Nữ | Ngôn tình hiện đại + thiết lập não động |
| `Ngọt sủng thanh xuân` | `Ngôn tình hiện đại` | Nữ | Học đường/thanh xuân/thuần ngọt/ít ngược |
| `Tinh quang rực rỡ` | `Ngôn tình hiện đại` | Nữ | Giới giải trí/minh tinh/thần tượng |
| `Chốn công sở hôn luyến` | `Ngôn tình hiện đại` | Nữ | Công sở + hôn nhân/hợp đồng tình cảm/đô thị |
| `Hào môn tổng tài` | `Ngôn tình hiện đại` | Nữ | Hào môn/tài phiệt/chênh lệch giai tầng |
| `Ngôn tình huyền huyễn` | `Ngôn tình kỳ ảo` | Nữ | Thế giới huyền huyễn/tiên hiệp + tuyến tình cảm chính |
| `Niên đại` | `Niên đại` | Nữ | Đời sống thường nhật Trung Quốc thập niên 50–90 |
| `Ngôn tình dân quốc` | `Niên đại` | Nữ | Bối cảnh dân quốc + ngôn tình |
| `Điền văn` | `Điền văn` | Nữ | Nông thôn/kinh doanh/kiến thiết/tích lũy nhịp chậm |
| `Xuyên nhanh` | `Xuyên nhanh` | Nữ | Xuyên qua nhiều thế giới/làm nhiệm vụ/công lược |
| `Khoa huyễn mạt thế` | `Khoa huyễn` | Nữ | Khoa huyễn/mạt thế + sinh tồn/ngôn tình |
| `Huyền nghi não động` | `Huyền nghi` | Nữ | Huyền nghi + thiết lập não động |
| `Huyền nghi nữ tần` | `Huyền nghi` | Nữ | Huyền nghi/suy luận theo góc nhìn nữ giới |
| `Game thể thao` | `Trò chơi` | Nữ | eSports/game/thể thao + ngôn tình |
| `Đồng nhân nữ tần` | `Đồng nhân` | Nữ | Phái sinh IP phía nữ tần |

---

## Biệt danh đầu vào thường gặp → Ánh xạ thể loại

> Bảng này dùng để mở rộng cột `Tên gọi khác` trong `Suy-luận-thể-loại-và-tông-truyện.csv`, tăng độ chính xác khi định tuyến.
> Tên môtíp (`Từ hôn`, `Hệ thống`, `Vô hạn`...) có thể làm biệt danh nhận diện ý định tác giả, nhưng đích ánh xạ cuối cùng luôn là `platform_tag`, không phải bản thân môtíp.

### Biệt danh thuần thể loại

| Đầu vào tác giả có thể nhập | Ánh xạ tới `platform_tag` | `canonical_genre` |
|---|---|---|
| `Tu tiên` / `Tu chân` / `Tu đạo` | `Tiên hiệp phương Đông` / `Đô thị tu chân` | `Tiên hiệp` / `Đô thị` |
| `Mạt thế` / `Tang thi` / `Phế thổ` | `Khoa huyễn mạt thế` | `Khoa huyễn` |
| `Ngọt sủng` / `Thuần ngọt` / `Siêu ngọt` | `Ngọt sủng thanh xuân` | `Ngôn tình hiện đại` |
| `Cung đấu` / `Trạch đấu` / `Tranh đấu hậu cung` | `Cung đấu trạch đấu` | `Ngôn tình cổ đại` |
| `Truyện tổng tài` / `Bá tổng` | `Hào môn tổng tài` | `Ngôn tình hiện đại` |
| `Giới giải trí` / `Minh tinh` | `Tinh quang rực rỡ` | `Ngôn tình hiện đại` |
| `Kiến thiết cơ sở` / `Kinh doanh` / `Làm ruộng` | `Điền văn` | `Điền văn` |
| `Dân quốc` | `Ngôn tình dân quốc` | `Niên đại` |
| `eSports` / `Võng du` | `Game thể thao` | `Trò chơi` |
| `Fanfic` / `Sáng tác lại` | `Phái sinh anime` / `Đồng nhân nữ tần` | `Đồng nhân` |
| `Cthulhu` / `Quỷ bí` | `Huyền nghi linh dị` | `Huyền nghi` |
| `Điệp chiến` / `Kháng chiến` | `Kháng chiến điệp chiến` | `Lịch sử` |
| `Cyberpunk` / `Tinh tế` | `Khoa huyễn mạt thế` | `Khoa huyễn` |
| `Dị năng` | `Đô thị cao võ` | `Đô thị` |

### Biệt danh kèm môtíp (dùng cho định tuyến; bản thân môtíp nằm ở `Môtíp-tình-tiết.csv`)

| Đầu vào tác giả có thể nhập | Ánh xạ tới `platform_tag` | `canonical_genre` | Kích hoạt thêm truy vấn `Môtíp-tình-tiết.csv` |
|---|---|---|---|
| `Dòng từ hôn` / `Đừng khinh thiếu niên nghèo` / `Hẹn ước ba năm` | `Huyền huyễn truyền thống` | `Huyền huyễn` | Từ hôn, phế vật nghịch tập |
| `Dòng ở rể` / `Rể quý` | `Chiến thần ở rể` | `Đô thị` | Ở rể, đảo chiều thân phận |
| `Dòng hệ thống` / `Dòng bảng thuộc tính` / `Truyện hệ thống` | `Huyền huyễn truyền thống` / `Đô thị tu chân` | `Huyền huyễn` / `Đô thị` | Kích hoạt hệ thống, nâng cấp hệ thống |
| `Dòng vô hạn` / `Dòng phó bản` | `Huyền nghi não động` | `Huyền nghi` | Phó bản, thử thách quy tắc |
| `Quy tắc quái đàm` / `Vườn thú quy tắc` | `Huyền nghi não động` | `Huyền nghi` | Giải mã quy tắc, trừng phạt vi phạm |
| `Trọng sinh` / `Trọng sinh báo thù` | `Đô thị não động` / `Cổ ngôn não động` | `Đô thị` / `Ngôn tình cổ đại` | Trọng sinh, nghiền ép bằng chênh lệch thông tin |
| `Xuyên không` / `Xuyên sách` | `Lịch sử não động` / `Cổ ngôn não động` | `Lịch sử` / `Ngôn tình cổ đại` | Thích nghi xuyên không, nghiền ép bằng tri thức |

**Lưu ý**: Một số biệt danh (như `Dòng hệ thống`, `Trọng sinh`, `Xuyên không`) có thể trỏ sang nhiều `platform_tag` — bảng định tuyến cần kết hợp `Từ khóa` + `Ý định và từ đồng nghĩa` + `Thể loại áp dụng` để phán đoán, không dựa đơn thuần vào một cột biệt danh.

---

## Quy tắc căn chỉnh với hệ thống CSV hiện tại

### 1. Cột `Thể loại áp dụng` (cả 9 bảng)

- Chỉ cho phép điền giá trị trong enum `canonical_genre` (15 giá trị nêu trên) hoặc `Tất cả`.
- Nhiều giá trị ngăn cách bằng `|`: `Đô thị|Huyền huyễn|Tiên hiệp`.
- **Kế hoạch chuyển đổi**: Các giá trị ngoài enum trong dữ liệu cũ phải được ánh xạ từng dòng về chuẩn `canonical_genre`, xem bảng [Ánh xạ chuyển đổi các giá trị ngoài enum](#ánh-xạ-chuyển-đổi-các-giá-trị-ngoài-enum) bên dưới.

### 2. Cột `Thể loại` của `Quy-tắc-phán-quyết.csv`

- Chỉ điền `canonical_genre`.
- Mỗi `canonical_genre` có ít nhất một dòng quy tắc phán quyết.
- Độ hạt: cấp đại loại (không tách dòng theo `platform_tag`).

### 3. Cột `Thể loại/Dòng truyện` của `Suy-luận-thể-loại-và-tông-truyện.csv`

- Điền `platform_tag` (cấp tiểu mục dòng truyện).
- Mỗi `platform_tag` một dòng quy tắc định tuyến.
- Cột `Tên gọi khác` điền toàn bộ biệt danh của `platform_tag` đó.
- Cột `canonical_genre` khai báo tường minh thể loại chuẩn mà dòng đó trực thuộc.

### 4. Tham số `reference_search.py --genre`

- Chấp nhận `canonical_genre` hoặc `platform_tag`.
- Nếu đầu vào là `platform_tag`, hệ thống ánh xạ sang `canonical_genre` trước khi lọc.
- `_genre_matches()` dùng `canonical_genre` để so khớp với cột `Thể loại áp dụng` trong CSV.

---

## Ánh xạ chuyển đổi các giá trị ngoài enum

> Dưới đây là danh sách các giá trị từng xuất hiện trong cột `Thể loại áp dụng` của CSV nhưng không thuộc bộ enum chuẩn `canonical_genre`, cùng hướng chuyển đổi tương ứng.

| Giá trị cũ | → `canonical_genre` | Giải thích |
|---|---|---|
| `Tiên hiệp phương Đông` | `Tiên hiệp` | Là `platform_tag`, hạ về chuẩn `canonical_genre` |
| `Kỳ huyễn phương Tây` | `Kỳ huyễn` | Tương tự |
| `Khoa huyễn mạt thế` | `Khoa huyễn` | Tương tự |
| `Đô thị đời thường` | `Đô thị` | Tương tự |
| `Đô thị tu chân` | `Đô thị` | Tương tự |
| `Đô thị cao võ` | `Đô thị` | Tương tự |
| `Lịch sử cổ đại` | `Lịch sử` | Tương tự |
| `Điệp chiến` | `Lịch sử` | Gom về đại loại lịch sử |
| `Hình sự trinh thám` | `Huyền nghi` | Gom về đại loại huyền nghi |
| `Kinh dị` | `Huyền nghi` | Gom về đại loại huyền nghi |
| `Suy luận` | `Huyền nghi` | Gom về đại loại huyền nghi |
| `Quy tắc quái đàm` | `Huyền nghi` | Gom về đại loại huyền nghi |
| `Mạt thế` | `Khoa huyễn` | Gom về đại loại khoa huyễn |
| `Cyberpunk` | `Khoa huyễn` | Gom về đại loại khoa huyễn |
| `Quân sự` | `Lịch sử` | Gom về đại loại lịch sử |
| `Võ hiệp` | `Lịch sử` | Nền tảng Tomato không còn mục võ hiệp tách riêng, gom về lịch sử |
| `Quyền mưu` | `Ngôn tình cổ đại` / `Lịch sử` | Theo kênh: quyền mưu cổ ngôn → `Ngôn tình cổ đại`, quyền mưu lịch sử → `Lịch sử` |
| `Light novel` | `Đồng nhân` | Nền tảng Tomato gom vào đồng nhân/phái sinh |
| `Võng du` | `Trò chơi` | Gom về đại loại trò chơi |
| `eSports` | `Trò chơi` | Gom về đại loại trò chơi |
| `Thi đấu đối kháng` | `Trò chơi` | Gom về đại loại trò chơi |
| `Thể thao` | `Trò chơi` | Nền tảng Tomato gộp thành `Game thể thao` |
| `Truyện hệ thống` | Xóa nhãn | Tên môtíp, không phải thể loại. Sửa `Thể loại áp dụng` sang bối cảnh thực tế (`Huyền huyễn`/`Đô thị`), môtíp đưa vào `Môtíp-tình-tiết.csv` |
| `Dòng vô hạn` | Xóa nhãn | Tên môtíp. Đổi sang `Huyền nghi`, môtíp đưa vào `Môtíp-tình-tiết.csv` |
| `Cẩu huyết` | Xóa nhãn | Nhãn tông truyện, không phải thể loại |
| `Truyện sảng` | Xóa nhãn | Nhãn tông truyện |
| `Cốt truyện sâu` | Xóa nhãn | Nhãn tông truyện |
| `Hướng hiện thực` | Xóa nhãn | Nhãn tông truyện |
| `Quần tượng` | Xóa nhãn | Nhãn cấu trúc tự sự |
| `Sử thi` | Xóa nhãn | Nhãn tông truyện |
| `Hành động` | Xóa nhãn | Nhãn loại cảnh |
| `Tâm lý` | Xóa nhãn | Nhãn loại cảnh |
| `Chiến tranh` | Xóa nhãn | Nhãn loại cảnh |
| `Thảm họa` | Xóa nhãn | Nhãn loại cảnh |
| `Trường thiên` | Xóa nhãn | Nhãn hình thức |
| `Truyện ngắn kiểu Zhihu` | Xóa nhãn | Nhãn hình thức |
| `Thương chiến` / `Thương nghiệp` | `Đô thị` / `Ngôn tình hiện đại` | Theo kênh |
| `Học đường` / `Thanh xuân` | `Ngôn tình hiện đại` | Gom vào ngôn tình hiện đại |
| `Giới giải trí` | `Ngôn tình hiện đại` | Tương ứng `Tinh quang rực rỡ` trên Tomato |
| `Công sở` | `Ngôn tình hiện đại` | Tương ứng `Chốn công sở hôn luyến` trên Tomato |
| `Mạo hiểm` / `Thám hiểm` | `Kỳ huyễn` / `Huyền huyễn` | Phân định theo thế giới quan |
| `Fanfic` | `Đồng nhân` | — |
| `Truyện tương tác` / `Phong cách truyện ngắn tiểu chương trình` / `Phong cách truyện ngắn Zhihu` | Xóa nhãn | Nhãn hình thức, không thuộc hệ thống thể loại |
| `Cao võ` | `Đô thị` | Tương ứng `Đô thị cao võ` trên Tomato |
| `Truyện cổ vật` | `Huyền nghi` / `Lịch sử` | Xác định theo trọng tâm câu chuyện |

### Cách xử lý khi ghi "Xóa nhãn"

Đánh dấu "Xóa nhãn" không có nghĩa là xóa dòng dữ liệu — mà là sửa cột `Thể loại áp dụng` của dòng đó sang giá trị `canonical_genre` thực tế, hoặc đổi thành `Tất cả`.

Ví dụ: một môtíp gắn `Thể loại áp dụng=Cẩu huyết` cần sửa thành `Thể loại áp dụng=Ngôn tình hiện đại|Ngôn tình cổ đại` (nếu chỉ dùng cho ngôn tình) hoặc `Tất cả` (nếu dùng chung cho nhiều thể loại).

---

## Bảng tra nhanh Canonical Enum

```
Đô thị          Huyền huyễn   Tiên hiệp   Kỳ huyễn          Khoa huyễn
Lịch sử         Huyền nghi    Trò chơi    Ngôn tình cổ đại  Ngôn tình hiện đại
Ngôn tình kỳ ảo  Niên đại     Điền văn    Xuyên nhanh       Đồng nhân
Tất cả (giá trị bảo lưu)
```

Tổng cộng 15 `canonical_genre` + 1 giá trị bảo lưu.
