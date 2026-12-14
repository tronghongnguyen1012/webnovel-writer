# Bảng thuật ngữ chuẩn hóa (GLOSSARY) — Việt hóa plugin webnovel-writer

Tài liệu này là bảng đối chiếu thuật ngữ thống nhất cho toàn bộ quá trình Việt hóa Mức 1 (Giai đoạn 1–4). Tất cả thuật ngữ đều trích xuất thực tế từ `skills/`, `agents/`, `references/` (Markdown và CSV), `templates/`, `dashboard/frontend/src/` và chuỗi thông báo người dùng trong `scripts/`.

## Quy ước chung cho toàn bộ bản dịch

- **Văn phong tổng thể**: Tự nhiên, gãy gọn, quen thuộc với cộng đồng độc giả truyện dịch/convert tiếng Việt; tránh giọng dịch máy cứng nhắc.
- **Thuật ngữ tu luyện & bối cảnh Trung Hoa**: Dùng **Hán Việt** (*tiên hiệp*, *huyền huyễn*, *tông môn*, *tán tu*, *trúc cơ*, *kim đan*, *nguyên anh*, *cảnh giới*, *linh thạch*, *bí cảnh*...).
- **Thuật ngữ kỹ thuật phần mềm phổ biến**: Giữ nguyên **tiếng Anh** (`subagent`, `commit`, `schema`, `blocking`, `hook`, `fallback`, `read-model`, `projection`, `pipeline`, `frontmatter`, `RAG`, `BM25`, `canonical`, `tag`, `preset`, `anti-pattern`, `Anti-AI`, `Strand`, `Quest`, `Fire`, `Constellation`, `CBN`, `CPNs`, `CEN`, `OOC`, `POV`, `Dashboard`, `SSE`).
- **Xưng hô AI ↔ Tác giả**: Thống nhất gọi người dùng/tác giả là **"bạn"**; riêng các chuỗi báo cáo thuộc `PROTECTED` (`需要你处理`) phải giữ nguyên cụm gốc theo quy định ở `PROTECTED.md`.
- **Đồng bộ PROTECTED**: Mọi mục ghi **`Có`** ở cột `Thuộc PROTECTED?` chỉ được dịch ở **văn xuôi/mô tả tự do**; **bắt buộc giữ nguyên** tại tên thư mục/tệp, khóa JSON, cột CSV, nhãn template, tham số CLI và chuỗi assert kiểm thử liệt kê trong [PROTECTED.md](PROTECTED.md).

## Bảng thuật ngữ (230 mục)

| Trung | Việt | Ngữ cảnh | Thuộc PROTECTED? |
|---|---|---|---|
| 伏笔 | phục bút | Chi tiết cài cắm từ trước để giải đáp về sau (`skills/`, `references/`) | Có (Nhóm 1, 2 & 4: giữ ở `## 伏笔表`, `伏笔内容`, từ khóa `extract_chapter_context`; văn xuôi dùng *phục bút*) |
| 大纲 | dàn ý | Khung cốt truyện chung ở cấp độ tổng/quyển/chương (`skills/webnovel-plan/`) | Có (Nhóm 1 & 2: tên thư mục `大纲/`, tham chiếu `大纲/` trong tests; văn xuôi dùng *dàn ý*) |
| 总纲 | tổng cương | Bản thiết kế toàn bộ cốt truyện dài hơi (`templates/output/大纲-总纲.md`) | Có (Nhóm 1, 2 & 4: tên tệp `总纲.md`, `大纲-总纲.md`; văn xuôi dùng *tổng cương*) |
| 章纲 | dàn ý chương | Dàn ý chi tiết cho từng chương (`skills/webnovel-plan/`) | Có (Nhóm 1 & 4: nhãn `章纲` trong `_PLACEHOLDER_QUERY_RE`, `test_prompt_integrity`) |
| 设定集 | bộ thiết lập | Tập hợp hồ sơ thế giới quan, nhân vật, hệ thống sức mạnh (`templates/output/`) | Có (Nhóm 1, 2 & 4: tên thư mục `设定集/`, `guard_runtime_write`, `dashboard/app.py`) |
| 正文 | chính văn | Nội dung chương truyện thực tế xuất bản (`正文/第0001章-...`) | Có (Nhóm 1 & 4: tên thư mục `正文/`, `chapter_paths.py`, `user_report`, `AUTHOR_WORDS`) |
| 爽点 | điểm sảng | Tình tiết tạo cảm giác hả hê, thỏa mãn cho độc giả (`cool-points-guide.md`) | Có (Nhóm 3 & 4: tên bảng `爽点与节奏`, cột `核心爽点` / `爽点优先级` / `爽点密度`) |
| 金手指 | bàn tay vàng | Năng lực đặc biệt/hệ thống giúp nhân vật chính vượt trội (`设定集-金手指.md`) | Không (trừ chuỗi điều kiện `"无金手指"` / `"未命名金手指"` trong `init_project.py`) |
| 主角 | nhân vật chính | Nhân vật trung tâm của tác phẩm (`设定集-主角卡.md`) | Có (Nhóm 1 & 4: giá trị `tier == "主角"` trong `state_projection_writer.py`, `test_projection_schema_compat`) |
| 反派 | phản diện | Nhân vật/phe đối đầu với nhân vật chính (`设定集-反派设计.md`) | Có (Nhóm 2: khớp trong `小反派/中反派/大反派` và `反派层级`; văn xuôi dùng *phản diện*) |
| 力量体系 | hệ thống sức mạnh | Hệ thống tu luyện/cấp bậc/năng lực và quy tắc vận hành (`设定集-力量体系.md`) | Có (Nhóm 1 & 2: tệp `设定集/力量体系.md`, `_load_setting("力量体系")`, `memory_contract`) |
| 世界观 | thế giới quan | Cấu trúc thế giới, quy tắc vật lý, xã hội, địa lý (`设定集-世界观.md`) | Có (Nhóm 1 & 2: tệp `设定集/世界观.md`, `_load_setting("世界观")`, `query_router`) |
| 境界 | cảnh giới | Cấp bậc tu luyện hoặc thực lực trong hệ thống sức mạnh (`templates/genres/修仙.md`) | Không |
| 势力 | thế lực | Phe phái, tông môn, gia tộc, tổ chức trong truyện (`faction-systems.md`) | Có (Nhóm 1: `ENTITY_TYPES` và bộ lọc `CharactersPage.jsx` ở Dashboard) |
| 钩子 | móc câu (hook) | Chi tiết gợi tò mò giữ chân độc giả đọc sang chương kế (`reading-power-taxonomy.md`) | Không |
| 节奏 | nhịp truyện | Tốc độ triển khai tình tiết, độ dồn dập hay thư giãn (`PacingPage.jsx`) | Có (Nhóm 3: tên bảng `爽点与节奏`, cột `节奏默认策略` / `节奏策略` / `节奏类型`) |
| 追读力 | sức hút đọc tiếp | Mức độ cuốn hút khiến độc giả bấm đọc chương tiếp theo (`reading-power-taxonomy.md`) | Có (Nhóm 4: khớp cụm `"钩子强度"` cùng tài liệu `reading-power-taxonomy.md`) |
| 审查 | thẩm định | Kiểm tra chất lượng, logic và tính nhất quán của chương (`webnovel-review`) | Có (Nhóm 1 & 4: thư mục `审查报告/`, `"审查报告文件路径"`, `Dashboard`) |
| 润色 | trau chuốt | Biên tập lại câu chữ, xóa vết AI sau khi thẩm định (`webnovel-write` Step 4) | Không |
| 卷 | quyển | Tập/phần lớn gộp nhiều chương (`正文/第1卷/`, `大纲/第1卷-...`) | Có (Nhóm 1 & 2: đường dẫn `第{N}卷`, bảng `## 卷划分`, cột `卷号/卷名`) |
| 题材 | thể loại | Bối cảnh lớn của tác phẩm: đô thị, huyền huyễn, tiên hiệp... (`genre-canonical.md`) | Có (Nhóm 1, 2 & 3: cột `适用题材`/`题材`, bảng `题材与调性推理`, đầu vào `--genre` Hán tự) |
| 修仙 | tu tiên | Dòng truyện tu luyện cầu trường sinh theo Đạo gia (`templates/genres/修仙.md`) | Có (Nhóm 1 & 3: alias/label `修仙` trong `genre_aliases.py`, `genre-index.csv`, `修仙.md`) |
| 仙侠 | tiên hiệp | Thể loại chuẩn gắn với thế giới tu chân, phi thăng (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 玄幻 | huyền huyễn | Thể loại chuẩn thế giới huyền ảo phương Đông, tranh bá thăng cấp (`genre-canonical.md`) | Có (Nhóm 1, 3 & 4: canonical genre trong `GENRE_CANONICAL`, `test_reference_search.py`, CLI `--genre`) |
| 都市 | đô thị | Thể loại chuẩn bối cảnh thành thị hiện đại (`genre-canonical.md`) | Có (Nhóm 1, 3 & 4: canonical genre trong `GENRE_CANONICAL`, `test_reference_search.py`) |
| 奇幻 | kỳ huyễn | Thể loại chuẩn kỳ ảo phương Tây (ma pháp, chủng tộc) (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 科幻 | khoa huyễn | Thể loại chuẩn khoa học viễn tưởng, tận thế, tinh tế (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 历史 | lịch sử | Thể loại chuẩn lịch sử cổ đại, giá không, quân sự điệp chiến (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 悬疑 | huyền nghi | Thể loại chuẩn trinh thám, linh dị, suy luận, kinh dị (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 游戏 | trò chơi | Thể loại chuẩn thế giới game, thể thao điện tử (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 古言 | ngôn tình cổ đại (cổ ngôn) ⚠️ Phân vân | Thể loại chuẩn ngôn tình bối cảnh cổ đại, cung đấu/trạch đấu (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 现言 | ngôn tình hiện đại (hiện ngôn) ⚠️ Phân vân | Thể loại chuẩn ngôn tình bối cảnh hiện đại (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 幻言 | huyễn ngôn | Thể loại chuẩn ngôn tình kết hợp tiên hiệp/huyền huyễn (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 年代 | niên đại | Thể loại chuẩn đời sống/tình cảm cận đại Trung Quốc, dân quốc (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 种田 | điền văn | Thể loại chuẩn làm ruộng, kinh doanh, xây dựng cơ sở chậm rãi (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 快穿 | xuyên nhanh | Thể loại chuẩn xuyên qua nhiều thế giới làm nhiệm vụ (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 衍生 | đồng nhân | Thể loại chuẩn sáng tác phái sinh từ IP có sẵn (`genre-canonical.md`) | Có (Nhóm 1 & 3: canonical genre trong `GENRE_CANONICAL`, CSV `适用题材`/`题材`) |
| 全部 | tất cả | Giá trị giữ chỗ áp dụng cho mọi thể loại trong CSV (`validate_csv.py`) | Có (Nhóm 1 & 3: giá trị đặc biệt `全部` trong `genre_taxonomy.py`, `validate_csv.py`, CSV) |
| 复合题材 | thể loại kết hợp | Kết hợp hai thể loại chính/phụ, ví dụ A+B (`复合题材-融合逻辑.md`) | Không |
| 男频 | nam tần | Kênh truyện hướng độc giả nam (`genre-canonical.md`) | Không |
| 女频 | nữ tần | Kênh truyện hướng độc giả nữ (`genre-canonical.md`) | Không |
| 跨频 | xuyên kênh | Thể loại dùng chung cho cả nam tần và nữ tần (`genre-canonical.md`) | Không |
| 套路 | môtíp (sáo lộ) | Mô hình/khuôn mẫu kể chuyện quen thuộc (`genre-canonical.md`, `桥段套路.csv`) | Có (Nhóm 3: xuất hiện ở tên bảng `桥段套路.csv`) |
| 反套路 | phá sáo lộ | Quy tắc đi ngược môtíp cũ để tạo điểm khác biệt (`creativity-constraints.md`) | Không |
| 爽文 | truyện sảng ⚠️ Phân vân | Dòng truyện ưu tiên nhịp nhanh và cảm giác sảng khoái liên tục (`cool-points-guide.md`) | Không |
| 规则怪谈 | quy tắc quái đàm | Tuyến truyện sinh tồn giải mã bộ quy tắc dị thường (`templates/genres/规则怪谈.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `规则怪谈.md`, tests) |
| 克苏鲁 | Cthulhu (Kỳ bí cổ thần) | Tuyến truyện kinh dị vũ trụ và ô nhiễm nhận thức (`templates/genres/克苏鲁.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `克苏鲁.md`, `test_context_manager.py`) |
| 无限流 | dòng vô hạn | Tuyến truyện luân chuyển qua nhiều phó bản sinh tồn (`templates/genres/无限流.md`) | Có (Nhóm 1 & 3: `genre-index.csv`, `无限流.md`) |
| 系统流 | dòng hệ thống ⚠️ Phân vân | Môtíp bàn tay vàng dạng bảng/nhiệm vụ hệ thống (`templates/genres/系统流.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `系统流.md`) |
| 高武 | cao võ | Thể loại võ đạo siêu phàm bối cảnh đô thị/cận tương lai (`templates/genres/高武.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `高武.md`) |
| 西幻 | tây huyễn | Huyền huyễn phương Tây: kỵ sĩ, ma pháp, chủng tộc (`templates/genres/西幻.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `西幻.md`) |
| 末世 | mạt thế | Thế giới hậu tận thế, sinh tồn khan hiếm tài nguyên (`templates/genres/末世.md`) | Có (Nhóm 1 & 3: `genre-index.csv`, `末世.md`) |
| 宫斗宅斗 | cung đấu trạch đấu | Đấu trí chốn hậu cung hoặc nội trạch đại gia tộc (`templates/genres/宫斗宅斗.md`) | Có (Nhóm 1 & 3: `genre-index.csv`, `宫斗宅斗.md`) |
| 青春甜宠 | ngọt sủng thanh xuân ⚠️ Phân vân | Ngôn tình học đường, ngọt ngào, ít ngược (`templates/genres/青春甜宠.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `青春甜宠.md`) |
| 豪门总裁 | hào môn tổng tài | Ngôn tình giới thượng lưu, tài phiệt, chênh lệch giai tầng (`templates/genres/豪门总裁.md`) | Có (Nhóm 1 & 3: `genre-index.csv`, `豪门总裁.md`) |
| 狗血言情 | ngôn tình cẩu huyết ⚠️ Phân vân | Ngôn tình giàu kịch tính, hiểu lầm, xung đột cảm xúc mạnh (`templates/genres/狗血言情.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `狗血言情.md`) |
| 替身文 | truyện thế thân ⚠️ Phân vân | Ngôn tình xoay quanh nhân vật làm kẻ thay thế (`templates/genres/替身文.md`) | Có (Nhóm 1 & 3: `genre_aliases.py`, `genre-index.csv`, `替身文.md`) |
| 追妻火葬场 | truy thê hỏa táng tràng ⚠️ Phân vân | Môtíp nam chính hối hận muộn màng tìm cách chuộc lỗi đuổi theo nữ chính (`题材与调性推理.csv`) | Có (Nhóm 3 & 4: `题材与调性推理.csv`, từ khóa test trong `test_reference_search.py:376`) |
| 战神赘婿 | chiến thần ở rể | Môtíp ẩn thân làm rể nhà vợ rồi lật mặt xưng bá (`genre-index.csv`) | Có (Nhóm 3 & 4: `genre-index.csv`, `test_reference_search.py:310`) |
| 都市异能 | đô thị dị năng | Bối cảnh đô thị hiện đại có siêu năng lực (`templates/genres/都市异能.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `test_context_manager.py:288`) |
| 都市日常 | đô thị đời thường | Bối cảnh đô thị nhẹ nhàng, sinh hoạt thường nhật (`templates/genres/都市日常.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `test_reference_search.py:309`) |
| 直播文 | truyện livestream | Truyện triển khai xoay quanh tương tác phòng phát sóng trực tiếp (`templates/genres/直播文.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `test_context_manager.py:703`) |
| 电竞 | thể thao điện tử (eSports) | Đề tài thi đấu game chuyên nghiệp (`templates/genres/电竞.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `test_context_manager.py:721`) |
| 知乎短篇 | truyện ngắn kiểu Zhihu | Định dạng đoản thiên nhịp nhanh, đảo chiều gắt (`templates/genres/知乎短篇.md`) | Có (Nhóm 1, 3 & 4: `genre_aliases.py`, `genre-index.csv`, `test_reference_search.py:352`) |
| 卷纲 | dàn ý quyển | Khung nội dung, xung đột và nhịp của một quyển (`webnovel-plan`) | Không |
| 节拍表 | bảng tiết tấu (beat sheet) ⚠️ Phân vân | Bảng kê các điểm chuyển ngoặt chính trong một quyển (`大纲-卷节拍表.md`) | Có (Nhóm 2 & 4: tệp `大纲/第{N}卷-节拍表.md`, `update_master_outline.py`, `test_prompt_integrity.py:781`) |
| 时间线 | dòng thời gian | Trình tự thời gian chuẩn và bộ đếm ngược trong quyển (`大纲-卷时间线.md`) | Có (Nhóm 1, 2 & 4: tệp `大纲/第{N}卷-时间线.md`, từ khóa `query_router.py:13`) |
| 详细大纲 | dàn ý chi tiết | Tài liệu chứa mục tiêu và nút cấu trúc của từng chương (`大纲/第1卷-详细大纲.md`) | Có (Nhóm 1 & 2: tên tệp `第{N}卷-详细大纲.md` trong `chapter_outline_loader.py` & `update_master_outline.py`) |
| 主角卡 | hồ sơ nhân vật chính | Tệp thiết lập chi tiết tính cách, dục vọng, khuyết điểm của nhân vật chính (`设定集-主角卡.md`) | Có (Nhóm 1 & 2: tên tệp template & đầu ra `设定集/主角卡.md`) |
| 主角组 | nhóm nhân vật chính | Tệp thiết lập đội hình đa nhân vật chính/song nhân vật chính (`设定集-主角组.md`) | Có (Nhóm 1 & 2: tên tệp `主角组.md`, điều kiện `"主角组"` và khớp hàng `\| 主角A`) |
| 女主卡 | hồ sơ nữ chính | Tệp thiết lập nữ chính và vai trò đối với nhân vật chính (`设定集-女主卡.md`) | Có (Nhóm 1 & 2: tên tệp template & đầu ra `设定集/女主卡.md`) |
| 反派设计 | thiết kế phản diện | Tệp phân tầng phản diện và đối chiếu gương với nhân vật chính (`设定集-反派设计.md`) | Có (Nhóm 1 & 2: tên tệp template & đầu ra `设定集/反派设计.md`) |
| 风格契约 | khế ước văn phong | Tệp tác giả tự định nghĩa quy ước giọng văn của bộ truyện (`设定集/风格契约.md`) | Có (Nhóm 1: `context_manager.py:225`, `memory_contract_adapter.py:327`) |
| 审查报告 | báo cáo thẩm định | Báo cáo liệt kê vấn đề sau khi kiểm tra chương (`审查报告/第N章审查报告.md`) | Có (Nhóm 1 & 4: đường dẫn `--report-file`, `test_user_report.py`, `test_webnovel_unified_cli.py`) |
| 故事核 | hạt nhân câu chuyện | Phần lõi gồm thể loại, xung đột chính, tóm tắt 1 câu (`webnovel-init` Step 2) | Có (Nhóm 4: cụm `"进入故事核采集前"` trong `test_prompt_integrity.py:642`) |
| 一句话故事 | tóm tắt một câu | Một câu khái quát mâu thuẫn chính và hướng trưởng thành (`大纲-总纲.md`) | Không |
| 核心冲突 | xung đột cốt lõi | Mâu thuẫn trung tâm xuyên suốt quyển hoặc bộ truyện (`大纲-总纲.md`) | Có (Nhóm 2: cột bảng `## 卷划分`, JSON key `update_master_outline.py:99`) |
| 核心主线 | tuyến chính cốt lõi | Mạch sự kiện chính dẫn dắt toàn truyện (`大纲-总纲.md`) | Không |
| 核心暗线 | tuyến ngầm cốt lõi | Mạch bí mật chạy ngầm song song với tuyến chính (`大纲-总纲.md`) | Không |
| 卷末高潮 | cao trào cuối quyển | Điểm bùng nổ lớn khép lại một quyển (`大纲-总纲.md`) | Có (Nhóm 2: cột bảng `## 卷划分`, JSON key `update_master_outline.py:100`) |
| 卷划分 | phân chia quyển | Bảng phân mục các quyển trong tổng cương (`大纲-总纲.md:35`) | Có (Nhóm 2: `update_master_outline.py:129` tự tạo tiêu đề `## 卷划分`) |
| 伏笔表 | bảng phục bút | Bảng theo dõi chi tiết cắm/thu phục bút trong tổng cương (`大纲-总纲.md:50`) | Có (Nhóm 2: `update_master_outline.py:199` tự tạo tiêu đề `## 伏笔表`) |
| 中段反转 | đảo chiều giữa quyển | Biến cố lật ngược tình thế ở quãng giữa quyển (`大纲-卷节拍表.md:25`) | Không |
| 卷末最低谷 | đáy sâu cuối quyển | Khoảnh khắc nhân vật chính lâm vào bước đường cùng trước cao trào (`大纲-卷节拍表.md:30`) | Không |
| 开卷承诺 | lời hứa mở quyển | Kỳ vọng cảm xúc/điểm sảng/bí ẩn hứa với độc giả đầu quyển (`大纲-卷节拍表.md:7`) | Không |
| 催化事件 | sự kiện xúc tác | Biến cố bất khả nghịch đẩy nhân vật chính bước vào xung đột quyển (`大纲-卷节拍表.md:11`) | Không |
| 危机链 | chuỗi khủng hoảng leo thang | Chuỗi nguy cơ tăng dần mức độ trước khi đến cao trào (`大纲-卷节拍表.md:16`) | Không |
| 开放环 | vòng lặp mở (open loop) | Câu hỏi hoặc nút thắt cốt truyện chưa khép kín qua nhiều chương (`webnovel-plan`) | Có (Nhóm 2: giá trị mặc định `"持续开放环"` trong `update_master_outline.py:165`) |
| 女主 | nữ chính | Nhân vật nữ trung tâm tuyến tình cảm hoặc đồng hành (`设定集-女主卡.md`) | Có (Nhóm 2: `"无女主"` là cờ điều kiện trong `init_project.py:120`) |
| 男主 | nam chính | Nhân vật nam trung tâm trong truyện nữ tần/ngôn tình (`人设与关系.csv`) | Không |
| 配角 | nhân vật phụ | Nhân vật bổ trợ, tạo tương tác hoặc đẩy tình huống (`人设与关系.csv`) | Không |
| 多主角 | đa nhân vật chính | Cấu trúc truyện từ hai nhân vật chính trở lên (`设定集-主角组.md`) | Có (Nhóm 2: từ khóa điều kiện tạo `主角组.md` trong `init_project.py:115`) |
| 小反派 | tiểu phản diện | Phản diện cấp thấp ở giai đoạn đầu (`设定集-反派设计.md:11`) | Có (Nhóm 2: `init_project.py:584` khớp dòng `\| 小反派`) |
| 中反派 | trung phản diện | Phản diện trung gian giai đoạn giữa truyện (`设定集-反派设计.md:12`) | Có (Nhóm 2: `init_project.py:588` khớp dòng `\| 中反派`) |
| 大反派 | đại phản diện | Trùm phản diện tuyến lớn giai đoạn sau (`设定集-反派设计.md:13`) | Có (Nhóm 2: `init_project.py:592` khớp dòng `\| 大反派`) |
| 镜像对抗 | đối xứng phản chiếu | Thiết kế phản diện có cùng khát vọng/khuyết điểm với nhân vật chính nhưng chọn đường trái ngược (`设定集-主角卡.md`) | Không |
| 行为底线 | giới hạn hành vi | Nguyên tắc đạo đức/hành động nhân vật không vượt qua (`设定集-主角卡.md:15`) | Không |
| 性格缺陷 | khuyết điểm tính cách | Điểm yếu nội tâm khiến nhân vật tự chuốc trả giá (`设定集-主角卡.md:27`) | Có (Nhóm 2: nhãn `- 性格缺陷：` trong `init_project.py:520`) |
| 真正渴望 | khát vọng sâu thẳm | Động lực ẩn sâu thực sự thúc đẩy nhân vật chính (`设定集-主角卡.md:24`) | Có (Nhóm 2: nhãn `- 真正渴望（可能不自知）：` trong `init_project.py:519`) |
| 关系图谱 | đồ thị quan hệ | Mạng lưới liên kết giữa các nhân vật và thế lực (`CharactersPage.jsx:365`) | Có (Nhóm 1: từ khóa `"关系"` / `"图谱"` trong `query_router.py:13`) |
| 实体 | thực thể | Nhân vật, địa điểm, vật phẩm, thế lực, chiêu thức được theo dõi trong `index.db` (`CharactersPage.jsx`) | Có (Nhóm 1 & 2: nhãn `- 关键实体：` / `涉及实体` trong `chapter_outline_loader.py:218-219`) |
| 别名 | biệt danh / tên gọi khác | Danh xưng, ngoại hiệu hoặc cách gọi khác trỏ về cùng một thực thể (`index_entity_mixin.py`) | Có (Nhóm 1 & 3: từ khóa `query_router.py:14`, cột `题材别名`) |
| 角色 | nhân vật | Loại thực thể chỉ con người/nhân vật (`ENTITY_TYPES`) | Có (Nhóm 1 & 4: `ENTITY_TYPES`, `archive_manager.py:154`, `index_projection_writer.py:288`, `CharactersPage.jsx:16`) |
| 地点 | địa điểm | Loại thực thể chỉ vị trí, khu vực địa lý (`ENTITY_TYPES`) | Có (Nhóm 1 & 4: `ENTITY_TYPES`, `CharactersPage.jsx:18`, `query_router.py:15`) |
| 物品 | vật phẩm | Loại thực thể chỉ đồ vật, đạo cụ, bảo vật (`ENTITY_TYPES`) | Có (Nhóm 1: `ENTITY_TYPES`, mặc định `"物品"` tại `index_projection_writer.py:380`) |
| 组织 | tổ chức | Thực thể dạng tổ chức/hội nhóm (`test_entity_delta_metadata.py`) | Có (Nhóm 4: assert `entity["type"] == "组织"` trong `test_entity_delta_metadata.py:66` & `test_projection_schema_compat.py:250`) |
| 招式 | chiêu thức | Loại thực thể chỉ kỹ năng chiến đấu, công pháp (`ENTITY_TYPES`) | Có (Nhóm 1: `ENTITY_TYPES` trong `state_manager.py:110` và `index_manager.py:87`) |
| 不可逆代价 | cái giá bất khả nghịch | Tổn thất không thể hoàn tác khi sử dụng bàn tay vàng (`webnovel-init` Step 4) | Không |
| 宗门 | tông môn | Môn phái tu tiên hoặc võ học (`templates/genres/修仙.md`) | Có (Nhóm 2: nhãn `- 宗门/组织层级：` trong `init_project.py:435`) |
| 散修 | tán tu | Người tu hành tự do, không thuộc tông môn hay thế gia (`templates/genres/修仙.md:43`) | Không |
| 世家 | thế gia | Gia tộc truyền thừa lâu đời nắm giữ tài nguyên và huyết mạch (`templates/genres/修仙.md:45`) | Không |
| 练气 | Luyện Khí | Cảnh giới khởi đầu dẫn khí nhập thể (`templates/genres/修仙.md:63`) | Không |
| 筑基 | Trúc Cơ | Cảnh giới xây dựng đạo cơ sau Luyện Khí (`templates/genres/修仙.md:64`) | Không |
| 金丹 | Kim Đan | Cảnh giới kết thành kim đan (`templates/genres/修仙.md:65`) | Không |
| 元婴 | Nguyên Anh | Cảnh giới toái đan thành anh (`templates/genres/修仙.md:66`) | Không |
| 化神 | Hóa Thần | Cảnh giới lĩnh ngộ pháp tắc, thần thức hóa hình (`templates/genres/修仙.md:67`) | Không |
| 炼虚 | Luyện Hư | Cảnh giới cao cấp sau Hóa Thần (`templates/genres/修仙.md:68`) | Không |
| 合体 | Hợp Thể | Cảnh giới hợp nhất tinh thần và nhục thân (`templates/genres/修仙.md:68`) | Không |
| 大乘 | Đại Thừa | Cảnh giới đỉnh phong trước khi độ kiếp phi thăng (`templates/genres/修仙.md:68`) | Không |
| 渡劫 | Độ Kiếp | Cảnh giới vượt thiên kiếp thành tiên (`templates/genres/修仙.md:68`) | Không |
| 法宝 | pháp bảo | Bảo vật tu luyện hoặc khí cụ có uy lực đặc biệt (`naming-rules.csv`, `CharactersPage.jsx:19`) | Có (Nhóm 1: khóa màu `法宝` trong `TYPE_COLORS` tại `CharactersPage.jsx:19`) |
| 灵石 | linh thạch | Đá chứa linh khí dùng làm tiền tệ và tài nguyên tu luyện (`设定集-世界观.md:49`) | Không |
| 秘境 | bí cảnh | Không gian ẩn giấu chứa cơ duyên, trận pháp và nguy hiểm (`templates/genres/修仙.md:54`) | Không |
| 杀人夺宝 | giết người đoạt bảo | Quy luật tàn khốc trong giới tu tiên tranh đoạt tài nguyên (`templates/genres/修仙.md:39`) | Không |
| 战力崩坏 | vỡ khung sức mạnh | Tình trạng cấp bậc thực lực mất cân bằng hoặc nhảy vọt vô lý (`templates/genres/修仙.md:70`) | Không |
| 微兑现 | vi trả thưởng (micro-payoff) | Thu hoạch nhỏ ngay trong từng chương để giữ nhịp thỏa mãn (`reading-power-taxonomy.md:245`) | Không |
| 危机钩 | móc câu nguy cơ | Kết chương bằng mối đe dọa hoặc hiểm cảnh ập tới (`reading-power-taxonomy.md:19`) | Không |
| 悬念钩 | móc câu huyền nghi | Kết chương bằng khoảng trống thông tin hoặc bí ẩn chưa giải (`reading-power-taxonomy.md:20`) | Không |
| 渴望钩 | móc câu kỳ vọng | Kết chương gợi mở phần thưởng/cơ duyên sắp nhận được (`reading-power-taxonomy.md:21`) | Không |
| 情绪钩 | móc câu cảm xúc | Kết chương kích hoạt cảm xúc mạnh như phẫn nộ, xót xa, rung động (`reading-power-taxonomy.md:25`) | Không |
| 选择钩 | móc câu lựa chọn | Kết chương đẩy nhân vật vào tình thế lưỡng nan phải chọn lựa (`reading-power-taxonomy.md:60`) | Không |
| 钩子强度 | độ mạnh móc câu | Phân cấp mức độ kéo đọc sang chương sau (`weak/medium/strong`) (`PacingPage.jsx:236`) | Có (Nhóm 2 & 4: nhãn `- 钩子强度：` ở `chapter_outline_loader.py:217` & assert `test_context_manager.py:500`) |
| 打脸 | tát mặt ⚠️ Phân vân | Đập tan sự khinh miệt hoặc hống hách của kẻ đối đầu (`cool-points-guide.md:129`) | Không |
| 装逼打脸 | ra vẻ tát mặt ⚠️ Phân vân | Môtíp đối phương khinh thường rồi bị nhân vật chính lộ thực lực đè bẹp (`cool-points-guide.md:15`) | Không |
| 扮猪吃虎 | giả heo ăn thịt hổ ⚠️ Phân vân | Giả vờ yếu thế để kẻ địch chủ quan rồi tung đòn nghiền nát (`cool-points-guide.md:21`) | Không |
| 越级反杀 | vượt cấp phản sát | Đánh bại hoặc tiêu diệt kẻ địch có cảnh giới/thực lực cao hơn (`cool-points-guide.md:27`) | Không |
| 打脸权威 | phản bác quyền uy | Dùng thực lực chứng minh nhận định của giới quyền uy là sai (`cool-points-guide.md:33`) | Không |
| 反派翻车 | phản diện lật xe | Phản diện đang đắc ý thì kế hoạch phá sản, thân bại danh liệt (`cool-points-guide.md:39`) | Không |
| 甜蜜超预期 | ngọt ngào vượt kỳ vọng | Khoảnh khắc tình cảm dịu dàng vượt xa dự đoán ban đầu (`cool-points-guide.md:45`) | Không |
| 迪化误解 | hiểu lầm kiểu Địch Hóa ⚠️ Phân vân | Nhân vật chính làm việc bình thường nhưng kẻ khác tự suy diễn thành cao nhân thâm sâu (`reading-power-taxonomy.md:174`) | Không |
| 身份掉马 | lộ thân phận (rớt mã) | Thân phận ẩn giấu bị vạch trần đúng thời điểm tạo chấn động (`reading-power-taxonomy.md:201`) | Không |
| 压扬比例 | tỷ lệ đè nén / bùng nổ | Tỷ lệ giữa đoạn dồn ép ức chế (áp) và đoạn giải tỏa hả hê (dương) (`cool-points-guide.md:72`) | Không |
| 信息差 | chênh lệch thông tin | Việc độc giả biết điều mà nhân vật trong cảnh chưa biết (`cool-points-guide.md:110`) | Không |
| 过渡章 | chương chuyển tiếp | Chương nhịp vừa để thu hoạch hậu chiến, rải nền cho cao trào mới (`chapter-planning.md:49`) | Không |
| 爽点章 | chương điểm sảng | Chương tập trung tung đòn giải tỏa và thu lợi lớn (`chapter-planning.md:30`) | Không |
| 刀子章 | chương rải dao (chương ngược) | Chương gieo biến cố đau thương, đẩy cảm xúc dâng cao (`chapter-planning.md:67`) | Không |
| 虐点 | điểm ngược ⚠️ Phân vân | Tình tiết gây đau lòng, ức chế hoặc dằn vặt cảm xúc (`爽点与节奏.csv`) | Không |
| 毒点 | độc điểm ⚠️ Phân vân | Yếu tố gây phản cảm khiến độc giả bỏ truyện (`references/csv/*.csv`) | Có (Nhóm 3: tên cột `毒点` và `毒点权重` trong `reference_search.py` & `story_system_engine.py:27`) |
| 黄金三章 | ba chương vàng | Ba chương mở đầu quyết định giữ chân độc giả (`deconstruction-agent.md`) | Có (Nhóm 4: `test_prompt_integrity.py:595` kiểm tra trong `deconstruction-agent.md`) |
| 追读债务 | nợ sức hút đọc tiếp | Khoản nợ hứa hẹn chưa trả cho độc giả được theo dõi qua `chase_debt` (`index-schema.md:73`) | Không |
| 拆书 | phân tích truyện mẫu (tách sách) | Rút trích cấu trúc thành công từ tác phẩm tham khảo (`deconstruction-agent.md`) | Có (Nhóm 4: cụm `"不要默认拆书"` trong `test_prompt_integrity.py:643`) |
| 水词 | từ thừa (câu chữ) ⚠️ Phân vân | Phó từ sáo rỗng hoặc cụm chữ độn làm loãng hành văn (`anti-ai-guide.md`, `polish-guide.md`) | Có (Nhóm 4: từ khóa truy vấn `"去水词对话"` trong `test_reference_search.py:97`) |
| 口癖 | khẩu phích (thói quen nói) | Từ cửa miệng đặc trưng theo tính cách từng nhân vật (`anti-ai-guide.md:43`) | Không |
| 潜台词 | ẩn ý (lời ngầm) | Ý đồ thật ẩn sau câu thoại, không nói toẹt ra ngoài (`anti-ai-guide.md:18`) | Không |
| 安全着陆 | hạ cánh an toàn | Lỗi kết chương giải quyết êm xuôi mọi xung đột khiến mất động lực đọc tiếp (`core-constraints.md:61`) | Không |
| 展示后解释 | phô bày rồi giải thích | Kể hành động xong lại giải thích thừa thãi cảm xúc bên dưới (`anti-ai-guide.md:22`) | Không |
| 情绪标签 | dán nhãn cảm xúc | Viết thẳng "hắn thấy giận" thay vì tả phản ứng sinh lý (`core-constraints.md:58`) | Có (Nhóm 4: `"情绪标签化"` trong `test_reasoning_engine.py:164`) |
| 模板腔 | giọng khuôn mẫu | Văn phong công nghiệp lặp lại cấu trúc liệt kê kiểu AI (`polish-guide.md:14`) | Không |
| 代入感 | cảm giác nhập vai | Mức độ độc giả đồng cảm và đặt mình vào góc nhìn nhân vật chính (`character-design.md`) | Không |
| 洗白 | tẩy trắng | Chuyển hướng làm giảm tội hoặc lý giải nhân vật phản diện (`设定集-反派设计.md:42`) | Không |
| 剧透 | tiết lộ trước (spoil) | Làm lộ kết cục hoặc bí mật quá sớm làm mất bất ngờ (`plot-signal-vs-spoiler.md`) | Không |
| 留白 | khoảng lặng (lưu bạch) | Khoảng trống thông tin/cảm xúc giúp nhịp đọc có điểm thở (`polish-guide.md:57`) | Không |
| 铺垫 | dọn đường (lót nền) | Đoạn dựng bối cảnh, áp lực và manh mối trước khi bùng nổ (`cool-points-guide.md:55`) | Không |
| 反转 | đảo chiều (lật kèo) | Tình huống lật ngược kỳ vọng so với suy đoán trước đó (`cool-points-guide.md:64`) | Không |
| 闪回 | hồi tưởng (flashback) | Cảnh quay ngược dòng thời gian quá khứ có đánh dấu rõ ràng (`webnovel-plan:25`) | Không |
| 写作铁律 | thiết luật viết lách | Bộ nguyên tắc cốt lõi và chống AI nội hóa trong nhiệm vụ viết (`webnovel-write`) | Có (Nhóm 4: `test_prompt_integrity.py:494` kiểm tra `"写作铁律"` hoặc `"Anti-AI"`) |
| 写作任务书 | phiếu nhiệm vụ viết chương | Tài liệu tổng hợp ngữ cảnh và ràng buộc do `context-agent` xuất cho bước viết (`webnovel-write`) | Có (Nhóm 4: `test_prompt_integrity.py:495,547,558-559`) |
| 充分性闸门 | cổng kiểm tra đủ điều kiện | Ngưỡng điều kiện bắt buộc phải vượt qua trước khi init hoặc chốt chương (`webnovel-init`, `webnovel-write`) | Có (Nhóm 4: `test_prompt_integrity.py:433` cắt chuỗi tại `"## 充分性闸门"`, `fast.json:16`) |
| 硬约束 | ràng buộc cứng | Quy tắc tuyệt đối không được vi phạm trong thế giới truyện hoặc quy trình (`creativity-constraints.md`) | Không |
| 写前真源 | nguồn chuẩn trước khi viết ⚠️ Phân vân | Nguồn sự thật ưu tiên trước khi viết (`.story-system/` MASTER/volume/chapter) (`webnovel-query:55`) | Có (Nhóm 4: `fast.json:73` kiểm tra `"写前真源"` trong `webnovel-query/SKILL.md`) |
| 写后真源 | nguồn chuẩn sau khi viết ⚠️ Phân vân | Trạng thái định bản không được sửa của chương đã xuất bản (`chapter_*.commit.json`) (`webnovel-query:65`) | Không |
| 投影层 | tầng chiếu (projection) | Dữ liệu sinh tự động từ commit để tra cứu nhanh (`state.json`, `index.db`) (`webnovel-query:61`) | Không |
| 可信断点 | điểm dừng tin cậy | Trạng thái lưu tiến độ từng bước để viết tiếp khi chạy lại chương (`webnovel-write:297`) | Có (Nhóm 4: `test_prompt_integrity.py:447`) |
| 阻断问题 | vấn đề gây chặn (blocking) | Lỗi nghiêm trọng buộc phải xử lý hoặc xin ý kiến trước khi đi tiếp (`webnovel-review`) | Có (Nhóm 4: `"阻断问题数量"` trong `test_prompt_integrity.py:356`) |
| 未回收 | chưa thu hồi | Trạng thái phục bút còn bỏ ngỏ chưa được giải đáp (`state_validator.py:13`) | Có (Nhóm 1: `FORESHADOWING_STATUS_PENDING`, `extract_chapter_context.py:152`) |
| 已回收 | đã thu hồi ⚠️ Phân vân | Trạng thái phục bút đã được giải quyết trọn vẹn (`state_validator.py:14`) | Có (Nhóm 1 & 4: `FORESHADOWING_STATUS_RESOLVED`, `archive_manager.py:206`, `foreshadowing.js:1`) |
| 核心 | cốt lõi | Mức độ ưu tiên cao nhất của thực thể/phục bút gắn tuyến chính (`state_validator.py:16`) | Có (Nhóm 1 & 4: `FORESHADOWING_TIER_CORE`, `archive_manager.py:160`, `foreshadowing.js:2`) |
| 支线 | tuyến phụ | Mức ưu tiên nhánh phụ của thực thể/phục bút (`state_validator.py:17`) | Có (Nhóm 1: giá trị mặc định `update_state.py:284` và trả về ở `foreshadowing.js:29`) |
| 装饰 | trang trí (phụ trợ) | Mức ưu tiên chi tiết tạo không khí, ít tác động mạch chính (`state_validator.py:18`) | Có (Nhóm 1: mặc định `tier` trong `schemas.py:28`, `index_manager.py:305`, `foreshadowing.js:3`) |
| 重要 | quan trọng | Cấp thực thể phụ quan trọng có ảnh hưởng cục bộ (`state_manager.py:50`) | Có (Nhóm 4: assert `entity["tier"] == "重要"` trong `test_entity_delta_metadata.py:45`) |
| 次要 | thứ yếu | Cấp thực thể ít xuất hiện, đủ điều kiện lưu trữ dài hạn (`archive_manager.py:158`) | Có (Nhóm 1 & 4: `state_validator.py:40`, `test_entity_delta_metadata.py:91`) |
| 超期 | quá hạn | Phục bút đã vượt quá chương mục tiêu thu hồi dự kiến (`foreshadowing.js:46`) | Có (Nhóm 1 & 4: `foreshadowing.js:46`, `"🔴 已超期"` trong `test_status_reporter.py:74`) |
| 紧急 | khẩn cấp | Phục bút sắp chạm hạn phải thu hồi hoặc cần ưu tiên xử lý (`foreshadowing.js:47`) | Có (Nhóm 1: `foreshadowing.js:47`, `extract_chapter_context.py:159`) |
| 活跃 | đang hoạt động | Trạng thái phục bút còn hiệu lực và chưa tới ngưỡng cảnh báo (`foreshadowing.js:49`) | Có (Nhóm 1: `foreshadowing.js:49`) |
| 消歧 | khử nhập nhằng (giải mơ hồ) | Làm rõ khi một tên gọi/chỉ danh trùng nhiều thực thể khác nhau (`data-agent`) | Có (Nhóm 4: `"消歧警告"` trong `test_data_modules.py:368` & `test_state_manager_extra.py:105`) |
| 待人工确认 | chờ xác nhận thủ công | Mục trùng tên chưa chắc chắn cần tác giả quyết định (`disambiguation_pending`) | Có (Nhóm 4: `"需人工确认"` trong `test_data_modules.py:369` & `test_state_manager_extra.py:104`) |
| 总状态 | trạng thái chung | Dòng kết luận mở đầu báo cáo cuối phiên (`user_report.py:829`) | Có (Nhóm 4: `test_prompt_integrity.py:311`, `test_user_report.py:150`) |
| 已完成 | đã hoàn thành | Mức trạng thái khi toàn bộ khâu đều thông qua (`user_report.py:85`) | Có (Nhóm 4: `test_prompt_integrity.py:311,343`, `test_user_report.py:150`) |
| 部分完成 | hoàn thành một phần | Mức trạng thái khi xong bước chính nhưng còn khâu phụ lỗi/bỏ qua (`SKILL.md`) | Có (Nhóm 4: chuỗi trong `"总状态：已完成 / 部分完成 / 需要你处理 / 未完成"`) |
| 需要你处理 | cần bạn xử lý | Mức trạng thái khi có lỗi chặn hoặc điểm cần tác giả chọn (`user_report.py:87`) | Có (Nhóm 4: `test_prompt_integrity.py:311,362`) |
| 未完成 | chưa hoàn thành | Mức trạng thái khi luồng bị ngắt giữa chừng trước khi ra kết quả (`SKILL.md`) | Có (Nhóm 4: chuỗi trong `"总状态：已完成 / 部分完成 / 需要你处理 / 未完成"`) |
| 已自动处理 | đã tự động xử lý | Phân loại vấn đề mà hệ thống đã tự sửa thành công (`user_report.py:848`) | Có (Nhóm 4: `test_prompt_integrity.py:318`, `user_report.py:848`) |
| 建议确认 | đề xuất xác nhận | Phân loại chi tiết không chặn nhưng nên để tác giả xem lại (`user_report.py:849`) | Có (Nhóm 4: `test_prompt_integrity.py:318`, `user_report.py:849`) |
| 必须处理 | bắt buộc xử lý | Phân loại lỗi nghiêm trọng không thể đi tiếp nếu chưa sửa (`user_report.py:850`) | Có (Nhóm 4: `test_prompt_integrity.py:318`, `user_report.py:850`) |
| 只读 | chỉ đọc | Cam kết chỉ truy vấn, tuyệt đối không sửa tệp dự án (`webnovel-query`, `webnovel-dashboard`) | Có (Nhóm 4: `fast.json:71,93,104`, `dashboard/app.py:4` `"仅提供 GET 接口"`) |
| 只读诊断 | chẩn đoán chỉ đọc | Kiểm tra sức khỏe dự án không tự ý sửa đổi dữ liệu (`webnovel-doctor`) | Có (Nhóm 4: `fast.json:104` kiểm tra trong `webnovel-doctor/SKILL.md`) |
| 编号 | mã số (ID) | Cột mã định danh duy nhất có tiền tố của mỗi dòng CSV (`NR-001`...) | Có (Nhóm 1 & 3: khóa dict kết quả & tên cột bắt buộc CSV) |
| 适用技能 | skill áp dụng | Cột liệt kê các skill được phép dùng mục tri thức CSV (`validate_csv.py:30`) | Có (Nhóm 3 & 4: cột đa giá trị bắt buộc CSV, cấm dấu `，`) |
| 分类 | phân loại | Cột nhóm phân mục kiến thức trong CSV (`reference_search.py`) | Có (Nhóm 1 & 3: khóa JSON kết quả & cột bắt buộc CSV) |
| 层级 | tầng phân cấp | Cột phân mức độ hướng dẫn trong CSV hoặc bậc phản diện (`validate_csv.py:31`) | Có (Nhóm 1, 2 & 3: cột bắt buộc CSV, khóa `层级` trong `总纲写回.json`) |
| 提醒 | nhắc nhở | Giá trị tầng CSV dùng để nhắc nhẹ chuẩn chung của mô hình (`validate_csv.py:31`) | Có (Nhóm 3: giá trị hợp lệ của cột `层级` trong CSV) |
| 缺陷补偿 | bù đắp khuyết điểm | Giá trị tầng CSV khắc phục điểm yếu đặc thù của LLM với truyện mạng (`core-constraints.md:8`) | Có (Nhóm 3: giá trị hợp lệ của cột `层级` trong CSV) |
| 知识补充 | bổ sung tri thức | Giá trị tầng CSV cung cấp kỹ thuật/mẫu cụ thể theo thể loại (`validate_csv.py:31`) | Có (Nhóm 3: giá trị hợp lệ của cột `层级` trong CSV) |
| 推理层 | tầng suy luận | Giá trị tầng CSV đặc biệt chỉ dùng cho bảng `裁决规则.csv` (`validate_csv.py:155`) | Có (Nhóm 3 & 4: `validate_csv.py:155`, `test_validate_csv.py:108`) |
| 关键词 | từ khóa | Cột từ khóa trọng số cao phục vụ tìm kiếm BM25 (`reference_search.py:232`) | Có (Nhóm 3: giữ từ khóa Trung + nối thêm tiếng Việt bằng `\|`, cấm `，`) |
| 意图与同义词 | ý định và từ đồng nghĩa | Cột từ đồng nghĩa trọng số cao nhất phục vụ tìm kiếm BM25 (`reference_search.py:231`) | Có (Nhóm 3: giữ từ khóa Trung + nối thêm tiếng Việt bằng `\|`, cấm `，`) |
| 适用题材 | thể loại áp dụng | Cột lọc 15 thể loại chuẩn hoặc `全部` trong CSV (`validate_csv.py:160`) | Có (Nhóm 1, 3 & 4: cột CSV, khóa JSON kết quả `test_reference_search.py:235`) |
| 大模型指令 | chỉ dẫn cho LLM | Cột mệnh lệnh thực thi gắn trực tiếp vào prompt (`reference_search.py`) | Có (Nhóm 1 & 3: khóa JSON kết quả `test_reference_search.py:237`) |
| 核心摘要 | tóm tắt cốt lõi | Cột tóm tắt ngắn gọn xuất ra kết quả tìm kiếm CSV (`test_reference_search.py:248`) | Có (Nhóm 3 & 4: cột bắt buộc CSV; giữ nguyên nội dung dòng `NR-001`) |
| 详细展开 | triển khai chi tiết | Cột giải thích chuyên sâu cách áp dụng mục tri thức CSV (`reference_search.py`) | Có (Nhóm 3: tên cột chuẩn CSV) |
| 题材与调性推理 | suy luận thể loại & tông truyện | Bảng CSV định tuyến thể loại và tông giọng đầu vào cho `story-system` | Có (Nhóm 1, 3 & 4: tên tệp CSV, `story_system_engine.py:165`, `test_reference_search.py:155`) |
| 裁决规则 | quy tắc phán quyết | Bảng CSV phân xử ưu tiên phong cách, điểm sảng và nhịp theo từng thể loại | Có (Nhóm 1, 3 & 4: tên tệp CSV, `story_system_engine.py:397`, `test_reference_search.py:156`) |
| 总览 | Tổng quan | Trang chính hiển thị tiến độ và chỉ số tổng hợp trên Dashboard (`App.jsx:16`) | Không (chỉ là nhãn hiển thị UI React) |
| 角色图鉴 | Từ điển nhân vật | Trang danh sách thực thể và đồ thị quan hệ trên Dashboard (`App.jsx:17`) | Không (chỉ là nhãn hiển thị UI React; cẩn thận giữ bộ lọc `type` gốc) |
| 节奏雷达 | Radar nhịp truyện | Trang biểu đồ độ mạnh móc câu và phân bố Strand (`App.jsx:18`) | Không (nhãn hiển thị UI React) |
| 伏笔追踪 | Theo dõi phục bút | Trang dòng thời gian và bảng trạng thái phục bút (`App.jsx:19`) | Không (nhãn hiển thị UI React) |
| 文档浏览 | Duyệt tài liệu | Trang đọc cây thư mục truyện chỉ đọc trên Dashboard (`App.jsx:20`) | Không (nhãn UI; 3 tên thư mục gốc `正文 / 大纲 / 设定集` giữ nguyên) |
| 系统状态 | Trạng thái hệ thống | Trang theo dõi hợp đồng Story System, commit và RAG (`App.jsx:21`) | Không (nhãn hiển thị UI React) |
| 必须覆盖节点 | nút bắt buộc phải chạm | Các nút cốt truyện tối quan trọng không được bỏ sót trong chương (`webnovel-plan:144`) | Có (Nhóm 1, 2 & 4: `chapter_outline_loader.py:172,212`, `test_prompt_integrity.py:784`) |
| 本章禁区 | vùng cấm của chương | Ràng buộc cứng những điều tuyệt đối không được xảy ra trong chương (`webnovel-plan:144`) | Có (Nhóm 1, 2 & 4: `chapter_outline_loader.py:173,213`, `test_prompt_integrity.py:784`) |
| 章末未闭合问题 | câu hỏi mở cuối chương | Vấn đề treo lại ở cuối chương để móc sang chương sau (`webnovel-plan:144`) | Có (Nhóm 2: khóa `"章末未闭合问题"` trong `chapter_outline_loader.py:214`) |
| 档案 | hồ sơ lưu trữ (dự án truyện) | Chỉ toàn bộ dữ liệu bộ thiết lập, sổ cái và chỉ mục của truyện (`author_glossary.json:126`) | Có (Nhóm 4: `"这本书的档案是否就绪"` trong `test_author_glossary.py:19`) |
| 故事资料 | tư liệu cốt truyện | Chỉ lớp dữ liệu chiếu trong `.webnovel/` (`state.json`, `index.db`, tóm tắt) (`author_glossary.json:71`) | Có (Nhóm 4: `"更新故事资料"`, `"故事资料更新失败"` trong `test_author_glossary.py` & `test_user_report.py`) |
| 中间结果 | kết quả trung gian | Các tệp JSON tạm sinh ra bởi bước thẩm định/trích xuất (`author_glossary.json:31`) | Có (Nhóm 4: `"中间结果格式不完整"` trong `test_error_catalog.py:29`) |
| 必须先改 | bắt buộc sửa trước | Mức kết luận thẩm định khi còn `blocking issue` (`review_author_view.py:60`) | Có (Nhóm 4: `assert view.verdict == "⛔必须先改"` trong `test_review_author_view.py:44`) |
| 建议改 | khuyên nên sửa | Mức kết luận thẩm định khi có gợi ý chất lượng cao không chặn (`review_author_view.py:68`) | Có (Nhóm 4: `assert view.verdict == "⚠️建议改"` trong `test_review_author_view.py:61,91`) |
| 可以继续 | có thể viết tiếp | Mức kết luận thẩm định khi chương đạt chuẩn không lỗi chặn (`review_author_view.py:76`) | Có (Nhóm 4: `assert view.verdict == "✅可以继续"` trong `test_review_author_view.py:72`) |
| 作者视图 | Góc nhìn tác giả | Tiêu đề tóm tắt kết quả thẩm định dành cho người viết (`review_author_view.py:85`) | Có (Nhóm 4: `assert rendered.startswith("## 作者视图")` trong `test_review_author_view.py:90`) |
| 情感线 | tuyến tình cảm | Tuyến phát triển tình cảm (tình yêu, đồng đội, sư đồ) (`strand-weave-pattern.md`) | Có (Nhóm 2: nhãn `- 与主角关系定位...` ở `女主卡.md`, `无女主` ở `init_project.py:120`) |
| 主线 | tuyến chính (Quest) | Tuyến nhiệm vụ trung tâm, thăng cấp, chiến đấu (`strand-weave-pattern.md:17`) | Có (Nhóm 1: `_TIER_CORE_TEXT` gồm `"主线"` trong `state_validator.py:39`) |

---

## Thuật ngữ còn phân vân (cần duyệt tại CHỐT 1)

Danh sách **14 nhóm (19 mục được đánh dấu `⚠️ Phân vân` trong bảng)** cần người dùng xác nhận lựa chọn trước khi bước vào Giai đoạn 1 (dịch hàng loạt):

1. **`爽文` — Đề xuất: `truyện sảng` (Phương án thay thế: `sảng văn`)**
   - *Lý do*: `truyện sảng` thuần Việt, dễ hiểu với cả người đọc mới lẫn tác giả trẻ; `sảng văn` giữ âm Hán Việt ngắn gọn quen thuộc trong giới convert. Khuyên dùng `truyện sảng` khi giải thích và `sảng văn` nếu cần từ ghép gọn trong bảng.

2. **`虐点` — Đề xuất: `điểm ngược` (Phương án thay thế: `chi tiết gây đau lòng / bi kịch`)**
   - *Lý do*: Ngược lại với cặp cố định `爽点 → điểm sảng`, dùng `điểm ngược` tạo sự đối xứng tự nhiên và súc tích trong mọi bảng nhịp truyện (`ngược tâm`, `ngược thân`).

3. **`毒点` — Đề xuất: `độc điểm` (Phương án thay thế: `điểm phản cảm / lỗi gây bỏ truyện`)**
   - *Lý do*: Độc giả truyện convert Việt Nam dùng rất phổ biến từ Hán Việt `độc điểm` (chỉ chi tiết làm mất hứng khiến độc giả bỏ đọc). Có thể chú thích thêm `(điểm phản cảm)` ở lần đầu xuất hiện.

4. **`已回收 / 回收` — Đề xuất: `đã thu hồi / thu phục bút` (Phương án thay thế: `đã giải / khép phục bút`)**
   - *Lý do*: Đi cặp tự nhiên với `cắm phục bút` (`埋设`) và bám sát chữ `收` trong `已回收`. *Lưu ý*: Giá trị trạng thái lưu trong `state.json`/`index.db`/Dashboard vẫn giữ nguyên `"已回收"` theo `PROTECTED.md`.

5. **`打脸` — Đề xuất: `tát mặt` (Phương án thay thế: `vả mặt`)**
   - *Lý do*: `tát mặt` là cách dịch chuẩn lâu năm trên các diễn đàn truyện mạng (Tangthuvien, Truyencv); `vả mặt` cũng phổ biến ở miền Bắc nhưng khẩu ngữ hơn. Cần chốt 1 từ duy nhất để tránh chỗ dùng *tát*, chỗ dùng *vả*.

6. **`装逼打脸` — Đề xuất: `ra vẻ tát mặt` (Phương án thay thế: `khoe mẽ phản đòn / lên mặt tát mặt`)**
   - *Lý do*: Đây là tên một trong 6 chế độ điểm sảng kinh điển của `cool-points-guide.md`. Cần chọn cụm vừa giữ được chất mạng vừa không quá thô trong giao diện hướng dẫn.

7. **`扮猪吃虎` — Đề xuất: `giả heo ăn thịt hổ` (Phương án thay thế: `giả yếu thắng mạnh`)**
   - *Lý do*: Thành ngữ convert kinh điển quen tai với mọi độc giả truyện mạng Việt Nam, diễn đạt sinh động hơn nhiều so với cách nói trừu tượng.

8. **`系统流` (và các từ kết thúc bằng `-流`) — Đề xuất: `dòng hệ thống` (Phương án thay thế: `lưu phái hệ thống / hệ thống lưu`)**
   - *Lý do*: Dùng chữ `dòng ...` (*dòng hệ thống*, *dòng vô hạn*, *dòng điền văn*) tự nhiên hơn âm Hán Việt `lưu` (*hệ thống lưu*) khi đứng trong câu văn tiếng Việt. Riêng các biệt danh như `凡人流 / 苟道流` có thể mở ngoặc ghi chú gốc.

9. **`古言 / 现言` — Đề xuất: `ngôn tình cổ đại (cổ ngôn)` / `ngôn tình hiện đại (hiện ngôn)` (Phương án thay thế: viết gọn `cổ ngôn` / `hiện ngôn`)**
   - *Lý do*: Nhìn `cổ ngôn` / `hiện ngôn` có thể hơi lạ với người ít đọc bản dịch thô, nhưng viết đầy đủ `ngôn tình cổ đại` lại dài khi đưa vào bảng hẹp. Đề xuất dùng tên đầy đủ ở lần đầu + bảng tiêu chuẩn, dùng gọn hơn ở nhãn ngắn.

10. **`青春甜宠 / 狗血言情 / 替身文 / 追妻火葬场` — Đề xuất: `ngọt sủng thanh xuân` / `ngôn tình cẩu huyết` / `truyện thế thân` / `truy thê hỏa táng tràng` (Phương án thay thế: diễn giải thuần Việt `ngôn tình bi kịch éo le`, `hối hận đuổi theo vợ cũ`)**
    - *Lý do*: Bốn khái niệm này là tiếng lóng đặc trưng của giới ngôn tình/convert; diễn giải thuần Việt dài dòng mất sắc thái, nhưng giữ nguyên Hán Việt như `truy thê hỏa táng tràng` có thể cần thêm chú thích ngắn gọn lần đầu cho người mới.

11. **`水词` — Đề xuất: `từ thừa (câu chữ)` (Phương án thay thế: `chữ độn / lời sáo rỗng`)**
    - *Lý do*: Trong `anti-ai-guide.md` và `写作技法.csv` (`去水词对话`), `水词` chỉ các phụ từ rỗng nghĩa làm loãng thoại và nhịp văn; `từ thừa` dễ hiểu, tự nhiên khi viết hướng dẫn biên tập.

12. **`节拍表` — Đề xuất: `bảng tiết tấu (beat sheet)` (Phương án thay thế: `bảng nhịp cảnh / bảng nhịp quyển`)**
    - *Lý do*: Gắn thêm `(beat sheet)` giúp tác giả hiểu đúng khái niệm cấu trúc kịch bản phương Tây mà template này đang áp dụng (`Opening Promise`, `Catalyst`, `All Is Lost`).

13. **`写前真源 / 写后真源` — Đề xuất: `nguồn chuẩn trước khi viết / nguồn chuẩn sau khi viết` (Phương án thay thế: `nguồn sự thật trước/sau khi viết`)**
    - *Lý do*: `nguồn chuẩn` tự nhiên hơn dịch word-by-word `nguồn sự thật` (dễ hiểu nhầm nghĩa triết lý), lại thể hiện đúng tính bất khả xâm phạm của lớp `.story-system/`.

14. **`迪化误解` — Đề xuất: `hiểu lầm kiểu Địch Hóa` (Phương án thay thế: `tự suy diễn thần thánh hóa`)**
    - *Lý do*: Nguồn gốc từ nhân vật Địch Hóa (truyện *Ta Thật Không Phải Cao Nhân Tuyệt Thế*), rất quen thuộc với người đọc truyện mạng Trung Quốc; tuy nhiên tác giả không đọc mảng hài nhẹ có thể cần chú thích mở ngoặc `(tự suy diễn thần thánh hóa)`.
