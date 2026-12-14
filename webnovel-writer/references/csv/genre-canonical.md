# Bảng enum thể loại chuẩn (Genre Canonical List)

> Trạng thái: `draft` (2026-04-16)
> Nguồn dữ liệu: Phân loại bảng xếp hạng thực tế của Cà Chua Tiểu Thuyết (Tomato Novel, thu thập 2026-04)

## Mục tiêu thiết kế

Xây dựng hệ thống thể loại 2 tầng để cột `适用题材` của toàn bộ 9 bảng CSV, cột `题材/流派` của bảng định tuyến và cột `题材` của bảng quy tắc phán quyết dùng chung một bộ giá trị enum thống nhất.

## Thể loại (`题材`) vs Môtíp (`套路`): Phân biệt cốt lõi

**Thể loại (`题材`)** trả lời câu hỏi *"câu chuyện diễn ra trong thế giới nào"* — đô thị, huyền huyễn, tiên hiệp, ngôn tình cổ đại...

**Môtíp (`套路`)** trả lời câu hỏi *"dùng khuôn mẫu nào để kể chuyện"* — từ hôn, hệ thống, vô hạn, trọng sinh, ở rể, nhiệm vụ xuyên nhanh...

Cùng một môtíp có thể đi qua nhiều thể loại: dòng hệ thống có thể nằm trong huyền huyễn, cũng có thể nằm trong đô thị. Vì vậy mọi nhãn `"X流"` (`退婚流` [từ hôn], `系统流` [dòng hệ thống], `无限流` [dòng vô hạn], `赘婿流` [ở rể], `重生流` [trọng sinh], `副本流` [phó bản]...) **không phải thể loại**, mà thuộc về `桥段套路.csv`.

Khi người dùng nhập *"Tôi muốn viết truyện từ hôn lưu"*, bộ định tuyến cần làm hai việc:
1. **Xác định thể loại**: Môtíp từ hôn thường gặp nhất ở huyền huyễn truyền thống → `canonical_genre = 玄幻`.
2. **Khớp môtíp**: Truy vấn các mục liên quan đến `"退婚"` (từ hôn) trong `桥段套路.csv`.

Cột `题材别名` trong bảng định tuyến `题材与调性推理.csv` có thể chứa tên môtíp làm cửa ngõ nhận diện, nhưng cột `题材/流派` chỉ điền `platform_tag` (tên phân loại gốc của nền tảng), không điền tên môtíp.

---

## Cấu trúc 2 tầng

```
Layer 1: canonical_genre  (15 thể loại chuẩn do hệ thống định nghĩa)
    ├── Dùng cho cột `适用题材` của tất cả các bảng CSV
    ├── Dùng cho cột `题材` của `裁决规则.csv` (mỗi thể loại chuẩn có ít nhất 1 dòng phán quyết)
    └── Dùng cho tham số `--genre` của `reference_search.py`

Layer 2: platform_tag  (37 nhãn phân loại gốc của nền tảng Tomato)
    ├── Dùng cho cột `题材/流派` của `题材与调性推理.csv` (mức hạt chi tiết làm đầu vào định tuyến)
    ├── Dùng cho cột `题材别名` của `题材与调性推理.csv` (nhận diện đầu vào, có thể kèm tên môtíp để tăng tỷ lệ trúng)
    └── Mỗi `platform_tag` ánh xạ tới đúng một `canonical_genre` duy nhất

Các khái niệm không thuộc hệ thống thể loại (nằm ở bảng khác):
    - Môtíp / khuôn mẫu (`退婚`, `系统`, `无限`, `重生`...) → `桥段套路.csv`
    - Nhãn tông truyện (`爽文` [truyện sảng], `深度剧情` [cốt truyện sâu], `现实向` [hiện thực]...) → cột `风格优先级` của `裁决规则.csv`
    - Nhãn cảnh (`战斗` [chiến đấu], `推理` [suy luận], `日常` [đời thường]...) → `场景写法.csv`
    - Nhãn hình thức (`短篇` [đoản thiên], `互动小说` [truyện tương tác]...) → không đưa vào bộ thể loại
```

**Quy tắc**:
- Cột `适用题材` chỉ được điền giá trị trong enum `canonical_genre` hoặc `全部`.
- Cột `题材/流派` của `题材与调性推理.csv` điền `platform_tag` (cấp tiểu mục nền tảng).
- Cột `题材` của `裁决规则.csv` điền `canonical_genre` (cấp đại loại).
- Khi người dùng nhập văn bản bất kỳ ở bước `init` → `_route()` khớp `platform_tag` trước → rồi ánh xạ sang `canonical_genre`.
- Một `canonical_genre` có thể tương ứng với nhiều `platform_tag`, nhưng một `platform_tag` chỉ thuộc về một `canonical_genre`.
- Tên môtíp có thể xuất hiện ở cột `题材别名` để nhận diện đầu vào, nhưng không dùng làm giá trị enum thể loại.

---

## Layer 1: Bảng enum `canonical_genre`

### Nam tần (`男频`)

| # | `canonical_genre` | Giải thích (Việt) | Các `platform_tag` trực thuộc |
|---|---|---|---|
| 1 | `都市` | **Đô thị** — bối cảnh thành thị hiện đại, gồm đời thường/tu chân/cao võ/ở rể/điền văn/não động | `都市日常`, `都市修真`, `都市高武`, `战神赘婿`, `都市种田`, `都市脑洞` |
| 2 | `玄幻` | **Huyền huyễn** — thế giới quan huyền huyễn phương Đông, thăng cấp/chiến đấu/tranh bá đại lục | `传统玄幻`, `玄幻脑洞` |
| 3 | `仙侠` | **Tiên hiệp** — hệ thống tu tiên Đạo gia, tông môn/thiên kiếp/phi thăng | `东方仙侠` |
| 4 | `奇幻` | **Kỳ huyễn** — hệ thống kỳ ảo phương Tây, ma pháp/chủng tộc/sử thi | `西方奇幻` |
| 5 | `科幻` | **Khoa huyễn** — khoa học viễn tưởng / mạt thế / cyberpunk | `科幻末世` |
| 6 | `历史` | **Lịch sử** — lịch sử cổ đại / triều đại giá không / quân sự / điệp chiến | `历史古代`, `历史脑洞`, `抗战谍战` |
| 7 | `悬疑` | **Huyền nghi** — trinh thám / suy luận / linh dị / kinh dị | `悬疑脑洞`, `悬疑灵异` |
| 8 | `游戏` | **Trò chơi** — game / thể thao điện tử (eSports) / thi đấu thể thao | `游戏体育` |

### Nữ tần (`女频`)

| # | `canonical_genre` | Giải thích (Việt) | Các `platform_tag` trực thuộc |
|---|---|---|---|
| 9 | `古言` | **Ngôn tình cổ đại (cổ ngôn)** — cung đình / trạch đấu / giang hồ | `古风世情`, `宫斗宅斗`, `古言脑洞` |
| 10 | `现言` | **Ngôn tình hiện đại (hiện ngôn)** — ngọt sủng / hào môn / công sở / giới giải trí | `现言脑洞`, `青春甜宠`, `星光璀璨`, `职场婚恋`, `豪门总裁` |
| 11 | `幻言` | **Huyễn ngôn** — huyền huyễn / tiên hiệp + ngôn tình | `玄幻言情` |
| 12 | `年代` | **Niên đại** — dân quốc / niên đại / ngôn tình lịch sử cận hiện đại | `年代`, `民国言情` |
| 13 | `种田` | **Điền văn** — làm ruộng / kinh doanh / kiến thiết / nhịp sống chậm | `种田` |
| 14 | `快穿` | **Xuyên nhanh** — xuyên qua nhiều thế giới / làm nhiệm vụ | `快穿` |

### Xuyên kênh (`跨频`)

| # | `canonical_genre` | Giải thích (Việt) | Các `platform_tag` trực thuộc |
|---|---|---|---|
| — | `科幻` | **Khoa huyễn** — dùng chung cho cả nam tần và nữ tần | `科幻末世` (nữ tần trùng tên) |
| — | `悬疑` | **Huyền nghi** — dùng chung cho cả nam tần và nữ tần | `悬疑脑洞` (nữ tần trùng tên), `女频悬疑` |
| — | `游戏` | **Trò chơi** — dùng chung cho cả nam tần và nữ tần | `游戏体育` (nữ tần trùng tên) |
| 15 | `衍生` | **Đồng nhân** — sáng tác phái sinh (độ ưu tiên thấp) | `动漫衍生`, `男频衍生`, `女频衍生` |

### Giá trị bảo lưu

| Giá trị | Ý nghĩa |
|---|---|
| `全部` | **Tất cả** — mục này áp dụng cho mọi thể loại, không lọc theo thể loại |

---

## Layer 2: Ánh xạ đầy đủ `platform_tag` → `canonical_genre`

### Nam tần (19 `platform_tag`)

| `platform_tag` | `canonical_genre` | Kênh | Đặc trưng tông truyện (dùng để phân biệt trong bảng định tuyến) |
|---|---|---|---|
| `都市日常` | `都市` | Nam | Đời thường nhẹ nhàng, ít xung đột, ấm áp/hài hước |
| `都市修真` | `都市` | Nam | Bối cảnh hiện đại + hệ thống tu luyện, tu sĩ ẩn mình |
| `都市高武` | `都市` | Nam | Bối cảnh hiện đại + võ đạo/dị năng, mật độ chiến đấu cao |
| `战神赘婿` | `都市` | Nam | Chênh lệch thân phận, trước bị đè sau bùng nổ, tuyến chính tát mặt |
| `都市种田` | `都市` | Nam | Bối cảnh đô thị + kinh doanh/tích lũy/trưởng thành chậm |
| `都市脑洞` | `都市` | Nam | Bối cảnh đô thị + high-concept/thiết lập kỳ lạ |
| `传统玄幻` | `玄幻` | Nam | Đại lục kinh điển/thăng cấp/tông môn/tranh bá |
| `玄幻脑洞` | `玄幻` | Nam | Bối cảnh huyền huyễn + thiết lập phi truyền thống/phá sáo lộ |
| `东方仙侠` | `仙侠` | Nam | Tu tiên Đạo gia, tông môn/thiên kiếp/phi thăng/nhân quả |
| `西方奇幻` | `奇幻` | Nam | Ma pháp/chủng tộc/kỵ sĩ/tự sự sử thi |
| `科幻末世` | `科幻` | Nam | Công nghệ/mạt thế/sinh tồn/tinh tế |
| `历史古代` | `历史` | Nam | Lịch sử chính thống/triều đại giá không/tranh quyền/điền văn |
| `历史脑洞` | `历史` | Nam | Bối cảnh lịch sử + xuyên không/hệ thống/high-concept |
| `抗战谍战` | `历史` | Nam | Chiến tranh cận đại/tình báo/hành động quân sự |
| `悬疑脑洞` | `悬疑` | Nam | Huyền nghi + thiết lập não động/dòng quy tắc |
| `悬疑灵异` | `悬疑` | Nam | Linh dị/quỷ quái/kinh dị dân gian |
| `游戏体育` | `游戏` | Nam | eSports/thế giới game/thi đấu thể thao |
| `动漫衍生` | `衍生` | Nam | Phái sinh từ IP anime/manga |
| `男频衍生` | `衍生` | Nam | Phái sinh từ IP khác phía nam tần |

### Nữ tần (18 `platform_tag`)

| `platform_tag` | `canonical_genre` | Kênh | Đặc trưng tông truyện |
|---|---|---|---|
| `古风世情` | `古言` | Nữ | Đời sống cổ đại/gia tộc/nhân tình thế thái |
| `宫斗宅斗` | `古言` | Nữ | Quyền mưu hậu cung/nội trạch, đấu trí giữa các nhân vật nữ |
| `古言脑洞` | `古言` | Nữ | Bối cảnh cổ đại + xuyên không/trọng sinh/high-concept |
| `现言脑洞` | `现言` | Nữ | Ngôn tình hiện đại + thiết lập não động |
| `青春甜宠` | `现言` | Nữ | Học đường/thanh xuân/thuần ngọt/ít ngược |
| `星光璀璨` | `现言` | Nữ | Giới giải trí/minh tinh/thần tượng |
| `职场婚恋` | `现言` | Nữ | Công sở + hôn nhân/hợp đồng tình cảm/đô thị |
| `豪门总裁` | `现言` | Nữ | Hào môn/tài phiệt/chênh lệch giai tầng |
| `玄幻言情` | `幻言` | Nữ | Thế giới huyền huyễn/tiên hiệp + tuyến tình cảm chính |
| `年代` | `年代` | Nữ | Đời sống thường nhật Trung Quốc thập niên 50–90 |
| `民国言情` | `年代` | Nữ | Bối cảnh dân quốc + ngôn tình |
| `种田` | `种田` | Nữ | Nông thôn/kinh doanh/kiến thiết/tích lũy nhịp chậm |
| `快穿` | `快穿` | Nữ | Xuyên qua nhiều thế giới/làm nhiệm vụ/công lược |
| `科幻末世` | `科幻` | Nữ | Khoa huyễn/mạt thế + sinh tồn/ngôn tình |
| `悬疑脑洞` | `悬疑` | Nữ | Huyền nghi + thiết lập não động |
| `女频悬疑` | `悬疑` | Nữ | Huyền nghi/suy luận theo góc nhìn nữ giới |
| `游戏体育` | `游戏` | Nữ | eSports/game/thể thao + ngôn tình |
| `女频衍生` | `衍生` | Nữ | Phái sinh IP phía nữ tần |

---

## Biệt danh đầu vào thường gặp → Ánh xạ thể loại

> Bảng này dùng để mở rộng cột `题材别名` trong `题材与调性推理.csv`, tăng độ chính xác khi định tuyến.
> Tên môtíp (`退婚`, `系统`, `无限`...) có thể làm biệt danh nhận diện ý định tác giả, nhưng đích ánh xạ cuối cùng luôn là `platform_tag`, không phải bản thân môtíp.

### Biệt danh thuần thể loại

| Đầu vào tác giả có thể nhập | Ánh xạ tới `platform_tag` | `canonical_genre` |
|---|---|---|
| `修仙` / `修真` / `修道` (tu tiên / tu chân / tu đạo) | `东方仙侠` / `都市修真` | `仙侠` / `都市` |
| `末世` / `丧尸` / `废土` (mạt thế / tang thi / phế thổ) | `科幻末世` | `科幻` |
| `甜宠` / `纯甜` / `齁甜` (ngọt sủng / thuần ngọt) | `青春甜宠` | `现言` |
| `宫斗` / `宅斗` / `后宫争斗` (cung đấu / trạch đấu) | `宫斗宅斗` | `古言` |
| `总裁文` / `霸总` (truyện tổng tài / bá tổng) | `豪门总裁` | `现言` |
| `娱乐圈` / `明星` (giới giải trí / minh tinh) | `星光璀璨` | `现言` |
| `基建` / `经营` / `种地` (kiến thiết / kinh doanh / làm ruộng) | `种田` | `种田` |
| `民国` (dân quốc) | `民国言情` | `年代` |
| `电竞` / `网游` (eSports / võng du) | `游戏体育` | `游戏` |
| `同人` / `二创` (đồng nhân / sáng tác phái sinh) | `动漫衍生` / `女频衍生` | `衍生` |
| `克苏鲁` / `诡秘` (Cthulhu / quỷ bí) | `悬疑灵异` | `悬疑` |
| `谍战` / `抗日` (điệp chiến / kháng chiến) | `抗战谍战` | `历史` |
| `赛博朋克` / `星际` (cyberpunk / tinh tế) | `科幻末世` | `科幻` |
| `异能` (dị năng) | `都市高武` | `都市` |

### Biệt danh kèm môtíp (dùng cho định tuyến; bản thân môtíp nằm ở `桥段套路.csv`)

| Đầu vào tác giả có thể nhập | Ánh xạ tới `platform_tag` | `canonical_genre` | Kích hoạt thêm truy vấn `桥段套路.csv` |
|---|---|---|---|
| `退婚流` / `莫欺少年穷` / `三年之约` (từ hôn / hẹn 3 năm) | `传统玄幻` | `玄幻` | Từ hôn, phế vật nghịch tập |
| `赘婿流` / `上门女婿` (ở rể) | `战神赘婿` | `都市` | Ở rể, đảo chiều thân phận |
| `系统流` / `面板流` / `系统文` (dòng hệ thống) | `传统玄幻` / `都市修真` | `玄幻` / `都市` | Kích hoạt hệ thống, nâng cấp hệ thống |
| `无限流` / `副本流` (dòng vô hạn / phó bản) | `悬疑脑洞` | `悬疑` | Phó bản, thử thách quy tắc |
| `规则怪谈` / `规则动物园` (quy tắc quái đàm) | `悬疑脑洞` | `悬疑` | Giải mã quy tắc, trừng phạt vi phạm |
| `重生` / `重生复仇` (trọng sinh / báo thù) | `都市脑洞` / `古言脑洞` | `都市` / `古言` | Trọng sinh, nghiền ép bằng chênh lệch thông tin |
| `穿越` / `穿书` (xuyên không / xuyên sách) | `历史脑洞` / `古言脑洞` | `历史` / `古言` | Thích nghi xuyên không, nghiền ép bằng tri thức |

**Lưu ý**: Một số biệt danh (như `系统流`, `重生`, `穿越`) có thể trỏ sang nhiều `platform_tag` — bảng định tuyến cần kết hợp `关键词` + `意图与同义词` + `适用题材` để phán đoán, không dựa đơn thuần vào một cột biệt danh.

---

## Quy tắc căn chỉnh với hệ thống CSV hiện tại

### 1. Cột `适用题材` (cả 9 bảng)

- Chỉ cho phép điền giá trị trong enum `canonical_genre` (15 giá trị nêu trên) hoặc `全部`.
- Nhiều giá trị ngăn cách bằng `|`: `都市|玄幻|仙侠`.
- **Kế hoạch chuyển đổi**: Các giá trị ngoài enum trong dữ liệu cũ phải được ánh xạ từng dòng về chuẩn `canonical_genre`, xem bảng [Ánh xạ chuyển đổi các giá trị ngoài enum](#ánh-xạ-chuyển-đổi-các-giá-trị-ngoài-enum) bên dưới.

### 2. Cột `题材` của `裁决规则.csv`

- Chỉ điền `canonical_genre`.
- Mỗi `canonical_genre` có ít nhất một dòng quy tắc phán quyết.
- Độ hạt: cấp đại loại (không tách dòng theo `platform_tag`).

### 3. Cột `题材/流派` của `题材与调性推理.csv`

- Điền `platform_tag` (cấp tiểu mục dòng truyện).
- Mỗi `platform_tag` một dòng quy tắc định tuyến.
- Cột `题材别名` điền toàn bộ biệt danh của `platform_tag` đó.
- Cột `canonical_genre` khai báo tường minh thể loại chuẩn mà dòng đó trực thuộc.

### 4. Tham số `reference_search.py --genre`

- Chấp nhận `canonical_genre` hoặc `platform_tag`.
- Nếu đầu vào là `platform_tag`, hệ thống ánh xạ sang `canonical_genre` trước khi lọc.
- `_genre_matches()` dùng `canonical_genre` để so khớp với cột `适用题材` trong CSV.

---

## Ánh xạ chuyển đổi các giá trị ngoài enum

> Dưới đây là danh sách các giá trị từng xuất hiện trong cột `适用题材` của CSV nhưng không thuộc bộ enum chuẩn `canonical_genre`, cùng hướng chuyển đổi tương ứng.

| Giá trị cũ | → `canonical_genre` | Giải thích |
|---|---|---|
| `东方仙侠` | `仙侠` | Là `platform_tag`, hạ về chuẩn `canonical_genre` |
| `西方奇幻` | `奇幻` | Tương tự |
| `科幻末世` | `科幻` | Tương tự |
| `都市日常` | `都市` | Tương tự |
| `都市修真` | `都市` | Tương tự |
| `都市高武` | `都市` | Tương tự |
| `历史古代` | `历史` | Tương tự |
| `谍战` (điệp chiến) | `历史` | Gom về đại loại lịch sử |
| `刑侦` (hình sự) | `悬疑` | Gom về đại loại huyền nghi |
| `惊悚` (kinh dị) | `悬疑` | Gom về đại loại huyền nghi |
| `推理` (suy luận) | `悬疑` | Gom về đại loại huyền nghi |
| `规则怪谈` (quy tắc quái đàm) | `悬疑` | Gom về đại loại huyền nghi |
| `末世` (mạt thế) | `科幻` | Gom về đại loại khoa huyễn |
| `赛博朋克` (cyberpunk) | `科幻` | Gom về đại loại khoa huyễn |
| `军事` (quân sự) | `历史` | Gom về đại loại lịch sử |
| `武侠` (võ hiệp) | `历史` | Nền tảng Tomato không còn mục võ hiệp tách riêng, gom về lịch sử |
| `权谋` (quyền mưu) | `古言` / `历史` | Theo kênh: quyền mưu cổ ngôn → `古言`, quyền mưu lịch sử → `历史` |
| `轻小说` (light novel) | `衍生` | Nền tảng Tomato gom vào đồng nhân/phái sinh |
| `网游` (võng du) | `游戏` | Gom về đại loại trò chơi |
| `电竞` (eSports) | `游戏` | Gom về đại loại trò chơi |
| `竞技` (thi đấu) | `游戏` | Gom về đại loại trò chơi |
| `体育` (thể thao) | `游戏` | Nền tảng Tomato gộp thành `游戏体育` |
| `系统文` | Xóa nhãn | Tên môtíp, không phải thể loại. Sửa `适用题材` sang bối cảnh thực tế (`玄幻`/`都市`), môtíp đưa vào `桥段套路.csv` |
| `无限流` | Xóa nhãn | Tên môtíp. Đổi sang `悬疑`, môtíp đưa vào `桥段套路.csv` |
| `狗血` | Xóa nhãn | Nhãn tông truyện, không phải thể loại |
| `爽文` | Xóa nhãn | Nhãn tông truyện |
| `深度剧情` | Xóa nhãn | Nhãn tông truyện |
| `现实向` | Xóa nhãn | Nhãn tông truyện |
| `群像` | Xóa nhãn | Nhãn cấu trúc tự sự |
| `史诗` | Xóa nhãn | Nhãn tông truyện |
| `动作` | Xóa nhãn | Nhãn loại cảnh |
| `心理` | Xóa nhãn | Nhãn loại cảnh |
| `战争` | Xóa nhãn | Nhãn loại cảnh |
| `灾难` | Xóa nhãn | Nhãn loại cảnh |
| `长篇` | Xóa nhãn | Nhãn hình thức |
| `知乎短篇` | Xóa nhãn | Nhãn hình thức |
| `商战` / `商业` (thương chiến) | `都市` / `现言` | Theo kênh |
| `校园` / `青春` (học đường / thanh xuân) | `现言` | Gom vào ngôn tình hiện đại |
| `娱乐圈` (giới giải trí) | `现言` | Tương ứng `星光璀璨` trên Tomato |
| `职场` (công sở) | `现言` | Tương ứng `职场婚恋` trên Tomato |
| `冒险` / `探险` (mạo hiểm / thám hiểm) | `奇幻` / `玄幻` | Phân định theo thế giới quan |
| `同人` (đồng nhân) | `衍生` | — |
| `互动小说` / `小程序短篇风` / `知乎短篇风` | Xóa nhãn | Nhãn hình thức, không thuộc hệ thống thể loại |
| `高武` (cao võ) | `都市` | Tương ứng `都市高武` trên Tomato |
| `古董文` (truyện cổ vật) | `悬疑` / `历史` | Xác định theo trọng tâm câu chuyện |

### Cách xử lý khi ghi "Xóa nhãn"

Đánh dấu "Xóa nhãn" không có nghĩa là xóa dòng dữ liệu — mà là sửa cột `适用题材` của dòng đó sang giá trị `canonical_genre` thực tế, hoặc đổi thành `全部`.

Ví dụ: một môtíp gắn `适用题材=狗血` cần sửa thành `适用题材=现言|古言` (nếu chỉ dùng cho ngôn tình) hoặc `全部` (nếu dùng chung cho nhiều thể loại).

---

## Bảng tra nhanh Canonical Enum

```
都市 (Đô thị)      玄幻 (Huyền huyễn)    仙侠 (Tiên hiệp)      奇幻 (Kỳ huyễn)          科幻 (Khoa huyễn)
历史 (Lịch sử)     悬疑 (Huyền nghi)      游戏 (Trò chơi)       古言 (Ngôn tình cổ đại)  现言 (Ngôn tình hiện đại)
幻言 (Huyễn ngôn)  年代 (Niên đại)        种田 (Điền văn)       快穿 (Xuyên nhanh)       衍生 (Đồng nhân)
全部 (Tất cả — giá trị bảo lưu)
```

Tổng cộng 15 `canonical_genre` + 1 giá trị bảo lưu.
