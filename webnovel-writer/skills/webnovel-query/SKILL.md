---
name: webnovel-query
description: Tra cứu thông tin dự án như bộ thiết lập, nhân vật, hệ thống sức mạnh, thế lực, phục bút. Hỗ trợ phân tích mức độ khẩn cấp và kiểm tra trạng thái bàn tay vàng.
allowed-tools: Read Grep Bash
argument-hint: "[từ khóa tra cứu, ví dụ: tên nhân vật/phục bút/cảnh giới]"
---

# Skill tra cứu thông tin (Information Query)

## Khi nào kích hoạt

Kích hoạt khi bạn hỏi thông tin nội bộ của dự án như thiết lập truyện, nhân vật, hệ thống sức mạnh, thế lực, phục bút, bàn tay vàng hay nhịp truyện.

## Bảo vệ thư mục gốc dự án

```bash
export WORKSPACE_ROOT="${CLAUDE_PROJECT_DIR:-$PWD}"
export SCRIPTS_DIR="${CLAUDE_PLUGIN_ROOT}/scripts"
export SKILL_ROOT="${CLAUDE_PLUGIN_ROOT}/skills/webnovel-query"
export PROJECT_ROOT="$(python "${SCRIPTS_DIR}/webnovel.py" --project-root "${WORKSPACE_ROOT}" where)"
```

- `PROJECT_ROOT` bắt buộc phải có `.webnovel/state.json`
- **Cấm** đọc hoặc ghi tệp dự án bên dưới `${CLAUDE_PLUGIN_ROOT}/`

## Phân loại truy vấn → Công cụ hẹp nhất

Nhận diện loại truy vấn trước, rồi dùng công cụ hẹp nhất trong bảng dưới đây. Không mặc định nạp toàn bộ dữ liệu; chỉ dùng `memory-contract load-context` cho truy vấn tổng hợp / đa loại.

| Loại truy vấn | Từ khóa | Công cụ hẹp nhất |
|---|---|---|
| Trạng thái lịch sử nhân vật | Nhân vật X ở chương thứ N / trạng thái theo mốc thời gian / biến đổi cảnh giới | `knowledge query-entity-state` |
| Quan hệ thực thể | Quan hệ / thù bạn / sư đồ / phe phái trực thuộc | `knowledge query-relationships` |
| Quy tắc thế giới | Quy tắc sức mạnh / thiết luật thiết lập / ràng buộc hệ thống cảnh giới | `memory-contract query-rules` |
| Phục bút / open loop | Phục bút / phục bút khẩn cấp / huyền nghi chưa khép | `memory-contract get-open-loops` |
| Tổng hợp / phức tạp | Xuyên nhiều loại, cần kết hợp dòng thời gian + ký ức dài hạn | `memory-contract load-context` |
| Thiết lập tĩnh | Hồ sơ nhân vật / hệ thống sức mạnh / thế giới quan / thế lực / định dạng nhãn | `Grep` + `Read` `Thiết-lập/` (bộ thiết lập) |

## Chiến lược nạp tài liệu tham khảo

Nạp theo nhu cầu dựa trên loại truy vấn; nhận diện trước rồi mới nạp. Giải thích đường dẫn: `references/` là thư mục riêng của skill `skills/webnovel-query/references/`; `../../references/` là thư mục `references` dùng chung.

| Loại truy vấn | Tài liệu tham khảo | Đường dẫn thực tế |
|---|---|---|
| Luồng dữ liệu / độ ưu tiên | Quy chuẩn luồng dữ liệu | `${SKILL_ROOT}/references/system-data-flow.md` |
| Phân tích phục bút | Phân tích phục bút | `${SKILL_ROOT}/references/advanced/foreshadowing.md` |
| Phân tích nhịp truyện | Mô hình Strand | `${SKILL_ROOT}/../../references/shared/strand-weave-pattern.md` |
| Tra cứu định dạng | Quy chuẩn nhãn | `${SKILL_ROOT}/references/tag-specification.md` |

Không được nạp cùng lúc từ hai `reference` trở lên, trừ khi yêu cầu của bạn rõ ràng trải rộng qua nhiều loại.

## Quy trình tra cứu

1. **Nhận diện loại truy vấn**: đối chiếu từ khóa theo bảng "Phân loại truy vấn → Công cụ hẹp nhất".
2. **Định vị nguồn chuẩn trước khi viết theo thứ tự ưu tiên** (nguồn chuẩn trước khi viết → nguồn chuẩn sau khi viết → tầng chiếu):
   1. `.story-system/MASTER_SETTING.json` — thiết lập chủ đạo toàn truyện (thể loại, tông giọng, điều cấm cốt lõi)
   2. `.story-system/volumes/*.json` — hợp đồng cấp quyển (mục tiêu quyển này, chiến lược nhịp truyện)
   3. `.story-system/chapters/*.json` — hợp đồng cấp chương (trọng tâm chương này, ngữ cảnh động)
   4. `.story-system/commits/chapter_XXX.commit.json` được `accepted` gần nhất — dữ kiện sau khi viết (trạng thái định bản của chương đã xuất bản)
   5. Bộ lệnh truy vấn `memory-contract` — kết quả điều phối ký ức (ký ức dài hạn, phục bút, dòng thời gian)
   6. `.webnovel/state.json` / `index.db` — tầng chiếu (`projection`, chỉ làm `fallback` / `read-model`, tương tự mục "hồ sơ nhân vật" và "danh sách chương" ở hậu trường)

   **Giải thích thứ tự ưu tiên**:
   - Nguồn chuẩn trước khi viết (1–3): "dàn ý, thiết lập, vùng cấm" mà tác giả phải tuân thủ trước khi đặt bút viết
   - Nguồn chuẩn sau khi viết (4): "trạng thái định bản" của các chương đã xuất bản, không thể sửa đổi tùy tiện
   - Tầng chiếu (5–6): "góc nhìn tra cứu" được sinh tự động từ nguồn chuẩn sau khi viết để tìm kiếm nhanh

3. **Gọi công cụ hẹp nhất để truy xuất**: chỉ gọi lệnh cần thiết theo đúng loại, không mặc định chạy toàn lượng `load-context`.

```bash
# Trạng thái lịch sử nhân vật: trạng thái của một thực thể tại chương chỉ định
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" knowledge query-entity-state --entity "{entity_id}" --at-chapter {N}

# Quan hệ thực thể: toàn bộ quan hệ của một thực thể tại chương chỉ định
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" knowledge query-relationships --entity "{entity_id}" --at-chapter {N}

# Quy tắc thế giới
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" memory-contract query-rules --chapter {chapter_num}

# Phục bút / open loop
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" memory-contract get-open-loops

# Chỉ dùng cho truy vấn tổng hợp / phức tạp: khi cần kết hợp dòng thời gian + ký ức dài hạn
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" memory-contract load-context --chapter {chapter_num}
```

   Với thiết lập tĩnh (hồ sơ nhân vật / hệ thống sức mạnh / thế giới quan / định dạng nhãn), dùng thẳng `Grep` định vị số dòng rồi `Read` lấy đúng đoạn, không qua `memory-contract`.

4. **Định dạng đầu ra**: xuất theo mẫu dưới đây.

## Định dạng đầu ra

```markdown
# Kết quả tra cứu: {từ khóa}

## Tóm tắt
- **Loại khớp**: {type}
- **Nguồn dữ liệu**: {nguồn chuẩn / tầng chiếu thực tế khớp được}
- **Số mục khớp**: X mục

## Thông tin chi tiết
{dữ liệu có cấu trúc, kèm đường dẫn tệp và số dòng}

## Kiểm tra tính nhất quán dữ liệu
{khác biệt giữa state.json và các tệp tĩnh; bỏ qua mục này nếu không có chênh lệch}
```

## Ranh giới và khôi phục khi lỗi

- Thao tác chỉ đọc, không sửa bất kỳ tệp dự án nào
- Nếu thiếu nguồn dữ liệu, báo rõ cho bạn biết đang thiếu tệp nào
- Nếu tra cứu không có kết quả khớp, trả về kết quả rỗng và gợi ý kiểm tra lại phạm vi tìm kiếm
- Nếu hợp đồng `.story-system/` và `accepted commit` bị thiếu, bắt buộc phải nêu rõ truy vấn hiện tại đã hạ cấp xuống `legacy fallback`
