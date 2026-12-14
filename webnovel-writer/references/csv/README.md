# Quy chuẩn dữ liệu Reference CSV

Thư mục này lưu các mục tri thức có cấu trúc để `reference_search.py` truy vấn.

Mục tiêu cốt lõi:

- Nâng cao tỷ lệ truy hồi từ khóa BM25 cho ngữ cảnh viết truyện mạng (giữ từ khóa gốc tiếng Trung và bổ sung từ khóa tiếng Việt qua dấu `|`).
- Trả về ngữ cảnh có cấu trúc để LLM áp dụng trực tiếp được ngay.
- Đưa tri thức dạng danh mục vào CSV, còn các tệp `md` giữ vai trò hướng dẫn phương pháp luận.

Ranh giới cứng:

- Nội dung về `"vị AI"`, khử giọng AI, thay thế câu chữ khi trau chuốt **không đưa vào CSV**.
- Nhóm nội dung đó tiếp tục giữ trong các tệp `md` tham chiếu độc lập.
- Việc di trú hoặc chỉnh sửa nội dung CSV **chỉ được làm thủ công**.
- Cấm viết hoặc chạy mọi script di trú tự động, script chuyển đổi hàng loạt hay script trích xuất tự động.

Tất cả các tệp CSV trong `references/csv/` dùng mã hóa **UTF-8 with BOM** (`\ufeff`).

## Các cột dùng chung (có ở mọi bảng)

| Tên cột | Bắt buộc | Giải thích | Ví dụ |
|---|---|---|---|
| `编号` (Mã số) | Có | ID duy nhất có tiền tố bảng | `NR-001`, `SP-002`, `WT-003` |
| `适用技能` (Skill áp dụng) | Có | Trường đa giá trị, thống nhất ngăn cách bằng `\|` | `write\|init\|plan` |
| `分类` (Phân loại) | Có | Phân nhóm chủ đề | `角色` (Nhân vật), `战斗` (Chiến đấu), `情感` (Tình cảm) |
| `层级` (Tầng phân cấp) | Có | `提醒` (Nhắc nhở) / `缺陷补偿` (Bù đắp khuyết điểm) / `知识补充` (Bổ sung tri thức) | `缺陷补偿` |
| `关键词` (Từ khóa) | Có | Từ kích hoạt trọng số cao, trường đa giá trị, thống nhất dùng `\|` | `角色命名\|人名\|đặt tên nhân vật` |
| `意图与同义词` (Ý định & Từ đồng nghĩa) | Không | Câu hỏi tự nhiên của tác giả, tiếng lóng, cách nói phổ biến, dùng `\|` | `名字怎么取\|起名\|đặt tên thế nào` |
| `适用题材` (Thể loại áp dụng) | Có | `全部` (Tất cả) hoặc nhiều thể loại chuẩn, thống nhất dùng `\|` | `玄幻\|仙侠` |
| `大模型指令` (Chỉ dẫn cho LLM) | Không | Mệnh lệnh thực thi ghép trực tiếp cho LLM khi truy vấn trúng | Kiểm tra xem tên gọi có hợp ngữ vựng thể loại không, tránh cảm giác hiện đại lạc quẻ. |
| `核心摘要` (Tóm tắt cốt lõi) | Có | Tóm tắt ngắn phục vụ truy hồi trọng số cao và hiển thị kết quả | Đặt tên nhân vật huyền huyễn cần giữ chất tu tiên cổ phong, tránh lấy tên đời thường hiện đại. |
| `详细展开` (Triển khai chi tiết) | Không | Giải thích bổ sung tham gia truy hồi trọng số thấp | Tên nên hợp khí chất thế giới quan, tránh trùng âm với nhân vật cốt lõi. |

## Quy tắc chung

### 1. Quy chuẩn dấu phân tách

- Mọi trường dạng danh sách thống nhất dùng `|`.
- Phạm vi áp dụng gồm 4 cột:
  - `适用技能` (Skill áp dụng)
  - `关键词` (Từ khóa)
  - `意图与同义词` (Ý định và từ đồng nghĩa)
  - `适用题材` (Thể loại áp dụng)
- Dấu `,` hoặc `，` trong dữ liệu cũ chỉ được mã nguồn hỗ trợ tương thích khi đọc dữ liệu cũ.
- Khi thêm mới hoặc chỉnh sửa mục CSV, tuyệt đối không dùng dấu phẩy (đặc biệt là dấu phẩy Trung `，`) để ngăn cách danh sách.

### 2. Tách văn bản dài

- Mỗi ô nên ngắn gọn, không vượt quá ~200 ký tự.
- Khi nội dung dài, phải tách thành:
  - `核心摘要` (Tóm tắt cốt lõi)
  - `详细展开` (Triển khai chi tiết)
- `核心摘要` dùng cho truy hồi trọng số cao và hiển thị kết quả.
- `详细展开` chỉ đóng vai trò giải thích bổ sung, không dồn từ khóa kích hoạt chính vào đây.

### 3. Cách viết chỉ dẫn (`大模型指令`)

- Dùng câu mệnh lệnh trực tiếp, rõ việc, thực thi được ngay.
- Ưu tiên viết rõ "cần kiểm tra gì, cần tránh gì, phán quyết ra sao".
- Tránh các câu chung chung như "viết hay hơn chút", "chú ý văn phong".

### 4. Quy tắc chỉnh sửa thủ công

- Cho phép: biên tập thủ công từng dòng, sao chép thủ công rồi sắp xếp lại, bổ sung tóm tắt và từ đồng nghĩa thủ công.
- Cấm: dùng script chuyển đổi hàng loạt, dùng regex sinh nội dung hàng loạt, dùng chương trình tự động rút trích `md` sang CSV.
- Các script di trú hàng loạt cũ đã bị gỡ bỏ; sau khi sửa thủ công, chạy kiểm tra bằng `scripts/validate_csv.py`.
- Lý do: chất lượng từng mục CSV quan trọng hơn tốc độ chuyển đổi.

## Tiền tố mã số (`编号`)

| Tiền tố | Bảng |
|---|---|
| `NR-` | `命名规则.csv` (Quy tắc đặt tên) |
| `SP-` | `场景写法.csv` (Cách viết cảnh) |
| `WT-` | `写作技法.csv` (Kỹ pháp viết) |
| `TR-` | `桥段套路.csv` (Môtíp & Tình tiết) |
| `CH-` | `人设与关系.csv` (Thiết lập nhân vật & Quan hệ) |
| `PA-` | `爽点与节奏.csv` (Điểm sảng & Nhịp truyện) |
| `SY-` | `金手指与设定.csv` (Bàn tay vàng & Thiết lập) |
| `GR-` | `题材与调性推理.csv` (Suy luận thể loại & Tông truyện) |
| `RS-` | `裁决规则.csv` (Quy tắc phán quyết) |

## Các cột chuyên biệt theo từng bảng

### `命名规则.csv` (Quy tắc đặt tên)

| Tên cột | Giải thích |
|---|---|
| `命名对象` (Đối tượng đặt tên) | Nhân vật, tên truyện, địa điểm, thế lực, công pháp, pháp bảo... |
| `规则` (Quy tắc) | Nội dung chính của quy tắc đặt tên |
| `正例` (Ví dụ đạt) | Ví dụ mẫu đúng chuẩn |
| `反例` (Ví dụ tránh) | Ví dụ sai lệch cần tránh |

### `场景写法.csv` (Cách viết cảnh)

| Tên cột | Giải thích |
|---|---|
| `场景类型` (Loại cảnh) | Chiến đấu, đối thoại, cấu trúc tự sự, cảnh tình tiết... |
| `模式名称` (Tên mẫu) | Tên mô hình cách viết cảnh |
| `说明` (Giải thích) | Diễn giải bổ sung cho cách viết cảnh |
| `示例片段` (Đoạn mẫu) | Đoạn minh họa tích cực |
| `反面写法` / `毒点` (Lỗi tránh) | Kiểu viết dễ hỏng nhịp hoặc gây phản cảm |

### `写作技法.csv` (Kỹ pháp viết)

| Tên cột | Giải thích |
|---|---|
| `技法类型` (Loại kỹ pháp) | Đối thoại, cảm xúc, cảnh vật, nhịp truyện... |
| `技法名称` (Tên kỹ pháp) | Tên kỹ thuật viết |
| `适用场景` (Bối cảnh áp dụng) | Tình huống viết phù hợp |
| `常见误区` / `毒点` (Ngộ nhận / Độc điểm) | Lỗi sai hay gặp |
| `正例` (Ví dụ đạt) | Ví dụ minh họa đúng |
| `反例` (Ví dụ tránh) | Ví dụ minh họa sai |

### `桥段套路.csv` (Môtíp & Tình tiết)

| Tên cột | Giải thích |
|---|---|
| `桥段名称` (Tên tình tiết) | Tên môtíp quen thuộc |
| `前置铺垫` (Dọn đường trước) | Phần lót nền bắt buộc trước khi kích hoạt |
| `核心爽点` (Điểm sảng cốt lõi) | Điểm sảng chính của tình tiết này |
| `转折设计` (Thiết kế bước ngoặt) | Điểm đảo chiều then chốt |
| `反套路变种` (Biến thể phá sáo lộ) | Cách biến tấu mới lạ |

### `人设与关系.csv` (Thiết lập nhân vật & Quan hệ)

| Tên cột | Giải thích |
|---|---|
| `人设类型` (Kiểu nhân vật) | Tên khuôn mẫu thiết lập nhân vật |
| `核心动机` (Động cơ cốt lõi) | Mục tiêu gốc thúc đẩy hành động |
| `行为逻辑` (Logic hành vi) | Quy luật hành xử nhất quán |
| `互动模式` (Kiểu tương tác) | Cách tương tác đặc trưng với nhân vật khác |
| `忌讳写法` / `毒点` (Kiêng kỵ) | Cách viết dễ làm nhân vật mất não hoặc sáo rỗng |

### `爽点与节奏.csv` (Điểm sảng & Nhịp truyện)

| Tên cột | Giải thích |
|---|---|
| `节奏类型` (Kiểu nhịp) | Giai đoạn dồn nén, bùng nổ, trả thưởng... |
| `情绪调动手法` (Cách điều phối cảm xúc) | Cách dẫn dắt tâm lý độc giả |
| `常见崩盘误区` / `毒点` (Lỗi vỡ nhịp) | Sai lầm phổ biến làm gãy nhịp truyện |

### `金手指与设定.csv` (Bàn tay vàng & Thiết lập)

| Tên cột | Giải thích |
|---|---|
| `设定类型` (Loại thiết lập) | Hệ thống, truyền thừa, huyết mạch, quy tắc thế giới... |
| `数值控制边界` (Giới hạn kiểm soát chỉ số) | Trần sức mạnh, hồi chiêu, cái giá, điều kiện giới hạn |
| `与剧情交互方式` (Cách tương tác với cốt truyện) | Cách bàn tay vàng thúc đẩy xung đột, tiến trình và trưởng thành |

### `题材与调性推理.csv` (Suy luận thể loại & Tông truyện)

| Tên cột | Giải thích |
|---|---|
| `题材/流派` (Thể loại / Dòng truyện) | Đầu vào định tuyến, thường dùng `platform_tag` hoặc tên gọi quen thuộc |
| `canonical_genre` | Thuộc 1 trong 15 thể loại chuẩn (`canonical_genre`), hoặc `全部` cho tuyến chung |
| `题材别名` (Tên gọi khác của thể loại) | Biệt danh và tiếng lóng tác giả có thể nhập |
| `核心调性` (Tông truyện cốt lõi) | Tông giọng tham chiếu cho `MASTER_SETTING` |
| `节奏策略` (Chiến lược nhịp) | Nhịp độ tham chiếu cho `MASTER_SETTING` |
| `推荐基础检索表` (Bảng truy vấn nền gợi ý) | Danh sách bảng CSV dùng khi `story-system` tạo `base_context` |
| `推荐动态检索表` (Bảng truy vấn động gợi ý) | Danh sách bảng CSV dùng khi `story-system` tạo `dynamic_context` theo chương |
| `默认查询词` (Từ khóa truy vấn mặc định) | Từ khóa mở rộng cho BM25 sau khi khớp định tuyến |

### `裁决规则.csv` (Quy tắc phán quyết)

| Tên cột | Giải thích |
|---|---|
| `题材` (Thể loại) | 1 trong 15 thể loại chuẩn (`canonical_genre`) |
| `风格优先级` (Ưu tiên văn phong) | Thứ tự ưu tiên văn phong trong cùng thể loại |
| `爽点优先级` (Ưu tiên điểm sảng) | Thứ tự ưu tiên điểm sảng trong cùng thể loại |
| `节奏默认策略` (Chiến lược nhịp mặc định) | Nhịp mặc định ghi vào `CHAPTER_BRIEF` |
| `毒点权重` (Trọng số độc điểm) | Căn cứ sắp xếp thứ tự `anti_patterns` |
| `冲突裁决` (Phán quyết xung đột) | Căn cứ xếp hạng khi nhiều bảng cùng khớp kết quả |
| `contract注入层` (Tầng nạp contract) | Vị trí đích trong Story Contract |
| `反模式` (Phản mẫu / Anti-pattern) | Các mẫu cấm theo thể loại, gộp vào `anti_patterns` |

## Loại tệp `md` nào phù hợp chuyển sang CSV

Phù hợp để tách thủ công thành các dòng CSV:

- Kho mục quy tắc
- Kho mẫu tình tiết
- Danh sách ràng buộc ngắn
- Tập hợp ngộ nhận phổ biến và ví dụ đạt/tránh

Không phù hợp thay thế bằng CSV:

- Quy chuẩn quy trình
- Tổng cương phương pháp luận
- Schema thẩm định
- Ràng buộc cứng cấp dự án
- Hướng dẫn trau chuốt khử vị AI

## Bảng giá trị enum của `适用题材` (Thể loại áp dụng)

Cột `适用题材` chỉ được điền 15 giá trị chuẩn (`canonical_genre`) dưới đây hoặc `全部` (Tất cả):

```
都市 (Đô thị)      玄幻 (Huyền huyễn)    仙侠 (Tiên hiệp)      奇幻 (Kỳ huyễn)          科幻 (Khoa huyễn)
历史 (Lịch sử)     悬疑 (Huyền nghi)      游戏 (Trò chơi)       古言 (Ngôn tình cổ đại)  现言 (Ngôn tình hiện đại)
幻言 (Huyễn ngôn)  年代 (Niên đại)        种田 (Điền văn)       快穿 (Xuyên nhanh)       衍生 (Đồng nhân)
```

Hệ thống thể loại 2 tầng đầy đủ (ánh xạ `canonical_genre` + `platform_tag` của Cà Chua / Tomato Novel) xem tại `genre-canonical.md`.

**Cấm** điền vào cột `适用题材`:

- Tên tiểu mục nền tảng (ví dụ `都市日常`, `战神赘婿`): đây là `platform_tag`, chỉ dùng ở bảng định tuyến.
- Tên môtíp (ví dụ `退婚流`, `系统流`): nhóm này nằm trong `桥段套路.csv`.
- Nhãn tông truyện / loại cảnh / hình thức (ví dụ `爽文`, `动作`, `短篇`): không thuộc hệ thống phân loại thể loại.

## Cách truy vấn

Dùng script `reference_search.py` để truy vấn (trên Windows luôn chạy bằng `py -X utf8`):

```bash
py -X utf8 reference_search.py --skill write --query "角色命名" --genre 玄幻
py -X utf8 reference_search.py --skill write --table 命名规则 --query "名字怎么取" --genre 玄幻
py -X utf8 reference_search.py --skill write --table 写作技法 --query "情感描写 心理"
```
