# RAG và cấu hình

## Luồng tìm kiếm RAG

Khi viết, hệ thống tự tìm nội dung liên quan trong các chương trước để giữ nhất quán.

```text
Truy vấn → QueryRouter(auto) → vector / bm25 / hybrid / graph_hybrid
                     └→ Hòa trộn RRF + Rerank → Top-K
```

- Chế độ mặc định là `auto`: ưu tiên tìm kiếm vector, thất bại thì tự lùi về BM25
- Chế độ `graph_hybrid` cộng thêm liên kết từ đồ thị thực thể

### Model mặc định

| Thành phần | Model mặc định |
|------|----------|
| Embedding | `Qwen/Qwen3-Embedding-8B` (chạy trên ModelScope) |
| Reranker | `jina-reranker-v3` (chạy trên Jina AI) |

## Thứ tự nạp biến môi trường

Hệ thống nạp cấu hình theo thứ tự ưu tiên sau (mục đứng trước được ưu tiên):

1. **Biến môi trường của tiến trình** (ưu tiên cao nhất)
2. `.env` trong **thư mục gốc dự án truyện**
3. **Toàn cục cấp người dùng**: `~/.claude/webnovel-writer/.env`

## Cấu hình `.env` tối thiểu

Sau khi khởi tạo dự án, hệ thống tự tạo `.env.example`; sao chép thành `.env` rồi điền API Key là được:

```bash
cp .env.example .env
```

Nội dung bắt buộc:

```bash
EMBED_BASE_URL=https://api-inference.modelscope.cn/v1
EMBED_MODEL=Qwen/Qwen3-Embedding-8B
EMBED_API_KEY=your_embed_api_key

RERANK_BASE_URL=https://api.jina.ai/v1
RERANK_MODEL=jina-reranker-v3
RERANK_API_KEY=your_rerank_api_key
```

## Lưu ý

- Khi chưa cấu hình Embedding Key, tìm kiếm ngữ nghĩa tự lùi về BM25 (hiệu quả kém hơn tìm kiếm vector).
- **Quyền riêng tư:** khi tạo chỉ mục hoặc commit chương, tóm tắt và dữ kiện của chương được gửi tới `EMBED_BASE_URL`, kể cả khi chưa điền Key (máy chủ sẽ từ chối với lỗi 401, nhưng nội dung đã được gửi đi). Muốn giữ mọi thứ trên máy, hãy trỏ `EMBED_BASE_URL` tới một dịch vụ embedding chạy cục bộ (ví dụ Ollama).
- Khi bước tạo embedding thất bại, projection `vector` bị ghi là `failed` và `project-status` báo `projection_failed`, chặn việc viết chương tiếp theo. Hãy điền Key (hoặc dùng dịch vụ cục bộ) rồi chạy `projections retry --chapter N`.
- Nên cấu hình `${PROJECT_ROOT}/.env` riêng cho từng truyện, tránh lẫn cấu hình giữa nhiều dự án.
- Model Embedding và Rerank có thể thay bằng bất kỳ API nào tương thích định dạng OpenAI.
