# Kiểm tra Phase 0: Năng lực công cụ và tên đăng ký của plugin (2026-06-06)

> Kiểm tra chỉ đọc. Tệp này chỉ "ghi bằng chứng", không sửa tệp skill / agent / plugin.json / test nào.
> Mục đích: cung cấp mốc chạy đáng tin cho `context-minimal-writing-flow-plan`, rà lại các giả định trong kế hoạch về
> tên đăng ký `webnovel-writer:<agent>`, frontmatter của agent/skill, và các kết luận về hành vi công cụ chính thức mà kế hoạch dựa vào.
>
> Thư mục làm việc (gốc git repo = worktree): `D:/wk/novel skill/webnovel-writer/.worktrees/context-minimal-flow`
> Thư mục plugin (lồng bên trong): thư mục con `webnovel-writer/` dưới gốc repo.

---

## 1. Phiên bản Claude Code và môi trường

| Mục | Giá trị | Bằng chứng |
|----|----|------|
| Host | Claude Code (cố định, host mục tiêu duy nhất của plugin) | — |
| `claude --version` | `2.1.161 (Claude Code)` | Bash chạy trực tiếp thành công (không phải "subagent không dùng được") |
| Nền tảng | Windows (win32), PowerShell + Bash đều dùng được | Mô tả môi trường |
| Bên thực thi kiểm tra này | subagent (Task 1); `claude --version` trên máy trả về bình thường | — |

Kết luận: phiên bản/môi trường đều xác nhận được, không có bản ghi hạ cấp.

---

## 2. Đăng ký plugin (tên thật)

### 2.1 plugin.json

Tệp: `webnovel-writer/.claude-plugin/plugin.json` (toàn văn 18 dòng).

```json
{
  "name": "webnovel-writer",
  "version": "6.1.0",
  "description": "Hệ thống sáng tác truyện mạng dài kỳ (skills + agents + data chain + RAG)",
  "author": { "name": "lingfengQAQ" },
  "homepage": "https://github.com/lingfengQAQ/webnovel-writer",
  "repository": "https://github.com/lingfengQAQ/webnovel-writer",
  "license": "GPL-3.0",
  "keywords": ["webnovel", "claude-code", "skills", "agents", "rag"]
}
```

- Tên plugin (nguồn của tiền tố namespace): **`webnovel-writer`**.
- manifest **không có** mảng đường dẫn `agents` / `skills` / `commands` tường minh.
  → Vì vậy agents và skills **đều đi theo auto-discovery theo quy ước**:
  - `plugin-structure/SKILL.md:11` chính thức — "automatic component discovery";
  - Cùng tệp dòng 28-32: `agents/` (tệp `.md`) và `skills/` (thư mục con, mỗi cái có `SKILL.md`).
  - `skill-development/SKILL.md:271-273` chính thức — "Claude Code automatically discovers skills: Scans `skills/` directory; Finds subdirectories containing `SKILL.md`".

### 2.2 Tên agent thật trên đĩa (4 cái)

Mỗi agent là một tệp `.md` duy nhất, `name:` trong frontmatter khớp tên tệp (bỏ `.md`):

| Tệp | frontmatter `name:` (dòng 2) | Khớp? |
|------|---------------------------|--------|
| `webnovel-writer/agents/context-agent.md` | `context-agent` | ✅ |
| `webnovel-writer/agents/data-agent.md` | `data-agent` | ✅ |
| `webnovel-writer/agents/deconstruction-agent.md` | `deconstruction-agent` | ✅ |
| `webnovel-writer/agents/reviewer.md` | `reviewer` | ✅ |

Ngoài ra có `webnovel-writer/agents/evals/` (gồm `evals.json` + `files/`) — không phải định nghĩa agent, mà là fixture đánh giá, auto-discovery không coi nó là agent (không phải `.md` ở tầng trên cùng). Không có thư mục `agents/references/`.

### 2.3 Tên skill thật trên đĩa (8 cái)

Mỗi skill là thư mục con có `SKILL.md`, `name:` trong frontmatter (đều ở dòng 2) khớp tên thư mục:

| Thư mục | frontmatter `name:` | Khớp? |
|------|--------------------|--------|
| `skills/webnovel-write/` | `webnovel-write` | ✅ |
| `skills/webnovel-init/` | `webnovel-init` | ✅ |
| `skills/webnovel-plan/` | `webnovel-plan` | ✅ |
| `skills/webnovel-review/` | `webnovel-review` | ✅ |
| `skills/webnovel-query/` | `webnovel-query` | ✅ |
| `skills/webnovel-learn/` | `webnovel-learn` | ✅ |
| `skills/webnovel-dashboard/` | `webnovel-dashboard` | ✅ |
| `skills/webnovel-doctor/` | `webnovel-doctor` | ✅ |

(Tiền tố đường dẫn lược bỏ `webnovel-writer/`.)

### 2.4 Rà tên đăng ký ↔ tên được kế hoạch dùng (then chốt)

Kế hoạch `docs/architecture/context-minimal-writing-flow-plan-2026-06-05.md` ở nhiều chỗ dùng dạng
`webnovel-writer:<agent>` để gọi 4 agent, ví dụ:

- L181 `Phải gọi webnovel-writer:context-agent`
- L195 `... webnovel-writer:reviewer`
- L228 `... webnovel-writer:data-agent`
- L97 `... webnovel-writer:deconstruction-agent`
- L463/L698/L713/L728 `Use the Agent tool to run webnovel-writer:context-agent`, v.v.
- L430 cảnh báo có sẵn trong kế hoạch: "Tên đăng ký thật của plugin scoped agent phải rà lại ở Phase 0" (chính là mục này).

Kết luận rà soát:

- **Tên agent trên đĩa = `context-agent` / `data-agent` / `deconstruction-agent` / `reviewer`**,
  khớp hoàn toàn phần sau dấu hai chấm trong kế hoạch, **không sai tên**.
- Về tiền tố: nguyên văn "Namespacing" của `agent-development/SKILL.md:281-285` chính thức:
  - 「Agents are namespaced automatically: Single plugin: `agent-name`; With subdirectories: `plugin:subdir:agent-name`」。
  - Tức tài liệu chính thức ghi định danh agent của "một plugin, không thư mục con" là **tên trần `agent-name`**, dành dạng có tiền tố cho tình huống "có thư mục con" (`plugin:subdir:agent`).
  - Bằng chứng phụ phía lệnh: `command-development` và `plugin-features-reference.md:30` cho thấy thành phần plugin trong `/help` có nhãn `(plugin:plugin-name)`, nghĩa là "tên plugin:tên thành phần" là dạng giới hạn thật nhìn thấy được trong tình huống marketplace.
  - ⚠️ **Rủi ro nhẹ (dạng đặt tên, không phải sai tên)**: mẫu mà tài liệu agent-development chính thức đưa ra cho "một plugin không thư mục con" là `agent-name` trần, không liệt kê `plugin:agent` (không subdir) là dạng canonical. Kế hoạch thống nhất dùng cách viết **có tiền tố plugin, không subdir** như `webnovel-writer:context-agent` là hợp lý và tường minh hơn (khử nhập nhằng khi nhiều plugin cùng tồn tại), nhưng tài liệu chính thức **chưa viết dạng này thành mẫu chuẩn cho một plugin**.
  - Đề nghị: khi Phase 1 nối dây thật, lấy **đo thật lúc chạy** làm chuẩn (công cụ `Agent`/Task có phân giải được `webnovel-writer:context-agent` tới agent đó không); nếu đo thấy chỉ tên trần `context-agent` mới phân giải được còn có tiền tố thì lỗi, sửa kế hoạch theo tên trần. Lần kiểm tra này không chạy thật được công cụ Agent trong subagent để kết luận, nên ghi "chờ kiểm chứng lúc chạy".

---

## 3. Kiểm tra frontmatter của Agent (4 cái)

Chép lại từng frontmatter (số dòng theo từng tệp; khối frontmatter của cả 4 agent đều ở dòng 1-7):

| agent | name | description (trích) | model | color | tools |
|-------|------|------------------|-------|-------|-------|
| context-agent | `context-agent` | Research trước khi viết, xuất phiếu nhiệm vụ viết. | `inherit` | `blue` | `Read, Grep, Bash` |
| data-agent | `data-agent` | Trích xuất dữ kiện từ chính văn, tạo commit artifacts. | `inherit` | `green` | `Read, Write, Bash` |
| deconstruction-agent | `deconstruction-agent` | Agent con phân tích sách tham khảo cho /webnovel-init... | `inherit` | `purple` | `Read, Grep, Bash` |
| reviewer | `reviewer` | Agent thẩm định thống nhất. Kiểm tra từng chiều... | `inherit` | `yellow` | `Read, Grep, Bash` |

Đối chiếu quy tắc agent-development:

- **Một tệp `.md` duy nhất**: ✅ đều thỏa.
- **Trường bắt buộc name/description/model/color**: ✅ cả 4 đủ.
  - `model: inherit` đúng khuyến nghị chính thức (`agent-development/SKILL.md:100,105`).
  - Giá trị `color`: `blue/green/purple/yellow`. ⚠️ Màu hợp lệ mà `agent-development/SKILL.md:111` chính thức liệt kê là
    `blue, cyan, green, yellow, magenta, red`, **không có `purple`**. `color: purple` của `deconstruction-agent`
    không nằm trong bảng liệt kê chính thức (nên là `magenta`). Thuộc **lệch chuẩn nhẹ**, không ảnh hưởng chức năng/đăng ký (color chỉ tô màu UI).
- **Tập `tools` tối thiểu**: ✅ đều là tập nhỏ 3 công cụ (least privilege, đúng `SKILL.md:134`).
- **FLAG: `tools` có chứa `Agent` hoặc `AskUserQuestion`?** → ❌ **đều không có**.
  tools của 4 agent chỉ là tổ hợp `{Read, Grep/Write, Bash}`, **không cái nào** có `Agent`/`AskUserQuestion`/`Task`.
  → Khớp với kế hoạch "subagent không được dùng `Agent`/`AskUserQuestion`", **không vi phạm**.
- **FLAG: thiếu trường frontmatter bắt buộc?** → Không. 4 agent đủ trường.
- **FLAG: phụ thuộc `agents/references/*` bên ngoài làm sổ tay ẩn?** → Không. Thư mục `agents/references/` không tồn tại;
  nội dung 4 agent không trích dẫn `agents/references/...`. (Lưu ý: nội dung có trích nhiều lệnh con `${SCRIPTS_DIR}/webnovel.py`,
  đó là lời gọi script lúc chạy, không phải "tệp manual ẩn".)
- **Trường frontmatter `skills:`?** → 4 agent **đều không** có trường `skills:` (Grep `^(name|skills):` chỉ trúng
  `name:`). Tức hiện chưa agent nào nạp trước nội dung Skill.

---

## 4. Kiểm tra frontmatter của Skill (8 cái)

Chép lại từng mục (số dòng của `name`/`allowed-tools` xem dưới; `name:` của mọi skill đều ở dòng 2):

| skill | name | description kiểu kích hoạt | allowed-tools |
|-------|------|-------------------|---------------|
| webnovel-write | `webnovel-write` | Tạo ra chương có thể xuất bản, chạy đủ ngữ cảnh→phác thảo→thẩm định→trau chuốt→commit→sao lưu. | `Read Write Edit Grep Bash Agent AskUserQuestion` |
| webnovel-init | `webnovel-init` | Khởi tạo sâu dự án truyện mạng. Tương tác thu thập theo giai đoạn... | `Read Write Edit Grep Bash Agent AskUserQuestion WebSearch WebFetch` |
| webnovel-plan | `webnovel-plan` | Từ tổng cương tạo dàn ý quyển, dòng thời gian và dàn ý chương... | `Read Write Edit Bash AskUserQuestion` |
| webnovel-review | `webnovel-review` | Dùng Agent thẩm định để đánh giá chất lượng chương... | `Read Grep Write Edit Bash Agent AskUserQuestion` |
| webnovel-query | `webnovel-query` | Truy vấn thiết lập, nhân vật, hệ thống sức mạnh, thế lực, phục bút... của dự án | `Read Grep Bash` |
| webnovel-learn | `webnovel-learn` | Rút mô thức thành công từ phiên hiện tại và ghi vào project_memory.json | `Read Bash` |
| webnovel-dashboard | `webnovel-dashboard` | Khởi động bảng quản lý truyện chỉ đọc... | `Bash Read` |
| webnovel-doctor | `webnovel-doctor` | This skill should be used when the user asks to "/webnovel-doctor", "kiểm tra môi trường dự án"... | `Read Bash` |

Đối chiếu quy tắc skill-development:

- **Cấu trúc thư mục + SKILL.md**: ✅ cả 8 thư mục đều có `SKILL.md` (đã `test -f` từng cái).
- **frontmatter có `name` + `description` kiểu kích hoạt**: ✅ đều có `name` + `description`.
  - Chính thức chỉ bắt buộc `name` + `description` (`skill-development/SKILL.md:33-34`).
  - Cách nói kích hoạt: 7 cái dùng cụm kích hoạt theo hành động/tình huống bằng ngôn ngữ của tác giả (kế hoạch ưu tiên cách này), `webnovel-doctor` dùng mẫu tiếng Anh chính thức
    "This skill should be used when…" và nhúng từ kích hoạt bản địa vào trong — cả hai loại đều thỏa yêu cầu "kích hoạt cụ thể".
  - `webnovel-doctor` còn có `version: 0.1.0` (trường thêm, vô hại).
- **`allowed-tools` có tồn tại không và giá trị**: ✅ **cả 8 skill đều khai báo `allowed-tools`** (giá trị xem bảng trên).
  - `allowed-tools` của 4 skill điều phối (write/init/plan/review) có **`Agent`** (write/init/review)
    và **`AskUserQuestion`** (write/init/plan/review) — đây là bộ công cụ mà **tầng skill trên cùng / tầng lệnh** dùng để "phê duyệt trước" việc điều phối agent con
    và hỏi người dùng, **không phải tools của subagent**. Khớp với phân vai của kế hoạch (điều phối ở tầng skill, thực thi ở tầng agent).
  - `allowed-tools` của skill chỉ đọc (query/learn/dashboard/doctor) thu về `Read/Bash(/Grep)`, không có `Agent`/`AskUserQuestion`.

> Ghi chú: toàn bộ `skill-development/SKILL.md` chính thức **không xuất hiện** tên trường `allowed-tools` (chỉ bắt buộc `name`+`description`).
> Vì vậy ngữ nghĩa "`allowed-tools` là phê duyệt trước chứ không phải giới hạn" **không chứng thực trực tiếp được từ tài liệu skill chính thức trên máy**, xem §5.

---

## 5. Các kết luận về hành vi công cụ chính thức mà kế hoạch dựa vào (mốc chạy)

Nguồn đối chiếu chéo (đường dẫn thật đã dùng):
**`C:/Users/lcy/.claude/plugins/marketplaces/claude-plugins-official/plugins/plugin-dev/skills/`**
(Đường dẫn primary tồn tại; fallback `.tmp/plugin-dev-official/...` **không tồn tại**, không dùng.)
Ba skill được đối chiếu: `agent-development/`, `skill-development/`, `plugin-structure/` (gồm `references/`, `examples/` của chúng).

Từng kết luận và khả năng chứng thực trên máy:

| # | Kết luận kế hoạch dựa vào | Tài liệu chính thức trên máy chứng thực được? | Bằng chứng / ghi chú |
|---|----------------|---------------------|-------------|
| (a) | **subagent không sinh được subagent khác** | ❌ Không tìm thấy | Grep `spawn / another (sub)?agent / nested / recursi` trên toàn cây plugin-dev chỉ trúng "spawn" của tiến trình MCP, **không có điều khoản cấm lồng subagent**. → **"Kế hoạch khẳng định, trên máy chưa chứng thực"**. (Bằng chứng phụ tương thích: `command-development/SKILL.md:720` "Claude uses **Task tool** to launch agent" — khởi chạy agent là hành động của tầng trên/phía lệnh; tài liệu chính thức không có ví dụ nào về subagent tự gọi tiếp Task, nhưng "không đưa ra" ≠ "cấm rõ ràng".) |
| (b) | **`Agent` / `AskUserQuestion` không làm tools của subagent** | ⚠️ Một phần (gián tiếp) | Tài liệu `tools` của agent chính thức (`agent-development/SKILL.md:122-140`) đưa các "bộ tool thường dùng" đều là `Read/Write/Grep/Glob/Bash`, **không bao giờ** liệt kê `Agent`/`AskUserQuestion` vào `tools` của agent. Chỗ `AskUserQuestion` xuất hiện đều ở `allowed-tools` của **tầng lệnh/skill** (`plugin-dev/commands/create-plugin.md:12`, `plugin-settings/examples/create-settings-command.md:3`), không ở frontmatter agent nào. → **Thông lệ chính thức ủng hộ** kết luận này, nhưng **không có câu "cấm" rõ ràng nào**. Ghi là "thông lệ chính thức ủng hộ, không có lệnh cấm bằng văn bản". 4 agent của repo này đo thật cũng không cái nào có `Agent`/`AskUserQuestion` (§3). |
| (c) | **`tools` / `disallowedTools` khống chế ranh giới công cụ của subagent** | ⚠️ Một nửa | `tools` khống chế ranh giới: ✅ có văn bản — `agent-development/SKILL.md:124` "Restrict agent to specific tools", `:132` "If omitted, agent has access to all tools", `:134` least-privilege. `disallowedTools`: ❌ **Grep toàn cây plugin-dev không trúng gì**. → Phần `tools` "trên máy đã chứng thực"; phần `disallowedTools` "kế hoạch khẳng định, trên máy chưa chứng thực". |
| (d) | **frontmatter `skills:` của agent sẽ nạp trước toàn bộ nội dung Skill vào subagent** | ❌ Không tìm thấy | Tài liệu frontmatter agent chính thức chỉ liệt kê `name/description/model/color/tools` (đoạn `SKILL.md:122` + bảng `:340-342`), **không có giải thích trường `skills:`**; Grep toàn cây `skills:` (ngữ cảnh agent) không trúng. → **"Kế hoạch khẳng định, trên máy chưa chứng thực"**. Hiện repo này cũng không agent nào dùng trường đó (§3), nên dù đúng cũng là năng lực "về sau mới dùng". |
| (e) | **`allowed-tools` của Skill là phê duyệt trước, không phải giới hạn** | ❌ Không tìm thấy | Toàn bộ `skill-development/SKILL.md` **không có** chữ `allowed-tools`; chính thức chỉ dùng `allowed-tools` trong frontmatter của **lệnh** (ví dụ `command-development` / `plugin-settings`). Ngữ nghĩa "phê duyệt trước/không phải giới hạn" **không có định nghĩa trực tiếp** trong tài liệu chính thức trên máy. → **"Kế hoạch khẳng định, trên máy chưa chứng thực"**. (Lưu ý: theo kinh nghiệm, `allowed-tools` của skill/command đúng là phê duyệt trước, nhưng lần kiểm tra này theo yêu cầu không dựa trí nhớ để bịa trích dẫn, chỉ căn cứ tài liệu trên máy mà kết luận "chưa chứng thực".) |

Bổ sung các sự thật đăng ký/điều phối đã chứng thực (chống lưng cho việc nối dây của kế hoạch):

- Tự phát hiện: agents quét `agents/*.md`, skills quét `skills/*/SKILL.md` (`plugin-structure/SKILL.md:11,28-32`; `skill-development/SKILL.md:271-273`). ✅
- Namespace của agent: một plugin dùng tên trần `agent-name`, có thư mục con thì `plugin:subdir:agent-name` (`agent-development/SKILL.md:283-285`). ✅
- Tầng trên dùng **công cụ Task** để khởi chạy agent (`command-development/SKILL.md:720`). ✅

---

## 6. Kết luận / danh sách rủi ro

### Phần khớp giả định của kế hoạch (không gây chặn)

1. Tên trên đĩa của 4 agent (`context-agent` / `data-agent` / `deconstruction-agent` / `reviewer`) **khớp hoàn toàn** phần sau dấu hai chấm
   trong cách gọi `webnovel-writer:<agent>` của kế hoạch, không sai tên, không thiếu.
2. Tên thư mục 8 skill khớp `name:` của chúng, cấu trúc hợp chuẩn (thư mục + SKILL.md, name + description kiểu kích hoạt).
3. **Không agent nào có `tools` chứa `Agent` / `AskUserQuestion` / `Task`** → lằn ranh đỏ "subagent không giữ công cụ điều phối" của kế hoạch
   **đã tự nhiên được thỏa** ở hiện trạng, không cần sửa trước.
4. Không agent nào thiếu trường frontmatter bắt buộc; không agent nào dựa vào sổ tay ẩn `agents/references/*` (thư mục này không tồn tại).
5. Không agent nào dùng trường nạp trước `skills:` (tức dù (d) có đúng cũng không xung đột hiện trạng).
6. Cả 8 skill đều khai báo `allowed-tools`, và phân công điều phối/chỉ đọc khớp với phân vai của kế hoạch.

### Điểm rủi ro có thể lay động giả định của kế hoạch (cần xử lý / đo thật về sau)

- **R1 (dạng đặt tên, chờ kiểm chứng lúc chạy)**: tài liệu agent-development chính thức ghi định danh canonical của agent "một plugin không thư mục con" là
  **`agent-name` trần**, không liệt kê `plugin:agent` (không subdir) là mẫu chuẩn. Kế hoạch thống nhất dùng cách viết có tiền tố
  như `webnovel-writer:context-agent`. **Bản thân cái tên không sai**, nhưng dạng có tiền tố có được công cụ Agent/Task phân giải không thì Phase 1 phải **đo thật lúc chạy** để xác nhận;
  nếu đo thấy chỉ tên trần phân giải được thì sửa kế hoạch về tên trần. Lần kiểm tra này (trong subagent) không chạy thật công cụ Agent để kết luận được.
- **R2 (hành vi công cụ, trên máy chưa chứng thực — xem §5)**: ba điều kế hoạch dựa vào là (a) subagent không mở tiếp subagent, (d) `skills:` của agent nạp trước toàn bộ
  Skill, (e) `allowed-tools` của skill là phê duyệt trước — trong tài liệu plugin-dev chính thức trên máy **không tìm được nguồn**; `disallowedTools`
  của (c), "cấm rõ ràng" của (b) cũng **không có nguồn**. Những điều này phải coi là **"kế hoạch khẳng định, trên máy chưa chứng thực"**:
  kế hoạch thiết kế theo đó thì không sao, nhưng mọi thay đổi then chốt kiểu "dùng nạp trước `skills:` thay khối văn bản reference lớn", "dựa vào subagent phân phối dây chuyền"
  phải **đo thật** bằng ví dụ nhỏ trong lúc hiện thực, không chỉ dựa vào tài liệu chính thức.
- **R3 (lệch chuẩn nhẹ, không gây chặn)**: `color: purple` của `deconstruction-agent` không nằm trong bảng màu hợp lệ chính thức
  (`blue/cyan/green/yellow/magenta/red`). Chỉ tô màu UI, không ảnh hưởng chức năng; muốn hợp chuẩn nghiêm ngặt thì đổi thành `magenta`.
  Lần kiểm tra này chỉ đọc, không sửa.

### Tổng quan trong một câu

Hiện trạng tên đăng ký và frontmatter **khớp cao với kế hoạch, không sai tên, không vi phạm `Agent`/`AskUserQuestion`**; việc duy nhất cần làm trong lúc hiện thực là
**đo thật lúc chạy dạng tiền tố `webnovel-writer:<agent>` của R1** và **đo thật để chốt mấy hành vi công cụ "trên máy chưa chứng thực" của R2**.
