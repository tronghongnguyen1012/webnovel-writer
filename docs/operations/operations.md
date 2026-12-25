# Cấu trúc dự án và vận hành

## Các tầng thư mục

## Quy ước vận hành

- `.story-system/`: nguồn sự thật của mạch chính
- `CHAPTER_COMMIT` đã accepted: cửa vào duy nhất của dữ kiện sau khi viết
- `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json`: projection/read-model
- `references/genre-profiles.md`：fallback-only
- `preflight` và `story_runtime` / `story-runtime/health` của dashboard là điểm quan sát đầu tiên

Hệ thống có 4 tầng thư mục, trước khi dùng cần hiểu khác biệt giữa chúng:

| Tầng | Mô tả | Ví dụ |
|------|------|------|
| `WORKSPACE_ROOT` | Thư mục gốc không gian làm việc của Claude Code | `D:\wk\novels` |
| `.claude/` | Cấu hình cấp không gian làm việc và con trỏ dự án | `D:\wk\novels\.claude\` |
| `PROJECT_ROOT` | Thư mục gốc dự án của một bộ truyện (do `/webnovel-init` tạo) | `D:\wk\novels\Phàm Nhân Tư Bản Luận` |
| `CLAUDE_PLUGIN_ROOT` | Thư mục đệm plugin (không nằm trong dự án, do Marketplace cài và quản lý) | Quản lý tự động |

### Thư mục không gian làm việc

```text
workspace-root/
├── .claude/
│   ├── .webnovel-current-project   # Trỏ tới gốc dự án truyện hiện tại
│   └── settings.json
├── Truyện A/                       # PROJECT_ROOT
├── Truyện B/
└── ...
```

Một không gian làm việc có thể chứa nhiều truyện, đổi truyện đang thao tác bằng con trỏ `.webnovel-current-project`.

### Thư mục dự án truyện (PROJECT_ROOT)

```text
project-root/
├── .webnovel/            # Dữ liệu lúc chạy
│   ├── state.json        # Trạng thái dự án
│   ├── index.db          # Chỉ mục SQLite (thực thể/quan hệ/dữ liệu chương)
│   ├── vectors.db        # Chỉ mục vector
│   ├── projection_log.jsonl # Nhật ký chạy projection
│   ├── summaries/        # Tóm tắt chương
│   ├── backups/          # Bản sao lưu tự động
│   └── archive/          # Lưu trữ
├── .story-system/        # Dữ liệu Story System
│   ├── MASTER_SETTING.json
│   ├── chapters/
│   ├── volumes/
│   ├── reviews/
│   ├── commits/
│   └── events/
├── Chính-văn/            # Các chương chính văn
├── Dàn-ý/                # Tổng cương và dàn ý quyển
├── Thiết-lập/            # Thế giới quan, nhân vật, hệ thống sức mạnh
└── Báo-cáo-thẩm-định/    # Kết quả thẩm định
```

### Thư mục plugin

Plugin cài trong thư mục đệm plugin của Claude, không nằm trong dự án truyện. Lúc chạy tham chiếu qua `CLAUDE_PLUGIN_ROOT`:

```text
${CLAUDE_PLUGIN_ROOT}/
├── skills/       # Định nghĩa 8 lệnh Skill
├── agents/       # Định nghĩa 4 Agent
├── scripts/      # Script Python và module dữ liệu
├── hooks/        # Hook phiên làm việc của Claude Code
├── references/   # Tài liệu tham khảo (hồ sơ thể loại, phân loại sức hút đọc tiếp, v.v.)
├── templates/    # Mẫu khởi tạo
├── evals/        # Bộ đánh giá hành vi
└── dashboard/    # Frontend bảng điều khiển trực quan
```

### Ánh xạ toàn cục cấp người dùng

Khi con trỏ không gian làm việc không dùng được, hệ thống tra ánh xạ workspace → project từ registry cấp người dùng:

```text
${CLAUDE_HOME:-~/.claude}/webnovel-writer/workspaces.json
```

## Lệnh vận hành thường dùng

### Kiểm tra môi trường trước

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${WORKSPACE_ROOT}" preflight
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${WORKSPACE_ROOT}" project-status --format summary
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${WORKSPACE_ROOT}" doctor --format text
```

`preflight` là kiểm tra nhanh, `project-status` cho trạng thái ngắn và bước tiếp theo, `doctor` là kiểm tra sức khỏe theo giai đoạn.

Các mục kiểm tra: đường dẫn script plugin / thư mục gốc dự án có phân giải được không / thư mục Skill có tồn tại không / tệp cần có theo giai đoạn / JSON / SQLite / cấu hình RAG / phụ thuộc Python / bản build Dashboard.

Nếu `story_runtime.mainline_ready=false`, nghĩa là dự án hiện tại vẫn đang ở legacy fallback hoặc mạch chính commit chưa đầy đủ.

### Cửa kiểm soát khi viết chương

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" write-gate --chapter 12 --stage prewrite --format text
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" write-gate --chapter 12 --stage precommit --format text
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" write-gate --chapter 12 --stage postcommit --format text
```

- `prewrite`: kiểm tra giai đoạn dự án, runtime contract, placeholder và các tệp cần có trước khi viết.
- `precommit`: kiểm tra chính văn và bốn loại sản phẩm nộp review / fulfillment / disambiguation / extraction.
- `postcommit`: kiểm tra trạng thái commit và projection.

### Dựng lại chỉ mục

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" index process-chapter --chapter 1
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" index stats
```

### Báo cáo sức khỏe

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" status -- --focus all
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" status -- --focus urgency
```

`status` giữ nghĩa là báo cáo sức khỏe sáng tác tổng quan; cần trạng thái ngắn cho máy đọc thì dùng `project-status`.

### Dựng lại vector

```bash
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" rag index-chapter --chapter 1
python "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" rag stats
```

### Chạy bù projection

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" projections retry --chapter 12 --format text
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" projections replay --from-chapter 1 --to-chapter 12 --format text
```

Chạy bù projection chỉ đọc dữ kiện từ `.story-system/commits/*.commit.json` đã có, rồi tạo lại các read-model như `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json`, `vectors.db`. Mỗi lần chạy sẽ ghi nối vào `.webnovel/projection_log.jsonl`.

### Báo cáo thân thiện với tác giả và khôi phục

Báo cáo cuối của các Skill chính dùng chung bốn trạng thái tổng: Đã hoàn thành, Hoàn thành một phần, Cần bạn xử lý, Chưa hoàn thành. Báo cáo chỉ đưa kết luận, sản phẩm, vấn đề và gợi ý bước tiếp theo mà tác giả cần biết; JSON nội bộ, traceback và nhật ký lệnh dài không hiển thị trực tiếp.

Bất thường được xử lý theo ba loại:

- **Đã tự xử lý**: vấn đề lũy đẳng, thử lại được, không đụng nội dung của tác giả, ví dụ projection retry thành công, thiếu runtime contract rồi tạo lại. Quy trình mặc định đi tiếp, nhưng báo cáo cuối phải nói rõ đã xử lý gì.
- **Cần xác nhận**: vấn đề ảnh hưởng hướng sáng tác, chọn giữ/bỏ sự kiện, có ghi đè tệp không hoặc ranh giới tiếp tục từ điểm dừng, ví dụ chính văn bị sửa tay, dàn ý chương cập nhật muộn hơn chính văn, chương này đã accepted mà lại viết tiếp. Hệ thống phải đưa 2-3 lựa chọn hữu hạn.
- **Phải xử lý**: vấn đề blocking khi thẩm định, thiếu sản phẩm then chốt, commit bị từ chối, chạy bù projection vẫn lỗi, v.v. Hệ thống dừng ở vị trí an toàn, báo cáo nêu phần đã xong, chỗ kẹt và gợi ý khôi phục.

`/webnovel-write` ghi lại điểm dừng khi viết chương, để lúc chạy lại biết phần nào đã hoàn thành tin cậy:

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" run-ledger write-resume --chapter 12 --format text
```

Gợi ý điểm dừng chỉ để phán đoán và nhắc, không tự ghi đè tệp. Cứ liên quan tới chính văn tác giả đã sửa tay, có dùng tiếp chính văn cũ không, có làm lại accepted commit không, thì đều phải hỏi trước.

Sự cố không khôi phục được sẽ nhắc xem:

```text
.webnovel/logs/run_last.log
```

Nhật ký này giữ chi tiết kỹ thuật đã khử dữ liệu nhạy cảm của lần chạy gần nhất, để tiện tìm lỗi. Khi ghi, hệ thống che các trường và giá trị nhạy cảm thường gặp, gồm `api_key`, `secret`, `token`, `authorization`, `password`, `passwd`, `credential` và các đoạn khóa viết liền dạng `KEY=value`. Nhật ký vẫn có thể chứa đường dẫn tệp và ngữ cảnh lỗi, nên trước khi gửi issue hãy tự lướt qua một lượt.

### Kiểm thử

```bash
pwsh "${CLAUDE_PLUGIN_ROOT}/scripts/run_tests.ps1" -Mode smoke
pwsh "${CLAUDE_PLUGIN_ROOT}/scripts/run_tests.ps1" -Mode full
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/run_behavior_evals.py" --format text
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/validate_plugin_package.py" --format text
```

`run_behavior_evals.py` là kiểm tra nhanh hợp đồng hành vi; `validate_plugin_package.py` theo cách của plugin-dev để kiểm tra manifest, frontmatter của Skill / Agent, hooks wrapper, phiên bản trong README và tính di động của đường dẫn.

### Bật tắt hook

Hook cấp plugin mặc định rất nhẹ:

- `SessionStart`: chỉ chạy `project-status --format summary`, không ghi tệp, không khởi động dịch vụ.
- `PreToolUse`: chốt chặn cuối đối với việc ghi trực tiếp tệp mạch chính / read-model và các lệnh nguy hiểm đi vòng qua runtime.

Khi cần tắt tạm, đặt biến môi trường:

```bash
WEBNOVEL_DISABLE_SESSION_STATUS_HOOK=1
WEBNOVEL_DISABLE_RUNTIME_GUARD_HOOK=1
```

## Vận hành Story System

### Kiểm tra sức khỏe

```bash
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py" --project-root "${PROJECT_ROOT}" story-events --health
```

Các trường trả về: `sqlite_rows` / `event_files` / `ok`

Cần chú ý:

- `.story-system/commits/chapter_XXX.commit.json` có tồn tại và là accepted không
- `projection_status` có toàn bộ là `done` / `skipped` không
- `.story-system/events/` có đọc được không
- Bảng `story_events` trong `index.db` có truy vấn được không
- `override_contracts` có thống kê được `amend_proposal` không

### Sao lưu

Khi sao lưu liên quan tới Story System, ít nhất phải sao lưu cùng lúc các mục sau:

```text
.story-system/
.webnovel/index.db
```

Nếu cần truy ngược ở cấp chương, nên sao lưu kèm cả `.webnovel/summaries/`.
