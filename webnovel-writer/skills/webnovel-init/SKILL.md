---
name: webnovel-init
description: Khởi tạo chuyên sâu dự án truyện mạng. Thu thập đầy đủ thông tin sáng tác qua tương tác phân giai đoạn, tạo bộ khung dự án và các tệp ràng buộc sẵn sàng cho bước lập dàn ý và viết chương.
allowed-tools: Read Write Edit Grep Bash Agent AskUserQuestion WebSearch WebFetch
argument-hint: "[tên truyện hoặc ý tưởng (tùy chọn)]"
---

# Khởi tạo dự án (Chế độ chuyên sâu)

## Mục tiêu

- Tương tác có cấu trúc để thu thập đủ thông tin, tránh cảnh "tạo xong rồi phải làm lại".
- Tạo bộ khung sẵn sàng triển khai: `.webnovel/state.json`, `Thiết-lập/*` (thư mục bộ thiết lập), `Dàn-ý/Tổng-cương.md` (tổng cương), `.webnovel/idea_bank.json`, `.story-system/MASTER_SETTING.json`.
- Bảo đảm `/webnovel-plan` và `/webnovel-write` phía sau chạy thẳng được ngay.

## Nguyên tắc thực thi

1. Thu thập trước, khởi tạo sau; khi chưa vượt qua cổng kiểm tra đủ điều kiện, không chạy `webnovel.py init`.
2. Hỏi theo từng đợt, mỗi lượt chỉ hỏi những thông tin "hiện đang thiếu và sẽ chặn bước tiếp theo"; điều bạn đã nói rõ không hỏi lại, có mâu thuẫn thì để bạn phán quyết.
3. Phân rã sách tham khảo chỉ trả về kết quả có cấu trúc; trước khi người dùng xác nhận, không được ghi vào `idea_bank.json`, `.story-system`, `Thiết-lập` (bộ thiết lập), `Dàn-ý`, `Chính-văn`, `.webnovel/state.json` hoặc bất kỳ tệp canon/read model nào.

## Chiến lược nạp tài liệu tham khảo

Giải thích đường dẫn: `references/` là `skills/webnovel-init/references/`; `../../references/` là thư mục `references` dùng chung. Danh sách trường thu thập chi tiết xem `references/init-collection-schema.md` (đọc theo phân đoạn khi cần, thu thập từng mục; các mục bắt buộc lấy theo "Cổng kiểm tra đủ điều kiện").

| Bước | Kích hoạt | Tài liệu tham khảo |
|---|---|---|
| Step 1 | luôn đọc | `references/system-data-flow.md`, `references/genre-tropes.md` |
| Thu thập thể loại/điểm bán | luôn đọc | `../../references/genre-profiles.md` (chỉ đọc đoạn `genre` hiện tại) |
| Bế tắc nhân vật | Nhân vật một chiều | `references/worldbuilding/character-design.md` |
| Thế giới quan/sức mạnh | Theo nhu cầu | `references/worldbuilding/faction-systems.md`, `references/worldbuilding/power-systems.md`, `references/worldbuilding/world-rules.md`, `references/worldbuilding/setting-consistency.md` |
| Ràng buộc sáng tạo | Step 6 | `references/creativity/creativity-constraints.md` (các mục: phần thu thập đọc `## I. Schema gói ý tưởng (Idea Package)`, `## VI. Sáng tạo dẫn dắt bởi ràng buộc cứng (Hard Constraints)`, `## VIII. Hệ thống chấm điểm (Scoring System)`, phần hiển thị điểm đọc `### 8.1 Chấm điểm 5 chiều`), `references/creativity/selling-points.md` (các mục: khung `## 9. Mẫu định vị điểm bán cốt lõi`, bổ sung theo nhu cầu `### 1.3 Công thức vàng cho điểm bán cốt lõi`, `## 7. Danh sách kiểm tra thực chiến`); thể loại kết hợp đọc `creative-combination.md`; bế tắc đọc `inspiration-collection.md`; trúng thể loại đọc `anti-trope-*.md` |
| Đặt tên | Khi bắt đầu đặt tên | `python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill init --table Quy-tắc-đặt-tên --query "{đối_tượng_đặt_tên} {thể_loại}" --genre "{thể_loại}"` |

Đọc theo nhu cầu các tài liệu chi tiết dài ở trên (ràng buộc sáng tạo, kho phá sáo lộ, hướng dẫn thiết kế thế giới quan, mẫu điểm bán), không chép nội dung vào tệp này.

## Chiến lược công cụ

- `Read`/`Grep`: đọc ngữ cảnh dự án và tài liệu tham khảo.
- `Bash`: chạy `webnovel.py init`, kiểm tra tệp tồn tại, xác minh tối thiểu.
- `Agent`: tách tác vụ con song song; ở Step 1.5 khi bạn chọn phân rã sách tham khảo làm nguồn cảm hứng thì gọi `webnovel-writer:deconstruction-agent`.
- `AskUserQuestion`: phán quyết các phân nhánh then chốt, chọn phương án ứng viên, xác nhận cuối cùng.
- `WebSearch`/`WebFetch`: chỉ dùng khi bạn yêu cầu xu hướng thị trường/nền tảng, ràng buộc sáng tạo cần căn cứ nhạy theo thời gian, hoặc thông tin thể loại quá mơ hồ; luôn `search` trước rồi `fetch` kiểm chứng.

## Quy trình tương tác (Chế độ chuyên sâu)

### Step 1: Kiểm tra trước và nạp ngữ cảnh

Thiết lập môi trường (trước khi chạy lệnh bash):

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"

if [ -z "${CLAUDE_PLUGIN_ROOT}" ] || [ ! -d "${CLAUDE_PLUGIN_ROOT}/scripts" ]; then
  echo "ERROR: Chưa thiết lập CLAUDE_PLUGIN_ROOT hoặc thiếu thư mục: ${CLAUDE_PLUGIN_ROOT}/scripts" >&2
  exit 1
fi
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT}/scripts"
```

Việc bắt buộc:
- Xác nhận thư mục hiện tại ghi được; xác nhận script đầu vào `${SCRIPTS_DIR}/webnovel.py` tồn tại (chỉ hỗ trợ thư mục plugin).
- Trước khi khởi tạo, không dùng `where` để phân giải `WORKSPACE_ROOT` thành thư mục gốc dự án truyện; khi dự án mới chưa tồn tại, `where` có thể trỏ nhầm vào con trỏ cũ hoặc bộ truyện cũ.
- Chỉ in ra thư mục workspace và thư mục script, xác nhận mục tiêu khởi tạo sẽ nằm trong thư mục con có tên an toàn hóa theo tên truyện dưới workspace.
- Nạp tài liệu tham khảo tối thiểu: `references/system-data-flow.md`, `references/genre-tropes.md`; chỉ đọc `templates/genres/` theo nhu cầu sau khi đã chọn thể loại.

Đầu ra: "Danh sách thông tin đã biết" và "Danh sách chờ thu thập" trước khi bước vào thu thập chuyên sâu.

### Step 1.5: Hỏi nguồn cảm hứng (Tùy chọn)

Trước khi bước vào thu thập hạt nhân câu chuyện, phải dùng `AskUserQuestion` hoặc hỏi trực tiếp để xác nhận bạn có cung cấp nguồn cảm hứng hay không. Không mặc định phân tích truyện mẫu (tách sách), cũng không coi tác phẩm tham khảo là mục bắt buộc.

Gợi ý câu hỏi:

```text
Bạn muốn bắt đầu nguồn cảm hứng cho bộ truyện này từ đâu? Bạn có thể nêu thẳng ý tưởng gốc, hoặc cung cấp tác phẩm tham khảo để phân rã chắt lọc mô thức. Nếu muốn tách sách tham khảo, hãy gửi tên truyện + nền tảng và cố gắng kèm đoạn trích chương hoặc đường dẫn tệp văn bản; nếu không có tài liệu tham khảo, bạn có thể bỏ qua ngay.
```

Nguồn chấp nhận: ý tưởng gốc, phân rã tác phẩm tham khảo (tên truyện/nền tảng/đoạn trích chương/đường dẫn tệp), xu hướng thị trường, mẫu thể loại/kho phá sáo lộ/mảnh ý tưởng sẵn có.

Khi bạn chọn phân rã tác phẩm tham khảo và đã cung cấp đường dẫn văn bản hoặc đoạn trích chương, bắt buộc phải dùng công cụ `Agent` gọi `webnovel-writer:deconstruction-agent`, không được để luồng chính init trả lời miệng thay cho kết quả phân rã.

```text
Use the Agent tool to run `webnovel-writer:deconstruction-agent`.

Prompt: reference_title={reference_title}; reference_source={reference_source}; reference_text_path={reference_text_path}; reference_text_excerpt={reference_text_excerpt}; analysis_mode={quick|deep|auto}; init_goal={định hướng khởi tạo hiện tại hoặc rỗng}; target_genre={thể loại hoặc rỗng}. Chỉ trả về đối tượng JSON init_reference_research, không ghi bất kỳ tệp nào, không tạo thư mục, không ghi vào .story-system, .webnovel, Thiết-lập, Dàn-ý, Chính-văn, idea_bank.json, state.json hay bất kỳ tệp canon/read model nào.
```

Sau khi gọi, luồng chính phải ghi nhận một bản tổng hợp `SubagentRun` (chỉ dùng cho báo cáo cuối, không ghi vào canon):

```json
{
  "name": "deconstruction-agent",
  "user_label": "Phân rã tác phẩm tham khảo",
  "status": "completed | partial | failed | skipped",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 0,
  "outputs": []
}
```

Khi `quality.passed=false`, `confidence < 0.85`, đầu vào thiếu, văn bản không đọc được, hạ cấp xuống `quick mode` hoặc output chưa đầy đủ, bắt buộc phải ghi vào `problems` và đưa báo cáo cuối vào trạng thái "Đề xuất xác nhận / Bắt buộc xử lý".

Quy tắc xử lý:
- Khi chỉ có tên truyện/nền tảng mà không có văn bản hay đoạn trích, hỏi trước xem có bổ sung được đoạn trích/đường dẫn không; nếu không thể cung cấp thì chỉ coi sách tham khảo là "manh mối định hướng", tuyệt đối không bịa đặt ba chương vàng, nhân vật, thiết lập hay tình tiết của nguyên tác.
- Sau khi nhận JSON `init_reference_research` trả về, chỉ sử dụng các trường: `reader_promise`, `opening_hook_patterns`, `cool_point_loops`, `protagonist_patterns`, `antagonist_pressure_patterns`, `pacing_notes`, `borrowable_structures`, `differentiation_requirements`, `init_candidates`, `quality`.
- Kiểm tra `quality` trước: khi `quality.passed=false`, `confidence < 0.85` hoặc `warnings` khác rỗng, không được gộp các phương án ứng viên vào gói ràng buộc sáng tạo, chỉ được trình bày rủi ro và phần tài liệu cần bổ sung để bạn xác nhận.
- `do_not_copy` và `canon_contamination_warnings` phải đưa vào "Danh sách thông tin đã biết" làm lằn ranh đỏ cho quá trình tạo ý tưởng phía sau.
- Step 2–6 chỉ được dùng các mô thức đã được người dùng xác nhận và đã biến đổi thành cách thể hiện khác biệt cho bộ truyện này; cấm chép nguyên xi nhân vật, thiết lập, tổ chức, địa điểm, bàn tay vàng hay dữ kiện cốt truyện của sách tham khảo vào tệp dự án mới.

### Step 2: Hạt nhân câu chuyện và định vị thương mại

Bắt buộc thu thập: tên truyện, thể loại (hỗ trợ kết hợp A+B), quy mô mục tiêu (tổng số từ hoặc tổng số chương), tóm tắt một câu, xung đột cốt lõi, độc giả/nền tảng mục tiêu.

Tập hợp thể loại chuẩn `canonical` (ghi vào `project_info.genre`, dùng đúng tên tiếng Việt dưới đây khi gọi CLI `--genre`; `init_project.py` và `story_system_engine.py` từ chối mã hồ sơ tiếng Anh như `xianxia`): `Đô thị`, `Huyền huyễn`, `Tiên hiệp`, `Kỳ huyễn`, `Khoa huyễn`, `Lịch sử`, `Huyền nghi`, `Trò chơi`, `Ngôn tình cổ đại`, `Ngôn tình hiện đại`, `Ngôn tình kỳ ảo`, `Niên đại`, `Điền văn`, `Xuyên nhanh`, `Đồng nhân`.

Bạn có thể mô tả tự do phân nhánh `preset` / môtíp / hình thức bằng tiếng Việt; script khởi tạo sẽ ánh xạ về `canonical` và nạp mẫu tương ứng theo `taxonomy` (ví dụ: `Tu tiên`, `Dòng hệ thống`, `Quy tắc quái đàm`, `Cung đấu trạch đấu`, `eSports`, `Mạt thế`). Ưu tiên để bạn mô tả tự do rồi cấu trúc hóa xác nhận lại lần hai; nếu bí ý tưởng thì gợi ý 2–4 hướng ứng viên.

### Step 3: Khung nhân vật và xung đột quan hệ

Bắt buộc thu thập: tên nhân vật chính, khát vọng của nhân vật chính, khuyết điểm của nhân vật chính (thứ khiến họ phải trả giá), cấu trúc nhân vật chính (khi truyền vào CLI `--protagonist-structure` dùng `một nhân vật chính`, `hai nhân vật chính`, `nhiều nhân vật chính` hoặc `quần tượng nhân vật chính`), cấu hình tuyến tình cảm (giá trị `heroine_config`: `không nữ chính` / `một nữ chính` / `nhiều nữ chính`), phân tầng phản diện (tiểu/trung/đại) và một câu đối xứng phản chiếu giữa phản diện với nhân vật chính. Tùy chọn: nhãn nguyên mẫu nhân vật chính, phân công trong nhóm đa nhân vật chính.

### Step 4: Bàn tay vàng và cơ chế trả thưởng

Bắt buộc thu thập: loại bàn tay vàng (có thể là `"không bàn tay vàng"`), tên bàn tay vàng/hệ thống (nếu không có thì để trống), phong cách, độ lộ diện, cái giá bất khả nghịch (phải có cái giá hoặc nêu rõ `"Không + lý do"`), nhịp tăng trưởng.
Bắt buộc theo điều kiện: dòng hệ thống phải nêu tính cách hệ thống + nhịp nâng cấp; trọng sinh phải nêu mốc thời điểm trọng sinh + mức độ nguyên vẹn của ký ức; truyền thừa/khí linh phải nêu ranh giới hỗ trợ + giới hạn ra tay.

### Step 5: Thế giới quan và quy tắc sức mạnh

Bắt buộc thu thập: quy mô thế giới (một thành/đa vực/đại lục/đa giới), loại hình hệ thống sức mạnh, cục diện thế lực, tầng lớp xã hội và phân bổ tài nguyên.
Theo thể loại: hệ thống tiền tệ và quy tắc quy đổi, phân cấp tông môn/tổ chức, chuỗi cảnh giới và các tiểu cảnh giới.

### Step 6: Gói ràng buộc sáng tạo (hạt nhân tạo khác biệt)

Quy trình:
1. Tổng hợp các nguồn cảm hứng đã xác nhận ở Step 1.5: ý tưởng gốc, kết quả phân rã sách tham khảo, xu hướng thị trường, mẫu thể loại hoặc kho phá sáo lộ.
2. Dựa vào ánh xạ thể loại để nạp kho phá sáo lộ (tối đa 2 kho liên quan chính).
3. Sinh 2–3 bộ gói ý tưởng, mỗi bộ gồm: một câu điểm bán cốt lõi, 1 quy tắc phá sáo lộ, 2–3 ràng buộc cứng, một câu dẫn dắt từ khuyết điểm nhân vật chính, một câu đối xứng phản chiếu từ phản diện, móc câu (hook) mở màn.
4. Sàng lọc ba câu hỏi: Vì sao thể loại này bắt buộc phải viết như vậy? Thay bằng nhân vật chính thông thường thì câu chuyện có sụp không? Điểm bán có nói gọn trong một câu mà không đụng khuôn mẫu cũ không?
5. Hiển thị chấm điểm 5 chiều (chi tiết xem mục `### 8.1 Chấm điểm 5 chiều` trong `references/creativity/creativity-constraints.md`) để hỗ trợ ra quyết định.
6. Bạn chọn phương án cuối cùng, hoặc từ chối kèm lý do.

Ghi chú:
- Nếu bạn yêu cầu "bám sát thị trường hiện tại", có thể kích hoạt tra cứu bên ngoài và ghi rõ mốc thời gian.
- Nếu có dùng phân rã sách tham khảo, khi trình bày phương án ứng viên phải ghi rõ nguồn tham khảo, cách chuyển hóa, hạng mục cấm sao chép và yêu cầu tạo khác biệt; trước khi bạn xác nhận rõ ràng, không ghi vào `idea_bank.json` hay bất kỳ tệp dự án mới nào.

### Step 7: Nhắc lại để đối chiếu nhất quán và xác nhận cuối

Phải xuất "Bản nháp tóm tắt khởi tạo" để bạn xác nhận: hạt nhân câu chuyện (thể loại/tóm tắt một câu/xung đột cốt lõi), hạt nhân nhân vật chính (khát vọng/khuyết điểm), hạt nhân bàn tay vàng (năng lực và cái giá), hạt nhân thế giới (quy mô/sức mạnh/thế lực), hạt nhân ràng buộc sáng tạo (phá sáo lộ + ràng buộc cứng).

Quy tắc xác nhận: khi bạn chưa xác nhận rõ ràng thì không chạy bước tạo dự án; nếu bạn chỉ sửa cục bộ, quay lại đúng Step tương ứng để thu thập lại tối thiểu.

## Cổng kiểm tra đủ điều kiện (bắt buộc vượt qua)

Khi chưa đáp ứng đủ các điều kiện sau, cấm chạy `webnovel.py init`:

1. Tên truyện và thể loại (có thể kết hợp, đã ánh xạ sang mã Hán chuẩn) đã được xác định.
2. Quy mô mục tiêu tính được thành số (ít nhất có tổng số từ hoặc tổng số chương).
3. Tên nhân vật chính + khát vọng + khuyết điểm đã đầy đủ.
4. Quy mô thế giới + loại hình hệ thống sức mạnh đã đầy đủ.
5. Loại bàn tay vàng đã xác định (cho phép `"không bàn tay vàng"`).
6. Ràng buộc sáng tạo đã xác định: 1 quy tắc phá sáo lộ + ít nhất 2 ràng buộc cứng, hoặc bạn từ chối rõ ràng và đã ghi nhận lý do.

## Quy tắc an toàn thư mục dự án (bắt buộc)

- `project_root` phải được tạo từ tên truyện đã an toàn hóa: `PROJECT_ROOT="${WORKSPACE_ROOT}/${PROJECT_SLUG}"`; nếu kết quả rỗng hoặc bắt đầu bằng `.` thì tự động thêm tiền tố `proj-`.
- Cấm tạo tệp dự án bên dưới thư mục plugin (`${CLAUDE_PLUGIN_ROOT}`); cấm lấy thẳng `WORKSPACE_ROOT` làm `PROJECT_ROOT`, trừ khi bạn chỉ định rõ thư mục hiện tại chính là thư mục gốc của bộ truyện.
- Trước khi khởi tạo phải hiển thị và xác nhận `WORKSPACE_ROOT`, `PROJECT_SLUG`, `PROJECT_ROOT`.

```bash
PROJECT_SLUG="$(python -X utf8 -c "import re,sys; title=sys.argv[1].strip(); slug=re.sub(r'[\\\\/:*?\"<>|]+','',title); slug=re.sub(r'\\s+','-',slug).strip('-'); print(('proj-' + slug) if (not slug or slug.startswith('.')) else slug)" "{title}")"
PROJECT_ROOT="${WORKSPACE_ROOT}/${PROJECT_SLUG}"
echo "WORKSPACE_ROOT=${WORKSPACE_ROOT}"
echo "PROJECT_SLUG=${PROJECT_SLUG}"
echo "PROJECT_ROOT=${PROJECT_ROOT}"
```

## Thực thi khởi tạo

### 1) Chạy script khởi tạo

Toàn bộ tham số lấy từ đối tượng thu thập ở trên (tên truyện/thể loại/nhân vật chính/bàn tay vàng/thế giới quan/phản diện/ràng buộc sáng tạo, v.v.), ánh xạ từng trường sang cờ `--*` của `webnovel.py init`; danh sách trường đầy đủ xem `references/init-collection-schema.md`, có thể chạy `python "${SCRIPTS_DIR}/webnovel.py" init --help` để đối chiếu tên tùy chọn. Lưu ý truyền đúng tên thể loại tiếng Việt (ví dụ `"Huyền huyễn"`, `"Tiên hiệp"`, `"Đô thị"`) ở đối số `{genre}` và đặt trong dấu nháy kép vì có khoảng trắng.

```bash
python "${SCRIPTS_DIR}/webnovel.py" init \
  "${PROJECT_ROOT}" "{title}" "{genre}" \
  --protagonist-name "{protagonist_name}" \
  --target-words {target_words} --target-chapters {target_chapters} \
  --protagonist-desire "{protagonist_desire}" --protagonist-flaw "{protagonist_flaw}" \
  --golden-finger-type "{gf_type}" --gf-irreversible-cost "{gf_irreversible_cost}" \
  --world-scale "{world_scale}" --power-system-type "{power_system_type}" \
  --core-selling-points "{core_points}"
  # Các trường còn lại (cấu trúc/tuyến tình cảm/phản diện/thế lực/tiền tệ/cảnh giới/nguyên mẫu/độc giả/nền tảng...) tiếp tục nối thêm tùy chọn --* tương ứng
```

### 2) Ghi `idea_bank.json`

Ghi vào `.webnovel/idea_bank.json`, nội dung phải khớp với phương án đã chốt cuối cùng:

```json
{
  "selected_idea": {"title": "", "one_liner": "", "anti_trope": "", "hard_constraints": []},
  "constraints_inherited": {"anti_trope": "", "hard_constraints": [], "protagonist_flaw": "", "antagonist_mirror": "", "opening_hook": ""}
}
```

### 3) Patch tổng cương

`Dàn-ý/Tổng-cương.md` (tổng cương) phải bổ sung đủ: tóm tắt một câu, tuyến chính/tuyến ngầm cốt lõi, ràng buộc sáng tạo (phá sáo lộ, ràng buộc cứng, khuyết điểm nhân vật chính, phản chiếu phản diện), phân tầng phản diện và các mốc điểm sảng then chốt (2–3 mốc).

### 4) Tạo cây hợp đồng trước khi viết (Khởi tạo Story System)

Ngay sau khi `init` xong, tạo `MASTER_SETTING` để bước `plan` sau đó có căn cứ về tông truyện và điều cấm. Tại đây không truyền `--chapter` (chỉ tạo `MASTER_SETTING.json` và `anti_patterns.json`), cũng không truyền `--emit-runtime-contracts` (chưa có dữ liệu quyển/chương); tới bước `plan` khi tách xuống chương cụ thể mới tạo các hợp đồng `volume`/`chapter`/`review`.

```bash
GENRE="$(python -X utf8 -c "import json,os; root=os.environ['PROJECT_ROOT']; s=json.load(open(root + '/.webnovel/state.json',encoding='utf-8')); pi=s.get('project_info',{}); print(pi.get('genre') or s.get('project',{}).get('genre',''))")"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${GENRE}" --genre "${GENRE}" --persist --format json
```

## Xác minh và bàn giao

```bash
test -f "${PROJECT_ROOT}/.webnovel/state.json"
find "${PROJECT_ROOT}/Thiết-lập" -maxdepth 1 -type f -name "*.md"
test -f "${PROJECT_ROOT}/Dàn-ý/Tổng-cương.md"
test -f "${PROJECT_ROOT}/.webnovel/idea_bank.json"
test -f "${PROJECT_ROOT}/.story-system/MASTER_SETTING.json"
test "$(basename "${PROJECT_ROOT}")" = "${PROJECT_SLUG}"
```

Tiêu chí thành công:
- `state.json` tồn tại và `title`/`genre`/`target_words`/`target_chapters` không rỗng.
- Các tệp cốt lõi trong `Thiết-lập/` tồn tại: `Thế-giới-quan.md`, `Hệ-thống-sức-mạnh.md`, `Hồ-sơ-nhân-vật-chính.md`; truyện đơn nhân vật chính không tạo `Nhóm-nhân-vật-chính.md`, `heroine_config=không nữ chính` không tạo `Hồ-sơ-nữ-chính.md`.
- Mặc định không tạo `Bàn-tay-vàng.md`, `Thể-loại-kết-hợp-Logic-dung-hợp.md`, `Kế-hoạch-điểm-sảng.md` hay thư mục rỗng; những nội dung này lấy `Hồ-sơ-nhân-vật-chính.md`, `Thế-giới-quan.md` và dàn ý quyển làm nguồn dữ kiện.
- `Tổng-cương.md` đã điền đầy đủ tuyến chính cốt lõi và các trường ràng buộc; `idea_bank.json` đã được ghi và khớp với phương án chốt cuối cùng.
- `.story-system/MASTER_SETTING.json` tồn tại và `route.primary_genre` không rỗng.

## Xử lý lỗi (Khôi phục tối thiểu)

Kích hoạt: thiếu tệp then chốt; tổng cương thiếu trường quan trọng; ràng buộc đã bật nhưng `idea_bank.json` bị thiếu hoặc không khớp.

Khôi phục: chỉ bổ sung phần còn thiếu, không hỏi lại toàn bộ; chỉ chạy lại bước nhỏ nhất (thiếu tệp → chạy lại `webnovel.py init`; tổng cương thiếu trường → chỉ patch tổng cương; `idea_bank` lệch → chỉ ghi lại tệp này); xác minh lại, tất cả đạt rồi mới kết thúc.

## Khế ước nhắc tiến trình và khôi phục thân thiện với tác giả

Trước khi bắt đầu khởi tạo, nói rõ lần này sẽ trải qua: thu thập hạt nhân câu chuyện -> xác nhận ràng buộc sáng tạo -> tạo bộ khung dự án -> ghi hồ sơ khởi đầu của truyện -> xác minh khả năng vào bước lập dàn ý. Nhắc tiến trình dùng ngôn ngữ dành cho tác giả, không xuất trực tiếp JSON thô, traceback hoặc log lệnh dài; chi tiết kỹ thuật ghi vào `.webnovel/logs/run_last.log`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" run-log \
  --event init-progress \
  --payload-json "{\"stage\": \"init\"}" \
  --format text
```

Mỗi lần nhắc tiến trình không quá hai dòng, chỉ nêu thao tác hiện tại và tác động, ví dụ: "Đang tạo bộ khung dự án: sẽ khởi tạo bộ thiết lập, tổng cương và hồ sơ truyện ban đầu". Chiến lược xác nhận ít làm phiền: mặc định tiếp tục thu thập và khởi tạo; chỉ những điểm như thiết lập cốt lõi, việc dùng kết quả phân rã tham khảo, an toàn thư mục dự án và phương án chốt trước khi ghi vào canon mới cần bạn chốt.

Khi cần bạn phán quyết, dùng các lựa chọn giới hạn kèm tác động của từng lựa chọn; ví dụ: giữ nguyên thiết lập hiện tại / sửa cục bộ / tạm dừng khởi tạo. Khi bị kẹt phải nêu rõ điểm kẹt, phần đã hoàn thành và gợi ý khôi phục, ví dụ: "Bộ thiết lập đã được tạo, hồ sơ khởi đầu Story System còn thiếu; chạy lại `/webnovel-init` sẽ chỉ bổ sung tệp còn thiếu".

Chỉ nhắc tới `.webnovel/logs/run_last.log` trong báo cáo cuối khi gặp sự cố không thể tự khôi phục; bình thường chỉ giữ log, không làm phiền bạn. Cuối luồng phải gọi helper báo cáo cho tác giả:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" user-report \
  --stage init \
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
- Thư mục dự án, `.webnovel/state.json`, `.webnovel/idea_bank.json`.
- `Thiết-lập/Thế-giới-quan.md`, `Thiết-lập/Hệ-thống-sức-mạnh.md`, `Thiết-lập/Hồ-sơ-nhân-vật-chính.md`, `Thiết-lập/Thiết-kế-phản-diện.md`.
- `Dàn-ý/Tổng-cương.md`, `.story-system/MASTER_SETTING.json`.
- Có sử dụng phân rã tác phẩm tham khảo hay không; trạng thái chưa ghi vào canon trước khi người dùng xác nhận.
- Thông tin còn thiếu có ảnh hưởng tới bước `/webnovel-plan` tiếp theo hay không.

Phân loại bất thường:
- Đã tự động xử lý: script bổ sung thư mục còn thiếu, chạy lại bước khởi tạo tối thiểu, tạo lại tệp phi nội dung bị thiếu, v.v.
- Đề xuất xác nhận: chất lượng phân rã tham khảo hơi thấp, ý tưởng ứng viên cần bạn xem lại một lượt.
- Bắt buộc xử lý: thiết lập cốt lõi chưa xác nhận, thư mục dự án không an toàn, tệp then chốt vẫn thiếu.

Đề xuất bước tiếp theo phải dùng ngôn ngữ hành động rõ việc + câu lệnh sao chép dùng ngay, ví dụ:

```text
- Tiếp theo bạn có thể lập dàn ý quyển 1:
  /webnovel-plan 1
```

Không ghi thống kê token; nếu cần chẩn đoán sự cố, chỉ đưa đường dẫn log hoặc gợi ý chạy `/webnovel-doctor`.
