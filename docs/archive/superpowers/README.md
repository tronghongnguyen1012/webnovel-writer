# Dẫn đường tài liệu Superpowers

Thư mục này chứa spec kiến trúc, tài liệu thiết kế và kế hoạch thực hiện được đúc kết qua quy trình `superpowers`.

## Giải thích thư mục

- [`specs/`](./specs/): thiết kế kiến trúc, phương án tái cấu trúc, tài liệu quy chuẩn đã hội tụ sau rà soát
- [`plans/`](./plans/): kế hoạch thực hiện và tài liệu thực thi theo giai đoạn, tách ra từ spec

## Tài liệu trọng điểm hiện tại

- [`specs/2026-04-09-skills-restructure-and-reference-gaps.md`](./specs/2026-04-09-skills-restructure-and-reference-gaps.md): quy chuẩn tái cấu trúc skill và lấp khoảng trống tài liệu tham khảo
- [`specs/2026-04-12-story-system-pro-max-retrofit-spec.md`](./specs/2026-04-12-story-system-pro-max-retrofit-spec.md): quy chuẩn cải tạo kiến trúc Pro Max trên chuỗi hiện có
- [`specs/2026-04-12-webnovel-story-intelligence-system-spec.md`](./specs/2026-04-12-webnovel-story-intelligence-system-spec.md): bản thiết kế kiến trúc trạng thái lý tưởng cuối cùng
- [`specs/2026-04-12-story-system-evolution-spec.md`](./specs/2026-04-12-story-system-evolution-spec.md): quy chuẩn tiến hóa bám hiện trạng, dựa trên chẩn đoán hệ thống hiện tại
- [`plans/2026-04-12-story-system-phase1-contract-seed.md`](./plans/2026-04-12-story-system-phase1-contract-seed.md): kế hoạch thực hiện Story System Phase 1, tầng hạt giống hợp đồng
- [`plans/2026-04-12-story-system-phase2-contract-first-runtime.md`](./plans/2026-04-12-story-system-phase2-contract-first-runtime.md): kế hoạch thực hiện Story System Phase 2, runtime ưu tiên hợp đồng
- [`plans/2026-04-12-story-system-phase3-chapter-commit-chain.md`](./plans/2026-04-12-story-system-phase3-chapter-commit-chain.md): kế hoạch thực hiện Story System Phase 3, mạch chính nộp chương
- [`plans/2026-04-12-story-system-phase4-event-log-and-override-ledger.md`](./plans/2026-04-12-story-system-phase4-event-log-and-override-ledger.md): kế hoạch thực hiện Story System Phase 4, mạch chính sự kiện thống nhất và Override Ledger
- [`plans/2026-04-13-story-system-phase5-legacy-downgrade.md`](./plans/2026-04-13-story-system-phase5-legacy-downgrade.md): kế hoạch thực hiện Story System Phase 5, hạ cấp chuỗi cũ và chốt mạch chính
- [`../architecture/story-system-phase4.md`](../architecture/story-system-phase4.md): giải thích vận hành mạch chính sự kiện và override ledger sau khi Phase 4 triển khai
- [`../architecture/story-system-phase5.md`](../architecture/story-system-phase5.md): giải thích vận hành mạch chính/projection/fallback sau khi Phase 5 triển khai

## Quy ước sử dụng

- spec mới thống nhất đặt vào `specs/`
- Kế hoạch thực hiện tương ứng thống nhất đặt vào `plans/`
- Về sau khi viết implementation plan, mặc định phải liệt kê luôn các tài liệu liên quan cần cập nhật
