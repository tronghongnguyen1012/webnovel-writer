# Sổ đăng ký khoảng trống Reference (Reference Gap Register)

> Tài liệu này ghi lại trạng thái nền và các khoảng trống đã xác nhận trong đợt tái cấu trúc `skills/references`.
> Nguồn: `docs/archive/superpowers/specs/2026-04-09-skills-restructure-and-reference-gaps.md`

---

## I. Hiện trạng Skills và hướng viết lại

| Skill | Ưu tiên | Vấn đề hiện tại | Vai trò mục tiêu | Reference hiện có | Reference còn thiếu |
|---|---|---|---|---|---|
| `webnovel-write` | P0 | 326 dòng, mạch chính quá nặng, liệt kê `references` dàn trải | Skill điều phối tổng mạch chính: quy trình + cổng kiểm soát + sản phẩm đầu ra + khôi phục | `anti-ai-guide`, `polish-guide`, `style-adapter`, `style-variants`, `writing/*` (6 tệp), `reading-power-taxonomy`, `genre-profiles`, `core-constraints` | `Quy-tắc-đặt-tên.csv`, `Cách-viết-cảnh.csv`, `Kỹ-thuật-viết.csv` |
| `webnovel-review` | P0 | 135 dòng, chuỗi phán quyết `blocking` chưa đủ rõ | Cổng thẩm định độc lập: gọi `reviewer` → báo cáo → xử lý `blocking` | `review-schema`, `core-constraints` | `blocking-override-guidelines` |
| `webnovel-plan` | P0 | 272 dòng, quy tắc thể loại/xung đột/nhịp truyện lẫn vào phần thân | Cổng lập kế hoạch: dàn ý quyển → dòng thời gian → dàn ý chương | *(chưa có reference riêng)* | `plot-signal-vs-spoiler`, `Cách-viết-cảnh.csv` (cấu trúc cấp quyển) |
| `webnovel-init` | P1 | 434 dòng, gần giống mini-spec, trộn lẫn thu thập/chiến lược/ràng buộc | Luồng phỏng vấn khởi tạo và sinh khung dự án | `genre-profiles` | `Quy-tắc-đặt-tên.csv` |
| `webnovel-query` | P1 | 192 dòng, thiên về sổ tay thao tác, lộ quá nhiều lệnh tầng thấp | Skill chuyên truy vấn / phân tích | *(nội tuyến)* | Tạm chưa có nhu cầu cấp thiết |
| `webnovel-dashboard` | P2 | 74 dòng, quá mỏng, thiếu bước kiểm chứng và khôi phục | Skill khởi chạy công cụ Dashboard | *(không có)* | Tạm chưa có nhu cầu cấp thiết |
| `webnovel-learn` | P2 | 45 dòng, quá mỏng, thiếu ranh giới và cơ chế khôi phục | Skill ghi nhận nhẹ | *(không có)* | Tạm chưa có nhu cầu cấp thiết |

## II. Danh sách khoảng trống đã xác nhận

### Reference dạng `md` bổ sung mới

| Reference | Skill chính | Bước / Điều kiện kích hoạt | Loại khoảng trống | Vì sao không nhúng trực tiếp |
|---|---|---|---|---|
| `references/review/blocking-override-guidelines.md` | `webnovel-review` | Step 6 / `blocking issue` cần người dùng quyết định | Bù đắp khuyết điểm | Liên quan tới phân định tình huống được/không được `override`, cần có ví dụ đạt và tránh riêng |
| `references/outlining/plot-signal-vs-spoiler.md` | `webnovel-plan` | Tách dàn ý chương / `always` | Nhắc nhở + Bổ sung tri thức | Tiêu chuẩn phân biệt tín hiệu vs tiết lộ trước (`spoiler`) cần giải thích độc lập, một câu trong skill không đủ bao phủ |
| `references/shared/naming-and-voice-gaps.md` | `webnovel-write` (chính), `init`/`plan` (phụ) | Step 2 / đối thoại nhiều nhân vật, đặt tên nhân vật mới | Bù đắp khuyết điểm | Đồng hóa tên gọi, đồng hóa giọng thoại và trôi ngữ vựng thể loại là các lỗi lặp lại ổn định ở nhiều khâu |

### Kho tri thức CSV bổ sung mới

| Tệp CSV | Nguồn chính | Skill phục vụ | Mô tả |
|---|---|---|---|
| `references/csv/Quy-tắc-đặt-tên.csv` | Tạo mới | `init`, `plan`, `write` | Quy tắc đặt tên và ví dụ đạt/tránh cho nhân vật, địa điểm, thế lực, công pháp, pháp bảo, tên truyện |
| `references/csv/Cách-viết-cảnh.csv` | Chuyển từ `writing/*.md` + tạo mới | `write`, `plan` | Cách viết cảnh chiến đấu, đối thoại, cảm xúc, tình tiết, cấu trúc cấp quyển kèm ví dụ đạt/tránh |
| `references/csv/Kỹ-thuật-viết.csv` | Chuyển từ `writing/*.md` | `write` | Các mục kỹ pháp về giọng thoại, miêu tả cảm xúc, tả cảnh và nhịp truyện |

### Các tệp chuyển từ `md` hiện có sang CSV

| Tệp `md` hiện có | Chuyển sang CSV | Cách xử lý sau khi chuyển |
|---|---|---|
| `writing/combat-scenes.md` (229 dòng) | `Cách-viết-cảnh.csv` (`Loại cảnh=chiến đấu`) | Xóa hoặc giữ vỏ rỗng trỏ về CSV |
| `writing/dialogue-writing.md` (231 dòng) | `Kỹ-thuật-viết.csv` (`Phân loại=đối thoại`) | Tương tự |
| `writing/emotion-psychology.md` (265 dòng) | `Kỹ-thuật-viết.csv` (`Phân loại=cảm xúc`) | Tương tự |
| `writing/scene-description.md` (263 dòng) | `Kỹ-thuật-viết.csv` (`Phân loại=Cảnh vật`) | Tương tự |
| `writing/desire-description.md` (311 dòng) | `Kỹ-thuật-viết.csv` (`Phân loại=cảm xúc`) | Bảo lưu nguyên văn; CSV chưa phủ hết chi tiết miêu tả dục vọng |
| `writing/genre-hook-payoff-library.md` (85 dòng) | `Cách-viết-cảnh.csv` (`Loại cảnh=móc câu/trả thưởng`) | Bảo lưu nguyên văn; CSV mới phủ một phần mục móc câu/trả thưởng |

### Tạm hoãn (chưa đưa vào ngay, bổ sung khi đạt điều kiện kích hoạt)

| Đề xuất ban đầu | Lý do lọc bỏ | Điều kiện khôi phục |
|---|---|---|
| `init/title-patterns-and-anti-patterns.md` | Có thể đặt thành vài dòng trong `Quy-tắc-đặt-tên.csv` | Bổ sung khi CSV chưa phủ đủ và tên truyện bị khuôn mẫu nặng |
| `init/protagonist-flaw-patterns.md` | Năng lực nền của LLM đã xử lý tốt | Bổ sung mục CSV khi thiết kế khuyết điểm bị sáo rỗng |
| `query/entity-alias-resolution.md` | Phân giải biệt danh là logic trong mã nguồn (`entity_linker.py`) | Bổ sung khi lỗi nhập nhằng ngữ nghĩa xuất hiện nhiều |
| `query/foreshadowing-urgency-rules.md` | Sắp xếp mức độ khẩn cấp đã nằm trong `context-agent` | Bổ sung khi phần giải thích đầu ra thiếu ổn định |
| `learn/pattern-taxonomy.md` | Quy tắc phân loại có thể đặt nội tuyến trong skill | Bổ sung CSV khi chất lượng phân loại liên tục thiếu ổn định |

---

## III. Trạng thái hoàn thiện References (2026-04-16)

| Hạng mục | Trạng thái | Mô tả |
|---|---|---|
| `references/review/blocking-override-guidelines.md` | Đã hoàn thành | Đã có tài liệu tham chiếu quyết định `blocking` cho `review` |
| `references/outlining/plot-signal-vs-spoiler.md` | Đã hoàn thành | Đã có tài liệu tham chiếu tách dàn ý chương cho `plan` |
| `references/shared/naming-and-voice-gaps.md` | Đã hoàn thành | Đã có tài liệu bù đắp khuyết điểm đặt tên và giọng thoại |
| `references/README.md` | Đã hoàn thành | Đã thêm bảng chỉ mục tầng cao nhất cho `references` |
| `references/csv/genre-canonical.md` | Đã hoàn thành | Đã chốt ánh xạ 15 `canonical_genre` + `platform_tag` |
| Phân giải thể loại chuẩn trong `reference_search.py` | Đã hoàn thành | Hỗ trợ quy chuẩn hóa `canonical`, `platform_tag` và giá trị cũ (`legacy`) |
| Metadata cấu trúc `CSV_CONFIG` | Đã hoàn thành | Đã bổ sung `prefix`, `required_cols`, `contract_inject` |
| `validate_csv.py` | Đã hoàn thành | Kiểm tra tiêu đề cột, mã số, tiền tố, cột bắt buộc, dấu phân tách, thể loại, độ phủ định tuyến/phán quyết |
| `Suy-luận-thể-loại-và-tông-truyện.csv` | Đã bổ sung dày | Mở rộng từ 8 lên 26 dòng, phủ đủ 15 `canonical_genre` |
| `Quy-tắc-phán-quyết.csv` | Đã bổ sung dày | Mở rộng từ 7 lên 17 dòng, phủ đủ 15 `canonical_genre` |
| Chuyển đổi `Thể loại áp dụng` trong CSV sang `canonical` | Đã hoàn thành | `validate_csv.py` hiện đạt `0 errors / 0 warnings` |

## IV. Khoảng trống tầng tri thức tiếp theo

| Khoảng trống | Ưu tiên | Mô tả |
|---|---|---|
| Mở rộng quy chuẩn đặt tên nữ tần | P1 | Tiếp tục bổ sung khác biệt đặt tên cho cổ ngôn, hiện ngôn, ngọt sủng và giới giải trí trong `Quy-tắc-đặt-tên.csv` |
| Mở rộng cảnh cốt lõi ngôn tình | P1 | Tiếp tục bổ sung cảnh mập mờ, hiểu lầm, trùng phùng, chia tay và truy thê trong `Cách-viết-cảnh.csv` |
| Mở rộng kỹ pháp huyền nghi suy luận | P1 | Tiếp tục bổ sung manh mối, đánh lạc hướng công bằng và lật mở sự thật trong `Kỹ-thuật-viết.csv` và `Môtíp-tình-tiết.csv` |
| Rà soát nội dung `shared md` có thể tách mục | P2 | Nội dung có thể tách dòng trong `cool-points-guide.md` và `naming-and-voice-gaps.md` sẽ chuyển thủ công từng mục khi cần |
