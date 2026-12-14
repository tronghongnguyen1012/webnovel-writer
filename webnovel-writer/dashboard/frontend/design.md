# Quy chuẩn thiết kế PIXEL WRITER HUB

> Quy chuẩn thiết kế frontend của Dashboard; mọi trang đều phải tuân thủ.
> Bản xem trước nguyên mẫu: `docs/archive/architecture/dashboard-prototype.html`

## Phong cách thị giác: Pixel cổ điển / Game 8-bit

Giống như bảng trạng thái RPG kết hợp với bảng điều khiển sáng tác. Vui mắt, đậm chất kỹ thuật, chính xác từng điểm ảnh.

## Bảng màu

| Biến | Mã màu | Công dụng |
|------|--------|-----------|
| `--bg-main` | `#fff7e8` | Nền trang (kèm lưới ô 14px) |
| `--bg-panel` | `#fffdf6` | Nền trong bảng/khung |
| `--bg-card` | `#fffaf0` | Nền thẻ (card) |
| `--bg-card-2` | `#fff3d5` | Đầu bảng, thẻ phụ |
| `--text-main` | `#2a220f` | Chữ chính |
| `--text-sub` | `#5d5035` | Chữ phụ |
| `--text-mute` | `#8f7f5c` | Nhãn, placeholder |
| `--accent-blue` | `#26a8ff` | Nhấn chính (chỉ số, trạng thái active) |
| `--accent-purple` | `#7f5af0` | Nhấn phụ (Strand, badge) |
| `--accent-green` | `#2ec27e` | Thành công (thẩm định đạt, đã thu hồi) |
| `--accent-amber` | `#f5a524` | Cảnh báo (phục bút khẩn cấp, điểm trung bình) |
| `--accent-red` | `#d7263d` | Nguy hiểm (blocking, quá hạn) |
| `--accent-cyan` | `#00b8d4` | Thông tin (badge) |
| `--border-main` | `#2a220f` | Viền chính |
| `--border-soft` | `#8f7f5c` | Viền phụ |

### Thứ tự màu chuỗi ECharts

```
['#26a8ff', '#f5a524', '#7f5af0', '#2ec27e', '#d7263d', '#00b8d4', '#ff5c8a']
```

### Màu riêng cho Strand

| Strand | Mã màu | CSS class |
|--------|--------|-----------|
| Quest | `#26a8ff` | `.strand-quest` |
| Fire | `#ff5c8a` | `.strand-fire` |
| Constellation | `#7f5af0` | `.strand-constellation` |

### Màu trạng thái phục bút

| Trạng thái | Mã màu | Badge |
|------------|--------|-------|
| Quá hạn (overdue) | `#d7263d` | `.badge-red` |
| Khẩn cấp (urgent) | `#f5a524` | `.badge-amber` |
| Đang hoạt động (active) | `#26a8ff` | `.badge-blue` |
| Đã thu hồi (resolved) | `#2ec27e` | `.badge-green` |

## Phông chữ

- **Tiêu đề/Logo**: `Press Start 2P`, 11px, giãn chữ 0.08em
- **Chính văn/Dữ liệu**: `Inter`, `Noto Sans`, `Segoe UI` (dự phòng `Noto Sans SC`), 14px, font-weight 500–700
- **Chữ số**: `tabular-nums` (chữ số đồng độ rộng)
- **Chú giải/Nhãn nhỏ**: `Inter` / `Noto Sans` 13px, font-weight 600

## Viền và đổ bóng

- Thẻ: `3px solid #2a220f`, bóng `6px 6px 0 #2a220f`
- Khung phụ: `2px solid #8f7f5c`, bóng `3px 3px 0 #8f7f5c`
- Không bo góc (0px) — phong cách pixel không bo góc
- Toàn bộ đường viền thẳng và sắc nét

## Quy chuẩn thành phần (Component)

**Badge**: `2px solid #2a220f`, padding `3px 8px`, phối màu theo các class `.badge-*`.

**Bảng**: bọc trong `.table-wrap`, đầu bảng nền `--bg-card-2`, hover dòng `#fff4d8`, hỗ trợ phân trang.

**Thanh tiến độ**: cao `12px`, viền cứng `2px`, nền tô chuyển sắc `#26a8ff → #7f5af0`.

**Nút/Điều hướng**: viền `2px solid`, khi hover dịch nhẹ `-1px, -1px`. Trạng thái active nền xanh lam nhạt.

**Thẻ thống kê**: `.stat-card` gồm `.stat-label` (màu mute 13px), `.stat-value` (màu accent-blue 28px), `.stat-sub` (màu sub 13px).

**Bộ phân trang (Pager)**: `← {N} trước` / `Thông tin trang` / `Trang sau →` / `Tới mới nhất →`, nút dùng style `.page-btn`.

**Nhóm nút lọc**: `.filter-group` sắp xếp flex, `.filter-btn` viền 2px, trạng thái active nền và viền xanh lam.

## Theme pixel cho ECharts

Đăng ký dưới tên theme `pixel`, toàn bộ biểu đồ dùng thống nhất `echarts.init(el, 'pixel')`.

### Điểm chính cấu hình theme

```js
{
  color: ['#26a8ff','#f5a524','#7f5af0','#2ec27e','#d7263d','#00b8d4','#ff5c8a'],
  backgroundColor: 'transparent',
  tooltip: {
    backgroundColor: '#fffaf0',
    borderColor: '#2a220f',
    borderWidth: 2,
    extraCssText: 'border-radius:0;box-shadow:3px 3px 0 #2a220f;'
  },
  // Trục tọa độ
  axisLine:  { lineStyle: { color: '#8f7f5c', width: 2 } },
  axisLabel: { color: '#8f7f5c', fontSize: 12 },
  splitLine: { lineStyle: { color: '#e8dcc4', type: 'dashed' } }
}
```

### Quy tắc chung cho biểu đồ

| Quy tắc | Mô tả |
|---------|-------|
| Không bo góc | tooltip, bar, node đều không dùng `borderRadius` |
| Viền nét cứng | Mọi item `borderColor: '#2a220f', borderWidth: 2` |
| Điểm vuông | Điểm dữ liệu biểu đồ đường `symbol: 'rect', symbolSize: 8` |
| Nét 3px | Biểu đồ đường `lineStyle.width: 3`, không dùng `smooth` |
| Cột vuông | Biểu đồ cột mặc định góc vuông |
| Tô vùng dưới đường | Dùng gradient tuyến tính trong suốt từ 20% về 0% |
| markLine | Đường trung bình / chương hiện tại dùng `type: 'dashed'` hoặc `solid`, màu theo ngữ nghĩa |

## Đặc tả biểu đồ từng trang

### Trang Tổng quan (OverviewPage)

| Biểu đồ | Loại | Dữ liệu | Tương tác |
|---------|------|---------|-----------|
| Xu hướng điểm thẩm định | Biểu đồ đường (line) | `overall_score` mỗi chương | Phân trang (50 chương/trang) + markLine trung bình |
| Phân bố số chữ | Biểu đồ cột (bar) | Tổng số chữ theo quyển | Nhãn hiển thị số chữ định dạng `vi-VN` |
| Phân bố tổng thể Strand | Biểu đồ vành khuyên (pie) | Số đếm quest/fire/constellation | Nhãn phần trăm |
| Top 5 phục bút khẩn cấp | Bảng | Nội dung, trạng thái, chương cắm, chương mục tiêu, độ khẩn cấp | — |

### Trang Từ điển nhân vật (CharactersPage)

| Biểu đồ | Loại | Dữ liệu | Tương tác |
|---------|------|---------|-----------|
| Đồ thị quan hệ | graph (đồ thị lực đẩy) | entities + relationships | **Thanh trượt dòng thời gian chương** + Phát/Tạm dừng |

**Đặc tả dòng thời gian đồ thị quan hệ:**
- Thanh trượt (`<input type="range">`) điều chỉnh chương hiện tại, phạm vi 1 ~ chương mới nhất
- Nút (node) lọc hiển thị theo `first_appearance <= chương hiện tại`
- Cạnh (edge) lọc theo `chapter <= chương hiện tại`, nhãn tiến hóa theo chương (ví dụ "Mới quen" → "Túc địch")
- Nút Phát: mỗi 120ms tiến 5 chương, tự động chạy tới cuối
- Badge bên phải hiển thị theo thời gian thực số chương hiện tại + số nút đang hiện
- Nút: hình vuông (`symbol: 'rect'`), nhân vật chính phóng to + màu vàng kim (`#f5a524`)
- Cạnh: đường thẳng + nhãn, `curveness: 0.1`
- Màu phân loại: Nhân vật (`角色`) `#26a8ff`, Thế lực (`势力`) `#7f5af0`, Địa điểm (`地点`) `#2ec27e`

### Trang Radar nhịp truyện (PacingPage)

| Biểu đồ | Loại | Dữ liệu | Tương tác |
|---------|------|---------|-----------|
| Diễn biến độ mạnh móc câu | Đường tô vùng (line + areaStyle) | `hook_strength` mỗi chương | Phân trang (50 chương/trang) |
| Phân bố Strand | Cột chồng (bar, stack) | Phân bổ strand từng chương | Phân trang |
| Phân bố số chữ | Biểu đồ hộp (boxplot) | Nhóm theo quyển | — |

### Trang Theo dõi phục bút (ForeshadowingPage)

| Biểu đồ | Loại | Dữ liệu | Tương tác |
|---------|------|---------|-----------|
| Dòng thời gian phục bút | Biểu đồ thanh tùy chỉnh (custom series) | Chương cắm → Chương mục tiêu | Đường dọc xanh chương hiện tại (`z:10` nổi trên cùng), tô màu theo trạng thái |

**Đặc tả biểu đồ Gantt:**
- Trục Y: tên phục bút (đảo ngược, khẩn cấp ở trên)
- Trục X: khoảng chương, `axisLabel: 'Ch.{N}'`
- Màu thanh: overdue `#d7263d`, urgent `#f5a524`, active `#26a8ff`, resolved `#2ec27e`
- Đường dọc chương hiện tại: `markLine` + `z: 10` (nằm trên các thanh), `label.position: 'end'`
- Mặc định chỉ hiện Đang hoạt động + Khẩn cấp, thu gọn Đã thu hồi
- Trục hoành tự động co giãn theo vùng dữ liệu (không trải kín 1..chương tối đa)

### Trang Trạng thái hệ thống (SystemPage)

Thuần thẻ thống kê + bảng dữ liệu, không có biểu đồ.

## Bố cục

- Thanh bên 240px (nền chuyển sắc vàng `#ffe8b8 → #ffe19f`), viền phải `3px`
- Vùng nội dung chính cuộn dọc được, padding 22px
- Lưới thẻ thống kê `repeat(auto-fill, minmax(220px, 1fr))`
- Thẻ biểu đồ toàn chiều ngang, cao 320px (mặc định) / 420px (đồ thị quan hệ `.tall`) / 380px (Gantt `.gantt`)

## Điều hướng

| Biểu tượng | Nhãn | Đường dẫn |
|------------|------|-----------|
| `chart-bar` | Tổng quan | `/` |
| `users` | Từ điển nhân vật | `/characters` |
| `trending-up` | Radar nhịp truyện | `/pacing` |
| `bookmark` | Theo dõi phục bút | `/foreshadowing` |
| `folder` | Duyệt tài liệu | `/files` |
| `sliders` | Trạng thái hệ thống | `/system` |

## Tối ưu cho dữ liệu lớn

- Mọi biểu đồ chuỗi thời gian mặc định hiển thị cửa sổ 50 chương gần nhất, hỗ trợ lật trang + "Tới mới nhất"
- Số chữ nhóm theo từng quyển, không trải phẳng toàn bộ chương cùng lúc
- Biểu đồ Gantt mặc định chỉ hiển thị Đang hoạt động + Khẩn cấp, có thể chọn bộ lọc để mở mục Đã thu hồi
- Dòng thời gian đồ thị quan hệ khi phát bước nhảy 5 chương/120ms, không render lại từng chương lẻ

## Biểu tượng (Icons)

Dùng biểu tượng pixel lưới 24×24 SVG `fill="currentColor"` (`src/icons.jsx`), không khử răng cưa, màu kế thừa từ phần tử cha, khớp với bảng màu pixel.

### Ánh xạ biểu tượng điều hướng

| Trang | Tên biểu tượng | Component |
|-------|----------------|-----------|
| Tổng quan | `chart-bar` | `<ChartBarIcon />` |
| Từ điển nhân vật | `users` | `<UsersIcon />` |
| Radar nhịp truyện | `trending-up` | `<TrendingUpIcon />` |
| Theo dõi phục bút | `bookmark` | `<BookmarkIcon />` |
| Duyệt tài liệu | `folder` | `<FolderIcon />` |
| Trạng thái hệ thống | `sliders` | `<SlidersIcon />` |

### Biểu tượng thường dùng khác

| Mục đích | Tên biểu tượng |
|----------|----------------|
| Phát/Tạm dừng | `play` / `pause` |
| Lật trang | `chevron-left` / `chevron-right` |
| Tới mới nhất | `chevrons-right` |
| Làm mới/Chẩn đoán | `reload` |
| Trạng thái kết nối | `wifi` / `wifi-off` |
| Tìm kiếm/Lọc | `search` / `filter` |

## Những điều không làm

- Không bo góc
- Không nền gradient (trừ thanh tiến độ và thanh bên)
- Không đổ bóng mềm (soft shadow)
- Không glassmorphism / neumorphism
- Không dùng emoji làm biểu tượng — dùng SVG pixel
- Không dùng biểu đồ 3D (đã thay thế bằng ECharts 2D graph)
