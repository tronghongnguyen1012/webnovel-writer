# Kế hoạch làm lại frontend Dashboard

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** làm lại frontend của dashboard: cắt dữ liệu thừa, thêm trực quan hóa dữ liệu, tách tệp, thêm trang theo dõi phục bút và trang trạng thái hệ thống.

**Architecture:** React 19 + Vite, thêm thư viện biểu đồ và định tuyến. Backend bổ sung API tổng hợp.

**Tech Stack:** React 19, Vite, react-router-dom v7, Apache ECharts (echarts + echarts-for-react), Pixelarticons (pixelarticons)

**Design:** phong cách thị giác và dạng biểu đồ cụ thể chờ xác nhận, xem `dashboard/frontend/design.md` (chờ cập nhật)

---

## Cấu trúc tệp

### Frontend (dashboard/frontend/src/)

```
src/
├── main.jsx                    # Cửa vào, gắn Router
├── App.jsx                     # Layout shell (thanh bên + Router Outlet + SSE)
├── api.js                      # Gọi API (giữ, bổ sung endpoint mới)
├── index.css                   # Style toàn cục
├── components/
│   ├── ChartWrapper.jsx        # Lớp bọc component biểu đồ (thống nhất phong cách)
│   ├── Badge.jsx               # Component Badge
│   ├── Pager.jsx               # Component lật trang (duyệt dữ liệu lớn theo cửa sổ)
│   └── DataTable.jsx           # Component bảng có phân trang (rút từ MiniTable)
└── pages/
    ├── OverviewPage.jsx        # Tổng quan
    ├── CharactersPage.jsx      # Sổ tay nhân vật (gộp thực thể + đồ thị quan hệ)
    ├── PacingPage.jsx          # Ra-đa nhịp truyện
    ├── ForeshadowingPage.jsx   # Theo dõi phục bút
    ├── FilesPage.jsx           # Duyệt tài liệu (chuyển sang)
    └── SystemPage.jsx          # Trạng thái hệ thống
```

### Backend (dashboard/app.py bổ sung API)

```
/api/stats/chapter-trend       # Tổng hợp: số chữ mỗi chương + điểm thẩm định + cường độ móc câu
/api/commits                   # meta + projection_status của N commit gần nhất
/api/contracts/summary         # Tóm tắt MASTER_SETTING + hợp đồng quyển/chương hiện tại có tồn tại không
/api/env-status                # Trạng thái cấu hình môi trường RAG/Rerank (PR #50)
/api/env-status/probe          # Dò chủ động RAG/Rerank (PR #50)
```

---

## Task 1: Backend bổ sung API tổng hợp

**Files:**
- Modify: `webnovel-writer/dashboard/app.py`

- [ ] **Step 1: Thêm `/api/stats/chapter-trend`**

Truy vấn tổng hợp từ index.db, trả về một lần số chữ, điểm thẩm định, loại và cường độ móc câu của mỗi chương. Hỗ trợ tham số `limit` và `offset`, mặc định trả về 50 chương gần nhất.

- [ ] **Step 2: Thêm `/api/commits`**

Đọc các tệp JSON commit trong `.story-system/commits/`, trả về chapter, status, projection_status. Hỗ trợ tham số `limit`.

- [ ] **Step 3: Thêm `/api/contracts/summary`**

Đọc sự tồn tại của tệp trong cây hợp đồng và các trường then chốt (primary_genre/core_tone của MASTER_SETTING, số hợp đồng volume/chapter/review).

- [ ] **Step 4: Gộp API env-status của PR #50**

Trích mã `/api/env-status` và `/api/env-status/probe` từ PR #50.

- [ ] **Step 5: Test + Commit**

---

## Task 2: Hạ tầng frontend (định tuyến + tách tệp + component chung)

**Files:**
- Modify: `dashboard/frontend/package.json`
- Modify: `dashboard/frontend/src/main.jsx`
- Modify: `dashboard/frontend/src/App.jsx`
- Modify: `dashboard/frontend/src/api.js`
- Create: `dashboard/frontend/src/components/*.jsx`

- [ ] **Step 1: Cài phụ thuộc**

```bash
npm install echarts echarts-for-react react-router-dom pixelarticons
```

- [ ] **Step 2: Rút component chung**

Từ App.jsx hiện có rút Badge, DataTable (trước là MiniTable), Pager (điều khiển lật trang).

Điểm chính của component Pager:
- Hỗ trợ cỡ cửa sổ (N mục mỗi trang) + lật trang + "tới mới nhất"
- Hợp với lượng dữ liệu 500+ chương

- [ ] **Step 3: Cải tạo main.jsx thêm định tuyến**

Mỗi component page lazy import + React Router.

- [ ] **Step 4: Thu gọn App.jsx thành Layout Shell thuần**

Chỉ giữ: điều hướng thanh bên + kết nối SSE + Router Outlet. Mọi logic trang chuyển vào pages/.

- [ ] **Step 5: Cập nhật api.js**

Bổ sung hàm fetch cho endpoint mới (chapter-trend, commits, contracts-summary, env-status, env-probe).

- [ ] **Step 6: Kiểm chứng build + Commit**

---

## Task 3: Trang tổng quan

**Files:**
- Create: `dashboard/frontend/src/pages/OverviewPage.jsx`

**Tính năng:**
- Thẻ thống kê: tổng số chữ/tiến độ, chương/quyển hiện tại, trạng thái Story Runtime, điểm thẩm định trung bình, số phục bút khẩn cấp
- Trực quan hóa điểm thẩm định: biểu đồ đường ECharts, hỗ trợ lật trang (mặc định N chương gần nhất)
- Trực quan hóa phân bố số chữ: biểu đồ cột ECharts, nhóm theo quyển
- Phân bố tổng thể Strand Weave
- Bảng Top 5 phục bút khẩn cấp
- Thẻ tóm lược 3 chương gần nhất

**Xóa:**
- MergedDataView (góc nhìn toàn bộ dữ liệu)
- Hằng số FULL_DATA_GROUPS / FULL_DATA_DOMAINS

**Thích ứng dữ liệu lớn:**
- Component trực quan mặc định hiện cửa sổ gần nhất, hỗ trợ lật trang
- Số chữ nhóm theo quyển, không trải hết mọi chương một lần

- [ ] **Step 1: Hiện thực + kiểm chứng build + Commit**

---

## Task 4: Trang sổ tay nhân vật

**Files:**
- Create: `dashboard/frontend/src/pages/CharactersPage.jsx`

**Tính năng:**
- Tab 1 góc nhìn danh sách: danh sách thực thể + lọc + bảng chi tiết + lịch sử thay đổi trạng thái (giữ logic hiện có)
- Tab 2 đồ thị quan hệ: ECharts graph series (dàn theo lực) + thanh trượt trục thời gian theo chương

Điểm chính của trục thời gian đồ thị quan hệ:
- Thanh trượt điều khiển chương hiện tại, nút/cạnh lọc theo `first_appearance` / `chapter`
- Nhãn quan hệ hỗ trợ đổi theo chương (như "mới quen"→"túc địch")
- Nút phát/tạm dừng, tự tiến chương
- Hiện số chương hiện tại + số nút đang nhìn thấy

- [ ] **Step 1: Hiện thực + Commit**

---

## Task 5: Trang ra-đa nhịp truyện

**Files:**
- Create: `dashboard/frontend/src/pages/PacingPage.jsx`

**Tính năng:**
- Diễn biến cường độ móc câu: biểu đồ vùng ECharts, hỗ trợ lật trang, mỗi trang N chương
- Phân bố Strand: biểu đồ cột chồng ECharts, phân bố Strand từng chương
- Phân bố số chữ: biểu đồ cột ECharts, nhóm theo quyển

**Thích ứng dữ liệu lớn:**
- Mọi component hỗ trợ lật trang + "tới mới nhất"

- [ ] **Step 1: Hiện thực + Commit**

---

## Task 6: Trang theo dõi phục bút

**Files:**
- Create: `dashboard/frontend/src/pages/ForeshadowingPage.jsx`

**Tính năng:**
- Thẻ thống kê: tổng phục bút, đang mở, đã thu hồi, khẩn cấp/quá hạn
- Nút lọc trạng thái: tất cả / khẩn cấp / đang mở / đã thu hồi
- Dòng thời gian phục bút: ECharts bar series tùy biến (Gantt ngang), chương chôn→chương mục tiêu, màu theo trạng thái, vạch xanh đánh dấu chương hiện tại
- Bảng phục bút đầy đủ: nội dung, trạng thái, chương chôn, chương mục tiêu, độ khẩn

**Thích ứng dữ liệu lớn:**
- Biểu đồ Gantt mặc định chỉ hiện đang mở + khẩn cấp, đã thu hồi thì gập lại
- Phạm vi trục ngang tự thích ứng (không trải kín 1-500)

- [ ] **Step 1: Hiện thực + Commit**

---

## Task 7: Trang trạng thái hệ thống

**Files:**
- Create: `dashboard/frontend/src/pages/SystemPage.jsx`

**Tính năng:**
- Trạng thái sức khỏe Story Runtime (mainline/fallback, latest commit)
- Tổng quan cây hợp đồng (thể loại/tông truyện của MASTER_SETTING, số lượng volume/chapter/review)
- Bảng lịch sử Commit gần đây (chương, accepted/rejected, projection_status 5 đường)
- Trạng thái môi trường RAG (embed/rerank key, dung lượng vector_db, rag_mode) + nút chẩn đoán

- [ ] **Step 1: Hiện thực + Commit**

---

## Task 8: Chuyển trang duyệt tài liệu + dọn dẹp cuối

**Files:**
- Create: `dashboard/frontend/src/pages/FilesPage.jsx`
- Modify: `dashboard/frontend/src/App.jsx`

- [ ] **Step 1: Chuyển FilesPage (logic không đổi)**
- [ ] **Step 2: Dọn dẹp cuối App.jsx (xóa mọi component và hằng số đã chuyển)**
- [ ] **Step 3: Build frontend + khởi động kiểm chứng cả 6 trang + Commit**

---

## Thay đổi điều hướng

| Điều hướng cũ | Điều hướng mới | Biểu tượng (Pixelarticons) | Thay đổi |
|--------|--------|---------------------|------|
| 📊 Tổng quan dữ liệu | Tổng quan | `chart-bar` | Xóa góc nhìn toàn bộ, thêm trực quan hóa |
| 👤 Từ điển thiết lập | Sổ tay nhân vật | `users` | Gộp đồ thị quan hệ, 2D thay 3D, thêm trục thời gian |
| 🕸️ Đồ thị quan hệ | _(gộp vào nhân vật)_ | — | Xóa trang riêng |
| 📝 Danh sách chương | Ra-đa nhịp truyện | `trending-up` | Trang mới |
| 📁 Duyệt tài liệu | Duyệt tài liệu | `folder` | Không đổi |
| 🔥 Sức hút đọc tiếp | Theo dõi phục bút | `bookmark` | Trang mới |
| _(không có)_ | Trạng thái hệ thống | `sliders` | Trang mới |

## Dữ liệu bị xóa

- Nhật ký truy vấn RAG, thống kê gọi công cụ, chi tiết Override contract, chi tiết sự kiện nợ
- Danh sách dữ kiện vô hiệu, dữ liệu gốc chấm điểm checklist viết, góc nhìn toàn bộ dữ liệu (MergedDataView)

## Mục chờ xác nhận (cập nhật sau khi bàn thiết kế)

- [x] ~~Xác nhận phong cách thị giác~~ → giữ phong cách pixel
- [x] ~~Chọn thư viện biểu đồ~~ → Apache ECharts (echarts + echarts-for-react)
- [x] ~~Chọn thư viện đồ thị quan hệ~~ → ECharts graph series (dàn theo lực)
- [x] ~~Dạng trực quan của điểm thẩm định~~ → biểu đồ đường
- [x] ~~Dạng trực quan của phân bố số chữ~~ → biểu đồ cột (nhóm theo quyển)
- [x] ~~Dạng trực quan của cường độ móc câu~~ → biểu đồ vùng
- [x] ~~Dạng trực quan của phân bố Strand~~ → biểu đồ cột chồng
