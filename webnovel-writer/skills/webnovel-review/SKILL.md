---
name: webnovel-review
description: Dùng agent thẩm định để đánh giá chất lượng chương truyện, xuất báo cáo thẩm định và ghi chỉ số kiểm tra vào cơ sở dữ liệu.
allowed-tools: Read Grep Write Edit Bash Agent AskUserQuestion
argument-hint: "[số chương hoặc phạm vi, ví dụ 5 hoặc 1-5]"
---

# Skill thẩm định chất lượng (Quality Review)

## Mục tiêu

- Phân giải đúng thư mục gốc của dự án truyện thực tế, điều phối `reviewer` thống nhất để thẩm định có cấu trúc và lưu kết quả vào hệ thống.
- Dữ kiện luồng chính lấy `.story-system/reviews/chapter_{NNN}.review.json` và `CHAPTER_COMMIT` được `accepted` gần nhất làm chuẩn; `.webnovel/state.json` chỉ là bản chiếu (projection) để tương thích.
- Khi có vấn đề `blocking=true`, đưa ra để bạn phán quyết.

## Lằn ranh đỏ

- Phải gọi `reviewer` thông qua công cụ `Agent`; cấm luồng chính tự bịa kết luận hoặc tóm tắt miệng thay cho output của subagent.
- `reviewer` chỉ trả về JSON đúng chuẩn; luồng chính chịu trách nhiệm ghi giá trị trả về vào `${PROJECT_ROOT}/.webnovel/tmp/review_results.json`, sau đó `review-pipeline` ghi đè thành artifact `review_result` chuẩn.
- Báo cáo và `metrics` chỉ được tạo bởi `review-pipeline --save-metrics`; luồng chính không tự bịa `overall_score`.
- Thư mục gốc dự án không hợp lệ / thiếu `.webnovel/state.json` / thiếu chính văn cần thẩm định → chặn ngay.

## Quy trình thực thi

### Step 1: Phân giải thư mục gốc dự án

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT}/scripts"
export PROJECT_ROOT="$(python "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"
```

`PROJECT_ROOT` bắt buộc phải có `.webnovel/state.json`, nếu không thì chặn ngay.

### Step 2: Làm mới hợp đồng runtime khi chương mục tiêu thiếu hợp đồng

Khi chương mục tiêu thiếu hợp đồng runtime, trước hết tách mục tiêu chương thực tế từ dàn ý chi tiết để làm mới (`CHAPTER_GOAL` cấm dùng văn bản giữ chỗ như `{Mục tiêu chương}` / `Chương N mục tiêu chương`; `GENRE` đọc từ `state.json` là tên thể loại chuẩn như `Huyền huyễn`, `Tiên hiệp`):

```bash
GENRE="$(python -X utf8 -c "import json; s=json.load(open('${PROJECT_ROOT}/.webnovel/state.json',encoding='utf-8')); pi=s.get('project_info',{}); print(pi.get('genre') or s.get('project',{}).get('genre',''))")"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${CHAPTER_GOAL}" --genre "${GENRE}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

### Step 3: Nạp tài liệu tham khảo theo nhu cầu

| Kích hoạt | Tài liệu tham khảo |
|---|---|
| luôn đọc | `../../references/shared/core-constraints.md` |
| luôn đọc | `../../references/review-schema.md` |
| Thẩm định liên quan điểm sảng hoặc móc câu | `../../references/shared/cool-points-guide.md` |
| Thẩm định liên quan đan xen đa tuyến | `../../references/shared/strand-weave-pattern.md` |
| Cần bạn phán quyết `blocking issue` (Step 8) | `../../references/review/blocking-override-guidelines.md` |

### Step 4: Nạp trạng thái chiếu và chính văn cần thẩm định

```bash
cat "${PROJECT_ROOT}/.webnovel/state.json"
```

Xác nhận số chương hiện tại và tệp chính văn tương ứng (`Chính-văn/`); thiếu chính văn hoặc thiếu tệp trạng thái tương thích thì chặn ngay lập tức.

### Step 5: Gọi Agent thẩm định thống nhất

Phải gọi `reviewer` thông qua công cụ `Agent`. Phương pháp và chi tiết các chiều kiểm tra đã nằm sẵn trong `reviewer`, Skill này không nhắc lại.

```text
Use the Agent tool to run `webnovel-writer:reviewer`.

Prompt: chapter={chapter_num}; chapter_file={chapter_file}; project_root=${PROJECT_ROOT}; scripts_dir=${SCRIPTS_DIR}. Chỉ xuất đúng JSON theo reviewer schema, không chấm điểm, không tóm tắt bằng lời.
```

Sau khi `reviewer` trả về, luồng chính ghi JSON đúng chuẩn vào `${PROJECT_ROOT}/.webnovel/tmp/review_results.json` (`reviewer` không giữ `Write`, là bên không ghi trực tiếp artifact này). `review-pipeline` bắt buộc phải ghi đè chính đường dẫn đó thành artifact `review_result` chuẩn (có `blocking_count`).

Sau khi gọi, luồng chính phải ghi nhận tổng hợp `SubagentRun` (chỉ dùng cho báo cáo cuối):

```json
{
  "name": "reviewer",
  "user_label": "Kiểm tra bản viết",
  "status": "completed | partial | failed | skipped",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 0,
  "outputs": []
}
```

Khi `reviewer` bị bỏ qua, thất bại, output không đầy đủ, chính văn trống, bỏ qua chiều kiểm tra, có `blocking issue` hoặc thời gian xử lý bất thường, phải ghi vào `problems` / `auto_handled`, không được bỏ qua im lặng trong báo cáo cuối.

### Step 6: Tạo báo cáo và lưu vào cơ sở dữ liệu

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" review-pipeline \
  --chapter {chapter_num} \
  --review-results "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --metrics-out "${PROJECT_ROOT}/.webnovel/tmp/review_metrics.json" \
  --report-file "Báo-cáo-thẩm-định/Chương-{chapter_num}-báo-cáo-thẩm-định.md" \
  --save-metrics
```

`review-pipeline --save-metrics` đồng thời tạo báo cáo trong `Báo-cáo-thẩm-định/` (thư mục báo cáo thẩm định), xuất `review_metrics.json` và ghi vào bảng `review_metrics`. Phán đoán có gây chặn hay không căn cứ theo `blocking=true` trong `review_results`.

### Step 7: Ghi bản ghi thẩm định tương thích

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" update-state -- --add-review "{chapter_num}-{chapter_num}" "Báo-cáo-thẩm-định/Chương-{chapter_num}-báo-cáo-thẩm-định.md"
```

Đây chỉ là bản chiếu tương thích / read model, không phải nguồn chuẩn dữ kiện sau khi viết.

### Step 8: Xử lý vấn đề gây chặn

Khi có bất kỳ vấn đề `blocking=true` nào, dùng `AskUserQuestion` để bạn phán quyết:

- Sửa ngay: xuất danh sách cần chỉnh sửa, chỉ sửa tối thiểu khi được bạn cho phép rõ ràng.
- Chỉ lưu báo cáo, xử lý sau: giữ nguyên báo cáo và bản ghi chỉ số, kết thúc quy trình.

## Tiêu chí thành công

1. Đã phân giải đúng thư mục gốc của dự án truyện thực tế.
2. Đã xuất JSON vấn đề có cấu trúc qua `reviewer` và lưu xuống `.webnovel/tmp/review_results.json`.
3. Đã tạo báo cáo thẩm định (`Báo-cáo-thẩm-định/`), ghi `review_metrics` vào `index.db` và xuất `review_metrics.json`.
4. Đã ghi bản ghi thẩm định vào bản chiếu tương thích `.webnovel/state.json`.
5. Khi có vấn đề gây chặn, bạn đã chọn rõ phương án xử lý.

## Khế ước nhắc tiến trình và khôi phục thân thiện với tác giả

Trước khi bắt đầu thẩm định, nói rõ lần này sẽ đi qua: định vị chính văn cần thẩm định -> làm mới hợp đồng còn thiếu -> kiểm tra bản viết -> tạo báo cáo và chỉ số -> xử lý phán quyết vấn đề gây chặn. Nhắc tiến trình dùng ngôn ngữ dành cho tác giả, không xuất trực tiếp JSON thô, traceback hoặc log lệnh dài; chi tiết kỹ thuật ghi vào `.webnovel/logs/run_last.log`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" run-log \
  --event review-progress \
  --payload-json "{\"stage\": \"review\", \"chapter\": {chapter_num}}" \
  --format text
```

Mỗi lần nhắc tiến trình không quá hai dòng, chỉ nêu thao tác hiện tại và tác động, ví dụ: "Đang tạo báo cáo thẩm định: sẽ đưa các vấn đề gây chặn và gợi ý đáng sửa nhất lên đầu báo cáo". Chiến lược xác nhận ít làm phiền: không hỏi khi không có vấn đề gây chặn; chỉ hỏi khi có `blocking issue`, thiếu chính văn cần thẩm định hoặc cần xác nhận xem bạn có muốn sửa ngay không.

Khi cần bạn phán quyết, dùng các lựa chọn giới hạn kèm tác động; ví dụ: sửa ngay / chỉ lưu báo cáo xử lý sau / hủy bỏ lần thẩm định này. Khi bị kẹt phải nêu rõ điểm kẹt, phần đã hoàn thành và gợi ý khôi phục, ví dụ: "Kết quả của `reviewer` đã được lưu, bước lưu `metrics` vào cơ sở dữ liệu thất bại; chạy lại `/webnovel-review {chapter_num}` sẽ tiếp tục từ bước lưu báo cáo".

Chỉ nhắc tới `.webnovel/logs/run_last.log` trong báo cáo cuối khi gặp sự cố không thể tự khôi phục; bình thường chỉ giữ log, không làm phiền bạn. Cuối luồng phải gọi helper báo cáo cho tác giả:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" user-report \
  --stage review \
  --chapter {chapter_num} \
  --format text
```

## Khế ước báo cáo cuối thân thiện với tác giả

Phản hồi cuối phải hướng tới tác giả, không xuất JSON thô, traceback hoặc log lệnh dài. Dùng cố định cấu trúc ba phần và mở đầu bằng một câu trạng thái chung:

```text
Trạng thái chung: Đã hoàn thành / Hoàn thành một phần / Cần bạn xử lý / Chưa hoàn thành.

I. Tệp đã tạo và tình trạng hoàn thành
- ...

II. Vấn đề gặp phải và thời gian xử lý bất thường
- Đã tự động xử lý: ...
- Đề xuất xác nhận: ...
- Bắt buộc xử lý: ...

III. Đề xuất bước tiếp theo
- ...
```

Bắt buộc phải báo cáo:
- Tệp báo cáo thẩm định.
- `.webnovel/tmp/review_results.json`.
- `.webnovel/tmp/review_metrics.json`.
- `review_metrics` đã được lưu vào cơ sở dữ liệu hay chưa.
- Số lượng vấn đề gây chặn.
- Trạng thái phán quyết của bạn.
- Nếu không có vấn đề gây chặn, khẳng định rõ có thể tiếp tục viết chương sau.

Quy tắc trạng thái:
- Khi có vấn đề `blocking` mà bạn chưa chọn phương án xử lý, trạng thái cuối là "Cần bạn xử lý".
- Khi chỉ lưu báo cáo để xử lý sau, trạng thái cuối là "Cần bạn xử lý" hoặc "Hoàn thành một phần".
- Khi `reviewer` bị bỏ qua, thất bại hoặc output không đầy đủ, trạng thái cuối không được ghi "Đã hoàn thành".

Phân loại bất thường:
- Đã tự động xử lý: tạo lại báo cáo, ghi đè tệp trung gian thẩm định cũ của lần này, ghi bù `metrics` thành công.
- Đề xuất xác nhận: gợi ý sửa không gây chặn nhưng hiệu quả cao, chi tiết đặt tên hoặc thiết lập nên xem lại một lượt.
- Bắt buộc xử lý: `blocking issue`, thiếu chính văn cần thẩm định, output của `reviewer` không đầy đủ, lưu `metrics` thất bại.

Đề xuất bước tiếp theo phải dùng ngôn ngữ hành động rõ việc + câu lệnh sao chép dùng ngay, ví dụ:

```text
- Thẩm định không có lỗi gây chặn, bạn có thể viết tiếp chương sau:
  /webnovel-write {next_chapter}
```

Không ghi thống kê token; nếu cần chẩn đoán sự cố, chỉ đưa đường dẫn log hoặc gợi ý chạy `/webnovel-doctor`.
