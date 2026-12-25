# Nhật ký thay đổi

Nơi ghi lại ảnh hưởng của từng phiên bản chính thức đối với tác giả và người bảo trì. Ghi chú phát hành ưu tiên viết cho tác giả truyện mạng: nói trước trải nghiệm viết thay đổi ra sao, rồi mới bổ sung chi tiết kỹ thuật mà người bảo trì quan tâm.

## v6.2.1 - Sửa lỗi "từ chối truy cập" ngẫu nhiên khi commit chương trên Windows

Phạm vi phát hành: `v6.2.0..v6.2.1`.

### Thay đổi dành cho tác giả

- Sửa lỗi `WinError 5 (từ chối truy cập)` ngẫu nhiên khi commit chương trên Windows: khi tệp tư liệu truyện trong `.webnovel/` bị VSCode, phần mềm diệt virus hoặc ổ đồng bộ chiếm giữ trong chốc lát, hệ thống tự chờ và thử lại, không còn báo lỗi ngay (#125).
- Người dùng VSCode nên thêm `**/.webnovel/**` vào `files.watcherExclude`, và cố gắng không đặt dự án trong thư mục đồng bộ, để giảm thêm xung đột chiếm giữ tệp.

### Có cần sửa dự án cũ không

Không cần. Dự án truyện hiện có dùng tiếp được, không phải chuyển đổi gì.

### Riêng bản Việt hóa

- Toàn bộ lệnh, agent, prompt, kho tri thức, mẫu tệp, tên thư mục của dự án truyện, Dashboard và tài liệu đã chuyển sang tiếng Việt.
- Dự án truyện tạo bằng bản gốc tiếng Trung phải chuyển một lần bằng lệnh `localize-project` (mặc định chỉ xem trước, thêm `--apply` để thực hiện, luôn tự sao lưu trước). Xem [Ghi chú về bản Việt hóa](viet-hoa/README.md).

### Dành cho người bảo trì

- `os.replace` trong `atomic_write_json` khi gặp `PermissionError` chuyển sang thử lại giãn cách theo cấp số nhân (khoảng 2,6 giây), hết lượt thì ném lỗi đúng như thật; mọi projection JSON dùng chung hàm ghi này nên đều hưởng lợi.
- Thêm 4 test chuyên biệt, có cả tái hiện việc chiếm handle thật trên Windows.

### Kiểm chứng

- Toàn bộ pytest đạt (774 passed).
- Kiểm tra đồng bộ phiên bản, ghi chú phát hành và gói plugin đều đạt.

## v6.2.0 - Kết quả viết chương rõ ràng hơn, dễ khôi phục hơn sau khi gặp lỗi

Phạm vi phát hành: `v6.1.0..v6.2.0`.

### Thay đổi dành cho tác giả

- Khi viết chương, thẩm định, quy hoạch và khởi tạo kết thúc, báo cáo cuối giống lời báo cáo của một trợ lý viết hơn: nói rõ đã hoàn thành, hoàn thành một phần, cần bạn xử lý hay chưa hoàn thành.
- Sau khi `/webnovel-write` bị ngắt, chạy lại đúng chương đó sẽ kiểm tra điểm dừng tin cậy trước, cố gắng tiếp tục từ chỗ lỗi, giảm viết lại và ghi đè nhầm.
- Quá trình viết bớt làm phiền bằng chi tiết kỹ thuật; chỉ hỏi khi cần phân xử hướng sáng tác, chọn giữ/bỏ sự kiện, rủi ro ghi đè tệp hoặc vấn đề gây chặn.
- Luồng viết đọc ngữ cảnh tiết chế hơn; các lệnh khởi tạo, quy hoạch, viết chương, thẩm định, truy vấn tập trung hơn, bớt tư liệu không liên quan nhồi đầy ngữ cảnh.
- Kiểm tra kết quả trung gian trước và sau khi commit chương chắc chắn hơn, phát hiện sớm hơn việc thiếu thẩm định, thiếu trích xuất dữ kiện hoặc thiếu đồng bộ tư liệu truyện.
- Tài liệu bổ sung cách đọc báo cáo cuối, ranh giới khôi phục, công dụng của nhật ký và các cửa vận hành thường dùng.

### Có cần sửa dự án cũ không

Không cần. Dự án truyện hiện có dùng tiếp được, không phải chuyển dữ liệu `.story-system/` hay `.webnovel/`.

### Dành cho người bảo trì

- Thêm bảng thuật ngữ cho tác giả, danh mục lỗi, góc nhìn tác giả trong thẩm định, helper báo cáo cuối, run ledger viết chương, run log đã khử dữ liệu nhạy cảm.
- Thêm các lệnh con CLI thống nhất `user-report`, `run-ledger`, `run-log`.
- Siết chặt kiểm tra có cấu trúc cho commit artifacts, projection writers, write-gate và postcommit.
- Làm nhẹ prompt của nhiều Skill / Agent, bổ sung reference loading map và quy tắc region-read.
- Thêm prompt integrity, unit tests, behavior eval, bao phủ artifact ownership, chế độ viết chương tối thiểu, projection retry, blocking review, tiếp tục từ điểm dừng và khử dữ liệu nhạy cảm trong nhật ký.
- Quy trình `Plugin Release` đổi thành tự phát hành sau khi đẩy lên `master`, và giữ cửa chạy tay dự phòng.

### Kiểm chứng

- pytest liên quan đều đạt.
- behavior eval đạt.
- `compileall` đạt.
- `git diff --check` đạt.
- Kiểm tra đồng bộ phiên bản và gói plugin đạt.

## v6.1.0 - Kiểm tra sức khỏe dự án chắc chắn hơn, dễ định vị vấn đề hơn

- Thêm doctor, project-status, write-gate, phát lại projection, hooks, đánh giá hành vi và kiểm tra gói plugin.
- Tăng cường kiểm tra sức khỏe lúc chạy của Story System và kiểm tra phát hành Marketplace.

## v6.0.0 - Ra mắt mạch chính Story System, dữ kiện truyện dài khó bị viết loạn hơn

- Ra mắt hợp đồng hạt giống, hợp đồng lúc chạy, commit chương, kiểm toán sự kiện và đường projection.
- Bổ sung đủ kiểm thử tích hợp liên quan tới mạch chính.
