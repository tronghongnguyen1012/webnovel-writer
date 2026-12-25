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
| `Mã số` | Có | ID duy nhất có tiền tố bảng | `NR-001`, `SP-002`, `WT-003` |
| `Skill áp dụng` | Có | Trường đa giá trị, thống nhất ngăn cách bằng `\|` | `write\|init\|plan` |
| `Phân loại` | Có | Phân nhóm chủ đề | `nhân vật`, `chiến đấu`, `cảm xúc` |
| `Tầng` | Có | `nhắc nhở` / `bù khuyết điểm` / `bổ sung tri thức` | `bù khuyết điểm` |
| `Từ khóa` | Có | Từ kích hoạt trọng số cao, trường đa giá trị, thống nhất dùng `\|` | `đặt tên nhân vật\|tên nhân vật` |
| `Ý định và từ đồng nghĩa` | Không | Câu hỏi tự nhiên của tác giả, tiếng lóng, cách nói phổ biến, dùng `\|` | `đặt tên thế nào\|nhân vật chính tên gì` |
| `Thể loại áp dụng` | Có | `Tất cả` hoặc nhiều thể loại chuẩn, thống nhất dùng `\|` | `Huyền huyễn\|Tiên hiệp` |
| `Chỉ dẫn cho LLM` | Không | Mệnh lệnh thực thi ghép trực tiếp cho LLM khi truy vấn trúng | Kiểm tra xem tên gọi có hợp ngữ vựng thể loại không, tránh cảm giác hiện đại lạc quẻ. |
| `Tóm tắt cốt lõi` | Có | Tóm tắt ngắn phục vụ truy hồi trọng số cao và hiển thị kết quả | Đặt tên nhân vật huyền huyễn cần giữ chất tu tiên cổ phong, tránh lấy tên đời thường hiện đại. |
| `Triển khai chi tiết` | Không | Giải thích bổ sung tham gia truy hồi trọng số thấp | Tên nên hợp khí chất thế giới quan, tránh trùng âm với nhân vật cốt lõi. |

## Quy tắc chung

### 1. Quy chuẩn dấu phân tách

- Mọi trường dạng danh sách thống nhất dùng `|`.
- Phạm vi áp dụng gồm 4 cột:
  - `Skill áp dụng`
  - `Từ khóa`
  - `Ý định và từ đồng nghĩa`
  - `Thể loại áp dụng`
- Dấu `,` hoặc `，` trong dữ liệu cũ chỉ được mã nguồn hỗ trợ tương thích khi đọc dữ liệu cũ.
- Khi thêm mới hoặc chỉnh sửa mục CSV, tuyệt đối không dùng dấu phẩy (đặc biệt là dấu phẩy Trung `，`) để ngăn cách danh sách.

### 2. Tách văn bản dài

- Mỗi ô nên ngắn gọn, không vượt quá ~200 ký tự.
- Khi nội dung dài, phải tách thành:
  - `Tóm tắt cốt lõi`
  - `Triển khai chi tiết`
- `Tóm tắt cốt lõi` dùng cho truy hồi trọng số cao và hiển thị kết quả.
- `Triển khai chi tiết` chỉ đóng vai trò giải thích bổ sung, không dồn từ khóa kích hoạt chính vào đây.

### 3. Cách viết chỉ dẫn (`Chỉ dẫn cho LLM`)

- Dùng câu mệnh lệnh trực tiếp, rõ việc, thực thi được ngay.
- Ưu tiên viết rõ "cần kiểm tra gì, cần tránh gì, phán quyết ra sao".
- Tránh các câu chung chung như "viết hay hơn chút", "chú ý văn phong".

### 4. Quy tắc chỉnh sửa thủ công

- Cho phép: biên tập thủ công từng dòng, sao chép thủ công rồi sắp xếp lại, bổ sung tóm tắt và từ đồng nghĩa thủ công.
- Cấm: dùng script chuyển đổi hàng loạt, dùng regex sinh nội dung hàng loạt, dùng chương trình tự động rút trích `md` sang CSV.
- Các script di trú hàng loạt cũ đã bị gỡ bỏ; sau khi sửa thủ công, chạy kiểm tra bằng `scripts/validate_csv.py`.
- Lý do: chất lượng từng mục CSV quan trọng hơn tốc độ chuyển đổi.

## Tiền tố mã số

| Tiền tố | Bảng |
|---|---|
| `NR-` | `Quy-tắc-đặt-tên.csv` (Quy tắc đặt tên) |
| `SP-` | `Cách-viết-cảnh.csv` (Cách viết cảnh) |
| `WT-` | `Kỹ-thuật-viết.csv` (Kỹ thuật viết) |
| `TR-` | `Môtíp-tình-tiết.csv` (Môtíp & Tình tiết) |
| `CH-` | `Nhân-vật-và-quan-hệ.csv` (Thiết lập nhân vật & Quan hệ) |
| `PA-` | `Điểm-sảng-và-nhịp-truyện.csv` (Điểm sảng & Nhịp truyện) |
| `SY-` | `Bàn-tay-vàng-và-thiết-lập.csv` (Bàn tay vàng & Thiết lập) |
| `GR-` | `Suy-luận-thể-loại-và-tông-truyện.csv` (Suy luận thể loại & Tông truyện) |
| `RS-` | `Quy-tắc-phán-quyết.csv` (Quy tắc phán quyết) |

## Các cột chuyên biệt theo từng bảng

### `Quy-tắc-đặt-tên.csv` (Quy tắc đặt tên)

| Tên cột | Giải thích |
|---|---|
| `Đối tượng đặt tên` | Nhân vật, tên truyện, địa điểm, thế lực, công pháp, pháp bảo... |
| `Quy tắc` | Nội dung chính của quy tắc đặt tên |
| `Ví dụ đúng` (Ví dụ đạt) | Ví dụ mẫu đúng chuẩn |
| `Ví dụ sai` (Ví dụ tránh) | Ví dụ sai lệch cần tránh |

### `Cách-viết-cảnh.csv` (Cách viết cảnh)

| Tên cột | Giải thích |
|---|---|
| `Loại cảnh` | Chiến đấu, đối thoại, cấu trúc tự sự, cảnh tình tiết... |
| `Tên mô thức` (Tên mẫu) | Tên mô hình cách viết cảnh |
| `Giải thích` | Diễn giải bổ sung cho cách viết cảnh |
| `Đoạn ví dụ` (Đoạn mẫu) | Đoạn minh họa tích cực |
| `Cách viết sai` / `Độc điểm` (Lỗi tránh) | Kiểu viết dễ hỏng nhịp hoặc gây phản cảm |

### `Kỹ-thuật-viết.csv` (Kỹ thuật viết)

| Tên cột | Giải thích |
|---|---|
| `Loại kỹ thuật` (Loại kỹ pháp) | Đối thoại, cảm xúc, cảnh vật, nhịp truyện... |
| `Tên kỹ thuật` (Tên kỹ pháp) | Tên kỹ thuật viết |
| `Cảnh áp dụng` (Bối cảnh áp dụng) | Tình huống viết phù hợp |
| `Sai lầm thường gặp` / `Độc điểm` (Ngộ nhận / Độc điểm) | Lỗi sai hay gặp |
| `Ví dụ đúng` (Ví dụ đạt) | Ví dụ minh họa đúng |
| `Ví dụ sai` (Ví dụ tránh) | Ví dụ minh họa sai |

### `Môtíp-tình-tiết.csv` (Môtíp & Tình tiết)

| Tên cột | Giải thích |
|---|---|
| `Tên tình tiết` | Tên môtíp quen thuộc |
| `Dọn đường` (Dọn đường trước) | Phần lót nền bắt buộc trước khi kích hoạt |
| `Điểm sảng cốt lõi` | Điểm sảng chính của tình tiết này |
| `Thiết kế bước ngoặt` | Điểm đảo chiều then chốt |
| `Biến thể phá sáo lộ` | Cách biến tấu mới lạ |

### `Nhân-vật-và-quan-hệ.csv` (Thiết lập nhân vật & Quan hệ)

| Tên cột | Giải thích |
|---|---|
| `Loại nhân vật` (Kiểu nhân vật) | Tên khuôn mẫu thiết lập nhân vật |
| `Động cơ cốt lõi` | Mục tiêu gốc thúc đẩy hành động |
| `Logic hành vi` | Quy luật hành xử nhất quán |
| `Mô thức tương tác` (Kiểu tương tác) | Cách tương tác đặc trưng với nhân vật khác |
| `Cách viết cần tránh` / `Độc điểm` (Kiêng kỵ) | Cách viết dễ làm nhân vật mất não hoặc sáo rỗng |

### `Điểm-sảng-và-nhịp-truyện.csv` (Điểm sảng & Nhịp truyện)

| Tên cột | Giải thích |
|---|---|
| `Loại nhịp` (Kiểu nhịp) | Giai đoạn dồn nén, bùng nổ, trả thưởng... |
| `Cách khơi gợi cảm xúc` (Cách điều phối cảm xúc) | Cách dẫn dắt tâm lý độc giả |
| `Lỗi vỡ nhịp thường gặp` / `Độc điểm` (Lỗi vỡ nhịp) | Sai lầm phổ biến làm gãy nhịp truyện |

### `Bàn-tay-vàng-và-thiết-lập.csv` (Bàn tay vàng & Thiết lập)

| Tên cột | Giải thích |
|---|---|
| `Loại thiết lập` | Hệ thống, truyền thừa, huyết mạch, quy tắc thế giới... |
| `Ranh giới kiểm soát chỉ số` (Giới hạn kiểm soát chỉ số) | Trần sức mạnh, hồi chiêu, cái giá, điều kiện giới hạn |
| `Cách tương tác với cốt truyện` | Cách bàn tay vàng thúc đẩy xung đột, tiến trình và trưởng thành |

### `Suy-luận-thể-loại-và-tông-truyện.csv` (Suy luận thể loại & Tông truyện)

| Tên cột | Giải thích |
|---|---|
| `Thể loại/Dòng truyện` (Thể loại / Dòng truyện) | Đầu vào định tuyến, thường dùng `platform_tag` hoặc tên gọi quen thuộc |
| `canonical_genre` | Thuộc 1 trong 15 thể loại chuẩn (`canonical_genre`), hoặc `Tất cả` cho tuyến chung |
| `Tên gọi khác` (Tên gọi khác của thể loại) | Biệt danh và tiếng lóng tác giả có thể nhập |
| `Tông truyện cốt lõi` | Tông giọng tham chiếu cho `MASTER_SETTING` |
| `Chiến lược nhịp` | Nhịp độ tham chiếu cho `MASTER_SETTING` |
| `Bảng tra cơ bản` (Bảng truy vấn nền gợi ý) | Danh sách bảng CSV dùng khi `story-system` tạo `base_context` |
| `Bảng tra động` (Bảng truy vấn động gợi ý) | Danh sách bảng CSV dùng khi `story-system` tạo `dynamic_context` theo chương |
| `Từ khóa mặc định` (Từ khóa truy vấn mặc định) | Từ khóa mở rộng cho BM25 sau khi khớp định tuyến |

### `Quy-tắc-phán-quyết.csv` (Quy tắc phán quyết)

| Tên cột | Giải thích |
|---|---|
| `Thể loại` | 1 trong 15 thể loại chuẩn (`canonical_genre`) |
| `Ưu tiên văn phong` | Thứ tự ưu tiên văn phong trong cùng thể loại |
| `Ưu tiên điểm sảng` | Thứ tự ưu tiên điểm sảng trong cùng thể loại |
| `Chiến lược nhịp mặc định` | Nhịp mặc định ghi vào `CHAPTER_BRIEF` |
| `Trọng số độc điểm` | Căn cứ sắp xếp thứ tự `anti_patterns` |
| `Phân xử xung đột` (Phán quyết xung đột) | Căn cứ xếp hạng khi nhiều bảng cùng khớp kết quả |
| `Tầng chèn contract` (Tầng nạp contract) | Vị trí đích trong Story Contract |
| `Anti-pattern` (Phản mẫu / Anti-pattern) | Các mẫu cấm theo thể loại, gộp vào `anti_patterns` |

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

## Bảng giá trị enum của `Thể loại áp dụng`

Cột `Thể loại áp dụng` chỉ được điền 15 giá trị chuẩn (`canonical_genre`) dưới đây hoặc `Tất cả`:

```
Đô thị      Huyền huyễn    Tiên hiệp      Kỳ huyễn          Khoa huyễn
Lịch sử     Huyền nghi      Trò chơi       Ngôn tình cổ đại  Ngôn tình hiện đại
Ngôn tình kỳ ảo  Niên đại        Điền văn       Xuyên nhanh       Đồng nhân
```

Hệ thống thể loại 2 tầng đầy đủ (ánh xạ `canonical_genre` + `platform_tag` của Cà Chua / Tomato Novel) xem tại `genre-canonical.md`.

**Cấm** điền vào cột `Thể loại áp dụng`:

- Tên tiểu mục nền tảng (ví dụ `Đô thị đời thường`, `Chiến thần ở rể`): đây là `platform_tag`, chỉ dùng ở bảng định tuyến.
- Tên môtíp (ví dụ `Dòng từ hôn`, `Dòng hệ thống`): nhóm này nằm trong `Môtíp-tình-tiết.csv`.
- Nhãn tông truyện / loại cảnh / hình thức (ví dụ `Truyện sảng`, `Hành động`, `Truyện ngắn`): không thuộc hệ thống phân loại thể loại.

## Cách truy vấn

Dùng script `reference_search.py` để truy vấn (trên Windows luôn chạy bằng `py -X utf8`):

```bash
py -X utf8 reference_search.py --skill write --query "đặt tên nhân vật" --genre "Huyền huyễn"
py -X utf8 reference_search.py --skill write --table Quy-tắc-đặt-tên --query "đặt tên thế nào" --genre "Huyền huyễn"
py -X utf8 reference_search.py --skill write --table Kỹ-thuật-viết --query "miêu tả cảm xúc tâm lý"
```
