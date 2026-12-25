# Trình bày và trải nghiệm đọc (ưu tiên màn hình di động)

> **Mục đích**: Giúp độc giả lướt đọc mượt mà trên màn hình điện thoại, tránh tình trạng bỏ truyện vì lỗi ngắt đoạn, trình bày thoại hay dấu câu.

---

## 1. Quy tắc chia đoạn (quan trọng nhất)

- **Mỗi đoạn một hành động / một thông tin**: Mỗi đoạn chỉ gánh một chức năng (đẩy tiến / phô bày / cảm xúc / thông tin).
- **Đừng để đoạn quá dài**: Đoạn văn dài từ 5 dòng trở lên trên điện thoại hãy ưu tiên tách thành 2–3 đoạn (đặc biệt là đoạn giải thích thuyết minh).
- **Dùng "đoạn nhanh" cho cao trào**: Khi vào cao trào / chiến đấu / rượt đuổi, tăng cường câu ngắn + đoạn ngắn để đẩy tốc độ đọc và lực va đập.
- **Dùng "đoạn chậm" cho phần dọn đường**: Đoạn lót nền có thể dài hơn một chút, nhưng phải bảo đảm mỗi đoạn đều có thông tin mới, tuyệt đối không nhồi nhét tính từ suông.

---

## 2. Trình bày đối thoại (quy chuẩn mặc định)

- **Mỗi người một câu một dòng**: Đổi người nói là xuống dòng; không nhồi 3–4 lượt thoại của nhiều người vào chung một đoạn.
- **Thoại kẹp hành động**: Chèn thêm cử chỉ / biểu cảm / chi tiết môi trường để độc giả dễ nhận biết ai đang nói và kiểm soát nhịp điệu.
- **Tránh rối "ai đang nói"**: Trong cảnh đông người, cứ 2–3 câu thoại phải bồi lại một lần tên người nói hoặc điểm neo hành động rõ ràng.

**Ví dụ (khuyến nghị)**:
```markdown
"Anh chắc chắn muốn vào sao?" Lý Tuyết hạ thấp giọng.

Lâm Thiên nhìn về phía cửa động đang cuộn trào sương đen, yết hầu khẽ động: "Không vào, đáp án mãi mãi nằm ở bên ngoài."

"Vậy thì đừng chết." Cô nhét một miếng ngọc phù vào lòng bàn tay hắn.
```

---

## 3. Dấu câu và độ dễ đọc

- **Dùng đúng dấu câu tiếng Việt, hạn chế chuỗi dấu lửng/chấm than kéo dài**: Tránh các cụm kiểu `......`, `...!!!` hay dấu ngoặc kép/hai chấm toàn chiều rộng kiểu Trung lặp đi lặp lại trong một chương (chỉ dùng chuẩn `...` ba chấm và tối đa một dấu `!`).
- **Câu giải thích đừng mang giọng "luận văn"**: Tránh các cụm sáo rỗng kiểu "trước tiên / thứ hai / nói tóm lại / qua đó có thể thấy".
- **Thống nhất cách viết danh từ riêng**: Tên nhân vật / thế lực / cảnh giới / tên chiêu thức phải thống nhất một phiên bản duy nhất (ghi vào `Thiết-lập/` [bộ thiết lập], sau đó được `CHAPTER_COMMIT` đã `accepted` chiếu vào `index` / `state` / `memory`).

---

## 4. Chuyển cảnh và cấu trúc chương

- **Chuyển ống kính phải có khoảng thở**: Trước và sau khi chuyển cảnh đều để một dòng trống; khi cần thiết dùng `---` để ngăn cách.
- **Mật độ thông tin phải dễ thấy**: Thiết lập then chốt / manh mối then chốt / bước ngoặt then chốt nên đặt ở đầu đoạn hoặc cuối đoạn, tránh bắt độc giả cuộn nửa màn hình mới thấy trọng tâm.
- **Nửa sau nên có neo kỳ vọng**: Chỉ cần một trong các dạng nghi vấn / đe dọa / hứa hẹn / đảo chiều (tránh lối kết thúc máy móc kiểu "về nhà đi ngủ").

---

## 5. Kiểm tra nhanh 10 mục trước khi đăng chương

1. Đối thoại đã "đổi người là xuống dòng" chưa?
2. Có đoạn dài trên 5 dòng mà tách ra được không?
3. Có đoạn nào bị trộn thoại của nhiều nhân vật vào chung không?
4. Có xuất hiện nhiều đoạn giải thích mang giọng "tổng kết / liệt kê" không?
5. Danh từ riêng có khớp nhất quán với `Thiết-lập/` (bộ thiết lập) không?
6. Có để lọt "??? / chữ giữ chỗ (placeholder)" ra cho độc giả thấy không?
7. Chuyển cảnh đã rõ ràng chưa (dòng trống / đường ngăn cách / câu chuyển tiếp)?
8. Trong chương có tối thiểu 1 nút thúc đẩy rõ rệt (thông tin / hành động / bước ngoặt) chưa?
9. Cuối chương đã có móc câu (hook) chưa?
10. Thực thể mới xuất hiện lần đầu đã viết rõ ràng (tên gọi / thân phận / điểm dễ nhớ) chưa; nếu cần gắn nhãn thủ công (tùy chọn): dùng XML tag ẩn (xem `${CLAUDE_PLUGIN_ROOT}/skills/webnovel-query/references/tag-specification.md`).
