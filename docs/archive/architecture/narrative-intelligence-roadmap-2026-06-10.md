# Lộ trình nâng cấp trí tuệ tự sự (2026-06-10)

> **Trạng thái (lưu trữ 2026-06-11):** lộ trình này đã được đặc tả story repo v7 hấp thụ, không còn là kế hoạch độc lập. Nơi về của từng mục: M1-1 bị bác (v7 spec §13, chênh lệch thông tin/+ cột có mặt trong dòng thời gian thay cho projection witnesses); M1-2 → chỉ số phái sinh từ lời hứa (§5) + khám câu văn; M1-3 → đưa điều bị bác vào hiến pháp văn phong (§6.1); M1-4 → tóm tắt quyển ở tầng trí nhớ (§4.6); M2-1 → tác vụ khám (§9); M2-2 → thẩm định ba ống kính (§8); M3-1 → quét cơ hội phục bút khi tổng kết quyển (§9); M2-3/M3-2/M3-3 gác lại theo lệnh đóng băng. Điều "cấm tự động hoàn toàn" trong "Danh sách không làm" của bài này đã bị spec 0.5 thu hồi (§8.1), lấy spec làm chuẩn. Xem `docs/architecture/story-repo-spec-2026-06-10.md`.

> Nguồn: rà soát toàn dự án 2026-06-10 + thảo luận kiến trúc "hệ thống AI viết truyện mạng dài kỳ".
> Phụ thuộc đi trước: khởi động lộ trình này sau khi `docs/superpowers/plans/2026-06-10-audit-fix-plan.md` (kế hoạch sửa lỗi) xong Phase 0/1; hai bên sửa cùng một nhóm module, đừng chạy song song.

## Nguyên tắc thiết kế (đồng thuận khi thảo luận)

1. **Trạng thái chia ba tầng**: trạng thái dữ kiện (đã có: event log + projection + contract), trạng thái tự sự (độ căng/chênh lệch thông tin/nhịp điểm sảng — khoảng trống lớn nhất hiện nay), trạng thái văn thể (tật nói/giọng/trôi dạt — khoảng trống thứ hai). Lộ trình này tập trung vào hai tầng sau.
2. **Việc máy kiểm được thì không dùng model**: quy tắc nhịp làm thành "phép đo sau khi viết" thay vì "chỉ dẫn lúc viết"; script tất định đo ra chỉ số, vượt ngưỡng mới trả về.
3. **Nặng script, nhẹ model**: trước mỗi lần gọi model, để mã tất định ép ngữ cảnh xuống nhỏ nhất và chuẩn nhất; chi phí token là ràng buộc cứng của tác giả thật.
4. **Gu của tác giả là tài nguyên duy nhất không tái tạo được**: điểm quyết định có đòn bẩy cao (chốt dàn ý, bước ngoặt cung nhân vật, chôn và thu phục bút) luôn để cho người; hệ thống học từ những lần bị bác thay vì bắt tác giả sửa đi sửa lại.

---

## M1 Gần hạn (làm được ngay sau khi xong kế hoạch sửa lỗi, thuần bổ sung)

### M1-1 Ranh giới hiểu biết của nhân vật (quản lý chênh lệch thông tin)

**Động cơ**: hồi hộp = hiệu của ba tập tác giả đã biết/độc giả đã biết/nhân vật đã biết. Hai loại lỗi kín đáo của AI — lộ bí mật (nhân vật nói ra điều không nên biết) và câu thừa (kể lại cho độc giả thông tin đã biết) — các chiều review hiện có không bắt được.

**Thiết kế**:
- event log đã là nguồn sự thật của sự kiện, thêm trường tùy chọn `witnesses: [entity_id]` cho `story_event_schema` (nhân vật nào có mặt/biết tin). data-agent tiện thể đánh dấu khi trích sự kiện, không đánh dấu thì mặc định "chỉ nhân vật có mặt".
- Thêm projection `knowledge_projection_writer`: cộng dồn "tập sự kiện đã biết" theo từng nhân vật, ghi vào bảng mới `entity_knowledge(entity_id, event_id, learned_chapter)` của `index.db`.
- Giai đoạn prewrite (`write_gates/prewrite.py` hoặc section mới `knowledge_boundaries` của context pack) chèn: top-N sự kiện then chốt mà từng nhân vật có mặt trong chương này **không biết** (lọc theo độ trùng thực thể với dàn ý chương).
- review thêm chiều máy kiểm `info_leak`: quét thực thể và từ khóa sự kiện xuất hiện trong đối thoại/độc thoại nội tâm của chương, so với tập đã biết của nhân vật đang nói, nghi lộ bí mật thì xếp warning (không tự blocking — quan sát tỷ lệ báo nhầm một tháng trước).

**Điểm triển khai**: `story_event_schema.py`, `knowledge_projection_writer.py` mới, đăng ký ở `event_projection_router.py`, section mới của `context_manager.py`, bộ kiểm tra mới của `review_pipeline.py`.
**Nghiệm thu**: dựng dự án test "sự kiện mưu mật mà nhân vật A không có mặt", đối thoại của A nhắc tới sự kiện đó thì review báo info_leak.

### M1-2 Script hóa phép đo nhịp tự sự (lượng hóa sau khi viết, không giảng đạo trước khi viết)

**Động cơ**: mật độ điểm sảng/cường độ móc câu hiện là lời chỉ dẫn trong SKILL, model làm theo có chiết khấu; bảng `chapter_reading_power` đã có dữ liệu hook_type/hook_strength nhưng chưa ai tiêu dùng thành cửa chặn cứng.

**Thiết kế**:
- Thêm `pacing_metrics.py`: nhập số chương, xuất chỉ số tất định — số chương kể từ lần đẩy tuyến chính gần nhất (strand_tracker), số chương kể từ strong hook gần nhất, số sự kiện điểm sảng của chương này (sự kiện loại payoff trong event log), số chương chuyển tiếp liên tục.
- `write_gates/postcommit.py` thêm cửa mềm: N chương liên tiếp (mặc định 3) không có strong hook hoặc tuyến chính đình trệ quá ngưỡng cấu hình → commit vẫn qua nhưng in cảnh báo "nợ nhịp" nổi bật và ghi vào `chase_debt` (bảng đã có, dùng lại).
- `webnovel-review` SKILL đổi "kiểm tra nhịp" từ mục model thẩm định thành: đọc đầu ra pacing_metrics trước, model chỉ giải thích con số, không ước lượng lại.

**Điểm triển khai**: `data_modules/pacing_metrics.py` mới, `write_gates/postcommit.py`, chỉnh Step của review SKILL, PacingPage của dashboard hiển thị thẳng chỉ số này (frontend đã có khung trang).
**Nghiệm thu**: dựng dữ liệu test 4 chương liên tiếp weak hook, postcommit in cảnh báo nợ nhịp.

### M1-3 Tổng quát hóa Override (học quy tắc từ những lần bị bác)

**Động cơ**: tác giả liên tục sửa bỏ cùng một kiểu diễn đạt thì hệ thống phải học được thành quy tắc văn phong, thay vì chờ tới lần thứ tư. Cơ chế override ledger và `project-memory add-pattern` đều đã có, chỉ thiếu mối nối.

**Thiết kế**:
- `override_ledger_service.py` thêm `summarize_recurring(min_count=3)`: gom cụm theo category/target của override, xuất quy tắc ứng viên "cùng loại bị bác ≥3 lần".
- Bước kết của `webnovel-review` SKILL thêm một chỉ thị: gọi lệnh trên, có ứng viên thì hiện cho tác giả "Phát hiện bạn nhiều lần bác X, có cố định thành quy tắc văn phong không?", xác nhận rồi ghi vào patterns của `project_memory.json` (đã có lệnh add-pattern), về sau section preferences của context pack tự mang theo.

**Điểm triển khai**: `override_ledger_service.py`, review SKILL, không có kho lưu trữ mới.
**Nghiệm thu**: sau 3 override cùng loại, `summarize_recurring` trả về mục gom cụm.

### M1-4 Tóm tắt phân tầng (tầng trung gian cấp quyển)

**Động cơ**: giữa recent_summaries (tóm tắt toàn văn 3 chương gần nhất) và story_skeleton (lấy mẫu cách quãng) hiện thiếu "tóm tắt cấp quyển"; viết tới chương 800 thì việc gọi lại cốt truyện ở cự ly trung (50-200 chương trước) phải trông vào may rủi của RAG.

**Thiết kế**:
- Khi kết thúc quyển (update_master_outline hoặc bước tổng kết quyển của plan skill), sinh `.webnovel/summaries/volume_NN.md` (trong 500 chữ: tuyến chính tiến tới đâu, thay đổi quan hệ, danh sách phục bút chưa thu hồi).
- core của `context_manager._build_pack` thêm `volume_summaries`: toàn bộ tóm tắt các quyển trước quyển hiện tại (mỗi quyển 500 chữ, 30 quyển cũng chỉ 1,5 vạn chữ, còn cắt tiếp được theo khoảng cách).

**Điểm triển khai**: bước tổng kết quyển của plan SKILL, `context_manager.py`, không đụng `summary_projection_writer.py` (tóm tắt quyển do quy trình skill tạo, không phải projection).
**Nghiệm thu**: dựng dự án có volume_01.md, context pack xuất hiện section volume_summaries.

---

## M2 Trung hạn (sau khi kiểm chứng M1)

### M2-1 Dấu vân tay văn thể và phát hiện trôi dạt

**Động cơ**: ở quy mô nghìn chương, giọng văn trôi dạt không trị tận gốc được bằng chiến lược ngữ cảnh (tích lũy từng chương, bước nào cũng trong dung sai), chỉ có thể hiệu chỉnh bằng phép đo định kỳ. `style_sampler.py` đã có nền lấy mẫu.

**Thiết kế**:
- `style_sampler` mở rộng lệnh con `fingerprint`: tính cho khoảng chương chỉ định — phân bố độ dài câu (trung bình/phương sai/phân vị), tỷ lệ đối thoại, top-20 từ cửa miệng tần suất cao (nhóm theo nhân vật), phân bố độ dài đoạn, mật độ dấu câu. Kết quả lưu vào bảng mới `style_fingerprints(range_start, range_end, metrics_json)` của `index.db`.
- Mốc nền = chương 1-30 (hoặc "khoảng viết vào tay nhất" do tác giả chỉ định); cứ 50 chương tự so cửa sổ mới nhất với mốc nền, phân kỳ KL/độ lệch phần trăm đơn giản vượt ngưỡng → doctor và dashboard báo động, in mục trôi dạt cụ thể ("độ dài câu trung bình trong thoại của nhân vật chính +40%").
- Bảng từ cửa miệng của nhân vật chính/vai phụ cốt lõi vào section `voice_contract` của context pack (chèn trước khi viết), khi báo động trôi dạt thì tác giả quyết hướng hiệu chỉnh (kéo về hay chấp nhận tiến hóa và cập nhật mốc nền).

**Nghiệm thu**: dựng tay hai lô chương trước sau khác hẳn văn phong, báo cáo fingerprint diff bắt được độ lệch về độ dài câu và từ cửa miệng.

### M2-2 Tách nhân cách thẩm định

**Động cơ**: cùng một model vừa viết vừa thẩm thì chung điểm mù; một reviewer duy nhất chia đều chú ý nghĩa là chiều nào cũng không sâu.

**Thiết kế**:
- reviewer agent đổi thành gọi nhiều lần theo "ống kính" (không tăng số agent, chỉ tham số hóa prompt): `--lens reader` (độc giả đọc chùa mồm độc: chỉ trả lời có sảng không, tới đoạn mấy muốn lướt, có bỏ truyện không), `--lens editor` (cấu trúc và tính thương mại), `--lens fact` (chỉ so dữ kiện, đầu vào là kết quả máy kiểm + contract).
- Quy tắc phán quyết theo ống kính: ống kính fact do kết quả script chủ đạo (model chỉ giải thích); đầu ra ống kính reader không vào blocking, chỉ vào reading_power/đánh dấu rủi ro bỏ truyện; ống kính editor giữ ngữ nghĩa blocking hiện có.
- Quy trình review SKILL đổi thành: máy kiểm → ba ống kính song song → tổng hợp (nêu rõ "văn hay dở" không thuộc trách nhiệm ống kính nào, chống việc gu của model tự củng cố).

**Nghiệm thu**: cùng một chương test, đầu ra ba ống kính phân biệt được (ống kính reader không có thuật ngữ cấu trúc, ống kính editor không có kiểu nói "đoạn này chưa đủ sảng").

### M2-3 Vạch ngân sách chi phí token

**Động cơ**: multi-agent là đổi token lấy tính tất định, chi phí viết trăm vạn chữ sẽ làm nản tác giả thật; việc tái cấu trúc giảm tải context (nhánh refactor/context-minimal-flow) đã lo thu gọn từng lần gọi, còn thiếu góc nhìn tổng lượng.

**Thiết kế**:
- `run_ledger` đã ghi mỗi SubagentRun, mở rộng ghi số ký tự prompt/output (token xấp xỉ); `quality_trend_report` thêm đường cong "chi phí mỗi chương".
- Đặt ngân sách ký tự cho mỗi chương (mục config, mặc định rộng rãi), chương vượt ngân sách thì tô vàng trong báo cáo và liệt kê lần gọi tốn nhất — cho tác giả thấy "tiền tiêu vào đâu", không giới hạn cứng.
- Móc cho thí nghiệm đối chứng: cùng một dàn ý chương chạy `--profile minimal/full` hai mẫu context (TEMPLATE_WEIGHTS đã hỗ trợ nhiều mẫu), điểm review và chi phí cùng vào kho, dùng dữ liệu quyết mẫu mặc định gầy tới mức nào.

**Nghiệm thu**: đầu ra quality_trend_report có cột chi phí mỗi chương và dấu vượt ngân sách.

---

## M3 Thử nghiệm (rủi ro cao lợi ích cao, lập đề tài riêng để kiểm chứng)

### M3-1 Quét cơ hội phục bút đường dài

**Động cơ**: AI không tự nảy ý "chỗ này chôn quả mìn 300 chương sau mới nổ"; hiện phục bút hoàn toàn dựa vào khai báo tường minh trong dàn ý. Đây là câu hỏi mở, ai giải được thì người đó có hào lũy.

**Phác thảo thiết kế**: bước quy hoạch quyển của plan skill thêm "quét cơ hội": đầu vào = danh sách phục bút chưa thu hồi + nút xa trong tổng cương + dàn ý chương của quyển này; để model đề xuất 3-5 ứng viên "quyển này tiện tay chôn, N quyển sau thu hồi" (bắt buộc dẫn một nút xa cụ thể trong tổng cương làm điểm thu hồi, chống lơ lửng), tác giả tích chọn rồi ghi vào plot_threads.foreshadowing (kèm target_chapter). **Người chọn, AI đề xuất**, không tự động hoàn toàn.

**Tiêu chuẩn kiểm chứng**: dùng liên tục hai quyển mà tỷ lệ tác giả chấp nhận ≥1/quyển thì mới đáng giữ; không thì bỏ.

### M3-2 Bộ mô phỏng độc giả (dự đoán điểm bỏ truyện)

**Phác thảo thiết kế**: nối dài ống kính reader (M2-2) — tham số hóa theo chân dung "dân đọc chùa/mọt truyện lâu năm/độc giả nữ tần", v.v., xuất rủi ro bỏ truyện 0-100 và đoạn gây ra cho mỗi chương. Trước mắt chỉ làm trực quan hóa xu hướng (dashboard đã có trang reading-power), tích lũy 100+ chương có người đối chiếu rồi mới quyết có đưa vào cửa chặn không. Định vị rõ: tín hiệu tham khảo, không bao giờ blocking.

### M3-3 Căn điểm review với dữ liệu thật (xa hạn)

Nếu tác giả đăng truyện, lấy dữ liệu đọc tiếp/giữ chân theo chương (nhập CSV tay là được) phân tích tương quan với điểm review, pacing_metrics (mở rộng `quality_trend_report`). Chỉ số nội bộ nào tương quan cao nhất với tỷ lệ giữ chân thật thì tăng trọng số cho nó — để vòng khép kín chất lượng cuối cùng neo vào hành vi độc giả chứ không phải gu của model.

---

## Danh sách không làm (bác rõ ràng, tránh quay lại)

- ❌ Vector hóa toàn văn làm đường chính gọi lại dữ kiện (tương tự ngữ nghĩa ≠ liên quan tự sự; vector chỉ phục vụ tham khảo văn phong/cảnh).
- ❌ Để model tự do chấm "văn hay dở" (gu tự củng cố, cả truyện ngày càng sặc mùi AI).
- ❌ Chế độ viết tự động hoàn toàn không người trông (mất gu tác giả = hệ thống mất nguồn hiệu chuẩn).
- ❌ Thêm agent thường trú mới (4 trách nhiệm hiện có đã rõ; năng lực mới ưu tiên làm thành script hoặc ống kính tham số hóa của agent sẵn có).

## Thứ tự và phụ thuộc của các mốc

```
Kế hoạch sửa lỗi Phase 0/1 ──> M1-1 ranh giới hiểu biết ──> M2-2 nhân cách thẩm định (ống kính fact dùng đầu ra M1-1)
                  ├──> M1-2 đo nhịp ──> M2-3 vạch ngân sách chi phí (dùng chung run_ledger/báo cáo)
                  ├──> M1-3 tổng quát hóa Override
                  └──> M1-4 tóm tắt cấp quyển ──> M2-1 dấu vân tay văn thể (dùng chung hạ tầng lấy mẫu)
M3 đều lập đề tài riêng, bất kỳ mục M2 nào xong là khởi động được
```
