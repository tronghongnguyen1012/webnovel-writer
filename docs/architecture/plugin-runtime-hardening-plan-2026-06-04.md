# Plugin Runtime Hardening Implementation Plan

> Ngày: 2026-06-04
> Trạng thái: bản nháp v1
> spec tương ứng: `docs/architecture/plugin-runtime-hardening-spec-2026-06-04.md`
> Phạm vi: tách spec thành kế hoạch kỹ thuật triển khai được, nghiệm thu được, lùi lại được, chú trọng nêu phạm vi sửa đổi và mặt ảnh hưởng

---

## 1. Mục tiêu

Kế hoạch này đưa `webnovel-writer` từ "chủ yếu dựa vào tài liệu Skill để ràng buộc quy trình" sang hình thái plugin "ranh giới then chốt được runtime kiểm chứng".

Sản phẩm cốt lõi:

1. `project_phase` / `project-status`: thống nhất cách suy ra giai đoạn dự án và tóm tắt trạng thái ngắn, giữ nghĩa báo cáo sức khỏe sáng tác tổng quan của `status_reporter.py` hiện có.
2. `/webnovel-doctor`: kiểm tra sức khỏe dự án theo giai đoạn, xem thư mục, tệp, cơ sở dữ liệu, RAG, phụ thuộc Python, cấu hình Dashboard, và đưa gợi ý sửa.
3. `artifact_validator`: kiểm tra thống nhất sản phẩm agent, tránh trôi trường và lỗi schema.
4. `write-gate`: kiểm tra theo lô ở ba ranh giới tự nhiên: trước khi viết, trước commit, sau commit.
5. `projection_log`: tách dữ kiện commit khỏi nhật ký chạy projection.
6. `projections retry/replay`: projection lỗi thì chạy bù được.
7. Bổ sung hợp đồng Skill / Agent: thu gọn frontmatter, description, tools, ràng buộc đầu ra theo quy chuẩn `plugin-dev` chính thức.
8. Behavior evals và package validator: kiểm chứng hành vi plugin và tính nhất quán của bản phát hành.
9. Hook nhẹ tùy chọn: nhắc trạng thái ở SessionStart và nhắc / chặn dự phòng hành động nguy hiểm ở PreToolUse.

---

## 2. Nguyên tắc triển khai

### 2.1 Quan sát trước, chặn sau, rồi mới chuyển đổi

Thứ tự bắt buộc:

1. Cung cấp khả năng chẩn đoán chỉ đọc trước.
2. Rồi thêm phần chặn bằng schema / gate.
3. Cuối cùng mới xử lý projection log và replay.

Như vậy giảm được cú sốc của một lần sửa lớn lên quy trình viết hiện có.

### 2.2 Không làm hỏng dự án người dùng hiện có

Mọi năng lực mới mặc định tương thích dữ liệu cũ:

- Giữ cấu trúc `.story-system/commits/*.commit.json` hiện có.
- Giữ `projection_status` trong commit ít nhất một chu kỳ phiên bản.
- `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json` tiếp tục là projection / read-model.
- Dashboard tương thích trường cũ trước, rồi dần đọc projection log mới.

### 2.3 Theo `plugin-dev` chính thức

Mọi thay đổi thành phần plugin phải theo:

```text
C:\Users\lcy\.claude\plugins\marketplaces\claude-plugins-official\plugins\plugin-dev
```

Yêu cầu áp dụng:

- Cấu trúc plugin theo `plugin-structure`.
- Skill theo `skill-development`, giữ `SKILL.md` gọn, quy tắc chi tiết để trong `references/`.
- Command theo `command-development`.
- Agent theo `agent-development`.
- Hook theo `hook-development`, `hooks/hooks.json` cấp plugin dùng định dạng wrapper.
- Sau mỗi lượt sửa thành phần plugin, kiểm tra manifest, skills, agents, hooks, README, LICENSE, tính di động của đường dẫn theo cách của `plugin-validator`.

### 2.4 Mỗi giai đoạn lùi lại độc lập được

Mỗi giai đoạn nên cố gắng:

- Thêm tệp mới nhiều hơn sửa tệp cũ.
- Cửa vào cũ tiếp tục chạy.
- Lệnh con CLI mới lỗi không ảnh hưởng lệnh cũ.
- Lùi lại được bằng cách xóa cửa vào mới hoặc tắt hook.

### 2.5 Cửa vào mới thống nhất UTF-8

Mọi cửa vào CLI / hook / tiến trình con mới phải tương thích đường dẫn có ký tự ngoài ASCII trên Windows:

- Cửa vào CLI gọi `enable_windows_utf8_stdio()` hoặc logic tương đương.
- Đọc ghi tệp khai báo `encoding="utf-8"`.
- hook / tiến trình con dùng `python -X utf8` hoặc đặt `PYTHONUTF8=1`.
- Không phụ thuộc bảng mã mặc định của hệ thống.

---

## 3. Thứ tự phụ thuộc tổng thể

```text
Phase 0 kiểm tra mốc nền
  ↓
Phase 1 project_phase + project-status + doctor
  ↓
Phase 2 artifact_validator
  ↓
Phase 3 write-gate
  ↓
Phase 4 projection_log
  ↓
Phase 5 projection retry/replay
  ↓
Phase 6 bổ sung hợp đồng skill / agent
  ↓
Phase 7 behavior evals
  ↓
Phase 8 package validator
  ↓
Phase 9 hooks
```

Giải thích:

- `project_phase` / `project-status` / `doctor` làm trước được, vì chúng chỉ đọc, rủi ro thấp nhất, và gates cùng hooks về sau đều dựa vào phase thống nhất.
- `artifact_validator` nên có trước `write-gate`, không thì gate sẽ viết trùng phần phán đoán schema.
- `projection_log` nên có trước retry/replay, không thì bản ghi lỗi không ổn định.
- hooks để sau, vì chúng thay đổi trải nghiệm phiên Claude Code.

---

## 4. Phase 0: Kiểm tra mốc nền và đóng băng kiểm thử

### 4.1 Mục tiêu

Trước khi đụng mã, xác nhận mốc chức năng hiện tại, tránh tái cấu trúc xong không biết hỏng ở đâu.

### 4.2 Phạm vi sửa đổi

Ưu tiên không sửa mã runtime, chỉ thêm hoặc cập nhật tài liệu / danh sách kiểm thử:

- `docs/architecture/plugin-runtime-hardening-plan-2026-06-04.md`
- Tùy chọn cập nhật `docs/README.md`

### 4.3 Đầu việc

1. Ghi lại bảng lệnh CLI hiện tại.
2. Ghi lại Skills, Agents, Dashboard API hiện có.
3. Chạy một nhóm test tối thiểu:
   - `test_webnovel_unified_cli.py`
   - `test_story_runtime_health.py`
   - `test_chapter_commit_service.py`
   - `test_event_projection_router.py`
   - `test_rag_adapter.py`
   - `test_dashboard_app.py`
4. Xác nhận repo hiện có thay đổi chưa commit không, tránh ghi đè nhầm phần người dùng sửa.

### 4.4 Ảnh hưởng

Không có thay đổi hành vi người dùng nhìn thấy.

### 4.5 Nghiệm thu

- Ghi lại kết quả kiểm thử mốc nền.
- Rõ các mục đang lỗi có phải vấn đề có sẵn không.

---

## 5. Phase 1：`project_phase` / `project-status` / `webnovel-doctor`

### 5.1 Mục tiêu

Thêm phase resolver thống nhất, cửa vào trạng thái ngắn và cửa vào kiểm tra sức khỏe dự án chỉ đọc, trả lời:

- Dự án hiện ở giai đoạn nào.
- Giai đoạn này nên có những tệp nào.
- Thư mục, JSON, SQLite, RAG, phụ thuộc Python, cấu hình Dashboard có đầy đủ không.
- Thiếu hoặc bất thường thì sửa thế nào.

Mã hiện tại đã có hai cửa vào liên quan, phải làm rõ quan hệ trước:

- `webnovel.py preflight`: đã có kiểm tra môi trường nhanh, giữ và dùng lại.
- `webnovel.py status`: đã chuyển tiếp tới `scripts/status_reporter.py`, nghĩa là báo cáo sức khỏe sáng tác tổng quan, giữ nguyên không chiếm.

### 5.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/data_modules/project_phase.py`
- `webnovel-writer/scripts/data_modules/project_status.py`
- `webnovel-writer/scripts/data_modules/doctor.py`
- `webnovel-writer/scripts/data_modules/tests/test_project_phase.py`
- `webnovel-writer/scripts/data_modules/tests/test_project_status.py`
- `webnovel-writer/skills/webnovel-doctor/SKILL.md`
- `webnovel-writer/scripts/data_modules/tests/test_doctor.py`

Sửa đổi:

- `webnovel-writer/scripts/data_modules/webnovel.py`
- `docs/guides/commands.md`
- `docs/README.md`

Có thể dùng lại:

- `_build_preflight_report()` hiện có trong `webnovel.py`
- `story_runtime_health.py`
- `story_runtime_sources.py`
- `config.py`
- Ý tưởng `_inspect_vector_db()` / `_build_env_status()` trong Dashboard

### 5.3 Công việc cụ thể

1. Hiện thực `project_phase.py` dùng chung:
   - Một bảng từ phase duy nhất.
   - Không ghi tệp trạng thái.
   - doctor / project-status / write-gate dùng chung.
2. Hiện thực `project-status`:
   - `webnovel.py project-status --format json|summary`
   - Giữ `webnovel.py status` chuyển tiếp như cũ, không đổi nghĩa `status_reporter.py`.
   - Xuất latest accepted chapter, target chapter, phase, warnings, next action.
3. Hiện thực mô hình dữ liệu của `doctor`:
   - `DoctorReport`
   - `DoctorCheck`
   - `RepairSuggestion`
   - `ExpectedFiles`
4. Suy ra phase bằng `project_phase.py`:
   - `no_project`
   - `unknown`
   - `init_scaffolded`
   - `init_ready`
   - `plan_in_progress`
   - `chapter_contract_ready`
   - `draft_in_progress`
   - `ready_to_commit`
   - `chapter_committed`
   - `projection_failed`
5. Hiện thực expected files theo giai đoạn:
   - Sau init chỉ đòi khung dự án, `state.json`, bộ thiết lập, tổng cương, `.env.example`.
   - Giai đoạn init không đòi commit, summary, memory, vectors.
   - Giai đoạn plan / write / commit mới nâng dần yêu cầu.
6. Hiện thực kiểm tra tệp:
   - Thư mục có tồn tại không.
   - JSON có đọc được không.
   - Kiểm tra trường then chốt.
7. Hiện thực kiểm tra SQLite:
   - `index.db` có mở được không.
   - Bảng then chốt có tồn tại không.
   - Thống kê số dòng.
   - `vectors.db` có mở được không, có bảng `vectors` không.
8. Hiện thực kiểm tra cấu hình hệ thống:
   - Phiên bản Python.
   - import gói cốt lõi.
   - Cấu hình RAG env / `.env`.
   - Dashboard dist / requirements / package.json。
9. Đăng ký trong CLI thống nhất:
   - `webnovel.py project-status --format json|summary`
   - `webnovel.py doctor --format json|text`
   - `webnovel.py doctor --chapter N --format json|text`
   - `webnovel.py doctor --deep --format json|text`
10. Thêm Skill `/webnovel-doctor`:
   - Chỉ đọc.
   - Không sửa lỗi.
   - Xuất kết luận, ảnh hưởng, lệnh gợi ý.

### 5.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Thêm một lệnh kiểm tra sức khỏe, không đổi quy trình cũ.
- Thêm lệnh trạng thái ngắn `project-status`, không đổi báo cáo sức khỏe `status` đã có.
- Khi có sự cố, người dùng thấy được thiếu gì, ảnh hưởng gì, sửa thế nào.

Ảnh hưởng tới mã:

- `webnovel.py` thêm lệnh con `project-status` và `doctor`.
- Thêm module chỉ đọc `doctor.py`.
- Thêm phase resolver dùng chung.
- Không sửa commit, state, index, summary, memory.

Rủi ro:

- Suy ra phase không chuẩn sẽ báo nhầm.
- Danh sách bảng cơ sở dữ liệu quá chặt sẽ đánh nhầm dự án cũ là hỏng.
- Lẫn lộn `project-status` với `status_reporter.py` hiện có.

Kiểm soát:

- Khi phase không chắc chắn thì chỉ làm kiểm tra rủi ro thấp.
- Giai đoạn init thiếu sản phẩm về sau thì chỉ trả `skip/info`.
- Kiểm tra cơ sở dữ liệu chia `required` và `observed`, tránh chặn thẳng khi thiếu bảng cũ.
- Tên lệnh dùng `project-status`, giữ nghĩa gốc của `status`.
- Phần kiểm tra nhanh của doctor dùng lại `_build_preflight_report()`, tránh hai bộ kiểm tra môi trường preflight / doctor trôi lệch.

### 5.5 Nghiệm thu

- Thư mục rỗng trả về `no_project`, không có traceback.
- `webnovel.py status` vẫn chạy `status_reporter.py` hiện có.
- `webnovel.py project-status --format json` trả về phase thống nhất.
- `preflight` vẫn chạy được, và không xung đột kết quả kiểm tra nhanh của doctor.
- Vừa init xong trả về `init_scaffolded` hoặc `init_ready`.
- Vừa init xong mà thiếu commit / summary / vectors thì không báo blocker.
- `index.db` thiếu bảng then chốt thì hiện được tên bảng, ảnh hưởng, gợi ý sửa.
- Thiếu RAG key trả về warning, và nói rõ hạ cấp BM25.
- Chế độ mặc định không kết nối mạng, không ghi tệp, không cài phụ thuộc, không khởi động dịch vụ.
- Đường dẫn có ký tự ngoài ASCII trên Windows không lỗi vì bảng mã mặc định.

### 5.6 Lùi lại

- Gỡ đăng ký CLI `doctor` / `project-status`.
- Giữ `doctor.py` mà không gọi cũng không ảnh hưởng quy trình hiện có.
- Giữ `project_phase.py` mà không gọi cũng không ảnh hưởng quy trình hiện có.
- Xóa Skill `/webnovel-doctor` thì plugin vẫn chạy như cũ.

---

## 6. Phase 2：Artifact Validator

### 6.1 Mục tiêu

Kiểm tra thống nhất sản phẩm agent, tránh trôi trường của `review_result`, `fulfillment_result`, `disambiguation_result`, `extraction_result`.

### 6.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/data_modules/artifact_validator.py`
- `webnovel-writer/scripts/data_modules/tests/test_artifact_validator.py`

Có thể sửa:

- `chapter_commit_service.py`
- `chapter_commit.py`
- `chapter_commit_schema.py`

### 6.3 Công việc cụ thể

1. Định nghĩa loại lỗi thống nhất:
   - `schema_error`
   - `missing_artifact`
   - `blocking_review`
   - `missed_outline_node`
   - `pending_disambiguation`
   - `projection_failure`
2. Bọc Pydantic schema hiện có. Nguồn chuẩn thống nhất là các model commit cần trong `chapter_commit_schema.py`:
   - `ReviewResult`
   - `FulfillmentResult`
   - `DisambiguationResult`
   - `ExtractionResult`
3. Làm rõ ranh giới model trùng tên / gần tên:
   - `review_schema.py` là model cục bộ của reviewer / review pipeline.
   - Model khử nhập nhằng trong `entity_linker.py` là model cục bộ của liên kết thực thể.
   - artifact_validator chỉ lấy commit artifact schema làm chuẩn nộp cuối cùng.
4. Cung cấp cửa vào thống nhất:
   - `validate_review_result(path)`
   - `validate_fulfillment_result(path)`
   - `validate_disambiguation_result(path)`
   - `validate_extraction_result(path)`
   - `validate_chapter_commit(path)`
5. Cho phép tương thích trường cũ đã biết, không tương thích được thì đưa chẩn đoán rõ ràng.

### 6.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Phát hiện lỗi đầu ra agent sớm hơn, trước khi commit.
- Báo lỗi chuyển từ Python traceback thành lời giải thích có cấu trúc.

Ảnh hưởng tới mã:

- `chapter_commit_service` có thể dần chuyển sang dựa vào validator.
- `write-gate` về sau dùng lại validator, bớt kiểm tra trùng.

Rủi ro:

- schema quá chặt có thể chặn sản phẩm cũ.
- Chọn sai model trùng tên sẽ tạo ra trôi schema mới.

Kiểm soát:

- Bản đầu tương thích trường cũ hoặc chỉ warning.
- Chỉ lỗi ảnh hưởng rõ ràng tới tính đúng đắn của commit mới là blocker.
- Cố định nguồn chuẩn là `chapter_commit_schema.py` trong chú thích mã và test.

### 6.5 Nghiệm thu

- Thiếu artifact trả về `missing_artifact`.
- JSON bọc sai lớp ngoài trả về `schema_error`.
- `disambiguation.pending` khác rỗng trả về blocker.
- reviewer blocking issue trả về blocker.
- Không dùng lẫn các model trùng tên `ReviewResult` / `DisambiguationResult`.

### 6.6 Lùi lại

- `chapter_commit_service` giữ đường kiểm tra cũ.
- Nếu validator sai, có thể chỉ dùng cho báo cáo doctor / gate trước, không chặn commit.

---

## 7. Phase 3：Runtime Gates

### 7.1 Mục tiêu

Thêm kiểm tra ranh giới then chốt khi viết chương:

- `prewrite`
- `precommit`
- `postcommit`

### 7.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/data_modules/write_gates/__init__.py`
- `webnovel-writer/scripts/data_modules/write_gates/prewrite.py`
- `webnovel-writer/scripts/data_modules/write_gates/precommit.py`
- `webnovel-writer/scripts/data_modules/write_gates/postcommit.py`
- `webnovel-writer/scripts/data_modules/tests/test_write_gates.py`

Sửa đổi:

- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `docs/guides/commands.md`

Dùng lại:

- `webnovel-writer/scripts/data_modules/prewrite_validator.py`
- `webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py`

### 7.3 Công việc cụ thể

1. Đăng ký CLI:
   - `webnovel.py write-gate --chapter N --stage prewrite --format json`
   - `webnovel.py write-gate --chapter N --stage precommit --format json`
   - `webnovel.py write-gate --chapter N --stage postcommit --format json`
2. Kiểm tra `prewrite` phải bọc `PrewriteValidator`:
   - project root。
   - phase có cho phép viết không.
   - Hợp đồng Story System có đủ không.
   - blocker do placeholder.
3. Kiểm tra `precommit`:
   - Tệp chính văn.
   - review / fulfillment / disambiguation / extraction artifacts。
   - artifact validator。
   - blocking issue。
4. Kiểm tra `postcommit`:
   - Tệp commit.
   - `projection_status`。
   - Sự tồn tại cơ bản của summary / index / memory / backup.
5. Cập nhật `/webnovel-write`:
   - Dùng Claude Code Todo quản lý quá trình.
   - Chỉ gọi gate ở ranh giới tự nhiên.

### 7.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Quy trình viết chương thêm 2-3 lần kiểm tra tất định.
- Lỗi trước khi commit rõ ràng hơn.

Ảnh hưởng tới mã:

- Lời giải thích thực thi của `/webnovel-write` sẽ đổi.
- `webnovel.py` thêm lệnh con.
- `PrewriteValidator` hiện có trở thành hiện thực tầng dưới của prewrite gate, tránh hai bộ logic trôi lệch.

Rủi ro:

- gate quá chặt sẽ làm gián đoạn trải nghiệm viết.
- gate quá lỏng thì không nâng được độ tin cậy.
- Nếu viết lại logic prewrite thì sẽ trôi lệch với `PrewriteValidator` hiện có.

Kiểm soát:

- Bản đầu chỉ chặn trạng thái rõ ràng không đáng tin.
- warning không chặn.
- Mọi gate đều xuất gợi ý repair.
- prewrite không viết lại, thích ứng đầu ra validator hiện có trước.

### 7.5 Nghiệm thu

- Thiếu review artifact thì `precommit.ok=false`.
- blocking review thì `precommit.ok=false`.
- disambiguation pending thì `precommit.ok=false`.
- projection failed thì `postcommit.ok=false`.
- Gọi `prewrite` ở giai đoạn init thì có gợi ý bước tiếp theo rõ ràng.
- `test_prewrite_validator.py` hiện có tiếp tục đạt.

### 7.6 Lùi lại

- `/webnovel-write` có thể tạm quay về quy trình cũ.
- Lệnh con CLI giữ lại nhưng Skill không gọi.

---

## 8. Phase 4：Projection Log

### 8.1 Mục tiêu

Tách dữ kiện commit khỏi trạng thái chạy projection, giảm cảnh tệp commit vừa chở dữ kiện vừa chở nhật ký chạy.

Trước khi khởi công phải xác nhận nỗi đau thật:

- Đã từng có projection failed mà không định vị được writer chưa.
- Đã từng có `projection_status` trong commit không khớp read-model thật chưa.
- Dashboard / doctor có thật sự cần lịch sử chạy xuyên writer không.

Nếu không có nỗi đau thật thì giai đoạn này có thể hoãn, chỉ giữ phần doctor chẩn đoán `projection_status` hiện có.

### 8.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/data_modules/projection_log.py`
- `webnovel-writer/scripts/data_modules/tests/test_projection_log.py`

Sửa đổi:

- `chapter_commit_service.py`
- `event_projection_router.py`
- `story_runtime_health.py`
- `doctor.py`
- `dashboard/app.py`

### 8.3 Công việc cụ thể

1. Thêm projection log dạng JSONL:
   - `.webnovel/projection_log.jsonl`
2. Định nghĩa run schema:
   - `run_id`
   - `chapter`
   - `commit_path`
   - `commit_hash`
   - `writer`
   - `status`
   - `started_at`
   - `finished_at`
   - `error`
3. Trong `chapter_commit_service.apply_projections()`, mỗi writer ghi một dòng log.
4. Giữ ghi đôi `projection_status` trong commit.
5. doctor ưu tiên đọc projection log, thiếu thì fallback về trường trong commit.
6. Dashboard đọc tương thích trước, không đại tu.

### 8.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Khi projection lỗi, thấy được cụ thể writer nào lỗi.
- Không đổi lệnh commit chương.

Ảnh hưởng tới dữ liệu:

- Thêm `.webnovel/projection_log.jsonl`.
- Cấu trúc tệp commit tạm chưa xóa trường.

Rủi ro:

- Ghi đôi không khớp nhau.
- Logic đọc của Dashboard phức tạp hơn một chút.
- Thêm projection log sẽ hình thành nguồn trạng thái chạy thứ hai.

Kiểm soát:

- Ghi projection log lỗi không được ảnh hưởng quy trình chính của commit, nhưng phải warning.
- doctor báo khi hai bên ghi đôi không khớp.
- Giữ một điểm quyết định rõ ràng: xác nhận lợi ích lớn hơn độ phức tạp của ghi đôi rồi mới thi công.

### 8.5 Nghiệm thu

- Mỗi writer có projection log.
- Một writer failed không ảnh hưởng bản ghi của writer khác.
- doctor chỉ ra được failed writer.
- `projection_status` trong commit vẫn tồn tại.

### 8.6 Lùi lại

- Dashboard và doctor fallback về `projection_status` trong commit.
- Xóa projection log không ảnh hưởng việc đọc commit.

---

## 9. Phase 5：Projection Retry / Replay

### 9.1 Mục tiêu

Sau khi projection lỗi thì chạy bù theo writer được, nhất là vector / summary / memory.

Giai đoạn này rủi ro cao nhất, phải xong việc rà tính lũy đẳng của writer và kiểm thử trước.

### 9.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/data_modules/projection_runner.py`
- `webnovel-writer/scripts/data_modules/tests/test_projection_runner.py`

Sửa đổi:

- `event_projection_router.py`
- `webnovel.py`
- Test projection writer

### 9.3 Công việc cụ thể

1. Thêm CLI:
   - `webnovel.py projections status --chapter N`
   - `webnovel.py projections retry --chapter N --writer vector`
   - `webnovel.py projections retry-failed --chapter N`
   - `webnovel.py projections replay --from 1 --to 20 --writers state,index,summary`
2. Rà tính lũy đẳng của 5 writer trước:
   - `state`
   - `index`
   - `summary`
   - `memory`
   - `vector`
3. Bổ sung test lũy đẳng cho writer, chú ý nhất:
   - Cộng dồn số chữ lặp.
   - Chèn trùng quan hệ / sự kiện.
   - memory lắng đọng trùng.
   - Trùng vector chunk.
4. runner chỉ đọc accepted commit.
5. retry không sửa nội dung dữ kiện của commit.
6. Kết quả retry ghi vào projection log, và cập nhật tương thích `projection_status` cũ.

### 9.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Phụ thuộc bên ngoài lỗi thì không phải viết lại cả chương.
- Bù riêng vector / summary được.

Ảnh hưởng tới dữ liệu:

- projection read-model có thể bị dựng lại.
- Cần bảo đảm lũy đẳng, tránh cộng dồn số chữ hay trùng quan hệ.

Rủi ro:

- Lũy đẳng chưa đủ dẫn tới dữ liệu trùng.
- Lệnh replay mà viết sai thì phạm vi ảnh hưởng lớn hơn commit một chương.

Kiểm soát:

- Bổ sung test lũy đẳng riêng cho writer state/index/summary/memory/vector trước.
- replay mặc định đòi khoảng chương rõ ràng.
- Mặc định không cung cấp replay toàn truyện không giới hạn.

### 9.5 Nghiệm thu

- Xóa summary rồi retry summary thì khôi phục được.
- replay lại cùng một chương không cộng dồn trùng dữ liệu state / index / memory / vector.
- Thiếu vector key thì vector failed, các writer còn lại done.
- Cấu hình key xong retry vector thì chỉ bù vector.
- Sau replay, state/index/summary khớp với chuỗi commit.

### 9.6 Lùi lại

- Ẩn hoặc gỡ projections CLI.
- Tiếp tục dùng quy trình chapter commit cũ.

---

## 10. Phase 6: Bổ sung hợp đồng Skill / Agent

### 10.1 Mục tiêu

Tăng cường việc kích hoạt, phạm vi công cụ, hợp đồng đầu ra của Skill / Agent theo quy chuẩn `plugin-dev` chính thức.

### 10.2 Phạm vi sửa đổi

Sửa đổi:

- `webnovel-writer/skills/*/SKILL.md`
- `webnovel-writer/agents/*.md`
- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

Tùy chọn thêm mới:

- `webnovel-writer/agents/continuity-reviewer.md`
- `webnovel-writer/agents/style-reviewer.md`
- `webnovel-writer/agents/reader-pull-reviewer.md`

### 10.3 Công việc cụ thể

1. Skill frontmatter：
   - Bổ sung `description`, viết rõ tình huống kích hoạt và tình huống không áp dụng.
   - Giữ `SKILL.md` gọn.
   - Chuyển quy tắc dài sang `references/`.
2. Agent frontmatter：
   - Bổ sung `name`.
   - Bổ sung `description` cụ thể.
   - Nêu rõ `tools`.
   - Khi cần thì bổ sung `model`.
3. Hợp đồng đầu ra của Agent:
   - Chiều đầu ra của reviewer cố định.
   - data-agent nêu rõ chỉ tạo artifacts, không ghi projection.
   - context-agent nêu rõ thứ tự ưu tiên ngữ cảnh.
4. Dùng quy tắc validate-agent của plugin-dev để kiểm tra tay hoặc bằng script.

### 10.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Claude Code kích hoạt kỹ năng và agent ổn định hơn.
- Bớt kích hoạt nhầm và bỏ sót.

Ảnh hưởng tới mã:

- Chủ yếu là tệp prompt / markdown.
- Có thể ảnh hưởng hành vi chọn của Claude Code.

Rủi ro:

- Sửa description khiến thói quen kích hoạt đổi.

Kiểm soát:

- Sửa nhóm nào thử nhóm đó.
- Thêm test prompt integrity.
- Giữ nguyên tên lệnh.

### 10.5 Nghiệm thu

- Cả 7 Skill đều có description kiểu kích hoạt rõ ràng.
- frontmatter của 4 Agent hiện có đúng yêu cầu plugin-dev.
- Test prompt integrity đạt.
- Tài liệu data-agent vẫn nêu rõ không ghi state/index/summary/memory.

### 10.6 Lùi lại

- frontmatter của từng Skill / Agent hoàn tác độc lập được.
- Không ảnh hưởng Python runtime.

---

## 11. Phase 7：Behavior Evals

### 11.1 Mục tiêu

Kiểm chứng plugin có làm theo giao thức ở mức hành vi thật không, chứ không chỉ kiểm chứng hàm Python.

### 11.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/evals/`
- `webnovel-writer/scripts/run_behavior_evals.py`
- `webnovel-writer/evals/fixtures/`

Sửa đổi:

- Tài liệu CI / kiểm thử trên máy.
- `docs/operations/operations.md`

### 11.3 Công việc cụ thể

1. Lập phân loại eval:
   - skill triggering
   - workflow behavior
   - agent output schema
   - continuity conflict
   - memory commit
2. Các ca đợt đầu:
   - init không làm bẩn thư mục plugin.
   - write gặp blocking issue thì không vào commit.
   - data-agent không ghi projection.
   - commit dẫn động projection.
   - dashboard chỉ đọc.
3. Runner xuất báo cáo JSON.
4. Phân biệt fast fixture eval và slow transcript eval.

### 11.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Không có thay đổi sử dụng trực tiếp.
- Độ tin cậy trước khi phát hành cao hơn.

Ảnh hưởng tới mã:

- Thêm tài sản kiểm thử.
- Thời gian CI có thể tăng.

Rủi ro:

- transcript eval đắt và chậm.

Kiểm soát:

- Mặc định chỉ chạy fast.
- slow chỉ chạy trước khi phát hành hoặc chạy tay.

### 11.5 Nghiệm thu

- Mỗi Skill ít nhất một eval.
- `/webnovel-write` bao phủ đường thành công và đường blocking.
- eval report có pass/fail/reason/artifacts.

### 11.6 Lùi lại

- eval không nằm trong quy trình mặc định thì có thể tạm bỏ qua.
- Không ảnh hưởng runtime.

---

## 12. Phase 8：Package Validator

### 12.1 Mục tiêu

Ngăn manifest, marketplace, README, version, frontmatter trôi lệch.

### 12.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/scripts/validate_plugin_package.py`
- `webnovel-writer/scripts/tests/test_validate_plugin_package.py`

Sửa đổi:

- `docs/operations/plugin-release.md`
- `docs/guides/commands.md`

### 12.3 Công việc cụ thể

1. Kiểm tra `.claude-plugin/plugin.json`:
   - name kebab-case。
   - version semver。
   - description không rỗng.
2. Kiểm tra tệp marketplace.
3. Dùng lại hoặc căn theo Plugin Version Check hiện có:
   - marketplace version。
   - plugin.json version。
   - Vị trí phiên bản / bảng phiên bản đã có trong README.
   - Không thêm bộ quy tắc README badge xung đột với CI hiện có.
4. Kiểm tra frontmatter của skills.
5. Kiểm tra frontmatter của agents.
6. Kiểm tra hooks schema.
7. Kiểm tra LICENSE.
8. Kiểm tra Dashboard dist.
9. Kiểm tra không viết cứng đường dẫn tuyệt đối của máy.

### 12.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Gói phát hành ổn định hơn.

Ảnh hưởng tới mã:

- Thêm script kiểm tra trước khi phát hành.

Rủi ro:

- Quy tắc kiểm tra quá chặt ảnh hưởng giai đoạn phát triển.
- Kiểm tra phiên bản không khớp CI hiện có, khiến máy mình đạt mà CI lỗi, hoặc ngược lại.

Kiểm soát:

- Phân biệt `--strict` và chế độ mặc định.
- Mặc định chỉ chặn lỗi rõ ràng.
- Đọc tài liệu CI / release hiện có trước, rồi mới hiện thực kiểm tra phiên bản.

### 12.5 Nghiệm thu

- Kiểm tra trên clean clone đạt.
- version trôi ở bất kỳ chỗ nào thì thất bại.
- Quy tắc trôi phiên bản khớp CI hiện có.
- Xóa Skill frontmatter thì thất bại.
- Đường dẫn hooks không dùng `${CLAUDE_PLUGIN_ROOT}` thì warning hoặc thất bại.

### 12.6 Lùi lại

- Quy trình release tạm chưa gọi validator.
- Không ảnh hưởng việc chạy plugin.

---

## 13. Phase 9：Hooks

### 13.1 Mục tiêu

Dựa trên `project-status` của Phase 1 để đưa tóm tắt trạng thái nhẹ, và nhắc / chặn dự phòng các thao tác ghi đi vòng qua runtime nguy hiểm nhất.

### 13.2 Phạm vi sửa đổi

Thêm mới:

- `webnovel-writer/hooks/hooks.json`
- `webnovel-writer/hooks/session_start.py`
- `webnovel-writer/hooks/scripts/guard-runtime-write.py`

Sửa đổi:

- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/.claude-plugin/plugin.json`, chỉ sửa khi cần khai báo rõ đường dẫn hook.
- `docs/operations/operations.md`

### 13.3 Công việc cụ thể

1. `SessionStart` hook：
   - Chỉ in tóm tắt ngắn.
   - Không ghi tệp.
   - Không chạy doctor đầy đủ.
   - Gọi `webnovel.py project-status --format summary`.
   - Tắt được bằng env.
2. `PreToolUse` hook：
   - Chặn ghi thẳng `.story-system/commits`.
   - Chặn ghi thẳng `.webnovel/state.json`, `index.db`, `memory_scratchpad.json`.
   - Phát hiện kiểu best-effort các lệnh commit / projection nguy hiểm trong Bash đi vòng qua gate.
   - Không coi việc phân tích chuỗi Bash là bảo đảm cứng duy nhất.
3. Kiểm tra theo hook-development của plugin-dev:
   - `hooks/hooks.json` dùng định dạng wrapper.
   - Lệnh hook dùng `${CLAUDE_PLUGIN_ROOT}`.
   - Script hook kiểm tra stdin JSON.

### 13.4 Ảnh hưởng

Ảnh hưởng tới người dùng:

- Hội thoại mới thấy được trạng thái ngắn.
- Sửa thẳng tệp mạch chính / projection sẽ bị chặn hoặc bị yêu cầu đi qua runtime.

Ảnh hưởng tới mã:

- Thêm thư mục hooks.
- Mỗi lần khởi động phiên Claude Code thêm một lệnh nhẹ.

Rủi ro:

- Đầu ra hook quá dài ảnh hưởng ngữ cảnh.
- hook chặn nhầm người phát triển đang gỡ lỗi.
- Quá nhiều biến thể lệnh Bash, hook không nhận ra chắc chắn mọi cách đi vòng.

Kiểm soát:

- Giới hạn đầu ra 8 dòng / 1000 ký tự.
- Cung cấp env để tắt.
- Trước mắt chỉ chặn đường dẫn nguy hiểm nhất.
- Độ tin cậy thật vẫn do runtime gate và cửa vào commit bảo đảm.

### 13.5 Nghiệm thu

- Không có gốc dự án thì không báo lỗi.
- Có gốc dự án thì in latest chapter / phase / next action.
- Đặt disable env thì không có đầu ra.
- Ghi thẳng tệp commit thì bị chặn.
- Lệnh runtime hợp lệ không bị chặn.
- `webnovel.py status` vẫn giữ nghĩa báo cáo sức khỏe sáng tác tổng quan.

### 13.6 Lùi lại

- Xóa hoặc vô hiệu `hooks/hooks.json`.
- Giữ CLI `project-status` không ảnh hưởng quy trình cũ.

---

## 14. Phân tích ảnh hưởng ngang

### 14.1 Phân chia các cửa vào sức khỏe dự án

| Cửa vào | Trách nhiệm hiện tại/mục tiêu | Đầu ra | Kiểm tra sâu | Ghi tệp |
|---|---|---|---|---|
| `preflight` | Kiểm tra môi trường nhanh, giữ tương thích | text/json | Không | Không |
| `project-status` | Trạng thái ngắn cho máy đọc, phase, bước tiếp theo | summary/json | Không | Không |
| `doctor` | Kiểm tra sức khỏe tệp/cơ sở dữ liệu/cấu hình và gợi ý sửa | text/json | Mặc định không, `--deep` tùy chọn | Không |
| `status` / `status_reporter.py` | Báo cáo sức khỏe sáng tác tổng quan, như nhân vật, phục bút, điểm sảng, đồ thị quan hệ | markdown/text | Có, thiên về phân tích sáng tác | Hiện trạng có thể xuất tệp báo cáo, giữ nguyên nghĩa |
| `build_story_runtime_health()` | helper nội bộ về độ sẵn sàng của mạch chính | dict | Không | Không |

Nguyên tắc:

- Không nhét mọi vấn đề vào một lệnh.
- Không đổi nghĩa `status` hiện có.
- doctor dùng lại preflight và story runtime health, không sao chép logic.

### 14.2 Ảnh hưởng tới lệnh của người dùng

Lệnh mới:

- `/webnovel-doctor`
- `webnovel.py doctor`
- `webnovel.py write-gate`
- `webnovel.py projections`
- `webnovel.py project-status`

Lệnh hiện có giữ nguyên:

- `/webnovel-init`
- `/webnovel-plan`
- `/webnovel-write`
- `/webnovel-review`
- `/webnovel-query`
- `/webnovel-dashboard`
- `/webnovel-learn`

`webnovel.py status` hiện có vẫn chuyển tiếp tới `status_reporter.py`.

### 14.3 Ảnh hưởng tới dữ liệu dự án

Tệp mới:

- `.webnovel/projection_log.jsonl`
- Có thể thêm quy ước kiểm tra cho `.webnovel/tmp/*`.

Không thay đổi:

- Vị thế nguồn sự thật mạch chính của `.story-system/`.
- accepted commit là cửa vào dữ kiện sau khi viết.
- `.webnovel/*` là projection / read-model.

### 14.4 Ảnh hưởng tới Dashboard

Ngắn hạn:

- Dashboard giữ chỉ đọc.
- Tiếp tục tương thích `projection_status` trong commit.

Trung hạn:

- Dashboard hiện được projection log.
- Trang System hiện được tóm tắt doctor / project-status.

Rủi ro:

- Có thể phải rebuild bundle frontend của Dashboard.

### 14.5 Ảnh hưởng tới RAG

Mặc định:

- Thiếu key thì hạ cấp BM25.
- Thiếu `vectors.db` chỉ warning.

Kiểm tra sâu:

- Mới thử kết nối API.

### 14.6 Ảnh hưởng tới kiểm thử

Lượng test mới khá lớn, cần phân tầng:

- Test đơn vị: doctor / validator / gates / projection log.
- Test tích hợp: chapter commit + projection.
- Test hành vi: giao thức skill / agent.
- Test phát hành: package validator.

---

## 15. Đề nghị chia PR

### PR 1：Phase Resolver + Project Status + Doctor

Gồm:

- shared `project_phase`。
- `project-status` CLI。
- doctor runtime。
- doctor CLI。
- `/webnovel-doctor` Skill。
- doctor tests。
- Quan hệ dùng lại kiểm tra nhanh của preflight.

Không gồm:

- write-gate。
- projection log。
- hooks。

### PR 2：Validator + Gates

Gồm:

- artifact validator。
- write-gates。
- prewrite gate bọc `PrewriteValidator` hiện có.
- Cập nhật `/webnovel-write`.
- gate tests。

### PR 3: Rà tính lũy đẳng của Projection Writer

Gồm:

- Test lũy đẳng cho writer state / index / summary / memory / vector.
- Đánh giá rủi ro replay.

### PR 4：Projection Log

Gồm:

- projection log。
- chapter commit ghi đôi.
- doctor / dashboard đọc tương thích.

### PR 5：Projection Retry / Replay

Gồm:

- projection runner。
- projections CLI。
- Test lũy đẳng của writer.

### PR 6: Hợp đồng Skill / Agent

Gồm:

- skill frontmatter。
- agent frontmatter。
- prompt integrity tests。

### PR 7：Evals + Package Validator

Gồm:

- behavior eval runner。
- validate plugin package。
- release docs。

### PR 8：Hooks

Gồm:

- SessionStart hook。
- PreToolUse guard。
- plugin-dev hook validation。

---

## 16. Nghiệm thu tổng thể

Khi hoàn thành phải thỏa:

1. Người dùng chạy `/webnovel-doctor` là hiểu tệp dự án, cơ sở dữ liệu, cấu hình có bình thường không.
2. `project-status` đưa được trạng thái ngắn, và không chiếm `status_reporter.py` hiện có.
3. Vừa init xong không bị báo nhầm vì thiếu commit / summary / vectors.
4. Viết chương chỉ thêm kiểm tra gate ở ba ranh giới tự nhiên.
5. Lỗi schema của sản phẩm agent được báo thống nhất.
6. projection lỗi thì định vị được writer, và chạy bù được.
7. Phân biệt được dữ kiện commit và nhật ký chạy projection.
8. Cấu trúc Skill / Agent / Hook đúng quy chuẩn `plugin-dev` chính thức.
9. Trước khi phát hành kiểm tra được tính nhất quán của gói plugin.

---

## 17. Phiên bản đi trước nhỏ nhất

Nếu muốn sớm có phiên bản lợi cao, nên chỉ làm ba mục đầu:

1. `doctor`
2. `project-status` / `project_phase`
3. `artifact_validator`
4. `write-gate`

Ba mục này giải quyết trước các vấn đề cốt lõi nhất:

- Người dùng biết dự án hỏng ở đâu.
- runtime và trạng thái ngắn dùng chung một bộ phase.
- runtime biết sản phẩm agent có đáng tin không.
- Ranh giới then chốt khi viết chương không còn chỉ dựa vào tài liệu.

Projection log, retry/replay, hooks và evals có thể tiếp tục khi nền tảng đã ổn định.
