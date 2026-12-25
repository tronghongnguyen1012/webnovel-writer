---
name: webnovel-write
description: "Viết và xuất bản chương truyện hoàn chỉnh theo quy trình đầy đủ: ngữ cảnh → viết nháp → thẩm định → trau chuốt → commit → sao lưu."
allowed-tools: Read Write Edit Grep Bash Agent AskUserQuestion
argument-hint: "[số chương] [--fast|--minimal]"
---

# Quy trình viết chương

## Mục tiêu

Xuất chương hoàn chỉnh có thể đăng vào `Chính-văn/Chương-{NNNN}-{title}.md` (thư mục chính văn). Mặc định 2000–2500 từ; tuân theo yêu cầu riêng của bạn hoặc dàn ý nếu có quy định khác.

## Chế độ

| Chế độ | Quy trình |
|---|---|
| Mặc định | Step 1→2→3→4→5→6 |
| `--fast` | Step 1→2→3(rút gọn)→4→5→6 |
| `--minimal` | Step 1→2→3(ghi artifact `no-review`)→4(chỉ dàn trang)→5→6 |

## Quy tắc cứng

- Cấm gộp bước, nhảy cóc hoặc giả mạo kết quả thẩm định
- Phải dùng công cụ `Agent` để gọi đúng subagent chỉ định; không được để luồng chính trả lời miệng thay cho output của subagent
- Chỉ thẩm định đúng một vòng; mọi `blocking issue` phải sửa đúng điểm hoặc có phán quyết của bạn rồi mới được sang Step 4/5
- Khi lỗi chỉ chạy bù bước bị hỏng, không lùi lại toàn bộ
- Tài liệu tham khảo chỉ nạp theo nhu cầu ở đúng từng bước

## Thứ tự ưu tiên

Yêu cầu của bạn > Cổng kiểm tra cứng của state machine > Ràng buộc dự án (tổng cương/thiết lập/ký ức) > Quy trình skill > Gợi ý tham khảo

## Truy vấn CSV (Step 2 theo nhu cầu)

```bash
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill write --table {tên_bảng_CSV} --query "{từ_khóa}" --genre {mã_thể_loại_Hán}
```

Điều kiện kích hoạt (giữ nguyên tên bảng CSV): nhân vật mới → `Quy-tắc-đặt-tên`, chiến đấu → `Cách-viết-cảnh`, đối thoại nhiều nhân vật → `Kỹ-thuật-viết`, tả cảm xúc → `Kỹ-thuật-viết`, tình tiết tần suất cao → `Cách-viết-cảnh`. Tham số `--genre` dùng tên thể loại chuẩn đặt trong nháy kép (như `"Huyền huyễn"`, `"Tiên hiệp"`, `"Đô thị"`).

## Quy trình thực thi

### Chuẩn bị: Kiểm tra trước (Preflight)

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT:?}/scripts"
export SKILL_ROOT="${CLAUDE_PLUGIN_ROOT:?}/skills/webnovel-write"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" preflight
export PROJECT_ROOT="$(python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" placeholder-scan --format text
```

### Chuẩn bị: Làm mới cây hợp đồng

`genre` đọc từ bản chụp cấu hình khởi tạo trong `.webnovel/state.json` để làm mới cây hợp đồng; nguồn chuẩn trước khi viết của luồng chính vẫn là các hợp đồng trong `.story-system/`. Trước khi gọi `story-system`, phải tách mục tiêu chương thực tế từ dàn ý chi tiết, cấm truyền chuỗi giữ chỗ như `{Mục tiêu chương}` hay `Chương N mục tiêu chương` làm query.

```bash
GENRE="$(python -X utf8 -c "import json,sys; s=json.load(open('${PROJECT_ROOT}/.webnovel/state.json',encoding='utf-8')); pi=s.get('project_info',{}); print(pi.get('genre') or s.get('project',{}).get('genre',''))")"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${CHAPTER_GOAL}" --genre "${GENRE}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage prewrite --format json
```

Tệp bắt buộc: `MASTER_SETTING.json` (tông truyện/điều cấm), `volume_{NNN}.json` (nhịp quyển), `chapter_{NNN}.review.json` (nút bắt buộc/vùng cấm). Thiếu tệp nào là chặn ngay.

`chapter_{NNN}.json` phải ưu tiên kiểm tra trường `chapter_directive` ở tầng ngoài cùng. `chapter_focus` chỉ được lấy từ `chapter_directive.goal` hoặc query thực tế, không được kế thừa từ tóm tắt tham khảo của `dynamic_context`.

Thứ tự của phiếu nhiệm vụ viết chương phải cố định như sau:
1. Ràng buộc cứng của chương: `chapter_directive.goal/time_anchor/chapter_span/countdown/chapter_end_open_question`
2. `CBN`/`CPNs`/`CEN` và `must_cover_nodes`
3. Vùng cấm của chương: `forbidden_zones` — vi phạm là không đạt
4. Chỉ dẫn văn phong: `reasoning`, cảnh báo OOC ở hồ sơ nhân vật chính, `anti_patterns`
5. Bổ sung cách viết cảnh: `dynamic_context` — chỉ dùng tham khảo văn phong, không được ghi đè ràng buộc của dàn ý chương

### Step 1: context-agent tạo phiếu nhiệm vụ viết chương

Phải dùng công cụ `Agent` để gọi `context-agent`; luồng chính không được tự tổng hợp phiếu nhiệm vụ.

Use the Agent tool to run `webnovel-writer:context-agent`.

Task:
- chapter={chapter_num}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- storage_path=${PROJECT_ROOT}/.webnovel
- state_file=${PROJECT_ROOT}/.webnovel/state.json (projection/read-model, chỉ đọc để tương thích)
- Thực hiện research trước, sau đó xuất phiếu nhiệm vụ viết chương gồm 5 phần theo đúng thứ tự: Ràng buộc cứng của chương → CBN/CPNs/CEN → Vùng cấm của chương → Chỉ dẫn văn phong → Tham khảo bổ sung từ `dynamic_context`.
- Trả về `blocker` nếu thiếu ngữ cảnh.

Thành phẩm: một phiếu nhiệm vụ viết chương có thể hỗ trợ độc lập cho Step 2 viết nháp.

Sau khi gọi, luồng chính phải ghi nhận tổng hợp `SubagentRun` (chỉ dùng cho báo cáo cuối):

```json
{
  "name": "context-agent",
  "user_label": "Thu thập căn cứ viết chương",
  "status": "completed | partial | failed | skipped",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 0,
  "outputs": []
}
```

Khi thiếu ngữ cảnh, dùng `legacy fallback`, thiếu dữ liệu phục bút, phiếu nhiệm vụ chưa đầy đủ hoặc thời gian xử lý bất thường, phải ghi vào `problems` / `auto_handled`, không được bỏ qua im lặng trong báo cáo cuối.

### Step 2: Viết nháp chính văn

Chỉ viết nháp dựa trên phiếu nhiệm vụ viết chương. Không nạp `core-constraints`/`anti-ai-guide` (đã nội hóa vào phiếu nhiệm vụ). Chỉ xuất thuần chính văn, không để placeholder. Khi có nút cấu trúc, triển khai xoay quanh `CBN`→`CPNs`→`CEN`. Viết bằng tư duy và văn phong truyện mạng tiếng Việt tự nhiên.

### Step 3: Thẩm định

Phải dùng công cụ `Agent` để gọi `reviewer`; luồng chính không được tự bịa JSON thẩm định.

Use the Agent tool to run `webnovel-writer:reviewer`.

Task:
- chapter={chapter_num}
- chapter_file=${CHAPTER_FILE}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- Chỉ trả về JSON đúng chuẩn reviewer schema, không ghi bất kỳ tệp nào.
- Không chấm điểm, không tóm tắt bằng lời.

`reviewer` chỉ trả về JSON; luồng chính chịu trách nhiệm dùng `Write` ghi JSON trả về vào `${PROJECT_ROOT}/.webnovel/tmp/review_results.json` (`reviewer` không giữ `Write`, là bên không ghi trực tiếp artifact này). Sau đó phải chạy `review-pipeline`; `review-pipeline` sẽ ghi đè chính đường dẫn đó thành artifact `review_result` chuẩn (có `blocking_count`) để `precommit gate` và các lệnh commit phía sau sử dụng.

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

Khi `reviewer` bị bỏ qua, thất bại, output không đầy đủ, `--minimal` ghi artifact `no-review`, có `blocking issue`, bỏ qua chiều kiểm tra hoặc thời gian xử lý bất thường, phải ghi vào `problems` / `auto_handled`, không được bỏ qua im lặng trong báo cáo cuối.

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" review-pipeline \
  --chapter {chapter_num} \
  --review-results "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --metrics-out "${PROJECT_ROOT}/.webnovel/tmp/review_metrics.json" \
  --report-file "Báo-cáo-thẩm-định/Chương-{chapter_num}-báo-cáo-thẩm-định.md" \
  --save-metrics
```

Chỉ thẩm định một vòng, chỉ gọi `reviewer` một lần. Với vấn đề `blocking=true`, sửa đúng điểm mà không đổi cốt truyện và không phá thiết lập rồi đi thẳng sang Step 4, không gọi lại `reviewer`; nếu thật sự không thể sửa dứt điểm vấn đề `blocking`, dùng `AskUserQuestion` để bạn phán quyết (chấp nhận bản hiện tại / tự sửa tay / hủy bỏ). Các vấn đề không phải `blocking issue` chuyển sang Step 4 xử lý. `--fast` chỉ kiểm tra `setting`/`timeline`/`continuity`.

`--minimal` không gọi `reviewer` và `review-pipeline`, nhưng phải **ghi đè** `review_results.json` `no-review` mới cho chương này (cấm dùng lại artifact cũ), để chuỗi commit ở Step 5 có `--review-result` hợp lệ (tiêu chí thành công "kết quả thẩm định đã lưu" vẫn được miễn trừ cho `--minimal`):

```bash
python -X utf8 -c "import json,os; from pathlib import Path; root=Path(os.environ['PROJECT_ROOT']); ch=int('{chapter_num}'); p=root/'.webnovel'/'tmp'/'review_results.json'; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps({'chapter':ch,'issues':[],'issues_count':0,'blocking_count':0,'has_blocking':False,'summary':'minimal mode: reviewer skipped by user-selected --minimal flow','review_skipped':True,'review_mode':'minimal'},ensure_ascii=False,indent=2),encoding='utf-8')"
```

### Step 4: Trau chuốt

Đọc theo phân đoạn với `references/polish-guide.md`: trước tiên dùng `Grep` khớp `^#{1,3} ` để định vị số dòng neo, rồi dùng `Read` với `offset`/`limit` lấy đúng đoạn — luồng chính lấy `## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)`; phần kiểm tra cuối Anti-AI đọc riêng hai đoạn `## 2A. Chi tiết kiểm tra Anti-AI (tương ứng bước 3 trong thứ tự thực hiện)` và `## Phase 1 bổ sung: Quy chuẩn Anti-AI (7 tầng, nguyên bản)` (kho từ vựng), không đọc toàn bộ tệp. `references/writing/typesetting.md` và `references/style-adapter.md` là tệp ngắn, đọc toàn bộ.

Thứ tự: sửa vấn đề không gây `blocking` → điều chỉnh văn phong → dàn trang → kiểm tra cuối Anti-AI.

Chỉ sửa cách diễn đạt, không sửa dữ kiện. Không được sang Step 5 khi `anti_ai_force_check=fail`. `--minimal` chỉ dàn trang.

### Step 5: Commit

#### 5.1 Data Agent trích xuất dữ kiện

Phải dùng công cụ `Agent` để gọi `data-agent`, tạo ba tệp JSON `fulfillment_result` / `disambiguation_result` / `extraction_result`, và tái sử dụng `review_results` ở Step 3.

Use the Agent tool to run `webnovel-writer:data-agent`.

Task:
- chapter={chapter_num}
- chapter_file=${CHAPTER_FILE}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- output_dir=${PROJECT_ROOT}/.webnovel/tmp
- Tạo ba artifact `fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json` theo đúng schema của bạn (xem mục định dạng đầu ra của `data-agent`).
- Bạn là bên ghi duy nhất của ba artifact này; không ghi trực tiếp `state/index/summaries/memory/vectors/projection`.

Schema các trường của artifact do `data-agent` tự định nghĩa và được runtime validator kiểm tra; luồng chính chỉ kiểm tra sự tồn tại của tệp và schema, không viết lại, không ghi bù và không trả lời miệng thay thế.

Sau khi gọi, luồng chính phải ghi nhận tổng hợp `SubagentRun` (chỉ dùng cho báo cáo cuối):

```json
{
  "name": "data-agent",
  "user_label": "Lưu dữ kiện cốt truyện chương",
  "status": "completed | partial | failed | skipped",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 0,
  "outputs": []
}
```

Trạng thái ghi ba artifact, schema không đạt, mục khử nhập nhằng `pending`, treo lâu không tiến triển hoặc output không đầy đủ phải ghi vào `problems`; việc tự chạy lại hoặc xử lý hạ cấp phải ghi vào `auto_handled`.

#### 5.2 Kiểm tra trước khi commit và CHAPTER_COMMIT

Chạy `precommit gate` trước:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage precommit --format json
```

Sau khi `precommit` đạt, chạy kiểm tra vùng thay đổi `git diff` chỉ đọc trước khi commit (kiểm tra quyền sở hữu ghi: chỉ đọc, không `stage`, không `commit`):

```bash
if git -C "${PROJECT_ROOT}" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git -C "${PROJECT_ROOT}" diff --name-status -- .
  git -C "${PROJECT_ROOT}" diff --check -- .
fi
```

Vùng thay đổi không được xuất hiện thư mục plugin, dự án truyện khác, chính văn chương khác hoặc tệp trạng thái viết tay không thuộc quy trình chương này; `git diff` chỉ bao phủ các tệp Git theo dõi được, còn ngữ nghĩa bên trong SQLite / `.webnovel/` do bước `postcommit` ở 5.3 và truy vấn chỉ đọc runtime xác minh. Nếu gốc dự án không phải git worktree, ghi nhận "bỏ qua kiểm tra git diff", không được vì thế mà bỏ qua `precommit gate`. Bước này chỉ đọc, cấm chạy `git add`/`git commit` tại đây.

Kiểm tra đạt xong mới chạy `chapter-commit`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" chapter-commit \
  --chapter {chapter_num} \
  --review-result "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --fulfillment-result "${PROJECT_ROOT}/.webnovel/tmp/fulfillment_result.json" \
  --disambiguation-result "${PROJECT_ROOT}/.webnovel/tmp/disambiguation_result.json" \
  --extraction-result "${PROJECT_ROOT}/.webnovel/tmp/extraction_result.json"
```

Phán quyết tự động: nếu `blocking_count>0` hoặc `missed_nodes` khác rỗng hoặc `pending` khác rỗng → `rejected`, ngược lại → `accepted`.

#### 5.3 Xác minh projection

Cả năm mục `projection_status` (`state/index/summary/memory/vector`) đều phải đạt `done` hoặc `skipped`.

`chapter_status` do `projection writer` tự động đẩy tiến trình: `accepted`→`committed`, `rejected`→`rejected`.

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage postcommit --format json
```

#### 5.4 Cô lập lỗi

Chưa sinh commit → chạy lại 5.2. Lỗi projection → chỉ chạy bù projection, không lùi lại Step 1–4.

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  projections retry --chapter {chapter_num} --format json
```

### Step 6: Sao lưu Git

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" backup \
  --chapter {chapter_num} \
  --chapter-title "{title}"
```

Việc sao lưu phải lấy `PROJECT_ROOT` đã phân giải làm chuẩn; cấm chạy lệnh `git add` toàn bộ trần từ thư mục cha của workspace để tránh lồng repo dự án truyện thành kho nhúng/submodule trong repo cha.

## Khế ước nhắc tiến trình và khôi phục thân thiện với tác giả

Trước khi bắt đầu viết chương, hãy nói rõ bằng ngôn ngữ cho tác giả biết mục tiêu lần này, các chặng chính và việc bạn có cần ngồi chờ bên cạnh hay không, không cam kết thời gian cố định. Nhắc tiến trình chỉ nêu đang làm gì và sẽ tạo ra gì, không xuất trực tiếp JSON thô, traceback hoặc log lệnh dài; chi tiết kỹ thuật ghi vào `.webnovel/logs/run_last.log`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" run-log \
  --event write-start \
  --payload-json "{\"chapter\": {chapter_num}, \"mode\": \"{mode}\"}" \
  --format text
```

Các chặng viết chương (tối đa 6 chặng):

1. Kiểm tra môi trường dự án: xác nhận dự án, placeholder và yêu cầu chương đều sẵn sàng.
2. Thu thập căn cứ viết chương: đọc dàn ý chương, diễn biến gần đây và phục bút chưa thu hồi.
3. Viết nháp chính văn: tạo nội dung chương dựa theo phiếu nhiệm vụ viết chương.
4. Kiểm tra bản viết: rà soát vấn đề gây chặn và gợi ý chỉnh sửa giá trị cao.
5. Lưu dữ kiện cốt truyện chương: trích xuất mức hoàn thành mục tiêu, nhập nhằng và dữ kiện mới.
6. Commit và sao lưu: ghi sổ cái dữ kiện chương, cập nhật tư liệu cốt truyện và sao lưu.

Khi chạy lại cùng một chương, trước hết đọc điểm dừng tin cậy:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" run-ledger write-resume \
  --chapter {chapter_num} \
  --mode "{mode}" \
  --format json
```

`run-ledger write-resume` chỉ đưa ra gợi ý chạy tiếp, không tự động ghi đè tệp. Lệnh này căn cứ trạng thái chính văn, kết quả thẩm định, các data artifact, commit, projection và sao lưu để xác định nên tiếp tục từ đâu. Khi chính văn đã bị sửa tay, dàn ý chương được cập nhật muộn hơn chính văn, hoặc chương này đã accepted mà chạy lại, phải dừng lại hỏi bằng lựa chọn giới hạn: giữ nguyên chính văn hiện tại / viết nháp lại / chỉ xem trạng thái; không được ghi đè phần tác giả đã sửa tay.

Sau mỗi bước trọng yếu, ghi `run-ledger record-write-step` với tối thiểu `step`, `status`, đường dẫn tệp vào/ra, `problems`, `auto_handled` và `duration_ms` để dùng cho lần chạy tiếp và báo cáo cuối.

Chiến lược xác nhận ít làm phiền: mặc định tiếp tục thực hiện; chỉ hỏi khi liên quan đến hướng sáng tác, tính nhất quán dữ kiện, nguy cơ ghi đè tệp hoặc có `blocking issue` không thể sửa đúng điểm. Khi cần bạn phán quyết, đưa 2–3 lựa chọn giới hạn và nêu rõ tác động của từng lựa chọn.

Khi bị kẹt phải nêu rõ điểm kẹt, phần đã hoàn thành và gợi ý khôi phục: ví dụ "Chính văn và báo cáo thẩm định (`Báo-cáo-thẩm-định/`) đã được giữ lại, bước lưu dữ kiện cốt truyện chương bị lỗi; chạy lại `/webnovel-write {chapter_num}` sẽ tiếp tục từ `data-agent`". Chỉ nhắc tới `.webnovel/logs/run_last.log` trong báo cáo cuối khi gặp sự cố không thể tự khôi phục; bình thường chỉ giữ log, không làm phiền bạn.

Cuối luồng phải gọi helper báo cáo cho tác giả, ưu tiên dùng kết quả từ helper để tổ chức phản hồi cuối:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" user-report \
  --stage write \
  --chapter {chapter_num} \
  --format text
```

## Cổng kiểm tra đủ điều kiện

1. Tệp chính văn tồn tại và không rỗng
2. Kết quả thẩm định đã lưu (trừ `--minimal`)
3. Mọi lỗi `blocking=true` phải được sửa đúng điểm ở Step 3 hoặc có phán quyết của bạn
4. `anti_ai_force_check=pass` (trừ `--minimal`)
5. `CHAPTER_COMMIT` đạt `accepted`, năm mục projection đều `done`/`skipped`
6. `chapter_status=committed` (projection tự động đẩy tiến trình)
7. Cả ba cổng `prewrite` / `precommit` / `postcommit` của `write-gate` đều đạt

## Khôi phục khi lỗi

Thiếu thẩm định → chạy lại Step 3. Thiếu tóm tắt/trạng thái/ký ức → chạy lại Step 5. Trau chuốt làm lệch dữ kiện → quay lại Step 4 sửa rồi chạy lại Step 5.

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
- Đường dẫn tệp chính văn.
- Đường dẫn báo cáo thẩm định.
- `.webnovel/tmp/review_results.json`.
- `.webnovel/tmp/fulfillment_result.json`.
- `.webnovel/tmp/disambiguation_result.json`.
- `.webnovel/tmp/extraction_result.json`.
- `.story-system/commits/chapter_{NNN}.commit.json`.
- Trạng thái cập nhật state / index / summary / memory / vector.
- Trạng thái sao lưu.
- Có thể viết tiếp chương sau hay chưa.

Quy tắc trạng thái:
- Khi `chapter-commit rejected`, bất kỳ `write-gate` nào `failed`, hoặc `projection failed`, trạng thái cuối không được ghi "Đã hoàn thành".
- Phải nêu rõ các mục bị bỏ qua của `--fast` và `--minimal`; khi `--minimal` bỏ qua thẩm định phải xếp vào "Đã tự động xử lý" hoặc "Đề xuất xác nhận", không được giả vờ đã hoàn thành thẩm định đầy đủ.
- Nếu có xảy ra `projection retry`, phải nêu rõ đã tự động xử lý và kết quả cuối cùng.

Phân loại bất thường:
- Đã tự động xử lý: `projection retry` thành công, RAG tạm thời hạ cấp nhưng không ảnh hưởng kết quả, artifact `no-review` cũ được ghi đè bằng artifact mới của chương này.
- Đề xuất xác nhận: tên nhân vật / tên thiết lập mới thêm, nhập nhằng độ tin cậy thấp nhưng không gây chặn, gợi ý thẩm định không gây chặn.
- Bắt buộc xử lý: `blocking issue` chưa được phán quyết, thiếu data artifact hoặc schema chưa đầy đủ, `commit rejected`, `projection failed`.

Đề xuất bước tiếp theo phải dùng ngôn ngữ hành động rõ việc + câu lệnh sao chép dùng ngay, ví dụ:

```text
- Tiếp theo bạn có thể viết chương kế tiếp:
  /webnovel-write {next_chapter}
```

Không ghi thống kê token; nếu cần chẩn đoán sự cố, chỉ đưa đường dẫn log hoặc gợi ý chạy `/webnovel-doctor`.
