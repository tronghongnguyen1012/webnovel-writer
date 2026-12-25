# Quy cách định dạng Story Repo (bản nháp v7 0.4 · đã đóng băng)

> Trạng thái: 0.4. Thay đổi so với 0.3: thư mục ô ngoài cùng đổi tên thành `Bản-chốt/` (tác giả quyết định, sát cách nghĩ của tác giả: bản nháp ở không gian làm việc, nghiệm thu xong thì vào bản chốt). Thay đổi so với 0.2: bỏ tệp dữ liệu YAML gộp chung, lời hứa và chênh lệch thông tin chuyển thành "mỗi mục một tệp Markdown + front matter phẳng" (§4.3, §5); thêm phương ngữ chống nhầm (§2.2), thẻ sửa chữa (§10 trạng thái 0), bất biến "hội thoại chính là trình soạn thảo" (§1.9). Ghi chép quyết định xem §14.
> Nguồn: thảo luận "kiến trúc đúng nhất" ngày 2026-06-10 + Phase 0 của kế hoạch hội tụ kiểu siết dần.
> Vị thế: quy cách này là văn bản luật của v7. Mã nguồn là sản phẩm phái sinh của định dạng — hiện thực nào xung đột với quy cách thì sửa hiện thực hoặc sửa quy cách, không cho phép "trong mã âm thầm lưu thêm một bản".

---

## 0. Trong một câu

Một cuốn truyện = một git repo. `Bản-chốt/` chứa dữ kiện và chính văn đã được chấp nhận, `Dàn-ý/` chứa ý đồ và lời hứa của tác giả, `Văn-phong/` chứa gu, `Không-gian-làm-việc/` chứa mọi thứ trước nấc cóc. Chấp nhận một chương = một commit nguyên tử. Ngoài một bộ đệm xóa lúc nào cũng được, không có sản phẩm phái sinh bền vững nào.

## 1. Bất biến thiết kế (điều khoản luật)

1. **Tệp là sự thật**: toàn bộ trạng thái là Markdown/YAML người đọc được, dám sửa tay. Hệ thống phát hiện sửa tay và đề nghị kết chuyển, không bao giờ báo lỗi từ chối.
2. **Sản phẩm phái sinh vứt được**: xóa sạch `.cache/` thì hệ thống dựng lại toàn bộ từ tệp nguồn, mọi truy vấn vẫn trả lời như thường. Đây là mục nghiệm thu của CI.
3. **Bản chốt chỉ thêm không sửa**: dữ kiện của chương đã chấp nhận không được sửa ngược. Ngoại lệ là sửa lỗi chính tả; thật sự muốn đổi thiết lập thì đi theo giao dịch retcon tường minh (§9).
4. **Tính nguyên tử của kết chuyển**: settle của giao dịch chương hoặc hoàn thành một commit, hoặc không gian làm việc giữ nguyên, không có trạng thái giữa chừng.
5. **Tách viết và chấm**: kết xuất và đánh giá phải diễn ra ở hai ngữ cảnh khác nhau; kiểm tra bằng máy đi trước đánh giá bằng model.
6. **Nguyên tắc leo thang**: script < model < tác giả. Đếm được thì không để model đoán, model phán được thì không làm phiền tác giả; đơn vị giao diện của tác giả là thẻ quyết định, không phải lệnh.
7. **Không dựng lại VCS trong VCS**: phiên bản, kiểm toán, nhánh, truy hồi đều dùng git, không tự dựng chuỗi commit.
8. **Đọc khoan dung**: phân giải tệp nguồn nào gặp trường lạ đều phải giữ và ghi lại nguyên dạng. Người dùng mã nguồn mở sẽ mở rộng định dạng, công cụ không được làm mất dữ liệu.
9. **Hội thoại chính là trình soạn thảo**: mọi sửa đổi dữ liệu có cấu trúc đều làm được bằng một câu ngôn ngữ tự nhiên ("bỏ P-031 đi, lý do là chuyển sang tuyến ngầm"). Tác giả không cần học định dạng tệp nào; sửa tay chỉ mãi là lối thoát hiểm.

## 2. Tổng quan thư mục (toàn tiếng Việt)

Người dùng đều là tác giả truyện mạng, nên **cấu trúc thư mục, tên tệp, tên trường mà tác giả nhìn thấy đều dùng ngôn ngữ của tác giả** (bản này là tiếng Việt). Mã ASCII chỉ giữ cho giao thức máy: mã số mục (P-031, S-021), tiền tố commit (ch/vol/retcon/fix), `spec_version`, tệp kỹ thuật (`book.yaml`, `.gitignore`, `.cache/`).

```text
<Tên truyện>/
├── .git/
├── .gitignore                 # ít nhất có .cache/ và Không-gian-làm-việc/
├── book.yaml                  # cấu hình toàn truyện (§3)
├── Bản-chốt/                   # ── sau nấc cóc ──
│   ├── Chính-văn/
│   │   └── 0152-Tuyết Bắc Cảnh.md  # chương + front matter (§4.1)
│   ├── Thiết-lập/
│   │   ├── Nhân-vật/
│   │   │   └── Lâm Vãn.md      # thẻ nhân vật (§4.2)
│   │   ├── Chênh-lệch-thông-tin/
│   │   │   └── S-021-Hung thủ diệt môn.md  # chênh lệch thông tin, mỗi mục một tệp (§4.3)
│   │   ├── Thế-giới-quan.md    # quy tắc thế giới, hệ thống sức mạnh
│   │   ├── Dòng-thời-gian.md   # bảng append-only (§4.4)
│   │   └── Danh-bạ.md          # danh bạ thực thể: tên chính/biệt danh/chương xuất hiện đầu (§4.5)
│   └── Trí-nhớ/
│       ├── Tóm-tắt-chương/0152.md   # vào sổ khi settle (§4.6)
│       └── Tóm-tắt-quyển/Quyển-05.md  # tạo khi tổng kết quyển
├── Dàn-ý/                      # ── ý đồ tác giả, thay đổi được ──
│   ├── Tổng-cương.md           # chủ đề, bàn tay vàng, lời hứa kết cục
│   ├── Dàn-ý-quyển/
│   │   └── Quyển-05.md
│   └── Lời-hứa/
│       └── P-031-Hung thủ diệt môn.md  # lời hứa, mỗi mục một tệp (§5)
├── Văn-phong/                  # ── kho gu ──
│   ├── Hiến-pháp-văn-phong.md  # (§6.1)
│   └── Kho-câu-hay/            # tự thu hoạch (§6.2)
├── Không-gian-làm-việc/        # ── trước nấc cóc, mặc định không vào git ──
│   ├── Thẻ-quyết-định.md       # (§7)
│   ├── Gói-ngữ-cảnh.md         # gói ngữ cảnh của lần kết xuất này, lưu để kiểm toán
│   ├── Bản-nháp-A.md           # A/B/C khi best-of-N
│   └── Báo-cáo-đánh-giá/       # đầu ra kiểm tra máy và đánh giá theo ống kính
└── .cache/                     # bộ đệm phái sinh duy nhất được phép (§11)
    └── index.db
```

### 2.1 Ràng buộc kỹ thuật của đường dẫn có dấu (quy phạm, CI bắt buộc)

Thuế mã hóa của đường dẫn có ký tự ngoài ASCII được hấp thụ bằng các ràng buộc cứng sau, không dựa vào may rủi:

- Mọi thao tác đọc ghi tệp khai báo `encoding='utf-8'`; cửa vào script và tiến trình con thống nhất chèn `PYTHONUTF8=1`; cấm phụ thuộc locale hệ thống.
- Khi khởi tạo repo đặt `git config core.quotepath false` (đường dẫn có dấu trong git log đọc được).
- Sắp xếp tệp luôn dựa vào tiền tố số đệm không (`0152-`, `Quyển-05`, `P-031`), không dựa vào thứ tự chữ cái có dấu.
- Tham chiếu thực thể luôn dùng **tên chính**, biệt danh phân giải qua danh bạ (§4.5); không đưa vào id thực thể dạng ASCII.
- CI phải có bài kiểm thử trọn chuỗi đường dẫn có dấu trên Windows (tạo kho → viết chương → kết chuyển → dựng lại bộ đệm).

### 2.2 Phương ngữ chống nhầm (ràng buộc quy phạm cho định dạng hệ thống ghi ra)

Ba lỗi trượt tay lớn khi tác giả không rành lập trình sửa YAML bằng tay là dấu câu toàn khổ, thụt lề, bất ngờ về kiểu dữ liệu. Mọi nội dung có cấu trúc do hệ thống ghi ra phải theo phương ngữ sau — tác giả cứ sửa theo dáng hệ thống viết thì khó sai:

- **Luôn trải phẳng**: front matter và `book.yaml` cấm ánh xạ lồng nhau, trường nào cũng ở tầng trên cùng.
- **Danh sách luôn dạng khối** (mỗi dòng một mục `- Vãn Vãn`), cấm dạng trên dòng `[a, b]` — dạng khối tự miễn nhiễm với dấu phẩy sai kiểu.
- **Giá trị nguy hiểm có dấu nháy**: khi ghi ra, chuỗi nào YAML có thể hiểu nhầm kiểu (dạng số thuần, dạng true/false/yes/no/có/không) tự thêm dấu nháy.
- Thụt lề thống nhất hai dấu cách; mã hóa UTF-8 không BOM.
- Nhiều bản ghi thì **luôn mỗi bản một tệp**, cấm tệp dữ liệu gộp chung — sửa hỏng một mục chỉ mất một mục, còn văn bản tự do về phần Markdown (dấu câu thoải mái), front matter chỉ chở ít trường ngắn trải phẳng.

## 3. book.yaml

Tệp YAML thuần duy nhất của cả repo: ít sửa, trải phẳng, dưới mười dòng.

```yaml
spec_version: "7.0"
Tên truyện: Tên truyện ví dụ
Thể loại: Huyền huyễn
Số chữ mục tiêu mỗi chương: 3000
Quy mô quyển: 40                 # giá trị tham khảo, không phải ràng buộc cứng
Mốc nền văn phong từ chương: 1   # khoảng chương làm mốc vân tay văn phong, tác giả đổi được
Mốc nền văn phong tới chương: 30
Số chương gác tối đa của lời hứa mạnh: 10     # vượt thì sáng đèn "nợ nhịp"
Giới hạn móc yếu liên tiếp: 3
Số bản nháp cho chương then chốt: 3           # chương đầu quyển/bước ngoặt/cao trào best-of-N
```

## 4. Bản-chốt/

Bản nháp ở không gian làm việc, nghiệm thu xong thì vào bản chốt — tên thư mục chính là mô hình trong đầu.

### 4.1 Tệp chương `Bản-chốt/Chính-văn/NNNN-Tên chương.md`

Tên tệp: số chương bốn chữ số đệm không + gạch ngang + tên chương. front matter mang hợp đồng của chương và tóm tắt kết chuyển — **chương tự mang bản ghi nghiệm thu của mình**, kiểm toán không cần bảng ngoài. Tệp này chỉ do settle ghi ra (tác giả sửa chính văn, không sửa front matter).

```markdown
---
Số chương: 152
Tên chương: Tuyết Bắc Cảnh
Quyển: 5
Góc nhìn: Lâm Vãn
Thời gian trong truyện: Đại Lịch năm 1023, mùng ba tháng mười một    # văn bản tự do, thống nhất toàn truyện
Số chữ: 3120
Lời hứa mở:
  - P-058
Lời hứa đẩy:
  - P-031
  - P-007
Lời hứa đền đáp:
  - P-019
Hợp đồng:                       # khẳng định hợp đồng tại thời điểm chấp nhận (đã nghiệm thu)
  - Lâm Vãn có bằng chứng thật đầu tiên về sự thật diệt môn
  - Mở P-058: lai lịch lão giả thần bí
  - Móc mạnh cuối chương: lệnh bài Huyền giai xuất hiện
---
Chính văn...
```

### 4.2 Thẻ nhân vật `Bản-chốt/Thiết-lập/Nhân-vật/<Tên chính>.md`

front matter là các trường có cấu trúc cho máy kiểm tra (trải phẳng, danh sách khối); phần thân là văn bản thiết lập tự do.

```markdown
---
Họ tên: Lâm Vãn
Biệt danh:
  - Vãn Vãn
  - Lâm sư muội
Trạng thái: còn sống      # còn sống/đã chết/mất tích/bị phong ấn...
Vị trí: cánh đồng tuyết Bắc Cảnh   # vị trí cuối cùng đã biết
Cảnh giới: Trúc Cơ tầng bảy        # thang đo xem Thế-giới-quan.md
Đang giữ:
  - Thanh Sương Kiếm
  - Lệnh bài Huyền giai
Chương thay đổi gần nhất: 152
---
## Thiết lập
...văn bản tự do...
## Quan hệ
...văn bản tự do, thay đổi quan hệ quan trọng cũng nên phản ánh trong dòng thời gian...
```

### 4.3 Chênh lệch thông tin `Bản-chốt/Thiết-lập/Chênh-lệch-thông-tin/<mã số>-<tên ngắn>.md`

Không theo dõi "mỗi nhân vật biết những sự kiện nào", chỉ đăng ký **chênh lệch thông tin đáng quản lý**, mỗi mục một tệp. Máy kiểm tra lộ bí mật = quét lời thoại/độc thoại nội tâm của nhân vật, so với từ khóa của chênh lệch thông tin mà họ không biết; máy kiểm tra câu thừa = kể lại cho độc giả thứ "độc giả đã biết". Nhu cầu "ai có mặt" của cảnh đông nhân vật do cột Có mặt của dòng thời gian (§4.4) bù đủ, không dựng thêm cơ chế.

```markdown
---
Người biết chuyện:
  - Đại trưởng lão
  - Lão giả thần bí
Độc giả đã biết: false
Chương đăng ký: 87
Từ khóa:                  # dùng để quét lộ bí mật
  - Đại trưởng lão
  - diệt môn
  - huyết thư
---
## Nội dung
Hung thủ diệt môn là Đại trưởng lão. Kẻ thi hành vụ thảm án năm đó là tử sĩ dưới trướng lão.
```

### 4.4 Dòng thời gian `Bản-chốt/Thiết-lập/Dòng-thời-gian.md`

Bảng Markdown append-only, mỗi lần settle thêm một dòng. **Cột Có mặt được để trống**: chương đời thường không cần điền, cảnh đông nhân vật, cảnh mưu mật nên điền — đây là nguồn dữ liệu duy nhất để về sau tra "ai từng thấy gì".

```markdown
| Chương | Thời gian trong truyện | Sự kiện trong một câu | Có mặt |
|----|----------|------------|------|
| 152 | Mùng ba tháng mười một năm 1023 | Lâm Vãn có được huyết thư ở Bắc Cảnh, lệnh bài Huyền giai xuất hiện | Lâm Vãn, Lão giả thần bí |
```

### 4.5 Danh bạ thực thể `Bản-chốt/Thiết-lập/Danh-bạ.md`

Chống "một người nhiều tên/một tên nhiều người". Bảng: `| Tên chính | Biệt danh | Loại | Chương xuất hiện đầu |`. Khi settle, máy so tên riêng mới trong chính văn với danh bạ, tên chưa đăng ký đưa vào thẻ nghiệm thu mời tác giả xác nhận (thực thể mới hay gõ nhầm).

### 4.6 Tầng trí nhớ `Bản-chốt/Trí-nhớ/`

- `Tóm-tắt-chương/NNNN.md`: ≤200 chữ, model tạo trước khi settle, **đặt vào thẻ nghiệm thu để tác giả liếc qua** (tiện tay sửa được), vào sổ theo giao dịch.
- `Tóm-tắt-quyển/Quyển-NN.md`: ≤500 chữ, tạo khi tổng kết quyển: tuyến chính tiến tới đâu, quan hệ thay đổi, danh sách lời hứa chưa đền đáp.
- "Khung xương toàn truyện" ở tầm dài hơn là **sản phẩm phái sinh**: ghép và nén từ tóm tắt quyển khi cần, không ghi ra đĩa.

## 5. Lời hứa `Dàn-ý/Lời-hứa/` (mỗi mục một tệp)

Trái tim của hệ thống. Phục bút, huyền niệm, tuyến tình cảm, kỳ vọng điểm sảng, cắm cờ đều thống nhất thành "lời hứa với độc giả". Tên tệp `P-031-Hung thủ diệt môn.md` (mã số-tên ngắn); front matter chỉ có sáu trường ngắn trải phẳng, mô tả, kế hoạch đền đáp, lý lịch đều là phần thân Markdown — tác giả thích viết sao thì viết.

```markdown
---
Loại: huyền niệm          # phục bút|huyền niệm|xung đột|tuyến quan hệ|cắm cờ|dọn nền điểm sảng
Độ mạnh: cao              # cao|trung bình|thấp
Trạng thái: đang chạy     # đang chạy|đã đền đáp|đã bỏ
Chương mở: 12
Hạn đền đáp: Quyển 7      # số quyển hoặc số chương; độ mạnh "cao" thì bắt buộc điền
Chương đẩy gần nhất: 152
---
## Mô tả
Thân phận hung thủ diệt môn.

## Kế hoạch đền đáp
Vạch trần trước mặt mọi người ở đại hội tông môn quyển bảy. Bắt buộc điền khi mở, tránh treo lơ lửng.

## Lý lịch
- Chương 12: mở
- Chương 87: đẩy — manh mối huyết thư xuất hiện
- Chương 152: đẩy — Lâm Vãn có bằng chứng thật
```

**Quy tắc kết chuyển (script thực thi, mức kiểm tra máy)**:

- Mỗi lần settle chương phải touch (mở/đẩy/đền đáp) ít nhất một lời hứa, không thì trả lại. **Quyền miễn trừ nằm ở thẻ quyết định**: khi chốt brief, tác giả tích được "chương này miễn kết chuyển lời hứa" (bắt buộc ghi lý do, ví dụ ngoại truyện thuần túy); model không được tự miễn.
- settle ghi vào tệp lời hứa = cập nhật front matter (trạng thái/chương đẩy gần nhất) + thêm một dòng vào lý lịch.
- Mở lời hứa mới phải có kế hoạch đền đáp; độ mạnh "cao" phải có hạn đền đáp.
- Nợ nhịp = độ mạnh "cao" và `chương hiện tại − chương đẩy gần nhất > số chương gác tối đa của lời hứa mạnh`, sáng đèn vàng đưa vào thẻ quyết định.
- Bỏ lời hứa phải để lại dòng lý do trong lý lịch (tác giả quyết bỏ hố cũng phải lưu vết).
- Góc nhìn mức sổ cái (danh sách tới hạn, nợ nhịp, thống kê) do `.cache/` và bảng tình thế cung cấp, **không duy trì tệp tổng hợp nào**.
- Chỉ số phái sinh (không dựng thêm cơ chế): độ mạnh điểm cắt = độ mạnh lời hứa chưa đền đáp ở cuối chương; rủi ro rời truyện = số nợ nhịp + số móc yếu liên tiếp.

## 6. Văn-phong/

### 6.1 Hiến pháp văn phong `Văn-phong/Hiến-pháp-văn-phong.md`

Toàn bộ hiểu biết của hệ thống về gu tác giả, tác giả xem và sửa được. front matter là phần cho máy dùng (danh sách khối; câu cửa miệng trải phẳng thành từng dòng "nhân vật: từ ngữ", không lồng):

```markdown
---
Từ cấm:
  - đồng tử co rụt
  - khóe miệng nhếch lên một nụ cười
Câu thức cấm:
  - 'không phải.*mà là'
Câu cửa miệng:
  - Lâm Vãn: tự xưng "bản cô nương"
---
## Luật thép
…
## Sở thích về nhịp
…
## Quy tắc từ các lần từ chối
- Đừng mở đầu bằng thời tiết (nguồn: ba lần từ chối ở chương 89/103/121)
```

Quy tắc vào hiến pháp theo trình tự "ba lần từ chối cùng loại → hệ thống đề nghị → tác giả xác nhận", mỗi quy tắc có ghi nguồn.

### 6.2 Kho câu hay `Văn-phong/Kho-câu-hay/`

Khi settle, nếu `diff(bản nháp model, bản cuối tác giả)` vượt ngưỡng (mặc định: một đoạn thay đổi > 30%), tự lưu "đoạn sau khi tác giả sửa + nhãn cảnh" làm mẫu. Khi kết xuất cảnh cùng loại thì chèn làm few-shot. Chia tệp theo cảnh: `Chiến-đấu.md`, `Đối-thoại.md`, `Tình-cảm.md`... Mỗi tệp giữ 20 mục gần nhất, mục cũ luân chuyển vào lưu trữ.

## 7. Không-gian-làm-việc/ và thẻ quyết định

Không gian làm việc mặc định gitignored toàn bộ — mọi thứ trước nấc cóc đều được phép mất; nơi về cuối cùng của hợp đồng là front matter của chương (§4.1). **Ai muốn giữ lịch sử bản nháp chỉ cần xóa dòng đó trong `.gitignore`**: settle vẫn dọn sạch không gian làm việc như thường, hành vi hệ thống không đổi, lịch sử do git tự giữ. Đây là yêu cầu quy phạm — hiện thực không được giả định không gian làm việc chưa bị git theo dõi.

`Thẻ-quyết-định.md` là giao diện duy nhất tác giả cần xem, cố định bốn đoạn:

```markdown
# Thẻ quyết định: Chương 152
## Tình thế (script tạo)
- Vị trí: quyển 5, chương 24/40
- Nợ nhịp: P-031 (cao, 12 chương chưa đẩy)
- Móc yếu liên tiếp: 2 chương
## Đề án
Đẩy P-031 (Lâm Vãn có bằng chứng thật), tiện tay mở P-058, cuối chương lệnh bài Huyền giai xuất hiện để cắt chương.
## Hợp đồng (chốt là có hiệu lực)
- [ ] Lâm Vãn có bằng chứng thật đầu tiên về sự thật diệt môn
- [ ] Mở P-058: lai lịch lão giả thần bí
- [ ] Móc mạnh cuối chương
## Phương án khác
Phương án B: chương này thuần tuyến tình cảm chuyển tiếp, P-031 đẩy sang chương sau (cái giá: nợ nhịp +1)
(Nếu cần miễn kết chuyển lời hứa, ghi lý do tại đây)
```

Tác giả chỉ có ba hành động: chấp thuận / sửa thẻ / chọn phương án khác. Sửa thẻ = sửa thẳng tệp này, hoặc nói một câu để hệ thống sửa (bất biến 9).

## 8. Giao dịch chương (vòng trong)

| # | Giai đoạn | Bên thực thi | Tác động lên tệp |
|---|------|--------|----------|
| 1 | brief | script đọc tình thế | Tạo `Không-gian-làm-việc/Thẻ-quyết-định.md` |
| 2 | chốt | **tác giả** | Đoạn hợp đồng của thẻ quyết định được cố định |
| 3 | pack | script | Dựng `Không-gian-làm-việc/Gói-ngữ-cảnh.md`: tình thế + hợp đồng + lát cắt dữ kiện + ranh giới chênh lệch thông tin + kết các chương gần + danh sách chống lặp + neo văn phong |
| 4 | kết xuất | model (ngữ cảnh sạch) | `Không-gian-làm-việc/Bản-nháp-*.md`; chương then chốt best-of-N |
| 5 | kiểm tra máy | script | So khẳng định hợp đồng, quét lộ bí mật (chênh lệch thông tin), từ cấm/lặp, so tên riêng mới với danh bạ, số chữ. **Không đạt thì trả thẳng về bước 4, không làm phiền tác giả** |
| 6 | đánh giá theo ống kính | model ×3 (ngữ cảnh mới riêng) | Ống kính độc giả (có sảng không/đoạn nào muốn lướt), ống kính biên tập (cấu trúc và tính thương mại), ống kính dữ kiện (chỉ giải thích kết quả kiểm tra máy) → `Không-gian-làm-việc/Báo-cáo-đánh-giá/` |
| 7 | nghiệm thu | **tác giả** | Thẻ nghiệm thu = bản nháp + ba câu đánh giá + tên riêng mới chờ xác nhận + **tóm tắt chương (liếc qua, sửa được)**. Hành động: chấp nhận / sửa xong rồi chấp nhận / trả lại |
| 8 | settle | script, **nguyên tử** | Xem dưới |

**Một commit của settle gồm**: bản nháp → `Bản-chốt/Chính-văn/` (front matter ghi hợp đồng và kết chuyển lời hứa); thay đổi `Thiết-lập/` (vị trí/trạng thái/cảnh giới/đang giữ/chênh lệch thông tin/danh bạ/dòng thời gian); kết chuyển các tệp `Dàn-ý/Lời-hứa/` liên quan (cập nhật front matter + thêm lý lịch); `Trí-nhớ/Tóm-tắt-chương/` (bản chốt trong thẻ nghiệm thu); thu hoạch `Văn-phong/Kho-câu-hay/` (nếu kích hoạt); dọn sạch không gian làm việc.

**Quy ước commit message** (tiền tố ASCII là giao thức máy, tiện `git log --grep`):

```text
ch(152): Tuyết Bắc Cảnh

Lời hứa: +P-058 ~P-031 ~P-007 $P-019     # + mở ~ đẩy $ đền đáp
Thiết lập: Lâm Vãn.Vị trí=cánh đồng tuyết Bắc Cảnh; Chênh lệch thông tin+S-021
```

## 9. Vòng giữa, vòng ngoài và giao dịch ngoại lệ

- **Tổng kết quyển** `vol(05): tổng kết và quy hoạch quyển sau`: kiểm toán lời hứa (danh sách mở/thu/quá hạn của quyển) → `Trí-nhớ/Tóm-tắt-quyển/` → trao đổi với tác giả để ra `Dàn-ý/Dàn-ý-quyển/Quyển-06.md` → tiện quét cơ hội phục bút (model nêu 3-5 ứng viên "chôn được ở quyển này, nổ sau N quyển", phải trích nút xa cụ thể của tổng cương, tác giả tích rồi mới tạo tệp lời hứa).
- **Kiểm tra sức khỏe** (tự chạy mỗi 50 chương): báo cáo trôi dạt vân tay văn phong so với khoảng mốc nền + nợ xấu lời hứa + mục mồ côi trên dòng thời gian → báo cáo vào không gian làm việc, không vào sổ; tác giả quyết kéo về hay cập nhật mốc nền.
- **retcon**: `retcon(87): sửa thiết lập cảnh giới của Đại trưởng lão` — giao dịch tường minh, được sửa bản chốt, commit message phải nêu lý do, thiết lập/lời hứa đồng bộ, lưu vết kiểm toán.
- **Phát hiện sửa tay**: mỗi lần khởi động, `git status` thấy bản chốt/dàn ý có sửa tay chưa kết chuyển → thẻ quyết định hỏi một câu "kết chuyển không", xác nhận xong thì `fix(thiết lập): …` vào sổ. **Hệ thống thích nghi với tác giả, không báo lỗi.**
- **Rẽ nhánh tương lai**: tác giả muốn thử tuyến khác → `git branch what-if/xxx`, mỗi nhánh suy diễn dàn ý 3 chương, đọc xong thì merge hoặc xóa nhánh.

## 10. Máy trạng thái tình thế (một cửa vào)

Khi khởi động, hệ thống xét theo thứ tự, trúng thì dừng:

| Thứ tự | Điều kiện | Bước tiếp |
|----|------|--------|
| 0 | Có tệp nguồn phân giải thất bại | **Thẻ sửa chữa**: chỉ tới đúng dòng, hiện ngữ cảnh, model đề nghị cách sửa giữ nguyên ý đồ, tác giả xác nhận. Dấu hai chấm/phẩy toàn khổ nằm ở vị trí cấu trúc (sau khóa, ngăn danh sách) là lỗi chắc chắn, được sửa trước rồi chỉ báo không hỏi. **Không bao giờ sập kèm stack trace** |
| 1 | Bản chốt/dàn ý có sửa tay chưa kết chuyển | Đề nghị kết chuyển kiểu fix |
| 2 | Không gian làm việc có giao dịch chưa xong | Tiếp từ giai đoạn bị ngắt |
| 3 | Chương vừa kết là chương cuối quyển | Tổng kết quyển |
| 4 | Số chương tới kỳ kiểm tra sức khỏe | Thẻ kiểm tra sức khỏe |
| 5 | Còn lại | brief chương mới (bước 1 vòng trong) |

8 lệnh cũ đều hóa vào thành các giai đoạn của trạng thái trên. Tác giả chỉ cần một cửa vào và chữ "tiếp tục".

## 11. Bộ đệm phái sinh `.cache/index.db`

Sản phẩm phái sinh bền vững duy nhất được phép, gitignored, xóa lúc nào cũng được. Truy vấn đầu tiên sẽ dựng lại, bộ dựng lại chỉ đọc tệp nguồn Bản-chốt/Dàn-ý/Văn-phong. Bảng (miền máy, tên tiếng Anh): `chapters` (front matter trải ra), `promises`, `secrets`, `entities` (danh bạ), `fingerprints` (lịch sử vân tay văn phong). **Bộ dựng lại chính là hiện thực tham chiếu của định dạng** — dựng lại được trọn vẹn nghĩa là định dạng tự nhất quán.

## 12. Ánh xạ chuyển đổi (v6 → v7, script chạy một lần)

| v6 | v7 |
|----|----|
| `Chính-văn/` | `Bản-chốt/Chính-văn/` (bổ sung front matter, trường hợp đồng ghi "chuyển đổi") |
| `Thiết-lập/` | `Bản-chốt/Thiết-lập/` (thẻ nhân vật bổ sung front matter) |
| `Dàn-ý/` (tổng cương, dàn ý quyển) | `Dàn-ý/Tổng-cương.md`, `Dàn-ý/Dàn-ý-quyển/` |
| plot_threads / foreshadowing / chase_debt / reading_power | Tạo từng tệp trong `Dàn-ý/Lời-hứa/` |
| `.webnovel/state.json` | Trải một lần vào `Bản-chốt/Thiết-lập/` |
| `summaries/` | `Bản-chốt/Trí-nhớ/` |
| project_memory patterns / scratchpad | `Văn-phong/Hiến-pháp-văn-phong.md` (người duyệt qua một lượt rồi mới vào hiến pháp) |
| Chuỗi commit `.story-system/` | Khi chuyển đổi nén thành một commit khởi đầu, thư mục gốc lưu trữ chỉ đọc |
| index.db / vectors.db / projection_log | Xóa (index vào `.cache/` dựng lại; vector là plugin tùy chọn) |

## 13. Danh sách không làm

- ❌ Tệp dữ liệu YAML gộp chung (nhiều bản ghi thì luôn mỗi bản một tệp Markdown)
- ❌ Bảng nhật ký sự kiện và projection witnesses theo từng sự kiện (đã được Chênh-lệch-thông-tin/ + cột Có mặt của dòng thời gian thay thế)
- ❌ Kho vector bền vững (tìm kiếm ngữ nghĩa = plugin tùy chọn, không bao giờ là đường chính để gọi lại dữ kiện)
- ❌ Dịch vụ thường trú (Dashboard đổi thành bản tin tĩnh theo nhu cầu, chỉ đọc story repo)
- ❌ Tự dựng chuỗi commit / projection_log / scratchpad
- ❌ Model tự do chấm "văn hay dở" (loại trừ rõ trong trách nhiệm của ống kính)
- ❌ Chế độ tự động hoàn toàn không người trông

## 14. Ghi chép quyết định

### 0.1 → 0.2

| # | Câu hỏi | Quyết định | Người quyết | Lý do |
|---|------|------|--------|------|
| 1 | Ngôn ngữ thư mục | Toàn bộ thư mục và trường tác giả nhìn thấy dùng ngôn ngữ của tác giả; giao thức máy giữ ASCII | Tác giả | Người dùng đều là tác giả truyện mạng; thuế mã hóa hấp thụ bằng ràng buộc cứng §2.1 |
| 2 | Không gian làm việc có vào git? | Mặc định không; xóa một dòng `.gitignore` là vào được, hiện thực phải tương thích cả hai trạng thái | Claude | Mặc định giữ sự gọn gàng "trước nấc cóc vứt được", nhu cầu phức tạp chỉ cần một dòng công tắc |
| 3 | Chênh lệch thông tin giản hóa có đủ dùng? | Giữ đăng ký gọn nhẹ; dòng thời gian thêm cột "Có mặt" tùy chọn để phủ nhu cầu cảnh đông | Claude | Một cột dữ liệu so với cả cơ chế projection sự kiện, chi phí chênh hai bậc |
| 4 | Tóm tắt chương ai chốt? | Vào thẻ nghiệm thu cho tác giả liếc qua, sửa được, vào sổ theo giao dịch | Tác giả | Tóm tắt là nguồn của trí nhớ tầm xa, sai một mục làm bẩn mấy trăm chương sau |
| 5 | Mỗi chương bắt buộc kết chuyển lời hứa | Giữ kiểm tra máy cứng; quyền miễn trừ ở thẻ quyết định, thuộc về tác giả, bắt buộc ghi lý do | Claude | Quy tắc cứng mới có ý nghĩa, nhưng miễn trừ là quyết định về gu, thuộc về người chứ không thuộc model |

### 0.2 → 0.3 (nguyên do: tác giả chất vấn "YAML có tiện cho tác giả sửa không")

| # | Câu hỏi | Quyết định | Người quyết | Lý do |
|---|------|------|--------|------|
| 6 | YAML gộp chung không an toàn cho người không rành lập trình | Lời hứa và chênh lệch thông tin tách thành "mỗi mục một Markdown + front matter phẳng"; YAML thuần duy nhất của repo là book.yaml | Tác giả nêu, Claude thiết kế | Ba kiểu trượt tay dấu câu toàn khổ/thụt lề/kiểu dữ liệu; bán kính nổ thu từ cả sổ cái về một mục; văn bản tự do trở về phần thân |
| 7 | Phòng trượt tay | Phương ngữ chống nhầm (§2.2): luôn trải phẳng, danh sách khối, giá trị nguy hiểm có dấu nháy | Claude | Tác giả sửa theo dáng hệ thống ghi ra, khó sai |
| 8 | Đỡ khi trượt tay | Phân giải lỗi thì ra thẻ sửa chữa (§10 trạng thái 0), không sập; lỗi cấu trúc do dấu câu toàn khổ được sửa trước một cách tất định | Claude | Hệ thống luôn có LLM túc trực, đây là tấm đỡ mà phần mềm thường không có |
| 9 | Đường trị tận gốc | "Hội thoại chính là trình soạn thảo" vào hiến pháp (bất biến 9) | Claude | Tác giả từ đầu tới cuối không cần học YAML |

### 0.3 → 0.4

| # | Câu hỏi | Quyết định | Người quyết | Lý do |
|---|------|------|--------|------|
| 10 | Tên dịch "chính điển" gượng gạo | Thư mục ô ngoài cùng đổi tên thành `Bản-chốt/`, cấu trúc không đổi (phương án khác: kéo phẳng tầng trên cùng, "chính sử") | Tác giả | Sát cách nghĩ của tác giả: bản nháp ở không gian làm việc, nghiệm thu xong thì vào bản chốt |
