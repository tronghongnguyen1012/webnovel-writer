# Hồ sơ cấu hình thể loại (Genre Profiles)

> **Trạng thái: Fallback Only (Chỉ dùng dự phòng)**
>
> Các quy tắc phán định chính, tông truyện cốt lõi và vùng cấm chính của những thể loại phổ biến đã được chuyển sang Story Contracts / CSV route seed.
> Tệp này chỉ cung cấp gợi ý bổ sung khi thiếu contract, dự án chưa nâng cấp hoặc gọi chế độ fallback tường minh.
>
> **Vai trò**: Tài liệu này định nghĩa tham số cấu hình sức hút đọc tiếp cho từng thể loại, phục vụ Step 1.5 / Context Agent / Checkers đọc khi cần.
>
> **Nguyên tắc**: Cấu hình dùng để "điều chỉnh trọng số và gợi ý", không dùng làm phán quyết cứng.
>
> **Ghi chú**: Mở rộng dựa trên dữ liệu thực chứng từ bảng xếp hạng thịnh hành `xslca.cc`, bổ sung `history-travel` / `game-lit` và cập nhật các tham số trọng yếu cho `shuangwen` / `xianxia` / `urban-power`.

---

## I. Giải thích các trường Profile

### 1.1 Trường cốt lõi

| Trường | Kiểu | Mô tả |
|---|---|---|
| `id` | `string` | Mã định danh duy nhất của thể loại (tiếng Anh viết thường) |
| `name` | `string` | Tên thể loại hiển thị |
| `description` | `string` | Mô tả ngắn gọn điểm bán cốt lõi trong một câu |
| `tags` | `string[]` | Các thẻ thể loại có thể chồng lớp (dành cho mở rộng đa nhãn) |

### 1.2 Cấu hình móc câu (`hook_config`)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `preferred_types` | `string[]` | Các loại móc câu ưu tiên (xếp theo thứ tự ưu tiên) |
| `strength_baseline` | `string` | Độ mạnh móc câu mặc định: `strong` / `medium` / `weak` |
| `chapter_end_required` | `boolean` | Mức ưu tiên móc câu cuối chương (`true` = ưu tiên mạnh, không bắt buộc cứng từng chương) |
| `transition_allowance` | `number` | Hạn mức chương chuyển tiếp được miễn giảm (tối đa bao nhiêu chương liên tiếp có thể hạ bậc) |

### 1.3 Cấu hình điểm sảng (`coolpoint_config`)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `preferred_patterns` | `string[]` | Các mẫu điểm sảng ưu tiên (xếp theo thứ tự ưu tiên) |
| `density_per_chapter` | `string` | Mật độ điểm sảng mỗi chương: `high` (2+) / `medium` (1) / `low` (0–1) |
| `combo_interval` | `number` | Khoảng cách gợi ý cho điểm sảng tổ hợp (tham khảo 1 lần mỗi N chương) |
| `milestone_interval` | `number` | Khoảng cách gợi ý cho chiến thắng cột mốc (tham khảo 1 lần mỗi N chương) |

### 1.4 Cấu hình vi trả thưởng (`micropayoff_config`)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `preferred_types` | `string[]` | Các loại vi trả thưởng ưu tiên |
| `min_per_chapter` | `number` | Ngưỡng tối thiểu gợi ý mỗi chương thường |
| `transition_min` | `number` | Ngưỡng tối thiểu gợi ý ở chương chuyển tiếp |

### 1.5 Đường đỏ nhịp truyện (`pacing_config`)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `stagnation_threshold` | `number` | Ngưỡng đình trệ nhịp truyện (N chương liên tiếp không tiến triển = `HARD-003`) |
| `strand_quest_max` | `number` | Số chương tối đa chạy liên tiếp tuyến chính Quest |
| `strand_fire_gap_max` | `number` | Số chương tối đa tuyến tình cảm Fire được phép vắng mặt |
| `transition_max_consecutive` | `number` | Số chương chuyển tiếp liên tiếp tối đa |

### 1.6 Miễn trừ ràng buộc (`override_config`)

| Trường | Kiểu | Mô tả |
|---|---|---|
| `allowed_rationale_types` | `string[]` | Các loại lý do Override được phép dùng |
| `debt_multiplier` | `number` | Hệ số nợ sức hút đọc tiếp (`>1` nghĩa là thể loại này siết chặt hơn) |
| `payback_window_default` | `number` | Cửa sổ hoàn trả mặc định (tính theo số chương) |

---

## II. Profiles thể loại tích hợp sẵn

### 2.1 爽文/系统流 (shuangwen) — Truyện sảng / Dòng hệ thống

```yaml
id: shuangwen
name: Truyện sảng / Dòng hệ thống (爽文/系统流)
description: Bàn tay vàng bá đạo, thăng cấp nhịp nhanh, combo tát mặt và ra vẻ liền mạch
tags: [shuangwen]

hook_config:
  preferred_types: [móc câu kỳ vọng, móc câu nguy cơ, móc câu cảm xúc]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [ra vẻ tát mặt, giả heo ăn thịt hổ, vượt cấp phản sát, hiểu lầm kiểu Địch Hóa]
  density_per_chapter: high
  combo_interval: 5
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng năng lực, trả thưởng tài nguyên, trả thưởng công nhận]
  min_per_chapter: 2
  transition_min: 1

pacing_config:
  stagnation_threshold: 3
  strand_quest_max: 5
  strand_fire_gap_max: 15
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, ARC_TIMING]
  debt_multiplier: 1.0
  payback_window_default: 3
```

**Đặc điểm thể loại**:
- Theo đuổi mật độ điểm sảng cao, độc giả kỳ vọng nhịp truyện nhanh
- Cuối chương ưu tiên giữ kỳ vọng rõ ràng (sắp đột phá / sắp tát mặt / sắp phát tài)
- Mức chịu đựng chương chuyển tiếp thấp, nên hạn chế quá 2 chương liên tiếp
- Nên trực quan hóa phản hồi chỉ số (ví dụ: chiến lực 50 → chiến lực 180, đối chiếu trước và sau)
- Bàn tay vàng nên có trần giới hạn / tiêu hao / thời gian hồi chiêu để tránh lạm dụng vô hạn

---

### 2.2 修仙/玄幻 (xianxia) — Tu tiên / Huyền huyễn

```yaml
id: xianxia
name: Tu tiên / Huyền huyễn (修仙/玄幻)
description: Nghịch thiên cải mệnh, quy luật tàn khốc, cơ duyên song hành với tranh đấu
tags: [xianxia]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu kỳ vọng, móc câu lựa chọn]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 3

coolpoint_config:
  preferred_patterns: [vượt cấp phản sát, giả heo ăn thịt hổ, lộ thân phận, phản diện lật xe]
  density_per_chapter: high
  combo_interval: 5
  milestone_interval: 15

micropayoff_config:
  preferred_types: [trả thưởng năng lực, trả thưởng tài nguyên, trả thưởng thông tin]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 4
  strand_quest_max: 6
  strand_fire_gap_max: 12
  transition_max_consecutive: 3

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, WORLD_RULE_CONSTRAINT, ARC_TIMING]
  debt_multiplier: 0.9
  payback_window_default: 5
```

**Đặc điểm thể loại**:
- Cần xây dựng thế giới quan, cho phép nhiều chương dọn đường lót nền hơn
- Đột phá cảnh giới là kỳ vọng cốt lõi, nên phân tầng cấp bậc trực quan (hệ thống 8–10 bậc, đối chiếu chỉ số trước và sau)
- Hệ thống tài nguyên tiền tệ hóa (linh thạch / đan dược / công pháp) là vật dẫn vi trả thưởng cốt lõi
- Ràng buộc thiết lập thế giới có thể dùng làm lý do Override hợp lệ

---

### 2.3 言情/甜宠 (romance) — Ngôn tình / Ngọt sủng

```yaml
id: romance
name: Ngôn tình / Ngọt sủng (言情/甜宠)
description: Tương tác cảm xúc, đẩy tiến độ quan hệ, rung động đan xen day dứt
tags: [romance]

hook_config:
  preferred_types: [móc câu cảm xúc, móc câu kỳ vọng, móc câu lựa chọn]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [ngọt ngào vượt kỳ vọng, lộ thân phận, hiểu lầm kiểu Địch Hóa]
  density_per_chapter: medium
  combo_interval: 6
  milestone_interval: 12

micropayoff_config:
  preferred_types: [trả thưởng quan hệ, trả thưởng cảm xúc, trả thưởng công nhận]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 4
  strand_quest_max: 4
  strand_fire_gap_max: 5
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, CHARACTER_CREDIBILITY, ARC_TIMING]
  debt_multiplier: 1.0
  payback_window_default: 4
```

**Đặc điểm thể loại**:
- Tuyến tình cảm là cốt lõi tuyệt đối, mức chịu đựng khi đứt mạch cực kỳ thấp
- Móc câu cảm xúc là át chủ bài (xót xa / rung động / ghen tuông)
- Tiến triển quan hệ là dạng vi trả thưởng quan trọng nhất

---

### 2.4 悬疑/推理 (mystery) — Huyền nghi / Suy luận

```yaml
id: mystery
name: Huyền nghi / Suy luận (悬疑/推理)
description: Dẫn dắt bằng câu đố, suy luận logic, từng bước lật mở sự thật
tags: [mystery]

hook_config:
  preferred_types: [móc câu huyền nghi, móc câu nguy cơ, móc câu lựa chọn]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [phản diện lật xe, lộ thân phận]
  density_per_chapter: low
  combo_interval: 10
  milestone_interval: 20

micropayoff_config:
  preferred_types: [trả thưởng thông tin, trả thưởng manh mối]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 3
  strand_quest_max: 8
  strand_fire_gap_max: 20
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [LOGIC_INTEGRITY, TRANSITIONAL_SETUP, ARC_TIMING]
  debt_multiplier: 0.8
  payback_window_default: 5
```

**Đặc điểm thể loại**:
- Tính trọn vẹn về mặt logic được ưu tiên cao hơn mật độ điểm sảng
- Trả thưởng thông tin là vi trả thưởng cốt lõi (nên duy trì tiến độ manh mối liên tục)
- `LOGIC_INTEGRITY` là lý do hợp lệ để hạ độ mạnh móc câu khi cần giữ chặt suy luận

---

### 2.5 规则怪谈 (rules-mystery) — Quy tắc quái đàm

```yaml
id: rules-mystery
name: Quy tắc quái đàm (规则怪谈)
description: Quy tắc quái dị, suy luận sinh tồn, lật kèo phản sát quái đàm
tags: [rules-mystery, horror]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu huyền nghi, móc câu lựa chọn]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 1

coolpoint_config:
  preferred_patterns: [vượt cấp phản sát, phản diện lật xe]
  density_per_chapter: medium
  combo_interval: 5
  milestone_interval: 8

micropayoff_config:
  preferred_types: [trả thưởng thông tin, trả thưởng manh mối, trả thưởng năng lực]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 2
  strand_quest_max: 4
  strand_fire_gap_max: 15
  transition_max_consecutive: 1

override_config:
  allowed_rationale_types: [LOGIC_INTEGRITY, WORLD_RULE_CONSTRAINT]
  debt_multiplier: 1.2
  payback_window_default: 2
```

**Đặc điểm thể loại**:
- Bầu không khí căng thẳng đòi hỏi độ mạnh móc câu cao
- Mức chịu đựng chương chuyển tiếp cực thấp (tối đa 1 chương)
- Ràng buộc quy tắc là lý do Override hợp lệ

---

### 2.6 都市异能 (urban-power) — Đô thị dị năng

```yaml
id: urban-power
name: Đô thị dị năng (都市异能)
description: Bối cảnh hiện đại, che giấu siêu năng lực, kín tiếng ra vẻ, đấu trí chuỗi ngành nghề
tags: [urban, power, industry]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu kỳ vọng, móc câu cảm xúc]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [giả heo ăn thịt hổ, ra vẻ tát mặt, lộ thân phận, hiểu lầm kiểu Địch Hóa]
  density_per_chapter: high
  combo_interval: 3
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng công nhận, trả thưởng năng lực, trả thưởng quan hệ]
  min_per_chapter: 2
  transition_min: 1

pacing_config:
  stagnation_threshold: 3
  strand_quest_max: 5
  strand_fire_gap_max: 8
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, ARC_TIMING]
  debt_multiplier: 1.0
  payback_window_default: 3
```

**Đặc điểm thể loại**:
- Chuỗi tình tiết ra vẻ tát mặt là điểm sảng cốt lõi
- Bối cảnh hiện đại đòi hỏi kiểm soát tốt nhịp giấu thân phận → lộ thân phận (rớt mã)
- Biến chuyển địa vị xã hội là dạng vi trả thưởng quan trọng
- Bối cảnh giới giải trí / chuỗi ngành nghề rất thịnh hành, trọng số tuyến tình cảm cao (mức chịu đựng đứt mạch giảm xuống còn 8 chương)
- Nhịp 3 chương một đỉnh: Chương 1 lâm vào thế bí, Chương 2 hé lộ năng lực, Chương 3 thắng nhỏ + xuất hiện lực cản mới

---

### 2.7 知乎短篇 (zhihu-short) — Truyện ngắn kiểu Zhihu

```yaml
id: zhihu-short
name: Truyện ngắn kiểu Zhihu (知乎短篇)
description: Ngắn gọn tốc độ cao, đảo chiều gắt, đánh thẳng vào cảm xúc
tags: [short, zhihu]

hook_config:
  preferred_types: [móc câu cảm xúc, móc câu huyền nghi, móc câu lựa chọn]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 0

coolpoint_config:
  preferred_patterns: [phản diện lật xe, lộ thân phận, ngọt ngào vượt kỳ vọng]
  density_per_chapter: high
  combo_interval: 2
  milestone_interval: 3

micropayoff_config:
  preferred_types: [trả thưởng cảm xúc, trả thưởng thông tin, trả thưởng quan hệ]
  min_per_chapter: 2
  transition_min: 2

pacing_config:
  stagnation_threshold: 1
  strand_quest_max: 2
  strand_fire_gap_max: 3
  transition_max_consecutive: 0

override_config:
  allowed_rationale_types: []
  debt_multiplier: 2.0
  payback_window_default: 1
```

**Đặc điểm thể loại**:
- Cửa sổ cho chương chuyển tiếp cực hẹp, mỗi chương nên có ít nhất một thu hoạch cảm nhận được rõ rệt
- Đòi hỏi độ mạnh móc câu rất cao
- Hệ số nợ cao nhất (truyện ngắn cần tránh treo nợ kéo dài)

---

### 2.8 替身文/虐文 (substitute) — Truyện thế thân / Ngược văn

```yaml
id: substitute
name: Truyện thế thân / Ngược văn (替身文/虐文)
description: Vướng mắc tình cảm, hiểu lầm và đảo chiều, truy thê hỏa táng tràng
tags: [substitute, angst]

hook_config:
  preferred_types: [móc câu cảm xúc, móc câu lựa chọn, móc câu huyền nghi]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [lộ thân phận, phản diện lật xe, ngọt ngào vượt kỳ vọng]
  density_per_chapter: medium
  combo_interval: 5
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng cảm xúc, trả thưởng quan hệ, trả thưởng công nhận]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 3
  strand_quest_max: 3
  strand_fire_gap_max: 4
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [CHARACTER_CREDIBILITY, ARC_TIMING, TRANSITIONAL_SETUP]
  debt_multiplier: 1.0
  payback_window_default: 4
```

**Đặc điểm thể loại**:
- Móc câu cảm xúc là cốt lõi tuyệt đối (ngược tâm → xót xa → kỳ vọng)
- Lộ thân phận (rớt mã) là điểm sảng át chủ bài
- Mức chịu đựng đứt mạch tuyến tình cảm cực kỳ thấp

---

### 2.9 电竞 (esports) — Thể thao điện tử (eSports)

```yaml
id: esports
name: Thể thao điện tử (电竞)
description: Đấu trí trên sàn thi đấu, ăn ý đồng đội, lật kèo thế thua và chinh phục chức vô địch
tags: [esports, competition]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu lựa chọn, móc câu kỳ vọng]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 1

coolpoint_config:
  preferred_patterns: [vượt cấp phản sát, phản diện lật xe, hiểu lầm kiểu Địch Hóa]
  density_per_chapter: high
  combo_interval: 4
  milestone_interval: 8

micropayoff_config:
  preferred_types: [trả thưởng thông tin, trả thưởng công nhận, trả thưởng quan hệ]
  min_per_chapter: 2
  transition_min: 1

pacing_config:
  stagnation_threshold: 2
  strand_quest_max: 4
  strand_fire_gap_max: 8
  transition_max_consecutive: 1

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, ARC_TIMING, LOGIC_INTEGRITY]
  debt_multiplier: 1.1
  payback_window_default: 2
```

**Đặc điểm thể loại**:
- Các chương thi đấu nên có mục tiêu thắng/thua và nút quyết định chiến thuật theo dõi được rõ ràng
- Ván lội ngược dòng / thế thua lật kèo là nguồn điểm sảng cốt lõi
- Mức chịu đựng chương chuyển tiếp thấp, cần duy trì cảm giác phản hồi thời gian thực (tỷ số / dư luận / trạng thái tuyển thủ)

---

### 2.10 直播文 (livestream) — Truyện livestream

```yaml
id: livestream
name: Truyện livestream (直播文)
description: Đấu trí lưu lượng nền tảng, dẫn dắt bằng phản hồi tức thời, song hành hai tuyến dư luận và thương mại
tags: [livestream, urban]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu cảm xúc, móc câu lựa chọn]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 1

coolpoint_config:
  preferred_patterns: [ra vẻ tát mặt, phản diện lật xe, lộ thân phận]
  density_per_chapter: high
  combo_interval: 3
  milestone_interval: 6

micropayoff_config:
  preferred_types: [trả thưởng công nhận, trả thưởng tài nguyên, trả thưởng thông tin]
  min_per_chapter: 2
  transition_min: 1

pacing_config:
  stagnation_threshold: 2
  strand_quest_max: 4
  strand_fire_gap_max: 6
  transition_max_consecutive: 1

override_config:
  allowed_rationale_types: [TRANSITIONAL_SETUP, ARC_TIMING, CHARACTER_CREDIBILITY]
  debt_multiplier: 1.1
  payback_window_default: 2
```

**Đặc điểm thể loại**:
- Ưu tiên tạo vòng khép kín "phản hồi bên ngoài → phản ứng của nhân vật chính → biến động kết quả"
- Đảo chiều dư luận và đấu trí thương mại cần bám chuỗi bằng chứng cụ thể, không chỉ hô khẩu hiệu
- Biến động số liệu (lượt xem trực tiếp / bảng xếp hạng / tỷ lệ chuyển đổi) có thể làm vi trả thưởng tần suất cao

---

### 2.11 克苏鲁 (cosmic-horror) — Cthulhu (Kỳ bí cổ thần)

```yaml
id: cosmic-horror
name: Cthulhu / Kỳ bí cổ thần (克苏鲁)
description: Ô nhiễm quy tắc song hành cùng sụp đổ lý trí, càng tiến gần sự thật cái giá càng đắt
tags: [horror, mystery, cosmic]

hook_config:
  preferred_types: [móc câu huyền nghi, móc câu nguy cơ, móc câu lựa chọn]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 1

coolpoint_config:
  preferred_patterns: [phản diện lật xe, hiểu lầm kiểu Địch Hóa, vượt cấp phản sát]
  density_per_chapter: medium
  combo_interval: 6
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng manh mối, trả thưởng thông tin, trả thưởng cảm xúc]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 2
  strand_quest_max: 4
  strand_fire_gap_max: 12
  transition_max_consecutive: 1

override_config:
  allowed_rationale_types: [LOGIC_INTEGRITY, WORLD_RULE_CONSTRAINT, ARC_TIMING]
  debt_multiplier: 1.3
  payback_window_default: 2
```

**Đặc điểm thể loại**:
- Cảm giác kinh dị phải đến từ quy tắc và cái giá phải trả, không chỉ chồng chất không khí rùng rợn suông
- Mỗi bước tiến gần sự thật đều nên gắn với tổn thất rõ ràng (lý trí / quan hệ / tài nguyên)
- Móc câu cường độ cao ưu tiên "câu hỏi quy tắc chưa khép kín" thay vì chỉ hù dọa đơn thuần

---

### 2.12 历史穿越 (history-travel) — Xuyên không lịch sử

```yaml
id: history-travel
name: Xuyên không lịch sử (历史穿越)
description: Linh hồn hiện đại xuyên về cổ đại, dùng lợi thế tri thức thay đổi lịch sử, làm giàu kiến thiết và nghịch tập
tags: [history, travel, knowledge]

hook_config:
  preferred_types: [móc câu lựa chọn, móc câu nguy cơ, móc câu kỳ vọng]
  strength_baseline: medium
  chapter_end_required: true
  transition_allowance: 2

coolpoint_config:
  preferred_patterns: [phản bác quyền uy, giả heo ăn thịt hổ, phản diện lật xe, lộ thân phận]
  density_per_chapter: medium
  combo_interval: 3
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng thông tin, trả thưởng tài nguyên, trả thưởng công nhận]
  min_per_chapter: 1
  transition_min: 1

pacing_config:
  stagnation_threshold: 3
  strand_quest_max: 5
  strand_fire_gap_max: 10
  transition_max_consecutive: 2

override_config:
  allowed_rationale_types: [WORLD_RULE_CONSTRAINT, CHARACTER_CREDIBILITY, ARC_TIMING]
  debt_multiplier: 0.9
  payback_window_default: 4
```

**Đặc điểm thể loại**:
- Lợi thế tri thức > lợi thế vũ lực; quá trình suy luận và chế tạo phải được thể hiện rõ ràng (không chỉ đưa đáp án)
- Nhịp 3 chương một đỉnh: Chương 1 lâm cảnh ngặt nghèo / mới xuyên không, Chương 2 bước đầu trổ tài tri thức, Chương 3 thắng nhỏ + xuất hiện lực cản mới
- Phản diện có động cơ hợp lý (xung đột lợi ích), nhân vật có quyền uy không dễ bị thuyết phục ngay (cần chứng minh nhiều lần)
- Lịch sử có quán tính riêng; thay đổi một sự kiện sẽ kéo theo phản ứng dây chuyền (kết quả phi tuyến tính)
- Tỷ lệ nhân vật chính nữ đang tăng, các nhãn điền văn / làm giàu / cải cách ngành nghề rất được ưa chuộng

---

### 2.13 游戏文 (game-lit) — Truyện trò chơi

```yaml
id: game-lit
name: Truyện trò chơi (游戏文)
description: Thế giới quan game hóa, dẫn dắt bằng bàn tay vàng hệ thống, phản hồi chỉ số sảng khoái, khởi đầu tương phản cực mạnh
tags: [game, system, apocalypse]

hook_config:
  preferred_types: [móc câu nguy cơ, móc câu kỳ vọng, móc câu lựa chọn]
  strength_baseline: strong
  chapter_end_required: true
  transition_allowance: 0

coolpoint_config:
  preferred_patterns: [vượt cấp phản sát, ra vẻ tát mặt, giả heo ăn thịt hổ, phản diện lật xe]
  density_per_chapter: high
  combo_interval: 3
  milestone_interval: 10

micropayoff_config:
  preferred_types: [trả thưởng năng lực, trả thưởng tài nguyên, trả thưởng công nhận]
  min_per_chapter: 2
  transition_min: 1

pacing_config:
  stagnation_threshold: 2
  strand_quest_max: 5
  strand_fire_gap_max: 15
  transition_max_consecutive: 0

override_config:
  allowed_rationale_types: [WORLD_RULE_CONSTRAINT, ARC_TIMING]
  debt_multiplier: 1.1
  payback_window_default: 2
```

**Đặc điểm thể loại**:
- Các chương đầu nên sớm bộc lộ bàn tay vàng (thường trong 1–2 chương đầu)
- Nên trực quan hóa phản hồi chỉ số (chiến lực 50 → chiến lực 180, đối chiếu trước và sau)
- Bàn tay vàng nên có trần giới hạn / tiêu hao / hồi chiêu để tránh lạm dụng vô hạn
- Cửa sổ cho chương chuyển tiếp rất hẹp, mỗi chương nên giữ ít nhất một trong hai yếu tố: điểm sảng hoặc tăng tiến chỉ số
- Kết hợp IP (LMHT / Pokémon...) là nhãn tạo khác biệt tốt; dòng sinh tồn tận thế đang nổi bật
- Giai đoạn đầu (nên trong 3 chương đầu) cần xuất hiện đối thủ rõ ràng (môi trường / quy tắc / hoặc phản diện cụ thể)

---

## III. Cơ chế nạp Profile

### 3.1 Thời điểm nạp

1. **Step 1.5**: Đọc `state.json → project.genre` để nạp profile tương ứng.
2. **Context Agent**: Đưa các trường liên quan của profile vào phiếu nhiệm vụ viết chương.
3. **Checkers**: Điều chỉnh ngưỡng kiểm tra và trọng số gợi ý theo profile.

### 3.2 Hỗ trợ đa nhãn (dự phòng tương lai)

Hiện tại hệ thống chạy ở chế độ đơn nhãn. Khi hỗ trợ đa nhãn về sau:
- Chồng lớp thông qua trường `tags`.
- Khi hai trường xung đột, lấy giá trị khắt khe hơn.
- Ví dụ: `[romance, mystery]` → giới hạn đứt mạch tuyến tình cảm lấy `min(5, 20) = 5`.

### 3.3 Tùy chỉnh Profile riêng

Người dùng có thể ghi đè giá trị mặc định trong `state.json`:

```json
{
  "project": {
    "genre": "xianxia",
    "genre_overrides": {
      "pacing_config": {
        "stagnation_threshold": 5
      }
    }
  }
}
```

---

## IV. Quan hệ với Taxonomy

| Định nghĩa trong Taxonomy | Cấu hình trong Profile |
|---|---|
| Danh sách các loại móc câu | Ưu tiên loại nào |
| Danh sách mẫu điểm sảng | Ưu tiên mẫu nào |
| Danh sách loại vi trả thưởng | Ưu tiên loại nào |
| Tiêu chuẩn Hard / Soft | Điều chỉnh ngưỡng cụ thể |
| Danh sách loại lý do Override | Cho phép dùng lý do nào |
