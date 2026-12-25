# Thiết kế tầng trải nghiệm thân thiện với tác giả: lõi kỹ thuật + lớp vỏ tác giả

- Ngày: 2026-06-07
- Trạng thái: bản thảo v2 · đã gộp sau kiểm chứng chéo hai chiều
- Chân dung tác giả mục tiêu: **tác giả truyện mạng đã dùng Claude Code nhưng không phải lập trình viên** — biết gõ `/webnovel-write`, nhưng bị thuật ngữ, thông báo lỗi và quy trình dài làm nản
- Hướng đã chọn: hướng C "tái cấu trúc hướng tới tác giả", lấy hướng B "tầng trình bày cho tác giả" làm nền, triển khai theo từng kỳ
- Định vị và phân công: spec này là **đặc tả phân tầng sản phẩm** (phân tầng / trách nhiệm thành phần / ranh giới / lằn ranh đỏ); tài liệu đi kèm `docs/architecture/author-friendly-reporting-plan-2026-06-07.md` (codex plan) là **kế hoạch triển khai kỹ thuật** (Phase / tệp / test / thứ tự thi công). Hai bản bổ sung nhau, dùng kèm nhau, không phải chọn một.

---

## 1. Bối cảnh và vấn đề

`webnovel-writer` có một chuỗi dữ kiện kỹ thuật chặt chẽ: `Story System → cửa kiểm tra (write-gate) → CHAPTER_COMMIT → projection`, cộng thêm RAG và trí nhớ dài hạn. Chuỗi này bảo đảm tính nhất quán "viết tới mấy trăm chương vẫn không vỡ", là giá trị cốt lõi của sản phẩm.

Vấn đề nằm ở chỗ: **chuỗi này phun nguyên xi ngôn ngữ kỹ thuật, quá trình kỹ thuật, lỗi kỹ thuật vào mặt người viết.** Thứ tác giả thật sự chạm phải không phải "công cụ viết được thiết kế tinh tế", mà là các đầu ra dành cho lập trình viên như `preflight`, `write-gate prewrite/precommit/postcommit`, `projection_status`, `CHAPTER_COMMIT accepted/rejected`, `mainline_ready=false`.

Người dùng đã bày tỏ rõ mong muốn cải thiện ở bốn nhóm điểm đau (chọn cả bốn):

| Điểm đau | Trải nghiệm thật của tác giả |
|------|----------------|
| Tiến độ như hộp đen | Viết một chương mà Claude tuôn cả màn hình lệnh và JSON, không biết đang làm gì, có bình thường không, còn bao lâu |
| Báo lỗi đọc không hiểu, không cứu được | Báo lỗi nói nguyên nhân kỹ thuật, không cho tác giả biết "giờ nên gõ lệnh nào / sửa tệp nào" |
| Báo cáo thẩm định khó dùng | Báo cáo mỗi chương nặng kỹ thuật, dài, khó nắm nhanh "chương này được chưa, có cần sửa không, sửa đâu" |
| Thuật ngữ gây nản | Hợp đồng / commit / projection / cửa kiểm tra / commit accepted... xuyên suốt, tác giả không có mô hình tư duy tương ứng, sinh cảm giác xa cách |

## 2. Nhận định cốt lõi

Đây **không phải bốn vấn đề riêng, mà là bốn mặt cắt của cùng một khoảng trống**:

> Hệ thống thiếu một **"tầng giao diện tác giả"** — dịch dữ kiện kỹ thuật thành ngôn ngữ tác giả, nén quá trình kỹ thuật thành tiến độ mà tác giả quan tâm, ánh xạ lỗi kỹ thuật thành bước tiếp theo tác giả làm được, kết xuất sản phẩm thẩm định thành kết luận để tác giả ra quyết định.

| Điểm đau | Bản chất | Tầng này bổ sung gì |
|------|------|------------|
| Tiến độ như hộp đen | Ngôn ngữ quá trình chưa được dịch | Nén dây chuyền nhiều bước thành các mốc của tác giả |
| Lỗi không cứu được | Lỗi chưa dịch + không chỉ lối ra | Mã lỗi → lời dễ hiểu + hành động tiếp theo; chạy lại là chạy tiếp được |
| Báo cáo thẩm định khó dùng | Kết quả chưa dịch + không làm theo được | Một câu kết luận + nhiều nhất 3 mục "sửa thế nào", chi tiết kỹ thuật chỉ mở khi cần |
| Thuật ngữ gây nản | Khái niệm chưa dịch | Bảng đối chiếu thuật ngữ thống nhất |

Kết luận: cốt lõi của phương án là **thêm một tầng dịch/trình bày giữa chuỗi kỹ thuật và tác giả, nguồn dữ kiện kỹ thuật không đổi một chữ**. Không hy sinh sự chặt chẽ kỹ thuật, phía tác giả thì thay hẳn bộ mặt.

## 3. Mục tiêu và phi mục tiêu

**Mục tiêu**
- Để tác giả mục tiêu khi dùng hằng ngày mặc định không chạm trực tiếp ngôn ngữ, quá trình và lỗi kỹ thuật.
- Khi có lỗi, tác giả luôn nhận được "lời dễ hiểu + bước tiếp theo nên làm", và chạy lại cùng một lệnh là tự chạy tiếp.
- Kết luận thẩm định đọc hiểu được trong ba giây và dựa vào đó để quyết định.
- Thuật ngữ thống nhất, dễ hiểu xuyên suốt.

**Phi mục tiêu (YAGNI)**
- Không viết lại bất kỳ logic hay cấu trúc dữ liệu nào của lõi kỹ thuật (Story System / cửa kiểm tra / commit / projection / RAG).
- Không đổi tên các lệnh `/webnovel-*` hiện có, không phá thói quen người dùng và tài liệu sẵn có.
- Không giảm cường độ kiểm tra nhất quán vì tác giả không rành kỹ thuật.
- **Không đưa vào bất kỳ UI mới nào** (không bảng gập, không thanh tiến độ, không nút bấm). Lớp vỏ tác giả chỉ nằm ở lời nhắc văn bản, quy chuẩn Skill, Python helper, tệp log.
- Không làm "vòng lặp lớn tự sửa lỗi" (xem §8).

## 4. Ràng buộc và lằn ranh đỏ

Hai nguyên tắc xuyên suốt:

1. **Giấu với tác giả ≠ nới lỏng kiểm tra, cũng ≠ im lặng.** Mọi gate vẫn chạy, vẫn chặn như thường, tính đúng đắn của chuỗi dữ kiện không nhượng bộ. Việc hệ thống đã tự xử lý (như chạy bù projection) **bắt buộc phải nói rõ trong báo cáo cuối**, tuyệt đối không im lặng; khác biệt chỉ ở "mặc định không chủ động bày chi tiết kỹ thuật, không ngắt tác giả vì chuyện nhỏ trong quá trình".
2. **C lấy B làm nền, triển khai ba kỳ.** Mỗi kỳ giao giá trị độc lập, rủi ro tăng dần, dừng được bất cứ lúc nào, tránh vỡ trận một lần.

> Về "ranh giới năng lực của Claude Code": thiết kế này không giả định host có UI gập, thanh tiến độ, tác vụ nền hay nút đồ họa. Mọi việc "giấu chi tiết kỹ thuật" đều thực hiện bằng **Skill ràng buộc in ít + Python helper kết xuất báo cáo rút gọn**, không phải kiểu gập ở mức giao diện.

## 5. Kiến trúc: lõi kỹ thuật + lớp vỏ tác giả

Ba tầng. Tác giả chỉ làm việc với tầng trên cùng, lõi kỹ thuật lui về hậu trường. Lớp vỏ tác giả **không phải chương trình mới/giao diện mới**, mà là tên gọi chung của bốn thứ: quy chuẩn lời nhắc trong Skill + Python helper + đầu ra văn bản + log.

```
┌─────────────────────────────────────────────┐
│  Vỏ tác giả (Author Shell) ← vật mang: Skill+helper+văn bản+log │
│  · Đuôi chỉ dẫn: "Tiếp theo bạn có thể…"          │
│  · Gọi lệnh theo việc (chỉ lời nhắc, không đổi tên lệnh) │
│  · Mục tự xử lý được: không làm phiền, nhưng báo cáo cuối phải nêu │
│  · Mặc định không bày chi tiết kỹ thuật: xem mốc + kết luận, cần thì đưa đường dẫn/lệnh │
├─────────────────────────────────────────────┤
│  Tầng trình bày/dịch (Author Layer) ← nền, không xâm lấn │
│  · Quy chuẩn báo tiến độ  · Bảng ánh xạ lỗi→hành động (catalog) │
│  · Góc nhìn tác giả của thẩm định  · Bảng thuật ngữ │
├─────────────────────────────────────────────┤
│  Lõi kỹ thuật (Engine)  ← không đổi một chữ       │
│  Story System · cửa kiểm tra · commit · projection · RAG │
└─────────────────────────────────────────────┘
```

## 6. Thiết kế thành phần

Bảy thành phần đơn trách nhiệm, giao độc lập được, xếp theo kỳ. Mỗi thành phần đều nêu rõ điểm triển khai kỹ thuật trong codex plan.

### 6.1 Bảng đối chiếu thuật ngữ (Glossary) · Kỳ một
- **Trách nhiệm**: nguồn sự thật duy nhất cho từ kỹ thuật → từ của tác giả + một câu giải thích cho tác giả; các thành phần còn lại đều dẫn về nó.
- **Tiêu thụ**: không (bản thân là kho từ).
- **Tạo ra**: bảng từ được kiểm soát, ví dụ: hợp đồng→hồ sơ thiết lập, nộp/commit→ghi sổ lưu hồ sơ, projection→đồng bộ tới các nơi, cửa/gate→chốt tự kiểm, `mainline_ready`→hồ sơ của truyện đã sẵn sàng chưa.
- **Phụ thuộc**: không. Là đế của ba món còn lại.
- **Hình thái triển khai**: tệp nguồn sự thật duy nhất (`references/author_glossary.md` hoặc `author_glossary.json` có cấu trúc), prompt SKILL và đầu ra script thống nhất dẫn về đó, cấm mỗi nơi tự chế cách dịch. §5 của codex plan đã đưa bảng dịch ban đầu, gộp vào thành phần này.

### 6.2 Quy chuẩn báo tiến độ (Progress Narration) · Kỳ một
- **Trách nhiệm**: nén dây chuyền viết chương thành các mốc của tác giả và định nghĩa mẫu câu chữ.
- **Tiêu thụ**: bước hiện tại của quy trình viết chương.
- **Tạo ra**: tác giả chỉ thấy "tra phần trước → viết chính văn → khám → ghi sổ lưu hồ sơ → xong".
- **Phụ thuộc**: bảng thuật ngữ.
- **Hình thái triển khai**: viết vào quy ước báo tiến độ của từng lệnh nhiều bước, quy định mỗi mốc báo lúc nào, báo gì. **Mặc định không chủ động bày lệnh kỹ thuật và JSON** (nhờ Skill ràng buộc in ít + helper kết xuất gọn, không phải UI gập); **thông tin thất bại bắt buộc phải nổi lên**. Tương ứng §8 của codex plan.

### 6.3 Bảng ánh xạ lỗi→hành động (Error Catalog) · Kỳ một
- **Trách nhiệm**: ánh xạ lỗi đã biết thành "mô tả dễ hiểu + hành động tiếp theo + mức nghiêm trọng". Thành phần có giá trị cao nhất của phương án (bên codex khi rà soát đồng ý nên đưa vào).
- **Tiêu thụ**: mã lỗi hoặc đặc trưng do `preflight` / `write-gate` / `doctor`... tạo ra.
- **Tạo ra**: ví dụ `mainline_ready=false` → "Truyện này chưa lập hồ sơ, hãy chạy `/webnovel-init` trước".
- **Phụ thuộc**: bảng thuật ngữ.
- **Hình thái triển khai**: `error_catalog.py` + `author_error_catalog.json`; không trúng mục nào thì hạ cấp thành "báo lỗi trung thực + chỉ tới `/webnovel-doctor`", tuyệt đối không sập hay dịch bừa.

### 6.4 Góc nhìn tác giả của thẩm định (Review Author View) · Kỳ một
- **Trách nhiệm**: kết xuất góc nhìn tác giả bên trên báo cáo thẩm định hiện có.
- **Tiêu thụ**: review_result do `review-pipeline` tạo ra (gồm `blocking_count`, v.v.).
- **Tạo ra**: đầu báo cáo có một câu kết luận (✅ đạt / ⚠️ nên sửa / ⛔ bắt buộc sửa) + nhiều nhất 3 mục "sửa thế nào" làm theo được, chi tiết kỹ thuật xếp bên dưới (mở khi cần, không phải UI gập mà là chia đoạn khi dàn trang).
- **Phụ thuộc**: bảng thuật ngữ; cấu trúc sản phẩm thẩm định hiện có.
- **Hình thái triển khai**: khâu kết xuất báo cáo của `review_pipeline.py` thêm đoạn góc nhìn tác giả, không đổi reviewer schema, không đổi logic phán định.

### 6.5 Đuôi chỉ dẫn (Next-Step Advisor) · Kỳ hai
- **Trách nhiệm**: trả lời "giờ tôi nên làm gì". **Quyết định: nhúng vào phần kết của từng lệnh**, không thêm lệnh cửa vào riêng (bên codex khi rà soát đồng ý phán đoán này).
- **Tiêu thụ**: phase và bước tiếp theo do `project-status` xuất ra.
- **Tạo ra**: chạy xong mỗi lệnh thì thêm lời nhắc theo định dạng thống nhất, ví dụ "Tiếp theo bạn có thể **viết chương sau** `/webnovel-write 5`". Tự nhiên nằm trong đoạn ba "đề nghị bước tiếp theo" của báo cáo ba đoạn trong codex plan.
- **Phụ thuộc**: bảng thuật ngữ; `project-status`.
- **Hình thái triển khai**: là một phần của `user_report.py`, được phần kết của từng lệnh gọi, xuất định dạng thống nhất + lệnh sao chép được.

### 6.6 Gọi lệnh theo việc (Task Language) · Kỳ hai
- **Trách nhiệm**: diễn đạt hành động bằng ngôn ngữ công việc của tác giả, giảm gánh nặng "nhớ 8 tên lệnh".
- **Tiêu thụ**: đề nghị bước tiếp theo của đuôi chỉ dẫn.
- **Tạo ra**: lời nhắc trình bày bằng ngôn ngữ công việc (mở truyện mới / viết chương sau / xem chương này thế nào / tra một thiết lập), kèm tên lệnh gốc.
- **Phụ thuộc**: đuôi chỉ dẫn; bảng thuật ngữ.
- **Hình thái triển khai**: chỉ ánh xạ ở tầng lời nhắc, **giữ nguyên tên lệnh `/webnovel-*`**, không làm lệnh bí danh thật.

### 6.7 Mục tự xử lý được + mặc định không bày chi tiết kỹ thuật (Auto-handled & Quiet) · Kỳ ba
- **Trách nhiệm**: giữ phần tự xử lý có giới hạn mà hệ thống đã có; mặc định không làm phiền tác giả vì chuyện nhỏ trong quá trình; mặc định không chủ động bày chi tiết kỹ thuật.
- **Tiêu thụ**: phân loại của danh mục lỗi; tín hiệu lỗi quá trình có thể thử lại.
- **Tạo ra**: projection lỗi→tự retry, thiếu hợp đồng→emit lại... **vẫn giữ nguyên**, nhưng **không ngắt tác giả giữa chừng + báo cáo cuối phải nêu đã xử lý gì + chi tiết ghi vào log**; mặc định chỉ thấy mốc và kết luận, cần thì đưa đường dẫn/lệnh.
- **Phụ thuộc**: danh mục lỗi; quy chuẩn báo tiến độ; báo cáo cuối.
- **Hình thái triển khai**: gắn hành động vào nhóm "tự xử lý được" của danh mục lỗi, chịu ràng buộc ranh giới ở §8. **Không làm vòng lặp lớn tự sửa lỗi**; "khôi phục khi lỗi" thật sự dựa vào việc tác giả chạy lại → chạy tiếp lũy đẳng (xem §8, hiện thực kỹ thuật dẫn §9 của codex plan).

## 7. Luồng dữ liệu

Tầng dịch là **chỉ đọc + kết xuất lại, tuyệt đối không chen vào đường ghi của chuỗi kỹ thuật**.

```
Chuỗi kỹ thuật vẫn tạo sản phẩm dữ kiện như thường
(state.json / review_result.json / JSON của gate / mã lỗi / projection_log.jsonl)
        │  (chỉ đọc)
        ▼
Tầng dịch  tra bảng thuật ngữ / danh mục lỗi / quy chuẩn góc nhìn thẩm định  → kết xuất thành ngôn ngữ tác giả
        │
        ▼
Tác giả thấy lời dễ hiểu; "bước tiếp theo" họ chọn cuối cùng vẫn gọi lệnh kỹ thuật gốc
```

**Nguồn dữ kiện luôn là sản phẩm kỹ thuật, không phải sản phẩm dịch.** Dịch sai thì sửa tầng dịch là xong, dữ liệu bên dưới chưa từng bị đụng — đây là bảo đảm kỹ thuật cho "giấu mà không nới lỏng kiểm tra", đồng thời giúp tầng dịch kiểm thử và thay thế độc lập được.

## 8. Xử lý lỗi và ranh giới khôi phục

Lỗi chia ba loại xử lý khác nhau, tương ứng phân loại bất thường của codex plan (đã tự xử lý / nên xác nhận / bắt buộc xử lý):

1. **Tự xử lý được (không làm phiền tác giả, nhưng phải nói rõ)** — chỉ giới hạn ở lỗi quá trình lũy đẳng, thử lại được, không chạm nội dung của tác giả (projection lỗi→retry, thiếu hợp đồng→emit lại). Trong quá trình không ngắt tác giả, **báo cáo cuối nêu trung thực đã xử lý gì, có ảnh hưởng kết quả không**, chi tiết ghi log. **Tuyệt đối không im lặng.**
2. **Mời tác giả quyết định (nổi lên + cho lựa chọn hữu hạn)** — liên quan chọn bỏ nội dung hoặc không đảo ngược được (blocking khi thẩm định sửa không xong, commit bị rejected vì `missed_nodes`) → nói rõ bằng lời dễ hiểu + 2-3 lựa chọn hữu hạn (chấp nhận / tự sửa tay / bỏ).
3. **Báo lỗi trung thực + đường cầu cứu** — cấp độ môi trường phụ thuộc (chưa cấu hình RAG key, thiếu phụ thuộc Python) → nói lời dễ hiểu + chỉ tới `/webnovel-doctor`.

**Khôi phục khi lỗi = chạy lại là chạy tiếp (hấp thụ §9 của codex plan).** Tác giả không phải nhớ lệnh chạy bù; chạy lại đúng lệnh đó, hệ thống dựa vào "tiêu chí hoàn thành đáng tin" nhận ra bước đã xong, chạy tiếp từ điểm lỗi, không ghi đè thành quả đã có. Bản đầu chỉ phủ `/webnovel-write`.

**Ranh giới mà khi chạy lại phải dừng hỏi tác giả (§9.5 của codex, hoàn toàn đồng ý):**
- Chính văn đã bị sửa tay → hỏi: dùng tiếp hay viết lại (**tuyệt đối không ghi đè phần tác giả tự sửa**).
- Dàn ý chương cập nhật sau chính văn → hỏi: giữ chính văn cũ hay phác thảo lại.
- Chương đã accepted mà lại chạy lại → hỏi: viết lại hay chỉ xem trạng thái.

**Lằn ranh đỏ**: tuyệt đối không tự bỏ qua kiểm tra, không giả rejected thành accepted, không nuốt lỗi ảnh hưởng tính đúng đắn của dữ kiện, không âm thầm sửa (đã sửa thì phải nói). **Không làm vòng lặp lớn tự sửa lỗi** (danh sách trắng tự chữa rất dễ phình thành điểm lỗi mới, tỷ lệ rủi ro/lợi ích tệ nhất, cả hai bên rà soát độc lập đều bác).

## 9. Chiến lược kiểm chứng

Kiểm hành vi, không kiểm câu chữ theo mặt chữ (khớp định hướng "test là đầu dò, không phải ràng buộc" của dự án):

- **Đầu dò trung thực**: cùng một sản phẩm kỹ thuật, đầu ra sau dịch phải giữ được dữ kiện then chốt (đạt/không đạt, thiếu nút nào, số blocking), không được bóp méo hay làm mất.
- **Độ phủ danh mục lỗi**: mã lỗi lạ tự hạ cấp thành "báo lỗi trung thực", không sập, không dịch bừa.
- **Đầu dò không im lặng**: việc đã tự xử lý (như chạy bù projection) phải xuất hiện trong báo cáo cuối, không được bị nuốt.
- **Đầu dò ranh giới chạy tiếp**: các tình huống như chính văn bị sửa tay / dàn ý chương cập nhật sau chính văn / đã accepted thì khi chạy lại phải dừng hỏi tác giả, không tự ý ghi đè.

## 10. Lộ trình triển khai theo kỳ

| Kỳ | Phạm vi | Sản phẩm giao | Điều kiện kết thúc |
|----|------|--------|----------|
| Một (nền) | Bốn món của tầng dịch | Bảng thuật ngữ, quy chuẩn báo tiến độ, danh mục lỗi, góc nhìn tác giả của thẩm định | Bốn món lên sóng và qua đầu dò trung thực/độ phủ; không xâm lấn lõi kỹ thuật |
| Hai (nửa trên lớp vỏ) | Đuôi chỉ dẫn + gọi lệnh theo việc | Phần kết của mọi lệnh thống nhất lời nhắc "bước tiếp theo", ánh xạ ngôn ngữ công việc | Phần kết của mỗi lệnh đưa đúng bước tiếp theo; tên lệnh gốc không đổi |
| Ba (nửa dưới lớp vỏ) | Nêu rõ mục tự xử lý + mặc định không bày chi tiết kỹ thuật + chạy lại là chạy tiếp | Mục tự xử lý ghi vào báo cáo, mặc định trình bày gọn, `/webnovel-write` chạy lại chạy tiếp được | Đầu dò không im lặng/ranh giới chạy tiếp đều đạt; góc nhìn mặc định chỉ thấy mốc và kết luận |

Mỗi kỳ giao độc lập, dừng được bất cứ lúc nào. Thứ tự này khớp thứ tự ưu tiên của codex plan (xem §11).

## 11. Kết luận kiểm chứng chéo hai chiều và phương án gộp

**Đính chính một suy đoán của chính mình**: mục 11 của spec v1 từng đoán codex plan "tập trung reporting, phạm vi hẹp hơn". Đọc toàn văn thì suy đoán này **sai** — phạm vi codex plan rất rộng, chạy tiếp từ điểm dừng, giao thức trả về của subagent, trình bày thời gian, log che thông tin nhạy cảm đều đã phủ, ở các mặt này còn đầy đủ và dễ triển khai hơn spec này.

**Đồng thuận đạt được qua kiểm chứng chéo hai chiều (hai bản làm độc lập + rà soát lẫn nhau):**

- Điểm chung: không đụng lõi kỹ thuật, chỉ làm tầng trình bày; dịch thuật ngữ/nhắc quá trình/lỗi dễ hiểu/đề nghị bước tiếp theo là cốt lõi; vấn đề không im lặng, không giả rejected thành accepted; ưu tiên dẫn dắt bằng runtime/dữ liệu có cấu trúc hơn là prompt thuần; tác giả mặc định không xem chi tiết kỹ thuật nhưng vẫn giữ log để tra lỗi.
- Spec này mạnh hơn: Error Catalog, Review Author View, Next-Step Advisor (nhúng phần kết), gọi lệnh theo việc, chia kỳ tiết chế hơn — bên codex rà soát đồng ý, đề nghị đưa vào plan của họ.
- Codex plan mạnh hơn (spec này đã hấp thụ): báo cáo cuối thống nhất ba đoạn + bốn trạng thái, chạy tiếp từ điểm dừng/run ledger, giao thức trả về của subagent, trình bày thời gian, log che thông tin nhạy cảm, độ mịn Phase 0-7 thi công được.
- Các rủi ro của spec này mà codex chỉ ra và đã sửa trong v2: ① "gập lại" đổi thành "mặc định không chủ động bày chi tiết kỹ thuật" (CC không có UI gập); ② "tự chữa âm thầm" đổi thành "tự xử lý được nhưng phải nói rõ"; ③ "lớp vỏ tác giả" chốt vật mang là quy chuẩn Skill + helper + văn bản + log, chặn phình phạm vi.

**Phân công sau khi gộp**: spec này định **phân tầng sản phẩm** (phân tầng / trách nhiệm thành phần / ranh giới / lằn ranh đỏ), codex plan định **triển khai kỹ thuật** (Phase / tệp / test / thứ tự thi công). Điểm gộp bảy thành phần của spec này vào codex plan xem "Hình thái triển khai" của từng thành phần.

**Thứ tự ưu tiên thực hiện sau khi gộp (đã khớp với rà soát của codex):**
1. Bảng thuật ngữ làm nguồn sự thật duy nhất
2. Error Catalog
3. Review Author View
4. Next-Step Advisor
5. Quy chuẩn nhắc quá trình
6. `user_report` helper
7. Chạy tiếp từ điểm dừng / run ledger
8. Danh sách trắng mục tự xử lý được (tiết chế nhất, làm cuối)

## 12. Rủi ro và câu hỏi mở

- **Rủi ro: tầng dịch trôi lệch so với lõi kỹ thuật.** Khi phía kỹ thuật thêm mã lỗi/trường sản phẩm mới, danh mục lỗi và góc nhìn tác giả phải đồng bộ theo; có "không trúng thì hạ cấp trung thực" đỡ phía dưới, nhưng cần đưa việc đồng bộ vào kiểm tra phát hành.
- **Rủi ro: rút gọn tiến độ che mất tình trạng kẹt thật.** Sau khi mặc định không bày chi tiết kỹ thuật, phải bảo đảm tín hiệu thất bại chắc chắn nổi lên, việc tự xử lý chắc chắn vào báo cáo (đầu dò không im lặng ở §9 bảo đảm).
- **Câu hỏi mở: vật mang của bảng thuật ngữ** (quy chuẩn markdown thuần hay dữ liệu có cấu trúc + kiểm tra) — ảnh hưởng khả năng kiểm thử, để kế hoạch hiện thực quyết.
- **Câu hỏi mở: danh sách trắng tự xử lý cụ thể gồm mã lỗi nào** — ưu tiên thấp nhất, trước khi vào kỳ ba thì đánh giá từng mục theo mục thật trong danh mục lỗi, thà thiếu chứ không ẩu.
