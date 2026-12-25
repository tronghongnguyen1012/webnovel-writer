# Story System Phase 5

## Kết luận cốt lõi

- Nguồn sự thật trước khi viết: `.story-system/MASTER_SETTING.json`, `volumes/*.json`, `chapters/*.json`, `reviews/*.review.json`
- Nguồn sự thật sau khi viết: accepted `CHAPTER_COMMIT`
- `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json`: projection / read-model
- `references/genre-profiles.md`：fallback-only

## Chuỗi mặc định

```text
story-system --persist/--emit-runtime-contracts
    -> sinh hợp đồng MASTER / VOLUME / CHAPTER / REVIEW
context / query / write / review
    -> mặc định đọc mạch chính hợp đồng
chapter-commit --chapter N
    -> accepted CHAPTER_COMMIT
    -> state / index / summary / memory projection writers
preflight + dashboard
    -> phơi bày story runtime health / trạng thái fallback / trạng thái latest commit
```

## Thứ tự ưu tiên lúc chạy

1. Story Contracts
2. latest accepted `CHAPTER_COMMIT`
3. `.webnovel/*` read-model
4. Các legacy fallback như `genre-profiles.md`

## Kết quả triển khai Phase 5

- `ContextManager`, `memory_contract_adapter`, `extract_chapter_context` mặc định đi theo contract-first + commit-first
- `webnovel-write` / `webnovel-query` / `webnovel-review` / `webnovel-plan` cùng `context-agent` / `data-agent` đã chuyển sang cách trình bày mạch chính mới
- `preflight` và dashboard đã trực tiếp phơi bày `story_runtime` / `story-runtime/health`
- Mô hình tư duy state-first cũ hạ xuống làm tầng tương thích, không còn giả làm mạch chính

## Ý nghĩa vận hành

- Khi thấy `.webnovel/state.json` không khớp `.story-system/commits/`, ưu tiên kiểm tra chuỗi commit và trạng thái projection
- `fallback_sources` không rỗng nghĩa là mạch chính chưa trọn vẹn, hệ thống vẫn chạy tương thích được nhưng không coi là fully-mainline-ready
- Khi tra lỗi sau khi viết, ưu tiên kiểm tra:
  1. `.story-system/commits/chapter_XXX.commit.json`
  2. `projection_status`
  3. `story-events --health`
  4. Kết quả projection `.webnovel/*`
