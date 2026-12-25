# Hướng dẫn phát hành plugin

Ghi chú phát hành của dự án này ưu tiên viết cho tác giả truyện mạng: nói trước bản này giúp gì cho việc viết truyện, rồi mới bổ sung chi tiết CLI, schema, test và CI mà người bảo trì quan tâm.

## Kiểm tra trước khi phát hành

Ghi chú phát hành phải bao gồm toàn bộ thay đổi "từ tag phiên bản chính thức trước tới commit phát hành lần này", chứ không chỉ commit cuối cùng.

Trước khi phát hành hãy xác nhận ranh giới phiên bản:

```bash
git tag --list "v*" --sort=-v:refname
git log --oneline v<phiên-bản-trước>..HEAD
git diff --stat v<phiên-bản-trước>..HEAD
```

Chia thay đổi thành bốn loại:

- Thay đổi dành cho tác giả: thay đổi người dùng cảm nhận được ở viết chương, thẩm định, quy hoạch, truy vấn, khôi phục, tài liệu, v.v.
- Tương thích: có cần chuyển đổi dự án truyện cũ không, có đổi thói quen dùng lệnh `/webnovel-*` hiện có không.
- Ảnh hưởng đã biết: mục bỏ qua, giới hạn, rủi ro cần lưu ý.
- Dành cho người bảo trì: CLI, schema, helper, test, CI mới và tái cấu trúc nội bộ.

## Nguồn của ghi chú phát hành

Mỗi phiên bản chính thức phải có hai tài liệu:

- `CHANGELOG.md`: nhật ký thay đổi dài hạn.
- `releases/vX.Y.Z.md`: nguồn duy nhất của nội dung GitHub Release.

README chỉ giữ một câu tóm tắt lợi ích cho người dùng, ví dụ:

```md
| **v6.2.0 (hiện tại)** | Kết quả viết chương rõ ràng hơn, dễ khôi phục hơn sau khi gặp lỗi |
```

Đừng dùng README như một changelog đầy đủ.

## Đồng bộ phiên bản

Viết xong `CHANGELOG.md` và `releases/vX.Y.Z.md` rồi mới đồng bộ số phiên bản và phần tóm tắt trong README:

```bash
python -X utf8 webnovel-writer/scripts/sync_plugin_version.py --version X.Y.Z --release-notes "Một câu nêu lợi ích cho người dùng"
```

Lệnh này cập nhật:

- `webnovel-writer/.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- Huy hiệu phiên bản trong `README.md`
- Hàng phiên bản hiện tại trong `README.md`

## Kiểm tra trên máy

Trước khi commit, ít nhất phải chạy:

```bash
python -X utf8 webnovel-writer/scripts/sync_plugin_version.py --check --expected-version X.Y.Z
python -X utf8 webnovel-writer/scripts/validate_release_notes.py --version X.Y.Z
python -X utf8 webnovel-writer/scripts/validate_plugin_package.py
git diff --check
```

Khi có thay đổi mã hoặc prompt, phải chạy thêm pytest, đánh giá hành vi hoặc smoke test tương ứng, rồi ghi kết quả vào mục "Kiểm chứng" của `releases/vX.Y.Z.md`.

## Phát hành tự động

1. Xác nhận kiểm tra trên máy đã đạt.
2. Commit và đẩy ghi chú phiên bản cùng siêu dữ liệu phiên bản lên `master`.
3. Quy trình `Plugin Release` sẽ tự động:
   - Kiểm tra phiên bản trong `plugin.json`, `marketplace.json`, README khớp nhau.
   - Kiểm tra `CHANGELOG.md` và `releases/vX.Y.Z.md` tồn tại và bao phủ từ tag trước.
   - Kiểm tra cấu trúc gói plugin.
   - Tạo và đẩy tag `vX.Y.Z`.
   - Tạo GitHub Release từ `releases/vX.Y.Z.md`.

Nếu tag tương ứng đã có, quy trình không gắn tag lại; nếu GitHub Release đã có thì cũng tự bỏ qua. Nếu trước đó chỉ tạo được tag mà thiếu Release, chạy lại quy trình sẽ tạo bù Release.

Cũng có thể vào trang Actions chọn `Plugin Release` để chạy tay dự phòng. Khi chạy tay có thể nhập `version`, hoặc để trống để quy trình đọc phiên bản hiện tại từ `plugin.json`.

## Tự động kiểm tra phiên bản

Quy trình `Plugin Version Check` tự kiểm tra khi Push / PR:

- Siêu dữ liệu phiên bản khớp nhau.
- Huy hiệu phiên bản trong README khớp.
- Phiên bản hiện tại có release note.
- `CHANGELOG.md` có phiên bản hiện tại.

Các tệp kích hoạt:

- `.claude-plugin/marketplace.json`
- `webnovel-writer/.claude-plugin/plugin.json`
- `webnovel-writer/scripts/sync_plugin_version.py`
- `webnovel-writer/scripts/validate_release_notes.py`
- `README.md`
- `CHANGELOG.md`
- `releases/**`
