# Spec hoàn thiện References

> Trạng thái tài liệu: `implemented` (2026-04-16)
> Phụ thuộc: `2026-04-09-skills-restructure-and-reference-gaps.md`, `2026-04-12-story-system-evolution-spec.md`, `2026-04-14-ui-ux-pro-max-skill-architecture-research.md`
> Đi kèm: `references/csv/genre-canonical.md` (bảng enum thể loại chuẩn)

## Bản ghi hoàn thành

- Phase 1 tầng cấu trúc đã xong: `CSV_CONFIG` đã bổ sung `prefix` / `required_cols` / `contract_inject`; `validate_csv.py`, `references/README.md`, loading-map, gap-register đã vào vị trí.
- Phase 2 tầng phán quyết đã xong: `Suy-luận-thể-loại-và-tông-truyện.csv` đã mở rộng lên 26 dòng, `Quy-tắc-phán-quyết.csv` lên 17 dòng, phủ 15 canonical genre.
- Trạng thái kiểm chứng: `validate_csv.py --format json` hiện xuất 0 errors / 0 warnings; các test liên quan reference/story-system đạt.
- Phase 3 nhập bù tầng tri thức không mở rộng tiếp trong spec này, các khoảng thiếu về sau đã đăng ký vào `references/index/reference-gap-register.md`.

## Mục tiêu

Đưa `webnovel-writer/references/` từ trạng thái "khung đã có nhưng tầng phán quyết cực mỏng, thiếu vòng kiểm tra khép kín" tới trạng thái "toàn chuỗi init → plan → write → review dựa vào được".

Spec này không làm việc nhập bù mục tri thức - khoảng thiếu mục xem [Phụ lục A](#phụ-lục-a-bảng-đăng-ký-khoảng-thiếu-mục-tri-thức). Spec này chỉ giải quyết bốn loại vấn đề: cấu trúc, cấu hình, kiểm tra, chỉ mục.

## Chẩn đoán hiện trạng

### Danh sách tài sản hiện tại

```
references/
├── csv/                         # 9 bảng CSV
│   ├── README.md                # tài liệu schema (cho người đọc)
│   ├── Quy-tắc-đặt-tên.csv                  (45 dòng) # NR- | base
│   ├── Cách-viết-cảnh.csv                   (52 dòng) # SP- | base
│   ├── Kỹ-thuật-viết.csv                    (64 dòng) # WT- | base
│   ├── Môtíp-tình-tiết.csv                  (62 dòng) # TR- | dynamic
│   ├── Nhân-vật-và-quan-hệ.csv              (58 dòng) # CH- | base
│   ├── Điểm-sảng-và-nhịp-truyện.csv         (60 dòng) # PA- | dynamic
│   ├── Bàn-tay-vàng-và-thiết-lập.csv        (59 dòng) # SY- | base
│   ├── Suy-luận-thể-loại-và-tông-truyện.csv  (8 dòng) # GR- | route    ← cực mỏng
│   └── Quy-tắc-phán-quyết.csv                (7 dòng) # RS- | reasoning ← cực mỏng
├── genre-profiles.md            # hồ sơ thể loại (đã gắn nhãn fallback only)
├── reading-power-taxonomy.md    # phân loại sức hút đọc tiếp
├── review-schema.md             # schema đầu ra thẩm định
├── index/
│   ├── reference-loading-map.md # ánh xạ skill→step→trigger→ref
│   └── reference-gap-register.md# đăng ký khoảng thiếu cơ sở
├── outlining/
│   └── plot-signal-vs-spoiler.md
├── review/
│   └── blocking-override-guidelines.md
└── shared/
    ├── core-constraints.md
    ├── cool-points-guide.md
    ├── naming-and-voice-gaps.md
    └── strand-weave-pattern.md
```

### Hạ tầng đi kèm đã có ở phía mã

| Thành phần | Vị trí | Trạng thái |
|------|------|------|
| Từ điển đăng ký `CSV_CONFIG` | `reference_search.py:89-154` | ✅ Đã có, per-table `search_cols`/`output_cols`/`poison_col`/`role` |
| Primitive tìm kiếm BM25 | `reference_search.py:160-244` | ✅ |
| `StorySystemEngine._route()` | `story_system_engine.py:115-159` | ✅ Tiêu dùng `Suy-luận-thể-loại-và-tông-truyện.csv` |
| `StorySystemEngine._collect_tables()` | `story_system_engine.py:161-185` | ✅ Truy vấn theo bảng do route gợi ý |
| `StorySystemEngine._apply_reasoning()` | `story_system_engine.py:278-338` | ✅ Tiêu dùng `Quy-tắc-phán-quyết.csv` |
| `RuntimeContractBuilder` | `runtime_contract_builder.py` | ✅ Đọc MASTER + plot → volume_brief + review_contract |
| `ContextManager` | `context_manager.py` | ✅ Đọc contracts + genre-profiles + state + summaries |

### Vấn đề cốt lõi

| # | Vấn đề | Phạm vi ảnh hưởng | Mức nghiêm trọng |
|---|------|---------|--------|
| P1 | **Quy-tắc-phán-quyết.csv chỉ có 7 dòng** (Kỳ huyễn phương Tây/Tiên hiệp phương Đông/Khoa huyễn mạt thế/Đô thị đời thường/Huyền nghi kinh dị/Lịch sử võ hiệp/Huyền huyễn). Rất nhiều dòng con không có quy tắc phán quyết, `_apply_reasoning()` thoái hóa thành xếp không ưu tiên | Toàn chuỗi write | Cao |
| P2 | **Suy-luận-thể-loại-và-tông-truyện.csv chỉ có 8 dòng** (dòng từ hôn/quy tắc quái đàm/nén rồi nổ/dòng ở rể/dòng hệ thống/dòng vô hạn/dòng trọng sinh/dòng cung đấu). Thể loại chưa phủ đi `default_seed_fallback`, định tuyến thoái hóa | Toàn chuỗi init → write | Cao |
| P3 | **Không có script kiểm tra**. Tính duy nhất của mã số, nhất quán tiền tố, cột bắt buộc, quy chuẩn dấu ngăn cách, tiêu đề cột khớp README - đều dựa vào tự giác của người | Chất lượng dữ liệu | Trung bình |
| P4 | **CSV_CONFIG và README.md có rủi ro trôi dạt hai nguồn**. Schema định nghĩa trong README và `CSV_CONFIG` trong mã không có kiểm tra tự động bảo đảm khớp | Chi phí bảo trì | Trung bình |
| P5 | **`reference-loading-map.md` lệch với hiện thực skill thật**. Một số skill đã thêm/sửa điều kiện kích hoạt reference, map chưa đồng bộ | Khả năng thẩm tra | Thấp |
| P6 | **Thư mục `references/` thiếu README cấp cao nhất**. Người đọc mới không hiểu nhanh được ranh giới csv vs md vs index vs shared | Dễ đọc | Thấp |
| P7 | **CSV_CONFIG thiếu trường `contract_inject`**. Quy tắc phán quyết có cột `Tầng chèn contract`, nhưng CSV_CONFIG không khai báo quan hệ ánh xạ này, điểm chèn nằm rải trong mã engine | Khả năng thẩm tra | Thấp |

---

## Phân tích tiêu dùng Reference trên toàn chuỗi

### Giai đoạn init

```
Người dùng nhập thể loại/điểm bán
  → Read genre-tropes.md, genre-profiles.md
  → Read worldbuilding/*.md (faction, world-rules, power-systems, character-design)
  → Read creativity/*.md (constraints, selling-points, combination, inspiration)
  → CSV: Quy-tắc-đặt-tên (--skill init --query "{object} {genre}")
  → story-system CLI (--persist, MASTER_SETTING only)
      → StorySystemEngine._route()    tiêu dùng Suy-luận-thể-loại-và-tông-truyện.csv
      → StorySystemEngine._collect()  tiêu dùng các bảng base/dynamic được gợi ý
      → StorySystemEngine._reason()   tiêu dùng Quy-tắc-phán-quyết.csv
  → Đầu ra: .story-system/MASTER_SETTING.json + anti_patterns.json
```

**Nhu cầu của init với references**:
- Định tuyến thể loại bắt buộc phải trúng - thể loại/dòng truyện/nhãn người dùng đưa lúc init là điểm khởi đầu của cả hệ thống
- Nếu `Suy-luận-thể-loại-và-tông-truyện.csv` không có dòng khớp, `core_tone`, `pacing_strategy`, danh sách bảng gợi ý của MASTER_SETTING đều rỗng hoặc thoái hóa
- Nếu `Quy-tắc-phán-quyết.csv` không có dòng khớp, anti_patterns thiếu `Anti-pattern` và `Trọng số độc điểm`

### Giai đoạn plan

```
Người dùng nhập quy hoạch quyển/chương
  → Read genre-profiles.md, strand-weave-pattern.md
  → Read plot-signal-vs-spoiler.md
  → Read cool-points-guide.md (khi cần)
  → Read reading-power-taxonomy.md (khi cần)
  → Read outlining/*.md (conflict-design, chapter-planning, genre-volume-pacing)
  → CSV: Cách-viết-cảnh (--skill plan --query "cấu trúc cấp quyển chức năng tự sự")
  → CSV: Quy-tắc-đặt-tên (khi đặt tên nhân vật mới)
  → CSV: Điểm-sảng-và-nhịp-truyện (khi thiết kế xung đột)
  → CSV: Môtíp-tình-tiết (khi thiết kế xung đột)
  → story-system CLI (--emit-runtime-contracts)
      → RuntimeContractBuilder.build_for_chapter()
  → Đầu ra: volume_brief + review_contract
```

**Nhu cầu của plan với references**:
- Quy hoạch cấp quyển cần lấy chỉ dẫn cấu trúc từ `Cách-viết-cảnh` và `Điểm-sảng-và-nhịp-truyện`
- `Môtíp-tình-tiết` cung cấp mẫu môtíp tùy chọn khi thiết kế xung đột
- Quy tắc đặt tên kích hoạt khi nhân vật mới ra sân
- Thư mục con outlining của giai đoạn plan hiện chỉ có `plot-signal-vs-spoiler.md`, nhưng skill tham chiếu `conflict-design.md`, `chapter-planning.md`, `genre-volume-pacing.md` (đều là skill-local references)

### Giai đoạn write

```
context-agent lắp ráp phiếu nhiệm vụ viết
  → ContextManager.build_context()
      → Đọc mọi contracts dưới .story-system/
      → Đọc genre-profiles.md (fallback)
      → Đọc reading-power-taxonomy.md
      → Đọc Thiết-lập/*.md
      → Đọc state.json, summaries, outlines, index.db
  → Đầu ra: JSON context pack

Step 2 (phác thảo)
  → Read core-constraints.md
  → CSV: Quy-tắc-đặt-tên (nhân vật mới)
  → CSV: Cách-viết-cảnh (chiến đấu/đối đầu)
  → CSV: Kỹ-thuật-viết (đối thoại/tình cảm)
  → CSV: Cách-viết-cảnh (môtíp tần suất cao)

Step 3 (thẩm định)
  → Read review-schema.md, core-constraints.md
  → Read cool-points-guide.md (khi cần)
  → Read strand-weave-pattern.md (khi cần)
  → Read blocking-override-guidelines.md (khi cần)

Step 4 (trau chuốt)
  → Read polish-guide.md, typesetting.md, style-adapter.md
  → Read anti-ai-guide.md (khi có ai_flavor issue)
```

**Nhu cầu của write với references**:
- contracts (sản phẩm lưu bền từ init + plan) là nguồn sự thật thứ nhất
- CSV kích hoạt theo điều kiện ở Step 2, là phần bổ sung cho contract
- md references ở Step 3-4 là cổng quy trình và hướng dẫn trau chuốt
- Nếu MASTER_SETTING ở giai đoạn init kém chất lượng vì định tuyến/phán quyết bị trống thì contracts ở đây cũng kém

### Giai đoạn review

```
  → Read core-constraints.md, review-schema.md
  → Read blocking-override-guidelines.md (blocking issue)
  → Read cool-points-guide.md (phân tích điểm sảng)
  → Read strand-weave-pattern.md (thẩm định nhiều tuyến)
  → Read anti-ai-guide.md (ai_flavor >= 3)
```

**Nhu cầu của review với references**:
- Thuần tiêu dùng md, không tra CSV trực tiếp
- Phụ thuộc review_contract (từ RuntimeContractBuilder ở giai đoạn plan)
- Nếu `genre_specific_risks` của review_contract trống thì thiếu hạng mục thẩm định genre-specific

---

## Quyết định thiết kế

### D1: chiến lược bổ sung Quy-tắc-phán-quyết.csv

**Mục tiêu**: phủ mọi thể loại tần suất cao định nghĩa trong `genre-profiles.md` + mọi dòng truyện xuất hiện trong `Suy-luận-thể-loại-và-tông-truyện.csv`.

**Độ phủ hiện tại** (7 dòng): Kỳ huyễn phương Tây, Tiên hiệp phương Đông, Khoa huyễn mạt thế, Đô thị đời thường, Huyền nghi kinh dị, Lịch sử võ hiệp, Huyền huyễn

**Cần thêm** (ít nhất):

| Thể loại | Lý do |
|------|------|
| Dòng hệ thống | `Suy-luận-thể-loại-và-tông-truyện.csv` đã có định tuyến GR-005, nhưng quy tắc phán quyết không có dòng tương ứng |
| Dòng vô hạn | Như trên GR-006 |
| Dòng trọng sinh | Như trên GR-007 |
| Cung đấu/quyền mưu | Như trên GR-008 |
| Ngôn tình hiện đại | Thể loại tần suất cao của nữ tần, hiện trống hoàn toàn |
| Ngôn tình cổ đại | Như trên |
| Light novel | Thể loại độc lập trong phân loại Cà Chua |
| Trò chơi/eSports | Thể loại độc lập trong phân loại Cà Chua |

**Phương pháp**: người viết từng dòng. Mỗi dòng phán quyết cần điền: `Ưu tiên văn phong`, `Ưu tiên điểm sảng`, `Chiến lược nhịp mặc định`, `Trọng số độc điểm`, `Phân xử xung đột`, `Tầng chèn contract`, `Anti-pattern`.

**Ràng buộc cứng**: nội dung quy tắc phán quyết bắt buộc do người chắt lọc, cấm sinh bằng chương trình.

### D2: chiến lược bổ sung Suy-luận-thể-loại-và-tông-truyện.csv

**Mục tiêu**: phủ mọi tổ hợp thể loại/dòng truyện/nhãn thường gặp mà người dùng có thể nhập ở giai đoạn init.

**Độ phủ hiện tại** (8 dòng): dòng từ hôn, quy tắc quái đàm, nén rồi nổ, dòng ở rể, dòng hệ thống, dòng vô hạn, dòng trọng sinh, dòng cung đấu

**Cần thêm**: xem bảng khoảng thiếu `Suy-luận-thể-loại-và-tông-truyện` trong [Phụ lục A](#phụ-lục-a-bảng-đăng-ký-khoảng-thiếu-mục-tri-thức).

**Nguyên tắc then chốt**: cột `Tên gọi khác` phải đầy đủ - đây là chìa khóa của tỷ lệ trúng định tuyến. Mọi cách gọi thường gặp, tiếng lóng, khẩu ngữ của một dòng truyện đều nên nhập làm biệt danh.

### D3: tăng cường CSV_CONFIG

Trong `CSV_CONFIG` của `reference_search.py`, bổ sung cho mỗi bảng:

```python
"Quy-tắc-phán-quyết": {
    "file": "Quy-tắc-phán-quyết.csv",
    "search_cols": {"Thể loại": 4},
    "output_cols": [...],
    "poison_col": "",
    "role": "reasoning",
    # ---- thêm mới ----
    "contract_inject": "CHAPTER_BRIEF.writing_guidance",  # đích chèn
    "prefix": "RS",                                        # tiền tố mã số
    "required_cols": ["Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng",     # cột bắt buộc
                      "Chiến lược nhịp mặc định", "Trọng số độc điểm", "Phân xử xung đột"],
},
```

Giải thích trường mới:

| Trường | Công dụng |
|------|------|
| `contract_inject` | Khai báo kết quả tìm kiếm của bảng cuối cùng chèn vào vị trí nào của contract, gom điểm chèn từ chỗ rải trong mã engine về tầng đăng ký |
| `prefix` | Tiền tố mã số, để script kiểm tra xác minh nhất quán |
| `required_cols` | Danh sách cột bắt buộc, để script kiểm tra khác rỗng |

### D4: thiết kế script kiểm tra

Thêm `scripts/validate_csv.py`, các hạng mục kiểm tra:

| Hạng mục | Quy tắc | Mã thoát |
|--------|------|--------|
| Mã số duy nhất | Cột `Mã số` duy nhất toàn cục trong mọi CSV | 1 |
| Nhất quán tiền tố | Tiền tố mã số mỗi bảng phải khớp `CSV_CONFIG[table].prefix` | 1 |
| Cột bắt buộc khác rỗng | `CSV_CONFIG[table].required_cols` + các cột bắt buộc chung (Mã số/Skill áp dụng/Phân loại/Tầng/Từ khóa/Thể loại áp dụng/Tóm tắt cốt lõi) không rỗng | 1 |
| Quy chuẩn dấu ngăn cách | `Skill áp dụng`/`Từ khóa`/`Ý định và từ đồng nghĩa`/`Thể loại áp dụng` không chứa dấu phẩy toàn góc (U+FF0C) | 1 |
| Tiêu đề cột khớp | Tiêu đề cột thực tế của tệp CSV là tập chứa của `CSV_CONFIG[table].search_cols` + `output_cols` + `required_cols` | 1 |
| Phạm vi thể loại áp dụng | Giá trị `Thể loại áp dụng` (sau khi tách) nằm trong phân loại Cà Chua, hoặc là `Tất cả` | Cảnh báo |
| Độ phủ định tuyến | Mỗi `Thể loại` của `Quy-tắc-phán-quyết.csv` có ít nhất một dòng tương ứng trong `Suy-luận-thể-loại-và-tông-truyện.csv` | Cảnh báo |
| Độ phủ phán quyết | Mỗi `Thể loại/Dòng truyện` của `Suy-luận-thể-loại-và-tông-truyện.csv` có ít nhất một dòng tương ứng trong `Quy-tắc-phán-quyết.csv` | Cảnh báo |

Script đọc siêu dữ liệu từ `CSV_CONFIG`, không viết cứng tên bảng hay tên cột.

### D5: README cấp cao nhất

Thêm chỉ mục cấp thư mục vào `references/README.md`:

```markdown
# References

## Cấu trúc thư mục

| Thư mục con/Tệp | Trách nhiệm | Cách tiêu dùng |
|-------------|------|----------|
| `csv/` | Mục tri thức có cấu trúc | `reference_search.py` tìm kiếm BM25 |
| `csv/README.md` | Quy chuẩn schema CSV | Người đọc tham khảo |
| `genre-profiles.md` | Hồ sơ thể loại (fallback) | ContextManager Read trực tiếp |
| `reading-power-taxonomy.md` | Phân loại học về sức hút đọc tiếp | Skills Read trực tiếp |
| `review-schema.md` | Định dạng đầu ra thẩm định | webnovel-review Read |
| `index/` | Chỉ mục siêu dữ liệu | Người đọc tham khảo |
| `outlining/` | Tham chiếu liên quan dàn ý | webnovel-plan Read |
| `review/` | Tham chiếu liên quan thẩm định | webnovel-review Read |
| `shared/` | Tham chiếu dùng chung giữa các skill | nhiều skill Read |

## Ranh giới md vs CSV

- **md**: quy chuẩn quy trình, phương pháp luận, schema thẩm định, ràng buộc cứng, hướng dẫn trau chuốt
- **CSV**: tri thức viết tách được thành mục, quy tắc đặt tên, kỹ pháp viết cảnh, mẫu tình tiết

## Chuỗi tiêu dùng

Đường tiêu dùng reference đầy đủ init → plan → write → review xem
`index/reference-loading-map.md`。
```

### D6: đồng bộ reference-loading-map

Đối chiếu tệp skill thật để cập nhật `index/reference-loading-map.md`, bổ sung:

- Các skill-local references mà webnovel-plan tham chiếu (`conflict-design.md`, `chapter-planning.md`, `genre-volume-pacing.md`)
- Mọi mục nạp có điều kiện trong thư mục con worldbuilding và creativity mà webnovel-init tham chiếu
- Các bảng CSV mà webnovel-write tiêu dùng gián tiếp qua `StorySystemEngine`

### D7: cập nhật reference-gap-register

Trong gap register hiện tại có một số mục đã xong nhưng chưa đánh dấu, cần làm mới:

- `blocking-override-guidelines.md` → đã tạo ✅
- `plot-signal-vs-spoiler.md` → đã tạo ✅
- `naming-and-voice-gaps.md` → đã tạo ✅
- Ba CSV ban đầu (Quy-tắc-đặt-tên/Cách-viết-cảnh/Kỹ-thuật-viết) → đã tạo ✅
- Thêm các khoảng thiếu spec này mới phát hiện

### D8: thẩm tra việc chuyển mục từ shared md

Thẩm tra nội dung các md dưới `shared/`, phán đoán có mục nào chuyển được sang CSV:

| Tệp | Đề nghị xử lý |
|------|---------|
| `core-constraints.md` | **Giữ nguyên** - ràng buộc cứng của quy trình, không hợp tách mục |
| `strand-weave-pattern.md` | **Giữ nguyên** - loại phương pháp luận (tỷ lệ ba tuyến/quy tắc cảnh báo), không phải kho mục |
| `cool-points-guide.md` | **Thẩm tra** - "sáu mẫu thực thi điểm sảng" và "bốn bước tát mặt" có thể chắt thành mục của `Điểm-sảng-và-nhịp-truyện.csv`, nhưng "thiết kế bất đối xứng thông tin" và "hướng dẫn mật độ" giữ ở md |
| `naming-and-voice-gaps.md` | **Thẩm tra** - "bảng phong cách đặt tên theo thể loại" và "bảng phân biệt giọng" có thể chắt thành mục của `Quy-tắc-đặt-tên.csv`/`Kỹ-thuật-viết.csv`, nhưng đoạn "chiến lược bù khuyết điểm" giữ ở md |

Kết quả thẩm tra ghi vào [Phụ lục A](#phụ-lục-a-bảng-đăng-ký-khoảng-thiếu-mục-tri-thức), việc chuyển thật để lại làm sau.

---

## Kế hoạch thực hiện

### Phase 1: tầng cấu trúc (không đụng việc điền nội dung)

| Nhiệm vụ | Sản phẩm | Phụ thuộc |
|------|------|------|
| 1.1 Tăng cường CSV_CONFIG | Mỗi bảng trong `reference_search.py` bổ sung `contract_inject`/`prefix`/`required_cols` | Không |
| 1.2 Script kiểm tra | `scripts/validate_csv.py` | 1.1 |
| 1.3 README cấp cao nhất | `references/README.md` | Không |
| 1.4 Đồng bộ loading-map | Cập nhật `index/reference-loading-map.md` | Không |
| 1.5 Làm mới gap-register | Cập nhật `index/reference-gap-register.md` | Không |

### Phase 2: bồi dày tầng phán quyết (người điền nội dung)

| Nhiệm vụ | Sản phẩm | Phụ thuộc |
|------|------|------|
| 2.1 Bổ sung Quy-tắc-phán-quyết.csv | Từ 7 dòng lên 15+ dòng | Bảng khoảng thiếu Phụ lục A |
| 2.2 Bổ sung Suy-luận-thể-loại-và-tông-truyện.csv | Từ 8 dòng lên 20+ dòng | Bảng khoảng thiếu Phụ lục A |
| 2.3 Script kiểm tra đạt | `validate_csv.py` đạt toàn bộ | 1.2, 2.1, 2.2 |

### Phase 3: bổ sung tầng tri thức (người điền nội dung)

| Nhiệm vụ | Sản phẩm | Phụ thuộc |
|------|------|------|
| 3.1 Thẩm tra shared md | Đánh dấu mục chuyển được | D8 |
| 3.2 Nhập tay mục chuyển được vào CSV | Thêm mục vào CSV liên quan | 3.1 |
| 3.3 Rà sót 7 bảng tri thức | Bổ sung chủ đề bị sót dựa trên phân tích toàn chuỗi | Phụ lục A |

### Phase 4: kiểm chứng

| Nhiệm vụ | Sản phẩm | Phụ thuộc |
|------|------|------|
| 4.1 Smoke test đầu cuối | Chạy `story_system.py` với 3 thể loại khác nhau, kiểm chứng toàn chuỗi route → collect → reason không thoái hóa | 2.3 |
| 4.2 Hồi quy loading-map | Đối chiếu map đã cập nhật, kiểm chứng từng hành vi nạp thật của skill | 1.4 |

---

## Phụ lục A: Bảng đăng ký khoảng thiếu mục tri thức

> Phụ lục này chỉ đăng ký khoảng thiếu, không điền nội dung. Mọi nội dung bắt buộc do người viết từng mục.

### A1: khoảng thiếu của Suy-luận-thể-loại-và-tông-truyện.csv

8 dòng hiện tại phủ: dòng từ hôn, quy tắc quái đàm, nén rồi nổ, dòng ở rể, dòng hệ thống, dòng vô hạn, dòng trọng sinh, dòng cung đấu.

| Thể loại/Dòng truyện thiếu | Ưu tiên | Lý do |
|---------------|--------|------|
| Dòng xuyên không (nam tần/nữ tần) | P0 | Dòng tần suất cao, ảnh hưởng định tuyến nhiều thể loại như ngôn tình cổ đại/lịch sử/huyền huyễn |
| Đô thị dị năng | P0 | Quy tắc phán quyết khác hẳn "đô thị đời thường" (có chiến đấu, có hệ thống) |
| Tu chân/tiên hiệp (phân biệt nhánh tu chân truyền thống trong nhóm lớn tiên hiệp phương Đông) | P1 | Tu luyện - đấu pháp - tông môn - thiên kiếp có nhịp riêng |
| Cầu sinh mạt thế | P1 | Khác "khoa huyễn mạt thế" - chưa chắc có yếu tố khoa huyễn |
| Ngọt sủng/ngọt nhẹ | P1 | Chủ lưu của nữ tần, hiện hoàn toàn không có định tuyến |
| Huyền nghi suy luận | P1 | Khác "huyền nghi kinh dị" - nhấn mạnh chuỗi logic và kiểm soát thông tin |
| Điền văn/kinh doanh | P2 | Dòng nổi vài năm gần đây (điền văn nam tần, điền văn nữ tần) |
| Giới giải trí | P2 | Nổi ở nữ tần |
| Thi đấu thể thao | P2 | Thể loại độc lập trong phân loại Cà Chua |
| Cthulhu/quỷ bí | P2 | Nổi vài năm gần đây, có nhịp và nhu cầu phán quyết riêng |
| Dòng học viện | P3 | Cấu trúc tự sự chung đi ngang nhiều thể loại |
| Dòng phó bản | P3 | Gần dòng vô hạn nhưng có khác biệt |

### A2: khoảng thiếu của Quy-tắc-phán-quyết.csv

7 dòng hiện tại phủ: Kỳ huyễn phương Tây, Tiên hiệp phương Đông, Khoa huyễn mạt thế, Đô thị đời thường, Huyền nghi kinh dị, Lịch sử võ hiệp, Huyền huyễn.

Nguyên tắc: độ mịn của `Quy-tắc-phán-quyết.csv` là **loại thể loại lớn**, không phải dòng con - khác biệt dòng con do tham số định tuyến của `Suy-luận-thể-loại-và-tông-truyện.csv` xử lý.

| Thể loại thiếu | Ưu tiên | Lý do |
|----------|--------|------|
| Ngôn tình hiện đại | P0 | Cửa vào lưu lượng lớn nhất của nữ tần, logic phán quyết (cảm xúc dẫn dắt > xung đột dẫn dắt) khác mọi phán quyết nam tần hiện có |
| Ngôn tình cổ đại | P0 | Ràng buộc thân phận/lễ giáo/cung đình riêng của ngôn tình cổ đại cần phán quyết độc lập |
| Dòng hệ thống/trò chơi hóa | P0 | `Suy-luận-thể-loại-và-tông-truyện` đã định tuyến tới đây, nhưng tầng phán quyết không có dòng tương ứng - số liệu, bảng trạng thái, thăng cấp tạo thành chiều phán quyết riêng |
| Light novel | P1 | Thể loại độc lập trong phân loại Cà Chua, thẩm mỹ 2D/nhịp/logic điểm sảng riêng |
| Trò chơi/eSports | P1 | Cấu trúc giải đấu + phối hợp đội + miêu tả kỹ thuật có nhu cầu phán quyết riêng |
| Điền văn/kinh doanh đời thường | P2 | Tự sự xung đột thấp tích lũy cao, khác mọi mẫu phán quyết hiện có |
| Cthulhu/quỷ bí | P2 | Phán quyết theo nỗi sợ điều chưa biết + hạn chế thông tin + giá trị lý trí |

### A3: thẩm tra khoảng thiếu của 7 bảng tri thức

> Phần này cần phân tích độ phủ các mục hiện có của từng bảng rồi mới điền. Hiện là khung ban đầu.

#### Quy-tắc-đặt-tên.csv (45 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Quy chuẩn đặt tên nữ tần (ngôn tình cổ đại/hiện đại/ngọt sủng) | P1 | Mục hiện có nghiêng về nam tần |
| Đặt tên thế lực/tổ chức (tông môn/bang phái/công ty/gia tộc) | P1 | Chỉ có nhân vật và địa điểm, thiếu thực thể tổ chức |
| Quy tắc đặt tên truyện/tiêu đề | P2 | gap-register từng nhắc nhưng hoãn |

#### Cách-viết-cảnh.csv (52 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Cảnh đời thường/điền văn/kinh doanh | P1 | Hiện nghiêng về chiến đấu/đối đầu |
| Cảnh cốt lõi của ngôn tình (mập mờ/hiểu lầm/trùng phùng/chia tay) | P1 | Trống cảnh tuyến chính của nữ tần |
| Cảnh huyền nghi suy luận (phát hiện manh mối/đối chất suy luận/vạch trần sự thật) | P2 | |

#### Kỹ-thuật-viết.csv (64 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Kỹ thuật kiểm soát thông tin (đặt hồi hộp/chênh lệch thông tin/hạn chế góc nhìn) | P1 | Nhóm huyền nghi/suy luận/quỷ bí cần |
| Kỹ thuật ngọt sủng/lượng đường (miêu tả rung động/thiết kế tương tác CP) | P1 | Nhu cầu nữ tần |
| Kỹ thuật hài hước/cà khịa (light novel/hài nhẹ đô thị) | P2 | |

#### Môtíp-tình-tiết.csv (62 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Môtíp kinh điển nữ tần (gả thay/xung hỉ/hòa ly/trọng sinh báo thù) | P1 | Trống hoàn toàn |
| Môtíp dòng hệ thống (kích hoạt lần đầu/nhiệm vụ ẩn/nâng cấp hệ thống) | P1 | |
| Môtíp huyền nghi (phòng kín/chứng cứ ngoại phạm/đảo chiều hung thủ thật) | P2 | |

#### Nhân-vật-và-quan-hệ.csv (58 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Thiết lập nhân vật cốt lõi nữ tần (bạch nguyệt quang/trà xanh/bá tổng/bệnh kiều/thanh mai trúc mã) | P1 | |
| Mẫu quan hệ đội nhóm/CP (cộng sự/đối thủ/sư đồ) | P2 | |

#### Điểm-sảng-và-nhịp-truyện.csv (60 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Loại điểm sảng nữ tần (tát mặt bạch liên hoa/bạo kích ngọt ngào/vạch trần thân phận) | P1 | |
| Điểm sảng tích lũy của nhóm điền văn/kinh doanh | P2 | |
| Mục mẫu thực thi chuyển được trong cool-points-guide.md | P2 | Kết quả thẩm tra D8 |

#### Bàn-tay-vàng-và-thiết-lập.csv (59 dòng)

| Chủ đề thiếu | Ưu tiên | Manh mối nguồn |
|----------|--------|---------|
| Bàn tay vàng nữ tần (không gian/vườn thuốc/ký ức kiếp trước/đọc tâm thuật) | P1 | |
| Bàn tay vàng phi chiến đấu (giám định/chế tạo/giao dịch/thông tin) | P2 | |

### A4: thẩm tra mục chuyển được từ shared md

> Chờ thẩm tra ở Phase 3 rồi điền.

| Tệp nguồn | Đoạn chuyển được | CSV đích | Số mục ước tính | Trạng thái |
|--------|-----------|---------|-----------|------|
| `cool-points-guide.md` | Chờ thẩm tra | `Điểm-sảng-và-nhịp-truyện.csv` | - | Chưa bắt đầu |
| `naming-and-voice-gaps.md` | Chờ thẩm tra | `Quy-tắc-đặt-tên.csv` / `Kỹ-thuật-viết.csv` | - | Chưa bắt đầu |

---

## Tiêu chuẩn nghiệm thu

| Giai đoạn | Điều kiện nghiệm thu |
|------|---------|
| Phase 1 hoàn thành | `validate_csv.py` chạy được, dữ liệu hiện tại đạt hết (cho phép warnings, không cho phép errors); `references/README.md` tồn tại; loading-map khớp skill thật |
| Phase 2 hoàn thành | `Quy-tắc-phán-quyết.csv` ≥ 14 dòng; `Suy-luận-thể-loại-và-tông-truyện.csv` ≥ 16 dòng; `validate_csv.py` không warning; `story_system.py` với 3 thể loại khác nhau không thoái hóa từ đầu tới cuối |
| Phase 3 hoàn thành | Thẩm tra shared md xong, mục chuyển được đã nhập vào CSV; đã bù khoảng thiếu P1 của 7 bảng tri thức |
| Phase 4 hoàn thành | Smoke test toàn chuỗi đạt; hồi quy loading-map đạt |
