# Kế hoạch sửa tính trọn vẹn của chuỗi Init→Plan→Write

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** sửa 7 điểm đứt gãy nhìn từ góc người dùng trong toàn chuỗi init→plan→write→plan→write, bảo đảm thể loại luân chuyển từ init tới tầng phán quyết, story-system được kích hoạt đúng lúc, plan khi xuyên quyển nhận biết được nội dung đã viết.

**Architecture:** xoay quanh quyết định cốt lõi "thể loại là nguồn sự thật duy nhất do init ghi vào state.json", sửa dần từ tầng dữ liệu (bổ sung biệt danh trong CSV) tới tầng quy trình (chuẩn hóa SKILL.md).

**Tech Stack:** CSV (UTF-8 BOM), Python CLI, Markdown prompt files

**Các quyết định đã xác nhận:**
1. Thể loại ghi vào state.json ở giai đoạn init, mọi khâu sau đều đọc từ đây, không cho query free-text quyết định định tuyến nữa
2. Kết quả tìm kiếm CSV là tham khảo sáng tác, dàn ý/dàn ý chương có trọng số cao nhất (chỉ sau ý kiến người dùng)
3. chapter_brief.json chỉ chở siêu dữ liệu phán quyết/định tuyến, không giả làm hợp đồng nội dung cấp chương
4. rejected chapter không chặn chương sau, giao người dùng quyết
5. Căn cứ để plan viết quyển: dàn ý + ý kiến người dùng + trạng thái cốt truyện đã có + tìm kiếm CSV

---

## Task 1: Bổ sung biệt danh thể loại của init vào bảng phán quyết

**Vấn đề:** tên thể loại init hỗ trợ (Tu tiên, Dòng hệ thống, Cao võ, Tây huyễn, v.v.) không khớp tên thể loại của bảng phán quyết (Tiên hiệp phương Đông, Kỳ huyễn phương Tây, v.v.), khiến tầng phán quyết không có hiệu lực với một số thể loại.

**Files:**
- Modify: `webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv`
- Modify: `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`

- [ ] **Step 1: Lập ánh xạ thể loại init → thể loại phán quyết**

Tập thể loại liệt kê ở dòng 110-113 của init SKILL.md:

```
Nhóm huyền huyễn tu tiên: Tu tiên | Dòng hệ thống | Cao võ | Tây huyễn | Dòng vô hạn | Mạt thế | Khoa huyễn
Nhóm đô thị hiện đại: Đô thị dị năng | Đô thị đời thường | Đô thị não động | Đề tài hiện thực | Đề tài hắc ám | eSports | Truyện livestream
Nhóm ngôn tình: Ngôn tình cổ đại | Cung đấu trạch đấu | Ngọt sủng thanh xuân | Hào môn tổng tài | ...
Thể loại đặc thù: Quy tắc quái đàm | Huyền nghi não động | Huyền nghi linh dị | Lịch sử cổ đại | Lịch sử não động | ...
```

Ánh xạ tới 7 thể loại phán quyết hiện có:

| Tên thể loại của init | → Thể loại phán quyết |
|------------|-----------|
| Tu tiên, Tiên hiệp | Tiên hiệp phương Đông |
| Tây huyễn, Kỳ huyễn phương Tây | Kỳ huyễn phương Tây |
| Mạt thế, Khoa huyễn | Khoa huyễn mạt thế |
| Đô thị dị năng, Đô thị não động, Đề tài hiện thực | Đô thị đời thường |
| Đô thị tu chân, Tu chân hiện đại | Đô thị tu chân |
| Cao võ, Đô thị dị năng (hướng cao võ) | Đô thị cao võ |
| Lịch sử cổ đại, Lịch sử não động | Lịch sử cổ đại |
| Dòng hệ thống, Dòng vô hạn | Tiên hiệp phương Đông (fallback, phần lớn là biến thể tu tiên) |

Những thể loại không nằm trong ánh xạ (nhóm ngôn tình, quy tắc quái đàm, huyền nghi, v.v.) tạm chưa có dòng phán quyết, đi theo fallback phán quyết rỗng.

- [ ] **Step 2: Bổ sung biệt danh vào cột từ khóa của Quy-tắc-phán-quyết.csv**

Cột "Từ khóa" của mỗi dòng thêm tên thể loại init:

| Thể loại phán quyết | Từ khóa hiện tại | Thêm |
|---------|-----------|------|
| Kỳ huyễn phương Tây | `Kỳ huyễn phương Tây\|Kỳ huyễn` | `\|Tây huyễn` |
| Tiên hiệp phương Đông | `Tiên hiệp phương Đông\|Tiên hiệp` | `\|Tu tiên\|Dòng hệ thống\|Dòng vô hạn` |
| Khoa huyễn mạt thế | `Khoa huyễn mạt thế\|Mạt thế\|Khoa huyễn` | (đã phủ) |
| Đô thị đời thường | `Đô thị đời thường\|Đô thị` | `\|Đô thị não động\|Đề tài hiện thực\|Đề tài hắc ám` |
| Đô thị tu chân | `Đô thị tu chân\|Tu chân\|Tu chân hiện đại` | (đã phủ) |
| Đô thị cao võ | `Đô thị cao võ\|Cao võ\|Đô thị dị năng` | (đã phủ) |
| Lịch sử cổ đại | `Lịch sử cổ đại\|Lịch sử\|Cổ đại` | `\|Lịch sử não động` |

Sửa tệp CSV, thêm vào cột "Từ khóa" của dòng tương ứng.

- [ ] **Step 3: Cập nhật đồng bộ độ phủ biệt danh của bảng định tuyến**

8 dòng hiện có của bảng định tuyến `Suy-luận-thể-loại-và-tông-truyện.csv` là dòng truyện (dòng từ hôn, quy tắc quái đàm, v.v.), không phải thể loại lớn. **Không sửa các dòng hiện có**.

Nhưng bảng định tuyến hiện thiếu dòng cho thể loại lớn như "Tiên hiệp phương Đông", "Kỳ huyễn phương Tây", "Khoa huyễn mạt thế". Khi genre của người dùng là "Tu tiên", `_route()` có thể không khớp dòng nào (vì các dòng hiện có đều là dòng truyện cụ thể).

Cần xác nhận: bảng định tuyến có phải bổ sung dòng "thể loại lớn" không? Kiểm tra logic fallback của `_route()` — nếu không khớp thì dùng tham số `--genre` làm `explicit_genre_fallback`, đi theo bảng gợi ý mặc định. Fallback này đủ dùng.

Kết luận: **không sửa bảng định tuyến**. Bổ sung biệt danh vào bảng phán quyết là được. Khi định tuyến không khớp thì fallback tới bảng gợi ý mặc định + bảng phán quyết vẫn khớp được qua `_load_reasoning(genre)`.

- [ ] **Step 4: Chạy test xác nhận**

```bash
cd "D:\wk\novel skill\webnovel-writer\webnovel-writer" && python -m pytest scripts/data_modules/tests/test_csv_config.py scripts/data_modules/tests/test_reasoning_engine.py -v --tb=short
```

- [ ] **Step 5: Commit**

```bash
cd "D:\wk\novel skill\webnovel-writer" && git add webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv && git commit -m "fix: expand reasoning table genre aliases to cover init genre names"
```

---

## Task 2: Chuẩn hóa đầu vào genre của story-system theo nguồn sự thật duy nhất state.json

**Vấn đề:** khi write SKILL.md gọi `story-system "{chapter_goal}"`, nguồn của `{chapter_goal}` không rõ, khiến chất lượng định tuyến khó kiểm soát.

**Quyết định:** genre đọc từ state.json, làm nguồn sự thật duy nhất. Tham số query đổi thành mục tiêu trong dàn ý chương (dùng cho tìm kiếm CSV), tham số genre cố định lấy từ state.json.

**Files:**
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-plan/SKILL.md`

- [ ] **Step 1: Sửa lời gọi story-system ở giai đoạn chuẩn bị của write SKILL.md**

Hiện tại (dòng 141-143):
```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" \
  story-system "{chapter_goal}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

Đổi thành:
```bash
# Đọc thể loại từ state.json (nguồn sự thật duy nhất)
GENRE="$(python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" state get-field --field project.genre)"

# Trích mục tiêu chương từ dàn ý chương làm query tìm kiếm (không có dàn ý chương thì lấy thể loại đỡ)
CHAPTER_GOAL="{mục tiêu chương trích từ dàn ý chương, như 'Hàn Lập vào phường thị dò tin thật giả'}"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" \
  story-system "${CHAPTER_GOAL}" --genre "${GENRE}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

Trước đoạn lệnh này thêm giải thích:
```markdown
**Quy chuẩn tham số genre**:
- `--genre` phải đọc từ `project.genre` của `state.json`, không được điền tay
- Tham số vị trí đầu tiên (query) điền nội dung trường "Mục tiêu" trong dàn ý chương này, dùng để tìm tri thức CSV
- Nếu dàn ý chương không có mục tiêu rõ ràng thì fallback về `"{thể loại} chương {chapter_num}"`
```

- [ ] **Step 2: Sửa lời gọi story-system của plan SKILL.md**

Hiện tại (dòng 59-61):
```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" \
  story-system "{chapter_goal}" --chapter {chapter_num} --persist --emit-runtime-contracts --format both
```

Cũng đổi thành dạng chuẩn có `--genre`.

- [ ] **Step 3: Xác nhận lệnh CLI `state get-field` tồn tại**

```bash
grep -n "get-field" webnovel-writer/scripts/data_modules/webnovel.py
```

Nếu chưa có thì cần bổ sung một lệnh con state đơn giản để đọc JSON path tùy ý. Hoặc thay bằng một dòng script jq/python:

```bash
GENRE="$(python -X utf8 -c "import json; s=json.load(open('${PROJECT_ROOT}/.webnovel/state.json')); print(s.get('project',{}).get('genre',''))")"
```

- [ ] **Step 4: Commit**

```bash
git add webnovel-writer/skills/webnovel-write/SKILL.md webnovel-writer/skills/webnovel-plan/SKILL.md
git commit -m "fix: standardize story-system genre input from state.json as sole source"
```

---

## Task 3: Xong init thì kích hoạt story-system sinh MASTER_SETTING

**Vấn đề:** xong init mà thư mục `.story-system/` chưa có, giai đoạn quy hoạch cấp quyển của plan thiếu tham chiếu về tông truyện/điều cấm.

**Files:**
- Modify: `webnovel-writer/skills/webnovel-init/SKILL.md`

- [ ] **Step 1: Thêm việc kích hoạt story-system vào cuối mục "Thực hiện sinh" của init SKILL.md**

Sau "3) Patch tổng cương", trước "Kiểm chứng và bàn giao", thêm:

```markdown
### 4) Sinh cây hợp đồng trước khi viết (khởi tạo Story System)

Xong init thì sinh ngay MASTER_SETTING, để plan về sau có tham chiếu tông truyện/điều cấm:

```bash
GENRE="$(python -X utf8 -c "import json; s=json.load(open('{project_root}/.webnovel/state.json')); print(s.get('project',{}).get('genre',''))")"

python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "{project_root}" \
  story-system "${GENRE}" --genre "${GENRE}" --persist --format json
```

Giải thích:
- Lúc này không truyền `--chapter`, chỉ sinh `MASTER_SETTING.json` và `anti_patterns.json`
- Không truyền `--emit-runtime-contracts` (chưa có dữ liệu cấp quyển/chương)
- Tới khi plan tách ra chương cụ thể mới sinh hợp đồng volume/chapter/review
```

- [ ] **Step 2: Cập nhật mục kiểm chứng và bàn giao của init**

Thêm vào phần kiểm tra:
```bash
test -f "{project_root}/.story-system/MASTER_SETTING.json"
```

Thêm vào tiêu chuẩn thành công:
- `.story-system/MASTER_SETTING.json` tồn tại và `route.primary_genre` không rỗng

- [ ] **Step 3: Commit**

```bash
git add webnovel-writer/skills/webnovel-init/SKILL.md
git commit -m "feat: init triggers story-system to generate MASTER_SETTING after project creation"
```

---

## Task 4: Nêu rõ chapter_brief chỉ chở siêu dữ liệu phán quyết

**Vấn đề:** `chapter_focus` của `chapter_brief.json` được ráp từ kết quả tìm kiếm CSV, không liên quan dàn ý chương thật, làm context-agent hiểu lầm.

**Quyết định:** chapter_brief chỉ chở siêu dữ liệu phán quyết/định tuyến. Dàn ý chương có trọng số cao nhất (chỉ sau ý kiến người dùng), do context-agent đọc trực tiếp.

**Files:**
- Modify: `webnovel-writer/agents/context-agent.md`
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`

- [ ] **Step 1: Nêu rõ trọng số trong mục "Mạch chính Story System" của context-agent.md**

Sau danh sách nguồn sự thật trước khi viết, thêm giải thích trọng số:

```markdown
**Trọng số dữ liệu (cao→thấp)**:
1. Yêu cầu rõ ràng của người dùng
2. Nguyên văn dàn ý/dàn ý chương (phần của chương này trong `Dàn-ý/Quyển-X-Dàn-ý-chi-tiết.md`)
3. `MASTER_SETTING` trong Story Contracts (thể loại, tông truyện, điều cấm cốt lõi)
4. Trường `reasoning` của `chapter_{NNN}.json` (đề nghị văn phong/nhịp/độc điểm của tầng phán quyết)
5. accepted `CHAPTER_COMMIT` (dữ kiện sau khi viết)
6. Kết quả tìm kiếm CSV (tham khảo sáng tác, không ghi đè dàn ý)

Trường `chapter_focus` của `chapter_{NNN}.json` chỉ là tham khảo phái sinh từ tìm kiếm CSV, không đại diện mục tiêu thật của chương. Mục tiêu chương lấy nguyên văn dàn ý chương làm chuẩn.
```

- [ ] **Step 2: Bổ sung giải thích vào mục "Tệp bắt buộc của cây hợp đồng" trong write SKILL.md**

Sau phần giải thích cây hợp đồng ở dòng 146-148, thêm:

```markdown
**Lưu ý**: `chapter_focus` của `.story-system/chapters/chapter_{NNN}.json` là đề nghị tham khảo phái sinh từ tìm kiếm CSV, không phải mục tiêu thật của chương. Mục tiêu chương lấy nguyên văn dàn ý chương trong `Dàn-ý/Quyển-X-Dàn-ý-chi-tiết.md` làm trọng số cao nhất. Giá trị cốt lõi của `chapter_{NNN}.json` là siêu dữ liệu phán quyết trong trường `reasoning` (thứ tự ưu tiên văn phong, chiến lược nhịp, anti-pattern).
```

- [ ] **Step 3: Commit**

```bash
git add webnovel-writer/agents/context-agent.md webnovel-writer/skills/webnovel-write/SKILL.md
git commit -m "docs: clarify chapter_brief carries reasoning metadata, outline is authority"
```

---

## Task 5: plan khi xuyên quyển phải đọc nội dung đã viết

**Vấn đề:** khi plan quyển 2 không đọc lịch sử commit, summaries, trạng thái thực thể, dàn ý chương có thể mâu thuẫn nội dung đã viết.

**Quyết định:** bước 1 của plan nạp dàn ý + ý kiến người dùng + trạng thái cốt truyện đã có + tìm kiếm CSV.

**Files:**
- Modify: `webnovel-writer/skills/webnovel-plan/SKILL.md`

- [ ] **Step 1: Mở rộng việc nạp dữ liệu ở Step 1 của plan**

Step 1 hiện tại (dòng 97-113) chỉ đọc state.json và tổng cương. Đổi thành:

```markdown
### Step 1: Nạp dữ liệu dự án và xác nhận điều kiện đi trước

**Bắt buộc nạp**:

```bash
# Trạng thái dự án và thể loại
cat "$PROJECT_ROOT/.webnovel/state.json"

# Tổng cương (bản thiết kế toàn cục)
cat "$PROJECT_ROOT/Dàn-ý/Tổng-cương.md"
```

**Trạng thái cốt truyện của các quyển đã có** (bắt buộc nạp khi quy hoạch xuyên quyển):

Nếu đã có quyển hoàn thành (có tệp dưới `.webnovel/summaries/`), nạp dữ liệu sau để nhận biết nội dung đã viết:

```bash
# Tóm tắt 5 chương gần nhất (nắm hướng đi cốt truyện)
for ch in $(seq $((START_CH - 5)) $((START_CH - 1))); do
  cat "$PROJECT_ROOT/.webnovel/summaries/ch$(printf '%04d' $ch).md" 2>/dev/null
done

# Trạng thái hiện tại của nhân vật cốt lõi (biết nhân vật chính đã tới đâu)
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  knowledge query-entity-state --entity "{protagonist_id}" --at-chapter {chương cuối quyển trước}

# Trạng thái hiện tại của các quan hệ cốt lõi
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  knowledge query-relationships --entity "{protagonist_id}" --at-chapter {chương cuối quyển trước}

# Phục bút đang mở (phục bút xuyên quyển chưa thu hồi)
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  memory-contract get-open-loops
```

**Tham khảo sáng tác từ CSV** (tìm khi cần lúc quy hoạch cấp quyển):

```bash
# Tham khảo nhịp và môtíp liên quan thể loại của quyển này
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill plan --table Điểm-sảng-và-nhịp-truyện --query "{xung đột cốt lõi cấp quyển}" --genre "${GENRE}"
python -X utf8 "${SCRIPTS_DIR}/reference_search.py" --skill plan --table Môtíp-tình-tiết --query "{xung đột cốt lõi cấp quyển}" --genre "${GENRE}"
```
```

Đọc khi cần (giữ nguyên):
- `Thiết-lập/Thế-giới-quan.md`
- `Thiết-lập/Hệ-thống-sức-mạnh.md`
- `Thiết-lập/Hồ-sơ-nhân-vật-chính.md`
- `Thiết-lập/Thiết-kế-phản-diện.md`
- `.webnovel/idea_bank.json`

- [ ] **Step 2: Đưa tham chiếu trạng thái đã viết vào Step 6 của plan (khung dàn ý quyển)**

Sau danh sách "Dàn ý quyển phải nêu rõ" của Step 6, thêm:

```markdown
Kiểm tra nhất quán xuyên quyển:
- Phục bút chưa thu hồi của quyển trước phải xuất hiện trong quy hoạch phục bút của quyển mới (đẩy tiếp hoặc đánh dấu thu hồi)
- Thay đổi quan hệ nhân vật phải nối tiếp (không được coi như quyển trước chưa từng xảy ra)
- Năng lực/cảnh giới của nhân vật chính phải tiếp nối (không được lùi cũng không được nhảy cấp, trừ khi cốt truyện có giải thích)
```

- [ ] **Step 3: Commit**

```bash
git add webnovel-writer/skills/webnovel-plan/SKILL.md
git commit -m "feat: plan reads write history for cross-volume awareness"
```

---

## Task 6: Chạy test + kiểm chứng cuối

**Files:** (read-only verification)

- [ ] **Step 1: Chạy toàn bộ test prompt integrity**

```bash
cd "D:\wk\novel skill\webnovel-writer\webnovel-writer" && python -m pytest scripts/data_modules/tests/test_prompt_integrity.py -v --tb=short
```

- [ ] **Step 2: Chạy test khớp cấu hình CSV**

```bash
cd "D:\wk\novel skill\webnovel-writer\webnovel-writer" && python -m pytest scripts/data_modules/tests/test_csv_config.py -v --tb=short
```

- [ ] **Step 3: Kiểm chứng độ phủ biệt danh của bảng phán quyết**

```bash
python3 -c "
import csv
from pathlib import Path
path = Path('webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv')
with open(path, 'r', encoding='utf-8-sig') as f:
    for row in csv.DictReader(f):
        genre = row['Thể loại']
        keywords = row['Từ khóa']
        print(f'{genre}: {keywords}')
"
```

Xác nhận các tên thể loại init như "Tu tiên", "Tây huyễn", "Dòng hệ thống", "Đô thị não động", "Lịch sử não động" đều xuất hiện trong từ khóa của dòng tương ứng.

- [ ] **Step 4: Đi thử bằng tay đường then chốt init→write**

Kiểm tra mô phỏng:
1. init đặt genre="Tu tiên" → state.json.project.genre="Tu tiên"
2. init kích hoạt story-system "Tu tiên" --genre "Tu tiên" → sinh MASTER_SETTING.json
3. write đọc genre của state.json → truyền --genre "Tu tiên" cho story-system
4. `_route()` của story-system khớp "Tu tiên" → bảng định tuyến fallback (không khớp chính xác, nhưng có explicit_genre_fallback)
5. `_load_reasoning("Tu tiên")` của story-system → bảng phán quyết khớp dòng "Tiên hiệp phương Đông" (qua biệt danh "Tu tiên")
6. Tầng phán quyết có hiệu lực → chapter_brief.reasoning có giá trị

Xác nhận đường này không đứt.

- [ ] **Step 5: Commit final**

```bash
git add -A && git commit -m "chore: final verification for chain integrity fixes"
```
