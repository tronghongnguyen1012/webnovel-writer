# Kế hoạch cải tạo báo cáo thân thiện với tác giả và khả năng nhìn thấy bất thường

> Ngày: 2026-06-07
> Trạng thái: bản nháp v2 · đã đối chiếu với `docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md`
> Phạm vi: tiếp nối bảy thành phần "lớp vỏ dành cho tác giả / tầng giao diện tác giả" của spec, thống nhất báo cáo cuối của `init / plan / write / review`, giao thức trả về của subagent, danh mục lỗi, góc nhìn tác giả khi thẩm định, gợi ý bước tiếp theo, phân loại bất thường, trình bày thời gian và thuật ngữ thân thiện với tác giả; tạm bỏ thống kê token
> Nguyên tắc cốt lõi: vấn đề không được im lặng, đã tự xử lý thì phải nói, chi tiết kỹ thuật mặc định ẩn, báo cáo cuối hướng tới tác giả chứ không phải nhật ký kỹ thuật; nhân kỹ thuật giữ nguyên
> Cách triển khai: dùng hợp đồng Skill / Agent để cố định hành vi trước, rồi dùng runtime helper gom định dạng, tránh để đầu ra trôi dạt vì chỉ dựa vào prompt

---

## 0. Quan hệ với spec sản phẩm

Kế hoạch này là bản triển khai kỹ thuật của `docs/superpowers/specs/2026-06-07-author-friendly-experience-design.md`, không đặt thêm một bộ quy ước sản phẩm khác.

Phân công như sau:

| Tài liệu | Phụ trách gì | Không phụ trách gì |
|---|---|---|
| Spec sản phẩm | Định nghĩa phân tầng "nhân kỹ thuật + lớp vỏ tác giả", bảy thành phần, lằn ranh đỏ khi khôi phục lỗi, giá trị từng đợt | Không đi vào tệp, kiểm thử và thứ tự thi công cụ thể |
| Kế hoạch này | Đưa bảy thành phần vào Skill / Agent / runtime helper / kiểm thử / tài liệu | Không định nghĩa lại mục tiêu sản phẩm, không nới lằn ranh đỏ của spec |

Ranh giới chung sau khi đối chiếu:

- Nhân kỹ thuật như Story System, `write-gate`, `chapter-commit`, projection, RAG không đổi ngữ nghĩa, không giảm độ chặt kiểm tra.
- Mặc định tác giả thấy cột mốc, kết luận, ảnh hưởng và bước tiếp theo; lệnh kỹ thuật, JSON, schema, traceback mặc định ghi vào nhật ký hoặc phần chi tiết kỹ thuật.
- Tự xử lý chỉ giới hạn ở vấn đề thuộc quy trình, lũy đẳng, thử lại được, không đụng nội dung tác giả; báo cáo cuối phải nói đã xử lý gì, không được im lặng.
- Không thêm UI, nút bấm, thanh tiến độ, bí danh lệnh hay vòng lặp lớn tự sửa lỗi.

Bảy thành phần nằm ở đâu trong kế hoạch này:

| Thành phần trong spec | Vị trí trong kế hoạch này |
|---|---|
| Bảng đối chiếu thuật ngữ | §5 nguồn sự thật duy nhất; Phase 1 đưa vào bảng từ có cấu trúc trước |
| Quy ước thông báo tiến độ | §8 tính dễ dùng của quy trình; Phase 5A |
| Bảng ánh xạ lỗi → hành động | §15 phân loại bất thường + Phase 4 runtime helper; thêm `error_catalog.py` và `author_error_catalog.json` |
| Góc nhìn tác giả khi thẩm định | §16 helper / kết xuất trong `review_pipeline.py`; Phase 4 ưu tiên nối `review` |
| Phần đuôi dẫn đường | §4 phần thứ ba của báo cáo ba phần; là phần giao sớm trong §20 thứ tự thi công khuyến nghị |
| Diễn đạt lệnh theo việc cần làm | §4 / §19 / §23 gợi ý bước tiếp theo; chỉ đổi lời nhắc, không thêm bí danh |
| Mục có thể tự xử lý + mặc định không hiện chi tiết kỹ thuật | §3.2-3.4, §11, §15, §21; trước đợt ba chỉ giải thích và ghi nhật ký, không mở rộng danh sách cho phép |

## 1. Mục tiêu

Kế hoạch này đổi trải nghiệm bàn giao của `webnovel-writer` từ "chạy xong quy trình rồi để agent chính tự tổng kết" thành "lần nào cũng có một phiếu báo ổn định, dễ đọc, đáng tin cho tác giả".

Sản phẩm cốt lõi:

1. Thống nhất quy ước báo cáo cuối: mọi Skill chính đều kết thúc bằng báo cáo ba phần cố định, mở đầu bằng một câu trạng thái tổng.
2. Ràng buộc thân thiện với tác giả trên toàn cục: dùng ngôn ngữ của tác giả, ít thuật ngữ, không im lặng, tự xử lý thì phải nói, chi tiết kỹ thuật mở ra khi cần.
3. Mẫu báo cáo theo giai đoạn: lần lượt bổ sung yêu cầu báo cáo cuối của `/webnovel-init`, `/webnovel-plan`, `/webnovel-write`, `/webnovel-review`.
4. Giao thức trả về của subagent: quy trình chính gom được trạng thái, vấn đề, phần tự xử lý và thời gian của `context-agent`, `reviewer`, `data-agent`, `deconstruction-agent`.
5. Phân loại bất thường: mọi vấn đề đều xếp vào "đã tự xử lý / nên xác nhận / phải xử lý", nhấn mạnh việc subagent thất bại, bị bỏ qua, thử lại và đầu ra không đầy đủ.
6. Nhìn thấy thời gian: ghi thời gian đã trôi qua và thời gian của bước then chốt; khi lâu không tiến triển thì nêu nguyên nhân có thể và có ảnh hưởng kết quả không, không hứa thời gian hoàn thành cố định.
7. Dịch thuật ngữ: từ kỹ thuật mặc định được dịch thành ngữ nghĩa viết truyện mà tác giả hiểu.
8. Runtime helper: thêm helper báo cáo thống nhất, ưu tiên dùng đầu ra có cấu trúc sẵn có như `project-status`, `doctor`, `write-gate`, `review-pipeline`, `chapter-commit`, `projection_log`.
9. Tính dễ dùng của quy trình: trong lúc chạy dài, cung cấp tiến độ rõ ràng, ít hỏi xác nhận, trạng thái khôi phục được và giải thích chỗ kẹt bằng lời tác giả hiểu.
10. Tiếp tục từ điểm dừng: khi chạy lại cùng lệnh chính, nhận ra bước đã hoàn thành và tiếp từ điểm dừng tin cậy gần nhất, thay vì bắt tác giả nhớ lệnh chạy bù.
11. Phân xử tương tác: vấn đề bắt buộc người dùng xử lý thì ưu tiên đưa lựa chọn hữu hạn, giảm gánh nặng "tự đi sửa tệp".
12. Truy nguồn kỹ thuật: báo cáo cho tác giả giữ gọn gàng, đồng thời ghi chi tiết kỹ thuật vào nhật ký trên máy để tiện báo lỗi và tìm nguyên nhân.
13. Danh mục lỗi: ánh xạ mã lỗi runtime thành nguyên nhân, ảnh hưởng và hành động tiếp theo mà tác giả hiểu.
14. Góc nhìn tác giả khi thẩm định: đầu báo cáo thẩm định có một câu kết luận và tối đa 3 gợi ý sửa làm được ngay.
15. Gợi ý bước tiếp theo: mỗi lệnh chính kết thúc đều có lời giải thích theo việc cần làm và lệnh chép được, không thêm bí danh lệnh.

---

## 2. Bối cảnh

Quy trình tầng dưới của dự án hiện đã khá đầy đủ:

- `project-status` xác định được giai đoạn dự án và bước tiếp theo.
- `doctor` kiểm tra sức khỏe theo giai đoạn.
- `write-gate` đã bao phủ ba ranh giới: trước khi viết, trước khi commit, sau khi commit.
- `review-pipeline` chuẩn hóa kết quả thẩm định, tạo báo cáo và ghi vào kho.
- `chapter-commit` tạo dữ kiện sau khi viết và dẫn động các projection state / index / summary / memory / vector.
- `projection_log` định vị được trạng thái projection.

Vấn đề không phải là thiếu kiểm tra, mà là kết quả các kiểm tra này chưa được dịch ổn định cho tác giả:

1. Định dạng câu trả lời cuối không ổn định, lần nào tác giả cũng phải tự đoán lại "rốt cuộc xong chưa".
2. Chi tiết kỹ thuật, JSON, đầu ra lệnh dễ bị phơi ra trực tiếp, gánh nặng đọc lớn.
3. Một số lần hạ cấp, bỏ qua, thử lại hoặc tự xử lý chỉ tồn tại bên trong quy trình, báo cáo cuối chưa chắc đã nói.
4. Thành bại, độ đầy đủ của đầu ra và thời gian của subagent chưa được tổng hợp thống nhất.
5. Tiêu chuẩn thành công của bốn quy trình chính `init / plan / write / review` thì rõ, nhưng yêu cầu "bàn giao cho tác giả thế nào" chưa đủ rõ.
6. Trong quy trình dài, tác giả chưa chắc biết đang ở bước nào, vì sao phải chờ, có cần can thiệp không, ngắt giữa chừng có tiếp tục được không.
7. Sau lỗi ngẫu nhiên, tác giả thường phải hiểu các bước nội bộ và lệnh chạy bù, chi phí khôi phục hơi cao.
8. Vấn đề bắt buộc người dùng phân xử dễ thành "báo lỗi rồi thoát + giải thích dài", chưa được gom thành lựa chọn rõ ràng.

Đợt cải tạo này không viết lại mạch viết chính, không thêm vòng lặp lớn tự sửa lỗi; trọng tâm là bổ sung "tầng bàn giao mà tác giả hiểu được".

---

## 3. Nguyên tắc thiết kế

### 3.0 Ranh giới năng lực của Claude Code

Mọi cải tạo phải dựa trên năng lực Claude Code đã có và năng lực runtime mà plugin này hiện thực được, không bịa ra UI, tác vụ nền hay cơ chế tương tác mà host không có.

Năng lực đã có thể dựa vào:

- Skill dùng `SKILL.md` để ràng buộc quy trình và đầu ra cuối.
- Quy trình chính dùng được công cụ `Agent` của Claude Code để gọi subagent đã đăng ký.
- Quy trình chính dùng được `AskUserQuestion` để phân xử việc then chốt, với điều kiện frontmatter của Skill đó đã cho phép và môi trường host hỗ trợ.
- Quy trình chính đọc, ghi và chạy script của plugin bằng các công cụ như `Read` / `Write` / `Edit` / `Bash`.
- Runtime của plugin đọc ghi `.webnovel/`, `.story-system/`, nhật ký và sản phẩm trung gian qua Python CLI.

Năng lực không được giả định:

- Không được giả định Claude Code có thanh tiến độ thời gian thực, nút bấm đồ họa, hàng đợi tác vụ nền hay menu chọn gốc trong terminal.
- Không được giả định subagent tự trả về siêu dữ liệu có cấu trúc; phải thực hiện bằng giao thức trong prompt và ghi chép của quy trình chính.
- Không được giả định chạy lại Skill là tự nhiên tiếp tục từ điểm dừng; việc đó phải do runtime của plugin đọc sản phẩm, run ledger và kết quả gate để thực hiện.
- Không được giả định AskUserQuestion gánh được biểu mẫu phức tạp; lựa chọn phân xử nên giữ 2-3 mục ngắn.
- Không được giả định nhật ký, thời gian, điểm khôi phục tự có; chúng phải do script hoặc quy trình chính ghi rõ ràng.

Vì vậy, "lời nhắc trong quá trình" ở kế hoạch này là câu nhắc ngắn mà quy trình chính in ra ở nút then chốt; "phân xử tương tác" là lựa chọn hữu hạn dựa trên `AskUserQuestion` hoặc câu hỏi trong hội thoại thường; "tiếp tục từ điểm dừng" là năng lực kiểm tra tệp và trạng thái của runtime plugin, không phải động cơ quy trình có sẵn của Claude Code.

### 3.1 Thân thiện với tác giả, không khoe kỹ thuật

Mặc định dùng cách nói tác giả hiểu được, không in thẳng các từ kỹ thuật như `subagent`, `artifact`, `projection`, `schema`, `runtime contract`.

Khi cần, có thể giữ đường dẫn tệp và lệnh trong chi tiết vấn đề, nhưng mặc định nói ảnh hưởng trước:

```text
"Lưu dữ kiện câu chuyện của chương này" thất bại, sẽ ảnh hưởng việc tra cứu chương này đã xảy ra gì về sau.
```

Chứ không phải:

```text
data-agent artifact schema_error: extraction_result missing accepted_events
```

### 3.2 Vấn đề không được im lặng

Các trường hợp sau bắt buộc có mặt trong báo cáo cuối:

- Gọi subagent thất bại.
- subagent bị người dùng chọn chế độ bỏ qua.
- Đầu ra của subagent không đầy đủ.
- Bỏ qua reviewer hoặc `--minimal` ghi no-review artifact.
- Thiếu ba kết quả của data-agent hoặc schema không đạt.
- Bất kỳ giai đoạn nào của `write-gate` failed.
- `chapter-commit` rejected。
- projection failed / pending / missing。
- RAG hạ cấp.
- Sao lưu thất bại.
- Thời gian bất thường.

### 3.3 Đã tự xử lý thì phải nói

Những việc hệ thống đã tự làm phải nói ngắn gọn, gồm:

- Tự chạy bù projection.
- Tự hạ cấp về tìm kiếm từ khóa.
- Tự áp dụng các xử lý điểm không gây chặn trong danh sách cho phép, ví dụ chỉnh định dạng hoặc sửa lỗi chính tả rõ ràng.
- Tự ghi đè no-review artifact cũ.
- Tự khởi tạo Git hoặc lùi về sao lưu cục bộ.

Không cần kể toàn bộ quá trình, chỉ cần nói "đã xử lý gì, có ảnh hưởng kết quả không".

### 3.4 Chi tiết kỹ thuật mặc định ẩn

Báo cáo cuối ưu tiên kết luận và ảnh hưởng. Chỉ khi người dùng cần xử lý mới đưa đường dẫn, lệnh hoặc loại lỗi.

### 3.5 Runtime trước, prompt dự phòng

Trạng thái nào runtime xác nhận được thì không dựa vào phán đoán bằng lời của agent chính.

Helper báo cáo cuối ưu tiên dùng dữ liệu có cấu trúc:

- `project-status --format json`
- `doctor --format json`
- `write-gate --format json`
- `review-pipeline` payload
- `chapter-commit` payload
- `projection_log`
- subagent run summary

Tài liệu Skill chỉ quy định "bắt buộc báo cáo gì", không để từng Skill tự chế định dạng báo cáo.

### 3.6 Tính dễ dùng của quá trình cũng là một phần bàn giao

Báo cáo cuối chỉ giảm được "cảm giác bất định sau khi kết thúc", không giải quyết được nỗi lo trong lúc chạy.

Quy trình dài phải luôn để tác giả biết bốn điều:

1. Đang làm bước nào.
2. Bước này đại khái sẽ tạo ra gì.
3. Có cần tác giả quyết định không.
4. Nếu kẹt thì kẹt ở đâu, có ảnh hưởng thành quả đã có không.

Lời nhắc trong quá trình phải ngắn, ít thuật ngữ, ít làm phiền. Mặc định hệ thống tự tiến hành, chỉ ngắt người dùng khi thật sự ảnh hưởng hướng sáng tác, tính nhất quán dữ kiện hoặc an toàn tệp.

### 3.7 Khôi phục nên ưu tiên tự động

"Nói cho tác giả cách khôi phục" là mức tối thiểu, "tác giả chạy lại đúng lệnh đó là tự tiếp tục" mới là mục tiêu.

Quy trình chính nên từng bước đạt lũy đẳng:

- Sản phẩm đã hoàn thành và đáng tin thì không tạo lại.
- Sau khi lỗi, giữ chính văn, báo cáo thẩm định và kết quả trung gian đã có.
- Khi chạy lại cùng lệnh, kiểm tra trạng thái điểm dừng trước, rồi tiếp từ bước lỗi gần nhất.
- Chỉ khi sản phẩm hết hạn, tham số thay đổi hoặc người dùng yêu cầu viết lại rõ ràng mới chạy lại bước trước.

### 3.8 Truy nguồn kỹ thuật không làm phiền tác giả

Mặc định tác giả không thấy JSON, schema, traceback và nhật ký lệnh đầy đủ.

Nhưng hệ thống cần giữ tư liệu truy nguồn trên máy:

- Để người phát triển định vị vấn đề.
- Để người dùng báo sự cố không khôi phục được.
- Để runtime helper phán đoán điểm dừng và trạng thái bước.

Báo cáo thường chỉ có một dòng nhắc nhẹ:

```text
Nếu cần báo lỗi, có thể đính kèm .webnovel/logs/run_last.log.
```

---

## 4. Quy ước báo cáo cuối thống nhất

Đầu ra cuối của mọi Skill chính thống nhất như sau:

```text
Trạng thái tổng: Đã hoàn thành / Hoàn thành một phần / Cần bạn xử lý / Chưa hoàn thành.

I. Tệp đã tạo và mức độ hoàn thành
- ...

II. Vấn đề gặp phải và thời gian bất thường
- Đã tự xử lý: ...
- Nên xác nhận: ...
- Phải xử lý: ...
- Thời gian bất thường: ...

III. Gợi ý bước tiếp theo
- ...
```

Ý nghĩa các trạng thái:

| Trạng thái | Ý nghĩa |
|---|---|
| Đã hoàn thành | Giai đoạn hiện tại đủ sản phẩm, kiểm tra then chốt đạt, có thể sang bước tiếp theo |
| Hoàn thành một phần | Có sản phẩm chính, nhưng còn mục bỏ qua, hạ cấp, chưa xong hoặc vấn đề không gây chặn |
| Cần bạn xử lý | Kết quả hiện tại lưu được, nhưng người dùng bắt buộc phải xác nhận, phân xử hoặc bổ sung thông tin |
| Chưa hoàn thành | Thiếu sản phẩm then chốt hoặc lỗi gây chặn, không thể sang giai đoạn sau |

---

## 5. Bảng dịch thuật ngữ (nguồn sự thật duy nhất)

Việc dịch thuật ngữ không để mỗi Skill viết một bản, mà duy trì như nguồn sự thật duy nhất của Author Layer.

Bản đầu dùng dữ liệu có cấu trúc, để runtime helper và test prompt integrity dùng lại:

```text
webnovel-writer/references/author_glossary.json
```

Có thể bổ sung một bản tóm tắt Markdown để đọc tài liệu, nhưng hiện thực và kiểm thử chỉ lấy JSON làm chuẩn.

Quy tắc duy trì:

- Tài liệu Skill / Agent được trích dẫn thuật ngữ, nhưng không được tự chế cách dịch khác.
- `user_report.py`, `error_catalog.py`, góc nhìn tác giả khi thẩm định đều lấy cách nói thân thiện với tác giả từ cùng bảng thuật ngữ.
- Từ kỹ thuật mới chưa đăng ký thì mặc định giữ nguyên, và báo cáo ưu tiên giải thích ảnh hưởng; sau này bổ sung bảng từ, không dịch gượng tại chỗ.
- Test bảng từ chỉ kiểm tra thuật ngữ then chốt có tồn tại và có lời giải thích cho tác giả không, không khóa cứng toàn bộ câu chữ.

| Từ kỹ thuật | Cách nói thân thiện với tác giả |
|---|---|
| subagent | Trợ lý viết / trợ lý thẩm định / trợ lý sắp xếp tư liệu / trợ lý phân tích truyện |
| context-agent | Chuẩn bị trước khi viết |
| reviewer | Kiểm tra bài viết |
| data-agent | Lưu dữ kiện câu chuyện của chương này |
| deconstruction-agent | Phân tích tác phẩm tham khảo |
| artifact | Tệp kết quả trung gian |
| review_results | Kết quả kiểm tra bài viết |
| fulfillment_result | Tình hình hoàn thành mục tiêu chương này |
| disambiguation_result | Tên nhân vật/thiết lập nhập nhằng chờ xác nhận |
| extraction_result | Dữ kiện câu chuyện mới phát sinh trong chương này |
| chapter-commit | Nộp dữ kiện của chương này |
| projection | Cập nhật tư liệu truyện |
| state / index / summary / memory / vector | Trạng thái / chỉ mục / tóm tắt / trí nhớ dài hạn / kho tìm kiếm |
| blocking issue | Vấn đề ảnh hưởng việc viết tiếp |
| fallback | Tạm hạ cấp khi đọc |
| runtime contract | Yêu cầu viết của chương này |
| schema error | Định dạng kết quả trung gian chưa đầy đủ |
| pending | Chờ xác nhận |
| rejected | Dữ kiện của chương này chưa được nộp thành công |
| accepted | Dữ kiện của chương này đã được nộp thành công |

---

## 6. Phạm vi sửa đổi

### 6.1 Tài liệu Skill / Agent

- `webnovel-writer/skills/webnovel-init/SKILL.md`
- `webnovel-writer/skills/webnovel-plan/SKILL.md`
- `webnovel-writer/skills/webnovel-write/SKILL.md`
- `webnovel-writer/skills/webnovel-review/SKILL.md`
- `webnovel-writer/agents/context-agent.md`
- `webnovel-writer/agents/reviewer.md`
- `webnovel-writer/agents/data-agent.md`
- `webnovel-writer/agents/deconstruction-agent.md`

### 6.2 Runtime helper

Thêm mới:

- `webnovel-writer/references/author_glossary.json`
- `webnovel-writer/references/author_error_catalog.json`
- `webnovel-writer/scripts/data_modules/author_glossary.py`
- `webnovel-writer/scripts/data_modules/error_catalog.py`
- `webnovel-writer/scripts/data_modules/review_author_view.py`
- `webnovel-writer/scripts/data_modules/user_report.py`
- `webnovel-writer/scripts/data_modules/run_ledger.py`
- `webnovel-writer/scripts/data_modules/run_logger.py`
- `webnovel-writer/scripts/data_modules/tests/test_author_glossary.py`
- `webnovel-writer/scripts/data_modules/tests/test_error_catalog.py`
- `webnovel-writer/scripts/data_modules/tests/test_review_author_view.py`
- `webnovel-writer/scripts/data_modules/tests/test_user_report.py`
- `webnovel-writer/scripts/data_modules/tests/test_run_ledger.py`
- `webnovel-writer/scripts/data_modules/tests/test_run_logger.py`

Sửa đổi:

- `webnovel-writer/scripts/data_modules/webnovel.py`
- `webnovel-writer/scripts/review_pipeline.py`
- `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`
- `webnovel-writer/skills/webnovel-write/SKILL.md`

### 6.3 Kiểm thử prompt / hành vi

Sửa hoặc thêm:

- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- `webnovel-writer/evals/fixtures/behavior/fast.json`

---

## 7. Ánh xạ năng lực và ranh giới hiện thực

| Mục tiêu dễ dùng | Năng lực Claude Code dùng được | Plugin cần thêm / sửa | Không phụ thuộc |
|---|---|---|---|
| Lời nhắc trong quá trình | Quy trình chính in ngôn ngữ tự nhiên | Skill thêm yêu cầu nhắc ở nút then chốt | Thanh tiến độ thời gian thực |
| Quản lý kỳ vọng trước khi bắt đầu | Quy trình chính in lời giải thích ngắn ở đầu | Skill thêm mẫu tóm lược quy trình | Hệ thống ước lượng thời gian tác vụ nền |
| Báo cáo cuối | Câu trả lời cuối của quy trình chính | `user_report.py` kết xuất text/json | Claude Code tự định dạng |
| Tổng hợp trạng thái subagent | Gọi `Agent` + ghi chép của quy trình chính | Giao thức `SubagentRun` và phần tổng hợp của quy trình chính | subagent tự gửi telemetry |
| Phân loại bất thường | Quy trình chính đọc JSON của runtime | Logic phân loại trong `user_report.py` | Host tự phân loại lỗi |
| Ghi thời gian | Bấm giờ bằng Bash / Python hoặc quy trình chính ghi | run ledger / helper ghi thời gian từng bước | Bảng hiệu năng có sẵn của Claude Code |
| Tiếp tục từ điểm dừng | Bash chạy Python CLI, đọc ghi tệp trên máy | `run_ledger.py`, kiểm tra độ tin cậy sản phẩm, dùng lại gate | Động cơ resume có sẵn của Claude Code |
| Phân xử tương tác | `AskUserQuestion` hoặc câu hỏi trong hội thoại thường | Skill định nghĩa lựa chọn hữu hạn và nhánh xử lý | Nút bấm đồ họa / biểu mẫu phức tạp |
| Truy nguồn kỹ thuật | Python ghi nhật ký trên máy | `run_logger.py`, lọc thông tin nhạy cảm | Host tự xuất nhật ký |
| Lệnh tiếp theo | Văn bản báo cáo cuối | `user_report.py` điền lệnh gợi ý | Nút bấm một chạm |

Nguyên tắc hiện thực:

1. Dùng năng lực sẵn có của Skill / Agent / Bash / Python CLI để triển khai trước.
2. Năng lực nào cần runtime phán đoán đều phải có tệp trên máy, JSON hoặc đầu ra lệnh làm căn cứ.
3. Trải nghiệm nào trông giống UI chỉ được thể hiện bằng lời nhắc văn bản, câu hỏi hữu hạn hoặc báo cáo cuối, trừ khi sau này làm riêng phần Dashboard.
4. Không viết hành vi mà Claude Code chưa cam kết thành tiêu chuẩn nghiệm thu.

---

## 8. Thiết kế tính dễ dùng của quá trình

### 8.1 Mục tiêu

Để trong lúc quy trình chạy, tác giả không cần hiểu đường ống kỹ thuật bên trong mà vẫn biết:

- Hệ thống đang làm gì.
- Vì sao bước này cần thiết.
- Có còn đang tiến triển không.
- Khi nào cần tự mình quyết.
- Khi lỗi giữa chừng thì phần nào đã xong, tiếp tục từ đâu được.

Trải nghiệm quá trình không phải in ra từng lệnh, mà là tách quy trình dài thành các "việc đang làm" mà tác giả hiểu.

### 8.2 Quản lý kỳ vọng trước khi bắt đầu

Trước khi quy trình dài bắt đầu, đưa cho tác giả một tóm lược ngắn:

```text
Bắt đầu viết chương 13. Lần này sẽ qua: sắp xếp căn cứ -> phác thảo chính văn -> kiểm tra bài viết -> trau chuốt -> lưu dữ kiện câu chuyện của chương này -> cập nhật tư liệu và sao lưu.
Tốc độ của API, model và mạng rất khác nhau nên quy trình không hứa thời gian cố định; giữa chừng chỉ hỏi bạn khi gặp việc phân xử sáng tác hoặc xung đột dữ kiện.
```

Quản lý kỳ vọng phải có:

- Mục tiêu lần này.
- Các bước chính.
- Lời giải thích là không hứa thời gian cố định.
- Người dùng có cần ngồi canh bên cạnh không.

### 8.3 Định dạng lời nhắc thống nhất

Lời nhắc trong quá trình dùng câu ngắn, không quá hai dòng:

```text
Đang sắp xếp căn cứ viết cho chương này: sẽ đọc dàn ý chương, diễn biến gần đây và phục bút chưa thu hồi.
```

```text
Đang lưu dữ kiện câu chuyện của chương này: bước này sẽ cập nhật tóm tắt, trạng thái nhân vật và tư liệu tìm kiếm về sau.
```

Tránh:

```text
Running write-gate --stage precommit and validating artifacts...
```

### 8.4 Dịch tên giai đoạn

| Bước nội bộ | Tên trong lời nhắc |
|---|---|
| preflight | Kiểm tra môi trường dự án |
| placeholder-scan | Kiểm tra chỗ giữ chưa điền |
| story-system | Làm mới yêu cầu viết của chương này |
| write-gate prewrite | Kiểm tra trước khi viết |
| context-agent | Sắp xếp căn cứ viết |
| draft | Phác thảo chính văn |
| reviewer | Kiểm tra bài viết |
| review-pipeline | Tạo báo cáo kiểm tra |
| polish | Trau chuốt và trình bày |
| data-agent | Lưu dữ kiện câu chuyện của chương này |
| write-gate precommit | Kiểm tra trước khi nộp |
| chapter-commit | Nộp dữ kiện của chương này |
| write-gate postcommit | Xác nhận sau khi nộp |
| projections retry | Chạy bù cập nhật tư liệu truyện |
| backup | Sao lưu thành quả chương này |

### 8.5 Chiến lược ít hỏi xác nhận

Mặc định không ngắt tác giả, trừ các trường hợp sau:

| Bắt buộc hỏi | Lý do |
|---|---|
| Xác nhận phương án cuối của init | Sẽ ghi vào thiết lập cốt lõi của truyện mới |
| Chất lượng phân tích tác phẩm tham khảo chưa đủ nhưng người dùng muốn dùng | Có thể làm bẩn ý tưởng truyện mới |
| plan phát hiện xung đột tổng cương / thiết lập | Cần phân xử về sáng tác |
| write phát hiện blocking issue không sửa điểm được | Ảnh hưởng việc nộp tiếp chương này |
| data-agent có nhập nhằng độ tin cậy thấp và ảnh hưởng việc đưa dữ kiện vào kho | Trạng thái về sau có thể ghi sai |
| commit rejected mà người dùng vẫn muốn đi tiếp | Cần chấp nhận rủi ro rõ ràng |
| Phạm vi ghi tệp bất thường | Có thể làm bẩn chương hoặc dự án khác |

Không nên hỏi:

- Vấn đề thẩm định thường, không gây chặn; hệ thống xử lý được lúc trau chuốt.
- RAG hạ cấp nhưng không ảnh hưởng việc viết hiện tại.
- projection retry có thể tự chạy bù.
- Sao lưu hạ từ Git xuống sao lưu cục bộ và thành công.
- Chỉ là hơi lâu nhưng kết quả bình thường.

### 8.6 Nút tiến độ của quy trình dài

Mỗi Skill chính nên hiện tối đa 3-6 nút tiến độ, không hiện từng lệnh nội bộ.

`/webnovel-init`：

1. Thu thập phần cốt lõi của câu chuyện.
2. Sắp xếp ràng buộc sáng tạo.
3. Chờ xác nhận cuối.
4. Tạo tệp dự án.
5. Tạo tư liệu cơ bản cho mạch viết chính.
6. Kiểm chứng dự án đã sang được bước quy hoạch chưa.

`/webnovel-plan`：

1. Đọc tổng cương và trạng thái cốt truyện đã có.
2. Bổ sung mốc nền thiết lập.
3. Quy hoạch nhịp quyển và dòng thời gian.
4. Tách dàn ý chương.
5. Ghi ngược thiết lập mới.
6. Làm mới yêu cầu viết.

`/webnovel-write`：

1. Kiểm tra điều kiện trước khi viết.
2. Sắp xếp căn cứ viết.
3. Phác thảo chính văn.
4. Kiểm tra bài viết và trau chuốt.
5. Lưu dữ kiện câu chuyện của chương này.
6. Nộp, cập nhật tư liệu và sao lưu.

`/webnovel-review`：

1. Xác nhận các chương cần thẩm định.
2. Sắp xếp căn cứ thẩm định.
3. Thực hiện kiểm tra bài viết.
4. Tạo báo cáo thẩm định và ghi vào kho.
5. Nếu có vấn đề gây chặn thì chờ người dùng phân xử.

### 8.7 Phản hồi khi bị kẹt

Khi quy trình kẹt, đừng chỉ báo lỗi, mà phải nói ba điều:

1. Kẹt ở bước nào.
2. Đã hoàn thành những gì.
3. Khôi phục bước tiếp thế nào.

Ví dụ:

```text
Kẹt ở "Lưu dữ kiện câu chuyện của chương này": chính văn và báo cáo thẩm định đã xong, nhưng kết quả trích xuất dữ kiện thiếu trường tóm tắt.
Tôi sẽ chạy lại trợ lý sắp xếp tư liệu; nếu vẫn lỗi thì giữ chính văn và báo cáo thẩm định, không nộp dữ kiện chưa đầy đủ.
```

### 8.8 Nhắc trạng thái khôi phục được

Sau khi quy trình bị ngắt hoặc lỗi, báo cáo cuối và phản hồi trong quá trình đều phải nêu điểm khôi phục:

| Chỗ kẹt | Gợi ý khôi phục |
|---|---|
| context-agent thất bại | Bổ sung dàn ý chương / hợp đồng rồi chạy lại viết chương |
| Đã phác thảo mà review thất bại | Giữ chính văn, chạy lại kiểm tra bài viết |
| review có blocking | Sửa điểm hoặc người dùng phân xử rồi trau chuốt tiếp |
| Thiếu data-agent artifact | Chạy lại lưu dữ kiện câu chuyện của chương này |
| precommit failed | Sửa kết quả trung gian rồi chạy lại kiểm tra trước khi nộp |
| commit rejected | Sửa missed_nodes / pending / blocking rồi nộp lại |
| projection failed | Chạy bù `projections retry` |
| backup failed | Sao lưu tay hoặc chạy lại backup, không ảnh hưởng dữ kiện đã nộp |

### 8.9 Mức chi tiết tác giả tự chỉnh

Về sau có thể thêm tham số tùy chọn:

```text
--quiet      Chỉ hiện xác nhận then chốt và báo cáo cuối
--verbose    Hiện nút tiến độ, nguyên nhân bất thường và lệnh then chốt
```

Bản đầu không bắt buộc hiện thực tham số, nhưng tài liệu Skill nên theo trải nghiệm mặc định "lời nhắc gọn + báo cáo cuối chi tiết".

---

## 9. Thiết kế tiếp tục từ điểm dừng

### 9.1 Mục tiêu

Để sau lỗi ngẫu nhiên, tác giả không cần hiểu lệnh chạy bù nội bộ. Khi chạy lại cùng lệnh chính, hệ thống phải tự nhận ra bước đã hoàn thành và tiếp từ điểm dừng tin cậy gần nhất.

Ví dụ:

```text
Phát hiện lần trước chương 13 đã xong "Phác thảo chính văn" và "Kiểm tra bài viết", nhưng kẹt ở "Lưu dữ kiện câu chuyện của chương này".
Lần này sẽ tiếp từ "Lưu dữ kiện câu chuyện của chương này", không viết lại chính văn.
```

### 9.2 Nguồn trạng thái điểm dừng

Ưu tiên dùng lại sản phẩm và gate sẵn có:

| Bước | Căn cứ hoàn thành tin cậy |
|---|---|
| Kiểm tra trước khi viết | `write-gate prewrite ok=true` hoặc chạy lại và đạt |
| Căn cứ viết | `context-agent` trả về phiếu nhiệm vụ và chưa hết hạn |
| Phác thảo chính văn | Tệp chính văn của chương mục tiêu tồn tại và không rỗng |
| Kiểm tra bài viết | `review_results.json` ghi đúng chương mục tiêu, và `review-pipeline` đã tạo báo cáo |
| Trau chuốt | Chính văn được sửa muộn hơn báo cáo thẩm định, và không có bản ghi chặn anti-ai |
| Lưu dữ kiện | Có đủ ba data artifacts và `write-gate precommit` đạt |
| Nộp dữ kiện | Có tệp commit và status accepted |
| Cập nhật tư liệu | `write-gate postcommit` đạt, năm projection đều done/skipped |
| Sao lưu | backup trả về thành công hoặc có bản ghi sao lưu của chương này |

### 9.3 Run Ledger

Bản đầu có thể không thêm máy trạng thái phức tạp, nhưng nên thêm một sổ cái chạy gọn nhẹ:

```text
.webnovel/runs/write_ch0013.json
.webnovel/logs/run_last.log
```

`write_ch0013.json` lưu tiến độ cho máy đọc:

```json
{
  "schema_version": "webnovel-run-ledger/v1",
  "command": "webnovel-write",
  "chapter": 13,
  "started_at": "",
  "updated_at": "",
  "steps": [
    {"id": "draft", "label": "Phác thảo chính văn", "status": "done", "outputs": ["Chính-văn/Chương-0013.md"]},
    {"id": "data", "label": "Lưu dữ kiện câu chuyện của chương này", "status": "failed", "problem": "API timeout"}
  ]
}
```

`run_last.log` lưu chi tiết kỹ thuật:

- Lệnh.
- Tóm tắt đầu ra JSON.
- traceback。
- Ngoại lệ gốc của subagent.
- Thời gian.

Báo cáo cho tác giả không mở thẳng `run_last.log`, chỉ nhắc đường dẫn khi gặp sự cố không khôi phục được.

### 9.4 Chiến lược lũy đẳng

Khi chạy lại lệnh chính:

1. Phân giải `PROJECT_ROOT`, số chương và tham số chế độ trước.
2. Đọc run ledger và sản phẩm hiện có.
3. Kiểm tra bước đã hoàn thành còn đáng tin không.
4. Tiếp từ bước đầu tiên không đáng tin hoặc bị lỗi.
5. Nếu người dùng đổi tham số, chính văn bị sửa tay, dàn ý chương cập nhật muộn hơn chính văn, thì hỏi có chạy lại bước trước không.

### 9.5 Các nhánh tiếp tục bắt buộc phải hỏi

| Tình huống | Xử lý |
|---|---|
| Có chính văn nhưng lần này người dùng yêu cầu viết lại | Hỏi ghi đè / lưu bản khác / hủy |
| Dàn ý chương cập nhật muộn hơn chính văn | Hỏi dùng tiếp chính văn cũ hay phác thảo lại |
| Báo cáo thẩm định thuộc về chính văn cũ | Tự chạy lại thẩm định |
| commit đã accepted nhưng người dùng chạy viết lại cùng chương | Hỏi viết lại chương này hay chỉ xem trạng thái |
| backup thất bại nhưng commit đã xong | Tự chạy lại backup, không viết lại chính văn |

### 9.6 Triển khai theo giai đoạn

Giai đoạn đầu chỉ làm tiếp tục từ điểm dừng cho `/webnovel-write`, vì nó nhiều bước nhất và nhiều điểm lỗi nhất.

Về sau mở rộng:

- `/webnovel-plan`: tiếp tục theo lô, làm lại lô lỗi, không ghi đè cả quyển.
- `/webnovel-init`: trước khi người dùng xác nhận, phần hỏi đáp không ép tiếp tục; giai đoạn tạo tệp có thể bù theo tệp.
- `/webnovel-review`: trong khoảng chương, bỏ qua chương đã thẩm định mà chính văn chưa đổi.

---

## 10. Thiết kế phân xử tương tác

### 10.1 Mục tiêu

Khi gặp vấn đề bắt buộc người dùng xử lý, ưu tiên đưa lựa chọn hữu hạn, thay vì để tác giả tự hiểu lỗi và sửa tệp bằng tay.

### 10.2 Định dạng trình bày phân xử

```text
Cần bạn phân xử: pháp bảo của "Thẩm Chiếu" trong chương này xung đột với dàn ý.

Dàn ý ghi: Thanh Phong Kiếm
Chính văn viết: Tử Kim Hồ Lô

Hãy chọn cách xử lý:
1. Giữ dàn ý: tự sửa đoạn liên quan trong chính văn về "Thanh Phong Kiếm"
2. Dùng thiết lập mới: giữ "Tử Kim Hồ Lô", và ghi thay đổi thiết lập vào tư liệu truyện
3. Tôi tự xử lý: tạm dừng quy trình, sửa xong thì tiếp tục
```

### 10.3 Các loại phân xử chuẩn

| Loại | Lựa chọn |
|---|---|
| Xung đột thiết lập | Giữ thiết lập đã có / dùng thiết lập mới / tự xử lý |
| Xung đột dòng thời gian | Sửa chính văn theo dòng thời gian / chỉnh dòng thời gian / tự xử lý |
| Nhân vật OOC | Sửa chính văn theo hồ sơ nhân vật / cập nhật lý do nhân vật thay đổi / tự xử lý |
| Khử nhập nhằng độ tin cậy thấp | Dùng A / dùng B / tạm không đưa vào kho |
| commit rejected | Sửa rồi nộp lại / chấp nhận rủi ro nhưng không nộp / tự xử lý |
| Phạm vi ghi tệp bất thường | Hủy ghi / chỉ giữ tệp an toàn / xem chi tiết |

### 10.4 Quan hệ với AskUserQuestion

Trong môi trường Claude Code, ưu tiên dùng `AskUserQuestion` để phân xử việc then chốt.

Lựa chọn phải ngắn và nêu ảnh hưởng:

- Mục khuyến nghị để đầu tiên.
- Mỗi lựa chọn nói rõ sẽ sửa gì.
- Không đặt "Khác" làm lựa chọn cố định; người dùng tự bổ sung được.

### 10.5 Lằn ranh đỏ không được tự phân xử

Các trường hợp sau hệ thống không được tự ý quyết định:

- Đổi hướng năng lực lâu dài của nhân vật chính.
- Đổi thân phận phản diện cốt lõi.
- Đổi kết quả cao trào cuối quyển.
- Ghi nội dung tác phẩm tham khảo vào canon của truyện mới.
- Ghi đè chính văn người dùng đã sửa tay.
- Coi rejected commit như accepted để đi tiếp.

---

## 11. Truy nguồn kỹ thuật và nhật ký

### 11.1 Mục tiêu

Báo cáo cho tác giả giữ gọn gàng, tư liệu tìm lỗi kỹ thuật giữ đầy đủ.

### 11.2 Vị trí nhật ký

Gợi ý:

```text
.webnovel/logs/run_last.log
.webnovel/logs/runs/YYYYMMDD-HHMMSS-{command}.log
```

### 11.3 Nội dung nhật ký

Nhật ký gồm:

- Lệnh và tham số.
- Thư mục gốc dự án sau khi phân giải.
- Thời gian bắt đầu / kết thúc của từng nút tiến độ.
- subagent run summary。
- Tóm tắt đầu ra JSON của runtime.
- Traceback của ngoại lệ.
- `user-report --format json` cuối cùng.

Nhật ký không được chứa:

- API key。
- Nguyên văn `.env`.
- Bản nháp thiết lập cốt lõi của truyện mới mà người dùng chưa xác nhận ghi, trừ khi nó đã là đầu vào của lần chạy này.

### 11.4 Cách hiện trong báo cáo cuối

Chỉ hiện đường dẫn nhật ký trong các trường hợp:

- Chưa hoàn thành.
- Cần người dùng xử lý nhưng vấn đề khó mô tả.
- Người dùng dùng `--verbose`.

Ví dụ:

```text
Chi tiết kỹ thuật đã lưu: .webnovel/logs/run_last.log. Khi báo lỗi có thể đính kèm tệp này.
```

---

## 12. Phase 0: Kiểm tra mốc nền

### 12.1 Mục tiêu

Xác nhận trước ranh giới đầu ra của báo cáo, gate và agent hiện có, tránh cải tạo xong không biết định dạng trôi dạt từ đâu.

### 12.2 Đầu việc

- [ ] Ghi lại yêu cầu đầu ra cuối hiện tại của bốn Skill chính.
- [ ] Ghi lại định dạng đầu ra và trách nhiệm ghi tệp hiện tại của bốn agent.
- [ ] Ghi lại các trường JSON của `project-status`, `doctor`, `write-gate`, `review-pipeline`, `chapter-commit`.
- [ ] Ghi lại mã lỗi, câu repair, đặc điểm gate failure và trạng thái projection hiện có, làm tư liệu ban đầu cho `author_error_catalog.json`.
- [ ] Ghi lại các trường của `review-pipeline` dùng được cho góc nhìn tác giả: tổng điểm, số blocking, vấn đề theo chiều, mục gợi ý, đường dẫn báo cáo.
- [ ] Ghi lại các từ kỹ thuật đã xuất hiện trong tài liệu và Skill hiện tại, đối chiếu bỏ trùng với bảng thuật ngữ ở §5.
- [ ] Xác nhận trong bộ test hiện có, khẳng định nào ở mức câu chữ, khẳng định nào đổi được sang mức hành vi.

### 12.3 Nghiệm thu

- Đã liệt kê các nguồn dữ liệu có cấu trúc dùng lại được.
- Rõ vấn đề nào chỉ prompt mới ghi được, vấn đề nào runtime helper đọc được.
- Nguồn của các mục đầu tiên trong `author_glossary.json` và `author_error_catalog.json` rõ ràng, không đoán tại chỗ lúc hiện thực.

---

## 13. Phase 1: Hợp đồng báo cáo cuối của Skill

### 13.1 Mục tiêu

Dùng thay đổi nhỏ nhất để bốn quy trình chính tuân thủ định dạng thống nhất trong câu trả lời cuối.

### 13.2 `/webnovel-init`

Bắt buộc báo cáo:

- Thư mục dự án.
- `.webnovel/state.json`。
- `Thiết-lập/Thế-giới-quan.md`, `Thiết-lập/Hệ-thống-sức-mạnh.md`, `Thiết-lập/Hồ-sơ-nhân-vật-chính.md`, `Thiết-lập/Thiết-kế-phản-diện.md`.
- `Dàn-ý/Tổng-cương.md`.
- `.webnovel/idea_bank.json`。
- `.story-system/MASTER_SETTING.json`。
- Có dùng phần phân tích tác phẩm tham khảo không.
- Những gì chưa ghi vào canon trước khi người dùng xác nhận.
- Thông tin còn thiếu có ảnh hưởng plan về sau không.

Đầu việc:

- [ ] Thêm mục "Yêu cầu báo cáo cuối" vào `webnovel-init/SKILL.md`.
- [ ] Ánh xạ tiêu chuẩn thành công vào "báo cáo ba phần".
- [ ] Nêu rõ khi phân tích tác phẩm tham khảo thất bại, thiếu đầu vào hoặc chất lượng chưa đạt thì phải vào "Nên xác nhận / Phải xử lý".

### 13.3 `/webnovel-plan`

Bắt buộc báo cáo:

- `Dàn-ý/Quyển-{volume_id}-Bảng-tiết-tấu.md`.
- `Dàn-ý/Quyển-{volume_id}-Dòng-thời-gian.md`.
- `Dàn-ý/Quyển-{volume_id}-Dàn-ý-chi-tiết.md`.
- Thiết lập mới đã ghi ngược vào những tệp nào của bộ thiết lập.
- `Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json`.
- `master-outline-sync` đã xong chưa.
- `update-state` đã xong chưa.
- Hợp đồng Story System đã làm mới chưa.
- Placeholder, dòng thời gian, nối tiếp nút đã đạt chưa.

Đầu việc:

- [ ] Thêm mục "Yêu cầu báo cáo cuối" vào `webnovel-plan/SKILL.md`.
- [ ] Nêu rõ dòng thời gian quay ngược, BLOCKER, placeholder còn sót đều phải báo cáo.
- [ ] Nêu rõ khi chỉ làm lại lô lỗi thì phải nói phần đã tự xử lý.

### 13.4 `/webnovel-write`

Bắt buộc báo cáo:

- Đường dẫn tệp chính văn.
- Đường dẫn báo cáo kiểm tra bài viết.
- `.webnovel/tmp/review_results.json`。
- `.webnovel/tmp/fulfillment_result.json`。
- `.webnovel/tmp/disambiguation_result.json`。
- `.webnovel/tmp/extraction_result.json`。
- `.story-system/commits/chapter_{NNN}.commit.json`。
- Trạng thái cập nhật state / index / summary / memory / vector.
- Trạng thái sao lưu.
- Có thể viết tiếp chương sau không.

Đầu việc:

- [ ] Thêm mục "Yêu cầu báo cáo cuối" vào `webnovel-write/SKILL.md`.
- [ ] Nêu rõ các mục bỏ qua của `--fast` và `--minimal` đều phải nói.
- [ ] Nêu rõ khi `chapter-commit rejected` thì trạng thái cuối không được ghi "Đã hoàn thành".
- [ ] Nêu rõ khi có projection retry thì phải nói đã tự xử lý và kết quả.

### 13.5 `/webnovel-review`

Bắt buộc báo cáo:

- Tệp báo cáo thẩm định.
- `review_metrics.json`。
- `review_metrics` đã ghi vào kho chưa.
- Số vấn đề gây chặn.
- Trạng thái phân xử của người dùng.
- Nếu không có vấn đề gây chặn thì nêu rõ có thể viết tiếp.

Đầu việc:

- [ ] Thêm mục "Yêu cầu báo cáo cuối" vào `webnovel-review/SKILL.md`.
- [ ] Nêu rõ vấn đề blocking phải vào "Phải xử lý" hoặc "Nên xác nhận".
- [ ] Nêu rõ khi chỉ lưu báo cáo để xử lý sau thì trạng thái cuối là "Cần bạn xử lý" hoặc "Hoàn thành một phần".

---

## 14. Phase 2: Giao thức trả về của subagent

### 14.1 Mục tiêu

Để quy trình chính tổng hợp ổn định được trạng thái hoàn thành, vấn đề, phần tự xử lý và thời gian của từng subagent.

### 14.2 Giao thức thống nhất

Quy trình chính ghi một `SubagentRun` cho mỗi lần gọi subagent:

```json
{
  "name": "data-agent",
  "user_label": "Lưu dữ kiện câu chuyện của chương này",
  "status": "completed | partial | failed | skipped",
  "problems": [],
  "auto_handled": [],
  "needs_user_action": false,
  "duration_ms": 0,
  "outputs": []
}
```

Giải thích trường:

| Trường | Ý nghĩa |
|---|---|
| `name` | Tên agent |
| `user_label` | Tên thân thiện với tác giả |
| `status` | Trạng thái hoàn thành |
| `problems` | Vấn đề gặp phải |
| `auto_handled` | Phần đã tự xử lý |
| `needs_user_action` | Có cần người dùng xử lý không |
| `duration_ms` | Thời gian |
| `outputs` | Sản phẩm then chốt đã tạo hoặc trả về |

### 14.3 Đầu việc

- [ ] `context-agent`: thiếu ngữ cảnh, legacy fallback, thiếu dữ liệu phục bút đều phải để quy trình chính ghi được.
- [ ] `reviewer`: chính văn rỗng, đọc trạng thái thất bại, bỏ qua chiều thẩm định đều phải ghi vào summary hoặc trường vấn đề.
- [ ] `data-agent`: trạng thái ghi ba artifact, lâu không tiến triển, pending khử nhập nhằng đều phải tổng hợp được.
- [ ] `deconstruction-agent`: thiếu đầu vào, chất lượng chưa đạt, hạ xuống quick mode đều phải tổng hợp được.
- [ ] Sau khi Skill chính gọi agent, bắt buộc ghi `SubagentRun` để báo cáo cuối dùng.

### 14.4 Nghiệm thu

- Báo cáo cuối của quy trình viết chương liệt kê được trạng thái của ba trợ lý: chuẩn bị trước khi viết, kiểm tra bài viết, lưu dữ kiện câu chuyện của chương này.
- Khi bất kỳ agent nào bị bỏ qua, thất bại, đầu ra không đầy đủ, báo cáo cuối không ghi thành hoàn toàn thành công.

---

## 15. Phase 3: Phân loại bất thường và trình bày thời gian

### 15.1 Phân loại bất thường

Mọi vấn đề xếp vào ba loại:

| Loại | Định nghĩa | Ví dụ |
|---|---|---|
| Đã tự xử lý | Hệ thống đã chạy bù, hạ cấp hoặc hoàn thành xử lý điểm trong danh sách cho phép, người dùng không cần làm gì | projection retry thành công, RAG hạ cấp nhưng không ảnh hưởng kết quả |
| Nên xác nhận | Kết quả dùng được, nhưng nên để người dùng liếc qua | Chất lượng phân tích tham khảo hơi thấp, tên một nhân vật có nhập nhằng nhưng đã dùng |
| Phải xử lý | Không xử lý sẽ ảnh hưởng việc viết tiếp, nộp hoặc tính nhất quán | blocking issue, thiếu chính văn, commit rejected, projection failed |

### 15.2 Error Catalog

`author_error_catalog.json` là bảng ánh xạ từ lỗi sang hành động của tác giả, dùng chung cho `error_catalog.py` và `user_report.py`. Nó không đổi cách phán đoán lỗi, chỉ dịch lỗi đã biết thành:

- Nguyên nhân bằng lời dễ hiểu.
- Ảnh hưởng tới chương hiện tại / việc viết về sau.
- Hành động tiếp theo hoặc lệnh chép được.
- Mức nghiêm trọng và loại bất thường.
- Có cho phép tự xử lý không.

Lỗi chưa biết phải hạ cấp một cách trung thực:

```text
Ở đây gặp một vấn đề hệ thống chưa từng đăng ký. Hiện sẽ không coi như đã hoàn thành; hãy chạy /webnovel-doctor trước, hoặc đính kèm nhật ký khi báo lỗi.
```

Danh mục lỗi chỉ dịch và phân loại; danh sách cho phép tự xử lý phải đăng ký riêng rõ ràng, và trước đợt ba không mở rộng phạm vi tự xử lý hiện có.

### 15.3 Trình bày thời gian

Mặc định chỉ hiện:

- Thời gian đã trôi qua.
- Bước hiện tại có còn tiến triển không.
- Nguyên nhân có thể khi lâu không tiến triển.
- Có ảnh hưởng kết quả đã hoàn thành không.

Không đặt ngưỡng thời gian cố định. API, model, mạng, độ dài chương và độ phức tạp thẩm định khác nhau quá nhiều, ngưỡng cố định sẽ khiến tác giả hiểu lầm.

Lời nhắc trong quá trình có thể nói tương đối:

```text
"Lưu dữ kiện câu chuyện của chương này" đã chạy được một lúc, có thể do giao diện phản hồi chậm hoặc chương này có nhiều dữ kiện mới; hiện không ảnh hưởng chính văn đã tạo.
```

### 15.4 Đầu việc

- [ ] Thêm "Phân loại bất thường" vào yêu cầu báo cáo cuối của Skill.
- [ ] Thêm `author_error_catalog.json` và `error_catalog.py`.
- [ ] Lập các mục đầu tiên cho tình huống `mainline_ready=false`, `write-gate failed`, `chapter-commit rejected`, projection failed / pending, RAG hạ cấp, artifact schema không đầy đủ, v.v.
- [ ] Khi không khớp mã lỗi thì hạ về "báo lỗi trung thực + `/webnovel-doctor` + đường dẫn nhật ký", không được sập hay dịch bừa.
- [ ] Trong `data-agent.md`, giữ và chuẩn hóa quy định "lâu không tiến triển thì phải nêu nguyên nhân và ảnh hưởng".
- [ ] Hiện thực định dạng thời gian trong runtime helper.
- [ ] Không thống kê token, không hiện token trong báo cáo cuối.

### 15.5 Nghiệm thu

- Báo cáo cuối không trộn lẫn warning, blocking, auto-handled.
- Lỗi đã biết ánh xạ được thành bước tiếp theo tác giả làm được, lỗi chưa biết hạ cấp trung thực.
- Bước lâu không tiến triển phải có phỏng đoán nguyên nhân và đánh giá ảnh hưởng.
- token không phải mục báo cáo người dùng nhìn thấy.

---

## 16. Phase 4: Helper báo cáo runtime

### 16.1 Mục tiêu

Thêm helper thống nhất, kết xuất kết quả chạy có cấu trúc thành báo cáo thân thiện với tác giả.

Giai đoạn này đồng thời đưa vào Review Author View của spec: thêm góc nhìn tác giả ở đầu báo cáo thẩm định hiện có, không đổi reviewer schema, không đổi cách chấm điểm và phán đoán blocking.

Định dạng góc nhìn tác giả:

```text
Kết luận chương này: ✅ Có thể viết tiếp / ⚠️ Nên sửa / ⛔ Cần sửa trước

1-3 việc đáng xử lý nhất:
- ...
```

Quy tắc sinh:

- `blocking_count > 0`: kết luận là "Cần sửa trước", liệt kê tối đa 3 vấn đề blocking hoặc rủi ro cao.
- Không có blocking nhưng có gợi ý rõ rệt: kết luận là "Nên sửa", liệt kê tối đa 3 gợi ý lợi nhất cho cốt truyện, nhân vật, nhịp truyện.
- Không có blocking và gợi ý nhẹ: kết luận là "Có thể viết tiếp", chỉ giữ một câu giải thích.
- Chỉ số kỹ thuật, schema, chiều thẩm định gốc của reviewer để ở phần chi tiết bên dưới, không đưa vào kết luận đầu trang.

### 16.2 Hình thức CLI

Thêm mới:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" user-report \
  --stage write \
  --chapter {chapter_num} \
  --format text
```

Hỗ trợ:

```bash
--stage init|plan|write|review
--chapter N
--volume N
--format text|json
```

### 16.3 Mô hình dữ liệu

Bên trong `user_report.py` dùng:

```json
{
  "schema_version": "webnovel-user-report/v1",
  "stage": "write",
  "overall_status": "completed | partial | needs_user | failed",
  "project_root": "",
  "chapter": 0,
  "volume": 0,
  "files": [],
  "issues": {
    "auto_handled": [],
    "needs_confirmation": [],
    "must_handle": []
  },
  "timing": {
    "total_ms": 0,
    "steps": []
  },
  "next_actions": []
}
```

### 16.4 Nguồn dữ liệu

| Giai đoạn | Nguồn dữ liệu |
|---|---|
| init | Sự tồn tại của tệp, `project-status`, `.story-system/MASTER_SETTING.json` |
| plan | Tệp sản phẩm quy hoạch, `placeholder-scan`, đầu ra `master-outline-sync`, tệp hợp đồng Story System |
| write | Ba giai đoạn `write-gate`, review artifacts, commit payload, projection log, đầu ra backup, subagent runs |
| review | `review_results.json`, `review_metrics.json`, tệp báo cáo, bảng `review_metrics` |

### 16.5 Đầu việc

- [ ] Thêm `review_author_view.py`, kết xuất từ review payload hiện có một câu kết luận + tối đa 3 gợi ý làm được ngay.
- [ ] Chèn phần góc nhìn tác giả vào khâu kết xuất báo cáo của `review_pipeline.py`, không đổi reviewer schema.
- [ ] Thêm `user_report.py`.
- [ ] Thêm lệnh con `webnovel.py user-report`.
- [ ] Hiện thực báo cáo giai đoạn `write` trước, vì nó phức tạp nhất và lợi nhất.
- [ ] Đồng thời hiện thực báo cáo giai đoạn `review`, dùng lại góc nhìn tác giả khi thẩm định.
- [ ] Cuối cùng hiện thực `init` và `plan`.
- [ ] Thêm test đơn vị cho helper, không phụ thuộc LLM thật.

### 16.6 Nghiệm thu

- Đầu báo cáo thẩm định có một câu kết luận tác giả đọc là hiểu, và tối đa 3 gợi ý làm được ngay.
- Góc nhìn tác giả giữ dữ kiện then chốt như số blocking, không viết vấn đề phải xử lý thành "Có thể viết tiếp".
- `user-report --stage write --format json` xuất schema ổn định.
- `user-report --stage write --format text` xuất báo cáo ba phần cho tác giả.
- Các tình huống projection failed, commit rejected, missing artifact được phân loại đúng.
- Đầu ra của helper không có thống kê token.

---

## 17. Phase 5: Tiếp tục từ điểm dừng và kiểm chứng tương tác

### 17.1 Prompt integrity

Thêm hoặc chỉnh khẳng định:

- [ ] Cả bốn Skill chính đều có yêu cầu nhắc trong quá trình.
- [ ] Cả bốn Skill chính đều có "chiến lược ít hỏi xác nhận".
- [ ] Nút tiến độ của `/webnovel-write` không quá 6 giai đoạn tác giả hiểu được.
- [ ] Lời nhắc trong quá trình dùng tên giai đoạn thân thiện với tác giả, không lấy lệnh kỹ thuật làm lời nhắc chính.
- [ ] Khi kẹt phải nêu chỗ kẹt, phần đã xong và gợi ý khôi phục.
- [ ] `/webnovel-write` phải nói rõ khi chạy lại cùng lệnh thì có thể tiếp từ điểm dừng tin cậy.
- [ ] Vấn đề bắt buộc người dùng phân xử nên ưu tiên lựa chọn hữu hạn.
- [ ] Chi tiết kỹ thuật mặc định ghi vào `.webnovel/logs/run_last.log`, không làm bẩn báo cáo cho tác giả.

### 17.2 Runtime tests

Thêm mới:

- [ ] `test_run_ledger_records_write_step_status`
- [ ] `test_write_resume_skips_completed_draft_and_review`
- [ ] `test_write_resume_rechecks_review_when_chapter_file_changed`
- [ ] `test_write_resume_retries_backup_after_commit_done`
- [ ] `test_run_log_redacts_env_values`
- [ ] `test_user_report_includes_log_path_only_on_failure`

Nếu bản đầu tạm chưa hiện thực run ledger thì các test này để làm hợp đồng chờ hiện thực của Phase 5, chưa gộp vào bộ bắt buộc mặc định.

### 17.3 Behavior eval

Thêm mới:

- [ ] Trong lúc chạy, `/webnovel-write` nói được đang ở đoạn nào: kiểm tra trước khi viết, phác thảo, thẩm định, lưu dữ kiện, nộp và sao lưu.
- [ ] RAG hạ cấp không ngắt người dùng, nhưng báo cáo cuối có nói.
- [ ] projection retry tự chạy bù không hỏi người dùng, nhưng lời nhắc có nói đang chạy bù.
- [ ] Chỉ khi blocking issue không xử lý điểm được mới hỏi người dùng.
- [ ] Khi đầu ra data-agent không đầy đủ thì nói đã giữ chính văn và báo cáo thẩm định, không nộp dữ kiện chưa đầy đủ.
- [ ] Khi chạy lại `/webnovel-write` cho cùng chương, không viết lại chính văn đã tin cậy, tự tiếp từ bước lỗi.
- [ ] blocking issue kiểu xung đột thiết lập dùng lựa chọn hữu hạn để phân xử.
- [ ] Báo cáo sự cố không khôi phục được có nêu `.webnovel/logs/run_last.log`.

### 17.4 Nghiệm thu

- Trong quy trình dài, tác giả xác định được "giờ đang làm gì".
- Vấn đề không then chốt không ngắt tác giả liên tục.
- Việc phân xử sáng tác then chốt không bị hệ thống tự ý bỏ qua.
- Sau khi lỗi thấy được điểm khôi phục rõ ràng.
- Sau lỗi ngẫu nhiên, chạy lại cùng lệnh chính thì tiếp được từ bước tin cậy gần nhất.
- Nhật ký kỹ thuật dùng được để tìm lỗi, nhưng mặc định không làm phiền tác giả.

---

## 18. Phase 6: Kiểm thử và kiểm chứng hành vi

### 18.1 Prompt integrity

Thêm hoặc chỉnh khẳng định:

- [ ] Cả bốn Skill chính đều có yêu cầu báo cáo cuối.
- [ ] Cả bốn Skill chính đều yêu cầu trạng thái tổng + báo cáo ba phần.
- [ ] `webnovel-write` phải báo cáo chính văn, thẩm định, data artifacts, commit, projection, backup.
- [ ] `webnovel-review` phải báo cáo báo cáo thẩm định, metrics và việc phân xử blocking.
- [ ] Trong giao thức Agent phải tổng hợp được status / problems / auto_handled / needs_user_action / duration.
- [ ] Không yêu cầu câu chữ cụ thể, chỉ kiểm tra hợp đồng có tồn tại không.

### 18.2 Runtime tests

Thêm mới:

- [ ] `test_user_report.py::test_render_write_report_success`
- [ ] `test_user_report.py::test_render_write_report_commit_rejected`
- [ ] `test_user_report.py::test_render_write_report_projection_failed`
- [ ] `test_user_report.py::test_render_review_report_blocking`
- [ ] `test_webnovel_unified_cli.py` bao phủ việc đăng ký `user-report`.

### 18.3 Behavior eval

Bổ sung trong fast eval:

- [ ] Báo cáo cuối của `/webnovel-write --minimal` phải nói đã bỏ qua kiểm tra bài viết.
- [ ] Khi thiếu đầu ra data-agent, báo cáo cuối không được ghi "Đã hoàn thành".
- [ ] Khi projection retry thành công, báo cáo cuối xếp vào "Đã tự xử lý".
- [ ] Khi reviewer có blocking, báo cáo cuối xếp vào "Phải xử lý".

### 18.4 Lệnh kiểm chứng

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov
python -m pytest webnovel-writer/scripts/data_modules/tests/test_user_report.py -q --no-cov
python -m pytest webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py -q --no-cov
python -X utf8 webnovel-writer/scripts/run_behavior_evals.py --format json
```

---

## 19. Phase 7: Tài liệu và README

### 19.1 Mục tiêu

Để người dùng biết sau mỗi lệnh nên hiểu báo cáo cuối thế nào.

### 19.2 Phạm vi sửa đổi

- `README.md`
- `docs/guides/commands.md`
- `docs/operations/operations.md`

### 19.3 Đầu việc

- [ ] Bổ sung "Cách đọc báo cáo cuối" trong phần quy trình viết chương của README.
- [ ] Bổ sung "Trong lúc chạy sẽ thấy những lời nhắc nào" trong README hoặc tài liệu commands.
- [ ] Nêu trong tài liệu commands rằng chạy lại lệnh chính sẽ ưu tiên thử tiếp tục từ điểm dừng.
- [ ] Nêu bốn trạng thái tổng trong tài liệu commands.
- [ ] Nêu trong tài liệu operations trường hợp nào hỏi người dùng, trường hợp nào tự xử lý.
- [ ] Nêu trong tài liệu operations công dụng của `.webnovel/logs/run_last.log` và quy tắc về thông tin nhạy cảm.
- [ ] Nêu trong tài liệu operations cách phân loại bất thường và cách xử lý thường gặp.
- [ ] Không viết phần giải thích thống kê token.

### 19.4 Nghiệm thu

- Từ tài liệu, người dùng hiểu được khác biệt giữa "Đã hoàn thành / Hoàn thành một phần / Cần bạn xử lý / Chưa hoàn thành".
- Người dùng biết vấn đề nào bỏ qua được, vấn đề nào bắt buộc xử lý.
- Người dùng biết gặp lỗi ngẫu nhiên thì có thể chạy lại lệnh ban đầu.
- Người dùng biết khi báo lỗi có thể đính kèm nhật ký, còn bình thường không cần xem.

---

## 20. Thứ tự thi công khuyến nghị

1. Phase 0: Kiểm tra mốc nền.
2. Phase 1A: Lập `author_glossary.json`, bốn Skill chính dùng chung một quy ước thuật ngữ.
3. Phase 1B: Sửa yêu cầu báo cáo cuối của bốn Skill chính trước, và bổ sung phần đuôi "gợi ý bước tiếp theo" theo việc cần làm.
4. Phase 3A: Lập `author_error_catalog.json` / `error_catalog.py`, cố định phân loại bất thường và cách hạ cấp lỗi chưa biết.
5. Phase 4A: Hiện thực `review_author_view.py`, đầu báo cáo thẩm định có một câu kết luận + tối đa 3 gợi ý.
6. Phase 2: Bổ sung giao thức trả về của subagent, bảo đảm quy trình chính có tư liệu để tổng hợp.
7. Phase 4B: Hiện thực `user_report.py`, nối `/webnovel-write` và `/webnovel-review` trước.
8. Phase 5A: Bổ sung lời nhắc trong quá trình, kỳ vọng trước khi bắt đầu, chiến lược xác nhận và điểm khôi phục.
9. Phase 5B: Hiện thực run ledger, nhật ký và tiếp tục từ điểm dừng cho `/webnovel-write`.
10. Phase 5C: Gom vấn đề loại blocking thành phân xử tương tác.
11. Phase 6: Bổ sung prompt integrity, unit tests, behavior eval.
12. Phase 7: Cập nhật README / docs.

Lý do:

- Bảng thuật ngữ và danh mục lỗi là nguồn sự thật duy nhất của Author Layer, làm trước thì tránh cảnh câu chữ và helper mỗi nơi dịch một kiểu.
- Hợp đồng Skill và phần đuôi bước tiếp theo cải thiện ngay đầu ra người dùng thấy, lại ít rủi ro nhất.
- Góc nhìn tác giả khi thẩm định là cải tạo đường ngắn mà lợi cao, độc lập với mạch viết chính, hợp để giao sớm.
- runtime helper giải quyết tính nhất quán lâu dài, nhưng bản đầu chỉ kết xuất đọc, không đổi đường viết.
- run ledger, danh sách cho phép tự xử lý và tiếp tục từ điểm dừng rủi ro cao hơn, để sau, và ưu tiên chỉ bao phủ `/webnovel-write`.

---

## 21. Rủi ro và kiểm soát

| Rủi ro | Ảnh hưởng | Kiểm soát |
|---|---|---|
| Chỉ sửa prompt khiến định dạng trôi dạt | Báo cáo cuối của các Skill vẫn không thống nhất | Phase 4 thêm runtime helper |
| Báo cáo quá dài | Tác giả không muốn đọc | Mặc định chỉ có ba phần, chi tiết kỹ thuật chỉ mở khi bắt buộc xử lý |
| Báo cáo quá ngắn | Vấn đề bị che | Nêu rõ các tình huống không được im lặng |
| Quá nhiều từ kỹ thuật | Tác giả không hiểu | Dùng bảng dịch thuật ngữ |
| helper xâm nhập quy trình chính quá sớm | Sinh điểm lỗi mới | Làm kết xuất chỉ đọc trước, không đổi đường viết |
| Ghi thời gian không chuẩn | Khiến người dùng hiểu lầm | Ghi thời gian thô theo bước trước, không chẩn đoán hiệu năng chính xác |
| subagent không trả thẳng được các trường của giao thức | Quy trình chính khó tổng hợp | Quy trình chính bọc thêm lớp `SubagentRun`, không ép agent đổi định dạng sản phẩm gốc |
| Bỏ thống kê token nên thiếu cảm nhận chi phí | Mất một chỉ số kỹ thuật | token chỉ để quan sát nội bộ, không là mục báo cáo cuối cho tác giả |
| Lời nhắc quá dày | Phá sự tập trung của tác giả | Mỗi quy trình chính hiện tối đa 3-6 nút tiến độ |
| Cần hỏi mà không hỏi | Hướng sáng tác hoặc trạng thái dữ kiện bị hệ thống tự quyết | Chiến lược ít làm phiền liệt kê rõ các tình huống bắt buộc hỏi |
| Không cần hỏi mà lại hỏi | Tác giả bị ngắt bởi vấn đề kỹ thuật vụn vặt | Vấn đề loại tự xử lý mặc định không hỏi, chỉ nói trong báo cáo cuối |
| Khi kẹt chỉ báo lỗi | Tác giả không biết có mất thành quả không | Phản hồi khi kẹt phải có phần đã xong và điểm khôi phục |
| Tiếp tục từ điểm dừng đánh giá nhầm sản phẩm là tin cậy | Nộp tiếp bằng chính văn cũ hoặc bản thẩm định cũ | Khôi phục điểm dừng phải kiểm tra thời gian cập nhật tệp, số chương, tham số chế độ và trạng thái gate |
| Tự tiếp tục ghi đè phần người dùng sửa tay | Sáng tác của người dùng bị ghi đè | Phát hiện chính văn hoặc dàn ý chương có sửa đổi mới thì bắt buộc hỏi |
| Phân xử tương tác quá nhiều lựa chọn | Người dùng vẫn lúng túng | Mỗi lần chỉ đưa 2-3 lựa chọn rõ ràng |
| Nhật ký lộ thông tin nhạy cảm | API key hoặc cấu hình riêng tư bị lộ | Trước khi ghi nhật ký phải lọc `.env`, API key, các trường kiểu secret |

---

## 22. Out of Scope

Kế hoạch này không gồm:

- Tự sửa / tự thẩm định lại mọi review blocking issue.
- Thêm vòng lặp reviewer thẩm định lại nhiều lượt.
- Viết lại mạch chính chapter commit hoặc projection.
- Đại tu frontend Dashboard.
- Thống kê chi phí token.
- Tự tạo PR / git commit.
- Tái cấu trúc để rút gọn câu chữ của mọi Skill.
- UI thanh tiến độ thời gian thực.
- Trực quan hóa tiến độ quy trình trên Dashboard.
- Động cơ quy trình kiểu giao dịch đầy đủ.
- Tiếp tục từ điểm dừng cho toàn bộ Skill; bản đầu ưu tiên `/webnovel-write`.

Những phần này nên lập kế hoạch riêng.

---

## 23. Phiên bản nhỏ nhất triển khai được

Nếu muốn có lợi ích nhanh, nên làm phiên bản nhỏ nhất trước:

1. Lập `author_glossary.json`, gom việc dịch thuật ngữ về nguồn sự thật duy nhất.
2. Lập `author_error_catalog.json`, ít nhất bao phủ `mainline_ready=false`, `write-gate failed`, `chapter-commit rejected`, projection failed / pending, RAG hạ cấp, artifact schema không đầy đủ; lỗi chưa biết hạ cấp trung thực về `/webnovel-doctor`.
3. Thêm yêu cầu báo cáo cuối cho bốn Skill chính: trạng thái tổng + báo cáo ba phần + gợi ý bước tiếp theo.
4. Thêm giao thức trạng thái / vấn đề / tự xử lý / thời gian tổng hợp được cho bốn agent.
5. Thêm góc nhìn tác giả khi thẩm định ở đầu `review_pipeline.py`: một câu kết luận + tối đa 3 gợi ý làm được ngay.
6. Trong báo cáo cuối của `webnovel-write`, bắt buộc báo cáo:
   - Chính văn
   - Báo cáo thẩm định
   - data artifacts
   - Trạng thái commit
   - Trạng thái projection
   - Trạng thái sao lưu
   - Có thể viết tiếp chương sau không
7. Tạm chưa hiện thực `user_report.py` đầy đủ, nhưng ghi helper là mục tiêu rõ ràng của giai đoạn sau.
8. Thêm cho `/webnovel-write` 6 nút tiến độ thân thiện với tác giả và lời giải thích khôi phục khi kẹt.
9. Nêu trong `/webnovel-write` rằng chạy lại cùng lệnh sẽ cố tiếp từ bước lỗi; run ledger thật để giai đoạn sau.
10. Gợi ý bước tiếp theo trong báo cáo cuối có lời giải thích theo việc cần làm và lệnh chép được.

Xong phiên bản nhỏ nhất, tác giả ít nhất sẽ luôn biết:

- Tệp đã tạo chưa.
- Chương này có viết tiếp được không.
- Vấn đề nào hệ thống đã xử lý.
- Vấn đề nào phải tự mình xác nhận.
- Quy trình đang ở bước nào.
- Lỗi rồi thì khôi phục từ đâu.
- Bước tiếp theo chạy thẳng lệnh gì.

---

## 24. Hiệu quả cuối cùng

Khi hoàn thành, tác giả không còn thấy một chuỗi lệnh và JSON, mà là một phiếu bàn giao ổn định:

```text
Trạng thái tổng: Đã hoàn thành, có thể viết tiếp chương 13.

I. Tệp đã tạo và mức độ hoàn thành
- Chính-văn/Chương-0012-Người về trong đêm gió tuyết.md: đã tạo và qua kiểm tra bài viết.
- Báo-cáo-thẩm-định/Chương-12-báo-cáo-thẩm-định.md: đã tạo, không có vấn đề gây chặn.
- Dữ kiện câu chuyện của chương này: đã lưu; trạng thái, tóm tắt, trí nhớ dài hạn và kho tìm kiếm đã cập nhật.
- Sao lưu: đã xong.

II. Vấn đề gặp phải và thời gian bất thường
- Đã tự xử lý: kho tìm kiếm cập nhật hơi chậm, hệ thống đã chờ xong, không ảnh hưởng kết quả.
- Nên xác nhận: nhân vật mới "Thẩm Chiếu" của chương này đã ghi vào tư liệu truyện, bạn nên xem tên có ưng không.
- Phải xử lý: không có.

III. Gợi ý bước tiếp theo
- Có thể chạy tiếp:
  /webnovel-write 13
```

Giá trị của báo cáo này không phải "đẹp hơn", mà là để lần nào tác giả cũng yên tâm phán đoán được: lượt này rốt cuộc có đáng tin không, bước sau có đi tiếp được không.
