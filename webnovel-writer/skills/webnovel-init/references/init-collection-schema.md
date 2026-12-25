# Đối tượng thu thập khi khởi tạo (Mô hình dữ liệu nội bộ)

> Ở giai đoạn thu thập chuyên sâu (Deep), `/webnovel-init` lần lượt thu thập thông tin theo cấu trúc này; chỉ sau khi đủ trường và vượt qua "Cổng kiểm tra đủ điều kiện" mới chạy `webnovel.py init`. Tệp này là tài liệu tham khảo trường dữ liệu, không phải script thực thi.

```json
{
  "project": {
    "title": "",
    "genre": "",
    "target_words": 0,
    "target_chapters": 0,
    "one_liner": "",
    "core_conflict": "",
    "target_reader": "",
    "platform": ""
  },
  "protagonist": {
    "name": "",
    "desire": "",
    "flaw": "",
    "archetype": "",
    "structure": "một nhân vật chính"
  },
  "relationship": {
    "heroine_config": "",
    "heroine_names": [],
    "heroine_role": "",
    "co_protagonists": [],
    "co_protagonist_roles": [],
    "antagonist_tiers": {},
    "antagonist_level": "",
    "antagonist_mirror": ""
  },
  "golden_finger": {
    "type": "",
    "name": "",
    "style": "",
    "visibility": "",
    "irreversible_cost": "",
    "growth_rhythm": ""
  },
  "world": {
    "scale": "",
    "factions": "",
    "power_system_type": "",
    "social_class": "",
    "resource_distribution": "",
    "currency_system": "",
    "currency_exchange": "",
    "sect_hierarchy": "",
    "cultivation_chain": "",
    "cultivation_subtiers": ""
  },
  "constraints": {
    "anti_trope": "",
    "hard_constraints": [],
    "core_selling_points": [],
    "opening_hook": ""
  }
}
```

## Đối chiếu nhóm trường với các bước thu thập

| Nhóm trường | Step tương ứng | Giải thích |
|---|---|---|
| `project.*` | Step 2 | Hạt nhân câu chuyện & định vị thị trường (tên truyện / thể loại / quy mô / tóm tắt một câu / xung đột cốt lõi / độc giả mục tiêu / nền tảng) |
| `protagonist.*` | Step 3 | Khung nhân vật chính (tên / khát vọng sâu thẳm / khuyết điểm tính cách / hình mẫu / cấu trúc: `một nhân vật chính`, `hai nhân vật chính`, `nhiều nhân vật chính`, `quần tượng nhân vật chính`) |
| `relationship.*` | Step 3 | Tuyến tình cảm (ví dụ `không nữ chính` nếu không có nữ chính) & phân tầng phản diện (`tiểu phản diện`/`trung phản diện`/`đại phản diện`), đối xứng phản chiếu |
| `golden_finger.*` | Step 4 | Loại bàn tay vàng (có thể ghi `không bàn tay vàng` nếu không có), phong cách, độ lộ diện, cái giá bất khả nghịch, nhịp tăng trưởng |
| `world.*` | Step 5 | Quy mô thế giới, hệ thống sức mạnh, thế lực, giai tầng xã hội, tiền tệ, chuỗi cảnh giới |
| `constraints.*` | Step 6 | Phá sáo lộ, ràng buộc cứng, điểm bán cốt lõi, móc câu mở màn |

## Lưu ý bắt buộc cho `project.genre` (`webnovel.py init --genre`)

- `init_project.py` và `story_system_engine.py` **cấm mọi ký tự Latinh (`[A-Za-z]`)** trong giá trị `--genre`. Khi gọi `webnovel.py init --genre`, bắt buộc phải truyền **mã thể loại Hán chuẩn** (hoặc alias Hán tự hợp lệ trong `genre-index.csv`, có thể ghép kiểu `A+B`), tuyệt đối không truyền chuỗi tiếng Việt hay tiếng Anh.
- Bảng đối chiếu 15 mã thể loại Hán chuẩn:
  - `Đô thị` · `Huyền huyễn` · `Tiên hiệp` · `Kỳ huyễn` · `Khoa huyễn` · `Lịch sử` · `Huyền nghi` · `Trò chơi`
  - `Ngôn tình cổ đại` · `Ngôn tình hiện đại` · `Ngôn tình kỳ ảo` · `Niên đại` · `Điền văn` · `Xuyên nhanh` · `Đồng nhân`
- Một số nhãn thể loại phụ thường dùng cũng được nhận diện tự động: `Tu tiên`, `Dòng hệ thống`, `Quy tắc quái đàm`, `Cao võ`, `Tây huyễn`, `Cthulhu`, `Mạt thế`, `Cung đấu trạch đấu`, `Ngọt sủng thanh xuân`, `Hào môn tổng tài`, `Ngôn tình cẩu huyết`, `Truyện thế thân`, `Đô thị dị năng`, `Đô thị đời thường`, `Truyện livestream`, `eSports`, `Truyện ngắn kiểu Zhihu`.

Các mục bắt buộc lấy "Cổng kiểm tra đủ điều kiện" trong `SKILL.md` làm chuẩn; các trường tùy chọn được phép để trống hoặc điền `không`.
