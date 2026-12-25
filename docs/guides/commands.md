# Chi tiết lệnh

## Lệnh Skill (dùng trong Claude Code)

### `/webnovel-init`

Khởi tạo dự án tiểu thuyết, tạo cấu trúc thư mục, mẫu bộ thiết lập và tệp trạng thái.

Sản phẩm:

- `.webnovel/state.json` (trạng thái lúc chạy)
- `Thiết-lập/` (thế giới quan, hệ thống sức mạnh, hồ sơ nhân vật chính, thiết kế bàn tay vàng, thiết kế phản diện, v.v.)
- `Dàn-ý/Tổng-cương.md`, `Dàn-ý/Kế-hoạch-điểm-sảng.md`
- `.env.example` (mẫu cấu hình RAG)

### `/webnovel-plan [số quyển]`

Tạo quy hoạch cấp quyển và dàn ý chương.

```bash
/webnovel-plan 1
/webnovel-plan 2-3
```

### `/webnovel-write [số chương]`

Chạy trọn quy trình sáng tác một chương (`context-agent` research trước rồi lập phiếu nhiệm vụ viết → phác thảo chính văn theo phiếu → thẩm định → trau chuốt → ghi dữ liệu).

```bash
/webnovel-write 1
/webnovel-write 45
```

### `/webnovel-review [phạm vi]`

Thẩm định chất lượng nhiều chiều cho các chương đã có.

```bash
/webnovel-review 1-5
/webnovel-review 45
```

### `/webnovel-query [từ khóa]`

Tra cứu thông tin lúc chạy như nhân vật, phục bút, nhịp truyện, trạng thái.

```bash
/webnovel-query Tiêu Viêm
/webnovel-query phục bút
```

### `/webnovel-learn [nội dung]`

Rút ra mô thức viết dùng lại được từ phiên hiện tại hoặc từ lời người dùng, ghi vào trí nhớ dự án.

```bash
/webnovel-learn "Móc câu nguy cơ của chương này rất hiệu quả, treo nghi vấn tối đa"
```

Sản phẩm: `.webnovel/project_memory.json`

### `/webnovel-dashboard`

Mở bảng điều khiển trực quan chỉ đọc, xem trạng thái dự án, quan hệ thực thể, nội dung chương và dàn ý.

```bash
/webnovel-dashboard
```

Ghi chú:

- Mặc định chỉ đọc, không sửa tệp dự án
- Bản build frontend đã phát hành kèm plugin, không cần `npm build` trên máy

### `/webnovel-doctor [--chapter N] [--deep]`

Kiểm tra sức khỏe chỉ đọc cho dự án truyện mạng hiện tại: tệp cần có theo giai đoạn, JSON, SQLite, cấu hình RAG, phụ thuộc Python và bản build Dashboard, kèm ảnh hưởng và gợi ý sửa.

```bash
/webnovel-doctor
/webnovel-doctor --chapter 12
/webnovel-doctor --deep
```

Ghi chú:

- Không ghi vào dự án, không cài phụ thuộc, không khởi động dịch vụ
- Xét giai đoạn hiện tại của dự án trước, nên vừa init xong sẽ không bị báo lỗi oan như dự án đã hoàn chỉnh

## CLI thống nhất (dùng ở dòng lệnh)

Mọi lệnh CLI đều đi qua `webnovel.py`, theo dạng:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" <lệnh-con> [tham số]
```

### Trải nghiệm chạy thân thiện với tác giả

`/webnovel-init`, `/webnovel-plan`, `/webnovel-write` và `/webnovel-review` khi kết thúc đều in báo cáo cuối thống nhất. Báo cáo không đổ JSON gốc, traceback hay nhật ký lệnh dài, mà nêu trước một câu trạng thái tổng, rồi chia ba phần: tệp đã tạo và mức độ hoàn thành, vấn đề gặp phải và bước chậm bất thường, gợi ý bước tiếp theo.

Có bốn trạng thái tổng:

- **Đã hoàn thành**: sản phẩm mục tiêu và các kiểm tra then chốt đều đạt.
- **Hoàn thành một phần**: sản phẩm chính đã được giữ, nhưng có mục bỏ qua, mục tự xử lý hoặc việc chờ xác nhận.
- **Cần bạn xử lý**: hệ thống dừng ở vị trí an toàn, cần tác giả phân xử hướng sáng tác, chọn giữ/bỏ sự kiện, ghi đè tệp hoặc vấn đề blocking.
- **Chưa hoàn thành**: sản phẩm then chốt chưa tạo được một cách tin cậy, cần chạy lại hoặc tìm lỗi theo gợi ý trong báo cáo.

Trong quy trình dài chỉ hiện ít lời nhắc tiến độ, cho biết đang ở giai đoạn nào và sẽ tạo ra gì. Các thao tác lũy đẳng như tự chạy bù projection, emit lại hợp đồng còn thiếu sẽ không làm phiền tác giả, nhưng có mặt trong báo cáo cuối. Khi chạy lại cùng một lệnh chính, hệ thống ưu tiên kiểm tra điểm dừng tin cậy; bản đầu của tính năng tiếp tục từ điểm dừng tập trung vào `/webnovel-write`, cố gắng đi tiếp từ chỗ lỗi thay vì viết lại chính văn, thẩm định, commit hay bản sao lưu đã hoàn thành tin cậy.

## Mạch chính Story System

Nên chạy theo thứ tự sau:

1. Tạo hợp đồng

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-system "Huyền huyễn dòng từ hôn" --chapter 12 --persist --emit-runtime-contracts --format both
```

2. Commit chương

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" chapter-commit \
  --chapter 12 \
  --review-result ".webnovel/tmp/review_results.json" \
  --fulfillment-result ".webnovel/tmp/fulfillment_result.json" \
  --disambiguation-result ".webnovel/tmp/disambiguation_result.json" \
  --extraction-result ".webnovel/tmp/extraction_result.json"
```

3. Kiểm tra sức khỏe mạch chính

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" preflight --format json
```

Trong đó `.story-system/` là nguồn sự thật của mạch chính, `.webnovel/*` là projection/read-model.

### Lệnh con công cụ thường dùng

| Lệnh con | Mô tả |
|--------|------|
| `where` | In thư mục gốc dự án đang phân giải được |
| `preflight` | Kiểm tra môi trường CLI, đường dẫn script và thư mục gốc dự án có dùng được không |
| `project-status` | Xuất trạng thái ngắn cho máy đọc (phase, chương mục tiêu, bước tiếp theo), không chiếm chỗ của `status` cũ |
| `doctor` | Kiểm tra sức khỏe dự án theo giai đoạn (thư mục, tệp, DB, RAG, phụ thuộc, Dashboard) |
| `write-gate` | Kiểm tra ranh giới tự nhiên khi viết chương (`prewrite` / `precommit` / `postcommit`) |
| `projections` | Chạy bù hoặc phát lại projection từ commit đã có |
| `user-report` | Kết xuất báo cáo cuối thân thiện với tác giả, xuất được text/json |
| `run-ledger` | Ghi trạng thái các bước viết chương, hoặc tạo gợi ý tiếp tục `/webnovel-write` từ điểm dừng |
| `run-log` | Ghi nhật ký chạy đã khử dữ liệu nhạy cảm vào `.webnovel/logs/run_last.log` |
| `use <đường dẫn>` | Gắn dự án truyện dùng cho không gian làm việc hiện tại |
| `localize-project` | Chuyển dự án truyện tạo bằng bản tiếng Trung sang cấu trúc tiếng Việt; mặc định chỉ xem trước, thêm `--apply` để thực hiện (tự sao lưu trước) |

Ví dụ:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" user-report --stage write --chapter 12 --format text
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" run-ledger write-resume --chapter 12 --format text
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" run-log --event write_failed --payload-json "{\"chapter\":12,\"reason\":\"projection timeout\"}"
```

### Lệnh con của các module dữ liệu

| Lệnh con | Mô tả |
|--------|------|
| `index` | Quản lý chỉ mục (`process-chapter`, `stats`, v.v.) |
| `state` | Quản lý trạng thái |
| `rag` | Chỉ mục vector RAG (`index-chapter`, `stats`, v.v.) |
| `entity` | Liên kết thực thể |
| `context` | Quản lý ngữ cảnh |
| `style` | Lấy mẫu văn phong |
| `migrate` | Chuyển state.json → SQLite |

### Lệnh con vận hành

| Lệnh con | Mô tả |
|--------|------|
| `status` | Báo cáo sức khỏe sáng tác tổng quan (`--focus all` / `--focus urgency`), vẫn chuyển tiếp tới `status_reporter.py` |
| `update-state` | Cập nhật trạng thái thủ công |
| `backup` | Quản lý sao lưu |
| `archive` | Quản lý lưu trữ |
| `extract-context` | Trích ngữ cảnh chương (`--chapter N --format json`) |

### Lệnh con trí nhớ dài hạn

| Lệnh con | Mô tả |
|--------|------|
| `memory stats` | Xem tổng số và thống kê theo loại |
| `memory query` | Lọc truy vấn theo category/subject/status |
| `memory dump` | Xuất toàn bộ nội dung scratchpad |
| `memory conflicts` | Xem các mục active xung đột cùng khóa chính |
| `memory bootstrap` | Nạp bù trí nhớ dài hạn ban đầu từ index.db và summaries |
| `memory update` | Ghi ánh xạ thủ công cho kết quả của chương chỉ định |

Ví dụ:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" memory stats
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" memory query --category character_state --subject xiaoyan
```

### Lệnh con Story System

| Lệnh con | Mô tả |
|--------|------|
| `story-system "<thể loại>" --persist` | Ghi hợp đồng hạt giống (`MASTER_SETTING.json`, v.v.) |
| `story-system "<thể loại>" --emit-runtime-contracts --chapter N` | Tạo hợp đồng lúc chạy + kiểm tra trước khi viết |
| `chapter-commit --chapter N` | Nộp commit của chương (có thể kèm kết quả review/fulfillment/disambiguation/extraction) |
| `write-gate --chapter N --stage prewrite` | Trước khi viết: kiểm tra giai đoạn dự án, hợp đồng Story System và placeholder |
| `write-gate --chapter N --stage precommit` | Trước khi commit: kiểm tra chính văn và bốn loại commit artifacts |
| `write-gate --chapter N --stage postcommit` | Sau khi commit: kiểm tra trạng thái commit và projection |
| `projections retry --chapter N` | Chạy bù projection của một chương từ commit đã có |
| `projections replay --from-chapter A --to-chapter B` | Phát lại projection theo khoảng chương |
| `user-report --stage write --chapter N` | Tổng hợp sản phẩm, vấn đề và gợi ý bước tiếp theo của lần viết chương này |
| `run-ledger record-write-step --chapter N` | Ghi trạng thái, đầu vào/đầu ra, vấn đề và thời gian của các bước then chốt khi viết chương |
| `run-ledger write-resume --chapter N` | Đưa ra gợi ý tiếp tục dựa trên điểm dừng tin cậy, không tự ghi đè tệp |
| `run-log --event <name>` | Ghi nhật ký đã khử dữ liệu nhạy cảm, để tìm lỗi khi gặp sự cố không khôi phục được |
| `story-events --chapter N` | Truy vấn sự kiện của chương chỉ định |
| `story-events --health` | Kiểm tra sức khỏe chuỗi sự kiện |
| `memory-contract` | Quản lý hợp đồng trí nhớ |
| `review-pipeline --chapter N --review-results <file>` | Quy trình xử lý thẩm định |

Ví dụ:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-system "Huyền huyễn dòng từ hôn" --persist
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" chapter-commit --chapter 12 --review-result .webnovel/tmp/review.json
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-events --health
```

Sản phẩm:

- `story-system --persist` → `.story-system/MASTER_SETTING.json`
- `--emit-runtime-contracts` → `volumes/*.json` và `reviews/*.review.json`
- `chapter-commit` → `commits/*.commit.json`
- `story-events` → đọc `events/*.events.json` hoặc `index.db.story_events`
