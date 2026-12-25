# Tài liệu thiết kế Webnovel-Writer Harness v6

> Ngày: 2026-04-02 (cập nhật: 2026-04-09)
> Trạng thái: bản thảo v7 (v6 + sửa cho khớp hiện thực, Phase 1/2A/3/4 đã hoàn thành)
> Dựa trên: phản hồi người dùng + phân tích token ở issue#5 + danh sách 23 vấn đề

---

## 1. Mục tiêu tối hậu

Viết ra một bộ truyện mạng dài kỳ (500-2000 chương), hỗ trợ nhiều thể loại chủ lưu. Yêu cầu:
- Văn phong tốt, giảm mùi AI
- Cốt truyện thăng trầm, bất ngờ (AI chủ đạo ý tưởng, tác giả duyệt sau)
- Ngữ cảnh dài mà vẫn giữ văn phong và không quên thiết lập
- Cộng tác người-máy hoàn thiện, tác giả chèn được linh cảm
- Hệ thống ổn định, giảm tiêu hao ngữ cảnh
- Cơ chế cải thiện lỗi phù hợp

## 2. Nguyên tắc cốt lõi

- **Bản thân Claude Code là harness** - không dựng thêm tầng điều phối, tận dụng năng lực gốc (/resume, Task, cô lập agent con, compaction tự động)
- **Dàn ý quyển là harness** - cho AI viết đủ ràng buộc, tránh lệch hướng, mất kiểm soát, quên
- **Trí nhớ là nền tảng** - chống quên thiết lập nhờ hệ thống trí nhớ, không nhờ nút dàn ý
- **Ưu tiên phép trừ** - cắt khâu không tạo giá trị, thay vì chồng thêm quy trình

### 2.1 Phi mục tiêu của lượt này (Out of Scope for v6 Migration Baseline)

Các việc sau đã chốt hướng nhưng **không nằm trong đường cơ sở chuyển đổi v6**, tránh scope creep:

- **Triển khai đầy đủ Plan schema** - bản thảo trường dàn ý chương chỉ để tham khảo, tái cấu trúc skill plan xếp ở Phase 6
- **Đưa ví dụ mẫu vào toàn bộ References** - phương pháp luận P0 bổ sung trước, P1 cho phép lặp về sau
- **Tái cấu trúc lưu trữ tầng dưới của Memory** - Phase 5, trước mắt đóng băng hợp đồng v0 là đủ
- **Cơ chế mài giũa lặp của Init** - chờ chi tiết hóa phương án init, không chặn mạch chính
- **Cơ chế Anti-AI mới vượt khỏi danh sách đen** - Phase 7, hiện dùng chiều ai_flavor của reviewer đỡ trước

Ưu tiên lượt này: **gom quy trình chính (bỏ → gộp → đóng băng giao diện) + đạt tiêu chuẩn kết thúc chuyển đổi**.

---

## 3. Danh sách vấn đề (23 mục)

### 3.1 Init

| # | Vấn đề | Nguyên nhân gốc |
|---|------|------|
| 1 | Tệp tham khảo nặng cấu trúc nhẹ ví dụ | Dạy "định dạng" mà không dạy "gu", LLM biết điền trường nào nhưng không biết nội dung thế nào là hay |
| 2 | Thiếu chuẩn mực theo thể loại | Không có trích đoạn truyện thật kiểu "sổ thế giới tốt trông thế nào" làm few-shot |
| 3 | Sinh ra rồi không lặp được | Tổng cương, bộ thiết lập sinh một lần là xong, không có vòng mài giũa |

### 3.2 Plan

| # | Vấn đề | Nguyên nhân gốc |
|---|------|------|
| 4 | Ràng buộc "chuyện gì xảy ra" thay vì "hướng và ranh giới" | Dàn ý chương viết "nhân vật chính cứu cô bé tên Đóa Đóa" → đổ hết cho AI viết → lộ trước cốt truyện |
| 5 | Thiếu định nghĩa chức năng tự sự cấp quyển | Mỗi chương giữ vai gì trong quyển (khởi/thừa/chuyển/hợp) không rõ |
| 6 | Ràng buộc thời gian quá lộ | Mốc thời gian, đếm ngược viết thẳng trong dàn ý chương, AI nhắc đi nhắc lại trong chính văn |
| 7 | Tỷ lệ Strand viết cứng 60/20/20 | Mỗi thể loại một nhịp, truyện mạt thế và truyện ngọt sủng không thể như nhau |
| 8 | Không rõ hạ nguồn dùng được bao nhiêu trong bốn tầng sản phẩm | Bảng tiết tấu, dòng thời gian, dàn ý quyển, dàn ý chương - giai đoạn write thật sự chỉ dùng dàn ý chương |
| 9 | Sinh 10 chương/lô chất lượng giảm dần | Mấy chương cuối dễ rập khuôn |

### 3.3 Write

| # | Vấn đề | Nguyên nhân gốc |
|---|------|------|
| 10 | Dây chuyền quá nặng | 8 bước + ghi nhận workflow, lượng lớn token tốn vào quản lý quy trình thay vì viết |
| 11 | context-agent là hố đen token | Đổ hết mọi dữ liệu, xuất gói thực thi khổng lồ |
| 12 | Thẩm định tốn nhiều mà cho ra ít | 6 checker mỗi cái một context riêng, chấm 90 điểm mà người dùng thấy rất tệ |
| 13 | Bắt buộc tăng cường anti-AI | Danh sách đen chỉ chặn được tật nói đã biết, không chặn được mùi AI ở tầng cấu trúc tự sự/diễn đạt cảm xúc/nhịp |
| 14 | data-agent quá nặng | 9 bước con, gom vào module trí nhớ thiết kế thống nhất |
| 15 | Viết và ghi ngược dính nhau | Ghi ngược lỗi là kẹt cả chuỗi, nhưng thời điểm ghi ngược không đổi (phải xong trước chương sau) |
| 16 | workflow_manager + skill resume lãng phí | /resume gốc của Claude Code đủ khôi phục phiên gián đoạn |

### 3.4 Trí nhớ

| # | Vấn đề | Nguyên nhân gốc |
|---|------|------|
| 17 | 6 loại lưu trữ quá phân tán | state.json / index.db / scratchpad / summaries / vectors / snapshots mỗi cái tự đọc ghi |
| 18 | Phân tầng không hợp trực giác viết | Nên phân cấp theo tính thời sự: gần (chi tiết) → trung hạn (tóm tắt) → xa (dữ kiện còn hoạt động) |
| 19 | Dòng thời gian chưa phải trục chỉ mục | Mọi trí nhớ phải treo trên dòng thời gian, hỗ trợ hỏi "ở chương N nhân vật đang ở trạng thái nào" |
| 20 | Cần nêu rõ loại trí nhớ | Trạng thái nhân vật (biến đổi), quy tắc thế giới (ổn định), phục bút (có vòng đời), dòng thời gian (tăng đơn điệu) |

### 3.5 Cấp hệ thống

| # | Vấn đề | Nguyên nhân gốc |
|---|------|------|
| 21 | Định dạng prompt Skill/Agent lộn xộn | Thiếu mẫu thống nhất, mỗi tệp tổ chức một kiểu, LLM không nắm được trọng điểm |
| 22 | Tài liệu tham khảo cần dọn và bổ sung | Bỏ phần thừa, bổ sung phương pháp luận (gồm trích đoạn truyện thật làm ví dụ đạt/tránh) |
| 23 | Tiêu hao token quá cao | Mỗi chương 3-5 triệu, thẩm định chiếm phần lớn nhưng cho ra ít nhất |

---

## 4. Hướng thiết kế đã xác nhận

### 4.1 Các mục bỏ đi

| Bỏ | Thay bằng |
|------|------|
| workflow_manager.py | /resume gốc của Claude Code |
| resume skill | /resume gốc của Claude Code |
| Step 2B (bước thích ứng văn phong độc lập) | Gộp vào Step 4 trau chuốt |
| 6 checker agent độc lập | Gộp thành 1 agent thẩm định |
| Cơ chế chấm điểm thẩm định | Đổi sang xuất danh sách vấn đề cụ thể theo kiểu code review |
| memory_scratchpad.json (hệ trí nhớ dài hạn) | Thiết kế lại module trí nhớ thống nhất dựa trên bản remote không có trí nhớ dài hạn |

### 4.2 Quy trình Write (mới)

```
Step 0.5 kiểm tra trước
  → Step 1 thu thập ngữ cảnh (context-agent, chế độ research)
  → Step 2 phác thảo
  → Step 3 thẩm định (một agent, định dạng code review)
  → Step 4 trau chuốt + thích ứng văn phong + anti-AI
  → Step 5 ghi ngược dữ liệu (module trí nhớ thống nhất, gọi một lần)
  → Step 6 sao lưu Git
```

**Mô hình trạng thái chương (tiến đơn điệu, không thể lùi):**

| Trạng thái | Điều kiện vào | Cho kết thúc phiên | Cho bắt đầu chương sau | Cho git backup |
|------|----------|:---:|:---:|:---:|
| `chapter_drafted` | Step 2 hoàn thành, đã có bản nháp chính văn | ✅ | ❌ | ❌ |
| `chapter_reviewed` | Step 3-4 hoàn thành, blocking về 0 và kiểm lại anti-AI đạt | ✅ | ❌ | ❌ |
| `chapter_committed` | Step 5 hoàn thành, ghi ngược trí nhớ thành công | ✅ | ✅ | ✅ |

Quy tắc đẩy trạng thái:
- Do Step 2/4/5 đẩy khi hoàn thành từng bước, ghi vào `state.json.progress.chapter_status[NNNN]`
- Step 5 thất bại không quay lui Step 1-4, chương dừng ở `chapter_reviewed`, không được bắt đầu chương sau
- Cho phép kết thúc phiên khi còn nợ ghi ngược, nhưng phiên sau phải làm xong Step 5 trước
- Cửa truy vấn: `python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" state get-chapter-status --chapter {N}`

### 4.3 Context-Agent (chế độ mới)

Từ "đổ hết một lần → xuất gói thực thi khổng lồ" đổi sang chế độ research:

1. Gọi giao diện gộp của module trí nhớ → lấy ngữ cảnh nền (mục tiêu dàn ý chương, trạng thái nhân vật, phục bút chưa đóng)
2. Suy nghĩ: chương này còn cần thông tin gì thêm?
3. Gọi giao diện độc lập của module trí nhớ để bổ sung khi cần (lịch sử một nhân vật, một quy tắc thế giới, đoạn kết chương trước)
4. Xác nhận đủ thông tin → xuất chỉ dẫn viết theo định dạng cố định

### 4.4 Thẩm định (chế độ mới)

- Mặc định 1 agent, nạp một lần chính văn + trạng thái nhân vật/quy tắc thế giới trong trí nhớ
- Định dạng đầu ra là danh sách vấn đề có cấu trúc (kiểu code review)
- **Chừa cửa tách**: nếu đo thực tế thấy tỷ lệ phát hiện ai_flavor giảm rõ hoặc một lần nạp quá tải ngữ cảnh, cho phép thêm một lượt kiểm chuyên đề nhẹ thứ hai (như chỉ chiều ai_flavor), nhưng không quay lại chế độ 6 agent:

**Schema tối thiểu:**

```json
{
  "issues": [
    {
      "severity": "critical | high | medium | low",
      "category": "continuity | setting | character | timeline | ai_flavor | logic | pacing | other",
      "location": "đoạn 3",
      "description": "Nhân vật chính dùng năng lực 'xxx' đã mất ở chương 15",
      "evidence": "Nguyên văn: 'Tiêu Viêm thúc đấu kỹ xxx' vs trí nhớ: chương 15 đã mất năng lực này",
      "fix_hint": "Đổi sang dùng năng lực yyy hiện có",
      "blocking": true
    }
  ],
  "blocking_count": 1,
  "summary": "Phát hiện 1 vấn đề chặn, 2 vấn đề ưu tiên cao"
}
```

**Quy tắc chặn:**
- Vấn đề `blocking=true` thay cho ngữ nghĩa `timeline_gate` cũ - còn bất kỳ blocking issue nào thì không được vào Step 4
- `severity=critical` mặc định `blocking=true`; các severity còn lại do agent thẩm định phán đoán

**Vòng lặp sửa blocking:**
- Khi có blocking issue, quy trình chính (không phải reviewer) sửa vấn đề tương ứng
- Sửa xong phải chạy lại Step 3 (thẩm định đầy đủ), xác nhận blocking về 0
- Nếu người dùng ghi đè rõ ràng (như phán đoán là báo nhầm) thì bỏ qua thẩm định lại, vào thẳng Step 4, nhưng phải ghi lý do ghi đè trong review report

**Lắng đọng chỉ số (nhẹ):**
- Kết quả mỗi lần thẩm định ghi vào `index.db.review_metrics`, các trường: `chapter, issues_count, blocking_count, categories, severity_counts, timestamp`
- Dùng để quan sát xu hướng (N chương liên tiếp lặp lại một loại vấn đề → báo vấn đề mang tính hệ thống)
- `overall_score` giữ làm **trường tương thích phái sinh** (tính theo điểm trừ severity_weighted), chỉ dùng xếp hạng/xu hướng, **không dùng để quyết định gate**
- Quyết định gate luôn căn cứ `blocking=true` và chi tiết issue
- Schema ghi kho lấy bản đóng băng của `review-schema.md` làm chuẩn; quan sát logic chủ yếu dùng trường nhẹ (issues_count/blocking_count/categories), ghi vật lý được giữ trường tương thích (overall_score/dimension_scores), chờ dashboard/consumer chuyển xong mới xét cắt bỏ

**Phân chia trách nhiệm anti-AI:**
- **Step 3 lo phát hiện** vấn đề anti-AI (category="ai_flavor"), đưa vào danh sách vấn đề
- **Step 4 lo sửa** - tiêu dùng ai_flavor issue của Step 3, sửa từng mục
- **Step 4 sửa xong phải kiểm lại độc lập** - đường mặc định: chạy lại `reviewer`, chỉ bật chiều `ai_flavor`. Step 4 không được tự phán pass/fail
- Phương án kiểm tra thay thế phải thỏa đồng thời mọi điều kiện sau mới coi là tương đương:
  1. Chạy độc lập với Step 4 (quy trình trau chuốt không được tự phán)
  2. Đầu ra JSON có cấu trúc (có `blocking_count`)
  3. Kết quả ghi đĩa được, truy vết được (ghi vào `.webnovel/tmp/`)
- Lý do: tránh thiên lệch vòng kín "tự sửa, tự bảo đạt"

### 4.5 Module trí nhớ (giao theo hai giai đoạn)

**Giai đoạn A: hợp đồng giao diện (chốt trước, không phụ thuộc hiện thực lưu trữ)**

Bên tiêu dùng tầng trên (context-agent, data-agent, agent thẩm định) chỉ phụ thuộc hợp đồng sau:

**v0 (đã hiện thực, hiện đóng băng):**

> Giao diện v0 đã hiện thực qua `memory_contract.py` (Protocol + định nghĩa kiểu) và `memory_contract_adapter.py` (adapter), cửa CLI là lệnh con `webnovel.py memory-contract`. context-agent đang dùng.

```python
# Giao diện gộp
memory.commit_chapter(chapter: int, result: dict) -> CommitResult
memory.load_context(chapter: int, budget_tokens: int) -> ContextPack

# Giao diện độc lập (chế độ research của context-agent gọi khi cần)
memory.query_entity(entity_id: str) -> EntitySnapshot
memory.query_rules(domain: str) -> list[Rule]
memory.read_summary(chapter: int) -> str
memory.get_open_loops(status: str = "active") -> list[OpenLoop]
memory.get_timeline(from_ch: int, to_ch: int) -> list[TimelineEvent]
```

**v1 (mục tiêu tăng cường của Phase 3, đóng băng v0 rồi mới lặp tiếp):**

- `result: dict` của `commit_chapter` → thay bằng `CommitPayload` có kiểu (nêu rõ trường: chapter_file, review_result, entities, summary, v.v.)
- `load_context` thêm tham số `intent: Literal["draft", "review", "repair"]`, cắt nội dung trả về theo ý định
- `domain: str` của `query_rules` → chi tiết hóa thành `domain: str, scope: str = "all"` để lọc theo miền con
- Mọi cấu trúc trả về thống nhất có siêu dữ liệu cắt ngang: `source`, `chapter_range`, `confidence`

Việc nâng v0 → v1 không ảnh hưởng prompt tầng trên, chỉ ảnh hưởng tham số CLI và độ phong phú của trường trả về.

**Giai đoạn B: hiện thực lưu trữ (làm sau)**

Hướng đã xác nhận:
- Phân tầng theo tính thời sự: gần (chi tiết) → trung hạn (tóm tắt) → xa (dữ kiện còn hoạt động)
- Dòng thời gian làm trục chỉ mục
- Loại trí nhớ: trạng thái nhân vật (biến đổi), quy tắc thế giới (ổn định), phục bút (có vòng đời)
- Phương án hiện thực cụ thể tạm gác, chờ suy nghĩ thêm

### 4.6 Plan (hướng tái cấu trúc ràng buộc dàn ý chương)

Dàn ý chương với vai trò harness cho write đủ ràng buộc, nhưng hình thức ràng buộc phải đổi:
- **Ràng buộc "hướng và ranh giới"**, không ràng buộc "cụ thể xảy ra chuyện gì"
- **Ẩn ràng buộc thời gian** - không viết chết mốc thời gian trong dàn ý chương, truyền gián tiếp qua hệ thống trí nhớ, viết xong mới kiểm tra
- **Tỷ lệ Strand đặt sẵn theo thể loại**, không viết cứng 60/20/20
- **Chức năng tự sự cấp quyển** - mỗi chương cần ghi vai tự sự của nó trong quyển (khởi/thừa/chuyển/hợp)
- Thiết kế trường cụ thể của dàn ý chương chờ chốt

**Bản thảo trường tối thiểu của dàn ý chương (chờ kiểm chứng):**

Tầng nội dung (bản thân dàn ý chương):
```json
{
  "chapter_goal": "Nhân vật chính vượt thử thách vào Học viện Già Nam",
  "must_payoff": ["phục bút đan dược chôn ở chương 3"],
  "forbidden_turns": ["nhân vật chính không được lộ thẳng thân phận ẩn"],
  "narrative_role_in_arc": "thừa",
  "strand_profile": "main_heavy",
  "time_pressure_source": "hạn chót nhập học"
}
```

Tầng chiến lược tiêu dùng (điều khiển cách đưa dàn ý chương cho AI viết, không thuộc nội dung truyện):
```json
{
  "writer_exposure_policy": {
    "verbatim_fields": ["chapter_goal", "must_payoff", "forbidden_turns"],
    "transform_fields": {
      "narrative_role_in_arc": "chuyển thành gợi ý nhịp ngầm, không nói thẳng là 'thừa'",
      "time_pressure_source": "chỉ làm căn cứ kiểm tra, không nhắc thẳng con số cụ thể hay đếm ngược trong chính văn"
    }
  }
}
```

Giải thích:
- `chapter_goal`: nêu hướng chứ không lộ cốt truyện, không viết "nhân vật chính cứu cô bé tên Đóa Đóa"
- `forbidden_turns`: nêu rõ ranh giới, tránh lệch hướng
- `strand_profile`: thay tỷ lệ số viết cứng, trọng số cụ thể do genre-profiles định nghĩa (như `main_heavy` = tuyến chính 70%+, `balanced` = cân bằng, `relationship_heavy` = tuyến tình cảm chủ đạo)
- `writer_exposure_policy`: độc lập với tầng nội dung, context-agent diễn giải khi tiêu dùng, bản thân schema dàn ý chương không trộn logic truyền tải

### 4.7 Mẫu thống nhất cho prompt Skill/Agent

Mỗi tệp skill/agent viết theo cấu trúc cố định:

```
1. Danh tính và mục tiêu
2. Công cụ và script dùng được (kèm cách gọi)
3. Chuỗi tư duy (ReAct / khác)
4. Đầu vào
5. Quy trình thực thi (mỗi bước: đầu vào → hành động → đầu ra)
6. Ranh giới và vùng cấm
7. Danh sách kiểm tra
8. Định dạng đầu ra
9. Xử lý lỗi
```

### 4.8 Tài liệu tham khảo

**Xóa**: tham chiếu thừa, tài liệu đã bỏ, tham chiếu shared trùng lặp (tổng 13 tệp)

**Bổ sung** (P0, 16 mục):
- Thiết kế phản diện, phản diện đối gương, bậc thang đối thủ, động lực học quan hệ nhân vật
- Thiết kế dòng thời gian, nhịp thăng cấp trường thiên, áp lực phản diện tăng dần, chôn và thu hồi phục bút
- Tuyến tình cảm tăng tiến, che giấu và lộ thân phận
- Cách viết cảnh mập mờ/tát mặt/đảo chiều/đối đầu
- Móc câu mở chương, cliffhanger kết chương

**Yêu cầu**: tài liệu tham khảo bổ sung trích đoạn truyện thật theo tầng ưu tiên:
- **P0 (phương pháp luận then chốt)**: bắt buộc có trích đoạn truyện thật làm ví dụ đạt/tránh - móc câu sức hút đọc tiếp, cách viết đảo chiều, cảnh đối đầu và những phương pháp ảnh hưởng trực tiếp chất lượng viết
- **P1 (phương pháp luận thứ yếu)**: cho phép dùng ví dụ tự viết hoặc ví dụ trừu tượng trước, về sau thay dần bằng trích đoạn thật

**Cải tạo**: các tệp hiện có dưới genres/ và write/references/ đổi từ "mẫu cấu trúc" thành "phương pháp luận + ví dụ mẫu + phản ví dụ"

---

## 5. Vấn đề thiết kế chưa giải quyết

| # | Vấn đề | Trạng thái |
|---|------|------|
| 1 | Hiện thực cụ thể của module trí nhớ (phân tầng, lưu trữ, giao diện) | Tạm gác, chờ suy nghĩ thêm |
| 2 | Thiết kế trường cụ thể của dàn ý chương (thế nào là "hướng và ranh giới") | Đã có bản thảo tối thiểu (xem 4.6), chờ plan thực tế kiểm chứng rồi chốt |
| 3 | Cơ chế cụ thể của anti-AI (phương án vượt khỏi danh sách đen) | Chờ giải quyết khi thiết kế prompt viết |
| 4 | Định dạng cụ thể của chỉ dẫn viết do context-agent xuất | Chờ chi tiết hóa phương án write |
| 5 | Thu thập trích đoạn truyện thật cho tài liệu tham khảo | Chờ người dùng thu thập |
| 6 | Cơ chế mài giũa lặp của Init | Chờ chi tiết hóa phương án init |
| 7 | Có giữ bảng tiết tấu/dòng thời gian không | Chờ xác nhận hạ nguồn có dùng không |
| 8 | Cỡ lô tối ưu khi sinh hàng loạt dàn ý chương | Chờ thử nghiệm |
| 9 | Tăng cường hợp đồng Memory v0→v1 | Phase 3 chi tiết hóa: CommitPayload có kiểu, load_context thêm intent, cấu trúc trả về thêm siêu dữ liệu cắt ngang (xem mục tiêu v1 ở 4.5) |

---

## 6. Ước tính tối ưu token

> Dưới đây là ước lượng định hướng, cụ thể tùy độ dài chính văn, số lượt thẩm định, tỷ lệ trúng của research. Cần kiểm chứng bằng nhật ký chạy thật.

| Khâu | Hiện tại | Sau tối ưu (khoảng ước tính) | Tiết kiệm |
|------|------|--------|------|
| Thẩm định | ~2 triệu (6 agent × ~330 nghìn) | 300-500 nghìn (1 agent, gồm kiểm lại ai_flavor sau Step 4) | ~75-85% |
| Context-agent | ~500 nghìn (đổ hết) | 100-200 nghìn (tìm khi cần) | ~60-80% |
| Thích ứng văn phong | ~300 nghìn (Step 2B độc lập) | 0 (gộp vào trau chuốt) | 100% |
| Ghi nhận workflow | ~50 nghìn (16 lần CLI) | 0 (bỏ) | 100% |
| **Tổng mỗi chương** | 3-5 triệu | **ước tính 800 nghìn - 1,5 triệu** | ~60-70% |

Điều kiện giả định:
- Chính văn mỗi chương 2000-2500 chữ
- Thẩm định không có blocking phải làm lại
- Tỷ lệ trúng của chế độ research trong context-agent > 80%

---

## 7. Lộ trình thực hiện (đề nghị)

| Giai đoạn | Nội dung | Phụ thuộc | Trạng thái |
|------|------|------|------|
| Phase 1 | Bỏ workflow/resume + gộp thẩm định + gộp Step 2B | Không | **✅ Đã hoàn thành** |
| Phase 2A | Mẫu thống nhất cho prompt Skill/Agent + dọn tài liệu tham khảo (bỏ phần thừa) | Không | **✅ Đã hoàn thành** |
| Phase 2B | Tăng cường ví dụ mẫu cho tài liệu tham khảo (trích đoạn truyện thật) | Người dùng thu thập tư liệu | Chờ chốt |
| Phase 3 | Thiết kế hợp đồng giao diện module trí nhớ | Không | **✅ Đã hoàn thành** |
| Phase 4 | Tái cấu trúc chế độ research của context-agent | Phase 3 (hợp đồng) | **✅ Đã hoàn thành** |
| Phase 5 | Hiện thực lưu trữ module trí nhớ | Phase 3 (hợp đồng) + người dùng xác nhận thiết kế | Chờ chốt |
| Phase 6 | Tái cấu trúc ràng buộc dàn ý chương của Plan | Phase 4+5 | Chờ chốt |
| Phase 7 | Tăng cường anti-AI + tối ưu prompt viết | Phase 2A+4 | Chờ chốt |

Ghi chú: Phase 1/2A/3 khảo sát song song được, nhưng trước khi gộp cần một lần **đóng băng giao diện**, ưu tiên đóng băng hai mục sau:
- `review-schema` (định dạng đầu ra của reviewer + trường metrics ghi kho)
- `memory-contract CLI` (chữ ký giao diện module trí nhớ + kiểu trả về)

Đóng băng xong thì thay đổi prompt của Phase 1/2A mới có giao diện ổn định để dựa vào.

---

## 8. Tiêu chuẩn kết thúc chuyển đổi (Migration Exit Criteria)

Khi mọi điều kiện sau đều thỏa thì coi như chuyển đổi v6 hoàn tất:

1. **Trong repo không còn tham chiếu lúc chạy tới 6 checker** - trong prompt skill/agent không còn tên cũ như `continuity-checker`, `setting-checker`
2. **webnovel-write / webnovel-review đều chỉ đi luồng reviewer** - đường thẩm định duy nhất
3. **Mã liên quan `workflow_manager` đã gỡ hoàn toàn** - không sót import, lời gọi hay cấu hình
4. **Thuật ngữ legacy về 0 theo tầng**:
   - Tham chiếu lúc chạy (trong skill/agent/script): **0 chỗ**
   - Tham chiếu trên đường có hiệu lực của prompt/skill: **0 chỗ**
   - Fixture test / mẫu tương thích chuyển đổi: cho phép tồn tại, nhưng phải tập trung ở thư mục `evals/` hoặc `tests/`
   - Tài liệu lịch sử (docs/): cho phép tồn tại, nhưng phải gắn nhãn `[deprecated]`
5. **Ít nhất 1 dự án thật hoàn thành kiểm chứng 10 chương liên tiếp**, các chiều nghiệm thu:
   - Không có bất thường chặn quy trình (thông suốt toàn chuỗi plan → write → review → data)
   - Không rối khi ghi ngược trạng thái (chapter_status tiến đơn điệu, state.json / index.db khớp nhau)
   - Không lệch hợp đồng giữa review / write / data (đầu ra reviewer được review-pipeline phân tích đúng, sản phẩm data-agent đúng hợp đồng memory v0)
6. **Mô hình trạng thái chương đã triển khai vào state.json** - truy vấn được `chapter_drafted` / `chapter_reviewed` / `chapter_committed` qua CLI, việc đẩy trạng thái do Step 2/4/5 ghi nguyên tử
