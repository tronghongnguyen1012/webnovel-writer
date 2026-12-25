# Quy tắc duy trì ghi chú phát hành

Mỗi lần phát hành chính thức đều phải thêm một tệp `vX.Y.Z.md` ở đây, làm nguồn duy nhất cho nội dung GitHub Release.

Ghi chú phát hành không phải tóm tắt commit cuối cùng, mà là toàn bộ thay đổi người dùng cảm nhận được từ tag chính thức trước tới commit phát hành lần này. Trước khi viết hãy chạy:

```bash
git tag --list "v*" --sort=-v:refname
git log --oneline v<phiên-bản-trước>..HEAD
git diff --stat v<phiên-bản-trước>..HEAD
```

## Thứ tự viết

1. Xác định phạm vi phát hành trước, ví dụ `v6.1.0..v6.2.0`.
2. Viết "Thay đổi dành cho tác giả" trước, dùng ngôn ngữ tình huống mà tác giả truyện mạng hiểu được.
3. Rồi viết "Có cần sửa dự án cũ không" và "Ảnh hưởng đã biết".
4. Cuối cùng viết "Dành cho người bảo trì", ghi lại thay đổi về CLI, schema, test, CI, cấu trúc nội bộ.
5. Chạy `validate_release_notes.py` để kiểm tra định dạng và phạm vi.
6. Sau khi đẩy lên `master`, quy trình `Plugin Release` tự tạo tag và GitHub Release; tag hoặc Release đã có thì không tạo lại.

## Mẫu cố định

```md
# vX.Y.Z - Một câu nêu lợi ích cho người dùng

## Phạm vi phát hành

Bản phát hành này bao gồm toàn bộ thay đổi từ `vA.B.C` tới commit phát hành này.

## Thay đổi dành cho tác giả

- ...

## Có cần sửa dự án cũ không

- ...

## Ai nên nâng cấp

- ...

## Ảnh hưởng đã biết

- ...

## Dành cho người bảo trì

- ...

## Kiểm chứng

- ...
```

README chỉ giữ một câu tóm tắt ngắn; thay đổi đầy đủ ghi trong `CHANGELOG.md` và tệp phiên bản ở thư mục này.
