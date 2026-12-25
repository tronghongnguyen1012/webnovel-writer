# Kiểm tra Phase 0: Danh sách rút gọn và cách đọc (2026-06-06)

> Kiểm tra chỉ đọc + đo thật. Tệp này chỉ "ghi kết luận theo dõi được", không sửa tệp skill / agent / reference / test nào.
> Mục đích: đưa bốn tiêu chí cắt giảm ở mục 4, bảng trách nhiệm §4.2, cách đọc §6.2 của `context-minimal-writing-flow-plan-2026-06-05.md` (dưới đây gọi là Plan) thành danh sách thao tác để các Phase rút gọn làm theo ngay.
> Không thuật lại Plan, chỉ đưa dòng thực thi được dạng "tệp → cách đọc / nơi thuộc về / Task xử lý".
>
> Thư mục làm việc (gốc git repo = worktree): `D:/wk/novel skill/webnovel-writer/.worktrees/context-minimal-flow`
> Thư mục plugin (lồng bên trong): thư mục con `webnovel-writer/` dưới gốc repo. Mọi đường dẫn trong bảng dưới đều tính từ thư mục plugin.
> Cột số dòng là số đo thật bằng `wc -l` (2026-06-06, Bash trên máy), không dùng lại con số điền sẵn nào của Plan.

---

## Cách dùng

- **Section A** bao phủ toàn bộ mục "md được Read trực tiếp" của reference-loading-map ở Plan §6.2.1, định cách đọc cho từng mục; Phase 4 (Task #13/#14) theo đó đổi cách đọc, dọn tệp chết.
- **Section B** bao phủ 8 Skill + 4 Agent, theo bảng trách nhiệm §4.2 nêu điểm cần giữ và mục có thể nén; Phase 1–5 (Task #5–#16) rút gọn theo đó.
- Cách đọc chia bốn loại (tiêu chí bốn + §6.2.2): **đọc toàn văn** / **đọc theo vùng** / **đọc bằng tìm kiếm** (CSV, liệt kê riêng ở A.3) / **không đọc** (ứng viên dọn dẹp).
- Cột neo đọc theo vùng ghi **nguyên văn tiêu đề thật trong tệp** (đã Grep `^#{1,4} ` để xác minh). Neo trong nội dung Plan viết tắt (bỏ dấu chấm sau số thứ tự, rút ngắn tiêu đề), **không trùng từng chữ** với tiêu đề thật; khi đọc theo vùng phải khớp theo neo thật ở bảng này, không thì `Grep ^## I ` sẽ không khớp `## I. `. Khác biệt xem A.5 "Kiểm tra neo và FLAG".

---

## Section A — Rà cách đọc (từng "md được Read trực tiếp")

Số dòng = đo thật. "Task xử lý": tệp lớn hồng tâm đọc theo vùng = #13; dọn tệp chết = #14; còn lại "khi cần / toàn văn" đi theo Task rút gọn của Skill tiêu dùng nó (xem Section B), bản thân cách đọc không chiếm Task riêng, nhưng khi Phase 4 đăng ký loading-map thì ghi vào cùng (#13).

### A.1 Bảy tệp lớn hồng tâm (đọc theo vùng → Task #13)

Các md lớn `always` / kích hoạt thường xuyên, là chi phí thường trú mà init / plan / write lần nào chạy cũng phải nuốt. Neo đã Grep xác minh từng cái là có thật.

| Tệp | Số dòng đo thật | Cách đọc | Vùng: neo tiêu đề ổn định thật (nguyên văn) | Task xử lý |
|---|---|---|---|---|
| `references/genre-profiles.md` | 696 | Đọc theo vùng | **Một** đoạn `### 2.x` của genre hiện tại (`### 2.1`…`### 2.13`, 13 thể loại, mỗi thể loại khoảng 44 dòng); khi cần thêm `## I. Giải thích các trường Profile`. Một truyện chỉ dùng 1 thể loại → tiết kiệm khoảng 90% | #13 |
| `skills/webnovel-init/references/creativity/selling-points.md` | 687 | Đọc theo vùng | `## 9. Mẫu định vị điểm bán cốt lõi` (khung); khi cần thêm `### 1.3 Công thức vàng cho điểm bán cốt lõi`, `## 7. Danh sách kiểm tra thực chiến` | #13 |
| `references/reading-power-taxonomy.md` | 361 | Đọc theo vùng | Khi cần lấy `## I. Phân loại móc câu` / `## II. Mẫu điểm sảng` / `## III. Thỏa mãn tức thời / Vi trả thưởng` | #13 |
| `skills/webnovel-plan/references/outlining/chapter-planning.md` | 322 | Đọc theo vùng | `## 10. Quy chuẩn nút cấu trúc (CBN/CPNs/CEN)` (L299, tới cuối tệp); cần mẫu thì thêm `## 7. Mẫu lập kế hoạch chương` | #13 |
| `skills/webnovel-init/references/creativity/creativity-constraints.md` | 327 | Đọc theo vùng | Hiện điểm số lấy `### 8.1 Chấm điểm 5 chiều` (L262, khoảng 10 dòng); thu thập sáng tạo đọc `## I. Schema gói ý tưởng (Idea Package)` / `## VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)` / `## VIII. Hệ thống chấm điểm (Scoring System)` | #13 |
| `skills/webnovel-write/references/polish-guide.md` | 351 | Đọc theo vùng | Đường chính `## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)`; kho từ Anti-AI là vùng riêng `## Phase 1 bổ sung: Quy chuẩn Anti-AI` ở L98 (còn có `## 2A. Chi tiết kiểm tra Anti-AI`). **Không được tách thành mục đưa vào CSV (ranh giới cứng của csv/README)** | #13 |
| `references/shared/cool-points-guide.md` | 313 | Đọc theo vùng | Đoạn chiều điểm sảng cần dùng; thích ứng thể loại lấy thể loại tương ứng dưới `## IX. Tương thích thể loại` (L194) | #13 |

> Thao tác đọc theo vùng: `Grep` xuất content khớp `^#{1,4} ` để lấy số dòng neo, rồi `Read` offset/limit lấy đoạn. Cả hai là công cụ có sẵn của Claude Code, không phụ thuộc nền tảng.

### A.2 Các "md được Read trực tiếp" còn lại (toàn văn / theo vùng / không đọc)

Tiêu chí: ≤ ~150 dòng và cần hiểu tổng thể → đọc toàn văn; rõ ràng lớn mà chỉ lấy một mục, và Plan ghi kích hoạt "khi cần / cần X" → đọc theo vùng; hiện không gọi trực tiếp → không đọc.

| Tệp | Số dòng đo thật | Cách đọc | Vùng: neo thật (nếu đọc theo vùng) | Task xử lý |
|---|---|---|---|---|
| **webnovel-init** | | | | |
| `skills/webnovel-init/references/system-data-flow.md` | 43 | Đọc toàn văn | — | #10 |
| `skills/webnovel-init/references/genre-tropes.md` | 183 | Đọc theo vùng | Đoạn thể loại hiện tại (kho môtíp thể loại, lấy mục theo genre) | #10 |
| `skills/webnovel-init/references/worldbuilding/world-rules.md` | 86 | Đọc toàn văn | — | #10 |
| `skills/webnovel-init/references/worldbuilding/faction-systems.md` | 179 | Đọc theo vùng (khi cần) | Kích hoạt always nhưng hơi dài; lấy mục mà thế giới quan hiện tại cần | #10 |
| `skills/webnovel-init/references/worldbuilding/power-systems.md` | 160 | Đọc theo vùng (khi cần) | Chỉ kích hoạt với mục liên quan "hệ thống sức mạnh"; lấy mục tương ứng | #10 |
| `skills/webnovel-init/references/worldbuilding/character-design.md` | 111 | Đọc toàn văn | — | #10 |
| `skills/webnovel-init/references/worldbuilding/setting-consistency.md` | 215 | Đọc theo vùng | Kích hoạt always nhưng hơi dài; lấy mục kiểm tra nhất quán | #10 |
| `skills/webnovel-init/references/creativity/creative-combination.md` | 510 | Đọc theo vùng | **Không thuộc 7 hồng tâm nhưng 510 dòng**: chỉ kích hoạt khi "cần kết hợp sáng tạo", lấy mục theo trục phối hiện tại, cấm toàn văn | #10 |
| `skills/webnovel-init/references/creativity/inspiration-collection.md` | 298 | Đọc theo vùng | Chỉ kích hoạt ở Step1.5 hỏi nguồn cảm hứng; lấy mục thu thập cần dùng | #10 |
| `skills/webnovel-init/references/creativity/anti-trope-game.md` | 170 | Đọc theo vùng (khi cần) | Chỉ thể loại game + kích hoạt "cần phản khuôn sáo"; lấy mục phản khuôn sáo tương ứng | #10 |
| `skills/webnovel-init/references/creativity/anti-trope-rules-mystery.md` | 214 | Đọc theo vùng (khi cần) | Chỉ kích hoạt với thể loại rules-mystery | #10 |
| `skills/webnovel-init/references/creativity/anti-trope-urban.md` | 169 | Đọc theo vùng (khi cần) | Chỉ kích hoạt với thể loại urban | #10 |
| `skills/webnovel-init/references/creativity/anti-trope-xianxia.md` | 159 | Đọc theo vùng (khi cần) | Chỉ kích hoạt với thể loại xianxia | #10 |
| **webnovel-plan** | | | | |
| `templates/output/Dàn-ý-Quyển-Bảng-tiết-tấu.md` | 38 | Đọc toàn văn | — mẫu, phải áp dụng nguyên khối | #11 |
| `templates/output/Dàn-ý-Quyển-Dòng-thời-gian.md` | 51 | Đọc toàn văn | — mẫu, phải áp dụng nguyên khối | #11 |
| `references/shared/strand-weave-pattern.md` | 111 | Đọc toàn văn | — Plan §6.2.2 nêu rõ tệp ngắn giữ đọc toàn văn | #11 |
| `references/outlining/plot-signal-vs-spoiler.md` | 53 | Đọc toàn văn | — | #11 |
| `skills/webnovel-plan/references/outlining/conflict-design.md` | 277 | Đọc theo vùng | Chỉ kích hoạt khi "cần xung đột"; lấy mục loại xung đột tương ứng | #11 |
| `skills/webnovel-plan/references/outlining/genre-volume-pacing.md` | 84 | Đọc toàn văn | — ngắn, nhịp cấp quyển đọc tổng thể | #11 |
| **webnovel-write** | | | | |
| `skills/webnovel-write/references/writing/typesetting.md` | 60 | Đọc toàn văn | — Step4 always, ngắn | #5 |
| `skills/webnovel-write/references/style-adapter.md` | 71 | Đọc toàn văn | — Step4 always, ngắn | #5 |
| **webnovel-review** | | | | |
| `references/shared/core-constraints.md` | 111 | Đọc toàn văn | — luật thép always, phải đọc tổng thể | #8/#12 |
| `references/review-schema.md` | 59 | Đọc toàn văn | — schema, phải đọc tổng thể | #8/#12 |
| `references/review/blocking-override-guidelines.md` | 47 | Đọc toàn văn | — khi cần, ngắn | #12 |
| **webnovel-query** | | | | |
| `skills/webnovel-query/references/system-data-flow.md` | 343 | Đọc theo vùng | Hơi dài, lấy mục thứ tự ưu tiên nguồn dữ liệu theo loại truy vấn | #15 |
| `skills/webnovel-query/references/advanced/foreshadowing.md` | 120 | Đọc toàn văn | — khi cần, truy vấn phục bút đọc tổng thể | #15 |
| `skills/webnovel-query/references/tag-specification.md` | 154 | Đọc toàn văn (ranh giới) | — 154 dòng, quy chuẩn tag phải đọc tổng thể; nếu chứng minh chỉ dùng một đoạn thì hạ xuống đọc theo vùng | #15 |

> `cool-points-guide.md` (313), `strand-weave-pattern.md` (111) được cả plan/review Read trực tiếp: tệp trước đã vào hồng tâm A.1 đọc theo vùng; tệp sau đọc toàn văn, dùng chung một kết luận xuyên Skill.

### A.3 Đọc bằng tìm kiếm (dựa trên CSV, không nằm trong danh sách "Read trực tiếp md", liệt kê riêng)

Plan §6.2.1 nêu rõ tuyến CSV "đã làm đúng, đợt này không làm lại". Ở đây chỉ đăng ký, **không cải tạo**; khi Phase 4 đăng ký loading-map thì giữ nguyên hiện trạng.

| Nguồn dữ liệu | Cách đọc | Lời gọi | Ghi chú |
|---|---|---|---|
| `references/csv/Cách-viết-cảnh.csv` | Đọc bằng tìm kiếm | `reference_search.py --table Cách-viết-cảnh --query ... --genre ...` | write Step2 chiến đấu/đối đầu/tình tiết; tiếp nhận các md đã gỡ như combat-scenes |
| `references/csv/Kỹ-thuật-viết.csv` | Đọc bằng tìm kiếm | `reference_search.py --table Kỹ-thuật-viết --query ...` | write Step2 đối thoại/cảm xúc; tiếp nhận dialogue-writing / emotion-psychology |
| 8 bảng như `references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`, `Quy-tắc-phán-quyết.csv` | Đọc bằng tìm kiếm (gián tiếp) | `_route()` / `_collect_tables()` / `_load_reasoning()` bên trong `story-system` | init/write tiêu dùng gián tiếp qua story-system, đã theo nhu cầu |

> CSV hiện có: `Quy-tắc-phán-quyết / Cách-viết-cảnh / Bàn-tay-vàng-và-thiết-lập / Quy-tắc-đặt-tên / Môtíp-tình-tiết / Nhân-vật-và-quan-hệ / Điểm-sảng-và-nhịp-truyện / Suy-luận-thể-loại-và-tông-truyện / Kỹ-thuật-viết` (9 bảng) + `genre-canonical.md` + `README.md`.

### A.4 Không đọc (ứng viên dọn dẹp ở Phase 4 → Task #14)

"Mục hiện không gọi trực tiếp" của loading-map + các ứng viên chuyển đổi writing/* mà Plan §6.2.3 nêu tên. Tổng khoảng 1402 dòng nội dung chết (đo thật). Xử lý: xác minh CSV bao phủ trước, đã bao phủ thì xóa hoặc giữ vỏ rỗng trỏ tới CSV, chưa bao phủ thì bổ sung CSV trước rồi xử lý.

| Tệp | Số dòng đo thật | Hiện trạng / CSV tiếp nhận | Task xử lý |
|---|---|---|---|
| `skills/webnovel-write/references/writing/combat-scenes.md` | 229 | Kích hoạt chiến đấu đã do `Cách-viết-cảnh.csv` tiếp nhận, không Read trực tiếp | #14 |
| `skills/webnovel-write/references/writing/dialogue-writing.md` | 231 | Kích hoạt đối thoại đã do `Kỹ-thuật-viết.csv` tiếp nhận | #14 |
| `skills/webnovel-write/references/writing/emotion-psychology.md` | 265 | Kích hoạt cảm xúc đã do `Kỹ-thuật-viết.csv` tiếp nhận | #14 |
| `skills/webnovel-write/references/writing/scene-description.md` | 263 | Plan §6.2.3 nêu tên; không nằm trong danh sách Read trực tiếp, xác minh `Cách-viết-cảnh.csv` bao phủ rồi xử lý | #14 |
| `skills/webnovel-write/references/writing/desire-description.md` | 311 | Như trên; xác minh CSV bao phủ rồi xử lý | #14 |
| `skills/webnovel-write/references/writing/genre-hook-payoff-library.md` | 85 | Plan §6.2.3 nêu tên; không nằm trong danh sách Read trực tiếp, xác minh CSV bao phủ rồi xử lý | #14 |
| `skills/webnovel-write/references/style-variants.md` | 38 | Mục không gọi trực tiếp | #14 |
| `skills/webnovel-review/references/common-mistakes.md` | 96 | Mục không gọi trực tiếp | #14 |
| `skills/webnovel-review/references/pacing-control.md` | 129 | Mục không gọi trực tiếp | #14 |

> Ba tệp `scene-description.md` (263), `desire-description.md` (311), `genre-hook-payoff-library.md` (85) **tồn tại và hiện không Read trực tiếp**, theo yêu cầu của Plan đưa vào diện xác minh dọn dẹp.
> Các reference khác tồn tại nhưng đợt này chưa xử lý rõ (không Read trực tiếp, Plan không nêu tên): `skills/webnovel-write/references/anti-ai-guide.md` (74, nội dung đã gộp vào polish-guide §98/§2A, đề nghị #14 xác minh luôn xem đã chết chưa), `skills/webnovel-init/references/init-collection-schema.md` (74, Plan §6.2.4 chỉ định là nguồn sự thật đọc theo vùng của init, **giữ**), `skills/webnovel-init/references/creativity/market-positioning.md` (424, chưa đăng ký Read trực tiếp, đề nghị #14 xác minh), `references/shared/naming-and-voice-gaps.md` (63), `skills/webnovel-plan/references/outlining/outline-structure.md`, `plot-frameworks.md` (chưa đăng ký Read trực tiếp, đề nghị #13/#14 xác minh bên tiêu dùng).

### A.5 Kiểm tra neo và FLAG

Mọi neo của 7 tệp hồng tâm đã Grep `^#{1,4} ` xác minh là **có thật**, không thiếu neo nào. Cần chú ý khác biệt "Plan viết tắt so với tiêu đề thật" (không phải thiếu, mà là quy ước khớp; khi đọc theo vùng phải dùng cột bên phải):

| Tệp | Cách viết trong Plan | Tiêu đề thật (đọc theo vùng phải khớp cái này) |
|---|---|---|
| genre-profiles | "I. Giải thích trường" | `## I. Giải thích các trường Profile` |
| reading-power-taxonomy | "## I Loại móc câu / ## II Mẫu điểm sảng / ## III Vi trả thưởng" | `## I. Phân loại móc câu (Hook Types)` / `## II. Mẫu điểm sảng (Cool-Point Patterns)` / `## III. Thỏa mãn tức thời / Vi trả thưởng (Micro-Payoff)` |
| selling-points | "### 1.3" "## 7" "## 9" | `### 1.3 Công thức vàng cho điểm bán cốt lõi` / `## 7. Danh sách kiểm tra thực chiến` / `## 9. Mẫu định vị điểm bán cốt lõi` |
| chapter-planning | "## 10 …" "## 7" | `## 10. Quy chuẩn nút cấu trúc (CBN/CPNs/CEN)` / `## 7. Mẫu lập kế hoạch chương` |
| creativity-constraints | "### 8.1" "I Schema / VI Ràng buộc cứng / VIII Chấm điểm" | `### 8.1 Chấm điểm 5 chiều` / `## I. Schema gói ý tưởng (Idea Package)` / `## VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)` / `## VIII. Hệ thống chấm điểm (Scoring System)` |
| polish-guide | "## 2 Thứ tự thực hiện" "đoạn kho từ Anti-AI" | `## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)` / `## Phase 1 bổ sung: Quy chuẩn Anti-AI (7 tầng, nguyên bản)` ở L98 (còn có `## 2A. Chi tiết kiểm tra Anti-AI (tương ứng bước 3 trong thứ tự thực hiện)`) |
| cool-points-guide | "## IX Thích ứng thể loại" | `## IX. Tương thích thể loại` |

**FLAG: không thiếu neo nào.** Điểm chú ý duy nhất: neo trong Plan bỏ dấu chấm sau số thứ tự và rút ngắn tiêu đề, `Grep` theo mặt chữ sẽ bỏ sót — đọc theo vùng ở Phase 4 và đăng ký loading-map đều lấy tiêu đề thật ở cột phải bảng này làm chuẩn.

---

## Section B — Nơi thuộc về của từng thành phần (8 Skill + 4 Agent)

Theo bảng trách nhiệm §4.2. Cột "Tầng" ghi hình dạng hợp đồng của agent chính (Skill) / subagent (Agent) / ranh giới runtime. Mỗi ô một câu, chi tiết tham chiếu chéo tới Plan, không thuật lại.

| Thành phần | Tầng | Điểm cần giữ (một câu) | Mục chính có thể nén / hạ xuống (một câu) | Task xử lý |
|---|---|---|---|---|
| `skills/webnovel-write/SKILL.md` (202) | Skill: hình dạng hợp đồng của agent chính | Ba chế độ + chuỗi chuẩn bị + hợp đồng gọi ba Agent + ba cửa gate/commit/postcommit/backup (§3.4, §8.2), thêm `git diff` chỉ đọc trước khi commit (§5.2 B) | Bài hướng dẫn nội bộ của context/reviewer/data, data payload schema, bài trau chuốt dài hạ xuống Agent/reference (§8.3) | #5 |
| `agents/context-agent.md` (181) | subagent | Phiếu nhiệm vụ viết năm đoạn + `memory-contract load-context` + query khi cần + `.story-system` ưu tiên + blocker (§9.1) | Xóa ví dụ dài, lời giải thích suy luận quá chi tiết, giải nghĩa thuật ngữ (§9.1) | #6 |
| `agents/data-agent.md` (120) | subagent (gồm nguồn sự thật schema artifact đầy đủ) | Trường tối thiểu tầng trên cùng/mục con của ba artifact + cấm ghi state/projection (§9.2, §4.3); `tools` có `Write` | Nén lời giải thích payload dài của từng event_type, ví dụ JSON dài, giải thích tên trường cũ (§9.2) | #7 |
| `agents/reviewer.md` (135) | subagent | Năm chiều `dimension_results` (pass cũng ghi) + evidence/fix_hint + JSON nghiêm ngặt, không chấm điểm (§9.3); không cấp `Write`, chỉ trả JSON | Xóa lời tự sự "chuỗi tư duy/ReAct", xóa bài thẩm định quá dài (§9.3, §12.2 nới lỏng test số mục) | #8 |
| `agents/deconstruction-agent.md` (296) | subagent | Định tuyến quick/deep/auto + không ghi tệp + không tạo canon + `init_reference_research`/quality/chống làm bẩn (§9.4, §3.2) | Nén bảng cửa chất lượng dài, schema quá dài, lời giải thích dài theo giai đoạn của phân tích sâu (§9.4) | #9 |
| `skills/webnovel-init/SKILL.md` (402) | Skill: hình dạng hợp đồng của agent chính | Trọn chuỗi §3.2: Step1.5 hỏi cảm hứng, ranh giới gọi deconstruction, không ghi canon trước khi xác nhận, làm sạch root, idea_bank, patch tổng cương, MASTER sau init, kiểm chứng và quay lui (§10.1) | Trường thu thập → đọc theo vùng `init-collection-schema.md`, thu gọn danh sách thể loại, rút bảng CLI dài, sáng tạo/phản khuôn sáo/thế giới quan đọc khi cần (§10.1, §6.2.4) | #10 |
| `skills/webnovel-plan/SKILL.md` (394) | Skill: hình dạng hợp đồng của agent chính | Trọn chuỗi §3.3: placeholder-scan, trạng thái xuyên quyển, mốc nền thiết lập, bảng tiết tấu/dòng thời gian/dàn ý quyển/dàn ý chương theo lô, ghi ngược thiết lập, JSON ghi ngược tổng cương, master-outline-sync, update-state, làm mới hợp đồng bằng CHAPTER_GOAL thật (§10.2) | Chi tiết CBN/CPN/CEN → đọc theo vùng `chapter-planning.md` §10, bảng reference dài đổi sang kích hoạt theo giai đoạn, ví dụ nút hạ xuống (§10.2, §6.2.4) | #11 |
| `skills/webnovel-review/SKILL.md` (170) | Skill: hình dạng hợp đồng của agent chính | Trọn chuỗi §3.5: thiếu hợp đồng thì bổ sung story-system, gọi reviewer, `review-pipeline --save-metrics`, `update-state --add-review`, người dùng phân xử blocking (§10.3) | Phương pháp thẩm định của reviewer / quá trình tra bằng chứng không trình bày trong Skill (§10.3) | #12 |
| `skills/webnovel-query/SKILL.md` (109) | Skill: hình dạng hợp đồng của agent chính (chỉ đọc) | Chỉ đọc + bảo vệ root + thứ tự ưu tiên nguồn dữ liệu (`.story-system`→accepted commit→memory-contract→projection) + giải thích khi hạ cấp (§11.1, §3.6) | Mặc định chạy toàn bộ `load-context` đổi thành dùng công cụ hẹp nhất theo loại truy vấn (entity-state/relationships/query-rules/open-loop) (§11.1) | #15 |
| `skills/webnovel-learn/SKILL.md` (82) | Skill: hình dạng hợp đồng của agent chính | Bảo vệ root + đọc số chương hiện tại + `project-memory add-pattern` + không viết tay JSON (§11.2) | Đã tối giản, gần như không nén được nữa; giữ nguyên (§11.2) | #16 |
| `skills/webnovel-dashboard/SKILL.md` (101) | Skill: hình dạng hợp đồng của agent chính (chỉ đọc) | Ranh giới chỉ đọc + `story-runtime/health` + phân giải root + kiểm tra dist (§11.3) | Không mặc định cài phụ thuộc (thiếu thì nhắc lệnh), kiểm tra nhẹ trước khi khởi động (§11.3) | #16 |
| `skills/webnovel-doctor/SKILL.md` (70) | Skill: hình dạng hợp đồng của agent chính (chỉ đọc) | `project-status` đi trước + `doctor` theo giai đoạn + không sửa/không cài/không khởi động dashboard (§11.4, §3.6) | description trong frontmatter đổi thành câu kích hoạt ngắn gọn (§11.4) | #16 |

> Tầng runtime (các lệnh `webnovel.py`, artifact_validator, write-gate, chapter-commit, projection) chở schema/gate/commit/projection/backup/đẩy trạng thái, không thuộc phạm vi rút gọn prompt đợt này; từng Skill/Agent chỉ giữ "hình dạng lời gọi", kiểm tra để cho runtime (§4.2, ma trận quyền ghi §4.5).
> Ràng buộc Agent một tệp (§4.3): cả 4 Agent đều là một tệp `agents/*.md`, không được thêm `agents/references/*`; schema sản phẩm nằm trong một tệp làm nguồn sự thật duy nhất (data-agent đặc biệt then chốt).

---

## Tóm tắt khối lượng (đo thật)

- 8 Skill tổng **1530 dòng** (write 202 / init 402 / plan 394 / review 170 / query 109 / learn 82 / dashboard 101 / doctor 70); init, plan lớn nhất, là chiến trường chính của §10.
- 4 Agent tổng **732 dòng** (context 181 / data 120 / reviewer 135 / deconstruction 296); deconstruction lớn nhất.
- 7 reference hồng tâm tổng **3057 dòng** (đọc theo vùng xong thì phần thường trú của một truyện giảm mạnh, genre-profiles một thể loại tiết kiệm khoảng 90%).
- Ứng viên dọn dẹp không đọc tổng **khoảng 1402 dòng** (chín ứng viên cốt lõi ở A.4, chờ xác minh CSV bao phủ rồi xử lý).
- Phân bố cách đọc: hồng tâm đọc theo vùng 7; A.2 đọc theo vùng 11; đọc toàn văn 15 (gồm mẫu/schema/luật thép/tệp ngắn); đọc bằng tìm kiếm CSV 3 loại (không cải tạo); không đọc 9 (+ vài mục đề nghị xác minh).
