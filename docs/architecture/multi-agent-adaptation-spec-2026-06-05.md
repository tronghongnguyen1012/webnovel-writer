# Spec thích ứng nhiều host và nhiều agent của Webnovel Writer

> Ngày: 2026-06-05
> Trạng thái: bản nháp v2
> Mốc nền: hình thái plugin hiện tại trên `master`, phiên bản `.claude-plugin/plugin.json` và marketplace là `6.1.0`
> Nguồn: viết lại theo kết luận review của PR #110, sửa các mô tả lỗi thời về 7 Skill / hooks / doctor / trạng thái runtime
> Định vị: trong điều kiện không phá trải nghiệm Claude Code hiện có, phát triển Webnovel Writer thành plugin viết nhiều host kiểm chứng được, sinh ra được, hạ cấp được

---

## 1. Bối cảnh

Hướng của PR #110 là đúng: Webnovel Writer không nên mãi bị buộc vào cách thể hiện của riêng Claude Code. Nó đã có runtime viết hoàn chỉnh, Story System, RAG, Dashboard, phân công Agent và kiểm tra phát hành, bước tiếp theo có thể xét tới việc thích ứng nhiều host.

Nhưng spec gốc của PR #110 dùng mốc nền cũ:

- Chỉ liệt kê 7 Skill, sót `/webnovel-doctor`.
- Mô tả hooks là "hiện chưa hình thành bootstrap", nhưng nhánh chính hiện đã có `hooks/hooks.json`, `session_start.py` và `guard_runtime_write.py`.
- Chưa đưa `project-status`, `doctor`, `write-gate`, `projections retry/replay`, `.webnovel/projection_log.jsonl` vào hình thái cuối.
- Tài liệu mới đặt ở `docs/superpowers/specs/`, nhưng `superpowers` hiện đã lưu trữ vào `docs/archive/superpowers/`.

Vì vậy, spec này lấy runtime `v6.1.0` hiện tại làm mốc để định nghĩa lại phương án thích ứng nhiều host.

---

## 2. Mốc nền thật hiện tại

### 2.1 Cấu trúc plugin Claude Code

Gốc plugin hiện là `webnovel-writer/`, đúng yêu cầu của `plugin-dev` chính thức về cấu trúc plugin Claude Code:

```text
webnovel-writer/
├── .claude-plugin/
│   └── plugin.json
├── agents/
│   ├── context-agent.md
│   ├── data-agent.md
│   ├── deconstruction-agent.md
│   └── reviewer.md
├── skills/
│   ├── webnovel-init/
│   ├── webnovel-plan/
│   ├── webnovel-write/
│   ├── webnovel-review/
│   ├── webnovel-query/
│   ├── webnovel-learn/
│   ├── webnovel-dashboard/
│   └── webnovel-doctor/
├── hooks/
│   ├── hooks.json
│   ├── session_start.py
│   └── guard_runtime_write.py
├── scripts/
├── references/
├── templates/
├── genres/
└── dashboard/
```

### 2.2 8 Skill hiện tại

| Skill | Trách nhiệm hiện tại | Vị thế khi thích ứng nhiều host |
|---|---|---|
| `/webnovel-init` | Khởi tạo dự án truyện mới | Giữ làm cửa vào tạo dự án |
| `/webnovel-plan` | Quy hoạch dàn ý quyển, dàn ý chương, hợp đồng lúc chạy | Giữ làm cửa vào quy hoạch |
| `/webnovel-write` | Mạch viết chương, gọi gate, agent, commit, projection | Quy trình chính ưu tiên cao nhất khi thích ứng nhiều host |
| `/webnovel-review` | Thẩm định khoảng chương | Giữ làm cửa vào chất lượng gọi độc lập được |
| `/webnovel-query` | Truy vấn chỉ đọc trạng thái dự án, thiết lập và trí nhớ | Giữ làm cửa vào truy vấn chỉ đọc xuyên host |
| `/webnovel-learn` | Bổ sung trí nhớ kinh nghiệm dự án | Giữ làm cửa vào ghi có kiểm soát |
| `/webnovel-dashboard` | Khởi động Dashboard chỉ đọc | Giữ đường chính Claude Code, host khác có thể hạ xuống gợi ý CLI |
| `/webnovel-doctor` | Kiểm tra theo giai đoạn thư mục, tệp, DB, RAG, phụ thuộc | Phải đưa vào đường tự kiểm tra sau khi cài của mọi host |

### 2.3 4 Agent hiện tại

| Tệp hiện tại | Trách nhiệm hiện tại | Tên chuẩn mục tiêu |
|---|---|---|
| `context-agent.md` | Dựng ngữ cảnh trước khi viết và phiếu nhiệm vụ | `webnovel-context-agent` |
| `reviewer.md` | Thẩm định nhiều chiều và xuất blocking issue | `webnovel-reviewer` |
| `data-agent.md` | Trích xuất commit artifacts, không ghi thẳng projection | `webnovel-data-agent` |
| `deconstruction-agent.md` | Phân tích sách tham khảo và học cấu trúc | `webnovel-deconstruction-agent` |

Không được xóa hay đổi tên thẳng các tệp hiện tại, vì văn bản Skill hiện có và thói quen người dùng có thể vẫn dùng tên cũ. Tên chuẩn mục tiêu phải được đưa vào qua chuyển đổi tương thích.

### 2.4 Runtime CLI hiện tại

Mọi hành động tất định đã thống nhất đi vào từ `scripts/webnovel.py`. Thích ứng nhiều host phải dùng lại các lệnh runtime này, không viết lại một bộ logic nghiệp vụ cho từng host.

Các lệnh then chốt:

| Lệnh | Tác dụng |
|---|---|
| `preflight` | Kiểm tra nhanh môi trường và gốc dự án |
| `project-status` | Trạng thái ngắn cho máy đọc, phase, bước tiếp theo |
| `doctor` | Kiểm tra sức khỏe dự án theo giai đoạn và gợi ý sửa |
| `write-gate` | Kiểm tra ba ranh giới tự nhiên: trước khi viết, trước commit, sau commit |
| `story-system` | Hợp đồng Story System và dữ liệu lúc chạy |
| `chapter-commit` | Nộp dữ kiện chương, dẫn động projection |
| `projections retry/replay` | Chạy bù hoặc phát lại projection từ commit đã có |
| `status` | Báo cáo sức khỏe sáng tác tổng quan cũ, giữ nguyên nghĩa |

### 2.5 Hook hiện tại

Hiện đã có hooks cấp plugin của Claude Code:

- `SessionStart`: chỉ chạy `project-status --format summary`, cung cấp trạng thái ngắn cho phiên mới.
- `PreToolUse`: chặn dự phòng việc ghi thẳng các đường dẫn nguy hiểm như `.story-system/commits/`, `.webnovel/state.json`, `index.db`, `vectors.db`, `memory_scratchpad.json`, `projection_log.jsonl`.

hook là lính canh nhẹ, không phải máy trạng thái nghiệp vụ.

### 2.6 Khả năng kiểm chứng hiện tại

Hiện đã có hai loại kiểm chứng cơ bản:

- `scripts/validate_plugin_package.py`: theo cách của `plugin-dev` chính thức để kiểm tra manifest, frontmatter của Skill / Agent, hooks wrapper, phiên bản README, tính di động của đường dẫn.
- `scripts/run_behavior_evals.py` + `evals/fixtures/behavior/fast.json`: kiểm tra hợp đồng hành vi then chốt của 8 Skill, ranh giới Agent, commit/projection, ngữ nghĩa chỉ đọc của Dashboard.

Thích ứng nhiều host phải mở rộng hai loại kiểm chứng này, chứ không dựng thêm một bộ kiểm tra không liên quan.

---

## 3. Mục tiêu

### 3.1 Mục tiêu trong một câu

Nâng Webnovel Writer từ "plugin một host Claude Code" thành:

> Plugin viết truyện dài lấy Python runtime và Story System hiện có làm lõi nghiệp vụ duy nhất, sinh adapter gọn nhẹ cho nhiều host.

### 3.2 Mục tiêu cụ thể

1. Giữ trải nghiệm cài đặt, Skill, Agent, hook và CLI hiện có của Claude Code.
2. Để các host như Codex, Cursor, Gemini CLI, OpenCode, GitHub Copilot CLI dùng được cùng một bộ năng lực viết qua adapter.
3. Mọi host đều dùng lại `scripts/webnovel.py` và `data_modules`, không sao chép logic Story System, commit, projection, doctor, gate.
4. Trạng thái hỗ trợ của từng host phải kiểm chứng được, có kiểm tra manifest, smoke test và behavior eval.
5. Khi host không hỗ trợ subagent hoặc hook thì có chế độ hạ cấp rõ ràng, không giả như đã gọi năng lực không tồn tại.
6. Mọi thành phần plugin mới tiếp tục đúng yêu cầu của `plugin-dev` chính thức về cấu trúc, frontmatter, hooks, đường dẫn và kiểm chứng.

---

## 4. Không phải mục tiêu

Spec này không làm các việc sau:

- Không viết lại mạch chính Story System.
- Không tháo 8 Skill hiện có.
- Không đổi nghĩa báo cáo sức khỏe cũ của `webnovel.py status`.
- Không thiết kế lại `doctor`, `project-status`, `write-gate`, `projection_log` thành một hệ thống song song khác.
- Không biến hooks thành quy trình nghiệp vụ ẩn.
- Không tự khởi động Docker, Dashboard, dịch vụ RAG hay phụ thuộc bên ngoài.
- Không đưa `docs/superpowers/` trở lại làm khu tài liệu đang dùng; spec kiến trúc đang dùng vào `docs/architecture/`.
- Không hứa năng lực của host ngoài khi chưa kiểm chứng qua tài liệu chính thức và trên máy.

---

## 5. Nguyên tắc thiết kế

### 5.1 Runtime là nguồn sự thật nghiệp vụ duy nhất

Skill, Agent, hook, adapter đều chỉ là cửa vào hoặc tầng điều phối. Hành động thật sự sửa được dữ kiện dự án phải vào runtime:

```text
Skill / host command
    ↓
webnovel.py
    ↓
data_modules
    ↓
.story-system commit
    ↓
projection read-models
```

Không adapter host nào được ghi thẳng `.story-system/commits/` hay read-model `.webnovel/*`.

### 5.2 Claude Code là host được hỗ trợ số một

Trải nghiệm Claude Code hiện tại phải giữ ổn định:

- `.claude-plugin/plugin.json` giữ vị trí chính thức.
- `skills/`, `agents/`, `hooks/` giữ ở tầng gốc plugin.
- Claude hooks tiếp tục dùng `${CLAUDE_PLUGIN_ROOT}`, đúng `plugin-dev` chính thức.
- Tên các Skill `/webnovel-*` tiếp tục có hiệu lực.

### 5.3 Adapter càng mỏng càng tốt

adapter của từng host chỉ phụ trách:

- manifest / metadata
- tool name mapping
- Chuyển đổi agent frontmatter
- Cách phơi bày command
- Hạ cấp năng lực hook
- Cách khởi động smoke/eval

adapter không phụ trách:

- Viết lại quy trình viết
- Giải thích Story System
- Kiểm tra chapter artifacts
- Chạy projection
- Tự giữ trạng thái dự án

### 5.4 Không tin ma trận viết tay

Năng lực của host ngoài thay đổi rất nhanh. Spec không viết "host nào hiện hỗ trợ gì" thành sự thật nói miệng không kiểm chứng được.

Mỗi adapter host phải có `support.md` riêng hoặc bản ghi tương đương, gồm:

- Liên kết tài liệu chính thức
- Ngày xác minh
- Các trường manifest được hỗ trợ
- Các năng lực skill / command / agent / hook / MCP được hỗ trợ
- Quy tắc hạ cấp cho năng lực không hỗ trợ
- Lệnh smoke test tương ứng trong repo này

### 5.5 UTF-8 First

Mọi script và bộ sinh adapter mới phải tường minh UTF-8:

- Đầu tệp Python giữ UTF-8.
- Đọc ghi văn bản dùng `encoding="utf-8"`.
- Tiến trình con trên Windows ưu tiên `python -X utf8`.
- Không phụ thuộc bảng mã mặc định của hệ thống.

### 5.6 Chuyển đổi dần dần

Thích ứng nhiều host phải đưa vào từng bước:

1. Khóa hiện trạng và kiểm chứng trước.
2. Rồi bổ sung thư mục adapter và bộ sinh.
3. Rồi chuyển tên chuẩn Agent và văn bản Skill.
4. Cuối cùng nối smoke/eval xuyên host.

Không được đổi tên Agent hay sửa lớn Skill trong một lần, tránh phá người dùng Claude Code hiện có.

---

## 6. Kiến trúc mục tiêu

### 6.1 Cấu trúc mục tiêu

Cấu trúc cuối đề nghị như sau:

```text
webnovel-writer/
├── .claude-plugin/
│   └── plugin.json
├── skills/
│   ├── webnovel-init/
│   ├── webnovel-plan/
│   ├── webnovel-write/
│   ├── webnovel-review/
│   ├── webnovel-query/
│   ├── webnovel-learn/
│   ├── webnovel-dashboard/
│   ├── webnovel-doctor/
│   └── using-webnovel-writer/        # tùy chọn, hướng dẫn dùng xuyên host và ánh xạ công cụ
├── agents/
│   ├── context-agent.md              # tên cũ để tương thích
│   ├── reviewer.md                   # tên cũ để tương thích
│   ├── data-agent.md                 # tên cũ để tương thích
│   ├── deconstruction-agent.md       # tên cũ để tương thích
│   └── aliases.json                  # tùy chọn, khai báo ánh xạ tên cũ sang tên chuẩn
├── hooks/
│   ├── hooks.json                    # hook nguồn của Claude Code
│   ├── session_start.py
│   └── guard_runtime_write.py
├── adapters/
│   ├── README.md
│   ├── registry.json                 # sổ đăng ký adapter host
│   ├── claude/
│   ├── codex/
│   ├── cursor/
│   ├── gemini/
│   ├── opencode/
│   └── copilot/
├── scripts/
│   ├── webnovel.py
│   ├── validate_plugin_package.py
│   ├── run_behavior_evals.py
│   └── generate_host_artifacts.py    # thêm mới, sinh sản phẩm adapter ngoài Claude
├── evals/
│   └── fixtures/
├── references/
├── templates/
├── genres/
└── dashboard/
```

Giải thích:

- `adapters/` là mã nguồn và mẫu của adapter, không phải sản phẩm sinh ra.
- `dist/` dùng cho gói host sau khi sinh, mặc định không commit.
- Chỉ manifest nhỏ, ổn định, bắt buộc phải để host phát hiện trực tiếp mới được commit; trước khi commit phải qua drift check.

### 6.2 Nguồn nghiệp vụ và sản phẩm sinh ra

| Loại | Đường dẫn | Là nguồn dữ kiện | Có commit |
|---|---|---:|---:|
| Manifest plugin Claude | `.claude-plugin/plugin.json` | Có | Có |
| Tệp nguồn Skill | `skills/*/SKILL.md` | Có | Có |
| Tệp nguồn Agent | `agents/*.md` | Có | Có |
| Tệp nguồn hook Claude | `hooks/hooks.json`, `hooks/*.py` | Có | Có |
| Runtime | `scripts/`, `data_modules/` | Có | Có |
| Mẫu adapter | `adapters/<host>/` | Có | Có |
| Bộ sinh | `scripts/generate_host_artifacts.py` | Có | Có |
| Gói sinh ngoài Claude | `dist/<host>/webnovel-writer/` | Không | Không |
| Ảnh chụp manifest host nhỏ | `.codex-plugin/plugin.json`, v.v. | Tùy host | Cần drift check |

---

## 7. Chiến lược biến môi trường và đường dẫn

### 7.1 Đường dẫn Claude Code giữ nguyên

Trong thành phần plugin Claude Code tiếp tục dùng:

```text
${CLAUDE_PLUGIN_ROOT}
```

Đây là cách `plugin-dev` chính thức khuyên dùng, không được vì xuyên host mà thay thô bạo đường dẫn trong Claude hook hay Claude Skill.

### 7.2 Runtime có thể thêm phân giải tương thích

Python runtime có thể hỗ trợ thứ tự phân giải gốc plugin tổng quát hơn:

1. Tham số CLI tường minh.
2. `WEBNOVEL_PLUGIN_ROOT`。
3. `CLAUDE_PLUGIN_ROOT`。
4. Suy ngược lên từ đường dẫn script hiện tại.

Nhưng đó là tầng tương thích của runtime, không có nghĩa là đổi tên biến chính trong tài liệu plugin Claude.

### 7.3 Cách viết đường dẫn trong văn bản Skill

Ví dụ chạy được trong Claude Code Skill tiếp tục dùng:

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" ...
```

Giải thích xuyên host để trong `using-webnovel-writer` hoặc `skills/*/references/host-tools.md`, đừng nhét biến của mọi host vào phần thân của từng Skill.

---

## 8. Quy chuẩn thích ứng Skill

### 8.1 Giữ 8 Skill nghiệp vụ hiện tại

Thích ứng nhiều host không được cắt bớt 8 Skill hiện tại, cũng không được để `/webnovel-doctor` thành mục bị sót chỉ có ở Claude.

Mỗi Skill phải thỏa:

- `SKILL.md` có `name` và `description` kiểu kích hoạt cụ thể.
- Phần thân chỉ viết quy trình, ranh giới và lệnh cần thiết.
- Ánh xạ công cụ chi tiết, khác biệt host, quy tắc tham khảo để trong `references/`.
- Kiểm tra tất định giao cho lệnh runtime, không dựa vào lời nhắc bằng ngôn ngữ tự nhiên.

### 8.2 Thêm Skill cửa vào tổng tùy chọn

Có thể thêm:

```text
skills/using-webnovel-writer/SKILL.md
```

Công dụng:

- Cung cấp hướng dẫn dùng thống nhất cho host ngoài Claude.
- Giải thích ánh xạ tên công cụ ở host hiện tại.
- Dẫn người dùng chạy `project-status` trước, khi cần thì chạy `doctor`.
- Giải thích chế độ hạ cấp khi không hỗ trợ subagent/hook.

Giới hạn:

- Không thay 8 Skill nghiệp vụ.
- Không sao chép quy trình đầy đủ của từng Skill.
- Không chở tri thức thể loại và Story System schema.

### 8.3 Yêu cầu cứng của Skill viết chương

`webnovel-write` là đối tượng nghiệm thu cốt lõi khi thích ứng nhiều host. Quy trình viết chương ở host nào cũng phải giữ:

1. Trước khi viết gọi `write-gate --stage prewrite`.
2. Trước khi commit gọi `write-gate --stage precommit`.
3. Nộp dữ kiện chỉ được đi qua `chapter-commit`.
4. Sau commit gọi `write-gate --stage postcommit`.
5. projection lỗi thì gợi ý `projections retry --chapter N`.
6. Không được viết tay thẳng read-model.

---

## 9. Quy chuẩn thích ứng Agent

### 9.1 Tên chuẩn và tương thích tên cũ

Tên chuẩn mục tiêu dùng tiền tố `webnovel-`:

| Tên cũ | Tên chuẩn |
|---|---|
| `context-agent` | `webnovel-context-agent` |
| `reviewer` | `webnovel-reviewer` |
| `data-agent` | `webnovel-data-agent` |
| `deconstruction-agent` | `webnovel-deconstruction-agent` |

Cách chuyển đổi:

1. Khai báo ánh xạ trong tài liệu và adapter registry trước.
2. Rồi để bộ sinh xuất tên chuẩn cho từng host.
3. Cuối cùng sửa dần nội dung Skill sang tên chuẩn.
4. Tên cũ giữ ít nhất một chu kỳ phiên bản nhỏ, tránh phá lời gọi hiện có.

### 9.2 Ranh giới Agent

Mọi host đều phải tuân thủ ranh giới hiện có:

- `context-agent` chỉ lo ngữ cảnh trước khi viết và phiếu nhiệm vụ.
- `reviewer` chỉ lo thẩm định và xuất blocking.
- `data-agent` chỉ tạo commit artifacts, không ghi thẳng projection.
- `deconstruction-agent` chỉ lo phân tích tham khảo và lắng đọng kinh nghiệm.

### 9.3 Chế độ hạ cấp cho host không có subagent

Nếu host không gọi subagent ổn định được:

- Vào compatibility mode.
- Agent chính làm theo cùng một phiếu nhiệm vụ và artifact schema.
- Đầu ra phải nói rõ "không gọi subagent, dùng chế độ tương thích".
- Vẫn phải qua `artifact_validator`, `write-gate` và behavior eval.
- Không được tuyên bố đã gọi subagent không tồn tại.

---

## 10. Quy chuẩn thích ứng hook

### 10.1 Hook Claude Code giữ nguyên hiện trạng

Hook Claude Code hiện tại là mốc nền có hiệu lực:

```text
hooks/hooks.json
hooks/session_start.py
hooks/guard_runtime_write.py
```

Phải tiếp tục thỏa `plugin-dev` chính thức:

- `hooks/hooks.json` dùng định dạng wrapper: lớp ngoài gồm `description` và `hooks`.
- command hook dùng `${CLAUDE_PLUGIN_ROOT}`.
- Script hook chỉ làm kiểm tra nhẹ, tất định, thoát nhanh được.

### 10.2 Hook ở host khác là tùy chọn

Host khác có hỗ trợ hook hay không do `support.md` và smoke test của adapter tương ứng quyết định.

Nếu host không hỗ trợ hook:

- Không ảnh hưởng quy trình viết cốt lõi.
- Bù bằng lệnh tường minh `project-status` / `doctor` / `write-gate`.
- Không được để năng lực then chốt nào chỉ tồn tại trong hook.

### 10.3 Việc cấm hook làm

hook không được phép:

- Tự ghi commit.
- Tự sửa chính văn.
- Tự sửa thiết lập.
- Tự cài phụ thuộc.
- Tự khởi động dịch vụ thường trú.
- Ghi trạng thái quy trình chương.

---

## 11. Doctor và cửa vào trạng thái

### 11.1 Mọi host dùng chung một cửa vào trạng thái

Thích ứng nhiều host phải thống nhất dùng:

```bash
python -X utf8 "<PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" project-status --format summary
```

Khi trạng thái ngắn báo bất thường thì chạy tiếp:

```bash
python -X utf8 "<PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" doctor --format text
```

### 11.2 Không thêm bộ status thứ hai

`status` tiếp tục giữ nghĩa báo cáo sức khỏe sáng tác tổng quan.

Trạng thái ngắn chỉ dùng `project-status`.

Kiểm tra sâu chỉ dùng `doctor`.

### 11.3 Giá trị xuyên host của doctor

`doctor` là cửa vào kiểm tra đầu tiên sau khi cài khi thích ứng nhiều host, phải trả lời được:

- Gốc dự án phân giải đúng chưa.
- phase hiện tại là gì.
- phase hiện tại nên có những tệp nào.
- Thư mục, JSON, SQLite có đầy đủ không.
- Có cấu hình RAG không.
- Đã cài phụ thuộc Python chưa.
- Có sản phẩm Dashboard không.
- projection có lỗi không.
- Mục thiếu sửa thế nào.

---

## 12. Thiết kế adapter

### 12.1 Adapter registry

Thêm mới:

```text
adapters/registry.json
```

Cấu trúc đề nghị:

```json
{
  "schema_version": "webnovel-host-adapter-registry/v1",
  "hosts": {
    "claude": {
      "tier": "primary",
      "source": ".claude-plugin/plugin.json",
      "supports": ["skills", "agents", "hooks"],
      "smoke": "python -X utf8 scripts/validate_plugin_package.py --format json"
    },
    "codex": {
      "tier": "adapter",
      "source": "adapters/codex/",
      "supports": [],
      "smoke": ""
    }
  }
}
```

`supports` không được viết tay theo phỏng đoán, phải có `support.md` và smoke test của host đó chống lưng.

### 12.2 Thư mục của từng host

Mỗi adapter host ít nhất gồm:

```text
adapters/<host>/
├── support.md              # bản ghi xác minh tài liệu chính thức
├── manifest.template.*     # chỉ có khi cần
├── tool-mapping.md         # tên công cụ và quy tắc hạ cấp
├── agent-mapping.json      # tên agent chuẩn và cách thể hiện của host
└── smoke.md                # lệnh kiểm chứng trên máy
```

### 12.3 Bộ sinh

Thêm bộ sinh:

```bash
python -X utf8 scripts/generate_host_artifacts.py --target all
python -X utf8 scripts/generate_host_artifacts.py --target codex
python -X utf8 scripts/generate_host_artifacts.py --check
```

Bộ sinh phụ trách:

- Đọc adapter registry.
- Đọc tệp nguồn Skill / Agent / hook.
- Sinh manifest của host.
- Sinh cấu hình agent của host.
- Sinh cửa vào command / skill của host.
- Sinh drift manifest.

Bộ sinh không phụ trách:

- Sửa tệp nguồn nghiệp vụ.
- Tải phụ thuộc qua mạng.
- Viết lại Story System schema.
- Chạy quy trình viết.

---

## 13. Kiểm chứng và CI

### 13.1 Mở rộng package validator

`validate_plugin_package.py` hiện tại tiếp tục làm nền. Về sau mở rộng kiểm tra:

- `adapters/registry.json` schema。
- Mỗi adapter có `support.md` không.
- Mỗi adapter có khai báo lệnh smoke không.
- Sản phẩm sinh ra có chứa đường dẫn tuyệt đối của máy không.
- Manifest nhỏ đã commit có khớp đầu ra bộ sinh không.
- `docs/README.md` có lập mục lục spec đang dùng không.

### 13.2 Mở rộng behavior eval

fast eval hiện đã bao phủ 8 Skill. Về sau thêm:

- Mỗi host ít nhất một smoke install / discover.
- Mỗi host ít nhất một smoke `project-status`.
- `webnovel-doctor` có hướng dẫn chạy được ở từng host.
- `webnovel-write` nghiệm thu chế độ tương thích ở ít nhất một host ngoài Claude.
- Host không có subagent không được tuyên bố đã gọi subagent.

### 13.3 Drift check

Nếu đã commit bất kỳ manifest sinh ra hoặc tệp generated adapter nào, CI phải chạy:

```bash
python -X utf8 scripts/generate_host_artifacts.py --check
```

Khi thất bại phải nêu:

- Tệp nguồn nào đổi gây ra drift.
- Nên chạy lại lệnh sinh nào.
- Những tệp sinh nào cần commit.

### 13.4 Xác minh năng lực bên ngoài

Trước mỗi lần hiện thực adapter của một host, phải xác minh lại tài liệu chính thức.

Kết quả xác minh ghi vào:

```text
adapters/<host>/support.md
```

`support.md` ít nhất gồm:

- Ngày xác minh.
- Liên kết chính thức.
- Năng lực hỗ trợ.
- Năng lực không hỗ trợ.
- Chiến lược hạ cấp mà repo này dùng.

---

## 14. Kế hoạch chuyển đổi

### Phase 0: Khóa hiện trạng

Mục tiêu: để spec khớp với nhánh chính hiện tại.

Thay đổi:

- Thêm spec này vào `docs/architecture/`.
- Cập nhật mục lục `docs/README.md`.
- Không thêm thư mục đang dùng `docs/superpowers/`.

Nghiệm thu:

- Tài liệu liệt kê 8 Skill.
- Tài liệu liệt kê hooks hiện tại.
- Tài liệu liệt kê doctor, project-status, write-gate, projections, projection_log.
- `git diff --check` đạt.

### Phase 1: Bản ghi nghiên cứu adapter và sổ đăng ký

Mục tiêu: kiểm chứng năng lực host ngoài trước, chưa viết bộ sinh quy mô lớn.

Thay đổi:

- Thêm `adapters/README.md`.
- Thêm `adapters/registry.json`.
- Thêm `support.md` cho từng host mục tiêu.
- Mỗi `support.md` chỉ ghi kết quả xác minh tài liệu chính thức và chiến lược hạ cấp của dự án này.

Ảnh hưởng:

- Không ảnh hưởng người dùng Claude Code hiện có.
- Không ảnh hưởng runtime.

### Phase 2: Tên chuẩn Agent và ánh xạ tương thích

Mục tiêu: đưa vào tên Agent chuẩn `webnovel-*` mà không phá tên cũ.

Thay đổi:

- Thêm `agents/aliases.json` hoặc ánh xạ tương đương.
- Cập nhật adapter registry dùng tên chuẩn.
- Cập nhật behavior eval, bảo đảm tên cũ và tên chuẩn không trôi lệch nhau.

Ảnh hưởng:

- Skill Claude Code hiện có vẫn gọi được tên cũ.
- Việc sinh cho host về sau ưu tiên tên chuẩn.

### Phase 3: Làm gọn Skill và ánh xạ công cụ host

Mục tiêu: giảm cách diễn đạt công cụ chỉ có ở Claude trong phần thân Skill.

Thay đổi:

- Thêm `skills/using-webnovel-writer/`.
- Đưa ánh xạ công cụ xuyên host vào references.
- Giữ `${CLAUDE_PLUGIN_ROOT}` trong ví dụ Claude Code.
- Không chép toàn bộ hướng dẫn của từng host vào 8 Skill nghiệp vụ.

Ảnh hưởng:

- Skill ngắn hơn, dễ được nhiều host dùng hơn.
- Lệnh Claude Code hiện tại không đổi.

### Phase 4: Bộ sinh và drift check

Mục tiêu: để adapter ngoài Claude sinh được, kiểm tra được.

Thay đổi:

- Thêm `scripts/generate_host_artifacts.py`.
- Sinh `dist/<host>/webnovel-writer/`.
- Mở rộng `validate_plugin_package.py` để kiểm tra adapter.
- CI thêm drift check.

Ảnh hưởng:

- Thêm công cụ phát triển, không đổi dữ liệu dự án người dùng.
- Tệp sinh mặc định không commit.

### Phase 5: smoke xuyên host và behavior eval

Mục tiêu: chứng minh "phát hiện được, kiểm tra sức khỏe được, chạy được quy trình cốt lõi hoặc hạ cấp rõ ràng".

Thay đổi:

- Mở rộng `run_behavior_evals.py`.
- Mỗi host ít nhất có smoke discover / project-status / doctor.
- Ít nhất một host ngoài Claude nghiệm thu chế độ tương thích `webnovel-write`.

Ảnh hưởng:

- Thời gian kiểm tra trước khi phát hành tăng lên.
- Lời tuyên bố thích ứng đáng tin hơn.

### Phase 6: Tài liệu phát hành và quản trị phiên bản

Mục tiêu: người dùng biết host nào được hỗ trợ tới mức nào.

Thay đổi:

- README thêm bảng hỗ trợ nhiều host.
- `docs/guides/commands.md` thêm cách dùng ngoài Claude.
- `docs/operations/plugin-release.md` thêm kiểm tra phát hành adapter.
- release note nêu rõ mức hỗ trợ của từng host.

Ảnh hưởng:

- Tránh người dùng lầm tưởng mọi host đều đã được hỗ trợ đầy đủ.
- Giảm hiểu lầm về môi trường trong issue.

---

## 15. Rủi ro và kiểm soát

| Rủi ro | Ảnh hưởng | Kiểm soát |
|---|---|---|
| Mô tả năng lực host ngoài lỗi thời | spec nhanh chóng sai lệch | Mỗi adapter dùng `support.md` ghi ngày xác minh và liên kết chính thức |
| Sao chép quy trình nghiệp vụ cho từng host | Trôi logic | adapter chỉ gọi `webnovel.py`, không sao chép runtime |
| Đổi tên Agent phá quy trình cũ | Người dùng hiện có gọi lỗi | Tương thích tên cũ từ một chu kỳ phiên bản nhỏ trở lên |
| hook bị lầm là quy trình nghiệp vụ | Tác dụng phụ ẩn | hook chỉ nhắc trạng thái và chặn ghi nguy hiểm |
| Phần thân Skill tiếp tục phình | Tốn token | Nội dung chi tiết hạ xuống references, hành động tất định hạ xuống scripts |
| Sản phẩm sinh ra trôi lệch | Gói phát hành không khớp nguồn | `generate_host_artifacts.py --check` |
| Đường dẫn có dấu trên Windows lỗi | Người dùng không chạy được | Mọi Python I/O mới dùng UTF-8, lệnh dùng `python -X utf8` |

---

## 16. Danh sách nghiệm thu

Khi hoàn thành cuối cùng phải thỏa:

- [ ] Không phá quy trình cài đặt Claude Code gốc.
- [ ] 8 Skill hiện có vẫn được phát hiện.
- [ ] `/webnovel-doctor` được giữ và vào đường tự kiểm tra nhiều host.
- [ ] Hooks hiện tại giữ định dạng wrapper của plugin-dev.
- [ ] `project-status`, `doctor`, `write-gate`, `projections` đều là cửa vào runtime dùng chung xuyên host.
- [ ] `status` vẫn giữ nghĩa báo cáo sức khỏe tổng quan cũ.
- [ ] Tên chuẩn Agent có tiền tố `webnovel-`, tên cũ có ánh xạ tương thích.
- [ ] Mỗi adapter có `support.md`, gồm ngày xác minh và liên kết tài liệu chính thức.
- [ ] Mỗi adapter có lệnh smoke hoặc lý do chặn rõ ràng.
- [ ] Bộ sinh tạo được sản phẩm cho host ngoài Claude.
- [ ] drift check phát hiện được sản phẩm sinh ra không khớp.
- [ ] package validator bao phủ adapter registry, support.md và trôi manifest.
- [ ] behavior eval bao phủ 8 Skill và ít nhất một quy trình viết tương thích ngoài Claude.
- [ ] README và release note nêu rõ mức hỗ trợ của từng host.

---

## 17. Kết luận ngắn

Cốt lõi của đợt thích ứng nhiều host này không phải "viết thêm một plugin nữa", mà là:

- Giữ được mốc nền runtime `v6.1.0` đã làm tốt.
- Tiếp tục duy trì Claude Code như host số một.
- Dùng adapter và bộ sinh để phơi bày cùng một bộ năng lực cho host khác.
- Dùng doctor, project-status, write-gate, projection log và eval để chứng minh nó thật sự dùng được.

Làm như vậy, khi mở rộng host về sau sẽ không đánh rã dự án lần nữa, cũng không để người dùng lạc giữa nhiều cửa vào trông giống nhau mà nghĩa khác nhau.
