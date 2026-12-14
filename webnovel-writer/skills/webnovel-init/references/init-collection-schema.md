# Đối tượng thu thập khi khởi tạo (Mô hình dữ liệu nội bộ)

> Ở giai đoạn thu thập chuyên sâu (Deep), `/webnovel-init` lần lượt thu thập thông tin theo cấu trúc này; chỉ sau khi đủ trường và vượt qua "Cổng kiểm tra đủ điều kiện (充分性闸门)" mới chạy `webnovel.py init`. Tệp này là tài liệu tham khảo trường dữ liệu, không phải script thực thi.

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
    "structure": "单主角"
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
| `protagonist.*` | Step 3 | Khung nhân vật chính (tên / khát vọng sâu thẳm / khuyết điểm tính cách / hình mẫu / cấu trúc: `单主角` [đơn nhân vật chính], `双主角` [song nhân vật chính], `多主角` [đa nhân vật chính], `群像主角` [quần tượng]) |
| `relationship.*` | Step 3 | Tuyến tình cảm (ví dụ `无女主` nếu không có nữ chính) & phân tầng phản diện (`小反派`/`中反派`/`大反派`), đối xứng phản chiếu |
| `golden_finger.*` | Step 4 | Loại bàn tay vàng (có thể ghi `无金手指` nếu không có), phong cách, độ lộ diện, cái giá bất khả nghịch, nhịp tăng trưởng |
| `world.*` | Step 5 | Quy mô thế giới, hệ thống sức mạnh, thế lực, giai tầng xã hội, tiền tệ, chuỗi cảnh giới |
| `constraints.*` | Step 6 | Phá sáo lộ, ràng buộc cứng, điểm bán cốt lõi, móc câu mở màn |

## Lưu ý bắt buộc cho `project.genre` (`webnovel.py init --genre`)

- `init_project.py` và `story_system_engine.py` **cấm mọi ký tự Latinh (`[A-Za-z]`)** trong giá trị `--genre`. Khi gọi `webnovel.py init --genre`, bắt buộc phải truyền **mã thể loại Hán chuẩn** (hoặc alias Hán tự hợp lệ trong `genre-index.csv`, có thể ghép kiểu `A+B`), tuyệt đối không truyền chuỗi tiếng Việt hay tiếng Anh.
- Bảng đối chiếu 15 mã thể loại Hán chuẩn:
  - `都市` (Đô thị) · `玄幻` (Huyền huyễn) · `仙侠` (Tiên hiệp) · `奇幻` (Kỳ huyễn) · `科幻` (Khoa huyễn) · `历史` (Lịch sử) · `悬疑` (Huyền nghi) · `游戏` (Trò chơi)
  - `古言` (Ngôn tình cổ đại) · `现言` (Ngôn tình hiện đại) · `幻言` (Huyễn ngôn) · `年代` (Niên đại) · `种田` (Điền văn) · `快穿` (Xuyên nhanh) · `衍生` (Đồng nhân)
- Một số nhãn thể loại phụ Hán tự thường dùng cũng được nhận diện tự động: `修仙` (tu tiên), `系统流` (dòng hệ thống), `规则怪谈` (quy tắc quái đàm), `高武` (cao võ), `西幻` (tây huyễn), `克苏鲁` (Cthulhu), `末世` (mạt thế), `宫斗宅斗` (cung đấu trạch đấu), `青春甜宠` (ngọt sủng thanh xuân), `豪门总裁` (hào môn tổng tài), `狗血言情` (ngôn tình cẩu huyết), `替身文` (truyện thế thân), `都市异能` (đô thị dị năng), `都市日常` (đô thị đời thường), `直播文` (truyện livestream), `电竞` (eSports), `知乎短篇` (truyện ngắn kiểu Zhihu).

Các mục bắt buộc lấy "Cổng kiểm tra đủ điều kiện (充分性闸门)" trong `SKILL.md` làm chuẩn; các trường tùy chọn được phép để trống hoặc điền `无` (không có).
