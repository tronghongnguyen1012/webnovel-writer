---
name: tag-specification
purpose: Tài liệu tham khảo định dạng XML tag
---

<context>
Tệp này dùng để tham khảo định dạng XML tag.

**Quy ước hiện tại**:
- Khi viết chương truyện **không còn bắt buộc** phải chèn XML tag
- Data Agent sẽ tự động trích xuất thực thể từ chính văn thuần túy rồi ghi vào `index.db`
- Tag chỉ dùng cho tình huống **gắn nhãn thủ công** (như đánh dấu rõ thực thể quan trọng hoặc bổ sung phần trích xuất bị sót)
- Nếu bạn chọn dùng tag, hãy tuân thủ quy chuẩn bên dưới
</context>

<instructions>

## Tổng quan các tag

| Tag | Công dụng | Thuộc tính bắt buộc |
|---|---|---|
| `<entity>` | Tạo mới / tự động cập nhật thực thể (`nhân vật` / `địa điểm` / `vật phẩm` / `thế lực` / `chiêu thức`) | `type`, `name` |
| `<entity-alias>` | Đăng ký biệt danh / danh hiệu cho thực thể | `id`/`ref`, `alias` |
| `<entity-update>` | Cập nhật thuộc tính thực thể (hỗ trợ `set`/`unset`/`add`/`remove`/`inc` + theo dõi lịch sử) | `id`/`ref`, `<set>`, v.v. |
| `<skill>` | Kỹ năng của bàn tay vàng | `name`, `level`, `desc`, `cooldown` |
| `<foreshadow>` | Cắm phục bút | `content`, `tier` |
| `<relationship>` | Quan hệ nhân vật | `char1`, `char2`, `type` |
| `<deviation>` | Đánh dấu sai lệch so với dàn ý | `reason` |

## Giải thích chi tiết thuộc tính

### `tier` (tầng phân cấp — giữ nguyên giá trị enum)
- **`cốt lõi`**: Ảnh hưởng trực tiếp đến tuyến chính, bắt buộc phải theo dõi
- **`tuyến phụ`**: Làm phong phú cốt truyện, nên theo dõi
- **`trang trí`**: Tăng tính chân thực, theo dõi tùy chọn

### `type` (loại thực thể — giữ nguyên giá trị enum)
`nhân vật` / `địa điểm` / `vật phẩm` / `thế lực` / `chiêu thức`

### `id` / `ref` (tham chiếu thực thể)
- **`id` (khuyến nghị)**: Mã định danh duy nhất ổn định (tiện cho việc cập nhật / thêm biệt danh về sau)
- **`ref`**: Tham chiếu bằng tên gọi hoặc biệt danh đã từng xuất hiện (tự động phân giải qua bảng `aliases` trong `index.db`)
- **`type` (tùy chọn)**: Dùng để khử nhập nhằng khi `ref` trùng tên (như trùng tên khác người); nếu vẫn mơ hồ thì bắt buộc đổi sang dùng `id`

### Thao tác con của `<entity-update>`
- **`set`**: `<set key="k" value="v" reason="tùy chọn"/>`
- **`unset`**: `<unset key="k" reason="tùy chọn"/>`
- **`add`**: `<add key="k" value="v" reason="tùy chọn"/>` (thêm vào mảng, tự động khử trùng)
- **`remove`**: `<remove key="k" value="v" reason="tùy chọn"/>` (xóa khỏi mảng)
- **`inc`**: `<inc key="k" delta="1" reason="tùy chọn"/>` (tăng giá trị số, mặc định +1)

**Danh sách trắng các trường tầng đỉnh** (có thể cập nhật trực tiếp tầng đỉnh thực thể thay vì nằm trong `current`): `tier`, `desc`, `canonical_name`, `importance`, `status`, `parent`

> **Khuyến nghị**: Với `<entity>`, rất nên bổ sung `desc` và `tier`, nếu không chất lượng truy xuất và kiểm tra nhất quán về sau sẽ giảm đi đáng kể.

## Quy tắc đặt vị trí

- **Khuyến nghị**: Gom chung xuống cuối chương (tiện quản lý)
- **Cho phép**: Đặt ở cuối đoạn văn nơi thực thể xuất hiện lần đầu
- **Yêu cầu**: Tag phải nằm trên một dòng riêng, không chèn lọt giữa câu chính văn

### Cách viết ẩn (khuyến nghị)

```markdown
Nội dung chính văn...

<!--
<entity type="nhân vật" id="luchen" name="Lục Thần" desc="Nhân vật chính, thức tỉnh năng lực thời không" tier="cốt lõi"/>
<entity-alias id="luchen" alias="Đội trưởng Lục" context="Sau khi gia nhập đội đặc nhiệm"/>
<entity-update id="luchen"><set key="realm" value="Cấp F - Giác Tỉnh Giả" reason="Hoàn thành thức tỉnh"/></entity-update>
<skill name="Quay Ngược Thời Gian" level="1" desc="Trở về 10 giây trước" cooldown="24 giờ"/>
<foreshadow content="Miếng ngọc bội của ông lão bí ẩn" tier="cốt lõi" target="50"/>
<relationship char1_id="luchen" char2_id="liwe" type="ally" intensity="60" desc="Hợp tác bước đầu"/>
-->
```

</instructions>

<examples>

<example>
<input>Đánh dấu nhân vật mới</input>
<output>
```xml
<entity type="nhân vật" id="luchen" name="Lục Thần" desc="Nhân vật chính, sinh viên đại học thức tỉnh năng lực thời không" tier="cốt lõi"/>
<entity type="nhân vật" id="liwe" name="Lý Vi" desc="Nữ chính, hoa khôi trường mang bối cảnh bí ẩn" tier="cốt lõi"/>
<entity type="nhân vật" name="Ông chủ quán cà phê" desc="Bề ngoài bình thường nhưng thực chất sâu không lường được" tier="trang trí"/>
```
</output>
</example>

<example>
<input>Đăng ký danh hiệu / biệt danh mới</input>
<output>
```xml
<entity-alias id="luchen" alias="Đội trưởng Lục" context="Sau khi gia nhập đội đặc nhiệm"/>
<entity-alias ref="Lục Thần" alias="Người Kế Thừa" context="Sau khi hệ thống xác nhận thân phận"/>
```
</output>
</example>

<example>
<input>Cập nhật thuộc tính thực thể (cảnh giới / vị trí / trạng thái / phe phái...)</input>
<output>
```xml
<entity-update id="luchen">
  <set key="realm" value="Cấp E - Khống Chế Giả" reason="Đột phá giữa cơn nguy cấp"/>
  <set key="location" value="Phòng thí nghiệm bỏ hoang phía tây thành"/>
</entity-update>
```
</output>
</example>

<example>
<input>Đánh dấu kỹ năng mới</input>
<output>
```xml
<skill name="Quay Ngược Thời Gian" level="1" desc="Trở về trạng thái 10 giây trước" cooldown="24 giờ"/>
<skill name="Neo Không Gian" level="2" desc="Đặt điểm neo dịch chuyển để tức thời quay lại" cooldown="1 giờ"/>
<skill name="Cảm Tri Thời Gian" level="1" desc="Kỹ năng bị động, đoán trước nguy hiểm trong 3 giây" cooldown="Không"/>
```
</output>
</example>

<example>
<input>Cắm phục bút</input>
<output>
```xml
<foreshadow content="Miếng ngọc bội ông lão bí ẩn để lại bắt đầu phát sáng" tier="cốt lõi" target="50" location="Phòng thí nghiệm bỏ hoang"/>
<foreshadow content="Hình xăm kỳ lạ trên cổ tay Lý Vi" tier="tuyến phụ" target="30" characters="Lý Vi,Lục Thần"/>
<foreshadow content="Ánh mắt đầy ẩn ý của ông chủ quán cà phê" tier="trang trí"/>
```
</output>
</example>

<example>
<input>Đánh dấu sai lệch dàn ý</input>
<output>
```xml
<deviation reason="Cảm hứng đột xuất, tăng thêm tương tác tình cảm giữa Lý Vi và Lục Thần để lót nền cho tuyến tình cảm về sau"/>
<deviation reason="Theo kế hoạch ban đầu chương này sẽ đột phá, nhưng nhịp độ hơi gấp nên lùi sang chương sau"/>
```
</output>
</example>

</examples>

<errors>
❌ `<entity type='nhân vật' .../>` → ✅ Dùng ngoặc kép chuẩn `type="nhân vật"`
❌ `<entity type="nhân vật" ...>` → ✅ Tự đóng thẻ `.../>` hoặc bổ sung thẻ đóng `</entity>`
❌ `<Entity type="nhân vật" .../>` → ✅ Tên tag viết thường `<entity`
❌ `[NEW_ENTITY: nhân vật, Lục Thần, ...]` → ✅ Dùng định dạng XML
❌ `<entity-update ref="xxx"></entity-update>` → ✅ Phải chứa tối thiểu một thẻ `<set key="..." value="..."/>`
</errors>
