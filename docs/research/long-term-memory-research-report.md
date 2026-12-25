# Báo cáo khảo sát bài báo và dự án về trí nhớ dài hạn

## Mục tiêu tài liệu

Tài liệu này tổng hợp các bài báo, benchmark và dự án mã nguồn mở tiêu biểu theo hướng trí nhớ dài hạn của mô hình ngôn ngữ lớn, trọng tâm trả lời bốn câu hỏi:

- Bài toán trí nhớ dài hạn rốt cuộc đang giải quyết gì
- Lộ trình kỹ thuật chủ lưu của lĩnh vực trong hai năm gần đây là gì
- Dự án nào đã triển khai kỹ thuật khá mạnh
- Năng lực nào đáng mượn nhất cho `webnovel-writer` hiện tại

Ghi chú:

- Báo cáo ưu tiên dùng nguyên văn bài báo, trang arXiv và kho chính thức của dự án
- Báo cáo không phải tổng thuật vét cạn, mà là khảo sát kỹ thuật phục vụ quyết định kiến trúc
- Tới lúc tìm kiếm, tài liệu mới nhất tham khảo được là tháng 3 năm 2026

## Kết luận trong một câu

Hướng trí nhớ dài hạn hiện đã hình thành rất rõ ba tuyến chính:

1. `Trí nhớ ngoài + tìm kiếm`: lưu thông tin lịch sử ra kho ngoài, gọi lại khi cần
2. `Trí nhớ phân tầng + điều phối`: quản lý phân tầng ngữ cảnh gần, bằng chứng lịch sử, tóm tắt dài hạn
3. `Cấu trúc đồ thị / trí nhớ theo thời điểm`: dùng đồ thị tri thức hoặc đồ thị theo thời điểm để xử lý cập nhật dữ kiện, thay đổi quan hệ và suy luận thời gian

Điều hữu ích trực tiếp nhất với dự án của ta không phải "ngữ cảnh lớn hơn", mà là:

- Tầng tóm tắt dài hạn độc lập
- Tầng điều phối trí nhớ thống nhất
- Quản lý trạng thái hướng tới cập nhật dữ kiện

## Vì sao trí nhớ dài hạn vẫn là bài toán riêng

Các benchmark tiêu biểu đều nói cùng một điều:

- Chỉ tăng cửa sổ ngữ cảnh không giải quyết ổn định được trí nhớ dài hạn
- Model vẫn dễ suy giảm khi gặp nhiều phiên, nhiều mốc thời gian, cập nhật dữ kiện, tích hợp xuyên chương
- Cốt lõi của hệ trí nhớ không chỉ là "lưu", mà còn gồm "ghi, nén, tìm, cập nhật, phân xử xung đột"

Điều này được kiểm chứng nhiều lần trong các benchmark sau:

- `LoCoMo`
- `LongMemEval`
- `BEAM`

## Benchmark đánh giá

### 1. LoCoMo

Bài báo:

- `Evaluating Very Long-Term Conversational Memory of LLM Agents`
- arXiv:2402.17753
- Liên kết: <https://arxiv.org/abs/2402.17753>

Điểm then chốt:

- Bộ dữ liệu tập trung vào "trí nhớ hội thoại siêu dài hạn"
- Mỗi cuộc hội thoại trung bình khoảng `300 turns`
- Trung bình khoảng `9K tokens`
- Phủ tối đa `35 sessions`
- Đánh giá hỏi đáp, tóm tắt sự kiện, sinh hội thoại đa phương thức

Giá trị:

- Là benchmark thường dùng để so sánh nhiều hệ memory về sau
- Nhấn mạnh hội thoại nhiều lượt và tính liên tục dài hạn, chứ không chỉ tìm trong một tài liệu

Nguồn: trang tóm tắt bài báo LoCoMo <https://arxiv.org/abs/2402.17753>

### 2. LongMemEval

Bài báo:

- `LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory`
- arXiv:2410.10813
- Liên kết: <https://arxiv.org/abs/2410.10813>

Điểm then chốt:

- Tách rõ năm năng lực trí nhớ dài hạn:
  - Trích xuất thông tin
  - Suy luận xuyên phiên
  - Suy luận thời gian
  - Cập nhật tri thức
  - Từ chối trả lời
- Gồm `500` câu hỏi được dựng kỹ
- Bài báo nêu độ chính xác của trợ lý thương mại và model ngữ cảnh dài trong tương tác liên tục giảm khoảng `30%`

Giá trị:

- Gần tình huống trợ lý thật hơn "tỷ lệ gọi lại" thuần túy
- Rất hợp để đo "cập nhật dữ kiện" và "suy luận xuyên phiên"

Nguồn: trang tóm tắt bài báo LongMemEval <https://arxiv.org/abs/2410.10813>

### 3. BEAM

Bài báo:

- `Beyond a Million Tokens: Benchmarking and Enhancing Long-Term Memory in LLMs`
- arXiv:2510.27246
- Liên kết: <https://arxiv.org/abs/2510.27246>

Điểm then chốt:

- Sinh hội thoại liền mạch dài tới `10M tokens`
- Dựng `100` đoạn hội thoại và `2000` câu hỏi kiểm tra
- Đồng thời đề xuất khung trí nhớ `LIGHT`
- Nhóm tác giả báo cáo LIGHT cải thiện trung bình `3.5% - 12.69%` so với baseline mạnh

Giá trị:

- Phân biệt rõ hơn "ngữ cảnh siêu dài" với "trí nhớ dài hạn"
- Rất có giá trị tham khảo cho hệ thống sáng tác dài hơi như của ta

Nguồn: trang tóm tắt bài báo BEAM/LIGHT <https://arxiv.org/abs/2510.27246>

## Bài báo tiêu biểu

### A. Tuyến trí nhớ ngoài thời kỳ đầu

#### MemoryBank

- Bài báo: `MemoryBank: Enhancing Large Language Models with Long-Term Memory`
- arXiv:2305.10250
- Liên kết: <https://arxiv.org/abs/2305.10250>

Tư tưởng cốt lõi:

- Chuyển lịch sử hội thoại thành trí nhớ ngoài
- Tìm trí nhớ liên quan để tham gia trả lời
- Đưa vào cơ chế cập nhật kiểu "đường cong quên"
- Nhấn mạnh chân dung người dùng và tương tác kiểu bầu bạn lâu dài

Ý nghĩa:

- Rất sớm đã nêu "trí nhớ không phải kho lưu trữ thuần, mà phải cập nhật và quên"
- Hợp với tình huống nhân cách hóa, bầu bạn, cá nhân hóa

Hạn chế:

- Thiên về hội thoại bầu bạn
- Cấu trúc kỹ thuật tương đối sớm, mức trừu tượng chưa đủ mịn

#### LongMem

- Bài báo: `Augmenting Language Models with Long-Term Memory`
- arXiv:2306.07174
- Liên kết: <https://arxiv.org/abs/2306.07174>

Tư tưởng cốt lõi:

- Đóng băng backbone LLM làm memory encoder
- Đưa thêm retriever/reader side-network ở nhánh bên
- Lưu đệm ngữ cảnh dài hạn thành trí nhớ ngoài

Ý nghĩa:

- Tiêu biểu cho tuyến "trí nhớ dài hạn ở mức kiến trúc model"
- Không chỉ là prompt engineering, mà đưa vào module memory tường minh

Hạn chế:

- Với hệ thống kỹ thuật dạng plugin như dự án hiện tại, khả năng dùng lại không cao bằng phương án lưu trữ ngoài

### B. Tuyến trí nhớ phân tầng và ngữ cảnh ảo

#### MemGPT

- Bài báo: `MemGPT: Towards LLMs as Operating Systems`
- arXiv:2310.08560
- Liên kết: <https://arxiv.org/abs/2310.08560>

Tư tưởng cốt lõi:

- Coi LLM như "tầng ứng dụng"
- Qua cách quản lý bộ nhớ ảo giống hệ điều hành, chuyển các tầng trí nhớ khác nhau giữa ngữ cảnh và kho ngoài
- Dùng memory tier và control flow quản lý lịch sử vượt cửa sổ

Ý nghĩa:

- Là tác phẩm tiêu biểu then chốt của tuyến "điều phối trí nhớ phân tầng"
- Nhấn mạnh memory paging, lưu trữ phân tầng và tự quản lý

Hạn chế:

- Thiên về agent runtime
- Với hệ thống viết tiểu thuyết, bê nguyên thì chi phí khá cao

#### LIGHT

- Bài báo: `Beyond a Million Tokens: Benchmarking and Enhancing Long-Term Memory in LLMs`
- arXiv:2510.27246
- Liên kết: <https://arxiv.org/abs/2510.27246>

Tư tưởng cốt lõi:

- Tách rõ thành ba tầng:
  - `episodic memory`
  - `working memory`
  - `scratchpad`
- Dùng bộ điều phối thống nhất kết hợp cả ba

Ý nghĩa:

- Gần nhất với hướng cải tạo hiện tại của dự án ta
- Rất hợp với "ngữ cảnh viết dài hạn"

Hạn chế:

- Hiện vẫn là công trình nghiên cứu khá mới
- Giống nguyên mẫu kỹ thuật hơn là nền tảng có sẵn

### C. Tuyến tầng trí nhớ cho sản xuất

#### Mem0

- Bài báo: `Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory`
- arXiv:2504.19413
- Liên kết: <https://arxiv.org/abs/2504.19413>
- Kho chính thức: <https://github.com/mem0ai/mem0>

Tư tưởng cốt lõi:

- Trích động thông tin nổi bật trong hội thoại
- Làm memory consolidation
- Khi tìm kiếm ưu tiên memory đã tinh luyện, thay vì cả đoạn lịch sử
- Còn có biến thể graph-based

Tuyên bố chính thức:

- Trên LoCoMo tăng `+26%` so với OpenAI Memory
- So với full-context có độ trễ và chi phí token thấp hơn

Giá trị kỹ thuật:

- Rất coi trọng chỉ số môi trường sản xuất: độ trễ, chi phí token, tích hợp SDK
- Là dự án tiêu biểu của việc "sản phẩm hóa tầng trí nhớ"

Hạn chế:

- Hợp với agent/assistant đa dụng hơn
- Với trạng thái cốt truyện có cấu trúc của việc viết tiểu thuyết thì còn phải tùy biến

Nguồn:

- Trang tóm tắt bài báo <https://arxiv.org/abs/2504.19413>
- README kho chính thức <https://github.com/mem0ai/mem0>

#### Zep

- Bài báo: `Zep: A Temporal Knowledge Graph Architecture for Agent Memory`
- arXiv:2501.13956
- Liên kết: <https://arxiv.org/abs/2501.13956>

Tư tưởng cốt lõi:

- Dùng `Graphiti` làm động cơ đồ thị tri thức theo thời điểm
- Hòa hội thoại và dữ liệu nghiệp vụ vào một đồ thị theo thời điểm truy ngược được lịch sử
- Nhấn mạnh tích hợp tri thức động, duy trì quan hệ lịch sử, tìm kiếm độ trễ thấp

Bài báo cho biết:

- Tốt hơn MemGPT trên DMR
- Trên LongMemEval cải thiện tối đa `18.5%`
- Độ trễ giảm `90%` so với baseline

Giá trị kỹ thuật:

- Rất hợp tình huống "dữ kiện sẽ đổi, quan hệ sẽ đổi, thời gian mang ngữ nghĩa mạnh"
- Rất có giá trị tham khảo cho các vấn đề tiểu thuyết như quan hệ nhân vật, thay đổi thế lực, sửa thiết lập

Nguồn: trang tóm tắt bài báo Zep <https://arxiv.org/abs/2501.13956>

#### MIRIX

- Bài báo: `MIRIX: Multi-Agent Memory System for LLM-Based Agents`
- arXiv:2507.07957
- Liên kết: <https://arxiv.org/abs/2507.07957>

Tư tưởng cốt lõi:

- Thiết kế sáu loại trí nhớ:
  - Core
  - Episodic
  - Semantic
  - Procedural
  - Resource Memory
  - Knowledge Vault
- Dùng nhiều Agent phối hợp quản lý cập nhật và tìm kiếm
- Mở rộng sang trí nhớ đa phương thức

Ý nghĩa:

- Cho thấy xu hướng "phân công trí nhớ tiếp tục mịn hơn"
- Chứng minh hệ memory tương lai không nhất thiết chỉ chia ba tầng

Hạn chế:

- Kiến trúc phức tạp hơn
- Có giá trị tham khảo với dự án hiện tại, nhưng không hợp đưa thẳng vào giai đoạn đầu

Nguồn: trang tóm tắt bài báo MIRIX <https://arxiv.org/abs/2507.07957>

## Dự án mã nguồn mở tiêu biểu

### 1. Letta

- Kho: <https://github.com/letta-ai/letta>
- Ghi chú: dự án MemGPT gốc đã sáp nhập vào Letta

Định vị chính thức:

- `stateful agents`
- Nhấn mạnh agent tồn tại xuyên phiên, học hỏi, tự cải thiện

Điểm đáng chú ý:

- Agent vòng đời dài
- memory blocks
- Agent runtime lưu bền

Gợi mở cho ta:

- Hợp làm tham khảo cho "agent sáng tác tồn tại lâu dài"
- Nhưng nó giống nền tảng agent hoàn chỉnh hơn, không hợp nhúng thẳng vào kiến trúc plugin hiện tại

Nguồn:

- README kho Letta <https://github.com/letta-ai/letta>
- Giải thích chính thức <https://www.letta.com/blog/memgpt-and-letta>

### 2. Mem0

- Kho: <https://github.com/mem0ai/mem0>

Định vị chính thức:

- `Universal memory layer for AI Agents`

Điểm đáng chú ý:

- Mức độ SDK hóa cao
- Hỗ trợ tự lưu trữ và dịch vụ quản lý
- Nhấn mạnh memory nhiều tầng, sở thích người dùng, trạng thái phiên và agent

Gợi mở cho ta:

- Rất hợp làm tham khảo kỹ thuật cho "memory layer độc lập"
- Đặc biệt nên xem cách nó làm API, tầng tích hợp và quy trình trích memory

Nguồn: README kho chính thức Mem0 <https://github.com/mem0ai/mem0>

### 3. Graphiti

- Kho: <https://github.com/getzep/graphiti>

Định vị chính thức:

- `Build Real-Time Knowledge Graphs for AI Agents`

Đặc điểm:

- Đồ thị tri thức theo thời điểm
- Hỗ trợ thực thể, quan hệ dữ kiện, episodes gốc, ontology
- Hợp với agent memory trong môi trường động

Gợi mở cho ta:

- Rất hợp quan hệ nhân vật, cấu trúc thế lực, dòng thời gian sự kiện
- Nếu về sau muốn làm "đồ thị tri thức cốt truyện" thì Graphiti/Zep là nhóm đáng nghiên cứu nhất

Nguồn: README kho chính thức Graphiti <https://github.com/getzep/graphiti>

## Tổng kết xu hướng nghiên cứu

### Xu hướng 1: từ "ngữ cảnh dài" sang "hệ trí nhớ"

Kết luận rõ nhất của hai năm gần đây:

- Ngữ cảnh dài không đồng nghĩa trí nhớ dài hạn
- Phương án thật sự hiệu quả đều làm memory ngoài, trích xuất có cấu trúc, điều phối phân tầng

### Xu hướng 2: từ "tìm mảnh" sang "ghi và cập nhật trí nhớ"

Trọng tâm của hệ thống thời kỳ đầu là:

- Tìm lịch sử thế nào

Trọng tâm gần đây đã thành:

- Trí nhớ ghi gì
- Khi nào gộp
- Khi nào đánh dấu hết hạn
- Gặp xung đột thì phân xử ra sao

### Xu hướng 3: từ "kho vector phẳng" sang "cấu trúc đồ thị và cấu trúc theo thời điểm"

Ngoài tìm kiếm vector thuần, ngày càng nhiều hệ thống nhấn mạnh:

- entity / relation
- temporal validity
- provenance
- update / invalidation

Điều này rất then chốt với mọi hệ thống mà "dữ kiện sẽ thay đổi".

### Xu hướng 4: hệ thống sản xuất bắt đầu quan tâm chi phí và độ trễ

Các dự án như Mem0, Zep không còn chỉ nói độ chính xác, mà đồng thời nhấn mạnh:

- Độ trễ p95
- Chi phí token
- Chi phí tích hợp của người phát triển
- Dịch vụ quản lý và khả năng quan sát

## Kết luận hữu ích nhất cho dự án hiện tại

### Đáng mượn nhất không phải một dự án cụ thể, mà là ba loại năng lực

#### 1. Tư tưởng phân tầng của LIGHT

Cách trừu tượng cốt lõi hợp nhất với dự án hiện tại vẫn là:

- `working memory`
- `episodic memory`
- `scratchpad`

Lý do:

- Ta đã có nền tảng của working và episodic
- Thứ đang thiếu nhất chính là scratchpad

#### 2. Xử lý dữ kiện theo thời điểm của Zep/Graphiti

Đặc biệt quan trọng với hệ thống tiểu thuyết là:

- Trạng thái cùng một nhân vật sẽ đổi
- Cùng một quan hệ sẽ tiến hóa
- Cùng một thiết lập có thể bị sửa

Nên chỉ tìm kiếm vector là chưa đủ, phải có trạng thái dữ kiện và ngữ nghĩa thời gian.

#### 3. Cách triển khai kỹ thuật của Mem0

Điều rất đáng mượn ở Mem0 là:

- memory layer độc lập
- SDK/giao diện rõ ràng
- Môi trường sản xuất quan tâm độ trễ và chi phí token

Điều này rất giúp ích cho việc ta làm trí nhớ dài hạn thành module riêng.

## Đề nghị ánh xạ vào `webnovel-writer`

### Phần hấp thụ trực tiếp được

- LIGHT: cấu trúc trí nhớ ba tầng
- Mem0: thiết kế memory layer độc lập
- Zep/Graphiti: cách mô hình hóa quan hệ và dòng thời gian

### Phần tạm chưa nên bê nguyên

- Letta: nền tảng stateful agent hoàn chỉnh, khối lượng quá lớn
- MIRIX: phân loại quá mịn, giai đoạn đầu sẽ quá nặng
- LongMem: thiên về cải tạo kiến trúc model, không hợp kỹ thuật plugin hiện tại

## Thứ tự đề nghị của tôi

Nếu xếp theo "lợi ích cho dự án hiện tại / chi phí cải tạo", tôi đề nghị ưu tiên quan tâm:

1. `LIGHT`
2. `Mem0`
3. `Zep / Graphiti`
4. `MemGPT / Letta`
5. `MIRIX`
6. `MemoryBank`
7. `LongMem`

## Kết luận

Hướng trí nhớ dài hạn giờ đã rất rõ:

- Cửa sổ ngữ cảnh chỉ là hạ tầng, không phải đáp án cuối
- Thứ thật sự hiệu quả là "trí nhớ phân tầng + ghi liên tục + tìm kiếm thông minh + quản lý xung đột"

Với dự án hiện tại, lộ trình thực tế nhất không phải làm nền tảng agent đa dụng, mà là:

- Giữ `state.json / index.db / vectors.db` hiện có
- Thêm tầng tóm tắt dài hạn `scratchpad`
- Rồi thêm một `memory orchestrator` thống nhất

Lộ trình này khớp nhất với kết luận các bài báo gần đây, cũng sát nhất với nền tảng hệ thống hiện tại.

## Liên kết tham khảo

- MemoryBank: <https://arxiv.org/abs/2305.10250>
- LongMem: <https://arxiv.org/abs/2306.07174>
- MemGPT: <https://arxiv.org/abs/2310.08560>
- LoCoMo: <https://arxiv.org/abs/2402.17753>
- LongMemEval: <https://arxiv.org/abs/2410.10813>
- Zep: <https://arxiv.org/abs/2501.13956>
- Bài báo Mem0: <https://arxiv.org/abs/2504.19413>
- Kho Mem0: <https://github.com/mem0ai/mem0>
- MIRIX: <https://arxiv.org/abs/2507.07957>
- Kho Graphiti: <https://github.com/getzep/graphiti>
- Kho Letta: <https://github.com/letta-ai/letta>
- Giải thích chuyển đổi Letta / MemGPT: <https://www.letta.com/blog/memgpt-and-letta>
- LIGHT / BEAM: <https://arxiv.org/abs/2510.27246>
