---
name: webnovel-plan
description: Dựa trên tổng cương để sinh dàn ý quyển, dòng thời gian và dàn ý chi tiết từng chương, đồng thời ghi bù thiết lập mới phát sinh vào bộ thiết lập hiện có.
allowed-tools: Read Write Edit Bash AskUserQuestion
argument-hint: "[số quyển, ví dụ: 1]"
---

# Lập kế hoạch dàn ý (Outline Planning)

Trách nhiệm của agent chính: dựa trên tổng cương (`Dàn-ý/Tổng-cương.md`) để chi tiết hóa tăng dần dàn ý quyển / dòng thời gian / dàn ý chương, ghi bù thiết lập mới vào `Thiết-lập/` (bộ thiết lập) và làm mới hợp đồng viết chương của Story System. Không làm lại toàn bộ cốt truyện, không viết lại toàn bộ tổng cương hay bộ thiết lập.

## Nguyên tắc thực thi

1. Chỉ bổ sung tăng dần, không viết lại toàn bộ tổng cương hay bộ thiết lập.
2. Chốt nhịp cấp quyển trước, rồi mới tách dàn ý chương theo từng lô.
3. Dòng thời gian là ràng buộc cứng; mọi dàn ý chương bắt buộc phải có trường thời gian.
4. Nếu phát hiện tổng cương và bộ thiết lập xung đột, chặn trước rồi đợi bạn phán quyết.
5. Chuỗi ưu tiên: yêu cầu rõ ràng của bạn > xung đột cốt lõi và cao trào cuối quyển trong tổng cương > ràng buộc cứng của dòng thời gian > quy trình mặc định của skill > gợi ý trong tài liệu tham khảo.

## Điều kiện chặn

- Thư mục gốc dự án không hợp lệ hoặc thiếu `Dàn-ý/Tổng-cương.md` (tổng cương).
- Tổng cương thiếu tên quyển / phạm vi chương / xung đột cốt lõi / cao trào cuối quyển → chặn và yêu cầu bạn bổ sung.
- Step 2 / Step 8 phát hiện xung đột thiết lập → đánh dấu `BLOCKER`, đợi bạn phán quyết.
- Khi tách dàn ý chương hàng loạt mà thời gian nhảy lùi nhưng không đánh dấu hồi tưởng (flashback) → chặn lô hiện tại.
- Step 9 kiểm chứng thất bại → chỉ làm lại lô bị lỗi, không ghi đè cả quyển.

## Chuẩn bị môi trường

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SKILL_ROOT="${CLAUDE_PLUGIN_ROOT}/skills/webnovel-plan"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT}/scripts"
export PROJECT_ROOT="$(python "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" placeholder-scan --format text
```

Chạy `placeholder-scan` ở cả lúc bắt đầu và lúc kết thúc lập kế hoạch; nếu phát hiện placeholder ở giai đoạn `plan`, cảnh báo trước và bổ sung vào các tệp liên quan; trước khi bước vào viết chương tuyệt đối không để lại `[Chờ ...]` / `(tên tạm)` / `{giữ chỗ}` ở các thực thể liên quan tới chương hiện tại.

## Chiến lược đọc tài liệu (kích hoạt theo giai đoạn, không đọc trước toàn bộ reference)

Mỗi tài liệu tham khảo chỉ đọc khi đúng Step tương ứng kích hoạt, và ưu tiên đọc theo phân đoạn: dùng `Grep` khớp `^#{2,4} ` để định vị số dòng tiêu đề neo, rồi dùng `Read` với `offset`/`limit` lấy đúng đoạn mục tiêu.

| Kích hoạt | Cách đọc | Tệp |
|---|---|---|
| Step 4 | Toàn văn | `${SKILL_ROOT}/../../templates/output/Dàn-ý-Quyển-Bảng-tiết-tấu.md` |
| Step 5 | Toàn văn | `${SKILL_ROOT}/../../templates/output/Dàn-ý-Quyển-Dòng-thời-gian.md` |
| Step 6 luôn đọc | Phân đoạn | `${SKILL_ROOT}/../../references/genre-profiles.md` (chỉ đọc mục `### 2.x` của genre hiện tại) |
| Step 6 luôn đọc | Toàn văn | `${SKILL_ROOT}/../../references/shared/strand-weave-pattern.md` |
| Tách dàn ý chương luôn đọc | Phân đoạn | `${SKILL_ROOT}/../../references/outlining/plot-signal-vs-spoiler.md` |
| Step 6 cần điểm sảng | Phân đoạn | `${SKILL_ROOT}/../../references/shared/cool-points-guide.md` |
| Step 6/7 cần xung đột | Phân đoạn | `${SKILL_ROOT}/references/outlining/conflict-design.md` |
| Step 6/7 nhịp đặc thù | Phân đoạn | `${SKILL_ROOT}/references/outlining/genre-volume-pacing.md` |
| Step 7 phân tích sức hút đọc tiếp | Phân đoạn | `${SKILL_ROOT}/../../references/reading-power-taxonomy.md` |
| Step 7 chi tiết hóa dàn ý chương + quy chuẩn nút | Phân đoạn | `${SKILL_ROOT}/references/outlining/chapter-planning.md` |

Tham khảo sáng tác dạng CSV đọc bằng truy vấn, không `cat` cả bảng (giữ nguyên tên bảng CSV; `--genre` dùng tên thể loại chuẩn như `"Huyền huyễn"`, `"Tiên hiệp"`, `"Đô thị"`):

```bash
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill plan --table Điểm-sảng-và-nhịp-truyện --query "{xung_đột_cốt_lõi_cấp_quyển}" --genre "${GENRE}"
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill plan --table Môtíp-tình-tiết --query "{xung_đột_cốt_lõi_cấp_quyển}" --genre "${GENRE}"
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill plan --table Quy-tắc-đặt-tên --query "đặt tên nhân vật" --genre "${GENRE}"
```

## Quy trình thực thi

### Step 1: Nạp dữ liệu dự án và xác nhận điều kiện tiên quyết

```bash
# Cấu hình dự án / trạng thái chiếu (đọc để tương thích, không dùng làm nguồn chuẩn dữ kiện sau khi viết)
cat "$PROJECT_ROOT/.webnovel/state.json"

# Tổng cương (bản thiết kế toàn cục); xác nhận tên quyển/phạm vi chương/xung đột cốt lõi/cao trào cuối quyển, thiếu thì chặn
cat "$PROJECT_ROOT/Dàn-ý/Tổng-cương.md"

# Thể loại (lấy từ bản chụp cấu hình init; việc truy vấn CSV và đối khớp phán quyết phía sau phụ thuộc giá trị Hán này); nguồn chuẩn trước khi viết vẫn là .story-system/
GENRE="$(python -X utf8 -c "import json; s=json.load(open('${PROJECT_ROOT}/.webnovel/state.json',encoding='utf-8')); pi=s.get('project_info',{}); print(pi.get('genre') or s.get('project',{}).get('genre',''))")"
```

Đọc theo nhu cầu các tệp trong `Thiết-lập/` (thư mục bộ thiết lập): `Thiết-lập/Thế-giới-quan.md` (thế giới quan), `Thiết-lập/Hệ-thống-sức-mạnh.md` (hệ thống sức mạnh), `Thiết-lập/Hồ-sơ-nhân-vật-chính.md` (hồ sơ nhân vật chính), `Thiết-lập/Thiết-kế-phản-diện.md` (thiết kế phản diện), `.webnovel/idea_bank.json`.

**Đọc trạng thái xuyên quyển** (khi đã có quyển hoàn thành, tức có tệp trong `.webnovel/summaries/`, bắt buộc phải chạy):

```bash
# Tóm tắt 5 chương gần nhất
for ch in $(seq $((START_CH - 5)) $((START_CH - 1))); do
  cat "$PROJECT_ROOT/.webnovel/summaries/ch$(printf '%04d' $ch).md" 2>/dev/null
done

# Trạng thái nhân vật cốt lõi / quan hệ cốt lõi / phục bút đang hoạt động (chưa thu hồi xuyên quyển)
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" knowledge query-entity-state --entity "{protagonist_id}" --at-chapter {chương_cuối_quyển_trước}
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" knowledge query-relationships --entity "{protagonist_id}" --at-chapter {chương_cuối_quyển_trước}
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" memory-contract get-open-loops
```

### Step 2: Bổ sung nền tảng bộ thiết lập

Đưa `Thiết-lập/` từ khung sườn lên trạng thái "lập kế hoạch được, viết được". Chỉ bổ sung tăng dần, không xóa trắng, không viết lại cả tệp; phát hiện xung đột thì liệt kê ra trước và chặn lại.

- `Thiết-lập/Thế-giới-quan.md`: ranh giới thế giới, cấu trúc xã hội, công dụng các địa điểm then chốt.
- `Thiết-lập/Hệ-thống-sức-mạnh.md`: chuỗi cảnh giới, giới hạn, cái giá và thời gian hồi.
- `Thiết-lập/Hồ-sơ-nhân-vật-chính.md`: khát vọng, khuyết điểm, tài nguyên ban đầu và giới hạn.
- `Thiết-lập/Thiết-kế-phản-diện.md`: phân tầng tiểu/trung/đại phản diện và quan hệ đối xứng phản chiếu.

### Step 3: Chọn quyển mục tiêu và xác nhận phạm vi

Xác nhận tên quyển, phạm vi chương, xung đột cốt lõi và các yêu cầu đặc biệt (góc nhìn, tuyến tình cảm, dịch chuyển thể loại).

### Step 4: Tạo bảng tiết tấu quyển

Nạp mẫu `${SKILL_ROOT}/../../templates/output/Dàn-ý-Quyển-Bảng-tiết-tấu.md`.

Yêu cầu cứng: bắt buộc phải điền đảo chiều giữa quyển, nếu thật sự không có thì ghi "Không (lý do: ...)"; chuỗi khủng hoảng tăng dần ít nhất 3 nấc; móc câu (hook) mới ở cuối quyển phải hạ cánh được vào câu hỏi mở cuối chương của chương cuối cùng.

Tệp đầu ra: `Dàn-ý/Quyển-{volume_id}-Bảng-tiết-tấu.md` (bảng tiết tấu quyển).

### Step 5: Tạo dòng thời gian quyển

Nạp mẫu `${SKILL_ROOT}/../../templates/output/Dàn-ý-Quyển-Dòng-thời-gian.md`.

Yêu cầu cứng: phải xác định rõ hệ thống thời gian và độ dài thời gian của quyển này; nếu có sự kiện đếm ngược thì liệt kê và gắn nhãn `D-N`.

Tệp đầu ra: `Dàn-ý/Quyển-{volume_id}-Dòng-thời-gian.md` (dòng thời gian quyển).

### Step 6: Tạo khung dàn ý quyển

Bắt buộc đọc `${SKILL_ROOT}/../../references/genre-profiles.md` và `${SKILL_ROOT}/../../references/shared/strand-weave-pattern.md`; đọc theo nhu cầu các tài liệu điểm sảng / xung đột / nhịp truyện (xem bảng chiến lược đọc tài liệu).

Dàn ý quyển phải nêu rõ: tóm tắt quyển, nhân vật then chốt và cấp bậc phản diện, phân bố `Strand`, quy hoạch mật độ điểm sảng, quy hoạch phục bút, quy hoạch kích hoạt ràng buộc.

Kiểm tra nhất quán xuyên quyển (bắt buộc với các quyển không phải quyển đầu):

- Phục bút chưa thu hồi ở quyển trước phải xuất hiện trong quy hoạch phục bút của quyển mới (tiếp tục đẩy tiến trình hoặc đánh dấu thu hồi).
- Biến đổi quan hệ nhân vật phải được kế thừa, không được xem như quyển trước chưa từng xảy ra.
- Năng lực / cảnh giới nhân vật chính phải tiếp nối liền mạch, không tụt lùi hay nhảy cóc vô cớ (trừ khi có giải thích bằng cốt truyện).

### Step 7: Tạo dàn ý chương hàng loạt

Quy tắc chia lô: mặc định `10 chương/lô`; thể loại phức tạp hoặc đa tuyến song hành giảm xuống `8 chương/lô`; dòng thăng cấp đơn giản có thể nới lên `12 chương/lô`; không nên vượt quá `12 chương` mỗi lô.

Đọc theo nhu cầu `${SKILL_ROOT}/../../references/reading-power-taxonomy.md` và `${SKILL_ROOT}/references/outlining/chapter-planning.md`.

Mỗi chương phải đủ thông tin: mục tiêu, trở lực, cái giá, mốc thời gian, độ dài thời gian trong chương, chênh lệch thời gian với chương trước, trạng thái đếm ngược, điểm sảng, `Strand`, cấp bậc phản diện, góc nhìn/nhân vật chính, thực thể then chốt, biến đổi trong chương, câu hỏi mở cuối chương, móc câu (hook), cùng các nút cấu trúc `CBN`, `CPNs`, `CEN`, `Nút bắt buộc phải chạm`, `Vùng cấm của chương`.

Khi ghi ra tệp `Dàn-ý/Quyển-{volume_id}-Dàn-ý-chi-tiết.md`, giữ nguyên định dạng tiêu đề `### Chương N: {tiêu đề}` và các nhãn đầu dòng sau để `chapter_outline_loader.py` đọc lại chính xác:
- `- Mục tiêu:`
- `- Trở lực:`
- `- Cái giá:`
- `- Mốc thời gian:`
- `- Khoảng thời gian trong chương:`
- `- Trạng thái đếm ngược:`
- `- CBN:`
- `- CPNs:`
- `- CEN:`
- `- Nút bắt buộc phải chạm:`
- `- Vùng cấm của chương:`
- `- Câu hỏi mở cuối chương:`
- `- Loại móc câu:`
- `- Độ mạnh móc câu:`
- `- Thực thể then chốt:`
- `- Strand:`
- `- Tầng phản diện:`

#### Nút cấu trúc

Định dạng nút thống nhất theo mẫu `Chủ thể | Hành động/Biến đổi | Đối tượng/Kết quả` (khung xương phục vụ viết chương, không ép câu chữ SVO quá cứng). Giải thích đầy đủ, chi tiết trường và ví dụ xem mục `## 10. Quy chuẩn nút cấu trúc (CBN/CPNs/CEN)` trong `${SKILL_ROOT}/references/outlining/chapter-planning.md` — đọc phân đoạn theo nhu cầu, không chép thẳng vào tệp này.

Ràng buộc cốt lõi:

- Mỗi chương cố định 1 `CBN`, `2–4 CPN`, cố định 1 `CEN`; `CPNs` xếp theo thứ tự thời gian.
- Hai chương liền kề bắt buộc phải nối khớp logic `CEN -> CBN chương sau` (trừ chương đầu và chương cuối).
- `Nút bắt buộc phải chạm` tối đa 4 mục, khuyến nghị `CBN + CEN + 1~2 CPN cốt lõi`; nút tùy chọn chỉ làm gợi ý, không làm căn cứ đánh trượt chính.
- `Vùng cấm của chương` không quá 5 điều, chỉ ghi các vùng cấm cứng tuyệt đối không được xảy ra trong chương, không ghi gợi ý về văn phong.
- Tương thích ngược: khi dàn ý chương của dự án cũ thiếu các trường trên, luồng phía sau vẫn chạy bình thường, chỉ bỏ qua bước kiểm tra nút cấu trúc.

Tệp đầu ra: `Dàn-ý/Quyển-{volume_id}-Dàn-ý-chi-tiết.md` (dàn ý chi tiết quyển).

### Step 8: Ghi bù thiết lập mới vào bộ thiết lập hiện có

Đầu vào: bảng tiết tấu quyển, dòng thời gian quyển, dàn ý chi tiết quyển và các tệp trong `Thiết-lập/` hiện có.

Quy tắc ghi bù: chỉ bổ sung tăng dần vào các đoạn liên quan; nhân vật mới ghi vào `Hồ-sơ-nhân-vật-chính.md` hoặc `Nhóm-nhân-vật-chính.md`; thế lực / địa điểm / quy tắc mới ghi vào `Thế-giới-quan.md` hoặc `Hệ-thống-sức-mạnh.md`; cấp bậc phản diện mới ghi vào `Thiết-kế-phản-diện.md`.

Quy tắc cứng: nếu phát hiện xung đột với tổng cương hoặc thiết lập đã có, đánh dấu `BLOCKER` và dừng cập nhật tiếp.

### Step 9: Kiểm chứng, lưu và cập nhật trạng thái

Bắt buộc phải đạt: bảng tiết tấu / dòng thời gian / dàn ý chi tiết đều tồn tại và không rỗng; mỗi chương đủ trường thời gian; dòng thời gian tăng đơn điệu; đếm ngược tiến triển chính xác; thiết lập mới đã ghi bù; `BLOCKER=0`; khi có nút cấu trúc thì hai chương liền kề `CEN -> CBN` không xung đột logic rõ rệt và mỗi chương có `Nút bắt buộc phải chạm` không quá 4 mục.

Sau khi toàn bộ kiểm chứng đạt, tạo tệp ghi ngược có cấu trúc tường minh `Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json` (chỉ ghi các phục bút / vòng lặp mở được liệt kê tường minh trong quy hoạch, cấm tự suy đoán từ văn bản tự do của dàn ý quyển; giữ nguyên `"level": "vòng lặp mở kéo dài"` cho vòng lặp mở liên quyển):

```json
{
  "next_volume_anchor": {
    "volume": 2,
    "volume_name": "Tên quyển tiếp theo",
    "core_conflict": "Xung đột cốt lõi quyển tiếp theo",
    "volume_end_climax": "Cao trào cuối quyển tiếp theo"
  },
  "foreshadow_writeback": [
    {"content": "Phục bút mới được xác định rõ trong quy hoạch quyển này", "buried_chapter": "Chương 10", "payoff_chapter": "", "level": "cấp quyển"}
  ],
  "open_loop_writeback": [
    {"content": "Vấn đề vẫn tiếp tục mở sau khi kết thúc quyển này", "buried_chapter": "", "payoff_chapter": "", "level": "vòng lặp mở kéo dài"}
  ]
}
```

Thực hiện ghi ngược tối thiểu vào tổng cương (chỉ cập nhật tên quyển V+1 / xung đột cốt lõi / cao trào cuối quyển và bảng phục bút trong `Dàn-ý/Tổng-cương.md`, không tạo trước dàn ý chi tiết / bảng tiết tấu / dòng thời gian / dàn ý chương của quyển sau):

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" master-outline-sync \
  --volume {volume_id} \
  --writeback-file "Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json" \
  --format text
```

Cập nhật trạng thái:

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "$PROJECT_ROOT" update-state -- \
  --volume-planned {volume_id} \
  --chapters-range "{start}-{end}"
```

### Step 10: Làm mới hợp đồng viết chương Story System (bắt buộc chạy khi lần lập kế hoạch này đã chi tiết xuống từng chương)

`genre` đọc từ bản chụp cấu hình khởi tạo trong `state.json`; nguồn chuẩn trước khi viết của luồng chính là cây hợp đồng `.story-system/`. Phải tách `CHAPTER_GOAL` thực tế từ dàn ý chi tiết trước khi gọi, cấm truyền văn bản giữ chỗ như `{Mục tiêu chương}` / `Chương N mục tiêu chương`.

```bash
GENRE="$(python -X utf8 -c "import json; s=json.load(open('${PROJECT_ROOT}/.webnovel/state.json',encoding='utf-8')); pi=s.get('project_info',{}); print(pi.get('genre') or s.get('project',{}).get('genre',''))")"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" story-system "${CHAPTER_GOAL}" \
  --genre "${GENRE}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

Sau khi tạo xong, phải coi `.story-system/MASTER_SETTING.json`, `.story-system/volumes/`, `.story-system/chapters/`, `.story-system/reviews/` là đầu vào luồng chính cho bước viết chương sau đó. Trước khi bước vào viết chương không được còn `[Chờ ...]` / `(tên tạm)` / `{giữ chỗ}` của các thực thể liên quan tới chương hiện tại.

## Điều kiện thất bại cứng

- Bảng tiết tấu / dòng thời gian / dàn ý chi tiết không tồn tại hoặc rỗng.
- Thiếu đảo chiều giữa quyển mà không nêu lý do.
- Bất kỳ chương nào thiếu trường thời gian; thời gian nhảy lùi không gắn nhãn hồi tưởng; phép tính đếm ngược mâu thuẫn.
- Xung đột rõ rệt với xung đột cốt lõi hoặc cao trào cuối quyển trong tổng cương.
- Còn `BLOCKER` chưa được phán quyết.

## Quy tắc khôi phục

1. Chỉ làm lại lô bị lỗi, không ghi đè toàn bộ tệp cả quyển.
2. Khi lô cuối cùng không hợp lệ, chỉ xóa và viết lại đúng lô đó.
3. Chỉ cập nhật trạng thái sau khi mọi kiểm chứng đều đạt.

## Khế ước nhắc tiến trình và khôi phục thân thiện với tác giả

Trước khi bắt đầu lập kế hoạch, nói rõ quy trình lần này sẽ đi qua: kiểm tra tổng cương & thiết lập -> tạo bảng tiết tấu -> tạo dòng thời gian -> tách dàn ý chương -> ghi bù thiết lập mới -> làm mới hợp đồng viết chương. Nhắc tiến trình dùng ngôn ngữ dành cho tác giả, không xuất trực tiếp JSON thô, traceback hoặc log lệnh dài; chi tiết kỹ thuật ghi vào `.webnovel/logs/run_last.log`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" run-log \
  --event plan-progress \
  --payload-json "{\"stage\": \"plan\", \"volume\": {volume_id}}" \
  --format text
```

Mỗi lần nhắc tiến trình không quá hai dòng, chỉ nêu thao tác hiện tại và tác động, ví dụ: "Đang tách dàn ý từng chương cho quyển này: sẽ chốt rõ mục tiêu, mốc thời gian và vùng cấm của từng chương". Chiến lược xác nhận ít làm phiền: mặc định tiếp tục thực hiện; chỉ hỏi khi có xung đột giữa tổng cương và thiết lập, thời gian nhảy lùi, cần cân nhắc móc câu cuối quyển, hoặc cần ghi đè quy hoạch đã có.

Khi cần bạn phán quyết, dùng các lựa chọn giới hạn kèm tác động; ví dụ: giữ theo tổng cương / sửa bộ thiết lập / tạm dừng lập kế hoạch. Khi bị kẹt phải nêu rõ điểm kẹt, phần đã hoàn thành và gợi ý khôi phục, ví dụ: "Bảng tiết tấu và dòng thời gian đã được giữ lại, tách chương 21–30 bị lỗi; chạy lại `/webnovel-plan {volume_id}` sẽ chỉ làm lại lô bị lỗi".

Chỉ nhắc tới `.webnovel/logs/run_last.log` trong báo cáo cuối khi gặp sự cố không thể tự khôi phục; bình thường chỉ giữ log, không làm phiền bạn. Cuối luồng phải gọi helper báo cáo cho tác giả:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" user-report \
  --stage plan \
  --volume {volume_id} \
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
- `Dàn-ý/Quyển-{volume_id}-Bảng-tiết-tấu.md`.
- `Dàn-ý/Quyển-{volume_id}-Dòng-thời-gian.md`.
- `Dàn-ý/Quyển-{volume_id}-Dàn-ý-chi-tiết.md`.
- Thiết lập mới đã được ghi bù vào những tệp nào trong `Thiết-lập/`.
- `Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json`.
- `master-outline-sync`, `update-state` và việc làm mới hợp đồng Story System đã hoàn tất hay chưa.
- Kiểm tra placeholder, dòng thời gian và nối tiếp các nút có đạt hay không.

Phân loại bất thường:
- Đã tự động xử lý: chỉ làm lại lô lỗi, bổ sung placeholder không gây chặn, chạy lại làm mới hợp đồng.
- Đề xuất xác nhận: tên nhân vật mới, tên thế lực mới, móc câu cuối quyển cần bạn xem lại một lượt.
- Bắt buộc xử lý: xung đột tổng cương / bộ thiết lập, thời gian nhảy lùi, `BLOCKER` chưa phán quyết, còn placeholder của chương hiện tại.

Đề xuất bước tiếp theo phải dùng ngôn ngữ hành động rõ việc + câu lệnh sao chép dùng ngay, ví dụ:

```text
- Tiếp theo bạn có thể viết chương 1:
  /webnovel-write 1
```

Không ghi thống kê token; nếu cần chẩn đoán sự cố, chỉ đưa đường dẫn log hoặc gợi ý chạy `/webnovel-doctor`.
