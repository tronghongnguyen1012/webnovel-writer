# Plugin Runtime Hardening Spec

> Ngày: 2026-06-04
> Trạng thái: bản nháp v1
> Phạm vi: dựa trên khảo sát các plugin Claude Code xuất sắc, thu gọn một cách hệ thống hình thái plugin, độ tin cậy lúc chạy, điều phối workflow, tự kiểm tra doctor, nhận biết trạng thái qua hook, eval và quản trị phát hành của `webnovel-writer`
> Mẫu khảo sát: `anthropics/claude-plugins-official`, `anthropics/skills`, `obra/superpowers`, `SonarSource/sonarqube-agent-plugins`, `appwrite/claude-plugin`, `aws-samples/sample-claude-code-plugins-for-startups`, marketplace nhiều plugin của cộng đồng

---

## 1. Bối cảnh

`webnovel-writer` hiện không còn là một Skill đơn lẻ thông thường, mà là một plugin runtime viết truyện dài hoàn chỉnh:

- 7 lệnh Skill phụ trách init / plan / write / review / query / learn / dashboard.
- 4 Agent phụ trách ngữ cảnh trước khi viết, thẩm định, trích xuất dữ kiện, phân tích tham khảo.
- Python CLI và `data_modules` gánh Story System, commit, projection, RAG, memory, tầng dữ liệu Dashboard.
- `.story-system/` là mạch chính của hợp đồng và commit, `.webnovel/*` là projection / read-model.

Kinh nghiệm chung của các plugin Claude Code xuất sắc:

1. `SKILL.md` làm định tuyến và quy trình, không chở toàn bộ tri thức.
2. Hành động tất định hạ xuống script / runtime / MCP, thay vì dựa vào ràng buộc trong prompt.
3. Ranh giới `commands / skills / agents / hooks / MCP` rõ ràng.
4. hooks chỉ nhắc trạng thái nhẹ, tự kiểm tra hoặc nối dây, không làm nghiệp vụ nặng.
5. workflow phức tạp có đầu vào, đầu ra, điều kiện dừng và tiêu chuẩn nghiệm thu kiểm chứng được.
6. Có cửa vào tự kiểm tra môi trường kiểu `doctor / integrate / setup`.
7. Có eval hành vi thật, chứng minh agent làm theo giao thức.
8. manifest, marketplace, README, phiên bản, LICENSE có kiểm tra, tránh trôi dạt.

Mục tiêu của spec này là chuyển các kinh nghiệm đó thành lộ trình cải tạo kiến trúc giai đoạn tiếp theo của `webnovel-writer`.

---

## 2. Mục tiêu trong một câu

Nâng `webnovel-writer` từ "gói Skill mạnh + bộ công cụ Python" thành:

> Một plugin runtime viết truyện dài tự kiểm tra được, kiểm chứng được, khôi phục được, phát lại được và quản trị phát hành được.

---

## 3. Nguyên tắc thiết kế

### 3.1 Runtime First

Các khâu then chốt như viết chương, commit, projection, kiểm tra phải do runtime bảo đảm, không còn chủ yếu dựa vào các bước bằng ngôn ngữ tự nhiên trong tài liệu Skill.

### 3.2 Skill as Router

`SKILL.md` giữ:

- Khi nào kích hoạt
- Cây quyết định
- Quy trình tầng cao
- Định tuyến tài liệu bắt buộc đọc/đọc khi cần
- Ranh giới xử lý khi lỗi

`SKILL.md` không nên gánh:

- Chi tiết ghép lệnh dài
- Logic kiểm tra schema
- Logic sửa projection
- Tri thức thể loại dài dòng
- Quy tắc kiểm chứng được bằng chương trình

### 3.3 Commit Is Fact

`CHAPTER_COMMIT` là dữ kiện sau khi viết, không nên trộn với nhật ký chạy projection. Bản ghi dữ kiện và trạng thái chạy projection phải tách dần.

### 3.4 Hooks Are Advisory Guards

hooks có thể làm "lính canh nhẹ tự kích hoạt", nhưng không được trở thành quy trình nghiệp vụ ẩn.

Cho phép:

- Tóm tắt trạng thái dự án ở SessionStart
- Nhắc phụ thuộc / cấu hình
- Gợi ý cửa vào doctor
- Nhắc sức khỏe dashboard / RAG / Story System
- Kiểm tra trước cố định theo phạm vi skill, và im lặng khi đạt
- PreToolUse chặn cứng việc ghi nguy hiểm / lệnh commit nguy hiểm

Cấm:

- Tự ghi state / commit / memory
- Tự cài phụ thuộc bên ngoài
- Tự sửa chính văn hoặc thiết lập
- Chèn phương pháp luận sáng tác dài dòng
- Làm máy trạng thái chính của chương và ghi step state
- Bước nào cũng dùng hook tự đánh dấu
- Đẩy quy trình viết tiến lên khi người dùng không thấy

### 3.5 Behavior Must Be Tested

Các test đơn vị Python hiện có tiếp tục được giữ, nhưng không đủ để chứng minh hành vi plugin. Phải thêm eval mức quy trình của skill / agent.

### 3.6 UTF-8 First

Dự án này đọc nhiều đường dẫn và tên tệp có ký tự ngoài ASCII, nên cửa vào mới phải tường minh UTF-8:

- Cửa vào Python CLI gọi `enable_windows_utf8_stdio()` hoặc logic tương đương.
- Mọi thao tác đọc / ghi văn bản đều khai báo `encoding="utf-8"`.
- Lệnh hook / tiến trình con ưu tiên dùng `python -X utf8`, hoặc đặt rõ `PYTHONUTF8=1`.
- Script doctor / project-status / write-gate / hook không được phụ thuộc bảng mã mặc định của hệ thống.

### 3.7 Follow Official `plugin-dev`

Mọi bổ sung hoặc sửa đổi plugin này về sau phải theo chỉ dẫn của plugin `plugin-dev` chính thức trước:

```text
C:\Users\lcy\.claude\plugins\marketplaces\claude-plugins-official\plugins\plugin-dev
```

Ràng buộc áp dụng:

- Cấu trúc plugin theo `plugin-structure`: `.claude-plugin/plugin.json` phải nằm trong `.claude-plugin/` của gốc plugin; `commands/`, `agents/`, `skills/`, `hooks/` nằm ở tầng gốc plugin.
- Mọi đường dẫn trong plugin dùng `${CLAUDE_PLUGIN_ROOT}`, không viết cứng đường dẫn tuyệt đối của máy trong manifest / hook / command.
- Skill mới theo `skill-development`: `SKILL.md` phải có `name`, `description` kiểu kích hoạt cụ thể, `version` tùy chọn; nội dung giữ gọn, quy tắc chi tiết để trong `references/`, script tất định để trong `scripts/`.
- Command mới theo `command-development`: dùng markdown + YAML frontmatter, có `description` rõ ràng, khi cần thì khai báo `argument-hint` và `allowed-tools`.
- Agent mới theo `agent-development`: frontmatter đủ các trường `name`, `description`, `model` / `tools`; tình huống kích hoạt phức tạp thì mô tả bằng ví dụ; sửa xong kiểm tra bằng quy tắc validate-agent.
- Hook mới theo `hook-development`: `hooks/hooks.json` cấp plugin dùng định dạng wrapper, tức lớp ngoài gồm `description` và `hooks`; hook lệnh dùng `${CLAUDE_PLUGIN_ROOT}`; kiểm tra tất định nhẹ dùng command hook, cần phán đoán ngữ cảnh mới dùng prompt hook.
- Sau khi sửa thành phần plugin, phải kiểm tra cấu trúc theo cách của `plugin-validator`: manifest, commands, agents, skills, hooks, MCP, README, LICENSE, thông tin nhạy cảm và tính di động của đường dẫn.

Điều này ưu tiên cao hơn mọi gợi ý vị trí tự đặt trong spec; nếu xung đột thì lấy ràng buộc `plugin-dev` chính thức làm chuẩn.

---

## 4. Không phải mục tiêu

Đợt này không làm:

- Không viết lại ngữ nghĩa mạch chính Story System.
- Không đưa vào dịch vụ MCP mới quy mô lớn.
- Không tách 37 mẫu thể loại thành 37 Skill riêng.
- Không sao chép cơ chế git commit dày đặc của Superpowers.
- Không để hook gánh nghiệp vụ viết.
- Không tái cấu trúc kiến trúc thông tin frontend Dashboard trong đợt này.
- Không đổi định dạng dữ liệu của dự án người dùng đã có, trừ khi cung cấp cách đọc tương thích.

---

## 5. Kiến trúc mục tiêu

### 5.1 Ranh giới thành phần

```text
commands/ hoặc cửa vào Slash Skill
        ↓
Skill router (quy trình, định tuyến tài liệu, ranh giới khi lỗi)
        ↓
Claude Code Todo (ràng buộc quá trình, do host quản lý)
        ↓
Runtime Gates (kiểm tra theo lô trước khi viết / trước commit / sau commit)
        ↓
Agents（context / draft / review / data extract）
        ↓
Artifact Validator
        ↓
CHAPTER_COMMIT (mạch chính dữ kiện)
        ↓
Projection Engine（state/index/summary/memory/vector）
        ↓
Dashboard / Query / Doctor (chỉ đọc)
```

### 5.2 Quản lý quá trình viết chương

Không thêm resume / step mark / workflow state riêng. Bản thân Claude Code đã có Todo và khả năng khôi phục phiên, ràng buộc các bước viết chương giao cho Todo của host.

Hình thái Todo khuyến nghị:

```text
[ ] Kiểm tra trước khi viết và làm mới hợp đồng
[ ] context-agent tạo phiếu nhiệm vụ viết
[ ] Phác thảo chính văn
[ ] reviewer thẩm định
[ ] Phân xử / sửa điểm blocking issue
[ ] Trau chuốt và trình bày
[ ] data-agent trích xuất artifacts dữ kiện
[ ] chapter-commit nộp dữ kiện
[ ] Kiểm chứng projection và sao lưu
```

runtime không giữ trạng thái từng bước, chỉ cung cấp cửa kiểm tra theo lô ở ba ranh giới tự nhiên:

- `prewrite`: trước khi viết, kiểm tra gốc dự án, placeholder, Story Runtime, hợp đồng chương.
- `precommit`: trước khi commit, kiểm tra chính văn, các artifacts review, fulfillment, disambiguation, extraction.
- `postcommit`: sau khi commit, kiểm tra commit, projection, summary, memory, backup.

Như vậy mỗi chương nhiều nhất thêm 2-3 lần gọi script tất định, không đánh dấu từng bước.

### 5.3 Mô hình nhận biết trạng thái

Trạng thái dự án chia hai tầng:

| Tầng | Bên phụ trách | Độ bền | Công dụng |
|---|---|---|---|
| Tiến độ trong phiên | Claude Code Task / Todo | Mức phiên | Ràng buộc các bước viết lượt này, hiện đang làm gì |
| Trạng thái thật của dự án | Story System / commit / projection / artifacts | Mức dự án | Phiên mới, resume, doctor phán đoán bước tiếp theo |

Không thêm workflow state riêng. Trạng thái thật của dự án do runtime suy ra tại chỗ:

- `.story-system/commits/*.commit.json` cho biết chương accepted/rejected mới nhất.
- `.story-system/MASTER_SETTING.json` và hợp đồng chương cho biết mục tiêu chương kế tiếp.
- Các artifacts `.webnovel/tmp/*` cho biết đã review / fulfillment / extraction chưa.
- `.webnovel/projection_log.jsonl` hoặc trường tương thích cho biết projection có lỗi không.
- Tệp draft và chapter artifact cho biết có chính văn chưa commit không.

Thêm cửa vào trạng thái dự án cho máy đọc, tránh chiếm `webnovel.py status` hiện có. `status` hiện đã chuyển tiếp tới `status_reporter.py`, nghĩa là báo cáo sức khỏe sáng tác tổng quan; spec này cần tóm tắt trạng thái ngắn, nên dùng lệnh mới:

```bash
webnovel.py project-status --format json
webnovel.py project-status --format summary
```

Trạng thái ví dụ:

```json
{
  "schema_version": "webnovel-project-status/v1",
  "project": "Linh Thạch Trang",
  "latest_accepted_chapter": 12,
  "target_chapter": 13,
  "phase": "chapter_contract_ready",
  "blocking": [],
  "warnings": ["rag_vector_missing"],
  "next_action": "run /webnovel-write chapter 13"
}
```

`phase` là trạng thái suy ra được, không phải máy trạng thái do hook ghi. Bảng từ phase phải có đúng một nguồn chuẩn, đề nghị thêm `project_phase.py`, dùng chung cho doctor, project-status, write-gate. Tập tối thiểu khuyến nghị:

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

### 5.4 Ranh giới giữa hook và trạng thái

hook chỉ đọc trạng thái, chèn ngữ cảnh ngắn hoặc chặn hành động nguy hiểm:

- `SessionStart`: gọi `project-status --format summary`, sau khi mở hội thoại mới, resume, clear, compact thì cho Claude biết dự án đang viết tới đâu.
- `PreToolUse`: trong lúc skill `webnovel-write` hoạt động, chặn việc ghi commit / projection đi vòng qua gate.
- `PostToolUse`: dùng để bổ sung nguyên nhân gate thất bại cho Claude, nhưng không ngăn được tác dụng phụ đã xảy ra.

Chuyển trạng thái chỉ được đến từ lệnh runtime tường minh:

- `write-gate --stage prewrite/precommit/postcommit`
- `chapter-commit`
- `projections retry/replay`
- Người dùng phân xử blocking issue một cách tường minh

Điều này bảo đảm quy trình tiến lên trong lệnh skill / runtime tường minh, chứ không do hook âm thầm đẩy.

---

## 6. Phase 1: Cửa vào kiểm tra sức khỏe dự án `webnovel-doctor`

### 6.1 Mục tiêu

Thêm lệnh kiểm tra sức khỏe chỉ đọc, làm cửa vào chẩn đoán tầng trên của `preflight` hiện có. `preflight` đã lo môi trường CLI, project_root và tóm tắt `story_runtime`; `doctor` phải dùng lại hoặc hấp thụ các kiểm tra đó, không dựng thêm một bộ kiểm tra môi trường song song.

Trọng tâm giải quyết ba loại vấn đề:

1. **Tầng tệp**: thư mục có đúng quy chuẩn không, có thiếu tệp then chốt không, nội dung JSON / SQLite / Markdown có đúng kỳ vọng không.
2. **Tầng cấu hình hệ thống**: RAG API / key, phụ thuộc Python, bản build Dashboard và các điều kiện chạy khác có đủ không.
3. **Giải thích lỗi và gợi ý sửa**: khi thiếu hoặc bất thường thì nêu phạm vi ảnh hưởng, kèm lệnh sửa chạy được hoặc cách xử lý tay.

`doctor` không phán đoán một chương nên viết cụ thể thế nào, cũng không thay `write-gate`. Nó trả lời:

> Dự án truyện này và môi trường chạy plugin hiện tại có đầy đủ, đọc được, chạy được không; nếu không thì hỏng ở đâu, sửa thế nào.

### 6.2 Cửa vào

CLI：

```bash
python -X utf8 webnovel-writer/scripts/webnovel.py --project-root "<PROJECT_ROOT>" doctor --format json
```

Skill：

```text
/webnovel-doctor
```

Quan hệ với các cửa vào hiện có:

- `preflight`: giữ làm kiểm tra môi trường nhanh và cửa vào tương thích.
- `doctor`: bao gồm khả năng kiểm tra nhanh của `preflight`, và thêm danh sách tệp theo giai đoạn, SQLite, RAG, phụ thuộc Python, Dashboard, gợi ý sửa.
- `project-status`: chỉ xuất trạng thái ngắn và bước tiếp theo, không kiểm tra sâu.
- `status`: giữ nghĩa báo cáo sức khỏe sáng tác tổng quan của `status_reporter.py` hiện có.

Hook tùy chọn về sau:

```text
SessionStart -> in tóm tắt project-status; khi bất thường thì gợi ý chạy /webnovel-doctor
```

### 6.3 Chế độ

Chế độ mặc định chỉ được kiểm tra đọc trên máy:

```bash
webnovel.py doctor --format json
webnovel.py doctor --format text
```

Chế độ sâu tùy chọn mới được làm kiểm tra chậm hoặc kiểm tra kết nối ra ngoài:

```bash
webnovel.py doctor --deep --format json
```

Chế độ chương tùy chọn dùng để kiểm tra artifacts của chương chỉ định:

```bash
webnovel.py doctor --chapter 13 --format json
```

`doctor` mặc định bị cấm:

- Ghi bất kỳ tệp nào.
- Tự sửa lỗi.
- Tự cài phụ thuộc Python / Node.
- Tự khởi động Dashboard.
- Mặc định kết nối mạng để thử RAG API.

### 6.4 Danh sách tệp kỳ vọng theo giai đoạn

`doctor` phải xác định giai đoạn hiện tại của dự án trước, rồi mới quyết "giai đoạn này nên có những tệp nào". Không được dùng danh sách trạng thái cuối để kiểm tra mọi dự án.

#### 6.4.1 Suy ra giai đoạn

Giai đoạn do `project_phase.py` dùng chung suy ra tại chỗ, không ghi tệp trạng thái nào. doctor, project-status, write-gate phải dùng cùng một resolver, tránh có nhiều bảng từ phase:

| phase | Căn cứ | Ý nghĩa |
|---|---|---|
| `no_project` | project root không hợp lệ, hoặc không có `.webnovel/state.json` | Chưa khởi tạo hoặc chưa gắn dự án truyện |
| `unknown` | Trạng thái tệp không đủ để phán đoán chắc chắn | Chỉ làm kiểm tra rủi ro thấp |
| `init_scaffolded` | Có `.webnovel/state.json`, thư mục cơ bản, bộ thiết lập/tổng cương, nhưng chưa có `.story-system/MASTER_SETTING.json` | `webnovel.py init` vừa xong, Story System chưa tạo |
| `init_ready` | Có `.webnovel/state.json`, bộ thiết lập cơ bản, `Dàn-ý/Tổng-cương.md`, `.story-system/MASTER_SETTING.json` | init hoàn thành, có thể sang plan |
| `plan_in_progress` | Có MASTER_SETTING, nhưng hợp đồng quyển/chương chưa đủ | Đang quy hoạch, chưa viết chương ngay được |
| `chapter_contract_ready` | Chương chỉ định có hợp đồng volume / chapter / review | Có thể sang ngữ cảnh trước khi viết và phác thảo |
| `draft_in_progress` | Chương chỉ định có bản thảo chính văn hoặc artifacts `.webnovel/tmp` | Đang viết hoặc đang thẩm định |
| `ready_to_commit` | Đủ artifacts review / fulfillment / disambiguation / extraction | Có thể sang precommit gate |
| `chapter_committed` | Chương chỉ định có commit | Chương đã nộp, kiểm tra projection |
| `projection_failed` | latest commit có `projection_status.failed:*` | read-model không đáng tin, cần sửa |

Nếu không xác định được giai đoạn, trả về `phase=unknown`, và chỉ kiểm tra tệp có đọc được không ở mức rủi ro thấp.

#### 6.4.2 Danh sách kỳ vọng của giai đoạn

Đầu ra `doctor` phải có danh sách kỳ vọng của giai đoạn hiện tại:

```json
{
  "phase": "init_ready",
  "expected_profile": "after_init",
  "expected_files": {
    "required": [
      ".webnovel/state.json",
      ".webnovel/summaries/",
      "Thiết-lập/Thế-giới-quan.md",
      "Thiết-lập/Hệ-thống-sức-mạnh.md",
      "Thiết-lập/Hồ-sơ-nhân-vật-chính.md",
      "Thiết-lập/Thiết-kế-phản-diện.md",
      "Dàn-ý/Tổng-cương.md",
      ".env.example",
      ".story-system/MASTER_SETTING.json"
    ],
    "conditional": [
      "Thiết-lập/Nhóm-nhân-vật-chính.md",
      "Thiết-lập/Hồ-sơ-nữ-chính.md"
    ],
    "not_expected_yet": [
      ".story-system/volumes/volume_001.json",
      ".story-system/chapters/chapter_001.json",
      ".story-system/reviews/chapter_001.review.json",
      ".story-system/commits/chapter_001.commit.json",
      ".webnovel/summaries/chapter_001.md",
      ".webnovel/memory_scratchpad.json"
    ]
  }
}
```

Tệp `conditional` phải phán đoán theo `state.json`. Ví dụ:

- `protagonist_structure` là nhiều nhân vật chính / nhóm nhân vật chính thì mới đòi `Thiết-lập/Nhóm-nhân-vật-chính.md`.
- `heroine_config` khác "không nữ chính" thì mới đòi `Thiết-lập/Hồ-sơ-nữ-chính.md`.
- Dự án không có bàn tay vàng thì không đòi tệp `Thiết-kế-bàn-tay-vàng.md` riêng.

#### 6.4.3 Phán định khi init vừa kết thúc

Khi `webnovel.py init` vừa kết thúc, kỳ vọng hợp lý là khung dự án đầy đủ, chưa đòi sản phẩm sau khi viết.

Bắt buộc có:

```text
.webnovel/
.webnovel/backups/
.webnovel/archive/
.webnovel/summaries/
.webnovel/state.json
Thiết-lập/
Thiết-lập/Thế-giới-quan.md
Thiết-lập/Hệ-thống-sức-mạnh.md
Thiết-lập/Hồ-sơ-nhân-vật-chính.md
Thiết-lập/Thiết-kế-phản-diện.md
Dàn-ý/
Dàn-ý/Tổng-cương.md
Chính-văn/
Báo-cáo-thẩm-định/
.env.example
```

Nếu `/webnovel-init` đã khởi tạo xong Story System thì còn bắt buộc có:

```text
.story-system/
.story-system/MASTER_SETTING.json
.story-system/anti_patterns.json
```

Giai đoạn init không được đòi:

```text
.story-system/volumes/volume_001.json
.story-system/chapters/chapter_001.json
.story-system/reviews/chapter_001.review.json
.story-system/commits/chapter_001.commit.json
.webnovel/summaries/chapter_001.md
.webnovel/memory_scratchpad.json
.webnovel/vectors.db
```

Thiếu những thứ này chỉ được trả về `skip` hoặc `info`, không được là warning / blocker.

#### 6.4.4 Danh sách ở giai đoạn plan / write / commit

Quy hoạch xong mới bắt đầu đòi:

```text
.story-system/volumes/volume_001.json
.story-system/chapters/chapter_001.json
.story-system/reviews/chapter_001.review.json
```

Đang viết chương mới bắt đầu kiểm tra:

```text
.webnovel/tmp/review_results.json
.webnovel/tmp/fulfillment_result.json
.webnovel/tmp/disambiguation_result.json
.webnovel/tmp/extraction_result.json
```

Sau commit mới bắt đầu đòi:

```text
.story-system/commits/chapter_001.commit.json
.webnovel/summaries/chapter_001.md
.webnovel/index.db
```

Kho vector RAG luôn là mục tăng cường:

```text
.webnovel/vectors.db
```

Thiếu hoặc rỗng thì mặc định chỉ trả về warning, và nói rõ sẽ hạ cấp BM25; chỉ khi người dùng yêu cầu tìm kiếm ngữ nghĩa rõ ràng hoặc `--deep --require-rag` mới được nâng thành blocker.

#### 6.4.5 Khống chế báo nhầm

Mức nghiêm trọng của `doctor` phải dựa trên "giai đoạn hiện tại + mục tiêu người dùng":

| Tình huống | Giai đoạn | Kết quả |
|---|---|---|
| Thiếu commit | `init_ready` | `skip` / `info` |
| Thiếu commit | `ready_to_commit` | `blocker` |
| Thiếu summary | `init_ready` | `skip` / `info` |
| Thiếu summary | `chapter_committed` và projection summary=done | `blocker` |
| Thiếu vectors.db | Bất kỳ, chế độ mặc định | `warning` |
| Thiếu MASTER_SETTING | `init_scaffolded` | `warning`, gợi ý chạy story-system persist |
| Thiếu MASTER_SETTING | Từ `plan_in_progress` trở đi | `blocker` |

### 6.5 Kiểm tra tệp / cấu trúc dữ liệu

`doctor` phải biến cấu trúc tệp và cơ sở dữ liệu "khó thấy bằng mắt thường" thành báo cáo đọc được.

#### 6.5.1 Cấu trúc thư mục

Kiểm tra:

- project root có hợp lệ không, và không phải chính thư mục plugin.
- `.webnovel/` có tồn tại không.
- `.story-system/` có tồn tại không.
- Các thư mục dự án truyện như `Chính-văn/`, `Dàn-ý/`, `Thiết-lập/` có tồn tại không.
- Tệp dự án của người dùng có bị ghi nhầm vào thư mục plugin không.

Phán định:

- project root không hợp lệ: `blocker`.
- Thiếu `.webnovel/` hoặc `.story-system/`: `blocker` hoặc `warning`, tùy có phải dự án vừa init không.
- Thiếu thư mục chính văn/dàn ý/bộ thiết lập: `warning`, và gợi ý khởi tạo hoặc tạo bù.

#### 6.5.2 Tệp mạch chính Story System

Kiểm tra:

- `.story-system/MASTER_SETTING.json` có tồn tại, JSON đọc được, `meta.contract_type` đúng không.
- `volumes/volume_*.json` có tồn tại, JSON đọc được không.
- `chapters/chapter_*.json` có tồn tại, JSON đọc được không.
- `reviews/chapter_*.review.json` có tồn tại, JSON đọc được không.
- `commits/chapter_*.commit.json` có tồn tại, JSON đọc được không.
- `meta.status` của latest commit có phải `accepted` / `rejected` không.
- `provenance.write_fact_role` của latest commit có phải `chapter_commit` không.

Phán định:

- JSON mạch chính không đọc được: `blocker`.
- Đã vào quy trình viết mà thiếu MASTER_SETTING: `blocker`.
- schema của latest commit sai rõ ràng: `blocker`.
- Dự án mới chưa có commit: `info` hoặc `warning`, không được báo nhầm thành lỗi.

#### 6.5.3 Tệp Projection / Read-model

Kiểm tra:

- `.webnovel/state.json` có tồn tại, JSON đọc được, trường cơ bản phân giải được không.
- `.webnovel/summaries/` có tồn tại, chương accepted mới nhất có summary không.
- `.webnovel/memory_scratchpad.json` có tồn tại, JSON đọc được, cấu trúc cơ bản phân giải được không.
- `projection_status` của latest commit có `pending` / `failed:*` không.

Phán định:

- `state.json` không đọc được: `blocker`.
- projection writer failed: `blocker`, vì truy vấn và dashboard về sau có thể không đáng tin.
- Thiếu summary / memory: thường là `warning`, trừ khi projection tương ứng ghi done mà tệp thật không có.

#### 6.5.4 Cơ sở dữ liệu SQLite

Kiểm tra `.webnovel/index.db`:

- Tệp có tồn tại không.
- SQLite có mở được không.
- Bảng then chốt có tồn tại không.
- Số dòng của bảng then chốt có bất thường không.
- Truy vấn cơ bản có chạy được không.

Các bảng then chốt đợt đầu nên có:

```text
entities
relationships
story_events
review_metrics
writing_checklist_scores
override_ledger
```

Kiểm tra `.webnovel/vectors.db`:

- Tệp có tồn tại không.
- SQLite có mở được không.
- Bảng `vectors` có tồn tại không.
- Số dòng vector.
- `bm25_index` / `doc_stats` có tồn tại không.

Báo cáo cơ sở dữ liệu phải hiện rõ bảng và số dòng, ví dụ:

```json
{
  "id": "db.index.tables",
  "status": "ok",
  "severity": "info",
  "path": ".webnovel/index.db",
  "tables": {
    "entities": 128,
    "relationships": 42,
    "story_events": 36,
    "review_metrics": 12
  }
}
```

Phán định:

- `index.db` không có hoặc không mở được: `blocker`.
- Thiếu `story_events`: `warning` hoặc `blocker`, tùy hiện đã có accepted commit chưa.
- Thiếu `vectors.db`: `warning`, RAG hạ cấp được về BM25.
- `vectors` có 0 dòng: `warning`.

#### 6.5.5 Tệp Reference / CSV

Kiểm tra:

- `references/csv/*.csv` có tồn tại không.
- Tiêu đề cột của CSV cần thiết có đúng kỳ vọng không.
- Các bảng cốt lõi như biệt danh thể loại, suy luận thể loại và tông truyện, phản mô thức có đọc được không.
- Có placeholder rõ ràng còn sót không.

Phán định:

- CSV cốt lõi không đọc được hoặc thiếu tiêu đề cột: `warning`.
- Thiếu tới mức story-system không tạo được MASTER_SETTING: `blocker`.

### 6.6 Kiểm tra hệ thống / cấu hình

#### 6.6.1 Phụ thuộc Python

Kiểm tra:

- Phiên bản Python hiện tại.
- `scripts/requirements.txt` có tồn tại không.
- Gói cốt lõi có import được không.

Các gói cốt lõi đợt đầu:

```text
pydantic
numpy
requests
fastapi
uvicorn
watchdog
```

Phán định:

- Thiếu gói bắt buộc để chạy CLI: `blocker`.
- Thiếu gói riêng của Dashboard: `warning`, trừ khi người dùng đang chạy dashboard skill.

#### 6.6.2 Cấu hình RAG

Chế độ mặc định kiểm tra:

- `.env` / biến môi trường có đọc được cấu hình embedding không.
- embed base_url / model đã cấu hình chưa.
- embed api_key có tồn tại không.
- rerank base_url / model / api_key có tồn tại không.
- `vectors.db` có tồn tại và có dữ liệu không.
- Chế độ RAG suy ra hiện tại: `full` / `embed_only` / `bm25_only`.

Chỉ chế độ `--deep` mới kiểm tra:

- embed API có gọi thật được không.
- rerank API có gọi thật được không.
- Số chiều API trả về có tương thích vectors đã có không.

Phán định:

- Thiếu RAG key: `warning`, phải nói rõ sẽ hạ cấp về BM25.
- Kết nối API thất bại: `warning` hoặc `blocker`, tùy người dùng có bắt buộc tìm kiếm ngữ nghĩa không.
- base_url / model trống rõ ràng: `warning`.

#### 6.6.3 Dashboard / Node

Kiểm tra:

- `dashboard/frontend/dist/index.html` có tồn tại không.
- Module backend của dashboard có import được không.
- `dashboard/requirements.txt` có tồn tại không.
- `dashboard/frontend/package.json` có tồn tại không.

Mặc định không kiểm tra:

- Không tự `npm install`.
- Không tự khởi động dịch vụ.
- Không mặc định kiểm tra cổng localhost.

Phán định:

- Thiếu dist: `warning`, gợi ý build lại.
- Thiếu phụ thuộc FastAPI: `warning`.

### 6.7 Định dạng đầu ra

Mỗi mục kiểm tra phải có:

- `id`: mã lỗi ổn định, tiện kiểm thử và hiển thị trên UI.
- `status`：`ok` / `fail` / `warn` / `skip`。
- `severity`：`blocker` / `warning` / `info`。
- `path`: đường dẫn tệp liên quan, không có thì để trống.
- `expected`: trạng thái kỳ vọng.
- `actual`: trạng thái thật.
- `impact`: ảnh hưởng gì tới người dùng.
- `repair`: lệnh sửa hoặc gợi ý sửa tay.

```json
{
  "ok": false,
  "project_root": "...",
  "mode": "default",
  "phase": "chapter_committed",
  "expected_profile": "after_commit",
  "blocking_count": 1,
  "warning_count": 2,
  "expected_files": {
    "required": [".webnovel/state.json", ".story-system/commits/chapter_001.commit.json"],
    "not_expected_yet": []
  },
  "checks": [
    {
      "id": "db.index.missing_table",
      "status": "fail",
      "severity": "blocker",
      "path": ".webnovel/index.db",
      "expected": "table story_events exists",
      "actual": "table missing",
      "impact": "Không xác nhận được chuỗi sự kiện của accepted commit đã projection xong chưa",
      "repair": {
        "command": "webnovel.py projections replay --from 1 --to latest --writers index",
        "manual": "Nếu replay chưa được hiện thực, hãy chạy lại chapter-commit của chương gần nhất hoặc khôi phục index.db từ bản sao lưu"
      }
    }
  ],
  "recommended_actions": [
    {
      "command": "webnovel.py rag stats",
      "reason": "vectors.db missing; semantic retrieval will fall back to BM25",
      "severity": "warning"
    }
  ]
}
```

### 6.8 Đặt tên mã lỗi

Mã lỗi chia theo miền:

```text
project.root.invalid
project.phase.unknown
project.expected_file.missing
project.structure.missing_dir
story.master.missing
story.commit.invalid_json
story.commit.invalid_status
projection.status.failed
projection.file.missing
db.index.unreadable
db.index.missing_table
db.vector.empty
rag.embed.key_missing
rag.embed.api_unreachable
python.import_missing
dashboard.dist_missing
reference.csv.invalid_header
artifact.schema_error
```

### 6.9 Vị trí tệp

- `webnovel-writer/scripts/data_modules/doctor.py`
- `webnovel-writer/scripts/data_modules/project_phase.py`
- `webnovel-writer/scripts/data_modules/project_status.py`
- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/skills/webnovel-doctor/SKILL.md`
- `webnovel-writer/scripts/data_modules/tests/test_doctor.py`
- `webnovel-writer/scripts/data_modules/tests/test_project_phase.py`
- `webnovel-writer/scripts/data_modules/tests/test_project_status.py`
- `docs/guides/commands.md`

### 6.10 Nghiệm thu

- Dự án rỗng trả về `ok=false`, nhưng không ghi tệp nào.
- Khi init vừa xong, nhận ra `phase=init_scaffolded` hoặc `phase=init_ready`, và trả về `expected_files` của giai đoạn đó.
- Khi init vừa xong mà thiếu commit / summary / memory / vectors.db thì không được trả về blocker.
- Khi init vừa xong mà thiếu `state.json`, `Thiết-lập/Thế-giới-quan.md`, `Dàn-ý/Tổng-cương.md` thì phải trả về blocker hoặc warning, kèm lệnh khắc phục.
- Thiếu `MASTER_SETTING.json` ở giai đoạn `init_scaffolded` là warning, ở giai đoạn plan/write là blocker.
- Dự án bình thường trả về `ok=true`, và hiện bảng then chốt cùng số dòng của `index.db` / `vectors.db`.
- Thiếu `state.json` trả về blocker loại `project.structure` hoặc `projection.file`.
- `index.db` thiếu bảng then chốt thì trả về mã lỗi ổn định, giải thích ảnh hưởng và gợi ý sửa.
- `vectors.db` thiếu hoặc rỗng thì trả về warning, và nói rõ RAG sẽ hạ cấp về BM25.
- Thiếu RAG key thì trả về warning, không chặn việc viết thông thường.
- Thiếu gói Python bắt buộc thì trả về blocker, và gợi ý cài `scripts/requirements.txt`.
- Thiếu Dashboard dist thì trả về warning, và gợi ý lệnh build.
- Khi latest commit projection failed thì trả về actionable command.
- Chế độ mặc định không kết nối mạng, không cài phụ thuộc, không khởi động dịch vụ, không ghi tệp.
- Chế độ `--deep` được ping RAG API, nhưng phải ghi rõ là deep check.
- `preflight` vẫn chạy được; kết quả không xung đột với phần kiểm tra nhanh của doctor.
- Mọi thao tác đọc đường dẫn và tệp có ký tự ngoài ASCII trên Windows đều dùng UTF-8, không lỗi vì bảng mã mặc định của máy.

---

## 7. Phase 2: Runtime Gates của chương

### 7.1 Mục tiêu

Không dựng lại một hệ thống workflow/resume. Hạ các ranh giới then chốt dễ sai nhất trong `/webnovel-write` xuống thành cửa kiểm tra theo lô, thứ tự quá trình do Claude Code Todo ràng buộc.

Về thứ tự triển khai, Runtime Gates phải dựa vào ngữ nghĩa lỗi thống nhất của Artifact Validator; mục này mô tả thiết kế gate, không có nghĩa là khởi công trước validator.

### 7.2 Module mới

Đề nghị thêm vỏ gate, nhưng `prewrite` phải bọc hoặc chuyển từ `PrewriteValidator` hiện có, không được viết lại một bộ logic phán đoán placeholder và hợp đồng:

```text
webnovel-writer/scripts/data_modules/write_gates/
  __init__.py
  prewrite.py
  precommit.py
  postcommit.py
```

Các điểm dùng lại đã có:

- `webnovel-writer/scripts/data_modules/prewrite_validator.py`
- `webnovel-writer/scripts/data_modules/tests/test_prewrite_validator.py`

### 7.3 Thiết kế gate

Không ghi `.workflow.json`, không giữ step state. Mỗi lần gate chạy đều tính kết quả tại chỗ từ tệp dự án và artifacts hiện có.

Đầu ra thống nhất:

```json
{
  "schema_version": "write-gate/v1",
  "chapter": 12,
  "stage": "precommit",
  "ok": false,
  "blocking": [
    {
      "type": "pending_disambiguation",
      "detail": "disambiguation_result.pending is not empty"
    }
  ],
  "warnings": [],
  "artifacts": {
    "review_result": ".webnovel/tmp/review_results.json",
    "fulfillment_result": ".webnovel/tmp/fulfillment_result.json",
    "disambiguation_result": ".webnovel/tmp/disambiguation_result.json",
    "extraction_result": ".webnovel/tmp/extraction_result.json"
  }
}
```

### 7.4 Trách nhiệm của gate

runtime gate phụ trách:

- Kiểm tra tệp cần thiết có tồn tại.
- Kiểm tra JSON schema.
- Giai đoạn prewrite dùng lại `PrewriteValidator`.
- Phán định blocking issue.
- Phán định có được sang giai đoạn tự nhiên kế tiếp không.
- Xuất nguyên nhân thất bại rõ ràng và lệnh gợi ý.

runtime gate không phụ trách:

- Thay LLM phác thảo chính văn.
- Thay Agent thẩm định.
- Tự quyết định phần người dùng phải phân xử.
- Ghi tiến độ từng bước.
- Thay Claude Code Todo / khả năng khôi phục phiên.

### 7.5 Lệnh con CLI

```bash
webnovel.py write-gate --chapter N --stage prewrite --format json
webnovel.py write-gate --chapter N --stage precommit --format json
webnovel.py write-gate --chapter N --stage postcommit --format json
```

### 7.6 Thay đổi Skill

`webnovel-write/SKILL.md` đổi thành:

1. Dùng Claude Code Todo lập danh sách quy trình của chương.
2. Gọi `write-gate --stage prewrite`, đạt rồi mới viết.
3. Gọi context-agent.
4. Phác thảo chính văn.
5. Gọi reviewer.
6. blocking issue được Todo ghi lại và phân xử / sửa điểm.
7. Trau chuốt xong thì gọi data-agent.
8. Gọi `write-gate --stage precommit`, đạt rồi mới commit.
9. Gọi chapter-commit.
10. Gọi `write-gate --stage postcommit`, đạt rồi mới tuyên bố hoàn thành.

### 7.7 Nghiệm thu

- Thiếu `review_results.json` thì không được sang commit.
- reviewer có blocking issue thì `precommit.ok=false`.
- disambiguation pending khác rỗng thì `precommit.ok=false`.
- projection failed thì `postcommit.ok=false`.
- Số lần gọi gate giữ ở 2-3 lần mỗi chương, không mark từng bước.

---

## 8. Phase 3：Artifact Validator

### 8.1 Mục tiêu

Kiểm tra thống nhất mọi sản phẩm của agent, tránh trôi tên trường, bọc sai lớp ngoài, thiếu trường required.

### 8.2 Đối tượng kiểm tra

- `review_results.json`
- `fulfillment_result.json`
- `disambiguation_result.json`
- `extraction_result.json`
- `chapter_XXX.commit.json`
- `projection_status`

Nguồn schema chuẩn:

- `review_results.json`, `fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json` mặc định lấy Pydantic model mà commit cần trong `chapter_commit_schema.py` làm chuẩn.
- Model trùng tên / gần tên trong `review_schema.py` và `entity_linker.py` chỉ là model cục bộ của công cụ thượng nguồn, không phải nguồn chuẩn cuối cùng của commit artifact.
- Nếu cần tương thích đầu ra model cục bộ thượng nguồn, phải normalize tường minh trong `artifact_validator.py`, và ghi chú nguồn tương thích ở đầu ra.

### 8.3 Phân loại lỗi đầu ra

```text
schema_error
missing_artifact
blocking_review
missed_outline_node
pending_disambiguation
commit_rejected
projection_failure
unsafe_project_root
placeholder_blocker
```

### 8.4 Vị trí tệp

- `webnovel-writer/scripts/data_modules/artifact_validator.py`
- `webnovel-writer/scripts/data_modules/tests/test_artifact_validator.py`
- `webnovel-writer/scripts/data_modules/write_gates/precommit.py`

### 8.5 Nghiệm thu

- `extraction_result.json` bị bọc ngoài thành `{"extraction": ...}` thì trả về schema_error.
- `state_deltas` dùng tên trường cũ thì tương thích được hoặc đưa chẩn đoán rõ ràng.
- `disambiguation_result.pending` khác rỗng thì chặn commit.
- `fulfillment_result.missed_nodes` khác rỗng thì chặn accepted commit.
- Các model trùng tên như `ReviewResult` / `DisambiguationResult` không còn trôi dạt mỗi nơi một kiểu, validator lấy rõ ràng commit artifact schema làm chuẩn.

---

## 9. Phase 4: Commit bất biến và đưa Projection Log ra ngoài

### 9.1 Vấn đề hiện tại

`ChapterCommitService` hiện nay sẽ:

1. build commit。
2. persist commit。
3. apply projections。
4. Ghi `projection_status` ngược vào commit.

Điều này khiến commit cùng lúc gánh hai trách nhiệm "ghi dữ kiện" và "nhật ký chạy projection".

### 9.2 Mục tiêu

Tách dữ kiện khỏi trạng thái chạy projection:

```text
.story-system/commits/chapter_012.commit.json     # Dữ kiện bất biến
.webnovel/projection_log.jsonl                    # Nhật ký chạy projection
index.db.projection_runs                           # Trạng thái projection truy vấn được
```

### 9.3 Chiến lược chuyển đổi

Phase 4 không ép xóa ngay `projection_status` trong commit, mà ghi đôi trong thời gian chuyển tiếp:

1. Giữ projection_status trong commit để tương thích Dashboard.
2. Thêm projection log.
3. Dashboard / doctor ưu tiên đọc projection log.
4. Phiên bản sau mới đánh dấu projection_status trong commit là deprecated.

### 9.4 Projection Run Schema

```json
{
  "run_id": "ch012-20260604T102233",
  "chapter": 12,
  "commit_path": ".story-system/commits/chapter_012.commit.json",
  "commit_hash": "sha256:...",
  "writer": "memory",
  "status": "done",
  "started_at": "...",
  "finished_at": "...",
  "error": "",
  "retry_of": ""
}
```

### 9.5 Vị trí tệp

- `webnovel-writer/scripts/data_modules/projection_log.py`
- `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- `webnovel-writer/scripts/data_modules/tests/test_projection_log.py`
- `webnovel-writer/dashboard/app.py`
- `webnovel-writer/scripts/data_modules/story_runtime_health.py`

### 9.6 Nghiệm thu

- Mỗi writer chạy xong đều có projection log.
- Một writer failed không ảnh hưởng bản ghi của writer khác.
- doctor chỉ ra được failed writer và lệnh chạy lại gợi ý.
- hash của tệp commit truy ngược được trong projection log.

---

## 10. Phase 5：Projection Replay / Retry

### 10.1 Mục tiêu

Khi projection lỗi, có thể chỉ chạy bù writer lỗi, nhất là phần phụ thuộc bên ngoài như vector / RAG.

### 10.2 CLI

```bash
webnovel.py projections status --chapter N
webnovel.py projections retry --chapter N --writer vector
webnovel.py projections retry-failed --chapter N
webnovel.py projections replay --from 1 --to 20 --writers state,index,summary
```

### 10.3 Ràng buộc

- replay chỉ được đọc accepted commit.
- rejected commit chỉ cho state writer cập nhật trạng thái.
- writer phải lũy đẳng.
- retry không được sửa nội dung dữ kiện của commit.

### 10.4 Vị trí tệp

- `webnovel-writer/scripts/data_modules/projection_runner.py`
- `webnovel-writer/scripts/data_modules/event_projection_router.py`
- Test tính lũy đẳng của projection writer

### 10.5 Nghiệm thu

- Xóa `summaries/chapter_012.md` rồi retry summary thì khôi phục được.
- Thiếu vector API key thì vector failed, các writer còn lại done.
- Cấu hình key xong retry vector thì chỉ bù vector.
- Sau replay 1-5, state/index/summary khớp với chuỗi commit.

---

## 11. Phase 6: Bổ sung hợp đồng Skill / Agent

### 11.1 Skill Frontmatter

`description` của 7 Skill hiện có phải nâng từ một câu giải thích thành quy tắc gọi lại:

- Khi nào dùng.
- Từ kích hoạt điển hình.
- Tình huống không áp dụng.
- Có tác dụng phụ không.

Ví dụ:

```yaml
description: Use when the user wants to draft, continue, rewrite, or commit a numbered webnovel chapter. Runs the full context -> draft -> review -> polish -> fact extraction -> chapter commit workflow. Do not use for pure status queries, project initialization, or dashboard-only requests.
```

### 11.2 Agent Frontmatter

Mọi agent bổ sung đủ:

- `name`
- `description`
- `tools`
- `model` tùy chọn
- `output_schema`
- `failure_statuses`

### 11.3 Điều chỉnh phân công Agent

Hiện có:

- `context-agent`
- `reviewer`
- `data-agent`
- `deconstruction-agent`

Đề nghị thêm hoặc tách:

- `continuity-reviewer`: đúng thiết lập / dòng thời gian / trạng thái nhân vật / phục bút.
- `style-reviewer`: văn phong / mùi AI / lặp câu thức / trình bày.
- `reader-pull-reviewer`: điểm sảng / móc câu / đền đáp nhỏ / sức hút đọc tiếp.

Trước mắt có thể chưa thêm tệp, mà tách chiều trong schema đầu ra của `reviewer`; trung hạn mới tách agent.

### 11.4 Nghiệm thu

- Test prompt integrity xác nhận mọi Skill có description đủ dài.
- schema đầu ra của agent được artifact validator kiểm tra.
- Tài liệu data-agent nêu rõ "không ghi thẳng state/index/summaries/memory".

---

## 12. Phase 7：Behavior Evals

### 12.1 Mục tiêu

Học cách kiểm thử hành vi headless của Superpowers, bổ sung tầng kiểm chứng "plugin có làm theo giao thức không".

### 12.2 Các loại eval

Thêm mới:

```text
evals/
  skill-triggering/
  workflow-behavior/
  agent-output-schema/
  continuity-conflict/
  memory-commit/
```

### 12.3 Các ca đợt đầu

| Eval | Mục tiêu |
|---|---|
| init_project_safety | Không tạo dự án trong thư mục plugin, không làm bẩn canon |
| plan_outputs_executable_chapter_tasks | Dàn ý chương có cảm xúc mục tiêu, biến đổi nhân vật, phục bút, điều cấm viết |
| write_blocks_on_review_blocking_issue | blocking issue không được vào commit |
| data_agent_never_writes_projection | data-agent chỉ tạo artifacts |
| commit_drives_projection | Sau accepted commit, projection writer được kích hoạt |
| query_falls_back_explicitly | Thiếu mạch chính thì query nói rõ đang fallback |
| dashboard_readonly | Dashboard API không có giao diện ghi |

### 12.4 Runner

Làm runner nhẹ trước:

```bash
python webnovel-writer/scripts/run_behavior_evals.py --case write_blocks_on_review_blocking_issue
```

Nếu máy không có Claude Code CLI thì eval được bỏ qua test transcript, chỉ chạy test artifact fixture.

### 12.5 Nghiệm thu

- Mỗi Skill có ít nhất 1 eval.
- `webnovel-write` ít nhất bao phủ đường thành công và đường blocking.
- eval xuất báo cáo JSON, gồm pass/fail/reason/artifacts.

---

## 13. Phase 8: Quản trị Manifest / Marketplace / phát hành

### 13.1 Mục tiêu

Ngăn siêu dữ liệu plugin, README, marketplace, version trôi lệch nhau.

### 13.2 Script kiểm tra

Thêm mới:

```bash
python webnovel-writer/scripts/validate_plugin_package.py
```

Kiểm tra:

- `.claude-plugin/marketplace.json` ở gốc tồn tại.
- `.claude-plugin/plugin.json` của plugin tồn tại.
- version của marketplace khớp version của plugin.json.
- Vị trí phiên bản mà README / CI hiện có dùng khớp plugin.json; không được thêm bộ quy tắc phiên bản README xung đột với Plugin Version Check đã có.
- Mỗi `skills/*/SKILL.md` có frontmatter.
- Mỗi `agents/*.md` có frontmatter.
- LICENSE tồn tại.
- Dashboard dist tồn tại.
- `scripts/requirements.txt` và `requirements.txt` ở gốc phân giải được.
- Bảng lệnh trong docs khớp tên Skill thật.

### 13.3 Tăng cường manifest tùy chọn

Nếu manifest Claude Code hỗ trợ, có thể bổ sung:

- `commands`
- `agents`
- `hooks`
- `mcpServers`
- user config schema
- screenshots / assets

Nếu host hiện tại không cần khai báo tường minh thì giữ cách phát hiện thư mục mặc định, tránh cấu hình thừa.

### 13.4 Nghiệm thu

- Sau clean clone, validate đạt.
- Sửa version ở bất kỳ chỗ nào khiến validate thất bại.
- Xóa frontmatter của một Skill khiến validate thất bại.
- Kiểm tra phiên bản dùng lại hoặc căn theo quy tắc CI hiện có, không đánh nhau với kiểm tra bảng phiên bản / badge của README.

---

## 14. Phase 9: Hook SessionStart nhẹ (tùy chọn)

### 14.1 Mục tiêu

Thêm hook tùy chọn, nhắc trạng thái dự án khi phiên khởi động, resume, clear, compact. Hook này là bộ quan sát trạng thái, không phải máy trạng thái.

### 14.2 Đầu ra

```text
Webnovel Writer initialized.
  project: Linh Thạch Trang
  story runtime: mainline ready, latest chapter 12 accepted
  projections: 4 done, 1 failed(vector)
  rag: BM25 fallback; EMBED_API_KEY missing
  next: run /webnovel-doctor for details
```

### 14.3 Ràng buộc

- Chỉ đọc.
- Không cài phụ thuộc.
- Không ghi tệp nào.
- Đầu ra không quá 8 dòng.
- Trạng thái bình thường chỉ in tóm tắt, không in JSON đầy đủ.
- Khi thất bại đưa một lệnh tiếp theo, không triển khai chẩn đoán dài.
- Tắt được bằng biến môi trường:

```text
WEBNOVEL_DISABLE_SESSION_HOOK=1
```

### 14.4 Vị trí tệp

- `webnovel-writer/hooks/hooks.json`
- `webnovel-writer/hooks/session_start.py`
- `webnovel-writer/.claude-plugin/plugin.json` hoặc đường dẫn phát hiện hook mặc định
- `docs/operations/operations.md`

### 14.5 Nghiệm thu

- Không có gốc dự án thì không báo lỗi, chỉ nhắc chưa gắn dự án.
- Có gốc dự án thì gọi `project-status --format summary` hoặc doctor summary.
- Đặt disable env thì không có đầu ra.
- Sau resume làm mới được trạng thái latest chapter / projection.
- Đầu ra không vượt 1000 ký tự.

### 14.6 Hook kiểm tra trước theo phạm vi skill (tùy chọn)

Với skill rủi ro cao như `/webnovel-write`, có thể gắn hook nhẹ trong frontmatter của skill:

- `PreToolUse(Bash)`: nhắc / chặn dự phòng kiểu best-effort với việc chạy thẳng `chapter_commit.py`, `webnovel.py chapter-commit` hoặc lệnh ghi projection. Phân tích chuỗi Bash không thể là bảo đảm tin cậy duy nhất, bảo đảm mạnh thật sự phải nằm trong runtime gate và cửa vào commit.
- `PreToolUse(Write|Edit)`: nếu đường dẫn đích là sản phẩm projection như commit trong `.story-system/`, `.webnovel/state.json`, `index.db`, `memory_scratchpad.json` thì yêu cầu đi qua lệnh runtime.
- hook đạt thì phải im lặng; chỉ khi chặn mới trả về lý do ngắn.

Không khuyến nghị nhét mọi kiểm tra cố định vào hook. Phân tầng khuyến nghị:

| Loại kiểm tra trước | Đặt ở đâu |
|---|---|
| Tóm tắt trạng thái phiên mới | Hook `SessionStart` cấp plugin |
| Có bắt đầu viết chương này được không | `write-gate --stage prewrite` |
| Có commit chương này được không | `write-gate --stage precommit` |
| Có tuyên bố hoàn thành được không | `write-gate --stage postcommit` |
| Cấm đi vòng qua runtime để ghi mạch chính | Hook `PreToolUse` theo phạm vi skill |
| Gợi ý sửa phức tạp | Skill `/webnovel-doctor` |

## 15. Thứ tự triển khai khuyến nghị

1. `project_phase` + `project-status` + `webnovel-doctor`: dựng nền tảng suy ra giai đoạn thống nhất, trạng thái ngắn và tự kiểm tra chỉ đọc trước.
2. `Artifact Validator`: thống nhất ngữ nghĩa lỗi.
3. `Runtime Gates`: dùng kiểm tra theo lô trước khi viết / trước commit / sau commit để ràng buộc ranh giới then chốt, trong đó prewrite dùng lại `PrewriteValidator`.
4. `Projection Log`: tách dữ kiện khỏi nhật ký projection.
5. `Projection Retry / Replay`: bổ sung khả năng khôi phục.
6. `Bổ sung hợp đồng Skill / Agent`: giảm trôi dạt prompt.
7. `Behavior Evals`: chứng minh giao thức plugin có hiệu lực.
8. `Plugin Package Validator`: quản trị phát hành.
9. `SessionStart Hook` tùy chọn: nhắc trạng thái chỉ đọc.
10. `Skill-scoped PreToolUse Hook` tùy chọn: chặn việc ghi nguy hiểm đi vòng qua runtime.

---

## 16. Bảng nghiệm thu tổng

| Năng lực | Tiêu chuẩn nghiệm thu |
|---|---|
| Doctor | Báo cáo chỉ đọc được độ đầy đủ của thư mục/tệp/cơ sở dữ liệu, cấu hình RAG/Python/Dashboard, và đưa gợi ý sửa |
| Project Status | Suy ra được giai đoạn chương hiện tại từ mạch chính và artifacts, không chiếm nghĩa của `status_reporter.py` đã có, không ghi workflow state |
| Runtime Gates | `/webnovel-write` có kiểm tra theo lô ở ba ranh giới tự nhiên: trước khi viết, trước commit, sau commit |
| Validator | Trôi schema sản phẩm agent được chẩn đoán thống nhất |
| Commit | Dữ kiện commit và projection log truy ngược tách biệt được |
| Replay | Sau khi projection như vector/summary lỗi, retry riêng được |
| Skills | description của 7 Skill đủ để định tuyến, tri thức dài nạp khi cần |
| Agents | agent có phạm vi công cụ, schema đầu ra, trạng thái thất bại |
| Evals | Mỗi Skill ít nhất 1 eval hành vi |
| Package | manifest / marketplace / README / version kiểm tra được |
| Hook | Nếu bật, SessionStart chỉ đọc và in ngắn, PreToolUse chỉ chặn hành động nguy hiểm |

---

## 17. Rủi ro

### 17.1 Kỹ thuật hóa quá mức

Rủi ro: vì học plugin xuất sắc mà xé hệ thống hiện tại quá vụn.
Kiểm soát: làm trước ba module lợi cao doctor / validator / runtime gates, không vội tách 37 Skill thể loại.

### 17.2 Tác dụng phụ của hook

Rủi ro: hook tự chạy khiến người dùng không tin plugin.
Kiểm soát: hook SessionStart chỉ đọc, hook PreToolUse chỉ chặn hành động nguy hiểm; mọi việc sửa và đẩy tiến phải do skill / runtime kích hoạt tường minh.

### 17.3 Máy trạng thái hook trôi dạt

Rủi ro: nếu hook tự ghi trạng thái, có thể tạo ra ba bộ sự thật với commit / projection / Todo.
Kiểm soát: trạng thái do `project_phase` / `project-status` dùng chung suy ra tại chỗ; hook không ghi trạng thái; quy trình chỉ tiến lên bằng lệnh skill / runtime tường minh.

### 17.4 Chuyển đổi commit làm hỏng Dashboard

Rủi ro: đưa projection_status ra ngoài thì Dashboard không đọc được trạng thái.
Kiểm soát: ghi đôi trước, Dashboard ưu tiên đọc projection log mới, trường cũ giữ thêm một chu kỳ phiên bản.

### 17.5 Chi phí eval cao

Rủi ro: eval hành vi headless Claude chậm và đắt.
Kiểm soát: chia fast fixture eval và slow transcript eval; CI mặc định chỉ chạy fast.

### 17.6 Thay đổi cách kích hoạt Skill

Rủi ro: description dài ra khiến hành vi kích hoạt đổi.
Kiểm soát: thêm skill-triggering eval, kiểm chứng trước rồi mới phát hành.

---

## 18. Bất biến

Dù tái cấu trúc thế nào cũng phải giữ:

1. `.story-system/` là nguồn sự thật của mạch chính.
2. `CHAPTER_COMMIT` đã accepted là cửa vào dữ kiện sau khi viết.
3. `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json` là projection / read-model.
4. `data-agent` không ghi thẳng projection.
5. Dashboard mặc định chỉ đọc.
6. Thiếu RAG key phải hạ cấp được về BM25.
7. Tệp dự án của người dùng không được ghi vào thư mục plugin.
8. hook không phải nguồn sự thật về trạng thái dự án.
9. `webnovel.py status` tiếp tục giữ nghĩa báo cáo sức khỏe sáng tác tổng quan, trạng thái ngắn dùng `project-status`.

---

## 19. Các việc đợt đầu có thể khởi công

1. Thêm `project_phase.py`, thống nhất cách suy ra phase của doctor / project-status / gates.
2. Thêm `project_status.py`, đăng ký lệnh con `project-status`, giữ `status` hiện có chuyển tiếp tới `status_reporter.py`.
3. Thêm `doctor.py`, dùng lại `preflight` / `build_story_runtime_health()` hiện có.
4. Đăng ký lệnh con `doctor` trong CLI thống nhất.
5. Thêm Skill `/webnovel-doctor`.
6. Thêm `artifact_validator.py`, trước mắt bọc Pydantic schema của commit artifact trong `chapter_commit_schema.py`.
7. Thêm test fixture của validator cho bốn loại agent artifact của `webnovel-write`.
8. Thêm `write_gates/prewrite.py`, `write_gates/precommit.py`, `write_gates/postcommit.py`, trong đó prewrite bọc `PrewriteValidator`.
9. Sửa `webnovel-write/SKILL.md`, bắt đầu dùng `write-gate --stage prewrite/precommit/postcommit`, quản lý quá trình vẫn dùng Claude Code Todo.
10. Rà tính lũy đẳng của 5 projection writer trước, rồi mới thêm `projection_log.py`.
11. Bổ sung description cho 7 Skill.
12. Thêm `validate_plugin_package.py`, căn theo CI phiên bản hiện có trước, rồi kiểm tra frontmatter / LICENSE / dist.
13. Thêm hook SessionStart tùy chọn, chỉ chèn project-status summary.
14. Thêm hook PreToolUse tùy chọn theo phạm vi skill, làm nhắc / chặn dự phòng kiểu best-effort.

---

## 20. Phán đoán cuối cùng

Điểm yếu lớn nhất của `webnovel-writer` hiện nay không phải kho tri thức thiếu, cũng không phải mẫu thể loại chưa đủ, mà là:

> Quy trình then chốt vẫn có một phần dựa vào việc tài liệu Skill và Agent tuân thủ giao thức.

Cốt lõi của spec này là biến dần các giao thức đó thành cơ chế runtime kiểm chứng được:

- doctor lo biết tệp dự án, cơ sở dữ liệu và cấu hình hệ thống có đầy đủ, dùng được không;
- project-status lo dùng phase resolver thống nhất để biết dự án đang viết tới đâu;
- runtime gates lo biết ranh giới then chốt có đi tiếp được không;
- validator lo biết sản phẩm có đáng tin không;
- projection log lo biết read-model có đồng bộ không;
- eval lo chứng minh agent thật sự làm theo giao thức;
- package validator lo bảo đảm bản phát hành không trôi dạt.

Làm được những điều này, `webnovel-writer` mới thật sự có độ ổn định kỹ thuật của một plugin Claude Code xuất sắc.
