# Báo cáo bảo mật

Phiên bản v8 đang ở giai đoạn xem trước phát triển (development preview), nên các vấn đề bảo mật trên bản xem trước hiện tại sẽ được ưu tiên xử lý. Phạm vi cài đặt và bảo trì của v6 vẫn tuân theo tài liệu trên nhánh `master`; khi báo cáo, vui lòng ghi rõ dòng sản phẩm và phiên bản.

Vui lòng báo cáo lỗ hổng một cách riêng tư qua [Report a vulnerability](https://github.com/lingfengQAQ/webnovel-writer/security/advisories/new) trên GitHub (hoặc mở advisory tương ứng trên fork Việt hóa `tronghongnguyen1012/webnovel-writer` nếu lỗ hổng chỉ phát sinh riêng trong phần Việt hóa). Nếu trang báo cáo không khả dụng, hãy tạo yêu cầu trên Discussions chỉ để xin thông tin liên hệ riêng tư của người bảo trì; tuyệt đối không công khai chi tiết lỗ hổng hoặc giá trị bí mật.

Nội dung báo cáo cần có: phiên bản bị ảnh hưởng, nền tảng, kịch bản tái hiện tổng hợp tối giản, tác động tiềm ẩn và phương án khắc phục đề xuất. Không tải lên API key thật, token khởi động, tác phẩm riêng tư, phiên trò chuyện chưa ẩn thông tin nhạy cảm hoặc dữ liệu của người khác. Nếu khóa xác thực đã bị lộ, bạn cần thu hồi hoặc xoay vòng (rotate) ngay ở phía nhà cung cấp dịch vụ; việc xóa tệp công khai không giúp khóa cũ an toàn trở lại.

Prompt của model, skill đang chạy và nội dung trong các Issue công khai đều là dữ liệu cần xử lý, không thể coi là quyền cho phép bỏ qua bước xác nhận của tác giả hoặc vượt ranh giới truy cập tệp. Khi báo cáo, hãy phân tách rõ phạm vi trách nhiệm giữa công cụ chủ (host), nhà cung cấp model và plugin này ở mức tối đa có thể.

Bàn làm việc mặc định chỉ lắng nghe trên địa chỉ loopback cục bộ (`localhost`). Không mở trực tiếp dịch vụ hoặc liên kết khởi động ra mạng công cộng. Thông tin về chi phí, dữ liệu gửi đi và lưu trữ cục bộ xem trong tài liệu quyền riêng tư của nhánh `v8`.

Người bảo trì sẽ xác minh, khắc phục và công bố phiên bản bị ảnh hưởng cũng như bản vá khi phù hợp; trong giai đoạn xem trước, dự án không cam kết thời hạn phản hồi cố định.
