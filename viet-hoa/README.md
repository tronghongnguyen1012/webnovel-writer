# Ghi chú về bản Việt hóa

Bản này được Việt hóa toàn bộ từ [lingfengQAQ/webnovel-writer](https://github.com/lingfengQAQ/webnovel-writer) v6.2.1: lệnh, agent, prompt, kho tri thức CSV, mẫu tệp, tên thư mục của dự án truyện, thông báo lỗi, Dashboard, chú thích trong mã, test và tài liệu. Truyện viết bằng tiếng Việt từ khâu dàn ý đến chính văn.

Nghĩa của các từ hay gặp xem tại [Bảng thuật ngữ](Bảng-thuật-ngữ.md).

## Khác bản gốc ở điểm nào

| Phần | Bản Việt hóa dùng |
|---|---|
| Bốn thư mục của dự án truyện | `Chính-văn/`, `Dàn-ý/`, `Thiết-lập/`, `Báo-cáo-thẩm-định/` |
| Tệp chương | `Chính-văn/Chương-0001-Tên chương.md` |
| Dàn ý | `Tổng-cương.md`, `Quyển-1-Dàn-ý-chi-tiết.md`, `Quyển-1-Bảng-tiết-tấu.md`, `Quyển-1-Dòng-thời-gian.md` |
| Thiết lập | `Thế-giới-quan.md`, `Hệ-thống-sức-mạnh.md`, `Hồ-sơ-nhân-vật-chính.md`, `Hồ-sơ-nữ-chính.md`, `Thiết-kế-phản-diện.md` |
| Thể loại | 15 thể loại chuẩn có tên tiếng Việt, ví dụ `Tiên hiệp`, `Huyền huyễn`, `Đô thị` |
| Tìm kiếm từ khóa | Tách từ theo tiếng Việt có dấu |

Quy trình viết, định dạng JSON trong `.story-system/` và `.webnovel/`, tên lệnh và tên khóa kỹ thuật (tiếng Anh) giữ nguyên như bản gốc.

## Chuyển sang bản này từ bản tiếng Trung

### 1. Đổi nguồn cài plugin

Hai bản dùng chung tên marketplace, nên phải gỡ nguồn cũ trước:

```bash
claude plugin marketplace remove webnovel-writer-marketplace
claude plugin marketplace add tronghongnguyen1012/webnovel-writer --scope user
claude plugin install webnovel-writer@webnovel-writer-marketplace --scope user
```

Sau đó khởi động lại Claude Code.

### 2. Chuyển dự án truyện đang viết

Dự án tạo bằng bản tiếng Trung có thư mục và nhãn dữ liệu mang chữ Hán, bản này không đọc trực tiếp được. Chuyển một lần bằng lệnh `localize-project`:

```bash
# Xem trước: chỉ in kế hoạch, không sửa gì
py -X utf8 webnovel-writer/scripts/webnovel.py --project-root "<thư mục truyện>" localize-project

# Thực hiện
py -X utf8 webnovel-writer/scripts/webnovel.py --project-root "<thư mục truyện>" localize-project --apply
```

- Lệnh tự sao lưu vào `.webnovel/backups/` trước khi sửa, chạy hoàn toàn trên máy và không gửi nội dung truyện đi đâu.
- Lệnh đổi tên thư mục, tên tệp, nhãn mục, thể loại và nhãn dữ liệu. Những câu văn tự do bằng tiếng Trung do AI viết trước đây (ví dụ ghi chú trong hợp đồng chương) vẫn giữ nguyên; lệnh liệt kê tệp nào còn sót để bạn nhờ Claude dịch nốt.

## Quy tắc khi sửa repo này

1. Không để chữ Hán ở bất cứ đâu, trừ ba tệp phục vụ việc chuyển dự án cũ: `legacy_zh.py`, `legacy_zh_labels.json` và `tests/test_localize_project.py` (đều trong `webnovel-writer/scripts/data_modules/`). Thư viện biểu đồ đóng gói sẵn trong `dashboard/frontend/dist/` cũng được bỏ qua vì là mã bên thứ ba.
2. Test `test_vietnamese_only.py` tự kiểm quy tắc trên; thêm chữ Hán ở chỗ khác thì test báo lỗi kèm tên tệp và số dòng.
3. Dùng từ theo [Bảng thuật ngữ](Bảng-thuật-ngữ.md).
4. Nhãn mà mã đọc lại (tiêu đề mục trong mẫu, tên cột CSV, tên thư mục) phải đổi đồng thời ở mẫu, mã và test. Đổi một chỗ thì test sẽ hỏng.

Chạy kiểm tra:

```bash
py -X utf8 -m pytest -q --no-cov
py -X utf8 webnovel-writer/scripts/validate_csv.py
py -X utf8 webnovel-writer/scripts/validate_plugin_package.py
```

## Lấy cập nhật từ bản gốc

> **Đừng bấm "Sync fork" rồi "Discard commits" trên GitHub.** Nút đó thay toàn bộ bản Việt hóa bằng bản tiếng Trung.

Bản gốc v6 chỉ còn được sửa lỗi nghiêm trọng, nên hiếm khi cần cập nhật. Khi cần, hãy lấy từng bản sửa lỗi thay vì trộn cả nhánh:

```bash
git remote add upstream https://github.com/lingfengQAQ/webnovel-writer.git   # chỉ chạy lần đầu
git fetch upstream
git log --oneline 773b591..upstream/master      # các thay đổi mới kể từ bản đã Việt hóa
git cherry-pick -n <mã commit>                  # đưa thay đổi vào nhưng chưa commit
```

Tên tệp và nội dung đã đổi nhiều nên thường có xung đột. Giữ phần tiếng Việt, đưa phần sửa logic vào, dịch chuỗi mới, rồi chạy các lệnh kiểm tra ở trên trước khi commit.
