# Giải thích mẫu thể loại

## Tổng quan

Hệ thống có sẵn 37 mẫu thể loại truyện mạng (nằm ở `templates/genres/`), bao trùm các thể loại phổ biến.
Hỗ trợ một thể loại hoặc thể loại kết hợp (tối đa 2).

## Các nhóm thể loại hỗ trợ

### Nhóm huyền huyễn tu tiên

Tu tiên, Dòng hệ thống, Cao võ, Tây huyễn, Dòng vô hạn, Mạt thế, Khoa huyễn

### Nhóm đô thị hiện đại

Đô thị dị năng, Đô thị đời thường, Đô thị não động, Đề tài hiện thực, eSports, Truyện livestream

### Nhóm ngôn tình

Ngôn tình cổ đại, Cung đấu trạch đấu, Ngọt sủng thanh xuân, Hào môn tổng tài, Chốn công sở hôn luyến, Ngôn tình dân quốc, Ngôn tình kỳ ảo, Hiện ngôn não động, Huyền nghi nữ tần, Điền văn, Niên đại

### Thể loại khác

Quy tắc quái đàm, Huyền nghi não động, Huyền nghi linh dị, Cthulhu, Ngôn tình cẩu huyết, Truyện thế thân, Truyện ngắn kiểu Zhihu, v.v.

## Biệt danh thể loại

Hệ thống tự nhận ra các biệt danh thường gặp, ví dụ:

| Nhập vào | Tự khớp tới mẫu |
|------|-----------|
| Huyền huyễn, Tu chân, Huyền huyễn tu tiên | Tu tiên |
| Đô thị tu chân | Đô thị dị năng |
| Game eSports, Truyện eSports | eSports |
| Livestream, Streamer, Bán hàng livestream | Truyện livestream |
| Dòng Cthulhu, Huyền nghi Cthulhu | Cthulhu |

## Quy tắc thể loại kết hợp

- Nối hai thể loại bằng `+` (như `Đô thị não động+Quy tắc quái đàm`), cũng có thể ngăn bằng `/`, `,` hoặc chữ `và`
- Kết hợp tối đa 2 thể loại
- Tỷ lệ chính/phụ khuyến nghị 7:3: tuyến chính theo logic của thể loại chính, thể loại phụ cung cấp móc câu/quy tắc/điểm sảng

Ví dụ:

- `Đô thị não động+Quy tắc quái đàm`
- `Tu tiên+Dòng hệ thống`
- `Ngôn tình cổ đại+Cung đấu trạch đấu`

## Sản phẩm của mẫu thể loại

Khi khởi tạo dự án, nội dung mẫu thể loại đã chọn được tự động chèn vào mục "Mẫu thể loại tham khảo" của `Thiết-lập/Thế-giới-quan.md`.

Ngoài ra, `references/genre-profiles.md` có hồ sơ tinh chỉnh cho từng thể loại, cung cấp chỉ dẫn viết chi tiết hơn. Một số mã hồ sơ:

- `xianxia` (Tiên hiệp)
- `romance` (Ngôn tình)
- `mystery` (Huyền nghi)
- `rules-mystery` (Quy tắc quái đàm)
- `urban-power` (Đô thị dị năng)
- `zhihu-short` (Truyện ngắn kiểu Zhihu)
