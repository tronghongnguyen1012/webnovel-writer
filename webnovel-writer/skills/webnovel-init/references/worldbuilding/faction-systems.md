# Hướng dẫn thiết kế hệ thống thế lực (Faction Systems)

> **Nguyên tắc cốt lõi**: Thế lực không phải phông nền trang trí mà là bộ máy đẩy tiến cốt truyện. Thiết kế thế lực tốt sẽ khiến từng lựa chọn của nhân vật chính đều căng tràn kịch tính.

---

## 1. Kiến trúc phân tầng thế lực (Hierarchy)

### Mô hình kim tự tháp
```text
Thế lực tầng đỉnh (1–3 thế lực)
  ↓ Kiểm soát / chi phối
Thế lực tầng trung (5–10 thế lực)
  ↓ Nương tựa / đối đầu
Thế lực tầng đáy (vài chục thế lực)
  ↓ Tranh đoạt tài nguyên
Tán tu / dân thường (vô số)
```

### Thế lực tầng đỉnh (Top-Tier)
- **Định nghĩa**: Nắm quyền đặt ra luật chơi của cả thế giới (ví dụ: Lục Đại Thánh Địa của giới tu tiên).
- **Đặc trưng**:
  - Sở hữu chiến lực mạnh nhất (có ít nhất một cường giả đỉnh phong trấn giữ).
  - Khống chế tài nguyên cốt lõi (như truyền tống trận duy nhất, linh mạch lớn nhất).
  - Lịch sử lâu đời (truyền thừa trên nghìn năm).
- **Quan hệ với nhân vật chính**: Giai đoạn đầu ngước nhìn → giai đoạn giữa tiếp xúc → giai đoạn sau đối trọng / thay thế.

### Thế lực tầng trung (Mid-Tier)
- **Định nghĩa**: Bá chủ một vùng (như kẻ cai trị một tòa thành hay một quốc gia).
- **Đặc trưng**:
  - Sinh tồn trong khe hẹp giữa các thế lực tầng đỉnh.
  - Nội bộ chia nhiều phe phái, đấu đá chính trị gay gắt.
  - Có tiếng nói áp đảo đối với các thế lực tầng đáy.
- **Quan hệ với nhân vật chính**: Giai đoạn đầu làm nơi trú ẩn → giai đoạn giữa làm bàn đạp → giai đoạn sau bị vượt mặt.

### Thế lực tầng đáy (Low-Tier)
- **Định nghĩa**: Gia tộc, bang phái, tiểu tông môn.
- **Đặc trưng**:
  - Tài nguyên khan hiếm, lúc nào cũng đứng trước nguy cơ bị tiêu diệt.
  - Phải nương tựa thế lực tầng trung để được bảo hộ.
  - Chính là Tân Thủ Thôn của nhân vật chính.
- **Quan hệ với nhân vật chính**: Điểm xuất phát → nhanh chóng vượt qua → khi quay về đủ sức nghiền ép toàn bộ.

---

## 2. Mạng lưới quan hệ thế lực (Relationship Network)

### Bốn kiểu quan hệ chính

#### A. Thù truyền kiếp (Blood Feud)
- **Nguyên nhân**: Ân oán tích tụ qua nhiều đời (tranh Thánh Địa, mối thù diệt tộc).
- **Đặc điểm**: Gặp nhau là đánh, không đội trời chung.
- **Vai trò cốt truyện**: Nhân vật chính gia nhập bên này thì mặc định kết thù ngay với bên kia.

#### B. Đồng minh lợi ích (Alliance)
- **Nguyên nhân**: Có chung lợi ích (chống thú triều, cùng khai phá bí cảnh).
- **Đặc điểm**: Ngoài mặt hòa nhã, sau lưng ngấm ngầm gài kèo.
- **Vai trò cốt truyện**: Phơi bày bộ mặt thật của các bên trong lúc hợp tác, đẻ ra mâu thuẫn mới.

#### C. Quan hệ phụ thuộc / chư hầu (Vassal)
- **Nguyên nhân**: Thực lực chênh lệch quá lớn, kẻ yếu phải bám víu kẻ mạnh.
- **Đặc điểm**: Kẻ mạnh bảo hộ, kẻ yếu cống nạp tài nguyên.
- **Vai trò cốt truyện**: Thế lực của nhân vật chính bị chèn ép bóc lột, châm ngòi tuyến phản kháng.

#### D. Cạnh tranh trung lập (Neutral Competition)
- **Nguyên nhân**: Không có thâm thù đại hận, nhưng cùng tranh giành một nguồn tài nguyên.
- **Đặc điểm**: Nước sông không phạm nước giếng, trừ phi đụng chạm lợi ích.
- **Vai trò cốt truyện**: Tỷ võ chiêu thân, đấu giá tranh hàng, đoạt bảo bí cảnh.

---

## 3. Mẫu thiết kế thế lực (Templates)

### Mẫu 1: Tông môn / Học viện
```markdown
**Tên gọi**: Thiên Kiếm Tông
**Loại hình**: Tông môn kiếm tu (Thế lực tầng đỉnh)
**Tài nguyên cốt lõi**:
  - Kiếm Trủng do tổ sư để lại (bên trong có trăm thanh thần kiếm)
  - Nắm giữ một đầu kiếm linh mạch cực phẩm
**Công pháp biểu trưng**: *Vạn Kiếm Quy Tông Quyết*
**Cấp bậc thế lực**: Cấp S (một trong Lục Đại Thánh Địa)
**Cấu trúc nội bộ**:
  - Nhánh Tông chủ (phe thực dụng)
  - Nhánh Đại trưởng lão (phe bảo thủ)
  - Trưởng lão Kiếm Các (phe trung lập)
**Chiến lược ngoại giao**:
  - Đời đời thông gia với Thiên Vân Tông
  - Không đội trời chung với thế lực ma đạo
  - Giữ quan hệ hữu hảo với các thương hội trung lập
**Định vị nhân vật chính**: Đệ tử ngoại môn → đệ tử thân truyền → kế nhiệm tông chủ
```

### Mẫu 2: Gia tộc / Huyết mạch
```markdown
**Tên gọi**: Diệp gia
**Loại hình**: Thế gia tu tiên (Thế lực tầng trung)
**Tài nguyên cốt lõi**:
  - Huyết mạch tổ truyền (thiên phú hệ Hỏa)
  - Tiền thuế của ba tòa thành trì
**Công pháp biểu trưng**: *Phần Thiên Quyết*
**Cấp bậc thế lực**: Cấp A (hào môn địa phương)
**Cấu trúc nội bộ**:
  - Đích hệ (thuần huyết) vs Bàng hệ (tạp huyết)
  - Cuộc đấu quyền lực giữa trưởng phòng, nhị phòng, tam phòng
**Chiến lược ngoại giao**:
  - Nương tựa dưới trướng Thiên Kiếm Tông
  - Liên kết các gia tộc khác đối đầu triều đình
**Định vị nhân vật chính**: Bị trục xuất khỏi gia tộc → vinh quy bái tổ tát mặt cả họ
```

### Mẫu 3: Tổ chức phản diện
```markdown
**Tên gọi**: Huyết Thần Giáo
**Loại hình**: Tà giáo ma đạo (Phản diện tầng đỉnh)
**Tài nguyên cốt lõi**:
  - Pháp môn huyết tế cấm kỵ
  - Kiểm soát một vùng tử linh chi địa
**Công pháp biểu trưng**: *Huyết Thần Kinh*
**Cấp bậc thế lực**: Cấp S (đứng đầu Tam Đại Thế Lực Ma Đạo)
**Cấu trúc nội bộ**:
  - Giáo chủ (trạng thái nửa điên loạn, thực lực khủng bố)
  - Tứ Đại Hộ Pháp (mỗi người một bụng toan tính riêng)
  - Vô số tín đồ cuồng tín
**Chiến lược ngoại giao**:
  - Không đội trời chung với thế lực chính đạo
  - Ngầm dựng lên các vương triều bù nhìn
**Định vị nhân vật chính**: Túc địch (kẻ sát hại cả nhà nhân vật chính)
```

---

## 4. Động cơ cốt truyện từ thế lực (Plot Drivers)

### Mâu thuẫn nội bộ (thúc đẩy nhân vật chính quật khởi)
1. **Đấu đá quyền lực**: Nhân vật chính bị cuốn vào tranh chấp phe phái, buộc phải chọn phe.
2. **Phân chia tài nguyên**: Cuộc tranh đoạt tài nguyên cốt lõi (linh mạch, truyền thừa).
3. **Kẻ phản bội / nội gián**: Trong nội bộ thế lực có kẻ cấu kết với ngoại địch.

### Xung đột bên ngoài (tạo ra nguy cơ)
1. **Nguy cơ diệt môn**: Thế lực thù địch bất ngờ tập kích, nhân vật chính buộc phải đánh trận sinh tử không đường lui.
2. **Tranh đoạt tài nguyên**: Bí cảnh mở ra, các đại thế lực lao vào hỗn chiến.
3. **Liên minh tan vỡ**: Đồng minh cũ trở mặt vì chia chác lợi ích không đều.

---

## 5. Tuyến truyện thế lực quật khởi (Rise to Power)

Nhân vật chính tự tay gây dựng thế lực từ con số không (rất hợp với truyện sảng).

### Giai đoạn 1: Khởi tạo sơ khai
- **Nguyên nhân**: Nhân vật chính bị thế lực cũ phản bội / đuổi đi, hoặc tình cờ phát hiện di tích tông môn bị bỏ hoang.
- **Thành viên ban đầu**: Đội hình nhỏ 3–5 người (bạn thân, ân nhân cứu mạng, kẻ yếu từng được cứu giúp).
- **Khoản vốn đầu tiên**: Chiếm giữ điểm tài nguyên cỡ nhỏ (mỏ khoáng mạch, vườn dược liệu).

### Giai đoạn 2: Bành trướng
- **Chiêu binh mãi mã**: Thu phục tán tu, thu nạp các gia tộc nhỏ.
- **Gây dựng thanh thế**: Đánh bại cường địch, cứu giúp kẻ yếu, công khai khiêu chiến thế lực cũ.
- **Chiếm đóng địa bàn**: Mở rộng từ một tòa thành ra cả một khu vực.

### Giai đoạn 3: Tranh bá
- **Xây dựng quy củ**: Lập kho công pháp, phòng luyện đan, Tàng Thư Các.
- **Thủ đoạn ngoại giao**: Kết minh với các thế lực tầng trung khác để cô lập kẻ thù.
- **Bồi dưỡng tâm phúc**: Đề bạt người thân tín, hình thành vòng lõi trung kiên.

### Giai đoạn 4: Bá chủ
- **Khiêu chiến tầng đỉnh**: Đánh bại hoặc thu phục một trong Lục Đại Thánh Địa cũ.
- **Đặt ra luật chơi mới**: Thay đổi cách thế giới vận hành (ví dụ: xóa bỏ chế độ nô lệ, công khai truyền thừa).

---

## 🛠️ Danh sách kiểm tra thiết kế

Ở giai đoạn `/webnovel-plan`, rà soát xem thiết kế thế lực đã đạt chuẩn chưa:
- [ ] **Phân tầng rõ ràng**: Giữa thế lực tầng đỉnh, tầng trung và tầng đáy có khoảng cách thực lực rõ rệt chưa?
- [ ] **Quan hệ đan xen phức tạp**: Đã có ít nhất 3 cặp quan hệ thù địch / đồng minh trở lên chưa?
- [ ] **Mâu thuẫn nội bộ**: Mỗi thế lực quan trọng có đấu đá phe phái bên trong không?
- [ ] **Đẩy tiến cốt truyện**: Xung đột giữa các thế lực có tự nhiên đẻ ra tuyến truyện mới không?
- [ ] **Định vị nhân vật chính**: Quan hệ của nhân vật chính với từng đại thế lực ở mỗi giai đoạn đã rõ ràng chưa?
