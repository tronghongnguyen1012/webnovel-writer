# Webnovel Writer

> **Bản Việt hóa (Vietnamese Edition):** Đây là bản Việt hóa của [lingfengQAQ/webnovel-writer](https://github.com/lingfengQAQ/webnovel-writer), phát triển tại fork [tronghongnguyen1012/webnovel-writer](https://github.com/tronghongnguyen1012/webnovel-writer) và giữ nguyên giấy phép mã nguồn mở **[GPL-3.0](LICENSE)**.

**Bạn đang tìm bàn làm việc viết truyện DeepSeek Harness (v8)? [🌐 Trang chủ sản phẩm](https://lingfengqaq.github.io/webnovel-writer/) · [📖 Hướng dẫn cho người mới](https://lingfengqaq.github.io/webnovel-writer/docs/beginner.html) · [Hướng dẫn cài đặt](https://lingfengqaq.github.io/webnovel-writer/docs/install.html)**

Nhánh này duy trì phiên bản plugin cho Claude Code (v6), có cách cài đặt khác với v8.

[![License](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-6.2.1-brightgreen.svg)](.claude-plugin/marketplace.json)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Claude Code](https://img.shields.io/badge/Claude%20Code-Compatible-purple.svg)](https://claude.ai/claude-code)
[![Marketplace](https://img.shields.io/badge/Claude%20Code-Marketplace-black.svg)](.claude-plugin/marketplace.json)

<a href="https://trendshift.io/repositories/22487" target="_blank"><img src="https://trendshift.io/api/badge/repositories/22487" alt="lingfengQAQ%2Fwebnovel-writer | Trendshift" style="width: 250px; height: 55px;" width="250" height="55"/></a>

Một plugin sáng tác tiểu thuyết mạng dài kỳ chạy trên Claude Code. Từ bước khởi tạo bộ thiết lập, lập dàn ý quyển, cho đến viết chương, thẩm định, tích lũy trí nhớ, truy vấn trạng thái và bảng điều khiển trực quan chỉ đọc, toàn bộ quy trình sáng tác đều được nối liền thành một mạch hoàn chỉnh.

Mục tiêu cốt lõi của hệ thống chỉ có một: **giúp AI viết đến hàng trăm chương vẫn nhớ rõ thiết lập, bắt kịp phục bút và bám sát dàn ý.**

Định vị trong một câu: đây là hệ thống duy trì tính nhất quán cho truyện dài kỳ xuất bản liên tục, không phải công cụ sinh chữ một lần rồi quên.

> **Tổng quan phiên bản (cập nhật 06/10/2026)**
>
> | Nhánh | Phiên bản | Trạng thái |
> |---|---|---|
> | `master` | v6 · Plugin Claude Code, đã Việt hóa toàn bộ | Đang bảo trì (chỉ sửa lỗi nghiêm trọng); người dùng Claude Code nên dùng phiên bản này |
> | `v7` | v7 · Viết lại CLI đa nền tảng | Đã đóng băng, không phát hành, chỉ lưu trữ làm tư liệu phát triển |
> | [v8](https://github.com/lingfengQAQ/webnovel-writer/tree/v8) | v8 · Bàn làm việc viết truyện trên [DeepSeek Harness](https://www.deepseek.com/harness/) | Bản chính thức; xem [Trang chủ & hướng dẫn](https://lingfengqaq.github.io/webnovel-writer/) |
>
> Phản hồi thu thập từ bản công bố thiết kế v7 ([Discussions #118](https://github.com/lingfengQAQ/webnovel-writer/discussions/118)) vẫn là đầu vào quan trọng cho thiết kế v8. Sau khi đánh giá, bản CLI v7 không phát hành mà chuyển hướng phát triển thế hệ mới dưới dạng plugin dsh; v8 công khai mã nguồn sản phẩm, các skill vận hành và tài liệu hướng dẫn; thảo luận phát triển nội bộ và tư liệu sáng tác cá nhân không thuộc phạm vi công khai. Cách cài đặt v6 và v8 khác nhau và hiện chưa có phương án chuyển đổi trực tiếp đã kiểm chứng cho kho truyện cũ.

## Tài trợ và hỗ trợ

<table style="border-collapse: collapse; margin-bottom: 12px;">
<tr>
<td width="1200" style="border: 1px solid #000; padding: 10px 14px; line-height: 1.45;">
<a href="https://88api.net/sign-up?aff=xrgA" target="_blank"><img src="docs/assets/sponsors/88api-banner.png" alt="88API - Nền tảng tổng hợp Token" width="728"/></a><br>
Cảm ơn <strong><a href="https://88api.net/sign-up?aff=xrgA">88API - Nền tảng tổng hợp Token</a></strong> đã tài trợ cho dự án gốc! 88API là nền tảng API đa mô hình trọn gói do một doanh nghiệp Hồng Kông vận hành. Lập trình viên, người sáng tác và người dùng ứng dụng AI có thể gọi các mô hình văn bản, hình ảnh, giọng nói và video qua một giao diện thống nhất, dùng cho lập trình với AI, dịch thuật, sáng tác nội dung, lồng tiếng, tạo ảnh và tạo video. Nền tảng cung cấp năng lực tính toán DeepSeek chất lượng cao cùng dịch vụ ổn định cấp doanh nghiệp, hỗ trợ các phương thức thanh toán quốc tế phổ biến và có xuất hóa đơn.<br>
<a href="https://88api.net/sign-up?aff=xrgA"><strong>Đăng ký nhận hạn mức tặng riêng</strong></a> · <a href="https://88api.net">Trang chủ 88api.net</a> · Địa chỉ gọi API <code>https://api.88api.net</code>
</td>
</tr>
</table>

<table style="border-collapse: collapse; margin-bottom: 12px;">
<tr>
<td style="border: 1px solid #000; padding: 10px 14px; line-height: 1.45;">
<a href="https://www.aiyoyoo.com/register?aff=3BGQET3SVUJS" target="_blank"><img src="docs/assets/sponsors/crazytoken-banner.png" alt="CrazyToken · Dịch vụ đa model, tiết kiệm 99%" width="728"/></a><br>
<strong>Webnovel Writer × CrazyToken | Kết nối các mô hình lớn hàng đầu thế giới, đồng hành cùng hành trình sáng tác dài kỳ của bạn</strong><br>
❤️ Cảm ơn <strong><a href="https://www.aiyoyoo.com/register?aff=3BGQET3SVUJS">CrazyToken</a></strong> đã tài trợ cho Webnovel Writer!<br>
Đa model chỉ từ 5% giá gốc | Đủ tải ổn định | Ra chữ cực nhanh
<ul style="margin: 6px 0 0 0; padding-left: 20px; line-height: 1.45;">
<li>💰 <strong>【Giá chạm đáy】Hệ số thấp nhất 0.05x, tiết kiệm ngay 99% chi phí sáng tác</strong><br>Mọi model chỉ từ 0.05x (tức 5% giá niêm yết); hóa đơn chi tiết tới từng token, minh bạch, không phí ẩn, chi phí viết truyện triệu chữ gần như không đáng kể, viết vạn chữ mỗi ngày nhẹ nhàng.</li>
<li>🧠 <strong>【Hỗ trợ đầy đủ model】Hỗ trợ các model phổ biến toàn cầu</strong><br>Hỗ trợ Claude, GPT, Gemini, Kimi, GLM, DeepSeek, Qwen, Grok..., dễ dàng chọn model phù hợp nhất cho từng công đoạn: dựng dàn ý, viết tiếp chính văn, mài giũa điểm sảng hay trau chuốt bản thảo.</li>
<li>✨ <strong>【Đầu ra nguyên bản】Kênh chính thức ổn định, không cắt giảm chất lượng</strong><br>Kết nối kênh gốc chính thức, không trộn model, không nén bối cảnh dài.</li>
<li>⚡ <strong>【Tốc độ cao】Phản hồi chữ đầu tiên tính bằng giây, chịu tải đồng thời cao</strong><br>Đường truyền chuyên dụng cho doanh nghiệp, hỗ trợ sáng tác nhiều bộ truyện cùng lúc hoặc tạo chương hàng loạt mà không phải xếp hàng hay bị bóp băng thông giờ cao điểm.</li>
<li>🎁 <strong>【Ưu đãi dành riêng cho tác giả】Tặng ngay $20 hạn mức khi đăng ký, hỗ trợ cài đặt từ xa 1 kèm 1</strong><br>Đăng ký qua <a href="https://www.aiyoyoo.com/register?aff=3BGQET3SVUJS"><strong>liên kết ưu đãi riêng</strong></a> để nhận $20 dùng thử và thưởng thêm khi nạp; đi kèm dịch vụ cấu hình từ xa 1 kèm 1 với người thật hỗ trợ trọn gói.</li>
</ul>
</td>
</tr>
</table>

<table style="border-collapse: collapse; margin-bottom: 12px;">
<tr>
<td style="border: 1px solid #000; padding: 10px 14px; line-height: 1.45;">
<a href="https://www.packyapi.ai/register?aff=pJpV" target="_blank"><img src="docs/assets/sponsors/packycode-banner.png" alt="PackyCode · Dịch vụ trung chuyển API ổn định, hiệu quả" width="728"/></a><br>
Cảm ơn <a href="https://www.packyapi.ai/register?aff=pJpV">PackyCode</a> đã tài trợ cho Webnovel Writer! PackyCode là dịch vụ trung chuyển API ổn định và hiệu quả cao, kết nối các mô hình lớn phổ biến chỉ với một dòng cấu hình. Tên miền thống nhất, khóa thống nhất, chuyển mạch dự phòng thông minh với độ khả dụng 97%. Nạp NDT tỷ lệ 1:1 không phí ẩn, ưu đãi cho lần nạp đầu của người dùng mới cùng $1 dùng thử miễn phí, chiết khấu nhiều nhóm chỉ từ 20%, có đường truyền tốc độ cao riêng cho Codex/Claude Code. <a href="https://www.packyapi.ai/register?aff=pJpV">Đăng ký tại đây</a> để bắt đầu ngay!
</td>
</tr>
</table>

<table style="border-collapse: collapse; margin-bottom: 12px;">
<tr>
<td style="border: 1px solid #000; padding: 10px 14px; line-height: 1.45;">
<a href="https://www.infistar.cc/register?aff=YBE8GGRE&ref_source=link" target="_blank"><img src="docs/assets/sponsors/infistar-banner.png" alt="Infistar.cc (Vô Hạn Tinh Hà) · Nền tảng dịch vụ API đa model toàn cầu" width="728"/></a><br>
<strong>Webnovel Writer × Infistar.cc (Vô Hạn Tinh Hà) | API đa model · Tiếp sức sáng tác tiểu thuyết dài kỳ</strong><br>
Cảm ơn <a href="https://www.infistar.cc/register?aff=YBE8GGRE&ref_source=link">Infistar.cc (Vô Hạn Tinh Hà)</a> đã tài trợ và cung cấp dịch vụ model cho Webnovel Writer!
<ul style="margin: 6px 0 0 0; padding-left: 20px; line-height: 1.45;">
<li>⚡ <strong>Hỗ trợ ổn định cho sáng tác dài kỳ</strong>: Cung cấp kênh model độ khả dụng cao và phản hồi ổn định cho lập dàn ý, viết chương, thẩm định nội dung, trau chuốt câu chữ và viết với ngữ cảnh dài.</li>
<li>🧠 <strong>Tương thích Claude Code và các model phổ biến</strong>: Hỗ trợ Claude, ChatGPT, Gemini, Kimi, GLM, DeepSeek..., linh hoạt cấu hình model viết chính, thẩm định và hỗ trợ.</li>
<li>📚 <strong>Hỗ trợ trí nhớ và truy xuất kho tri thức</strong>: Hỗ trợ các API tương thích chuẩn OpenAI như Embedding, Rerank, giúp lưu giữ thiết lập nhân vật, dòng thời gian, phục bút và nội dung chương xuyên suốt, hạn chế quên chi tiết hoặc mâu thuẫn trước sau.</li>
<li>🎁 <strong>Ưu đãi cho người dùng Webnovel Writer</strong>: Đăng ký qua <a href="https://www.infistar.cc/register?aff=YBE8GGRE&ref_source=link">liên kết giới thiệu riêng</a> và hoàn tất lượt gọi đầu tiên để nhận ưu đãi [hạn mức dùng thử tương đương $5 / ưu đãi nạp đầu], trải nghiệm quy trình sáng tác AI dài kỳ ổn định và mạch lạc hơn!</li>
</ul>
</td>
</tr>
</table>

Webnovel Writer được tác giả gốc duy trì trong thời gian rảnh. Nếu công cụ giúp bạn tiết kiệm công sức rà soát thiết lập và đối chiếu phục bút, bạn có thể gửi thư trao đổi ý tưởng, phản hồi trải nghiệm hoặc bày tỏ sự ủng hộ tới tác giả gốc:

📮 **ksdflisjdf@gmail.com**

## Vì sao cần hệ thống này

Thử thách lớn nhất của tiểu thuyết dài kỳ không nằm ở chương 1, mà là khi đã viết đến chương 80, chương 200 trở đi vẫn giữ được:

- Động cơ nhân vật không bị trượt khỏi quỹ đạo
- Hệ thống sức mạnh, dòng thời gian, địa điểm và quy tắc thế giới không tự mâu thuẫn
- Phục bút được ghi nhận, đẩy tiến độ và thu hồi đúng lúc
- Điểm sảng, tuyến tình cảm và nhịp mở rộng thế giới giữ đúng tiết tấu
- Sau mỗi chương hoàn thành, mọi sự kiện thực tế được kết tinh vào hệ thống trạng thái có thể truy xuất

Hệ thống này biến những ràng buộc kiểu "nhất định phải nhớ, không được viết hỏng" ở trên thành các bước mà Claude Code tự động thực thi: tra cứu tư liệu trước khi hạ bút; viết xong thì ghi lại sự kiện mới phát sinh và thẩm định tính nhất quán; sau đó đồng bộ trạng thái mới nhất vào chỉ mục tìm kiếm, tóm tắt chương, trí nhớ dài hạn và Dashboard. Hệ thống không chỉ "biết viết", mà vừa viết vừa tích lũy dữ liệu.

## Năng lực cốt lõi

| Năng lực | Lệnh | Mô tả |
|------|------|------|
| Khởi tạo chuyên sâu | `/webnovel-init` | Hỏi đáp theo từng giai đoạn để dựng bộ khung, bộ thiết lập, tổng cương và trạng thái ban đầu cho bộ truyện |
| Lập dàn ý quyển | `/webnovel-plan` | Dựa trên tổng cương để tách quyển, tách chương, bổ sung dòng thời gian và ghi ngược thiết lập mới phát sinh |
| Sáng tác chương | `/webnovel-write` | Viết trọn gói một chương: chuẩn bị ngữ cảnh, phác thảo, thẩm định, trau chuốt, ghi nhận sự kiện và sao lưu tự động |
| Thẩm định chất lượng | `/webnovel-review` | Thẩm định chương trên nhiều khía cạnh: điểm sảng, tính nhất quán, nhịp truyện, OOC, mạch lạc, sức hút đọc tiếp... |
| Tra cứu trạng thái | `/webnovel-query` | Tra cứu nhân vật, phục bút, nhịp truyện, quan hệ thực thể và thông tin runtime |
| Học kinh nghiệm dự án | `/webnovel-learn` | Ghi lại lối viết hiệu quả của bộ truyện hiện tại vào trí nhớ dài hạn của dự án |
| Bảng điều khiển trực quan | `/webnovel-dashboard` | Giao diện chỉ đọc để xem trạng thái dự án, đồ thị thực thể, nội dung chương và dữ liệu sức hút đọc tiếp |
| Kiểm tra sức khỏe dự án | `/webnovel-doctor` | Kiểm tra theo từng giai đoạn đối với thư mục, tệp, cơ sở dữ liệu, RAG, gói phụ thuộc và bản build Dashboard |

## Kiến trúc hệ thống

```mermaid
flowchart LR
    User[Tác giả / Claude Code] --> Skills[8 lệnh Skill]
    Skills --> Agents[Context / Reviewer / Data / Deconstruction Agent]
    Agents --> Story[Hợp đồng & chuỗi commit .story-system]
    Story --> Commit[CHAPTER_COMMIT đã accepted]
    Commit --> State[.webnovel/state.json]
    Commit --> Index[index.db / vectors.db]
    Commit --> Summary[summaries / memory_scratchpad]
    State --> Dashboard[Dashboard chỉ đọc]
    Index --> Dashboard
    Summary --> Dashboard
```

Chuỗi chính mặc định từ v6.0.0 gọi là **Story System**, gồm các thành phần then chốt sau:

- `.story-system/`: Nguồn sự thật duy nhất (single source of truth), lưu cả "hợp đồng (contract)" trước khi viết lẫn "bản chốt (commit)" sau khi viết xong
- `CHAPTER_COMMIT` đã `accepted`: Khi một chương hoàn tất, các sự kiện mới được ghi sổ từ đây
- `.webnovel/state.json`, `index.db`, `summaries/`, `memory_scratchpad.json`: Các tầng chiếu (projection) chỉ đọc dẫn xuất từ chuỗi chính, phục vụ tra cứu và hiển thị
- `.webnovel/projection_log.jsonl`: Nhật ký thực thi projection, giúp xác định nhánh nào trong `state / index / summary / memory / vector` chưa đồng bộ
- `project-status`, `doctor`, `preflight` và Dashboard sẽ bày trực tiếp trạng thái chuỗi chính và runtime ra trước mắt để phát hiện lệch pha ngay lập tức

## Bắt đầu nhanh

### 1. Cài đặt plugin

Cài đặt bản Việt hóa từ fork `tronghongnguyen1012/webnovel-writer` qua Claude Code Marketplace:

```bash
claude plugin marketplace add tronghongnguyen1012/webnovel-writer --scope user
claude plugin install webnovel-writer@webnovel-writer-marketplace --scope user
```

Nếu chỉ muốn kích hoạt cho dự án hiện tại, hãy đổi `--scope user` thành `--scope project`.

> Đang cài bản gốc tiếng Trung thì chạy `claude plugin marketplace remove webnovel-writer-marketplace` trước, vì hai bản dùng chung tên marketplace. Xem [Ghi chú về bản Việt hóa](viet-hoa/README.md).

> Nếu muốn cài bản gốc tiếng Trung, thay nguồn marketplace thành `lingfengQAQ/webnovel-writer`. Để xem thêm cách cài đặt, bật tắt và quản lý plugin hằng ngày, tham khảo tài liệu chính thức của Claude Code: [Plugins](https://docs.claude.com/en/docs/claude-code/plugins) · [Plugin Marketplaces](https://docs.claude.com/en/docs/claude-code/plugin-marketplaces).

### 2. Cài đặt gói phụ thuộc Python

```bash
python -m pip install -r https://raw.githubusercontent.com/tronghongnguyen1012/webnovel-writer/master/requirements.txt
```

> Lưu ý trên Windows: nếu lệnh `python` mặc định trỏ tới Microsoft Store stub, hãy dùng `py -X utf8 -m pip install -r ...`.

### 3. Khởi tạo một bộ truyện mới

Nhập vào Claude Code:

```bash
/webnovel-init
```

Sau khi khởi tạo xong, hệ thống sẽ tạo cấu trúc thư mục dự án truyện như sau (đừng đổi tên bốn thư mục `Chính-văn/`, `Dàn-ý/`, `Thiết-lập/`, `Báo-cáo-thẩm-định/`, vì script và Dashboard nhận diện theo tên này):

```text
project-root/
├── .story-system/        # Hợp đồng, bản chốt chương và kiểm toán sự kiện
├── .webnovel/            # Trạng thái, chỉ mục, tóm tắt, sao lưu và trí nhớ dài hạn
├── Chính-văn/            # Chính văn các chương truyện
├── Dàn-ý/                # Tổng cương, dàn ý quyển, dòng thời gian và dàn ý chương
├── Thiết-lập/            # Bộ thiết lập thế giới quan, nhân vật, hệ thống sức mạnh
└── Báo-cáo-thẩm-định/    # Báo cáo thẩm định chương
```

> **Đã có truyện tạo bằng bản tiếng Trung (tên thư mục trong truyện còn là chữ Hán)?** Bản này không đọc được cấu trúc cũ. Hãy chuyển một lần bằng lệnh sau; lệnh chỉ in kế hoạch, thêm `--apply` thì mới sửa và luôn tự sao lưu vào `.webnovel/backups/` trước:
>
> ```bash
> python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" localize-project
> ```

### 4. Cấu hình RAG

Đi vào thư mục gốc của dự án truyện, sao chép `.env.example` thành `.env` rồi điền API Key:

```bash
cp .env.example .env
```

Cấu hình tối thiểu:

```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```

Nên điền Embedding Key trước khi viết. Khi thiếu Key, tìm kiếm tự lùi về từ khóa BM25, nhưng bước tạo embedding sau mỗi chương bị ghi là lỗi và chặn chương kế tiếp; chi tiết và lưu ý về quyền riêng tư xem tại [RAG và cấu hình](docs/guides/rag-and-config.md). Cả Embedding lẫn Rerank đều có thể thay bằng bất kỳ endpoint nào tương thích chuẩn OpenAI.

### 5. Bắt đầu lập dàn ý và viết truyện

```bash
/webnovel-plan 1      # Lập dàn ý quyển 1
/webnovel-write 1     # Viết chương 1
/webnovel-review 1-5  # Thẩm định chương 1–5
/webnovel-query "phục bút"  # Tra cứu phục bút / trạng thái dự án
```

### 6. Mở bảng điều khiển trực quan

```bash
/webnovel-dashboard
```

Dashboard là giao diện chỉ đọc giúp xem trạng thái dự án, đồ thị quan hệ thực thể, nội dung chương, phục bút và dữ liệu sức hút đọc tiếp. Frontend đã được đóng gói sẵn đi kèm plugin nên không cần chạy `npm build` trên máy.

## Quy trình viết chương

`/webnovel-write` không phải kiểu giao hết cho model sinh một lượt rồi thôi, mà là một pipeline hoàn chỉnh có các trạm kiểm soát:

1. Kiểm tra sơ bộ (`preflight`) thư mục dự án, placeholder và tình trạng Story System
2. Làm mới runtime contract của chương hiện tại
3. Gọi `context-agent` xuất phiếu nhiệm vụ viết chương
4. Dựa theo phiếu nhiệm vụ để phác thảo chính văn
5. Gọi `reviewer` thẩm định đa chiều; nếu có blocking issue chưa xử lý thì chặn lại
6. Trau chuốt, định dạng và kiểm tra cuối theo chuẩn Anti-AI
7. Gọi `data-agent` trích xuất sự kiện thực tế
8. Tạo `CHAPTER_COMMIT`, kích hoạt cập nhật 5 tầng chiếu (`state`, `index`, `summary`, `memory`, `vector`)
9. Thực hiện sao lưu ở cấp độ chương

Thiết kế này tách bạch giữa "viết thế nào" và "đã viết những gì": văn phong và nhịp điệu có thể bay bổng tự do, nhưng những sự kiện đã xảy ra trong truyện bắt buộc phải được ghi sổ, thẩm định và lưu trữ rành mạch.

### Cách đọc báo cáo cuối phiên

Khi `/webnovel-init`, `/webnovel-plan`, `/webnovel-write` và `/webnovel-review` kết thúc, hệ thống luôn trả về một báo cáo cuối phiên thân thiện với tác giả thay vì đổ thẳng JSON nội bộ, traceback hoặc log lệnh dài dòng. Báo cáo mở đầu bằng một dòng trạng thái tổng:

- **Đã hoàn thành**: Sản phẩm mục tiêu và các bước kiểm tra then chốt đều đạt, có thể sang bước kế tiếp.
- **Hoàn thành một phần**: Sản phẩm chính đã được giữ lại, nhưng có mục được bỏ qua, mục hệ thống đã tự xử lý hoặc phần nhỏ chờ xác nhận.
- **Cần bạn xử lý**: Hệ thống đã dừng tại điểm an toàn, cần bạn quyết định hướng sáng tác, chọn giữ/bỏ sự kiện, ghi đè tệp hay hướng xử lý blocking issue.
- **Chưa hoàn thành**: Sản phẩm then chốt chưa tạo được một cách tin cậy; hãy chạy lại hoặc kiểm tra theo hướng dẫn khôi phục trong báo cáo.

Bên dưới cố định 3 phần: (1) tệp đã tạo và tiến độ hoàn thành, (2) vấn đề phát sinh hoặc bước chậm bất thường trong quá trình chạy, và (3) gợi ý bước tiếp theo. Những việc hệ thống tự khắc phục được (chẳng hạn projection bị lỗi nhưng đã chạy bù thành công) cũng được ghi rõ; chỉ khi gặp sự cố không thể tự khôi phục mới nhắc bạn mở `.webnovel/logs/run_last.log`.

Trong lúc chạy, hệ thống chỉ hiện một số mốc tiến độ ngắn gọn cho biết đang làm gì và sắp tạo ra gì; chỉ khi cần bạn phân xử hướng cốt truyện, tính nhất quán sự kiện, rủi ro ghi đè tệp hoặc blocking issue mới hỏi ý kiến. Khi chạy lại cùng một lệnh `/webnovel-write <số chương>`, hệ thống kiểm tra điểm dừng tin cậy trước để tiếp tục từ chỗ lỗi nếu có thể, không ghi đè lại chính văn, báo cáo thẩm định, commit hoặc bản sao lưu đã hoàn tất hợp lệ.

## Thể loại tích hợp sẵn

Plugin tích hợp sẵn 37 mẫu thể loại tiểu thuyết mạng Trung Quốc và hỗ trợ kết hợp nhiều thể loại với nhau. Dưới đây là một số ví dụ tiêu biểu:

| Nhóm | Thể loại tiêu biểu |
|------|----------|
| Huyền huyễn & Tu tiên | Tu tiên, Dòng hệ thống, Cao võ, Tây huyễn, Dòng vô hạn, Mạt thế, Khoa huyễn |
| Đô thị & Hiện đại | Đô thị dị năng, Đô thị đời thường, Đô thị não động, Đề tài hiện thực, eSports, Truyện livestream |
| Ngôn tình | Ngôn tình cổ đại, Cung đấu trạch đấu, Ngọt sủng thanh xuân, Hào môn tổng tài, Ngôn tình cẩu huyết, Truyện thế thân, Điền văn |
| Thể loại đặc thù | Quy tắc quái đàm, Huyền nghi não động, Huyền nghi linh dị, Lịch sử cổ đại, Kháng chiến điệp chiến, Truyện ngắn kiểu Zhihu, Cthulhu |

Danh sách đầy đủ xem tại [Tài liệu mẫu thể loại](docs/guides/genres.md).

## Tra cứu nhanh lệnh

### Lệnh Skill trên Claude Code

| Lệnh | Ví dụ | Mục đích |
|------|------|------|
| `/webnovel-init` | `/webnovel-init` | Khởi tạo dự án truyện mới |
| `/webnovel-plan` | `/webnovel-plan 1` | Tạo dàn ý quyển, dòng thời gian và dàn ý chương |
| `/webnovel-write` | `/webnovel-write 45` | Viết và commit chương chỉ định |
| `/webnovel-review` | `/webnovel-review 1-5` | Thẩm định phạm vi chương |
| `/webnovel-query` | `/webnovel-query Tiêu Viêm` | Tra cứu nhân vật, phục bút, trạng thái... |
| `/webnovel-learn` | `/webnovel-learn "Cách cài móc câu này hiệu quả"` | Ghi kinh nghiệm viết vào trí nhớ dự án |
| `/webnovel-dashboard` | `/webnovel-dashboard` | Khởi chạy bảng điều khiển trực quan chỉ đọc |
| `/webnovel-doctor` | `/webnovel-doctor --chapter 12` | Kiểm tra sức khỏe chỉ đọc cho tệp, DB, RAG và gói phụ thuộc |

### Cổng CLI

Mọi công cụ dòng lệnh đều gọi thống nhất qua `scripts/webnovel.py`:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" <subcommand> [args]
```

Các lệnh con thường dùng:

| Lệnh con | Mô tả |
|--------|------|
| `where` | In đường dẫn thư mục gốc dự án truyện đang phân giải được |
| `preflight` | Kiểm tra đường dẫn plugin, thư mục gốc dự án và sức khỏe Story System |
| `project-status` | Xuất trạng thái ngắn gọn cho máy đọc, giai đoạn (`phase`) và bước tiếp theo |
| `doctor` | Kiểm tra sức khỏe dự án theo giai đoạn, chỉ ra tác động và gợi ý sửa |
| `write-gate` | Kiểm tra 3 ranh giới tự nhiên: trước khi viết, trước khi commit, sau khi commit |
| `projections` | Chạy bù hoặc phát lại (`replay`) các projection từ commit sẵn có |
| `story-system` | Tạo hợp đồng hạt giống (`seed`) và runtime contracts |
| `chapter-commit` | Chốt sự kiện chương (`CHAPTER_COMMIT`) và kích hoạt cập nhật projection |
| `story-events` | Tra cứu sự kiện chương hoặc kiểm tra tính toàn vẹn chuỗi sự kiện |
| `memory` | Xem, tra cứu, xuất và điền bù trí nhớ dài hạn |
| `rag` | Quản lý chỉ mục vector và trạng thái truy xuất |
| `status` | Xuất báo cáo sức khỏe tổng quan của dự án |
| `localize-project` | Chuyển dự án tạo bằng bản tiếng Trung sang cấu trúc tiếng Việt |

Xem thêm đầy đủ các lệnh tại [Chi tiết lệnh](docs/guides/commands.md).

## Điều hướng tài liệu

| Tài liệu | Nội dung |
|------|------|
| [Trung tâm tài liệu](docs/README.md) | Mục lục toàn bộ tài liệu và thứ tự đọc khuyến nghị |
| [Kiến trúc hệ thống & mô-đun](docs/architecture/overview.md) | Triết lý cốt lõi, phân công Agent, thiết kế Story System |
| [Chi tiết lệnh](docs/guides/commands.md) | Tra cứu nhanh lệnh Skill và lệnh con CLI |
| [RAG và cấu hình](docs/guides/rag-and-config.md) | Quy trình truy xuất, biến môi trường, model mặc định |
| [Mẫu thể loại](docs/guides/genres.md) | 37 mẫu thể loại và quy tắc phối trộn thể loại kết hợp |
| [Cấu trúc dự án & vận hành](docs/operations/operations.md) | Phân tầng thư mục, kiểm tra sức khỏe, sao lưu và khôi phục |
| [Phát hành plugin](docs/operations/plugin-release.md) | Quy trình phát hành Marketplace và đồng bộ phiên bản |

## Phát triển và kiểm thử

Sau khi clone kho mã nguồn, cài đặt các gói phụ thuộc:

```bash
python -m pip install -r requirements.txt
python -m pip install -r webnovel-writer/scripts/requirements.txt
```

Chạy bộ kiểm thử:

```bash
python -m pytest
```

Frontend của Dashboard nằm tại `webnovel-writer/dashboard/frontend/`, bản phát hành đã đóng gói sẵn sản phẩm build trong `dist/`. Khi phát triển giao diện, vào trực tiếp thư mục đó để chạy:

```bash
npm install
npm run dev
```

## Xử lý sự cố

Ưu tiên chạy kiểm tra sơ bộ trước:

```bash
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" preflight
python -X utf8 "<CLAUDE_PLUGIN_ROOT>/scripts/webnovel.py" --project-root "<PROJECT_ROOT>" doctor --format text
```

Các điểm cần kiểm tra kỹ:

- `story_runtime.mainline_ready` có là `true` hay không
- `.story-system/commits/chapter_XXX.commit.json` có tồn tại và ở trạng thái `accepted` hay không
- `projection_status` có toàn bộ là `done` hoặc `skipped` hay không
- `index.db`, `summaries/`, `memory_scratchpad.json` có được tạo bình thường hay không
- Đã ghi RAG API Key vào tệp `.env` ở thư mục gốc dự án truyện chưa

Xem thêm hướng dẫn vận hành tại [Cấu trúc dự án & vận hành](docs/operations/operations.md).

## Đóng góp

Hoan nghênh gửi Issue và PR. Nên sử dụng mẫu có sẵn trong kho mã nguồn để điền rõ các bước tái hiện, thông tin môi trường, phạm vi ảnh hưởng và cách kiểm chứng; đồng thời nhớ ẩn các thông tin nhạy cảm trước khi gửi.

Quy trình gợi ý:

```bash
git checkout -b feature/your-feature
git commit -m "feat: add your feature"
git push origin feature/your-feature
```

Các hướng đóng góp phù hợp:

- Mẫu thể loại và quy tắc thể loại mới
- Tiêu chí thẩm định chương sâu và sắc bén hơn
- Kiến trúc thông tin và trực quan hóa trên Dashboard
- Truy xuất RAG, khử nhập nhằng thực thể, trí nhớ dài hạn
- Lỗi tương thích Windows/macOS/Linux
- Tài liệu, dự án mẫu và hướng dẫn cho người mới

## Tóm tắt cập nhật

| Phiên bản | Thay đổi chính |
|------|----------|
| **v6.2.1 (hiện tại)** | Sửa lỗi từ chối truy cập ngẫu nhiên (WinError 5) trên Windows khi commit chương: tự động thử lại nếu tệp tư liệu đang bị khóa tạm thời |
| **v6.2.0** | Kết quả viết chương rõ ràng hơn, dễ khôi phục hơn sau khi gặp lỗi |
| **v6.1.0** | Gia cố runtime cho plugin: thêm `doctor` / `project-status` / `write-gate` / phát lại projection, hooks, eval hành vi và kiểm tra phát hành |
| **v6.0.0** | Ra mắt trọn vẹn chuỗi Story System (hợp đồng hạt giống + runtime contracts + commit chương + kiểm toán sự kiện), bổ sung kiểm thử tích hợp |
| **v5.5.5** | Khép kín vòng lặp trí nhớ dài hạn: nạp ngữ cảnh trước khi viết + kết tinh sau khi viết, thêm lệnh vận hành `memory` |
| **v5.5.4** | Siết chặt ràng buộc trong prompt chuỗi viết, thống nhất câu chữ thẩm định và báo cáo |
| **v5.5.3** | Thống nhất lệnh kiểm tra sơ bộ `preflight`, sửa lỗi mã hóa ký tự trên terminal Windows |
| **v5.5.2** | Đồng bộ tên chương trong dàn ý vào tên tệp chính văn |
| **v5.5.1** | Sửa lỗi trích xuất ngữ cảnh dàn ý cấp quyển, bổ sung tài liệu cho Dashboard và lệnh Learn |
| **v5.5.0** | Ra mắt Dashboard trực quan chỉ đọc, hỗ trợ tự động làm mới theo thời gian thực |
| **v5.4.4** | Tích hợp cơ chế cài đặt qua Plugin Marketplace |
| **v5.4.3** | Nâng cấp ngữ cảnh thông minh RAG (`auto/graph_hybrid` lùi về BM25 khi cần) |
| **v5.3** | Ra mắt hệ thống sức hút đọc tiếp (Hook / Cool-point / vi trả thưởng / theo dõi nợ sức hút) |

## Giấy phép mã nguồn mở

Dự án này sử dụng giấy phép [GPL v3](LICENSE).

## Lịch sử Star

[![Star History Chart](https://api.star-history.com/svg?repos=lingfengQAQ/webnovel-writer&type=Date)](https://star-history.com/#lingfengQAQ/webnovel-writer&Date)

## Ghi nhận & Cảm ơn

Dự án gốc được phát triển theo phong cách Vibe Coding với sự phối hợp của Claude Code, Gemini CLI và Codex.

Nguồn cảm hứng: [Bài viết trên Linux.do](https://linux.do/t/topic/1397944/49)

Cảm ơn `oh-story-claudecode` đã cung cấp tài liệu tham khảo cho quy trình phân tích truyện mẫu.
