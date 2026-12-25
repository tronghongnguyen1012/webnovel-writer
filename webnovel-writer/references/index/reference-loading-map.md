# Bản đồ nạp Reference (Reference Loading Map)

> Tài liệu này ghi nhận quan hệ tiêu thụ reference thực tế của `skills/*/SKILL.md` hiện tại.
> Phạm vi ghi nhận: chỉ đăng ký các tệp `md`/`template` mà skill yêu cầu đọc trực tiếp, cùng các tệp CSV được gọi gián tiếp qua `reference_search.py` hoặc `story-system`.
> Không đăng ký việc đọc dữ liệu dự án thông thường như `.webnovel/state.json`, `Thiết-lập/*.md`, `Dàn-ý/*.md`, `index.db`.

---

## Các tệp `md`/`template` được `Read` trực tiếp

> **Cách đọc**: **Theo đoạn** = dùng `Grep` khớp `^#{1,4} ` để định vị dòng neo tiêu đề thực tế trước, rồi dùng `Read` với `offset/limit` để lấy đúng đoạn cần dùng (áp dụng cho 7 tệp lớn trọng điểm, neo cụ thể xem cột cuối); **Toàn văn** = đọc trọn vẹn tệp ngắn. Neo tiêu đề phải dùng đúng nguyên văn tiêu đề thực trong tệp, không tự viết tắt. Nguồn kiểm toán tệp trọng điểm và neo xem `docs/architecture/phase0-slimming-and-read-audit-2026-06-06.md` §A.1.

| Skill | Giai đoạn | Điều kiện kích hoạt | Reference | Cách đọc | Neo đoạn (khớp đúng tiêu đề thực khi đọc theo đoạn) |
|---|---|---|---|---|---|
| `webnovel-init` | Step 1 | always | `skills/webnovel-init/references/system-data-flow.md` | Toàn văn | — |
| `webnovel-init` | Step 1 | always | `skills/webnovel-init/references/genre-tropes.md` | Theo đoạn | Đoạn thể loại hiện tại |
| `webnovel-init` | Thu thập điểm bán / thể loại | always | `references/genre-profiles.md` | Theo đoạn | Mục `### 2.x` của `genre` hiện tại; bổ sung `## I. Giải thích các trường Profile` khi cần |
| `webnovel-init` | Step 2 | Nhân vật bị phẳng | `skills/webnovel-init/references/worldbuilding/character-design.md` | Toàn văn | — |
| `webnovel-init` | Step 4 | always | `skills/webnovel-init/references/worldbuilding/faction-systems.md` | Theo đoạn | Tiểu mục phù hợp với thế giới quan hiện tại |
| `webnovel-init` | Step 4 | Liên quan tu tiên / huyền huyễn / cao võ / dị năng | `skills/webnovel-init/references/worldbuilding/power-systems.md` | Theo đoạn | Tiểu mục tương ứng với hệ thống sức mạnh |
| `webnovel-init` | Step 4 | always | `skills/webnovel-init/references/worldbuilding/world-rules.md` | Toàn văn | — |
| `webnovel-init` | Step 5 | always | `skills/webnovel-init/references/creativity/creativity-constraints.md` | Theo đoạn | Thu thập đọc `## I. Schema gói ý tưởng (Idea Package)` / `## VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)` / `## VIII. Hệ thống chấm điểm (Scoring System)`; hiển thị chấm điểm đọc `### 8.1 Chấm điểm 5 chiều` |
| `webnovel-init` | Step 5 | always | `skills/webnovel-init/references/creativity/selling-points.md` | Theo đoạn | Khung `## 9. Mẫu định vị điểm bán cốt lõi`; bổ sung `### 1.3 Công thức vàng cho điểm bán cốt lõi` / `## 7. Danh sách kiểm tra thực chiến` khi cần |
| `webnovel-init` | Step 5 | Thể loại kết hợp | `skills/webnovel-init/references/creativity/creative-combination.md` | Theo đoạn | Tiểu mục tương ứng trục kết hợp hiện tại |
| `webnovel-init` | Step 5 | Bị bí ý tưởng | `skills/webnovel-init/references/creativity/inspiration-collection.md` | Theo đoạn | Tiểu mục thu thập cần dùng |
| `webnovel-init` | Step 5 | Khớp ánh xạ thể loại | `skills/webnovel-init/references/creativity/anti-trope-*.md` | Theo đoạn | Mục phá sáo lộ tương ứng |
| `webnovel-init` | Step 6 | always | `skills/webnovel-init/references/worldbuilding/setting-consistency.md` | Theo đoạn | Tiểu mục kiểm tra tính nhất quán |
| `webnovel-plan` | Step 4 | always | `templates/output/Dàn-ý-Quyển-Bảng-tiết-tấu.md` | Toàn văn | — |
| `webnovel-plan` | Step 5 | always | `templates/output/Dàn-ý-Quyển-Dòng-thời-gian.md` | Toàn văn | — |
| `webnovel-plan` | Step 6 | always | `references/genre-profiles.md` | Theo đoạn | Mục `### 2.x` của `genre` hiện tại; bổ sung `## I. Giải thích các trường Profile` khi cần |
| `webnovel-plan` | Step 6 | always | `references/shared/strand-weave-pattern.md` | Toàn văn | — |
| `webnovel-plan` | Tách dàn ý chương | always | `references/outlining/plot-signal-vs-spoiler.md` | Toàn văn | — |
| `webnovel-plan` | Step 6 | Cần thiết kế điểm sảng | `references/shared/cool-points-guide.md` | Theo đoạn | Đoạn chiều kích điểm sảng cần thiết; phần tương thích thể loại lấy `## IX. Tương thích thể loại` |
| `webnovel-plan` | Step 6/7 | Cần thiết kế xung đột | `skills/webnovel-plan/references/outlining/conflict-design.md` | Theo đoạn | Tiểu mục loại xung đột tương ứng |
| `webnovel-plan` | Step 7 | Cần phân tích sức hút đọc tiếp | `references/reading-power-taxonomy.md` | Theo đoạn | Đọc theo nhu cầu `## I. Phân loại móc câu (Hook Types)` / `## II. Mẫu điểm sảng (Cool-Point Patterns)` / `## III. Thỏa mãn tức thời / Vi trả thưởng (Micro-Payoff)` |
| `webnovel-plan` | Step 7 | Cần chi tiết hóa dàn ý chương | `skills/webnovel-plan/references/outlining/chapter-planning.md` | Theo đoạn | `## 10. Quy chuẩn nút cấu trúc (CBN/CPNs/CEN)`; khi cần mẫu bổ sung mục `## 7.` trong tệp |
| `webnovel-plan` | Step 6/7 | Nhịp điệu thể loại đặc thù | `skills/webnovel-plan/references/outlining/genre-volume-pacing.md` | Toàn văn | — |
| `webnovel-write` | Step 4 | always | `skills/webnovel-write/references/polish-guide.md` | Theo đoạn | Luồng chính `## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)`; kiểm tra cuối Anti-AI `## 2A. Chi tiết kiểm tra Anti-AI (tương ứng bước 3 trong thứ tự thực hiện)` / `## Phase 1 bổ sung: Quy chuẩn Anti-AI (7 tầng, nguyên bản)` |
| `webnovel-write` | Step 4 | always | `skills/webnovel-write/references/writing/typesetting.md` | Toàn văn | — |
| `webnovel-write` | Step 4 | always | `skills/webnovel-write/references/style-adapter.md` | Toàn văn | — |
| `webnovel-review` | Step 2 | always | `references/shared/core-constraints.md` | Toàn văn | — |
| `webnovel-review` | Step 2 | always | `references/review-schema.md` | Toàn văn | — |
| `webnovel-review` | Step 2 | Thẩm định có liên quan điểm sảng hoặc móc câu | `references/shared/cool-points-guide.md` | Theo đoạn | Đoạn chiều kích điểm sảng cần thiết; phần tương thích thể loại lấy `## IX. Tương thích thể loại` |
| `webnovel-review` | Step 2 | Thẩm định có liên quan đan xen đa tuyến | `references/shared/strand-weave-pattern.md` | Toàn văn | — |
| `webnovel-review` | Step 6 | `blocking issue` cần người dùng quyết định | `references/review/blocking-override-guidelines.md` | Toàn văn | — |
| `webnovel-query` | Sau khi nhận diện truy vấn | Mọi truy vấn | `skills/webnovel-query/references/system-data-flow.md` | Theo đoạn | Lấy tiểu mục thứ tự ưu tiên nguồn dữ liệu theo loại truy vấn |
| `webnovel-query` | Sau khi nhận diện truy vấn | Phân tích phục bút | `skills/webnovel-query/references/advanced/foreshadowing.md` | Toàn văn | — |
| `webnovel-query` | Sau khi nhận diện truy vấn | Phân tích nhịp truyện | `references/shared/strand-weave-pattern.md` | Toàn văn | — |
| `webnovel-query` | Sau khi nhận diện truy vấn | Truy vấn định dạng | `skills/webnovel-query/references/tag-specification.md` | Toàn văn | — |

> Bảy tệp lớn trọng điểm (`references/genre-profiles.md`, `skills/webnovel-init/references/creativity/selling-points.md`, `references/reading-power-taxonomy.md`, `skills/webnovel-plan/references/outlining/chapter-planning.md`, `skills/webnovel-init/references/creativity/creativity-constraints.md`, `skills/webnovel-write/references/polish-guide.md`, `references/shared/cool-points-guide.md`) luôn đọc theo đoạn để tránh mỗi lượt `init`/`plan`/`write` nuốt trọn toàn tệp; các tệp ngắn giữ nguyên cách đọc toàn văn.

## Truy vấn CSV: gọi trực tiếp `reference_search.py`

| Skill | Giai đoạn | Điều kiện kích hoạt | Lệnh gọi thực tế |
|---|---|---|---|
| `webnovel-init` | Thiết lập nhân vật / tên truyện / thế lực | Tác giả bắt đầu đặt tên | `--skill init --table Quy-tắc-đặt-tên --query "{đối tượng đặt tên} {thể loại}" --genre "{thể loại}"` |
| `webnovel-plan` | Lập kế hoạch cấp quyển | always | `--skill plan --table Cách-viết-cảnh --query "cấu trúc cấp quyển, chức năng tự sự"` |
| `webnovel-plan` | Lập kế hoạch cấp quyển | Cần thiết kế điểm sảng / xung đột | `--skill plan --table Điểm-sảng-và-nhịp-truyện --query "{xung đột cốt lõi cấp quyển}" --genre "${GENRE}"` |
| `webnovel-plan` | Lập kế hoạch cấp quyển | Cần mẫu tình tiết | `--skill plan --table Môtíp-tình-tiết --query "{xung đột cốt lõi cấp quyển}" --genre "${GENRE}"` |
| `webnovel-plan` | Tách dàn ý chương | Xuất hiện nhân vật mới | `--skill plan --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre "{thể loại}"` |
| `webnovel-write` | Step 2 | Nhân vật mới xuất hiện lần đầu | `--skill write --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre "{thể loại}"` |
| `webnovel-write` | Step 2 | Cảnh chiến đấu / đối đầu | `--skill write --table Cách-viết-cảnh --query "tả cảnh chiến đấu" --genre "{thể loại}"` |
| `webnovel-write` | Step 2 | Đối thoại nhiều nhân vật | `--skill write --table Kỹ-thuật-viết --query "giọng thoại riêng, phân biệt khẩu khí" --genre "{thể loại}"` |
| `webnovel-write` | Step 2 | Miêu tả cảm xúc / tâm lý | `--skill write --table Kỹ-thuật-viết --query "miêu tả cảm xúc, tâm lý" --genre "{thể loại}"` |
| `webnovel-write` | Step 2 | Tình tiết tần suất cao | `--skill write --table Cách-viết-cảnh --query "{loại tình tiết}" --genre "{thể loại}"` |

## Truy vấn CSV: tiêu thụ gián tiếp qua `story-system`

| Skill đầu vào | Giai đoạn | Điều kiện kích hoạt | Cách tiêu thụ gián tiếp |
|---|---|---|---|
| `webnovel-init` | Khởi tạo Story System | Sau khi `init` xong, chạy `story-system "${GENRE}" --genre "${GENRE}" --persist --format json` | Định tuyến qua `Suy-luận-thể-loại-và-tông-truyện.csv`; truy vấn bảng nền và bảng động theo `Bảng tra cơ bản` / `Bảng tra động` của dòng khớp; nạp phán quyết phong cách / nhịp truyện / độc điểm từ `Quy-tắc-phán-quyết.csv` |
| `webnovel-plan` | Làm mới `runtime contract` | Khi quy hoạch đi xuống từng chương cụ thể: `--persist --emit-runtime-contracts --chapter {chapter_num}` | Giống trên, đồng thời `RuntimeContractBuilder` sinh các contract cấp `volume` / `chapter` / `review` |
| `webnovel-write` | Giai đoạn chuẩn bị | Trước khi viết: `--persist --emit-runtime-contracts --chapter {chapter_num}` | Giống trên; `chapter_focus` trong `chapter_{NNN}.json` chỉ làm tham chiếu truy vấn CSV, mục tiêu chương vẫn lấy theo dàn ý chương |
| `webnovel-review` | Step 1 | Bổ sung khi chương mục tiêu thiếu `runtime contract` | Giống trên; `review` ưu tiên đối chiếu `.story-system/reviews/chapter_{NNN}.review.json` và bản `accepted commit` mới nhất |

Luồng dữ liệu thực tế của `StorySystemEngine`:

| Bước | Nguồn dữ liệu | Mô tả |
|---|---|---|
| `_route()` | `Suy-luận-thể-loại-và-tông-truyện.csv` | Chọn tuyến dựa trên `query`, `genre` tường minh, biệt danh thể loại và `canonical_genre` |
| `_collect_tables()` | Bảng nền / bảng động do dòng định tuyến gợi ý | Bên trong gọi `reference_search.search()` với `skill="write"`, nên các dòng tri thức trong bảng gợi ý phải mở quyền hiển thị cho `write` |
| `_load_reasoning()` | `Quy-tắc-phán-quyết.csv` | Đọc ưu tiên văn phong, chiến lược nhịp mặc định, trọng số độc điểm và thứ tự phán quyết xung đột theo `canonical_genre` |
| `_apply_reasoning()` | Kết quả bảng nền / bảng động + quy tắc phán quyết | Gắn độ ưu tiên cho kết quả, quyết định thứ tự nạp vào contract |
| `_rank_anti_patterns()` | Độc điểm định tuyến + độc điểm bảng gợi ý + phản mẫu phán quyết | Gộp và xếp hạng vào `anti_patterns.json` |

## Các Skill không có reference độc lập

| Skill | Mô tả |
|---|---|
| `webnovel-dashboard` | Quy trình khởi chạy bảng điều khiển chỉ đọc, không nạp reference độc lập; các endpoint kiểm tra cốt lõi là `/api/story-runtime/health` và `/api/preflight` |
| `webnovel-learn` | Chỉ đọc `state` rồi ghi nối tiếp vào `.webnovel/project_memory.json`, không nạp reference độc lập hay CSV |

## Các mục hiện không được gọi trực tiếp

Các tệp dưới đây hiện có trong kho nhưng chưa được `SKILL.md` yêu cầu nạp trực tiếp; trừ khi quy trình skill bổ sung điều kiện kích hoạt về sau, chưa đưa vào bản đồ nạp trực tiếp:

| Tệp | Hiện trạng |
|---|---|
| `skills/webnovel-write/references/style-variants.md` | Chưa nạp trực tiếp trong luồng `write` hiện tại |
| `skills/webnovel-write/references/writing/combat-scenes.md` | Đã thu gọn thành stub, nội dung chính chuyển sang CSV `Cách-viết-cảnh` |
| `skills/webnovel-write/references/writing/dialogue-writing.md` | Đã thu gọn thành stub, nội dung chính chuyển sang CSV `Kỹ-thuật-viết` |
| `skills/webnovel-write/references/writing/emotion-psychology.md` | Đã thu gọn thành stub, nội dung chính chuyển sang CSV `Kỹ-thuật-viết` |
| `skills/webnovel-write/references/writing/scene-description.md` | Đã thu gọn thành stub, nội dung chính chuyển sang CSV `Kỹ-thuật-viết` |
| `skills/webnovel-write/references/writing/desire-description.md` | Bảo lưu nguyên văn; CSV chưa phủ hết chi tiết miêu tả dục vọng, hiện chưa được `SKILL.md` nạp trực tiếp |
| `skills/webnovel-write/references/writing/genre-hook-payoff-library.md` | Bảo lưu nguyên văn; CSV mới phủ một phần mục móc câu/trả thưởng, hiện chưa được `SKILL.md` nạp trực tiếp |
| `skills/webnovel-review/references/common-mistakes.md` | Chưa nạp trực tiếp trong luồng `review` hiện tại |
| `skills/webnovel-review/references/pacing-control.md` | Chưa nạp trực tiếp trong luồng `review` hiện tại |
