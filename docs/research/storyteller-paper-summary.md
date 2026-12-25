# Tóm tắt bài báo STORYTELLER

## Mục tiêu tài liệu

Tài liệu này chỉnh lý từ bài báo gốc `STORYTELLER: An Enhanced Plot-Planning Framework for Coherent and Cohesive Story Generation`, trọng tâm trả lời các câu hỏi sau:

- Công trình này rốt cuộc giải quyết vấn đề gì
- Phương pháp cốt lõi gồm những module nào
- Quy trình sinh ba giai đoạn vận hành ra sao
- Kết quả thí nghiệm nói lên điều gì
- Điều gì mượn trực tiếp được cho `webnovel-writer` hiện tại

Ghi chú:

- Tài liệu ưu tiên căn cứ nguyên văn bài báo trên ACL Anthology
- Nội dung thiên về góc nhìn kỹ thuật, không dịch từng mục từng câu
- Tới lúc chỉnh lý, chưa tìm thấy kho mã công khai chính thức của bài báo

## Kết luận trong một câu

Giá trị cốt lõi của `STORYTELLER` không phải là đổi sang model lớn hơn, mà là cải tạo việc sinh truyện dài thành hệ thống khép kín `quy hoạch cốt truyện có cấu trúc + duy trì đồ thị quan hệ thực thể + thẩm định và sửa từng chương`.

Nó dùng nút sự kiện `SVO`, dòng thời gian `STORYLINE` và đồ thị tri thức thực thể tự sự `NEKG` để chuyển "trạng thái câu chuyện" từ trí nhớ ngữ cảnh ngầm thành cấu trúc duy trì được một cách tường minh, nhờ đó nâng rõ rệt tính nhất quán, liền mạch và khả năng kiểm soát của tự sự dài.

## Thông tin bài báo

- Tiêu đề: `STORYTELLER: An Enhanced Plot-Planning Framework for Coherent and Cohesive Story Generation`
- Hội nghị: `Findings of the Association for Computational Linguistics: ACL 2025`
- Tác giả: Jiaming Li, Yukun Chen, Ziqiang Liu và cộng sự
- Liên kết bài báo: <https://aclanthology.org/2025.findings-acl.1071/>
- PDF：<https://aclanthology.org/2025.findings-acl.1071.pdf>
- arXiv：<https://arxiv.org/abs/2506.02347>

## Vấn đề bài báo muốn giải quyết

Bài báo mở đầu bằng nhận định: các phương pháp tự sinh truyện hiện có tuy viết được văn bản trôi chảy, nhưng ở tự sự dài thường gặp các vấn đề sau:

- Phong cách trước sau không nhất quán
- Logic cốt truyện đứt gãy
- Động cơ nhân vật đổi đột ngột
- Các chương nối tiếp lỏng lẻo
- Lặp, dài dòng, thiếu sáng tạo

Bài báo cho rằng gốc rễ nằm ở chỗ:

- Phương pháp cũ thường chỉ cung cấp outline tầng cao
- Việc sinh chương hoặc sự kiện về sau tương đối độc lập với nhau
- Model thiếu theo dõi liên tục cốt truyện trước đó, quan hệ nhân vật và nhân quả sự kiện

Vì vậy, chỉ "lập dàn ý rồi mở rộng" là chưa đủ, còn cần một tầng cấu trúc động tham gia liên tục trong lúc sinh.

## Tư tưởng cốt lõi

Nhóm tác giả mượn vòng nhận thức của người viết, trừu tượng việc viết truyện thành ba loại hành vi tương tác liên tục:

- Retrieval: nhìn lại cốt truyện và quan hệ thực thể đã có
- Evaluation: phán đoán tình tiết mới có hợp lý không
- Generation: sinh nội dung mới dưới ràng buộc của trạng thái hiện tại

Quanh ý tưởng này, `STORYTELLER` làm ba việc then chốt:

1. Dùng bộ ba `SVO` trừu tượng cốt truyện thành nút tình tiết
2. Dùng `STORYLINE` duy trì chuỗi sự kiện tiến theo thời gian
3. Dùng `NEKG` duy trì đồ thị quan hệ giữa nhân vật, địa điểm, vật phẩm và sự kiện

Nghĩa là nó không để model viết một mạch từ prompt tới hết, mà duy trì trước một "không gian trạng thái cốt truyện" luôn cập nhật, rồi sinh văn bản trong không gian đó.

## Module cốt lõi

### 1. NODES: nút tình tiết dựa trên SVO

Bài báo biểu diễn sự kiện then chốt trong truyện thành bộ ba `Subject-Verb-Object`, tức là:

- Ai
- Làm gì
- Tác động lên ai / cái gì

Ý nghĩa của thiết kế này:

- Nén tự sự phức tạp thành đơn vị sự kiện so sánh được, tìm được, thẩm định được
- Cho việc đẩy cốt truyện có điểm neo cấu trúc rõ ràng
- Giảm rủi ro trôi dạt khi sinh văn bản dài

Bài báo chia tiếp nút trong chương thành ba loại:

- `CBN`: Chapter Begin Node, nút khởi đầu chương
- `CPN`: Chapter Plot Node, nút đẩy chương
- `CEN`: Chapter End Node, nút kết thúc chương

Có thể hiểu là: mỗi chương được tách thành ba tầng "vào trạng thái, đẩy sự kiện, thu kết quả".

### 2. STORYLINE: tuyến chính cốt truyện theo chuỗi thời gian

`STORYLINE` dùng để lưu mọi `NODE` xuất hiện trong quá trình sinh.

Đặc điểm then chốt:

- Mỗi nút đều mang `time_stamp`
- Mọi nút sắp theo thứ tự thời gian
- Tạo thành dòng thời gian sự kiện toàn cục của truyện

Bài báo nhấn mạnh tác dụng của `STORYLINE`:

- Bảo đảm thứ tự sự kiện đúng
- Theo dõi cốt truyện tiến hóa từng bước ra sao
- Cung cấp ngữ cảnh sự kiện gần nhất cho việc sinh nút về sau

Từ góc kỹ thuật, `STORYLINE` tương đương một bảng trạng thái theo thời gian phục vụ việc đẩy cốt truyện.

### 3. NEKG: đồ thị tri thức thực thể tự sự

`NEKG` là viết tắt của `Narrative Entity Knowledge Graph`.

Trong bài báo, nó dùng cấu trúc đồ thị duy trì thực thể và quan hệ trong tự sự:

- Nhân vật
- Địa điểm
- Vật phẩm
- Khái niệm
- Tương tác và liên hệ giữa chúng

Bài báo nêu rõ `NEKG` hiện thực bằng `Neo4j`, và mỗi truyện sinh ra có một instance đồ thị riêng.

Tác dụng chính của `NEKG` có ba điểm:

- Ghi lại tương tác nhân vật và thay đổi của đối tượng
- Cung cấp nút liên hệ có liên quan tới tình tiết ứng viên hiện tại
- Hỗ trợ mở rộng cốt truyện về sau và suy luận dựa trên quan hệ

Nếu `STORYLINE` giải quyết "đã xảy ra gì, trước sau thế nào", thì `NEKG` giải quyết "ai liên quan tới ai, quan hệ ảnh hưởng tình tiết sau ra sao".

## Quy trình sinh ba giai đoạn

Bài báo chia cả hệ thống thành ba giai đoạn.

## Stage 1: Sinh truyện ở tầng cao

Giai đoạn này nén đầu vào người dùng thành khung tự sự tầng cao trước.

Cụ thể gồm hai bước:

### 1. Sinh Premise và Synopsis

Hệ thống trích thông tin cốt lõi từ prompt người dùng, sinh:

- `Premise`: thiết lập truyện, bối cảnh thời đại, môi trường và ngữ cảnh xã hội
- `Synopsis`: tuyến chính cốt truyện, quan hệ nhân vật, bước ngoặt chính

Tác dụng của bước này là biến "prompt cảm hứng" thành "bản thiết kế truyện có thế giới quan và tuyến chính".

### 2. Sinh Chapter Titles và Abstracts

Hệ thống tiếp tục tách truyện dài thành chương, và sinh cho mỗi chương:

- Tiêu đề chương
- Tóm tắt chương

Các tóm tắt này không chỉ để tổ chức cấu trúc, mà còn làm ràng buộc đầu vào khi sinh nút tình tiết tầng trung về sau.

Hiểu đơn giản:

- Stage 1 quyết cả truyện đại khái viết gì
- Để việc sinh về sau không sa vào mở rộng tự do toàn văn ngay từ đầu

## Stage 2: Sinh cấu trúc tình tiết tầng trung

Đây là phần then chốt nhất của bài báo.

Ở giai đoạn này, hệ thống không viết thẳng chính văn, mà sinh cấu trúc nút cho từng chương trước.

### 1. Sinh CBN và CEN trước

Với mỗi chương, hệ thống sinh trước:

- Chương này bắt đầu từ trạng thái nào
- Chương này thu lại ở trạng thái nào

Bài báo nêu bước này không chỉ tham khảo chương hiện tại, mà còn xét các chương liền trước và liền sau, nhờ đó việc cắt chương và chuyển tiếp tự nhiên hơn.

### 2. Rồi sinh từng CPN

Có điểm đầu và điểm cuối của chương rồi, hệ thống bắt đầu điền các nút đẩy ở giữa `CPN`.

Ở đây không sinh một lần toàn bộ nút, mà lặp vòng:

1. Từ `CBN / CEN / các CPN đã sinh` tạo ra một `Pseudo CPN`
2. Lấy `S'` và `O'` trong nút ứng viên làm manh mối, tìm nút liên quan trong `NEKG`
3. Đồng thời trích sự kiện gần nhất từ `STORYLINE`
4. Để LLM thẩm định `Pseudo CPN` này có hợp lý không
5. Hợp lý thì chấp nhận, không thì viết lại thành `CPN` mới
6. Lặp tới khi chuỗi nút của chương tự nhiên đi tới `CEN`

Thiết kế này rất quan trọng, vì nó thể hiện điểm mới thật sự của bài báo:

- Không phải quy hoạch xong rồi mới viết, mà vừa quy hoạch vừa thẩm định
- Không chỉ nhìn tóm tắt chương cục bộ, mà liên tục dẫn trạng thái cốt truyện đã có
- Không coi đồ thị là phụ kiện tĩnh, mà lấy nó làm căn cứ thẩm định nút

### Vì sao phải sinh Pseudo CPN rồi mới thẩm định

Lý do bài báo đưa ra rất thực tế:

- Dữ liệu trong `STORYLINE` và `NEKG` tăng không ngừng
- Giới hạn ngữ cảnh dài và chi phí không cho phép lần nào cũng đút toàn bộ lịch sử cho LLM

Nên nó sinh nút ứng viên trước, rồi tìm kiếm và kiểm tra có mục tiêu quanh nút đó, nhờ vậy giữ mức dùng ngữ cảnh trong phạm vi chi phí thấp.

Từ góc kỹ thuật, bước này về bản chất là:

`sinh sự kiện ứng viên -> gọi lại bằng chứng liên quan -> thẩm định nhất quán -> xác nhận sự kiện`

## Stage 3: Viết chính văn ở mức chi tiết

Xong cấu trúc nút của chương, hệ thống mới bắt đầu sinh khối văn bản ngôn ngữ tự nhiên.

Việc sinh chính văn dùng tổng hợp:

- Tiêu đề và tóm tắt chương hiện tại
- `CBN / CPNs / CEN` của chương hiện tại
- Khối văn bản liền trước

Các khối văn bản sinh xong được thêm vào danh sách, cuối cùng ghép thành truyện hoàn chỉnh.

Điều này cho thấy việc sinh chính văn của `STORYTELLER` không phải chế độ sáng tác tự do, mà:

- Bị cấu trúc chương ràng buộc
- Bị chuỗi nút ràng buộc
- Bị sự nối tiếp khối văn bản trước ràng buộc

Vì vậy nó giống một "bộ mở rộng có trạng thái" hơn.

## Ưu điểm của phương pháp

Kết hợp thiết kế trong bài báo, tôi cho rằng ưu điểm chính gồm:

### 1. Tường minh hóa tính nhất quán dài hạn

Phương pháp truyền thống gửi gắm tính nhất quán vào trí nhớ ngữ cảnh của model. `STORYTELLER` tách nó thành hai cấu trúc tường minh:

- Nhất quán về thời gian: giao cho `STORYLINE`
- Nhất quán về quan hệ thực thể: giao cho `NEKG`

Như vậy trạng thái tự sự vốn ngầm và khó kiểm soát được chuyển thành cấu trúc kiểm tra được, cập nhật được, tìm được.

### 2. Biến việc viết chương thành chuyển trạng thái

Mỗi chương không còn chỉ là một khối văn bản, mà:

- Vào từ `CBN`
- Đẩy qua một số `CPN`
- Thu ở `CEN`

Nhờ vậy truyện dài tự nhiên hợp với kiểm soát cấp chương hơn.

### 3. Biến "quy hoạch" thành quá trình động

Nhiều phương án chỉ có outline tĩnh. `STORYTELLER` thì mỗi lần sinh nút tầng trung đều tham khảo lại trạng thái đã có, nên quy hoạch không phải sản phẩm một lần, mà là bên tham gia động trong quy trình sinh.

### 4. Có lợi cho việc mở rộng suy luận về sau

Vì `NEKG` là cấu trúc đồ thị, về lý thuyết nó hỗ trợ được:

- Theo dõi tiến hóa quan hệ nhân vật
- Phân tích chuỗi nhân quả của vật phẩm then chốt
- Phát triển tuyến phụ
- Tích hợp góc nhìn nhiều nhân vật

Điều này hợp với hệ thống tiểu thuyết hơn tìm kiếm vector thuần.

## Hạn chế và rủi ro

Kết quả bài báo khá tốt, nhưng nhìn từ góc triển khai kỹ thuật, phương án này cũng có chi phí rõ rệt.

### 1. Quy trình khá nặng

Nó không sinh một lần, mà là dây chuyền nhiều giai đoạn:

- Quy hoạch tầng cao
- Quy hoạch nút tầng trung
- Thẩm định nút ứng viên
- Sinh khối chính văn

Điều này kéo theo cao hơn về:

- Chi phí token
- Độ trễ
- Độ phức tạp khi thử lại lúc lỗi

### 2. Phụ thuộc nhiều vào chất lượng trừu tượng có cấu trúc

Nếu thiết kế nút không ổn định thì sẽ gặp:

- Trừu tượng tình tiết quá thô, lực ràng buộc không đủ
- Trừu tượng tình tiết quá mịn, chuỗi sinh quá dài
- Ngữ nghĩa nút không chuẩn, gây nhiễu khi tìm kiếm về sau

### 3. Khó chuẩn hóa thực thể

Trong tiểu thuyết, cùng một nhân vật có thể có:

- Họ tên
- Cách xưng hô
- Đại từ
- Biệt hiệu

Nếu `NEKG` không có cơ chế chuẩn hóa thực thể và biệt danh ổn định thì đồ thị sẽ nhanh chóng vỡ vụn.

### 4. Tìm kiếm trên đồ thị có thể đưa nhiễu vào

Khi thực thể ngày càng nhiều, quan hệ ngày càng dày, làm sao chỉ gọi lại thông tin "thật sự liên quan tới nút ứng viên hiện tại" sẽ là yếu tố then chốt quyết định trần hiệu quả của hệ thống.

## Kết quả thí nghiệm

Bài báo báo cáo `STORYTELLER` đạt tỷ lệ thắng trung bình `84.33%` trong đánh giá sở thích của người.

Các đối tượng so sánh gồm:

- `GPT-4o`
- `Qwen2-72B-Instruct`
- `Meta-Llama-3.1-70B-Instruct`
- `LongWriter-glm4-9b`
- `LongWriter-llama3.1-8b`
- `DOC v2`

Bài báo còn đưa kết quả tiêu biểu của đánh giá sở thích của người:

- So với `GPT-4o`, tỷ lệ thắng `91%`
- So với `Qwen2-72B-Instruct`, tỷ lệ thắng `86%`
- So với `Meta-Llama-3.1-70B-Instruct`, tỷ lệ thắng `85%`
- So với `LongWriter-glm4-9b`, tỷ lệ thắng `83%`
- So với `LongWriter-llama3.1-8b`, tỷ lệ thắng `79%`
- So với `DOC v2`, tỷ lệ thắng `82%`

Ở chỉ số chi tiết, bài báo cũng cho biết nó dẫn đầu ở các chiều sau:

- Creativity
- Coherence
- Engagement
- Relevance
- Overall Performance

Trong đó điểm Overall là `89.4`, cao hơn rõ rệt các phương pháp so sánh khác trong bài.

## Gợi mở cho `webnovel-writer`

Điều giá trị nhất của bài báo với dự án hiện tại không phải "bắt buộc phải dùng Neo4j", mà là cách nó tách hệ thống.

### Ba năng lực đáng hấp thụ nhất

#### 1. Máy trạng thái cốt truyện cấp chương

Nếu dự án muốn tăng độ ổn định của truyện dài, có thể xét đưa vào thứ tương tự:

- Điểm đầu chương
- Một số điểm đẩy then chốt
- Điểm cuối chương

Không cần sao chép trọn chi tiết `CBN / CPN / CEN` của bài báo ngay từ đầu, nhưng cách trừu tượng này rất hợp làm tầng quy hoạch chương.

#### 2. Duy trì tường minh trạng thái nhân vật và sự kiện

Bài báo cho thấy chỉ dựa vào lịch sử prompt thì không giữ ổn định được tính nhất quán nhân vật ở truyện dài.

Với dự án của ta, cách thực tế hơn là hiện thực một bản `NEKG` gọn nhẹ trước:

- Thẻ nhân vật
- Cạnh quan hệ
- Trạng thái đạo cụ then chốt
- Quan hệ thế lực
- Chuỗi sự kiện gần đây

Giai đoạn đầu chưa chắc cần cơ sở dữ liệu đồ thị, `JSON + chỉ mục + tìm kiếm` là chạy được.

#### 3. Bộ thẩm định tình tiết ứng viên

Ý tưởng `Pseudo CPN Review` rất đáng mượn.

Có thể triển khai thành "bộ kiểm tra tình tiết ứng viên", chuyên kiểm tra:

- Có xung đột thiết lập nhân vật không
- Có xung đột kết chương trước không
- Có vi phạm quy tắc thế giới không
- Có lặp tình tiết đã có không
- Có chuyển tiếp thuận tới mục tiêu chương này không

Cách này ổn định hơn việc chỉ bảo model "viết tiếp chương sau".

## Thứ tự triển khai đề nghị

Nếu đưa tư tưởng bài báo vào dự án hiện tại, tôi đề nghị hiện thực giản lược theo thứ tự:

1. Thêm nút có cấu trúc cấp chương trước
2. Rồi thêm lưu trữ trạng thái nhân vật và quan hệ
3. Rồi thêm thẩm định và sửa sự kiện ứng viên
4. Cuối cùng mới xét có cần cơ sở dữ liệu đồ thị thật không

Lý do rất đơn giản:

- Tư tưởng của bài báo quan trọng hơn tech stack cụ thể
- Dựng "trạng thái cốt truyện có cấu trúc" trước thì lợi nhất
- Đưa Neo4j vào quá sớm có thể tăng gánh nặng kỹ thuật

## Phán đoán của tôi

Xét giá trị nghiên cứu, `STORYTELLER` rất giống "khung trạng thái hóa cho việc sinh truyện dài".

Điều nó thật sự chứng minh là:

- Dàn ý chưa đủ, cần nút tình tiết tầng trung
- Tìm kiếm chưa đủ, cần trạng thái cốt truyện theo thời gian và trạng thái quan hệ thực thể
- Sinh văn bản chưa đủ, cần vòng khép kín thẩm định và sửa trong lúc sinh

Với hệ thống tiểu thuyết, hướng này đúng, và có giá trị lâu dài hơn tối ưu prompt thuần túy.

## Kết luận

`STORYTELLER` không phải mẹo thắng nhờ một prompt, mà là cả một cơ chế điều phối tự sự.

Nó tái cấu trúc việc sinh truyện dài thành:

- Quy hoạch truyện tầng cao
- Sinh nút tình tiết tầng trung
- Kiểm tra động dựa trên dòng thời gian và đồ thị thực thể
- Mở rộng chính văn dưới ràng buộc cấu trúc

Với `webnovel-writer`, điều đáng mượn nhất không phải bê nguyên hệ thống của bài báo, mà là hấp thụ ba nguyên tắc phía sau:

- Trạng thái câu chuyện phải được duy trì tường minh
- Việc đẩy chương phải được mô hình hóa có cấu trúc
- Trước khi sinh chính văn phải qua thẩm định nhất quán

Nếu muốn triển khai tiếp, tôi đề nghị bước sau chuyển thẳng bài báo này thành "tài liệu thiết kế cải tạo dự án", ánh xạ `STORYLINE / NEKG / bộ thẩm định CPN` vào ranh giới module của repo hiện tại.

## Liên kết tham khảo

- ACL Anthology：<https://aclanthology.org/2025.findings-acl.1071/>
- PDF：<https://aclanthology.org/2025.findings-acl.1071.pdf>
- arXiv：<https://arxiv.org/abs/2506.02347>
