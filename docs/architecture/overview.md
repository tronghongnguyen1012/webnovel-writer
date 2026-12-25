# Kiến trúc hệ thống và thiết kế module

## Ý tưởng cốt lõi

### Phân chia nguồn sự thật

- Nguồn sự thật trước khi viết: `.story-system/MASTER_SETTING.json`, `volumes/`, `chapters/`, `reviews/`
- Nguồn sự thật sau khi viết: `CHAPTER_COMMIT` đã accepted
- `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json`: chỉ là projection / read-model
- `references/genre-profiles.md`：fallback-only

### Ba định luật chống bịa đặt

| Định luật | Giải thích | Cách thực thi |
|------|------|----------|
| **Dàn ý là luật pháp** | Bám theo dàn ý, không tự ý phóng tác | Context Agent bắt buộc nạp dàn ý chương |
| **Thiết lập là vật lý** | Tuân thủ thiết lập, không tự mâu thuẫn | Reviewer Agent có sẵn phần thẩm định nhất quán |
| **Sáng tạo mới phải được nhận diện** | Thực thể mới bắt buộc phải vào kho quản lý | Data Agent tự trích xuất và khử nhập nhằng |

### Hệ thống nhịp Strand Weave

| Strand | Ý nghĩa | Tỷ lệ lý tưởng | Giải thích |
|--------|------|----------|------|
| **Quest** | Tuyến chính | 60% | Đẩy xung đột cốt lõi |
| **Fire** | Tuyến tình cảm | 20% | Phát triển quan hệ nhân vật |
| **Constellation** | Mở rộng thế giới quan | 20% | Bối cảnh/thế lực/thiết lập |

Lằn ranh đỏ về nhịp:

- Quest không liên tục quá 5 chương
- Fire không đứt quãng quá 10 chương
- Constellation không đứt quãng quá 15 chương

## Sơ đồ kiến trúc tổng thể

```text
┌─────────────────────────────────────────────────────────────┐
│                      Claude Code                            │
├─────────────────────────────────────────────────────────────┤
│  Skills (8):                                                │
│    init / plan / write / review / query / learn /           │
│    dashboard / doctor                                       │
├─────────────────────────────────────────────────────────────┤
│  Agents (4):                                                │
│    Context / Data / Reviewer (6 chiều thẩm định) /          │
│    Deconstruction                                           │
├─────────────────────────────────────────────────────────────┤
│  Data Layer:                                                │
│    state.json / index.db (SQLite) / vectors.db              │
├─────────────────────────────────────────────────────────────┤
│  Story System:                                              │
│    .story-system/ (hợp đồng · commit · sự kiện)             │
└─────────────────────────────────────────────────────────────┘
```

## Phân công Agent

### Context Agent (đọc)

- Tệp: `agents/context-agent.md`
- Nhiệm vụ: trước khi viết, dựng "phiếu nhiệm vụ sáng tác", cung cấp ngữ cảnh, ràng buộc và chiến lược sức hút đọc tiếp của chương này.

### Data Agent (ghi)

- Tệp: `agents/data-agent.md`
- Nhiệm vụ: trích từ chính văn các commit artifacts như `accepted_events / state_deltas / entity_deltas / summary_text`, giao cho `chapter-commit` để các projection writers cập nhật `state.json`, `index.db`, tóm tắt và trí nhớ dài hạn.

### Reviewer (thẩm định)

- Tệp: `agents/reviewer.md`
- Nhiệm vụ: thẩm định chất lượng chương, bên trong gồm sáu chiều thẩm định sau:

| Chiều thẩm định | Trọng tâm kiểm tra |
|----------|----------|
| High-point Checker | Mật độ và chất lượng điểm sảng |
| Consistency Checker | Tính nhất quán của thiết lập (chiến lực/địa điểm/dòng thời gian) |
| Pacing Checker | Tỷ lệ và đứt quãng của Strand |
| OOC Checker | Hành vi nhân vật có lệch khỏi hình tượng không |
| Continuity Checker | Tính liền mạch của cảnh và lời kể |
| Reader-pull Checker | Độ mạnh móc câu, quản lý kỳ vọng, sức hút đọc tiếp |

## Story System (hệ thống do hợp đồng dẫn dắt)

Story System lấy `.story-system/` làm mặt chạy độc lập, gồm các phần sau:

- **Hợp đồng hạt giống**: `MASTER_SETTING.json` + hợp đồng chương + cấu hình anti-pattern
- **Runtime ưu tiên hợp đồng**: hợp đồng quyển (`volumes/`) + hợp đồng thẩm định (`reviews/`) + kiểm tra trước khi viết
- **Chuỗi commit chương**: `commits/chapter_XXX.commit.json` + các projection state/index/summary/memory
- **Chuỗi kiểm toán sự kiện**: `events/chapter_XXX.events.json` + đề xuất sửa đổi + sổ cái ghi đè

Hiện mặc định là contract-first + commit-first: `.story-system/` là nguồn sự thật của mạch chính, `.webnovel/*` cũ hạ xuống thành projection / read-model, `preflight` và dashboard cho thấy runtime health.

Đường đi cốt lõi:

```text
story-system --persist
    -> ghi hợp đồng hạt giống (MASTER_SETTING.json, v.v.)
story-system --emit-runtime-contracts --chapter N
    -> tạo hợp đồng lúc chạy + kiểm tra trước khi viết
chapter-commit --chapter N
    -> nộp accepted commit + ghi các projection
story-events --chapter N / --health
    -> kiểm toán sự kiện và kiểm tra sức khỏe
preflight / dashboard
    -> story runtime health / trạng thái fallback / trạng thái latest commit
```

Chuỗi kiểm toán sự kiện không mở thêm vòng lặp projection thứ hai, định tuyến sự kiện chỉ khai báo writer nào được kích hoạt,
còn cửa chạy thật vẫn là `ChapterCommitService.apply_projections()`.

Thiết kế chi tiết xem: `docs/archive/architecture/story-system-phase5.md`
