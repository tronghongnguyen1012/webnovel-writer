# Genre Taxonomy Convergence Plan

Ngày: 2026-06-04
Trạng thái: bản sửa lần hai

## Mục tiêu

Hội tụ hệ thống thể loại về 15 `canonical_genre` mà CSV đã dùng, đồng thời giữ 37 mẫu thể loại làm preset cộng dồn được ở giai đoạn khởi tạo.

Nguyên tắc trong một câu:

> CSV canonical là thân chính của việc tìm kiếm; taxonomy index là nguồn sự thật của tầng đầu vào người dùng; tệp mẫu là preset; phân nhánh nền tảng, môtíp, hình thức đều chuyển thành nhãn.

## Dữ kiện đã xác minh

- Số lượng thật hiện tại của `webnovel-writer/templates/genres/*.md` là 37.
- 37 mẫu chỉ được đọc trực tiếp trong chuỗi khởi tạo:
  - `skills/webnovel-init/SKILL.md` gợi ý đọc `templates/genres/` theo thể loại của người dùng.
  - `scripts/init_project.py` qua `_normalize_genre_key()` rồi ghép `templates/genres/{key}.md`.
- Hiện có ít nhất ba chỗ chuẩn hóa đầu vào thể loại, và namespace đầu ra khác nhau:
  - `scripts/init_project.py::_normalize_genre_key()`: đầu vào người dùng -> tên tệp mẫu.
  - `scripts/reference_search.py::resolve_genre()`: đầu vào người dùng/nhãn nền tảng/legacy -> 15 canonical.
  - `scripts/data_modules/genre_aliases.py::GENRE_INPUT_ALIASES`: đầu vào người dùng -> nhãn tiền đề của key hồ sơ cũ trong mẫu/profile.
- Quy mô ánh xạ hiện có không thể ước lượng thô là vài chục mục nữa:
  - `PLATFORM_TO_CANONICAL` 34 keys。
  - `_LEGACY_GENRE_MAP` 27 keys。
  - Hai bên sau khi bỏ trùng còn 54 keys, trùng nhau 7 keys.
  - Cộng 15 canonical và `Tất cả`, `resolve_genre()` hiện xử lý được 67 đầu vào distinct.
  - Gộp thêm 15 alias đầu vào của `_normalize_genre_key()` / `GENRE_INPUT_ALIASES`, tập bao phủ đầu vào taxonomy là 78 distinct labels.
  - Gộp thêm 37 stem của tệp mẫu, tập bao phủ đầy đủ hiện là 92 distinct labels/stems.
- 15 mục hiện tại của `_normalize_genre_key()` và `GENRE_INPUT_ALIASES` giống hệt nhau, là nguồn sự thật bị trùng.
- schema hiện tại của `state.json` là `project_info.genre`, không phải `project.genre` ở tầng trên cùng.
- Bên tiêu dùng legacy `project.genre` không chỉ có plan/write:
  - `skills/webnovel-init/SKILL.md`
  - `skills/webnovel-plan/SKILL.md`
  - `skills/webnovel-write/SKILL.md`
  - `skills/webnovel-review/SKILL.md`
  - `scripts/data_modules/context_manager.py`
  - `scripts/data_modules/memory_contract_adapter.py`
- `context_manager.py` hiện ưu tiên `project.genre`, `project_info.genre` làm dự phòng; trạng thái mục tiêu phải đảo lại thành ưu tiên `project_info`.
- Chuỗi fallback hiện tại của `memory_contract_adapter.py` là Story Contracts route -> protagonist genre -> legacy `state.project.genre`, không đọc `project_info.genre`; trạng thái mục tiêu phải thêm `project_info` và đưa legacy `project.genre` xuống cuối.
- `story_system_engine.py::_route()` gồm keyword/alias match, explicit genre fallback, inferred genre fallback; không trúng gì thì ném `StorySystemRoutingError`, không phải fallback im lặng.
- `references/csv/Suy-luận-thể-loại-và-tông-truyện.csv` hiện có 26 route rows thật; test phải bao phủ toàn bộ rows của CSV thật, không viết cứng 26 hay 27.
- `references/genre-profiles.md` đã được định vị là fallback, mạch chính của thể loại tần suất cao đã chuyển vào Story Contracts.

## Ranh giới thiết kế cốt lõi

### 1. Không được lẫn lộn hai namespace

resolver thống nhất không có nghĩa là chỉ có một giá trị đầu ra. Phải phân biệt tường minh:

- `canonical_genre`: dùng cho tìm kiếm CSV, Story System, quy tắc phán quyết, `project_info.genre` của dự án mới.
- `template_files`: dùng khi init nạp `templates/genres/*.md`.

Xung đột điển hình:

- Hành vi init cũ: `Huyền huyễn -> Tu-tiên.md`.
- Hành vi reference cũ: `resolve_genre("Huyền huyễn") -> Huyền huyễn`.

resolver mới phải diễn đạt được cả hai việc cùng lúc:

```python
GenreResolution(
    raw_label="Huyền huyễn",
    canonical_genre="Huyền huyễn",
    template_files=["Tu-tiên.md"],
    matched_labels=["Huyền huyễn"],
    route_tags=[],
    trope_tags=[],
    format_tags=[],
    unresolved=[],
    warnings=[]
)
```

### 2. Bảng liệt kê cứng của thể loại

Bảng liệt kê cứng duy nhất tiếp tục dùng 15 canonical:

```text
Đô thị, Huyền huyễn, Tiên hiệp, Kỳ huyễn, Khoa huyễn
Lịch sử, Huyền nghi, Trò chơi, Ngôn tình cổ đại, Ngôn tình hiện đại
Ngôn tình kỳ ảo, Niên đại, Điền văn, Xuyên nhanh, Đồng nhân
```

Các giá trị này dùng cho:

- Cột `Thể loại áp dụng` của CSV
- Cột `Thể loại` của `Quy-tắc-phán-quyết.csv`
- `canonical_genre` của Story System
- `reference_search.py --genre`
- `state.json.project_info.genre` của dự án mới

### 3. Taxonomy Index

Thêm `webnovel-writer/references/taxonomy/genre-index.csv`. Nó không chỉ là danh sách mẫu, mà là nguồn dữ liệu taxonomy duy nhất của tầng đầu vào người dùng.

Các trường đề nghị:

```csv
label,canonical_genre,label_type,template_file,route_tags,trope_tags,format_tags,aliases,notes
Tu tiên,Huyền huyễn,preset,Tu-tiên.md,,,,"Huyền huyễn;Huyền huyễn tu tiên;Tu tiên/Huyền huyễn;Tu chân","preserve old init: Huyền huyễn loads Tu-tiên.md"
Đô thị não động,Đô thị,platform,Đô-thị-não-động.md,Đô thị não động,,,"Kỳ văn đô thị",
Cao võ,Đô thị,platform,Cao-võ.md,Cao võ,,,"Đô thị cao võ",
eSports,Trò chơi,platform,eSports.md,Game eSports,,,"Truyện eSports;Game eSports",
Truyện livestream,Ngôn tình hiện đại,format,Truyện-livestream.md,,,Truyện livestream,"Livestream;Bán hàng livestream;Streamer",
Cthulhu,Huyền nghi,preset,Cthulhu.md,Cthulhu,,,"Dòng Cthulhu;Huyền nghi Cthulhu",
Quy tắc quái đàm,Huyền nghi,route,Quy-tắc-quái-đàm.md,Quy tắc quái đàm,,,"Vườn thú quy tắc;Dòng quy tắc",
Truyện ngắn kiểu Zhihu,Ngôn tình hiện đại,format,Truyện-ngắn-kiểu-Zhihu.md,,,Truyện ngắn kiểu Zhihu,"Văn phong Zhihu;Zhihu Diêm Tuyển;Đoản thiên tiểu chương trình",
Lịch sử cổ đại,Lịch sử,platform,Lịch-sử-cổ-đại.md,Lịch sử cổ đại,,,"",
Ngọt sủng thanh xuân,Ngôn tình hiện đại,platform,Ngọt-sủng-thanh-xuân.md,Ngọt sủng thanh xuân,,,"Thanh xuân",
Game thể thao,Trò chơi,platform,Game-thể-thao.md,Game thể thao,,,"Võng du;Thi đấu đối kháng;Thể thao",
Ngôn tình dân quốc,Niên đại,platform,Ngôn-tình-dân-quốc.md,Ngôn tình dân quốc,,,"",
Võ hiệp,Lịch sử,legacy,,,,,,legacy without template
```

Quy tắc:

- Mỗi `templates/genres/*.md` phải có đúng một dòng `template_file` trong index trỏ tới nó.
- `label` và `aliases` dùng chung một không gian tra cứu, phải duy nhất, không được ánh xạ tới nhiều canonical.
- `aliases` ngăn bằng `;`; nếu trường có dấu phẩy thì phải bọc bằng dấu nháy của CSV.
- Alias platform/legacy không có tệp mẫu cũng phải vào index, không được để lại trong từ điển viết cứng của Python.
- `canonical_genre` phải thuộc 15 canonical hoặc `Tất cả`.
- Giá trị `label_type` đề nghị: `canonical`, `platform`, `route`, `trope`, `format`, `preset`, `legacy`.
- Không đặt riêng `template_type` nữa, tránh trùng với `label_type`; công dụng của mẫu do `label_type` cùng các cột tag diễn đạt.
- `GENRE_PROFILE_KEY_ALIASES` tạm chưa chuyển vào index. Nó xuất key section của profile bằng tiếng Anh, khác namespace với canonical/template; Phase 1-5 chỉ chuyển alias đầu vào, giữ ánh xạ profile key và đổi tên/chú thích cho rõ.

### 4. Resolver Contract

Thêm loader/resolver dùng chung, ví dụ `scripts/genre_taxonomy.py`:

```python
GenreResolution(
    raw_label="Quy tắc quái đàm theo phong Truyện ngắn kiểu Zhihu",
    canonical_genre="Huyền nghi",
    matched_labels=["Quy tắc quái đàm", "Truyện ngắn kiểu Zhihu"],
    template_files=["Quy-tắc-quái-đàm.md", "Truyện-ngắn-kiểu-Zhihu.md"],
    route_tags=["Quy tắc quái đàm"],
    trope_tags=[],
    format_tags=["Truyện ngắn kiểu Zhihu"],
    unresolved=[],
    warnings=[]
)
```

Nguyên tắc tương thích:

- `reference_search.resolve_genre()` giữ làm wrapper, chỉ trả về canonical hoặc giá trị gốc, dùng cho các điểm gọi hiện có.
- `_normalize_genre_key()` không còn giữ từ điển alias; nếu tạm giữ thì chỉ được ủy thác taxonomy resolver trả về stem của `template_file` đầu tiên.
- `data_modules/genre_aliases.py` không còn duy trì `GENRE_INPUT_ALIASES`; chỉ giữ ánh xạ profile key, hoặc lấy lookup label của template/profile qua taxonomy trước.
- Story System không đổi ngữ nghĩa khớp route table của `_route()`, chỉ nối năng lực canonical hóa đầu vào vào cùng wrapper.
- loader dùng bộ đệm, ví dụ `functools.lru_cache`, tránh đọc CSV lặp lại ở đường tần suất cao.

### 5. Thuật toán khớp của resolver

Phase 1.5 phải định nghĩa và kiểm thử thuật toán trước, không dựa vào hành vi ngầm:

1. Chuẩn hóa đầu vào: trim, thống nhất ký hiệu toàn khổ/nửa khổ, không phân biệt hoa thường, bỏ khoảng trắng thừa.
2. Tách token theo dấu ngăn: hỗ trợ `+`, `/`, `,`, `|`, `và`.
3. Ưu tiên exact match: token trúng `label` hoặc bất kỳ alias nào thì thêm thẳng vào kết quả khớp.
4. longest substring match làm dự phòng: quét toàn bộ đầu vào gốc theo độ dài label/alias giảm dần, hỗ trợ đầu vào ngôn ngữ tự nhiên kết hợp như `Quy tắc quái đàm theo phong Truyện ngắn kiểu Zhihu`.
5. Bỏ trùng và xử lý xung đột:
   - Cùng một `template_file` chỉ giữ một lần.
   - `route/platform/canonical/preset` được ưu tiên quyết định `canonical_genre`.
   - `format/trope` được thêm tags và mẫu, nhưng không được lấn át canonical của route/platform.
   - Khi nhiều nhãn ưu tiên cao trỏ tới các canonical khác nhau, trả về `warnings=["ambiguous_canonical"]`; tầng tương tác init phải hiện kết quả suy luận và cho người dùng xác nhận.
6. Mảnh không khớp đưa vào `unresolved`, wrapper giữ hành vi cũ: `resolve_genre()` trả về giá trị gốc chứ không báo lỗi thẳng.

## State Schema

Dự án init mới ghi:

```json
{
  "project_info": {
    "genre": "Huyền nghi",
    "genre_label": "Quy tắc quái đàm theo phong Truyện ngắn kiểu Zhihu",
    "genre_tags": {
      "route": ["Quy tắc quái đàm"],
      "trope": [],
      "format": ["Truyện ngắn kiểu Zhihu"],
      "templates": ["Quy-tắc-quái-đàm", "Truyện-ngắn-kiểu-Zhihu"]
    }
  }
}
```

Thứ tự đọc tương thích:

1. `project_info.genre`
2. `project_info.genre_label`
3. legacy `project.genre`
4. fallback của cấu hình

Khi ghi dự án mới, không thêm `project.genre` ở tầng trên cùng nữa.

## Phạm vi thay đổi

### Bắt buộc sửa

- `templates/genres/*.md`
  - Tiêu đề H1 dùng ngôn ngữ của tác giả.
  - Không di chuyển tệp.
- `references/taxonomy/genre-index.csv`
  - Bao phủ 37 mẫu.
  - Bao phủ tập label/alias của `PLATFORM_TO_CANONICAL`, `_LEGACY_GENRE_MAP`, `_normalize_genre_key()`, `GENRE_INPUT_ALIASES`.
- `scripts/genre_taxonomy.py`
  - Thêm CSV loader/resolver dùng chung.
- `scripts/reference_search.py`
  - Xóa `PLATFORM_TO_CANONICAL` và `_LEGACY_GENRE_MAP` viết cứng.
  - `resolve_genre()` đổi sang gọi taxonomy wrapper.
- `scripts/init_project.py`
  - Khi init, dùng taxonomy phân giải thể loại gốc của người dùng.
  - `project_info.genre` ghi canonical.
  - Khi đọc mẫu, nạp preset theo `template_file`, không ghép đường dẫn chính xác theo đầu vào gốc nữa.
- `scripts/data_modules/genre_aliases.py`
  - Gỡ `GENRE_INPUT_ALIASES`.
  - Giữ và chú thích `GENRE_PROFILE_KEY_ALIASES`, nêu rõ nó thuộc namespace profile key của fallback.
- `scripts/data_modules/context_manager.py`
  - Hiện ưu tiên `project.genre`; đổi thành ưu tiên `project_info.genre` / `genre_label`, legacy `project.genre` làm dự phòng.
- `scripts/data_modules/memory_contract_adapter.py`
  - Hiện không đọc `project_info`; thêm `project_info.genre` / `genre_label` vào chuỗi fallback, và đưa legacy `project.genre` xuống cuối.
- `skills/webnovel-init/SKILL.md`
  - Phần thể loại chính chỉ hiện 15 canonical.
  - Sửa shell snippet legacy `project.genre`.
  - Giải thích rằng có thể nhập preset/môtíp/hình thức, nhưng lúc chạy sẽ ánh xạ về canonical.
- `skills/webnovel-plan/SKILL.md`
  - Sửa mọi shell snippet legacy `project.genre`.
- `skills/webnovel-write/SKILL.md`
  - Sửa shell snippet legacy `project.genre`.
- `skills/webnovel-review/SKILL.md`
  - Sửa shell snippet legacy `project.genre`.
- `templates/output/state-schema.md`
  - Thêm ví dụ `project_info.genre_label` và `project_info.genre_tags`.
- `scripts/validate_csv.py`
  - Thêm kiểm tra hai chiều cho taxonomy index.
  - Thêm kiểm tra symmetric diff từ ba từ điển cũ sang index.
- Các test liên quan
  - Test tương thích resolver của `reference_search`.
  - Test nạp state/schema/template của `init_project`.
  - Test đầu cuối route CSV thật của Story System.
  - Kiểm tra grep/fixture việc đọc `genre` trong mọi SKILL.md.

### Nên sửa

- `references/csv/genre-canonical.md`
  - Nêu rõ cột `Thể loại/Dòng truyện` của `Suy-luận-thể-loại-và-tông-truyện.csv` là route tag, không phải canonical enum.
- `references/csv/README.md`
  - Bổ sung quan hệ giữa taxonomy index, template preset, canonical.
- `references/index/reference-loading-map.md`
  - Cập nhật quy tắc nạp mẫu thể loại ở giai đoạn init.
- `references/genre-profiles.md`
  - Sửa cách nói `project.genre` trong tài liệu thành `project_info.genre`, và ghi rõ định vị fallback.

### Tạm chưa sửa

- Không viết lại quy mô lớn nội dung 9 bảng CSV cốt lõi.
- Không xóa 37 mẫu.
- Không tách ngay `templates/genres/` thành thư mục con `canonical/` và `presets/`.
- Không chuyển hàng loạt `state.json` của dự án người dùng đã có, chỉ cung cấp cách đọc tương thích.
- Không nâng `genre-profiles.md` trở lại làm nguồn sự thật chính.
- Trong Phase 1-5 không chuyển `GENRE_PROFILE_KEY_ALIASES` vào index; nó thuộc namespace profile fallback, đánh giá riêng về sau.

## Kế hoạch theo giai đoạn

### Phase 1: Taxonomy Index và kiểm tra mẫu

Phạm vi:

- Thêm `references/taxonomy/genre-index.csv`.
- Bao phủ 37 tệp mẫu hiện có.
- Đưa toàn bộ các tập sau vào `label` hoặc `aliases` của index:
  - 15 mục `GENRE_CANONICAL` và `Tất cả`.
  - `PLATFORM_TO_CANONICAL` 34 keys。
  - `_LEGACY_GENRE_MAP` 27 keys。
  - `_normalize_genre_key()` 15 keys。
  - `GENRE_INPUT_ALIASES` 15 keys。
  - stem của 37 tệp mẫu.
- index có thể dùng một dòng chở nhiều alias, nên không đòi 92 dòng, nhưng đòi tập coverage không sót.
- H1 của mọi mẫu dùng ngôn ngữ của tác giả, bỏ phần ngoặc tiếng Anh.
- Thêm kiểm tra:
  - Số lượng thật của `templates/genres/*.md` khớp hai chiều với `template_file` của index.
  - Mỗi `template_file` tồn tại và duy nhất.
  - Mỗi `canonical_genre` thuộc 15 canonical hoặc `Tất cả`.
  - Mỗi `label`/`alias` là duy nhất, không ánh xạ tới nhiều canonical.
  - keys của từ điển cũ làm symmetric diff với label/alias của index, diff phải rỗng hoặc được liệt kê rõ trong allowlist.

Không đổi logic chạy.

Kiểm chứng:

```powershell
(Get-ChildItem -Path webnovel-writer\templates\genres -Filter *.md | Measure-Object).Count
python -X utf8 webnovel-writer\scripts\validate_csv.py
```

### Phase 1.5: Đưa Resolver Contract vào trước

Phạm vi:

- Thêm taxonomy loader/resolver dùng chung.
- Định nghĩa `GenreResolution` có cấu trúc.
- Hiện thực và kiểm thử thuật toán khớp exact + longest substring ở mục 5.
- Viết rõ quan hệ ủy thác cho `reference_search.resolve_genre()`, phân giải mẫu của `init_project`, profile key lookup của `genre_aliases`.
- Nêu rõ `GENRE_PROFILE_KEY_ALIASES` giữ trong `genre_aliases.py`, nhưng nguồn alias đầu vào đổi sang taxonomy.
- Trong test, chứng minh trước rằng hành vi cũ không mất:
  - Các ca cũ của `PLATFORM_TO_CANONICAL` đều đạt qua index resolver.
  - Các ca cũ của `_LEGACY_GENRE_MAP` đều đạt qua index resolver.
  - Các ca alias cũ của `_normalize_genre_key()` đều phân giải tới cùng tệp mẫu.
  - Các ca alias cũ của `GENRE_INPUT_ALIASES` đều ra cùng profile lookup label.

Mục tiêu của giai đoạn này là gỡ rủi ro thiết kế "nhiều nguồn sự thật", rồi mới sang chuyển các điểm gọi.

### Phase 2: Chuyển các điểm gọi lúc chạy

Phạm vi:

- `reference_search.py` xóa ánh xạ viết cứng, đổi sang taxonomy.
- `init_project.py` xóa từ điển alias cục bộ, nạp mẫu theo `GenreResolution.template_files`.
- `story_system_engine.py` giữ thứ tự keyword/alias/fallback/exception của `_route()`, canonical resolve bên trong đổi sang cùng wrapper.
- `genre_aliases.py` chuyển alias đầu vào sang taxonomy, profile key chỉ xử lý tương thích profile section/key.
- Thêm lint/grep, cấm thêm các dict đầu vào viết cứng kiểu `PLATFORM_TO_CANONICAL`, `_LEGACY_GENRE_MAP`, `GENRE_INPUT_ALIASES`.

Kiểm chứng:

- `Đô thị đời thường -> Đô thị`
- `Cung đấu trạch đấu -> Ngôn tình cổ đại`
- `Ngôn tình huyền huyễn -> Ngôn tình kỳ ảo`
- `Quy tắc quái đàm -> Huyền nghi`
- `Võng du -> Trò chơi`
- `Huyền huyễn -> canonical Huyền huyễn, đồng thời mẫu init chọn Tu-tiên.md`
- `Dòng Cthulhu -> canonical Huyền nghi hoặc theo cấu hình index, đồng thời mẫu init chọn Cthulhu.md`
- `Quy tắc quái đàm theo phong Truyện ngắn kiểu Zhihu -> canonical Huyền nghi, đồng thời mẫu gồm Quy-tắc-quái-đàm.md và Truyện-ngắn-kiểu-Zhihu.md`

### Phase 3: Ghi khi init và sửa bên tiêu dùng schema

Phạm vi:

- `init_project.py` ghi `project_info.genre`, `project_info.genre_label`, `project_info.genre_tags`.
- Việc đọc genre của `skills/webnovel-init/SKILL.md`, `skills/webnovel-plan/SKILL.md`, `skills/webnovel-write/SKILL.md`, `skills/webnovel-review/SKILL.md` đổi thành:
  - Ưu tiên `project_info.genre`.
  - `project_info.genre_label` dùng để hiển thị/chẩn đoán.
  - legacy `project.genre` làm dự phòng.
- `memory_contract_adapter.py` và `context_manager.py` cũng đổi thành ưu tiên `project_info`.
- Cập nhật `templates/output/state-schema.md`.

Chiến lược tương thích:

- Dự án cũ chỉ có `project.genre` thì vẫn đọc được.
- Dự án mới không ghi `project.genre` nữa.
- Giá trị cũ không phải canonical thì tương thích qua taxonomy resolver, không sập thẳng.

Kiểm chứng:

- Test state schema của dự án init mới.
- Test logic đọc của shell snippet trong bốn SKILL.md hoặc kiểm tra bằng grep.
- Test fallback của memory/context.

### Phase 4: Kiểm chứng đầu cuối bằng CSV thật của Story System

Phạm vi:

- Thêm test bao phủ route của CSV thật, dùng `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`.
- Với mỗi route row:
  - Nếu `Từ khóa` / `Ý định và từ đồng nghĩa` / `Tên gọi khác` có giá trị, lấy alias dùng được đầu tiên làm query, khẳng định `_route()` không ném ngoại lệ, và thường là `keyword_or_alias_match`.
  - Nếu các trường alias rỗng thì dùng `Thể loại/Dòng truyện` hoặc `canonical_genre` làm đầu vào explicit genre fallback, khẳng định không ném ngoại lệ.
- Khẳng định:
  - Không ném `StorySystemRoutingError`.
  - `route.canonical_genre` thuộc 15 canonical.
  - `route.genre_filter == route.canonical_genre`, trừ khi canonical rỗng hoặc là `Tất cả`.
  - query lạ + genre lạ vẫn phải ném `StorySystemRoutingError`, giữ ngữ nghĩa thất bại hiện có.
- CSV thật hiện có 26 rows, nhưng test phải bao phủ động theo số dòng thật, không viết cứng 26 hay 27.

Kiểm chứng:

```powershell
$env:PYTHONUTF8='1'; python -m pytest webnovel-writer\scripts\data_modules\tests\test_story_system_engine.py -q --no-cov
$env:PYTHONUTF8='1'; python -m pytest webnovel-writer\scripts\data_modules\tests\test_story_system_cli.py -q --no-cov
```

### Phase 5: Chốt Skill và tài liệu

Phạm vi:

- `webnovel-init/SKILL.md`
  - Thể loại chính hiện 15 canonical.
  - preset/môtíp/hình thức giải thích bằng ví dụ, không trộn vào bảng liệt kê cứng.
- `webnovel-plan/SKILL.md`、`webnovel-write/SKILL.md`、`webnovel-review/SKILL.md`
  - Xác nhận genre snippet đều ưu tiên `project_info`.
- `references/csv/genre-canonical.md`
  - Nêu rõ ranh giới của canonical, route tag, trope tag, format tag.
- `references/csv/README.md`
  - Ghi rõ CSV chỉ nhận canonical, taxonomy index lo tầng đầu vào người dùng.
- `references/index/reference-loading-map.md`
  - Cập nhật quy tắc nạp mẫu.
- `references/genre-profiles.md`
  - Nêu rõ điều kiện kích hoạt fallback.

### Phase 6: Tái cấu trúc thư mục (tùy chọn)

Chỉ làm khi năm giai đoạn đầu đã ổn định.

Cấu trúc mục tiêu:

```text
templates/genres/
  index.csv
  canonical/
    Đô-thị.md
    Huyền-huyễn.md
  presets/
    Đô-thị-dị-năng.md
    Quy-tắc-quái-đàm.md
    Truyện-ngắn-kiểu-Zhihu.md
```

Bước này ảnh hưởng đường dẫn lớn, phải commit riêng.

## Quy tắc fallback của genre-profiles.md

`genre-profiles.md` chỉ dùng trong các tình huống sau:

1. Dự án cũ chưa có Story Contracts, không lấy được route/profile từ `.story-system`.
2. `story_contracts.master.route.primary_genre` rỗng, và fallback protagonist/state có genre.
3. Người dùng bật rõ ràng legacy profile fallback.

Thứ tự ưu tiên mục tiêu:

1. route/profile của Story Contracts.
2. Kết quả taxonomy resolve từ `project_info.genre_label` hoặc `project_info.genre`.
3. legacy `project.genre`。
4. fallback genre trong cấu hình.

`genre_profile_excerpt` chỉ được làm context bổ sung, không được ghi đè quyết định route của Story System contract.

## Đề nghị chia commit

1. `docs(genres): address taxonomy plan review`
2. `chore(genres): add taxonomy index and normalize headings`
3. `feat(genres): add taxonomy resolver`
4. `refactor(genres): migrate genre resolution call sites`
5. `feat(init): persist canonical genre and genre tags`
6. `docs(genres): update skill and csv taxonomy guidance`
7. Tùy chọn: `refactor(genres): split canonical and preset templates`

## Rủi ro và kiểm soát

- Rủi ro: CSV index lại trở thành thêm một nguồn sự thật.
  Kiểm soát: Phase 2 phải xóa ánh xạ đầu vào viết cứng trong Python, và thêm grep/lint chống tái phát.

- Rủi ro: lẫn lộn namespace mẫu với namespace canonical.
  Kiểm soát: `GenreResolution` trả về cả `canonical_genre` và `template_files`, điểm gọi chỉ lấy trường mình cần.

- Rủi ro: mất hành vi lịch sử kiểu `Huyền huyễn -> Tu-tiên.md`.
  Kiểm soát: mô hình hóa tường minh trong index, và thêm test hồi quy.

- Rủi ro: canonical mặc định của `Dòng hệ thống`, `Truyện ngắn kiểu Zhihu`, v.v. còn tranh cãi.
  Kiểm soát: ghi `label_type` trong index; tầng tương tác init hiện kết quả suy luận, người dùng không đồng ý thì chỉ định canonical tường minh.

- Rủi ro: thay đổi hành vi resolver làm hỏng Story System route.
  Kiểm soát: Phase 4 dùng toàn bộ route rows thật của `Suy-luận-thể-loại-và-tông-truyện.csv` để test đầu cuối, và giữ ngữ nghĩa ném lỗi khi đầu vào lạ.

- Rủi ro: sửa sót điểm đọc schema, tiếp tục đọc `project.genre`.
  Kiểm soát: Phase 3 thêm kiểm tra grep cho bốn SKILL.md, memory/context và test đọc tương thích.

- Rủi ro: `GENRE_PROFILE_KEY_ALIASES` bị bỏ rơi.
  Kiểm soát: Phase 1-5 nêu rõ là giữ nó, nhưng gỡ alias đầu vào; chú thích trong tệp ghi rõ nó chỉ phục vụ fallback profile key.

## Tiêu chuẩn hoàn thành

- Cả 37 mẫu đều có ánh xạ trong index, và index khớp hai chiều với tệp thật.
- index bao phủ tập label/alias của ánh xạ cũ và stem mẫu, symmetric diff rỗng hoặc chỉ có allowlist tường minh.
- Mọi tiêu đề mẫu thuần ngôn ngữ của tác giả.
- `PLATFORM_TO_CANONICAL`, `_LEGACY_GENRE_MAP`, `GENRE_INPUT_ALIASES` không còn tồn tại dưới dạng dict đầu vào viết cứng.
- `_normalize_genre_key()` không còn duy trì alias cục bộ.
- Nơi thuộc về của `GENRE_PROFILE_KEY_ALIASES` đã rõ, và không dùng lẫn với canonical/template resolver.
- `reference_search.py`, `init_project.py`, `genre_aliases.py` dùng chung một taxonomy resolver làm nguồn sự thật chuẩn hóa đầu vào.
- Dự án init mới ghi canonical vào `project_info.genre`, và lưu `genre_label` cùng `genre_tags`.
- `project.genre` của dự án cũ vẫn đọc tương thích được, nhưng không phải schema ghi mới.
- Việc đọc genre trong mọi SKILL.md đều ưu tiên `project_info.genre`.
- Test đầu cuối toàn bộ route CSV thật của Story System đạt, đầu vào lạ vẫn ném `StorySystemRoutingError`.
- `validate_csv.py`, prompt integrity và toàn bộ pytest đạt.
