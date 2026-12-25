# Plugin Best Practices Deep Review

Đối tượng thẩm định: thư mục nguồn plugin Claude Code `webnovel-writer/`  
Ngày thẩm định: 2026-06-03  
Hiệu chỉnh sau khi hoàn tác: 2026-06-04

## Kết luận hiện tại

**Mức độ phù hợp với thực hành tốt nhất: khá cao.**

Nền tảng kỹ thuật, cấu trúc thư mục, đồng bộ phiên bản, độ phủ kiểm thử và cách đóng gói source của plugin đều khá chắc chắn; nhưng theo tiêu chuẩn siêu dữ liệu agent/skill nghiêm ngặt của `plugin-dev` chính thức từ Anthropic thì vẫn còn vài khoảng cách không gây chặn.

Báo cáo này đã sửa theo kết quả hoàn tác ngày 2026-06-04: mô tả kích hoạt agent bằng tiếng Anh, mục nhỏ `When to invoke`, và việc đổi màu `deconstruction-agent` sang `magenta` mà Codex tự thêm trước đó đều đã rút lại.

## Đã hoàn thành/đã xác minh

- `.claude-plugin/plugin.json` tồn tại và đọc được manifest.
- Kiểm tra đồng bộ phiên bản đạt: `Versions are in sync: 6.0.0`.
- Test prompt integrity đạt.
- Toàn bộ pytest đạt.
- Thư mục con source của plugin đã có `README.md` và `LICENSE`.
- Mô hình thu thập thông tin khởi tạo của `webnovel-init` đã chuyển xuống `references/init-collection-schema.md`.
- Ví dụ nút có cấu trúc của `webnovel-plan` đã chuyển xuống `references/outlining/chapter-planning.md`.
- `webnovel-query/references/system-data-flow.md` đã gắn nhãn legacy, và sửa các mô tả lệch cũ về `/webnovel-resume` và "6 Agent chạy song song".
- `docs/superpowers/` đã lưu trữ vào `docs/archive/superpowers/`, liên kết ở các cửa đang dùng đã sửa.
- Các ảnh chụp lịch sử của `docs/architecture/` đã lưu trữ vào `docs/archive/architecture/`, liên kết ở các cửa đang dùng đã sửa.

## Ghi chú về việc hoàn tác

Đã rút lại các thay đổi Codex tự thêm sau đây:

- Mô tả kích hoạt tiếng Anh `Use this agent when...` của 4 agent.
- Mục nhỏ tình huống `## When to invoke` ở đầu nội dung của 4 agent.
- `color: magenta` của `deconstruction-agent`, đã trả về `color: purple`.

Trạng thái frontmatter agent hiện tại:

- `context-agent`: description ngắn bằng tiếng Trung (bản gốc), `model: inherit`, `color: blue`
- `data-agent`: description ngắn bằng tiếng Trung (bản gốc), `model: inherit`, `color: green`
- `deconstruction-agent`: description tiếng Trung (bản gốc), `model: inherit`, `color: purple`
- `reviewer`: description tiếng Trung (bản gốc), `model: inherit`, `color: yellow`

## Khoảng cách còn lại so với thực hành tốt nhất

### Agent metadata

Tài liệu `agent-development` chính thức khuyên description của agent dùng câu kích hoạt rõ ràng hơn, và nêu tình huống kích hoạt trong nội dung. Hiện đã hoàn tác theo yêu cầu về trạng thái của cuộc hội thoại Claude ban đầu, nên vẫn còn:

- description hơi ngắn hoặc thiên về thuật ngữ nội bộ.
- Không có tình huống `When to invoke`.
- Màu `purple` của `deconstruction-agent` không nằm trong các màu mà `validate-agent.sh` chính thức liệt kê; script chính thức liệt kê `blue`, `cyan`, `green`, `yellow`, `magenta`, `red`.

Đây không phải mục gây chặn lúc chạy, nhưng nếu sau này muốn qua validator chính thức ở mức nghiêm ngặt thì cần xác nhận riêng có chấp nhận loại thay đổi metadata này không.

### Cross-platform shell assumptions

Nhiều SKILL.md vẫn có đoạn lệnh kiểu Bash, ví dụ `export`, `${VAR}`, `cat`, `for ch in $(seq ...)`. Nên ghi trong README hoặc tài liệu operations rằng các đoạn này giả định chạy trong Claude Code Bash tool hoặc shell tương thích.

### Kiểm chứng nạp trên máy thật

Kiểm chứng ở cấp tệp và cấp test đã đạt, nhưng chưa chạy quy trình enable/load plugin Claude Code thật trong một thư mục sạch.

## Ghi nhận kiểm chứng

```powershell
python -X utf8 webnovel-writer\scripts\sync_plugin_version.py --check --expected-version 6.0.0
$env:PYTHONUTF8='1'; python -m pytest webnovel-writer\scripts\data_modules\tests\test_prompt_integrity.py -q --no-cov
$env:PYTHONUTF8='1'; python -m pytest -q --no-cov
```

Kết quả:

- Đồng bộ phiên bản: đạt
- prompt integrity: đạt
- Toàn bộ pytest: đạt

## Final Assessment

Trạng thái hiện tại đã xong mạch chính hoàn thiện B/C mà phiên Claude ban đầu đề ra, và giữ siêu dữ liệu agent sau khi hoàn tác. Nếu mục tiêu bước tiếp theo là "qua validator chính thức nghiêm ngặt", cần người dùng đồng ý rõ ràng rồi mới chỉnh description, tình huống kích hoạt của agent và màu của `deconstruction-agent`.
