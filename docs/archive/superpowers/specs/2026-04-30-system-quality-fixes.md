# Spec sửa lỗi cấp hệ thống phát hiện khi thử nghiệm Linh Thạch Trang

> Ngày: 2026-04-30
> Phạm vi: vấn đề ở tầng hệ thống webnovel-writer (không liên quan năng lực mô hình LLM)
> Cơ sở thử nghiệm: DeepSeek v4pro chạy hết init / plan / write chương 1-2 + thẩm định trên `D:\wk\xiaoshuo\Linh-Thạch-Trang`
> Đối chiếu dữ kiện: bản này đã đối chiếu lại với hành vi mã của repo hiện tại và artifacts thật ở `D:\wk\xiaoshuo\Linh-Thạch-Trang`, sửa các chỗ quy nguyên nhân quá mức và các điểm đặt không tồn tại
> Đã giao: commit `f58d657 fix: align projection writers with real LLM commit schema` (loạt sửa trôi lệch schema)

---

## 1. Bối cảnh và phạm vi

Sau khi dự án Linh Thạch Trang dùng DeepSeek v4pro chạy thông trọn chuỗi init→plan→write→review→commit cho hai chương, tiến hành rà soát đầu cuối các sản phẩm sinh ra. Spec này liệt kê 8 vấn đề chưa sửa **thuần phía hệ thống** (trôi lệch schema đã sửa xong ở f58d657), xếp theo ưu tiên P0→P3. Mỗi mục gồm: bằng chứng hiện trạng, ảnh hưởng, nguyên nhân gốc, phương án sửa (tệp cụ thể + số dòng), tiêu chuẩn nghiệm thu, ước tính khối lượng.

Không nằm trong phạm vi spec này:
- Vấn đề chất lượng viết của chính đầu ra LLM (mùi AI, câu bài tỉ, hành động quen tay quá dày, v.v.) - do agent thẩm định chặn theo đúng bổn phận
- Các vấn đề trôi lệch schema đã sửa ở f58d657 (state_projection / memory_writer / vector_writer / index_manager schema, gương protagonist_state, nhận diện nhân vật chính trong index, đỡ alias của entity)
- Các mục đã sửa ở commit lịch sử (gốc dự án init 9b8976e, entity alias fallback fc63628, ghi an toàn trí nhớ kinh nghiệm dự án d2571d2, v.v.)

---

## 2. Kế hoạch thực thi

Mục này sắp xếp lại 8 vấn đề đã kiểm chứng bên dưới thành luồng công việc hiện thực thẳng được. Bản thân vấn đề vẫn lấy phần spec chi tiết bên dưới làm nguồn dữ kiện; ở đây lo nêu rõ thứ tự, phụ thuộc và điểm đặt, tránh khi hiện thực cứ nhảy qua lại giữa prompt, runtime brief, mẫu init, luồng hồi review.

### Phase 1 - thứ tự chapter directive / chapter_focus / prompt viết chương (Issues #1 #2 #5)

**Objective**: để ràng buộc thực thi của chương trong dàn ý chi tiết vào tầng cao nhất của `chapter_brief`, và lấn át `dynamic_context` trong phiếu nhiệm vụ viết chương; đồng thời cắt đường `chapter_focus` kế thừa gây hiểu lầm từ reference summary.

**Files to change**：
- `webnovel-writer/scripts/chapter_outline_loader.py`
- `webnovel-writer/scripts/story_system.py`
- `webnovel-writer/scripts/data_modules/story_system_engine.py`
- `webnovel-writer/scripts/data_modules/runtime_contract_builder.py` (xác nhận không trộn directive với review/runtime contract)
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- Các tệp test liên quan (ưu tiên dùng tiếp thư mục test story-system / outline loader hiện có)

**Concrete tasks**：
- Trong `chapter_outline_loader.py` thêm hoặc mở rộng `load_chapter_execution_directive(project_root: Path, chapter: int)`, trích từ `Dàn-ý/Quyển-{vol}-Dàn-ý-chi-tiết.md` các trường `goal`, `obstacles`, `cost`, `time_anchor`, `chapter_span`, `countdown`, `cbn`, `cpns`, `cen`, `must_cover_nodes`, `forbidden_zones`, `chapter_end_open_question`, `hook_type`, `hook_strength`, `key_entities`, `strand`, `antagonist_tier`.
- Trong chuỗi lắp brief của story-system, ghi `chapter_directive` ở tầng cao nhất; không tìm thấy khối chương thì giữ tương thích đường cũ.
- Sửa `_suggest_chapter_focus()`: ưu tiên dùng `chapter_directive.goal`; không có directive thì dùng query không phải giữ chỗ; cấm phái sinh từ `dynamic_context[0]["Tóm tắt cốt lõi"]`.
- Chỉnh thứ tự phiếu nhiệm vụ trong `webnovel-write/SKILL.md`: `Ràng buộc cứng của chương` → `CBN/CPNs/CEN` → `Vùng cấm của chương` → `Chỉ dẫn văn phong` → tham khảo văn phong từ `dynamic_context`.
- Thêm test phủ: trường directive được ghi, nguồn của `chapter_focus`, không có directive thì không chép reference summary, fixture thủ công cho thứ tự prompt.

**Dependencies**：
- Dựa vào việc `chapter_outline_loader.py` hiện có đã nhận diện được `CBN / CPNs / CEN / mandatory_nodes / prohibitions`.
- Việc xếp hạng reference ở Phase 2 sẽ tái dùng `chapter_directive.goal/key_entities/strand/antagonist_tier` của giai đoạn này, nên giai đoạn này phải làm trước.

**Verification/tests**：
- Các test mới liên quan outline/story-system trong `pytest --no-cov` đạt.
- Sinh thử brief chương 1, xác nhận có `chapter_directive.time_anchor`, `must_cover_nodes`, `forbidden_zones`.
- Người kiểm phiếu nhiệm vụ viết chương, xác nhận `dynamic_context` được ghi là tham khảo bổ sung và xếp sau directive.

**Estimated scope/risk**: trung bình, khoảng 4-6 giờ. Rủi ro chính là biến thể tiêu đề/định dạng trường markdown của dàn ý chi tiết làm phân tích bị sót; regex cần tương thích `Chương 1`, `Chương một`, biến thể khoảng trắng.

### Phase 2 — query truthiness / reference chapter-aware ranking（Issue #3）

**Objective**: bảo đảm story-system nhận query mục tiêu chương thật, và khuếch đại ngữ nghĩa chương trong xếp hạng tìm kiếm reference, tránh thẻ "đúng thể loại, sai cảnh" lấn át thẻ thuộc nhóm vay mượn/điều tra.

**Files to change**：
- `webnovel-writer/scripts/story_system.py`
- `webnovel-writer/scripts/data_modules/story_system_engine.py`
- `webnovel-writer/skills/webnovel-plan/SKILL.md`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/skills/webnovel-review/SKILL.md`
- Fixture test liên quan reference/story-system

**Concrete tasks**：
- Ở cửa CLI `story_system.py` thêm bảo vệ placeholder query: nhận diện `{mục tiêu dàn ý chương}`, `mục tiêu dàn ý chương N`, văn bản mẫu rỗng, xuất chẩn đoán hoặc cảnh báo hạ cấp.
- Cập nhật skill plan/write: trước khi gọi story-system phải phân tích ra mục tiêu chương thật; không được truyền chuỗi giữ chỗ vào `query`.
- Cập nhật skill review: khi thẩm định brief thì đối chiếu `chapter_brief.meta.query` với mục tiêu trong dàn ý chi tiết, đánh dấu placeholder query là vấn đề hệ thống.
- Thêm chấm điểm chapter-aware quanh phần mở rộng query/gom bảng/xếp hạng của `story_system_engine.py`, đầu vào từ `chapter_directive.goal/key_entities/strand/antagonist_tier`.
- Chỉnh xếp hạng cuối thành điểm tổ hợp của khớp thể loại + trúng từ khóa chương; cùng mức ưu tiên thì mục trúng nhiều từ khóa chương hơn đứng trước.
- Giữ năng lực chung của `reference_search.py`, không thêm tầng định tuyến không tồn tại.

**Dependencies**：
- Phụ thuộc `chapter_directive` do Phase 1 cung cấp. Nếu làm Phase 2 trước thì chỉ dùng được văn bản query, lợi ích xếp hạng giảm rõ.
- Cần một reference fixture có từ khóa tài chính/giấy vay/lãi để chứng minh việc gọi lại cảnh chương 1 được cải thiện.

**Verification/tests**：
- `test_story_system_rejects_or_warns_placeholder_query`: query giữ chỗ bị chẩn đoán.
- `test_story_system_reference_matching_prefers_chapter_keywords`: thẻ nhóm vay mượn đứng trước thẻ chung về luận đạo/đan dược/kinh doanh tông môn.
- Lấy mẫu kiểm chứng bằng brief chương 1 của Linh Thạch Trang: `dynamic_context` có ít nhất một mục liên quan "giấy vay/lãi/lãi kép/nợ".

**Estimated scope/risk**: trung bình, khoảng 4 giờ. Rủi ro chính là trường của reference CSV không ổn định, cần chịu lỗi khi thiếu trường `Từ khóa`, `Ý định và từ đồng nghĩa`, `Cảnh áp dụng`.

### Phase 3 — init template pruning / conditional generation（Issue #4）

**Objective**: giảm tệp thiết lập vỏ rỗng và thư mục rỗng sau init, tránh dự án một nhân vật chính lại sinh `Nhóm-nhân-vật-chính.md`, và gom nguồn dữ kiện về các tệp đã có như hồ sơ nhân vật chính, thế giới quan, dàn ý quyển.

**Files to change**：
- `webnovel-writer/scripts/init_project.py`
- `webnovel-writer/templates/output/Thiết-lập-Bàn-tay-vàng.md`
- `webnovel-writer/templates/output/Thể-loại-kết-hợp-Logic-dung-hợp.md`
- `webnovel-writer/templates/output/Thiết-lập-Nhóm-nhân-vật-chính.md`
- `webnovel-writer/templates/output/Thiết-lập-Hồ-sơ-nữ-chính.md`
- `webnovel-writer/skills/webnovel-init/SKILL.md`
- Các test liên quan init

**Concrete tasks**：
- Gỡ khỏi danh sách sinh mặc định các mẫu vỏ rỗng đã được tệp khác phủ: bàn tay vàng, kế hoạch điểm sảng, logic dung hợp thể loại kết hợp (trừ khi dự án cần tường minh).
- Sinh `Nhóm-nhân-vật-chính.md` theo điều kiện `idea_bank.protagonist_structure`: chỉ sinh cho dự án loại `nhóm nhân vật chính`, `hai nhân vật chính`, `nhiều nhân vật chính`.
- Sinh `Hồ-sơ-nữ-chính.md` theo điều kiện `heroine_config`: `không có nữ chính` thì không sinh.
- `Kho-nhân-vật/`, `Kho-vật-phẩm/`, `Thiết-lập-khác/` đổi thành tạo khi ghi phần gia tăng thực thể đầu tiên.
- Cập nhật tài liệu skill init, tránh prompt tiếp tục đòi tạo mẫu đã cắt.

**Dependencies**：
- Không phụ thuộc mã với Phase 1/2, hiện thực song song được.
- Cần tìm trước danh sách sinh trong `init_project.py`, `webnovel-init/SKILL.md`, đường dẫn mẫu, tránh chỉ xóa mẫu mà không sửa bên gọi.

**Verification/tests**：
- Với fixture một nhân vật chính thì không sinh `Thiết-lập/Nhóm-nhân-vật-chính.md`, vẫn sinh `Thiết-lập/Hồ-sơ-nhân-vật-chính.md`.
- Với fixture `không có nữ chính` thì không sinh `Thiết-lập/Hồ-sơ-nữ-chính.md`.
- Sau init mặc định không sinh `Bàn-tay-vàng.md`, `Kế-hoạch-điểm-sảng.md`, các thư mục rỗng `Kho-nhân-vật/Kho-vật-phẩm/Thiết-lập-khác`.

**Estimated scope/risk**: nhỏ, khoảng 2 giờ. Rủi ro chính là tên tệp mẫu và tên tệp đầu ra không khớp hoàn toàn, cần lấy ánh xạ thật của `init_project.py` làm chuẩn.

### Phase 4 — placeholder guardrails / cross-volume anchor writeback（Issues #6 #7）

**Objective**: phát hiện trôi lệch kiểu `[chờ...]`, `tên tạm`, `{giữ chỗ}` ở ranh giới plan/write; đồng thời định nghĩa Phase 7 là việc ghi ngược mỏ neo xuyên quyển tối thiểu sau khi xong quy hoạch quyển hiện tại: chỉ sau khi `webnovel-plan` đã hoàn thành và kiểm chứng artifacts quy hoạch của quyển hiện tại mới ghi ngược vào `Tổng-cương.md` tên quyển, xung đột cốt lõi, cao trào cuối quyển của V+1, cùng phục bút/vòng mở mà sản phẩm quy hoạch hiện tại đưa ra tường minh có cấu trúc. Phase 7 không tự quy hoạch chi tiết quyển sau.

**Files to change**：
- `webnovel-writer/scripts/data_modules/placeholder_scanner.py` (thêm mới)
- `webnovel-writer/scripts/webnovel.py`
- `webnovel-writer/skills/webnovel-plan/SKILL.md`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/templates/output/Dàn-ý-Tổng-cương.md`
- Các test liên quan plan/write/CLI

**Concrete tasks**：
- Thêm `scan_placeholders(project_root)`, quét trong `Dàn-ý/*.md`, `Thiết-lập/*.md` các mẫu `\[chờ[^\]]*\]`, `(tên tạm)`, `(chờ bổ sung)`, trường đầy đủ `{giữ chỗ}` / `<giữ chỗ>`.
- Trong `webnovel.py` thêm CLI `placeholder-scan --project-root <dir>`.
- Thêm quét giữ chỗ ở đầu/cuối skill plan: giai đoạn plan cảnh báo nhưng không chặn.
- Thêm chặn giữ chỗ với thực thể liên quan chương ở đầu skill write: tệp thiết lập của thực thể xuất hiện trong chương hiện tại vẫn còn nhãn pending thì chặn.
- Chỉnh mẫu `Dàn-ý-Tổng-cương.md`: init không sinh sẵn dòng trống V2-V20.
- Sau khi `webnovel-plan` hoàn thành quy hoạch quyển hiện tại và artifacts đã đầy đủ/qua kiểm chứng, ghi ngược vào `Tổng-cương.md` mỏ neo xuyên quyển tối thiểu của V+1: tên quyển, xung đột cốt lõi, cao trào cuối quyển.
- Bảng phục bút chỉ thêm phục bút mới/vòng mở kéo dài mà đầu ra quy hoạch hiện tại đưa ra tường minh có cấu trúc; cấm suy ra phục bút từ văn bản tự do.
- Phase 7 cấm sinh dàn ý chi tiết, beat sheet, timeline hoặc quy hoạch cấp chương của quyển sau.

**Dependencies**：
- Có giao cắt mẫu với Phase 3: nếu làm song song phải phối hợp `templates/output/Dàn-ý-Tổng-cương.md` với logic sinh của init.
- Việc chặn ở write phải tái dùng `chapter_directive.key_entities` của Phase 1 hoặc kết quả phân giải thực thể chương hiện có, nếu không chỉ quét được toàn dự án, rủi ro báo nhầm cao.

**Verification/tests**：
- `test_placeholder_scanner_finds_pending_marks` phủ `[chờ...]`, `tên tạm`, `{giữ chỗ}`.
- `test_write_chapter_blocks_on_pending_related_entity`: thực thể liên quan chương này còn giữ chỗ thì chặn, không liên quan thì không chặn.
- `test_plan_flow_writes_minimal_next_volume_anchor`: xong và kiểm chứng quy hoạch V1 thì chỉ bổ sung tên quyển, xung đột cốt lõi, cao trào cuối quyển của V2, không điền sẵn bảng trống V3-V20, cũng không sinh dàn ý chi tiết/beat sheet/timeline của V2.
- Smoke test CLI: `webnovel.py placeholder-scan --project-root <fixture>` trả về kết quả có cấu trúc.

**Estimated scope/risk**: trung bình, khoảng 6 giờ. Rủi ro chính là báo nhầm giữ chỗ và phán định "thực thể liên quan chương hiện tại" chưa chuẩn; nên ưu tiên phân cấp cảnh báo/chặn.

### Phase 5 — anti-pattern feedback loop（Issue #8）

**Objective**: cho các vấn đề `ai_flavor` mức trung bình trở lên mà review bắt được chảy ngược về `.story-system/anti_patterns.json`, để brief viết chương về sau chủ động né mẫu câu đã phát hiện.

**Files to change**：
- `webnovel-writer/scripts/data_modules/review_schema.py`
- `webnovel-writer/scripts/data_modules/story_system_engine.py`
- `webnovel-writer/skills/webnovel-review/SKILL.md`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- Các test liên quan review/story-system

**Concrete tasks**：
- Sau khi lưu bền báo cáo thẩm định thì thêm hook: `category == "ai_flavor"` và `severity in {"medium", "high", "critical"}` thì thêm anti-pattern.
- Bản ghi anti-pattern gồm `text`, `source_table="review_extracted"`, `source_id="ch0002_issue_N"`, `category`, `added_at`.
- Thêm khử trùng: cùng evidence/text thì không ghi lặp.
- Khi dựng brief thì đọc anti-pattern trích từ review, và đưa vào phiếu nhiệm vụ viết chương làm đầu vào "mẫu cần né".
- Cập nhật tài liệu skill review/write, nêu rõ phát hiện thẩm định nào sẽ vào ràng buộc viết chương về sau.

**Dependencies**：
- Không phụ thuộc cứng Phase 1, nhưng khi thứ tự prompt của Phase 1 xong thì anti-pattern dễ đặt đúng vị trí hơn.
- Cần xác nhận schema `.story-system/anti_patterns.json` hiện có, đừng phá trường cũ do khởi tạo reference ghi vào.

**Verification/tests**：
- `test_ai_flavor_review_issue_added_to_anti_patterns`: ai_flavor từ mức trung bình trở lên được thêm vào.
- `test_anti_pattern_review_feedback_dedupes_evidence`: evidence trùng thì không nhập kho lặp.
- Fixture brief kiểm chứng văn bản trích từ review xuất hiện được trong danh sách cần né khi viết chương về sau.

**Estimated scope/risk**: nhỏ, khoảng 2 giờ. Rủi ro chính là cửa lưu review report không duy nhất, cần định vị trước mọi đường lưu bền báo cáo thẩm định.

---

## 3. Danh sách vấn đề chờ làm (xem nhanh)

| # | Ưu tiên | Vấn đề | Diện ảnh hưởng | Khối lượng |
|---|--------|------|--------|--------|
| 1 | **P0** | chapter_brief thiếu các ràng buộc thực thi phong phú của dàn ý chi tiết | Chất lượng mọi chương | Trung bình |
| 2 | **P0** | Trong prompt viết chương, dynamic_context chiếm vị trí chính, ràng buộc dàn ý thành phụ | Chất lượng mọi chương | Nhỏ |
| 3 | P1 | Tìm kiếm reference chưa cảm nhận đủ mục tiêu chương thật, khiến định tuyến thể loại lấn át ngữ nghĩa chương | Độ liên quan của brief mọi chương | Trung bình |
| 4 | P1 | Mẫu thiết lập sinh hàng loạt vỏ rỗng; dự án một nhân vật chính vẫn sinh tệp nhóm nhân vật chính | Người dùng bối rối sau init, nhiễu giữ chỗ | Nhỏ |
| 5 | P1 | Trường `chapter_focus` bị nhét nhầm summary không liên quan từ dynamic_context | brief gây hiểu lầm | Nhỏ |
| 6 | P2 | Tệp thiết lập thiếu lớp chống giữ chỗ/trôi lệch (giữ chỗ `[chờ...]` trong dàn ý quyển vs hồ sơ nhân vật chính đã có tên) | Không nhất quán ở giai đoạn plan | Nhỏ |
| 7 | P2 | Xong quyển hiện tại thì thiếu việc ghi ngược mỏ neo tối thiểu V+1 / phục bút có cấu trúc | Cam kết xuyên quyển dễ đứt | Trung bình |
| 8 | P2 | Mẫu ai_flavor thẩm định bắt được không chảy ngược về `anti_patterns.json` | Vấn đề cùng loại lặp lại | Nhỏ |

---

## 4. Spec sửa chi tiết

### Issue #1 - chapter_brief thiếu các ràng buộc thực thi phong phú của dàn ý chi tiết (P0)

**Bằng chứng hiện trạng**:

Cấu thành trường của `D:\wk\xiaoshuo\Linh-Thạch-Trang\.story-system\chapters\chapter_001.json` (136 dòng):

```json
{
  "meta": {...},
  "override_allowed": {"chapter_focus": "<chép từ thẻ SP-087>"},
  "dynamic_context": [SP-087, NR-077, SY-009, CH-072],
  "source_trace": [...],
  "reasoning": {...}
}
```

Tiết chương 1 của `D:\wk\xiaoshuo\Linh-Thạch-Trang\Dàn-ý\Quyển-1-Dàn-ý-chi-tiết.md` có đầy đủ: mục tiêu / chướng ngại / cái giá / mốc thời gian / trạng thái đếm ngược / Strand / tầng phản diện / **CBN / CPNs / CEN / nút bắt buộc phải chạm / vùng cấm của chương / câu hỏi bỏ ngỏ cuối chương / loại móc câu**.

Trong đó `CBN / CPNs / CEN / nút bắt buộc phải chạm / vùng cấm của chương` đã được bộ phân tích có cấu trúc ở hạ nguồn nhận diện, nhưng **bản thân chapter brief không mang các ràng buộc thực thi như mục tiêu / chướng ngại / cái giá / mốc thời gian / đếm ngược / câu hỏi bỏ ngỏ cuối chương**.

**Ảnh hưởng**:

- Mâu thuẫn mà báo cáo thẩm định chương 2 bắt được "Tôn Vượng nói 'ngày mai' vs bảng dòng thời gian chạng vạng D-Day" - trước khi viết chưa đưa mốc thời gian, khoảng thời gian trong chương, trạng thái đếm ngược vào phiếu nhiệm vụ chính
- "Vùng cấm của chương" vào được quy tắc chặn của review contract, nhưng không được trình bày làm ràng buộc thực thi chính diện trước khi viết, vẫn thiên về phát hiện sau
- fulfillment_result.json là kiểm tra thực hiện sau sự việc, viết xong chính văn mới thấy thiếu nút

**Nguyên nhân gốc**:

Chuỗi hiện tại bị tách rời:

- `webnovel-writer/scripts/chapter_outline_loader.py` đã trích được `cbn / cpns / cen / mandatory_nodes / prohibitions` từ dàn ý chi tiết
- `webnovel-writer/scripts/data_modules/runtime_contract_builder.py` cũng đã tiêu dùng các trường có cấu trúc này cho `selected_scenes / must_check / blocking_rules`
- Nhưng bản thân `CHAPTER_BRIEF` vẫn chủ yếu đến từ `dynamic_context + chapter_focus` của story-system, chưa nâng các trường ràng buộc thực thi của chương thành đầu vào chính khi viết

Vấn đề không phải "hoàn toàn không đọc dàn ý chi tiết", mà là **chỉ đọc bộ khung có cấu trúc, chưa chèn chỉ thị thực thi của chương vào mạch chính chapter brief**.

**Phương án sửa**:

1. Trên năng lực hiện có của `webnovel-writer/scripts/chapter_outline_loader.py`, bổ sung một lớp trích ràng buộc thực thi, ưu tiên mở rộng cùng module hoặc thêm helper kề cận:
   - `load_chapter_execution_directive(project_root: Path, chapter: int) -> dict`
   - Phân tích khối markdown của chương từ `Dàn-ý/Quyển-{vol}-Dàn-ý-chi-tiết.md`, trích các trường:
     - `goal` / `obstacles` / `cost` / `time_anchor` / `chapter_span` / `countdown`
     - `cbn` / `cpns: list[str]` / `cen`
     - `must_cover_nodes: list[str]` (dòng "Nút bắt buộc phải chạm")
     - `forbidden_zones: list[str]` (dòng "Vùng cấm của chương", ngăn cách bằng dấu chấm phẩy)
     - `chapter_end_open_question` / `hook_type` / `hook_strength`
     - `key_entities: list[str]`、`strand`、`antagonist_tier`
   - Chịu lỗi khi phân tích: không tìm thấy khối chương này thì trả về None, để tầng trên đi đường cũ

2. Sửa chuỗi lắp chapter brief lưu bền của story-system (`webnovel-writer/scripts/story_system.py` + `webnovel-writer/scripts/data_modules/story_system_engine.py`, và để `runtime_contract_builder.py` tiếp tục lo volume/review runtime contracts):
   ```python
   from chapter_outline_loader import load_chapter_execution_directive
   directive = load_chapter_execution_directive(project_root, chapter)
   brief["chapter_directive"] = directive  # trường mới ở tầng cao nhất
   if directive and directive.get("goal"):
       # Dùng mục tiêu dàn ý ghi đè chapter_focus chép từ dynamic_context
       brief["override_allowed"]["chapter_focus"] = directive["goal"]
   ```

3. Sửa mẫu prompt trong skill viết chương (`webnovel-writer/skills/webnovel-write/SKILL.md`), đặt `chapter_directive` **trước** dynamic_context, và thêm câu ràng buộc tường minh:
   ```markdown
   ## Ràng buộc cứng của chương (ưu tiên cao nhất)
   - Mốc thời gian: {directive.time_anchor}
   - Trạng thái đếm ngược: {directive.countdown}
   - Nút bắt buộc phải chạm: {directive.must_cover_nodes}
   - Cuối chương bắt buộc để lại: {directive.chapter_end_open_question}
   - Vùng cấm của chương (vi phạm là không đạt): {directive.forbidden_zones}
   ```

**Tiêu chuẩn nghiệm thu**:

```python
def test_chapter_brief_contains_outline_directive(tmp_path):
    # Chuẩn bị tệp dàn ý kiểm thử, viết một khối chương
    outline = tmp_path / "Dàn-ý" / "Quyển-1-Dàn-ý-chi-tiết.md"
    outline.parent.mkdir(parents=True)
    outline.write_text(SAMPLE_OUTLINE_CHAPTER_1, encoding="utf-8")
    # Chạy dựng brief
    brief = build_chapter_brief(tmp_path, chapter=1)
    # Trường then chốt bắt buộc có
    assert brief["chapter_directive"]["time_anchor"] == "D-Day sáng sớm"
    assert "tạp dịch không được tùy ý rời tông môn" in brief["chapter_directive"]["forbidden_zones"][0]
    assert len(brief["chapter_directive"]["cpns"]) >= 1
    # chapter_focus đến từ mục tiêu dàn ý, không phải summary của thẻ SP
    assert "làm rõ" in brief["override_allowed"]["chapter_focus"]
```

**Khối lượng**: trung bình (khoảng 4-6 giờ gồm cả test)

---

### Issue #2 - trong prompt viết chương, dynamic_context chiếm vị trí chính (P0)

**Bằng chứng hiện trạng**:

`webnovel-writer/skills/webnovel-write/SKILL.md` nay đã tuyên bố `chapter_focus` chỉ là tham khảo CSV, mục tiêu chương lấy dàn ý chương làm chuẩn, và yêu cầu khi có nút có cấu trúc thì triển khai quanh `CBN→CPNs→CEN`. Nhưng việc sinh phiếu nhiệm vụ vẫn chưa có mẫu trình bày `chapter_directive` ổn định, phần bổ sung reference kiểu `dynamic_context` dễ nổi bật hơn ràng buộc thực thi của dàn ý trong phiếu nhiệm vụ thật.

**Ảnh hưởng**: liên động với #1 - dù brief đã có directive, nếu context-agent / phiếu nhiệm vụ viết chương không có thứ tự rõ ràng, LLM vẫn có thể lấy generic reference làm hướng viết chính.

**Phương án sửa**:

Sửa thứ tự đoạn prompt trong `webnovel-writer/skills/webnovel-write/SKILL.md`:

1. Tiêu đề: `# Nhiệm vụ viết chương N`
2. **Ràng buộc cứng của chương** (từ chapter_directive, thêm mới) - dạng gạch đầu dòng
3. **Nút bắt buộc phải chạm của chương** (CBN/CPNs/CEN) - danh sách đánh số
4. **Vùng cấm của chương** (các mục cấm) - nhắc nổi bật
5. **Chỉ dẫn văn phong** (từ reasoning + cảnh giới OOC trong hồ sơ nhân vật chính, rút từ master setting)
6. **Bổ sung cách viết cảnh** (dynamic_context, **chỉ tham khảo văn phong**, ghi rõ không bắt buộc)

**Tiêu chuẩn nghiệm thu**:

Người review prompt viết chương một lần, xác nhận thứ tự và trọng số directive > dynamic_context.

**Khối lượng**: nhỏ (khoảng 1 giờ, chỉ sửa mẫu markdown + 1 test fixture)

---

### Issue #3 - tìm kiếm reference chưa cảm nhận đủ mục tiêu chương thật (P1)

**Bằng chứng hiện trạng**:

brief chương 1 chèn:
- SP-087 cảnh luận đạo → chương 1 là tạp dịch tỉnh dậy ở phòng ngủ chung, không liên quan
- NR-077 đặt tên đan dược pháp bảo → chương 1 không có đan dược pháp bảo
- SY-009 kinh doanh tông môn → chương 1 không đụng việc vận hành tổ chức
- CH-072 thiên kiêu tông môn → chương 1 không có thiên kiêu ra sân

Sản phẩm hiện tại biểu hiện là: thẻ được chèn nghiêng nặng về "cách viết tiên hiệp chung", lệch với cảnh điều tra vay mượn ở chương 1-2.

**Ảnh hưởng**: tri thức không liên quan chiếm chỗ trong brief mỗi chương, đẩy mất thẻ thật sự hữu ích (reference nhóm tài chính/kinh tế hoàn toàn không xuất hiện), đồng thời `chapter_focus` còn bị các thẻ gọi nhầm này khuếch đại thêm sai lệch.

**Nguyên nhân gốc**:

Đây là hai vấn đề chồng nhau:

1. **Mục tiêu chương truyền vào từ thượng nguồn không thật**: tài liệu skill `webnovel-plan` / `webnovel-write` hiện viết lời gọi story-system thành `story-system "{mục tiêu dàn ý chương}" ...`. Trong `MASTER_SETTING.json` ghi đĩa thật của Linh Thạch Trang, `query` thậm chí là chuỗi nguyên văn `"mục tiêu dàn ý chương 2"`, cho thấy chuỗi chạy chưa truyền ổn định mục tiêu chương thật; `webnovel-review` về sau khi thẩm định mới lộ sai lệch do query yếu này gây ra.
2. **Tìm kiếm hạ nguồn vẫn nghiêng về định tuyến thể loại**: `webnovel-writer/scripts/data_modules/story_system_engine.py` tuy có truyền `query` cho `reference_search.py`, nhưng cửa tìm kiếm trước hết để định tuyến thể loại quyết bảng gợi ý, rồi mới làm BM25 giản lược. Một khi query thượng nguồn là giữ chỗ hoặc từ chung chung, kết quả sẽ thoái hóa thành "đúng thể loại, sai cảnh".

Nên nguyên nhân gốc không phải "chỉ tìm theo genre_filter", mà là **mục tiêu chương thật chưa vào query ổn định, và xếp hạng hiện có khuếch đại ngữ nghĩa chương chưa đủ**.

**Phương án sửa**:

1. Sửa giá trị thật của query thượng nguồn trước:
   - Trong `webnovel-writer/skills/webnovel-plan/SKILL.md`, `webnovel-writer/skills/webnovel-write/SKILL.md`, nâng `story-system "{mục tiêu dàn ý chương}" ...` từ gợi ý giữ chỗ thành **bắt buộc phân tích ra mục tiêu chương thật rồi mới gọi**
   - Trong phần giải thích đầu vào thẩm định của `webnovel-writer/skills/webnovel-review/SKILL.md`, nhấn mạnh phải đối chiếu `chapter_brief.meta.query` thật / mục tiêu dàn ý, tránh coi sản phẩm placeholder query là brief bình thường
   - Gần cửa vào `webnovel-writer/scripts/story_system.py` bổ sung một lớp bảo vệ: nếu query vẫn là văn bản giữ chỗ kiểu `{mục tiêu dàn ý chương}`, `mục tiêu dàn ý chương N` thì đưa chẩn đoán hoặc cảnh báo hạ cấp
2. Thêm tín hiệu chapter-aware ở giai đoạn tìm kiếm reference:
   - Đầu vào: `chapter_directive.goal`, `chapter_directive.key_entities`, `chapter_directive.strand`, `chapter_directive.antagonist_tier`
   - Trích từ khóa (tách từ hoặc split đơn giản)
   - Chấm điểm token overlap với trường `Từ khóa` / `Ý định và từ đồng nghĩa` / `Cảnh áp dụng` của thẻ reference
3. Bổ sung tín hiệu xếp hạng quanh `_collect_tables` / `_expand_query` của `webnovel-writer/scripts/data_modules/story_system_engine.py`:
   - Xếp hạng cuối: `(genre_match_score * 0.4) + (chapter_keyword_score * 0.6)`
   - Thẻ cùng `priority_rank` thì ưu tiên thẻ trúng nhiều từ khóa chương
4. Giữ năng lực BM25 chung của `reference_search.py`, không tự dựng `genre_router.py` không tồn tại

**Tiêu chuẩn nghiệm thu**:

```python
def test_story_system_reference_matching_prefers_chapter_keywords():
    directive = {"goal": "nhìn thấu sự hoang đường của điều khoản giấy vay", "key_entities": ["giấy vay", "tiền lãi", "lãi kép"]}
    result = StorySystemEngine(csv_dir=fixture_csv_dir).build(
        query="nhìn thấu sự hoang đường của điều khoản giấy vay, giấy vay, tiền lãi, lãi kép",
        genre="Tiên hiệp",
        chapter=1,
    )
    selected = result["chapter_brief"]["dynamic_context"]
    # Thẻ nhóm vay mượn phải đứng trước nhóm luận đạo
    assert selected[0]["Mã số"] == "FIN-001"
```

**Khối lượng**: trung bình (khoảng 4 giờ, gồm một thẻ reference mẫu cho cảnh tài chính)

---

### Issue #4 - mẫu thiết lập vỏ rỗng + một nhân vật chính vẫn sinh nhầm nhóm nhân vật chính (P1)

**Bằng chứng hiện trạng**:

Bộ thiết lập của Linh Thạch Trang:
- `Bàn-tay-vàng.md`: toàn `{giữ chỗ}` và trường rỗng (thông tin đã có ở hồ sơ nhân vật chính § bàn tay vàng + tổng cương § ràng buộc sáng tạo)
- `Thể-loại-kết-hợp-Logic-dung-hợp.md`: rỗng hết (thông tin đã có ở thế giới quan § logic dung hợp + tổng cương § dung hợp thể loại kết hợp)
- `Nhóm-nhân-vật-chính.md`: rỗng hết, **trong khi `state.protagonist_structure="một nhân vật chính + góc nhìn phụ"`**
- `Kế-hoạch-điểm-sảng.md`: chỉ có hai dòng ví dụ 1-5/6-10 (dàn ý quyển § kế hoạch mật độ điểm sảng đã có bản chi tiết hơn)
- `Kho-nhân-vật/{nhân vật thứ yếu,nhân vật phản diện,nhân vật chủ yếu}/`, `Kho-vật-phẩm/`, `Thiết-lập-khác/`: đều là thư mục rỗng

**Ảnh hưởng**:

- Sau init người dùng thấy một đống tệp rỗng, không biết nên điền hay không
- Bộ rút master setting trong brief nếu đọc máy móc mọi tệp thiết lập sẽ hiểu nhầm trường rỗng là "chưa xác định"
- Thư mục dự án trông thừa thãi

**Nguyên nhân gốc**:

`webnovel-writer/skills/webnovel-init/SKILL.md` viết cứng việc sinh mọi mẫu, không rẽ nhánh theo `protagonist_structure / heroine_config / cờ thể loại kết hợp` của `idea_bank`.

**Phương án sửa**:

1. **Xóa các mẫu "đã được tệp khác phủ" sau** (không sinh nữa):
   - `Bàn-tay-vàng.md` - thông tin ở hồ sơ nhân vật chính § bàn tay vàng
   - `Thể-loại-kết-hợp-Logic-dung-hợp.md` - thông tin ở thế giới quan § dung hợp thể loại kết hợp (và chỉ có nghĩa với dự án thể loại kết hợp)
   - `Kế-hoạch-điểm-sảng.md` - bảng điểm sảng trong dàn ý quyển là nguồn dữ kiện duy nhất
2. **Sinh có điều kiện theo cấu hình dự án**:
   - `Nhóm-nhân-vật-chính.md`: chỉ sinh khi `protagonist_structure ∈ {"nhóm nhân vật chính", "hai nhân vật chính", "nhiều nhân vật chính"}`
   - `Hồ-sơ-nữ-chính.md`: chỉ sinh khi `heroine_config != "không có nữ chính"`
   - `Thiết-kế-phản-diện.md` luôn sinh (bắt buộc)
   - `Thể-loại-kết-hợp-Logic-dung-hợp.md` (nếu giữ): chỉ sinh khi cờ `genre_combination` không rỗng
3. **Thư mục rỗng đổi thành tạo khi cần**:
   - `Kho-nhân-vật/` tạo khi `apply_entity_delta` ghi nhân vật mới lần đầu (chia thư mục con theo entity_type/tier)
   - `Kho-vật-phẩm/`, `Thiết-lập-khác/` tương tự

Tệp sửa: `webnovel-writer/scripts/init_project.py`, các mẫu vẫn cần giữ trong `webnovel-writer/templates/output/`, và đoạn bước sinh của `webnovel-writer/skills/webnovel-init/SKILL.md`.

**Tiêu chuẩn nghiệm thu**:

```python
def test_init_skips_protagonist_group_for_single_protagonist(tmp_path):
    init_project(tmp_path, idea_bank={"protagonist_structure": "một nhân vật chính + góc nhìn phụ", ...})
    assert not (tmp_path / "Thiết-lập" / "Nhóm-nhân-vật-chính.md").exists()
    assert (tmp_path / "Thiết-lập" / "Hồ-sơ-nhân-vật-chính.md").exists()

def test_init_skips_dead_template_files(tmp_path):
    init_project(tmp_path, idea_bank={...})
    for dead in ("Bàn-tay-vàng.md", "Kế-hoạch-điểm-sảng.md"):
        assert not (tmp_path / "Thiết-lập" / dead).exists()
```

**Khối lượng**: nhỏ (khoảng 2 giờ)

---

### Issue #5 - trường chapter_focus bị nhét nhầm summary không liên quan (P1)

**Bằng chứng hiện trạng**:

`chapter_002.json:override_allowed.chapter_focus = "Sức căng của cảnh văn đấu đến từ quan điểm đánh trúng căn cơ tu hành."`

Câu này chép thẳng từ `Tóm tắt cốt lõi` của thẻ SP-087 trong dynamic_context. Nhưng chương 2 là "trò chuyện bên giếng để gom tin tức vay mượn", không phải cảnh văn đấu.

**Ảnh hưởng**: khi LLM lấy chapter_focus làm hướng cốt lõi của chương thì sẽ bị dẫn lệch.

**Nguyên nhân gốc**:

`_suggest_chapter_focus()` của `webnovel-writer/scripts/data_modules/story_system_engine.py` khi không có mục tiêu dàn ý tường minh thì trả thẳng `Tóm tắt cốt lõi` của `dynamic_context` đầu tiên. Do xếp hạng reasoning đẩy các thẻ thể loại chung như SP-087 lên trước, `chapter_focus` bị summary không liên quan làm bẩn; đây không phải hành vi của `runtime_contract_builder.py`.

**Phương án sửa**:

Liên động với #1 - một khi chapter_directive được nối vào, chapter_focus lấy từ `directive.goal`. **Không có directive thì lấy query (với điều kiện không phải giữ chỗ) hoặc để trống, tuyệt đối không chép từ dynamic_context**.

**Tiêu chuẩn nghiệm thu**:

`test_chapter_brief_contains_outline_directive` đã phủ (chapter_focus đến từ mục tiêu dàn ý). Bổ sung:

```python
def test_chapter_focus_never_taken_from_dynamic_context_summary(tmp_path):
    brief = build_chapter_brief(tmp_path, chapter=99)  # dàn ý không có chương 99
    # Không có dàn ý thì chapter_focus phải là chuỗi rỗng hoặc None, không phải summary của thẻ SP
    assert brief["override_allowed"].get("chapter_focus", "") == ""
```

**Khối lượng**: nhỏ (khoảng 30 phút, gộp trong thay đổi #1)

---

### Issue #6 - tệp thiết lập thiếu lớp chống giữ chỗ/trôi lệch (P2)

**Bằng chứng hiện trạng**:

- Dàn ý quyển, dòng `Quyển-1-Dàn-ý-quyển.md:25`: `Nữ chính thứ nhất (tên tạm) | nữ chính | [chờ thiết kế cụ thể khi tách dàn ý chương] | từ chương 20`
- Hồ sơ nhân vật chính: `Tô Vân - nữ chính thứ nhất...`
- Hồ sơ nữ chính: thẻ nhân vật `Tô Vân` đầy đủ

Hồ sơ nhân vật chính / hồ sơ nữ chính được điền sau một lần chạy của giai đoạn plan, **bảng trong dàn ý quyển dừng ở bản sớm hơn, không có kiểm tra nhất quán về sau**.

Trong hồ sơ nhân vật chính còn có:
- `[chờ bổ sung]: nhân vật kiểu huynh đệ đánh giỏi nhưng đầu óc không đủ dùng (đưa vào ở quyển sau)`

Tương lai nếu nhân vật này không được điền thì viết tới quyển đó mới lộ.

**Ảnh hưởng**: dữ liệu trôi lệch giữa các tệp do giai đoạn plan cho ra; trước khi viết chương không nhắc nên người dùng không nhận ra mục chưa điền.

**Nguyên nhân gốc**:

Đây không phải "dây chuyền tự điền ngược bị hỏng", mà là **hệ thống hiện chỉ có cam kết quy trình "ghi ngược phần gia tăng vào bộ thiết lập hiện có", chưa có quét giữ chỗ, kiểm tra nhất quán xuyên tệp, cũng chưa có pending blocker trước khi viết chương**. `webnovel-plan/SKILL.md` yêu cầu rõ "xong dàn ý quyển thì ghi ngược phần thiết lập mới vào bộ thiết lập hiện có", nhưng trong repo không có placeholder guardrail tương ứng.

**Phương án sửa**:

1. Thêm `webnovel-writer/scripts/data_modules/placeholder_scanner.py`:
   - Quét trong `Dàn-ý/*.md`, `Thiết-lập/*.md` các giữ chỗ khớp mẫu sau:
     - `\[chờ[^\]]*\]` (như `[chờ bổ sung]`, `[chờ thiết kế cụ thể khi tách dàn ý chương]`, `[chờ chốt]`)
     - `(tên tạm)`, `(chờ bổ sung)`, `(chờ điền)`
     - Khối trường đầy đủ `{giữ chỗ}`, `<giữ chỗ>`
   - Xuất cho mỗi giữ chỗ `{file, line, context, suggested_fill_phase}`

2. Thêm kiểm tra chặn **trước** các quy trình sau:
   - Khi `webnovel-plan` bắt đầu hoặc kết thúc: quét mọi tệp plan, cảnh báo nhưng không chặn
   - Khi `webnovel-write` bắt đầu: quét tệp thiết lập tương ứng của **thực thể liên quan chương hiện tại**, **có `[chờ...]` thì chặn viết chương**
3. Thêm một lệnh CLI `webnovel.py placeholder-scan --project-root <dir>` để người dùng chủ động kiểm tra

**Tiêu chuẩn nghiệm thu**:

```python
def test_placeholder_scanner_finds_pending_marks(tmp_path):
    f = tmp_path / "Dàn-ý" / "Quyển-1-Dàn-ý-quyển.md"
    f.write_text("Nữ chính thứ nhất (tên tạm) | [chờ thiết kế cụ thể khi tách dàn ý chương]")
    results = scan_placeholders(tmp_path)
    assert len(results) == 2
    assert any("(tên tạm)" in r["pattern"] for r in results)
    assert any("[chờ thiết kế" in r["pattern"] for r in results)

def test_write_chapter_blocks_on_pending_protagonist_card(tmp_path):
    # Hồ sơ nhân vật chính có [chờ bổ sung] nhưng chương này không đụng thực thể đó → không chặn
    # Hồ sơ nhân vật chính có [chờ bổ sung] và chương này đụng thực thể đó → chặn
    ...
```

**Khối lượng**: nhỏ (khoảng 2 giờ)

---

### Issue #7 - thiếu mỏ neo xuyên quyển tối thiểu sau khi xong quyển hiện tại (P2)

**Bằng chứng hiện trạng**:

`Dàn-ý/Tổng-cương.md:46-62`:

```
| Số quyển | Tên quyển | Phạm vi chương | Xung đột cốt lõi | Cao trào cuối quyển |
| 1 | Nợ Diêm Vương | Chương 1-50 | <đã điền> | <đã điền> |
| 2 | | Chương 51-100 | | |
...
| 20 | | Chương 951-1000 | | |
```

Bảng phục bút chỉ có 2 phục bút cốt lõi + 1 dòng trống.

**Ảnh hưởng**: LLM ở giai đoạn plan không có tầm nhìn xuyên quyển, mỗi lần mở quyển mới đều quy hoạch từ đầu, có thể đứt với cam kết/phục bút giai đoạn trước.

**Phương án sửa**:

1. **Không sinh dòng V2-V20 ngay lúc init** (tránh một đống bảng trống gây rối mắt)
2. Định nghĩa Phase 7 là việc **ghi ngược mỏ neo xuyên quyển tối thiểu** sau khi quy hoạch quyển hiện tại thành công, không phải tự quy hoạch chi tiết quyển sau:
   - Điều kiện kích hoạt: `webnovel-plan` đã hoàn thành quy hoạch quyển hiện tại, và artifacts quy hoạch của quyển đã đầy đủ/qua kiểm chứng
   - Nội dung ghi ngược: chỉ điền `Tên quyển`, `Xung đột cốt lõi`, `Cao trào cuối quyển` của V+1
   - Vị trí ghi: dòng quyển sau trong `Dàn-ý/Tổng-cương.md`; chưa có thì thêm một dòng
3. Bảng phục bút thêm có giới hạn: mỗi lần `webnovel-plan` xong quy hoạch một quyển, chỉ thêm các mục mà đầu ra quy hoạch hiện tại đưa ra tường minh có cấu trúc:
   - Phục bút mới
   - open loops tiếp tục mở
4. Cấm rõ ràng:
   - Không suy ra phục bút hay vòng mở từ văn bản tự do
   - Không sinh dàn ý chi tiết quyển sau
   - Không sinh beat sheet quyển sau
   - Không sinh timeline quyển sau
   - Không sinh sẵn dòng trống V2-V20

Đường này hợp luồng viết nhất: khi xong quy hoạch quyển hiện tại, hệ thống chỉ cố định các cam kết xuyên quyển cần thiết vào tổng cương, chừa không gian sáng tạo cho lúc quy hoạch chính thức quyển sau.

**Tiêu chuẩn nghiệm thu**:

```python
def test_plan_flow_writes_minimal_next_volume_anchor(tmp_path):
    plan_volume(tmp_path, volume=1)  # ở đây đại diện cho việc webnovel-plan hoàn thành quy hoạch V1
    # Xong thì tổng cương phải tự có thêm mỏ neo tối thiểu V2 (V3-V20 không có/không điền sẵn)
    summary = (tmp_path / "Dàn-ý" / "Tổng-cương.md").read_text(encoding="utf-8")
    assert "| 2 |" in summary
    v2_line = [l for l in summary.split("\n") if l.startswith("| 2 |")][0]
    assert v2_line.count("|") == 6
    assert "Quyển-2-Dàn-ý-chi-tiết.md" not in list_outline_files(tmp_path)
    assert "Quyển-2-Bảng-tiết-tấu.md" not in list_outline_files(tmp_path)
    assert "Quyển-2-Dòng-thời-gian.md" not in list_outline_files(tmp_path)

def test_plan_flow_appends_only_structured_foreshadow_items(tmp_path):
    plan_volume(tmp_path, volume=1, structured_foreshadow=[
        {"type": "new_foreshadowing", "text": "dấu đỏ ở mặt sau khế ước nợ vẫn chưa được giải thích"},
        {"type": "continued_open_loop", "text": "thân phận Tô Vân và nguồn gốc Nợ Diêm Vương vẫn chưa khép"},
    ])
    summary = (tmp_path / "Dàn-ý" / "Tổng-cương.md").read_text(encoding="utf-8")
    assert "dấu đỏ ở mặt sau khế ước nợ vẫn chưa được giải thích" in summary
    assert "thân phận Tô Vân và nguồn gốc Nợ Diêm Vương vẫn chưa khép" in summary
```

**Khối lượng**: trung bình (khoảng 4 giờ, gồm sửa prompt / quy trình `webnovel-plan`)

---

### Issue #8 - mẫu ai_flavor thẩm định phát hiện không chảy ngược về anti_patterns (P2)

**Bằng chứng hiện trạng**:

`Linh-Thạch-Trang/.story-system/anti_patterns.json`: cả 10 mục đều từ khởi tạo kho reference (trường "Độc điểm" của GR-011 / NR-077 / CH-072 / SP-087 / RS-002).

Các ai_flavor mà báo cáo thẩm định chương 2 bắt được:
- Bài tỉ ba lần liên tiếp "người duy nhất biết X"
- Liệt kê ba đoạn "mảnh thứ nhất / mảnh thứ hai / mảnh thứ ba"

**Các mẫu này không vào anti_patterns.json**. Chương về sau không có danh sách cần né kiểu "mẫu câu chương trước đã bị chỉ ra thì đừng lặp lại".

**Phương án sửa**:

1. Trong `webnovel-writer/scripts/data_modules/review_schema.py` (hoặc chỗ tương ứng), sau khi lưu bền báo cáo thẩm định thì thêm hook:
   ```python
   if issue["category"] == "ai_flavor" and issue["severity"] in ("medium", "high", "critical"):
       anti_patterns_store.append({
           "text": issue["evidence"][:200],
           "source_table": "review_extracted",
           "source_id": f"ch{chapter:04d}_issue_{issue_idx}",
           "category": issue["category"],
           "added_at": now_iso(),
       })
   ```
2. Trước khi viết chương, brief chèn danh sách `text` của anti_patterns làm "mẫu cần né"
3. Thêm cơ chế khử trùng (cùng evidence không nhập kho lặp)

**Tiêu chuẩn nghiệm thu**:

```python
def test_ai_flavor_review_issue_added_to_anti_patterns(tmp_path):
    save_review_report(tmp_path, chapter=2, issues=[{
        "category": "ai_flavor",
        "severity": "medium",
        "evidence": "Người duy nhất biết công thức lãi kép. Người duy nhất biết..."
    }])
    patterns = json.loads((tmp_path / ".story-system" / "anti_patterns.json").read_text())
    assert any("Người duy nhất biết" in p["text"] for p in patterns)
    assert any(p["source_id"].startswith("ch0002_") for p in patterns)
```

**Khối lượng**: nhỏ (khoảng 2 giờ)

---

## 5. Phương án hồi quy tổng thể

Xong việc bắt buộc phải đạt:

1. `pytest --no-cov` đạt hết (hiện 508 test)
2. Chạy lại thư mục Linh Thạch Trang bằng quy trình init (tạo mới `Linh-Thạch-Trang-2`) - kiểm chứng:
   - Không sinh `Nhóm-nhân-vật-chính.md`, `Bàn-tay-vàng.md`, `Thể-loại-kết-hợp-Logic-dung-hợp.md`, `Kế-hoạch-điểm-sảng.md`
   - Không sinh thư mục rỗng
3. Viết lại chương 1 một lần, so sánh brief:
   - Bắt buộc có trường `chapter_directive`
   - dynamic_context có ít nhất 1 mục liên quan "vay mượn/giấy vay/tiền lãi"
   - chapter_focus đến từ goal của chương 1 trong dàn ý
4. Viết xong chương 1 thì thẩm định → cố ý tạo mẫu câu ai_flavor → xác nhận anti_patterns.json có thêm mục mới
5. Xong và kiểm chứng quy hoạch quyển 1 → tổng cương chỉ được ghi ngược tên quyển / xung đột cốt lõi / cao trào cuối quyển của V2; không được sinh dàn ý chi tiết, beat sheet, timeline của V2, cũng không được điền sẵn dòng trống V3-V20
6. Khi đầu ra quy hoạch quyển hiện tại có phục bút mới / vòng mở kéo dài có cấu trúc tường minh → bảng phục bút của tổng cương thêm các mục có cấu trúc đó; ám chỉ trong văn bản tự do không được suy ra rồi thêm vào
7. Hồ sơ nhân vật chính giữ `[chờ bổ sung]` rồi viết chương 50 (đụng nhân vật đó) → phải chặn

---

## 6. Rủi ro và hạn chế đã biết

- Việc phân tích outline ở #1 phụ thuộc định dạng khối chương markdown ổn định. Nếu plan agent xuất biến thể định dạng (như tiêu đề dùng `Chương 1` vs `Chương một`) thì cần tương thích. Đề nghị outline_extractor dùng regex khớp mọi biến thể `Chương\s*\d+`.
- Quét giữ chỗ ở #6 có thể báo nhầm dấu ngoặc vuông trong văn bản thật (như "\[nguyên văn\]"). Đề nghị có danh sách trắng + siết mẫu (phải có chữ "chờ" mới tính là giữ chỗ).
- Việc ghi ngược V+1 ở #7 phải giữ ranh giới mỏ neo tối thiểu. Đề nghị chỉ nhận tên quyển / xung đột cốt lõi / cao trào cuối quyển mà sản phẩm quy hoạch hiện tại xuất có cấu trúc, không viết rộng từ văn bản tự do, cũng không sinh quy hoạch chi tiết quyển sau; dàn ý chi tiết, beat sheet, timeline thật sự của quyển sau để tới khi người dùng vào quy hoạch quyển đó mới cho ra.
- Có thể tương tác với phần gương protagonist_state đã sửa (f58d657) sau khi #1 bật directive: trong directive có time_anchor, trong state.protagonist_state có location.last_chapter, hai thứ không được ghi lẫn. Khi hiện thực #1 cần tách không gian tên tường minh.

---

## 7. Không nằm trong phạm vi spec này

| Loại | Ví dụ | Trách nhiệm |
|------|------|------|
| Lỗi văn của chính đầu ra LLM | Mùi AI, hành động quen tay quá dày, lặp mẫu câu | Agent thẩm định đã bắt |
| Siêu dữ liệu dự án người dùng chưa điền lúc init | heroine_names rỗng | Trách nhiệm người dùng, UI nên nhắc |
| Chọn mô hình / cỡ cửa sổ ngữ cảnh | Sinh một lần không đủ chương dài → cập nhật gia tăng | Tầng mô hình/nền tảng |
| Gọi data agent chậm (thử lại do NOT_FOUND) | Xem `data_agent_timing.jsonl` | Đã sửa nguyên nhân chính ở f58d657 |

---

## 8. Thứ tự thực hiện đề nghị (khởi công được ngay)

1. Hiện thực `load_chapter_execution_directive()` trong `chapter_outline_loader.py` trước, dùng fixture tối thiểu phủ việc trích trường của chương 1 trong dàn ý chi tiết.
2. Nối `chapter_directive` vào phần lắp brief của `story_system.py` / `story_system_engine.py`, và để `chapter_focus` ưu tiên lấy `directive.goal`.
3. Cập nhật `webnovel-write/SKILL.md`, xếp "Ràng buộc cứng của chương / CBN-CPNs-CEN / Vùng cấm của chương" trước `dynamic_context`.
4. Thêm chẩn đoán placeholder query cho `story_system.py`, và cập nhật đồng bộ yêu cầu query thật trong ba skill `webnovel-plan`, `webnovel-write`, `webnovel-review`.
5. Thêm xếp hạng reference chapter-aware trong `story_system_engine.py`, dùng `goal/key_entities/strand/antagonist_tier` ảnh hưởng thứ tự.
6. Sửa danh sách sinh mẫu của `init_project.py` và `webnovel-init/SKILL.md`, xong trước các test một nhân vật chính / không có nữ chính / cắt mẫu chết.
7. Thêm `placeholder_scanner.py` và `webnovel.py placeholder-scan`, hiện thực quét toàn dự án trước, rồi nối cảnh báo ở plan.
8. Nối placeholder guardrail vào kiểm tra trước khi write, dùng thực thể liên quan chương hiện tại để thu hẹp phạm vi chặn.
9. Sửa mẫu tổng cương và `webnovel-plan/SKILL.md`, bỏ dòng trống V2-V20 sinh sẵn; sau khi quy hoạch quyển hiện tại xong và được kiểm chứng, chỉ ghi ngược tên quyển / xung đột cốt lõi / cao trào cuối quyển của V+1, và chỉ thêm phục bút mới / vòng mở kéo dài mà đầu ra quy hoạch hiện tại đưa ra tường minh có cấu trúc.
10. Thêm luồng `ai_flavor` → `anti_patterns.json` và khử trùng trong `review_schema.py`, rồi kiểm chứng brief chương sau đọc được mẫu cần né trích từ review.
