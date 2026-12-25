# Story System Phase 4

## Mục tiêu

Phase 4 nâng `accepted_events` của Phase 3 thành mạch chính sự kiện chính thức, đồng thời mở rộng
`override_contracts` thành override ledger thống nhất.

Giai đoạn này thêm hai chuỗi ổn định:

1. `CHAPTER_COMMIT.accepted_events -> .story-system/events/*.events.json`
2. `world_rule_broken -> amend_proposal -> override_contracts`

## Sản phẩm

Sau khi chạy sẽ có các tệp hoặc bảng cốt lõi này:

- `.story-system/events/chapter_XXX.events.json`
- `.webnovel/index.db.story_events`
- `.webnovel/index.db.override_contracts.record_type=*`

`story_events` là bản gương kiểm toán canonical, `override_contracts` tiếp tục giữ chuỗi
Override Contract / nợ cũ, đồng thời thêm:

- `soft_deviation`
- `contract_override`
- `amend_proposal`

## Quan hệ thực thi

```text
review / fulfillment / disambiguation / extraction
                │
                ▼
         CHAPTER_COMMIT.accepted
                │
                ├── apply_projections()
                │     ├── state/index/summary/memory
                │     └── EventProjectionRouter quyết định kích hoạt writer nào
                │
                ├── EventLogStore.write_events()
                │     ├── tệp JSON
                │     └── bản gương SQLite story_events
                │
                └── AmendProposalTrigger.check()
                      └── persist_amend_proposals() -> override_contracts
```

## CLI

Cửa vào thống nhất vẫn là `webnovel.py`:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-system "Huyền huyễn dòng từ hôn" --persist
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-system "Huyền huyễn dòng từ hôn" --emit-runtime-contracts --chapter 12
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" chapter-commit --chapter 12 --review-result .webnovel/tmp/review.json --fulfillment-result .webnovel/tmp/fulfillment.json --disambiguation-result .webnovel/tmp/disambiguation.json --extraction-result .webnovel/tmp/extraction.json
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-events --chapter 12
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" story-events --health
```

## Kiểm tra vận hành tối thiểu

- Sau `story-system --persist` phải có `MASTER_SETTING.json`
- Sau `story-system --emit-runtime-contracts --chapter N` phải có `volume_XXX.json`
  và `chapter_XXX.review.json`
- Sau khi `chapter-commit` accepted phải có `chapter_XXX.commit.json`
- `story-events --health` phải trả về `sqlite_rows` và `event_files`

## Ranh giới hiện tại

- Định tuyến sự kiện vẫn do `ChapterCommitService.apply_projections()` điều phối thống nhất
- Phase 4 không thêm vòng lặp projection độc lập thứ hai
- Việc hạ cấp chuỗi cũ và chuyển hẳn để lại cho Phase 5
