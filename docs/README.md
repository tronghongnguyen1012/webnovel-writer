# Trung tâm tài liệu

Thư mục `docs/` được sắp theo khu vực chức năng để dễ tra cứu.

## Mục lục

### Kiến trúc

- [`architecture/overview.md`](./architecture/overview.md): kiến trúc hệ thống, phân công Agent, thiết kế Story System
- [`architecture/plugin-runtime-hardening-spec-2026-06-04.md`](./architecture/plugin-runtime-hardening-spec-2026-06-04.md): spec tái cấu trúc độ tin cậy lúc chạy, dựa trên khảo sát các plugin Claude Code xuất sắc
- [`architecture/plugin-runtime-hardening-plan-2026-06-04.md`](./architecture/plugin-runtime-hardening-plan-2026-06-04.md): kế hoạch triển khai, phạm vi sửa đổi và phân tích ảnh hưởng của việc tái cấu trúc độ tin cậy lúc chạy
- [`architecture/multi-agent-adaptation-spec-2026-06-05.md`](./architecture/multi-agent-adaptation-spec-2026-06-05.md): spec thích ứng nhiều host và nhiều agent, dựa trên hiện trạng v6.1.0
- [`architecture/context-minimal-writing-flow-plan-2026-06-05.md`](./architecture/context-minimal-writing-flow-plan-2026-06-05.md): kế hoạch tái cấu trúc để giảm tải ngữ cảnh, cách đọc và tối ưu token cho Skills / Agents / References (v3)
- [`archive/architecture/current-system-diagnosis.md`](./archive/architecture/current-system-diagnosis.md): chẩn đoán trạng thái hệ thống trước đây

### Hướng dẫn sử dụng

- [`guides/commands.md`](./guides/commands.md): tra nhanh lệnh Skill và lệnh con CLI
- [`guides/rag-and-config.md`](./guides/rag-and-config.md): đường tìm kiếm RAG, biến môi trường và cấu hình
- [`guides/genres.md`](./guides/genres.md): 37 mẫu thể loại và quy tắc thể loại kết hợp

### Bản Việt hóa

- [`../viet-hoa/README.md`](../viet-hoa/README.md): khác bản gốc ở điểm nào, cách chuyển từ bản tiếng Trung, quy tắc khi sửa repo
- [`../viet-hoa/Bảng-thuật-ngữ.md`](../viet-hoa/Bảng-thuật-ngữ.md): nghĩa của các thuật ngữ dùng trong plugin

### Vận hành

- [`operations/operations.md`](./operations/operations.md): cấu trúc thư mục dự án, lệnh vận hành, sao lưu và khôi phục
- [`operations/plugin-release.md`](./operations/plugin-release.md): quy trình phát hành plugin và đồng bộ phiên bản

### Hệ thống trí nhớ

- [`memory/long-term-memory-architecture-v2.md`](./memory/long-term-memory-architecture-v2.md): giải thích kiến trúc trí nhớ dài hạn

### Nghiên cứu và giải pháp bên ngoài

- [`research/long-term-memory-research-report.md`](./research/long-term-memory-research-report.md): khảo sát bài báo và giải pháp mã nguồn mở về trí nhớ dài hạn
- [`research/storyteller-paper-summary.md`](./research/storyteller-paper-summary.md): tóm tắt bài báo STORYTELLER

### Lưu trữ

- [`archive/superpowers/README.md`](./archive/superpowers/README.md): dẫn đường tới các spec kiến trúc và tài liệu thiết kế trước đây

## Nguyên tắc phân loại

- `architecture/`: cấu trúc hệ thống và kiến trúc kỹ thuật
- `guides/`: lệnh, cấu hình, giải thích thể loại mà người dùng cần tra
- `operations/`: vận hành, phát hành, sao lưu và khôi phục
- `memory/`: giải thích kiến trúc trí nhớ dài hạn
- `research/`: tóm tắt bài báo và khảo sát giải pháp bên ngoài
- `archive/`: ảnh chụp kiến trúc, spec và kế hoạch thiết kế trước đây

## Thứ tự đọc khuyến nghị

1. Đọc [`../README.md`](../README.md) trước để biết cách cài đặt và dùng cơ bản
2. Rồi đọc [`architecture/overview.md`](./architecture/overview.md) để nắm kiến trúc tổng thể
3. Cần cấu hình tìm kiếm thì đọc [`guides/rag-and-config.md`](./guides/rag-and-config.md)
4. Cần dùng lệnh thì đọc [`guides/commands.md`](./guides/commands.md)
5. Tìm nguyên nhân sự cố lúc chạy thì đọc [`operations/operations.md`](./operations/operations.md)
