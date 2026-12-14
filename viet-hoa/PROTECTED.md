# Danh sách chuỗi & cấu trúc được bảo vệ (PROTECTED) — Việt hóa Mức 1

Tài liệu này tổng hợp toàn bộ chuỗi tiếng Trung, tên tệp, khóa dữ liệu, giá trị enum, biểu thức chính quy (regex), nhãn template và chuỗi khớp kiểm thử mà mã nguồn hoặc kiểm thử tự động phụ thuộc trực tiếp trong `webnovel-writer`.

> [!CAUTION]
> Khi Việt hóa Mức 1 (chỉ dịch bề mặt giao diện/tài liệu/prompt/thông báo, **không sửa logic Python/JS và không phá kiểm thử tự động**), mọi mục được đánh dấu **Bắt buộc giữ nguyên** trong tài liệu này đều **không được dịch thay thế**. Với các mục **Giữ song ngữ / Bổ sung**, chỉ được thêm tiếng Việt sau dấu `|` hoặc trong ngoặc mô tả theo đúng quy tắc từng nhóm.

## Tóm tắt nhanh phạm vi bảo vệ

| Nhóm | Nội dung chính | Số mục đã ghi nhận |
|---|---|---|
| **Nhóm 1** | Đường dẫn, tên tệp/thư mục, khóa JSON/dict, cột, enum, regex, so khớp chuỗi, SQLite/`state.json`, CLI, agent/tool/frontmatter, README/metadata | 37 mục trên 8 phân nhóm (1.1–1.8) |
| **Nhóm 2** | Cặp nhãn/tiêu đề/bảng giữa `templates/output/*.md` và `scripts/` (+ schema/runtime phụ thuộc) | 25 cặp trực tiếp + 6 tệp template bổ sung |
| **Nhóm 3** | 9 bảng `references/csv/*.csv` + `references/taxonomy/genre-index.csv` (mã hóa, số dòng, tiêu đề, enum, quy tắc BM25 `\|`, cấm script hàng loạt) | 10 tệp CSV + 2 bộ tiêu đề + 5 quy tắc |
| **Nhóm 4** | Kiểm thử khớp nguyên văn chuỗi tiếng Trung (`test_prompt_integrity.py`, `run_behavior_evals.py`, `fast.json`, unit/CLI tests) | 51 mục kiểm thử (22 nhóm `test_prompt_integrity`, 10 eval hành vi, 19 nhóm test đơn vị/CLI) |
| **Top 10 rủi ro** | 10 bẫy kỹ thuật dễ làm gãy hệ thống nhất khi Việt hóa Mức 1 | 10 rủi ro xếp hạng kèm cách phòng tránh |

---

## Nhóm 1: Đường dẫn, tên tệp, khóa, enum, regex và biến cấu trúc

### 1.1. Tên thư mục và đường dẫn tệp tiếng Trung mà code đọc/ghi

1. **Thư mục gốc dự án truyện**:
   - `正文/`, `设定集/`, `大纲/` → `webnovel-writer/scripts/data_modules/config.py:117,121,125`; `webnovel-writer/scripts/backup_manager.py:201`; `webnovel-writer/dashboard/app.py:831,846-848` (khóa cứng 3 thư mục được phép duyệt trong Dashboard, trả `403` nếu ngoài danh sách này).
   - `审查报告/` → `webnovel-writer/scripts/data_modules/project_phase.py:53` (kiểm tra tổng quát cấu trúc), `webnovel-writer/skills/webnovel-write/SKILL.md:158` & `webnovel-writer/skills/webnovel-review/SKILL.md:100` (truyền qua `--report-file "审查报告/第{chapter_num}章审查报告.md"`).
   - Quét placeholder giới hạn trong `("大纲", "设定集")` và kiểm tra tiền tố `rel.startswith("大纲/")` → `webnovel-writer/scripts/data_modules/placeholder_scanner.py:36,45`.
2. **Định dạng đường dẫn tệp chương (`正文/`)**:
   - Legacy phẳng: `正文/第{chapter_num:04d}章.md` và theo quyển: `正文/第{volume_num}卷/第{chapter_num:03d}章-{title}.md` (hoặc `第{chapter_num}章*.md` / `第{02d|03d|04d}章*.md`) → `webnovel-writer/scripts/chapter_paths.py:6-7,64-67,105-106,114-130`; `webnovel-writer/scripts/status_reporter.py:133,349-350`.
3. **Tên tệp cố định trong `大纲/` và `设定集/`**:
   - `大纲/总纲.md` → `webnovel-writer/scripts/init_project.py:605`, `webnovel-writer/scripts/update_master_outline.py:253-255`, `webnovel-writer/scripts/data_modules/project_phase.py:62`.
   - `大纲/第{volume_num}卷-详细大纲.md` (và các biến thể khoảng trắng `- 详细大纲.md`, ` 详细大纲.md`), `大纲/第{volume}卷-节拍表.md`, `大纲/第{volume}卷-时间线.md`, `大纲/第{volume}卷-总纲写回.json` → `webnovel-writer/scripts/chapter_outline_loader.py:94-96`; `webnovel-writer/scripts/update_master_outline.py:14-17,57,283`; `webnovel-writer/scripts/data_modules/project_phase.py:378`.
   - `设定集/世界观.md`, `设定集/力量体系.md`, `设定集/主角卡.md`, `设定集/女主卡.md`, `设定集/主角组.md`, `设定集/反派设计.md` → `webnovel-writer/scripts/init_project.py:448,484,524,537,558,598`; `webnovel-writer/scripts/data_modules/project_phase.py:58-61`.
   - `设定集/风格契约.md` và pattern `*风格契约*.md`, đồng thời tìm theo tên `世界观`, `力量体系`, `风格契约` → `webnovel-writer/scripts/data_modules/context_manager.py:223-225`; `webnovel-writer/scripts/data_modules/memory_contract_adapter.py:327-329`.
4. **Đường dẫn tham chiếu và mẫu đầu ra/thể loại**:
   - `templates/output/设定集-世界观.md`, `设定集-力量体系.md`, `设定集-主角卡.md`, `设定集-女主卡.md`, `设定集-主角组.md`, `大纲-总纲.md`, `设定集-反派设计.md` → `webnovel-writer/scripts/init_project.py:391-397`.
   - 37 tên tệp mẫu thể loại trong `webnovel-writer/templates/genres/*.md` (như `修仙.md`, `克苏鲁.md`, `规则怪谈.md`, `都市异能.md`...) → kiểm tra khớp 1-1 với cột `template_file` trong `references/taxonomy/genre-index.csv` tại `webnovel-writer/scripts/validate_csv.py:61-80`.
   - 9 tên tệp CSV trong `webnovel-writer/references/csv/`: `命名规则.csv`, `场景写法.csv`, `写作技法.csv`, `桥段套路.csv`, `爽点与节奏.csv`, `人设与关系.csv`, `金手指与设定.csv`, `题材与调性推理.csv`, `裁决规则.csv` → `webnovel-writer/scripts/reference_search.py:131-223`.
   - `.claude/references/genre-profiles.md` và `.claude/references/reading-power-taxonomy.md` → `webnovel-writer/scripts/data_modules/context_manager.py:337-338`; `webnovel-writer/scripts/data_modules/memory_contract_adapter.py:246`.
   - `references/author_glossary.json` và `references/author_error_catalog.json` → `webnovel-writer/scripts/data_modules/author_glossary.py:30`; `webnovel-writer/scripts/data_modules/error_catalog.py:51`.

### 1.2. Khóa JSON / dict / cột kết quả bắt buộc giữ nguyên tiếng Trung

1. **Khóa JSON kết quả của `reference_search.py`**:
   - Tên cột đầu ra / tra cứu trong `CSV_CONFIG`: `"编号"`, `"适用技能"`, `"分类"`, `"层级"`, `"关键词"`, `"意图与同义词"`, `"适用题材"`, `"大模型指令"`, `"核心摘要"`, `"详细展开"`, `"毒点"`, `"命名对象"`, `"模式名称"`, `"技法名称"`, `"桥段名称"`, `"节奏类型"`, `"人设类型"`, `"设定类型"`, `"题材/流派"`, `"题材别名"`, `"核心调性"`, `"推荐基础检索表"`, `"推荐动态检索表"`, `"题材"`, `"风格优先级"`, `"爽点优先级"`, `"节奏默认策略"`, `"毒点权重"`, `"冲突裁决"`, `"contract注入层"`, `"反模式"` → `webnovel-writer/scripts/reference_search.py:131-223,230-235`; `webnovel-writer/scripts/data_modules/story_system_engine.py:27,216,218,221`.
   - Trường JSON trả về mỗi kết quả tìm kiếm: `"编号"`, `"表"`, `"分类"`, `"层级"`, `"适用题材"`, `"内容摘要"`, `"大模型指令"` → kiểm thử trực tiếp tại `webnovel-writer/scripts/tests/test_reference_search.py:231-237`.
2. **Khóa JSON trong `大纲/第N卷-总纲写回.json`**:
   - Chấp nhận khóa dự phòng tiếng Trung bên cạnh khóa tiếng Anh: `"卷号"`, `"卷名"`, `"核心冲突"`, `"卷末高潮"`, `"章节范围"`, `"伏笔内容"`, `"埋设章"`, `"回收章"`, `"层级"` và mức mặc định `"伏笔"`, `"持续开放环"` → `webnovel-writer/scripts/update_master_outline.py:90,98-100,110,164-165,175,181-183`.
3. **Khóa cấu trúc bảng đọc lại trong `chapter_outline_loader.py`**:
   - `_PLOT_SECTION_FIELD_MAP`: `"cbn"`, `"cpns"`, `"cen"`, `"必须覆盖节点"`, `"本章禁区"` → `webnovel-writer/scripts/chapter_outline_loader.py:168-174`.
   - `_DIRECTIVE_FIELD_MAP`: `"目标"`, `"本章目标"`, `"章目标"`, `"阻力"`, `"障碍"`, `"代价"`, `"时间锚点"`, `"时间"`, `"章内跨度"`, `"章节跨度"`, `"倒计时状态"`, `"倒计时"`, `"cbn"`, `"cpns"`, `"cen"`, `"必须覆盖节点"`, `"本章禁区"`, `"章末未闭合问题"`, `"章末问题"`, `"钩子类型"`, `"钩子强度"`, `"关键实体"`, `"涉及实体"`, `"strand"`, `"反派层级"` → `webnovel-writer/scripts/chapter_outline_loader.py:196-222`.
4. **Schema cố định của `author_glossary.json` & `author_error_catalog.json`**:
   - `SCHEMA_VERSION = "webnovel-author-glossary/v1"` (`author_glossary.py:12`), các khóa `"schema_version"`, `"terms"`, `"technical"`, `"author"`, `"explanation"` (`author_glossary.py:40-48`).
   - Các cặp `"author"` và `"title"` tiếng Trung trong `references/author_glossary.json:6-141` và `references/author_error_catalog.json:5-119` bị kiểm thử nguyên văn bởi `test_author_glossary.py`, `test_error_catalog.py`, `test_user_report.py`.

### 1.3. Giá trị enum tiếng Trung & song ngữ trong Backend và Frontend Dashboard

1. **15 thể loại chuẩn (`GENRE_CANONICAL`) + `"全部"`**:
   - `{"都市", "玄幻", "仙侠", "奇幻", "科幻", "历史", "悬疑", "游戏", "古言", "现言", "幻言", "年代", "种田", "快穿", "衍生"}` và nhãn tổng hợp `"全部"` → `webnovel-writer/scripts/genre_taxonomy.py:22-26,105`; `webnovel-writer/scripts/validate_csv.py:87`; `webnovel-writer/scripts/data_modules/story_system_engine.py:199-215,324`.
   - Alias ánh xạ sang profile tiếng Anh trong `GENRE_ALIAS_MAP`: `"修仙"`, `"修仙/玄幻"`, `"玄幻"`, `"爽文/系统流"`, `"高武"`, `"西幻"`, `"都市异能"`, `"都市脑洞"`, `"都市日常"`, `"狗血言情"`, `"古言"`, `"青春甜宠"`, `"替身文"`, `"规则怪谈"`, `"悬疑脑洞"`, `"悬疑灵异"`, `"知乎短篇"`, `"电竞"`, `"直播文"`, `"克苏鲁"` → `webnovel-writer/scripts/data_modules/genre_aliases.py:15-34`.
   - Khóa trích xuất heading trong `references/genre-profiles.md`: `extract_genre_section` kiểm tra `target in normalized` trên dòng `## ` / `### ` (`webnovel-writer/scripts/data_modules/genre_profile_builder.py:53-66`). Do đó các mã trong ngoặc như `(shuangwen)`, `(xianxia)`, `(romance)`, `(mystery)`, `(rules-mystery)`, `(urban-power)`, `(zhihu-short)`, `(substitute)`, `(esports)`, `(livestream)`, `(cosmic-horror)`, `(history-travel)`, `(game-lit)` tại `references/genre-profiles.md:74-607` và cả tên tiếng Trung đi kèm đều phải giữ khớp khi gọi từ `ContextManager` hoặc `MemoryContractAdapter` (`memory_contract_adapter.py:227-249`).
   - Ràng buộc **bắt buộc tiếng Trung** cho tham số thể loại đầu vào: `init_project.py:41-50` và `story_system_engine.py:34,52` dùng `_ASCII_LETTER_RE = re.compile(r"[A-Za-z]")` — nếu truyền bất kỳ chữ cái Latinh nào (tiếng Việt có/không dấu dạng Latinh hay tiếng Anh như `"xianxia"`), lệnh `init` hoặc `story-system` sẽ **từ chối ngay lập tức**.
2. **Loại thực thể (`ENTITY_TYPES`) & phân tầng (`tier`)**:
   - `ENTITY_TYPES = ["角色", "地点", "物品", "势力", "招式"]` và chú thích trường `tier`: `"核心"`, `"重要"`, `"次要"`, `"装饰"` → `webnovel-writer/scripts/data_modules/state_manager.py:49-50,110`; `webnovel-writer/scripts/data_modules/index_manager.py:87-89,305,680-691,772`; `webnovel-writer/scripts/data_modules/schemas.py:28` (`tier: str = "装饰"`).
   - So sánh logic nội bộ phụ thuộc giá trị `"角色"`, `"物品"`, `"主角"`, `"核心"`:
     * `archive_manager.py:154,160` gọi `get_entities_by_type("角色")` và bỏ qua nếu `tier == "核心"`.
     * `state_projection_writer.py:221,249` nhận diện nhân vật chính nếu `tier == "主角"`.
     * `index_projection_writer.py:288,380` xử lý mặc định `"角色"` cho xuất hiện và gán type mặc định `"物品"`.
     * `memory_contract_adapter.py:352` lấy mặc định `tier = entity.get("tier", "核心")`.
     * `query_router.py:36` liệt kê stopword `"角色"` cùng bộ từ khóa ý định.
3. **Trạng thái phục bút & mức ưu tiên (`state_validator.py`, `update_state.py`, `archive_manager.py`)**:
   - `FORESHADOWING_STATUS_PENDING = "未回收"`, `FORESHADOWING_STATUS_RESOLVED = "已回收"`, `FORESHADOWING_TIER_CORE = "核心"`, `FORESHADOWING_TIER_SUB = "支线"`, `FORESHADOWING_TIER_DECOR = "装饰"` → `state_validator.py:13-18`.
   - Tập so sánh: `_PENDING_STATUS_TEXT = {"未回收", "待回收", "进行中", "未解决", "pending", "active"}`; `_RESOLVED_STATUS_TEXT = {"已回收", "已完成", "已解决", "完成", "resolved", "done", "complete"}`; `_TIER_CORE_TEXT = {"核心", "主线", "core", "main"}`; `_TIER_DECOR_TEXT = {"装饰", "次要", "decor", "decoration"}` → `state_validator.py:36-40`; `extract_chapter_context.py:152`; `update_state.py:257,284,296`; `archive_manager.py:206`.
4. **Cực tính quan hệ & loại cảnh (`index_entity_mixin.py`, `style_sampler.py`)**:
   - Suy luận cực tính quan hệ: `positive_keywords = ("盟友", "友好", "师徒", "同伴", "亲", "爱", "合作")` và `negative_keywords = ("敌", "仇", "恨", "对立", "冲突", "背叛", "追杀")` → `index_entity_mixin.py:591-592`.
   - `SceneType` Enum: `BATTLE = "战斗"`, `DIALOGUE = "对话"`, `DESCRIPTION = "描写"`, `EMOTION = "情感"` và danh sách từ khóa suy luận từ đại cương/nội dung → `style_sampler.py:26-32,213-214,236-243,277-283`.
5. **Enum tiếng Trung trong Frontend Dashboard (`dashboard/frontend/src/`)**:
   - `lib/foreshadowing.js:1-3,27-34,46-49`: `RESOLVED_STATUS = new Set(['已回收', '已完成', '已解决', 'resolved', 'done', 'complete'])`, `CORE_TIER = new Set(['核心', 'core', 'main'])`, `DECOR_TIER = new Set(['装饰', 'decor', 'decoration'])`; hàm `normalizeTier` trả `'核心' | '装饰' | '支线'`; `tierWeight` so sánh `tier === '核心'`, `tier === '装饰'`; `urgencyText` trả `'超期' | '紧急' | '已回收' | '活跃'`. *(Lưu ý: `ForeshadowingPage.jsx:250-253` cũng so sánh `row.urgencyText === 'resolved'` hoặc hiển thị `row.statusText`)*
   - `pages/CharactersPage.jsx:16-33,331`: `TYPE_COLORS` dùng khóa `角色`, `势力`, `地点`, `法宝`; `CATEGORY_NAMES = ['角色', '势力', '地点', '其他']`; `resolveCategory` so khớp `type === '角色'`, `type === '势力'`, `type === '地点'`. Lưu ý `entities.filter(entity => entity.type === typeFilter)` (`:331`) lọc trực tiếp theo giá trị `entities.type` đọc từ `index.db`. Nếu đổi nhãn lọc UI ở `CharactersPage.jsx` mà vẫn giữ giá trị `type` tiếng Trung từ SQLite, cần tách rõ `value` (giữ `'角色'`/`'势力'`/`'地点'`) và `label` hiển thị (chỉ nếu sửa code — nhưng ở **Mức 1 không sửa logic JS** thì giữ `value`/`CATEGORY_NAMES` hoặc kiểm tra trước khi build `dist/`).

### 1.4. Biểu thức chính quy (Regex) và chuỗi phân tích văn bản

- `init_project.py:41` & `story_system_engine.py:34`: `_ASCII_LETTER_RE = re.compile(r"[A-Za-z]")` (cấm ký tự Latinh trong đầu vào `genre`).
- `story_system_engine.py:33`: `_PLACEHOLDER_QUERY_RE = re.compile(r"^\s*(\{[^{}]*章纲目标[^{}]*\}|第\s*\d+\s*章\s*章纲目标)\s*$")`.
- `chapter_paths.py:19-21`: `_CHAPTER_NUM_RE = re.compile(r"第(?P<num>\d+)章")`, `_OUTLINE_HEADING_RE = re.compile(r"^#{1,6}\s*第\s*(?P<num>\d+)\s*章[：:]\s*(?P<title>.+?)\s*$")`, `_SPLIT_OUTLINE_FILENAME_RE = re.compile(r"^第0*(?P<num>\d+)章[-—_ ]+(?P<title>.+?)\.md$")`.
- `chapter_outline_loader.py:103-104,177,289`: regex khớp `### 第\s*{chapter_num}\s*章[：:]` và `_CHAPTER_HEADING_RE = re.compile(r"^(#{1,6})\s*第\s*([0-9零〇一二两三四五六七八九十]+)\s*章\b.*$", re.MULTILINE)`.
- `extract_chapter_context.py:78,96,100`: `r"##\s*剧情摘要\s*\r?\n..."`, `r"##\s*本章摘要\s*\r?\n..."`, `r"##\s*本章统计\s*\r?\n..."`; và `summary_projection_writer.py:18-19`: kiểm tra `"## 剧情摘要" not in summary_text`.
- `placeholder_scanner.py:13-15`: `re.compile(r"\[待[^\]]*\]")`, `re.compile(r"（暂名）|\(暂名\)|（待补充）|\(待补充\)")`, `re.compile(r"\{占位\}|<占位>")`.
- `archive_manager.py:274`: `re.search(r"第(\d+)[-–—](\d+)章", report)` (tìm phạm vi chương của báo cáo thẩm định).
- `query_router.py:13-42,28,52,60`: từ khóa ý định (`关系/图谱/时间线/谁和谁/敌对/盟友/人物/角色/谁/身份/别名/地点/场景/哪里/位置/设定/规则/体系/世界观/剧情/发生/事件/经过`), `re.findall(r"[\u4e00-\u9fff]{2,6}", query)` và regex phạm vi `第?\s*(\d+)\s*[-~到]\s*(\d+)\s*章` / `第?\s*(\d+)\s*章`.
- `reference_search.py:229,248-249`: `_TOKEN_SPLIT_RE = re.compile(r"[\s|,，、/；;：:（）()【】\[\]<>《》""\"'''!?！？。…]+")` và lọc bỏ token ASCII độ dài 1 (`len(token) == 1 and token.isascii()`).

### 1.5. Dữ liệu lưu trữ trong `state.json`, SQLite (`index.db`) và `.story-system/`

- Các tên khóa JSON cốt lõi trong `.webnovel/state.json`: `project_info` (`title`, `genre`, `genre_label`, `genre_tags`), `progress` (`current_chapter`, `total_words`, `volumes_planned`, `chapter_status`), `protagonist_state` (`power`, `location`, `golden_finger`), `relationships`, `world_settings`, `review_checkpoints`, `strand_tracker` (`last_quest_chapter`, `last_fire_chapter`, `last_constellation_chapter`, `current_dominant`, `chapters_since_switch`, `history`), `plot_threads` (`foreshadowing`), `disambiguation_warnings`, `disambiguation_pending`, `chapter_meta` → `templates/output/state-schema.md:8-70`; `init_project.py:133-144`.
- Trạng thái chương: `CHAPTER_STATUS_ORDER = ["chapter_drafted", "chapter_reviewed", "chapter_committed"]`, `REJECTED_CHAPTER_STATUS = "chapter_rejected"` → `state_manager.py:113-114`; `evals/fixtures/behavior/...` & `run_behavior_evals.py:207`.
- Các bảng trong `.webnovel/index.db`: `chapters`, `scenes`, `appearances`, `entities`, `aliases`, `state_changes`, `relationships`, `override_contracts`, `chase_debt`, `debt_events`, `chapter_reading_power`, `invalid_facts`, `review_metrics`, `rag_query_log`, `tool_call_stats`, `writing_checklist_scores` → `templates/output/index-schema.md:11-82`; `index_manager.py:255-618`.
- Thư mục `.story-system/` và tệp bảo vệ ghi trực tiếp bởi hook: `.story-system/MASTER_SETTING.json`, `.story-system/anti_patterns.json`, `.story-system/volumes/volume_{NNN}.json`, `.story-system/chapters/chapter_{NNN}.json`, `.story-system/reviews/chapter_{NNN}.review.json`, `.story-system/commits/chapter_{NNN}.commit.json`, `.story-system/events/chapter_{NNN}.events.json` → `story_contracts.py:32-75`; `hooks/guard_runtime_write.py:17-22` (`PROTECTED_SUFFIXES`).

### 1.6. Tên lệnh CLI và cờ (`webnovel.py`)

- Danh sách subcommand đã đăng ký trong `scripts/data_modules/webnovel.py:424-591` và bị khóa cứng bởi `test_prompt_integrity.py:52-60` (`REGISTERED_CLI_SUBCOMMANDS`):
  `where`, `preflight`, `project-status`, `doctor`, `write-gate`, `projections` (`retry`, `replay`), `user-report`, `run-ledger` (`record-write-step`, `write-resume`), `run-log`, `use`, `index`, `state`, `rag`, `style`, `entity`, `context`, `memory`, `migrate`, `status`, `update-state`, `backup`, `archive`, `init`, `extract-context`, `memory-contract`, `project-memory`, `review-pipeline`, `placeholder-scan`, `master-outline-sync`, `story-system`, `story-events`, `knowledge` (`query-entity-state`, `query-relationships`).
- Các cờ bắt buộc trong prompt mà `test_prompt_integrity.py:690-792` và `fast.json` kiểm tra: `--project-root`, `--persist`, `--emit-runtime-contracts`, `--chapter`, `--stage prewrite/precommit/postcommit`, `--save-metrics`, `--format`, `projections retry --chapter {chapter_num}`, `git ... diff --name-status`, `git ... diff --check`.
- Lưu ý: lệnh cấm xuất hiện `state set-chapter-status`, `state process-chapter`, `git add .` trong `SKILL.md` và `agents/*.md` (`test_prompt_integrity.py:467,474,568,578`).

### 1.7. Tên Agent, Skill, Tool và trường Frontmatter

- **4 subagent đăng ký** (giữ nguyên tên gọi và tiền tố `webnovel-writer:` khi gọi qua công cụ `Agent`):
  * `webnovel-writer:context-agent` (`agents/context-agent.md:2`) — `tools: Read, Grep, Bash` (`:4`)
  * `webnovel-writer:data-agent` (`agents/data-agent.md:2`) — `tools: Read, Write, Bash` (`:4`, **subagent duy nhất được giữ `Write`**, bị kiểm tra bởi `test_prompt_integrity.py:809-815` và `run_behavior_evals.py:164`)
  * `webnovel-writer:deconstruction-agent` (`agents/deconstruction-agent.md:2`) — `tools: Read, Grep, Bash` (`:4`)
  * `webnovel-writer:reviewer` (`agents/reviewer.md:2`) — `tools: Read, Grep, Bash` (`:4`, **cấm giữ `Write`**, bị kiểm tra bởi `run_behavior_evals.py:162`)
- **8 Skill `name` trong YAML frontmatter** (`skills/*/SKILL.md:2`):
  `webnovel-dashboard`, `webnovel-doctor`, `webnovel-init`, `webnovel-learn`, `webnovel-plan`, `webnovel-query`, `webnovel-review`, `webnovel-write`.
- **Tên tool trong `allowed-tools` / nội dung prompt**: giữ nguyên `Read`, `Write`, `Edit`, `Grep`, `Bash`, `Agent`, `AskUserQuestion`, `WebSearch`, `WebFetch`. Cấm dùng tên cũ `Task` (`test_prompt_integrity.py:283-290`) và cấm khối giả `subagent_type:` (`test_prompt_integrity.py:301,640`).
- **Biến môi trường và thư mục**: `${CLAUDE_PLUGIN_ROOT}`, `${CLAUDE_PROJECT_DIR}`, `${WORKSPACE_ROOT}`, `${SCRIPTS_DIR}`, `${SKILL_ROOT}`, `${PROJECT_ROOT}`, `${CHAPTER_GOAL}` (`test_prompt_integrity.py:708`).

### 1.8. Metadata đóng gói, README, Release Notes & Dashboard App

- `.claude-plugin/marketplace.json:12` & `webnovel-writer/.claude-plugin/plugin.json:2`: giữ nguyên `"name": "webnovel-writer"`, `"version": "6.2.1"`, `"source": "./webnovel-writer"`. Chỉ được dịch giá trị `"description"` nếu muốn (cấm để trống, kiểm tra tại `validate_plugin_package.py:108-109`).
- `README.md:8,379-381` (ở thư mục gốc repo): `validate_plugin_package.py:154-155` gọi `sync_plugin_version.py:16-21,71-106`, bắt buộc tồn tại:
  * Huy hiệu `badge/version-6.2.1-brightgreen.svg` (`README.md:8`)
  * Tiêu đề bảng chính xác `| 版本 | 说明 |` hoặc `| 版本 | 主要变化 |` (`README.md:379`) và dòng phân cách tương ứng (`README.md:380`)
  * Đúng 1 dòng có đánh dấu ` (当前)`: `| **v6.2.1 (当前)** | ... |` (`README.md:381`). **Nếu dịch chữ `版本`, `主要变化` hoặc `(当前)` trong `README.md`, `validate_plugin_package.py` sẽ báo lỗi ngay.**
- `releases/vX.Y.Z.md` & `CHANGELOG.md` (nếu chỉnh sửa/kiểm tra phát hành): `validate_release_notes.py:17-24` bắt buộc 5 tiêu đề `## 发版范围`, `## 给作者看的变化`, `## 是否需要改旧项目`, `## 给维护者`, `## 验证` và phải chứa ít nhất 1 từ trong `AUTHOR_WORDS = ("作者", "写章", "网文", "故事", "正文")`.
- `webnovel-writer/dashboard/app.py:4`: docstring `仅提供 GET 接口` và `allow_methods=["GET"]` bị kiểm tra bởi `scripts/run_behavior_evals.py:221-224` (nếu dịch mất cụm `仅提供 GET 接口` mà câu tiếng Anh không đạt điều kiện hoặc thêm decorator `@app.post/put/delete/patch`, eval `dashboard_read_only` sẽ fail).

---

## Nhóm 2: Cặp nhãn/tiêu đề/placeholder giữa `templates/output/*.md` và `scripts/`

Qua rà soát toàn bộ **13 tệp** trong `webnovel-writer/templates/output/` đối chiếu với `webnovel-writer/scripts/`:

### 2.1. Các cặp template ↔ script có khớp chuỗi hoặc thay thế dòng trực tiếp (25 cặp — BẮT BUỘC GIỮ NGUYÊN)

Cơ chế chính trong `scripts/init_project.py:83-96` (`_apply_label_replacements`) tìm từng dòng bắt đầu bằng tiền tố chính xác `"- {label}："` (lưu ý cả dấu gạch đầu dòng `- ` và dấu hai chấm toàn chiều rộng tiếng Trung `：`). Nếu dịch nhãn hoặc đổi `：` sang `:`, dữ liệu khởi tạo từ CLI **sẽ không được điền vào tệp thiết lập**.

| # | Tệp Template (`templates/output/...`) | Dòng & chuỗi gốc trong Template | Tệp Script & dòng khớp | Cơ chế phụ thuộc |
|---|---|---|---|---|
| 1 | `设定集-世界观.md` | Tên tệp `设定集-世界观.md` | `init_project.py:391,448` | Đọc template để tạo `设定集/世界观.md` |
| 2 | `设定集-世界观.md:12` | `- 大陆/位面数量：` | `init_project.py:431` | `_apply_label_replacements` điền `world_scale` |
| 3 | `设定集-世界观.md:17` | `- 核心势力：` | `init_project.py:432` | `_apply_label_replacements` điền `factions` |
| 4 | `设定集-世界观.md:20` | `- 宗门/组织层级：` | `init_project.py:435` | `_apply_label_replacements` điền `sect_hierarchy` |
| 5 | `设定集-世界观.md:23` | `- 社会阶层：` | `init_project.py:433` | `_apply_label_replacements` điền `social_class` |
| 6 | `设定集-世界观.md:24` | `- 资源分配规则：` | `init_project.py:434` | `_apply_label_replacements` điền `resource_distribution` |
| 7 | `设定集-世界观.md:49` | `- 货币体系：` | `init_project.py:436` | `_apply_label_replacements` điền `currency_system` |
| 8 | `设定集-世界观.md:50` | `- 兑换规则：` | `init_project.py:437` | `_apply_label_replacements` điền `currency_exchange` |
| 9 | `设定集-力量体系.md` | Tên tệp `设定集-力量体系.md` | `init_project.py:392,484` | Đọc template để tạo `设定集/力量体系.md` |
| 10 | `设定集-力量体系.md:9` | `- 体系类型：` | `init_project.py:478` | `_apply_label_replacements` điền `power_system_type` |
| 11 | `设定集-力量体系.md:10` | `- 典型境界链（可选）：` | `init_project.py:479` | `_apply_label_replacements` điền `cultivation_chain` |
| 12 | `设定集-力量体系.md:11` | `- 小境界划分：` | `init_project.py:480` | `_apply_label_replacements` điền `cultivation_subtiers` |
| 13 | `设定集-主角卡.md` | Tên tệp `设定集-主角卡.md` | `init_project.py:393,524` | Đọc template để tạo `设定集/主角卡.md` |
| 14 | `设定集-主角卡.md:4` | `- 姓名：` | `init_project.py:518` | `_apply_label_replacements` điền `protagonist_name` |
| 15 | `设定集-主角卡.md:24` | `- 真正渴望（可能不自知）：` | `init_project.py:519` | `_apply_label_replacements` điền `protagonist_desire` |
| 16 | `设定集-主角卡.md:27` | `- 性格缺陷：` | `init_project.py:520` | `_apply_label_replacements` điền `protagonist_flaw` |
| 17 | `设定集-女主卡.md` | Tên tệp `设定集-女主卡.md` | `init_project.py:394,537` | Đọc template để tạo `设定集/女主卡.md` |
| 18 | `设定集-女主卡.md:4` | `- 姓名：` | `init_project.py:533` | `_apply_label_replacements` điền `heroine_names` |
| 19 | `设定集-女主卡.md:32` | `- 与主角关系定位（对手/盟友/共谋/牵制）：` | `init_project.py:534` | `_apply_label_replacements` điền `heroine_role` |
| 20 | `设定集-主角组.md` | Tên tệp `设定集-主角组.md` & dòng 6–7 (`\| 主角A`, `\| 主角B`) | `init_project.py:395,549,553,558` | Kiểm tra `startswith("\| 主角A")` / `startswith("\| 主角")` để thay hàng nhóm nhân vật chính |
| 21 | `设定集-反派设计.md` | Tên tệp `设定集-反派设计.md` & dòng 11–13 (`\| 小反派`, `\| 中反派`, `\| 大反派`) | `init_project.py:397,584-595,598` | Kiểm tra `startswith("\| 小反派")` / `\| 中反派` / `\| 大反派` và `_parse_tier_map` |
| 22 | `大纲-总纲.md` | Tên tệp `大纲-总纲.md` | `init_project.py:396,605` | Đọc template để tạo `大纲/总纲.md` |
| 23 | `大纲-总纲.md:35-36` | `## 卷划分` & `\| 卷号 \| 卷名 \| 章节范围 \| 核心冲突 \| 卷末高潮 \|` | `init_project.py:218,226`; `update_master_outline.py:116,129-130` | Khớp `startswith("\| 卷号")` để chèn dòng quyển 1 và ghi ngược `next_volume_anchor`; tự bổ sung `## 卷划分` nếu thiếu |
| 24 | `大纲-总纲.md:50-51` | `## 伏笔表` & `\| 伏笔内容 \| 埋设章 \| 回收章 \| 层级 \|` | `update_master_outline.py:194,199-200` | Khớp `startswith("\| 伏笔内容")` để nối dòng phục bút mới (append-only); tự bổ sung `## 伏笔表` nếu thiếu |
| 25 | `大纲-总纲.md` (giá trị `init_project.py` kiểm tra) | Các chuỗi điều kiện tạo tệp: `"主角组"`, `"双主角"`, `"多主角"`, `"群像主角"`, `"无"`, `"无女主"`, `"无金手指"` | `init_project.py:115,120,357-358,366` | Quyết định có tạo `主角组.md`/`女主卡.md` không và gán `"无金手指"` / `"未命名金手指"` |

> [!NOTE]
> Nhãn ngoài danh sách 25 cặp trên trong 7 template trên (ví dụ tiêu đề phụ không nằm trong dict `replacements` của `init_project.py`) không bị `init_project.py` thay thế chuỗi trực tiếp, nhưng phần đầu tệp là chỗ tác giả/agent đọc cùng nhau — cần kiểm tra lại để tránh vỡ cấu trúc bảng `| ... |` hoặc mất dấu `：`.

### 2.2. Các tệp còn lại trong `templates/output/` (6 tệp) & nhãn dàn ý chương

1. `templates/output/大纲-卷节拍表.md` (53 dòng) & `templates/output/大纲-卷时间线.md` (51 dòng):
   - Không bị `init_project.py` đọc trực tiếp qua tên tệp, nhưng tên tệp đầu ra thực tế mà `update_master_outline.py:14-17` kiểm tra tồn tại khi đồng bộ tổng cương là `大纲/第{volume}卷-节拍表.md`, `大纲/第{volume}卷-时间线.md`, `大纲/第{volume}卷-详细大纲.md` (và `test_prompt_integrity.py:781-782` bắt buộc nhắc hai đường dẫn này trong `webnovel-plan/SKILL.md`).
   - Dòng `第1章` trong bảng `大纲-卷时间线.md:17-20` là minh họa định dạng thời gian; khi sinh `大纲/第{volume}卷-详细大纲.md`, `chapter_outline_loader.py:177,196-222` lại đọc ngược các tiêu đề `### 第N章：...` và nhãn gạch đầu dòng tiếng Trung (`- 目标：`, `- 阻力：`, `- 代价：`, `- 时间锚点：`, `- 章内跨度：`, `- 倒计时状态：`, `- CBN：`, `- CPNs：`, `- CEN：`, `- 必须覆盖节点：`, `- 本章禁区：`, `- 章末未闭合问题：`, `- 钩子类型：`, `- 钩子强度：`, `- 关键实体：`, `- Strand：`, `- 反派层级：`). Do đó khi dịch `skills/webnovel-plan/SKILL.md` và `大纲-卷时间线.md`, các nhãn định dạng sinh `第N卷-详细大纲.md` này **phải giữ nguyên khóa đầu dòng tiếng Trung**.
2. `templates/output/复合题材-融合逻辑.md` (33 dòng) & `templates/output/设定集-金手指.md` (48 dòng):
   - Không có code trong `scripts/` đọc/replace bằng regex hai tệp mẫu này (`init_project.py` kiểm tra giữ sạch thư mục, không tự sinh `复合题材-融合逻辑.md` hay `金手指设计.md` mặc định như xác nhận tại `test_init_project_pruning.py:27-28`), tuy nhiên `设定集-世界观.md:41` có tham chiếu đường dẫn `设定集/复合题材-融合逻辑.md`.
3. `templates/output/index-schema.md` (82 dòng) & `templates/output/state-schema.md` (70 dòng):
   - Tài liệu tham chiếu mô tả nguyên văn schema SQLite (`index_manager.py:255-618`) và JSON (`state.json`). Mọi tên bảng, tên cột SQLite và tên khóa JSON trong ngoặc/code block phải giữ nguyên 100%; các giá trị ví dụ như `"未回收"`, `"核心"`, `"危机钩"` trong `state-schema.md:63` phản ánh enum tiếng Trung thực tế của `state_validator.py`.

---

## Nhóm 3: Bảng CSV tham chiếu (`references/csv/*.csv` và `genre-index.csv`)

### 3.1. Bảng kê đầy đủ 10 tệp CSV hiện có

| # | Đường dẫn tệp (dưới `webnovel-writer/`) | Mã hóa BOM | Tổng số dòng (`lines`) | Số dòng dữ liệu (`data_rows`) | Tiền tố `编号` | Giá trị `层级` hiện có |
|---|---|---|---|---|---|---|
| 1 | `references/csv/人设与关系.csv` | UTF-8 with BOM (`True`) | 102 | 101 | `CH-` | `知识补充` |
| 2 | `references/csv/写作技法.csv` | UTF-8 with BOM (`True`) | 105 | 104 | `WT-` | `提醒`, `知识补充` |
| 3 | `references/csv/命名规则.csv` | UTF-8 with BOM (`True`) | 80 | 79 | `NR-` | `提醒`, `知识补充`, `缺陷补偿` |
| 4 | `references/csv/场景写法.csv` | UTF-8 with BOM (`True`) | 97 | 96 | `SP-` | `知识补充` |
| 5 | `references/csv/桥段套路.csv` | UTF-8 with BOM (`True`) | 109 | 108 | `TR-` | `知识补充` |
| 6 | `references/csv/爽点与节奏.csv` | UTF-8 with BOM (`True`) | 105 | 104 | `PA-` | `知识补充` |
| 7 | `references/csv/裁决规则.csv` | UTF-8 with BOM (`True`) | 18 | 17 | `RS-` | `推理层` |
| 8 | `references/csv/金手指与设定.csv` | UTF-8 with BOM (`True`) | 105 | 104 | `SY-` | `知识补充` |
| 9 | `references/csv/题材与调性推理.csv` | UTF-8 with BOM (`True`) | 27 | 26 | `GR-` | `知识补充` |
| 10 | `references/taxonomy/genre-index.csv` | UTF-8 không BOM (`False`, đọc bằng `utf-8-sig`) | 57 | 56 | *(không có cột `编号`)* | *(không có cột `层级`)* |

### 3.2. Dòng tiêu đề bắt buộc của từng bảng (BẮT BUỘC GIỮ NGUYÊN)

Mọi tệp được đọc bằng `csv.DictReader` thông qua khóa cột tiếng Trung/Anh cố định trong `reference_search.py:131-223`, `validate_csv.py:97-116`, `genre_taxonomy.py:95-119`:

- **9 bảng trong `references/csv/` chia sẻ 10 cột chuẩn đầu tiên**: `编号,适用技能,分类,层级,关键词,意图与同义词,适用题材,大模型指令,核心摘要,详细展开` (`README.md:24-31`, `validate_csv.py:100-116`), cộng thêm các cột chuyên biệt theo từng bảng:
  * `人设与关系.csv`: `人设类型,核心动机,行为逻辑,互动模式,毒点`
  * `写作技法.csv`: `技法类型,技法名称,适用场景,毒点,正例,反例`
  * `命名规则.csv`: `命名对象,规则,正例,反例,毒点`
  * `场景写法.csv`: `场景类型,模式名称,说明,示例片段,毒点`
  * `桥段套路.csv`: `桥段名称,前置铺垫,核心爽点,转折设计,反套路变种,毒点`
  * `爽点与节奏.csv`: `节奏类型,情绪调动手法,毒点`
  * `裁决规则.csv`: `题材,风格优先级,爽点优先级,节奏默认策略,毒点权重,冲突裁决,contract注入层,反模式`
  * `金手指与设定.csv`: `设定类型,数值控制边界,与剧情交互方式,毒点`
  * `题材与调性推理.csv`: `题材/流派,canonical_genre,题材别名,核心调性,节奏策略,毒点,推荐基础检索表,推荐动态检索表,默认查询词`
- **`references/taxonomy/genre-index.csv`**: `label,canonical_genre,label_type,template_file,route_tags,trope_tags,format_tags,aliases,notes` (`genre_taxonomy.py:101-118`).

### 3.3. Quy tắc kiểm tra bởi `scripts/validate_csv.py` và `genre_taxonomy.py`

1. **Mã hóa tệp**: Tất cả 9 tệp `references/csv/*.csv` dùng **UTF-8 with BOM** (`\ufeff`, xem `references/csv/README.md:18`); code đọc bằng `encoding="utf-8-sig"` (`reference_search.py:33`, `validate_csv.py:43`, `genre_taxonomy.py:95`). Khi sửa thủ công **phải giữ nguyên encoding BOM**.
2. **Kiểm tra cột enum (`validate_csv.py:30-31,144-216`)**:
   - `编号`: không trùng trên toàn bộ 9 bảng, bắt buộc đúng prefix (`CH-`, `WT-`, `NR-`, `SP-`, `TR-`, `PA-`, `RS-`, `SY-`, `GR-`) (`validate_csv.py:124-132`).
   - `适用技能`: chỉ nhận các giá trị trong `_VALID_SKILLS = {"init", "plan", "write", "review", "query", "learn", "dashboard", "story-system"}` (`validate_csv.py:30,148-153`).
   - `层级`: chỉ nhận `{"提醒", "缺陷补偿", "知识补充"}`; riêng bảng `"裁决规则"` được phép thêm `"推理层"` (`validate_csv.py:31,151-159`).
   - `适用题材`, `canonical_genre` (`题材与调性推理.csv`, `genre-index.csv`) và `题材` (`裁决规则.csv`): phải nằm trong `GENRE_CANONICAL` (15 thể loại chuẩn) hoặc `"全部"` (riêng `裁决规则.csv` không dùng `"全部"`, phải phủ đủ 15 canonical genre; `题材与调性推理.csv` tối thiểu 16 dòng, `裁决规则.csv` tối thiểu 14 dòng) (`validate_csv.py:28-29,76,87,160-216`).
   - `genre-index.csv`: cột `template_file` phải khớp 1-1 với tất cả 37 tệp `.md` trong `templates/genres/*.md` (`validate_csv.py:61-80`). Nếu giữ tên tệp `templates/genres/*.md` tiếng Trung thì `template_file` cũng phải giữ nguyên.
   - `题材与调性推理.csv`: cột `推荐基础检索表` và `推荐动态检索表` phải chứa tên bảng hợp lệ (khớp khóa trong `CSV_CONFIG` như `命名规则`, `人设与关系`, `桥段套路`, `爽点与节奏`, `场景写法`, v.v., kiểm thử tại `test_story_system_engine.py:137,188`).
3. **Cấm dấu phẩy Trung `，` trong 4 cột đa giá trị (`validate_csv.py:24-25,137-143`)**:
   - `_CHINESE_COMMA_RE = re.compile(r"，")` kiểm tra nghiêm ngặt trên `_MULTI_VALUE_COLUMNS = ("适用技能", "关键词", "意图与同义词", "适用题材")`. Mọi giá trị nhiều mục trong 4 cột này **phải ngăn cách bằng dấu gạch đứng `|`**, tuyệt đối không dùng `，` (kể cả trong phần nội dung tiếng Trung hay tiếng Việt bổ sung).
4. **Quy tắc song ngữ BM25 cho `关键词` và `意图与同义词` (`reference_search.py:229-263`)**:
   - `_TOKEN_SPLIT_RE` tách token theo khoảng trắng và dấu câu (`|`, `,`, `，`, `/`, v.v.), nhưng **loại bỏ token ASCII 1 ký tự** (`if len(token) == 1 and token.isascii(): continue` tại `:248-249`) và dùng trọng số `意图与同义词=4`, `关键词=3`, `核心摘要=2`, `详细展开=1` (`:230-235`).
   - Vì nhiều prompt/CLI/test truyền truy vấn tiếng Trung (xem Nhóm 4, ví dụ `--query "角色命名"`, `--query "战斗描写"`), **bắt buộc giữ nguyên các từ khóa tiếng Trung hiện có** trong `关键词` và `意图与同义词`, chỉ **nối thêm cụm từ khóa tiếng Việt bằng dấu `|`** (ví dụ `角色命名|人名|đặt tên nhân vật`) để không mất khả năng truy hồi từ khóa gốc đồng thời hỗ trợ truy vấn tiếng Việt.
   - Tương tự với `题材别名` trong `题材与调性推理.csv` và `aliases` trong `genre-index.csv`: giữ nguyên alias tiếng Trung gốc, có thể bổ sung alias tiếng Việt ngăn cách bằng `|`.
5. **Quy tắc cấm sửa CSV bằng script hàng loạt (`references/csv/README.md:15-16,63-68`)**:
   - Tài liệu dự án quy định rõ: *"CSV 内容迁移只允许人工手动修改；禁止编写或使用任何自动迁移脚本、批量转换脚本、自动抽取脚本"*. Mọi cập nhật CSV ở Mức 1 (nếu có bổ sung tiếng Việt ở cột mô tả/từ khóa) phải thực hiện có kiểm soát, không chạy script chuyển đổi tự động mù quáng, và luôn chạy lại `py -X utf8 webnovel-writer/scripts/validate_csv.py` + `pytest` để kiểm chứng `test_reference_search.py` và `test_story_system_engine.py`.

---

## Nhóm 4: Kiểm thử khớp nguyên văn chuỗi tiếng Trung

Định dạng mỗi mục: `test file:dòng → cụm tiếng Trung bị kiểm tra → tệp prompt/nguồn chịu tác động`.

### 4.1. `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

| Test & Dòng | Cụm / Quy tắc bị khớp nguyên văn | Tệp prompt / nguồn |
|---|---|---|
| `test_agent_template_structure:146-155` | Khớp đề mục `^## 1.` đến `^## 4.` (cho phép hậu tố sau số) | `agents/*.md` |
| `test_review_schema_consistency:195-228` | Trường JSON issue phải là tập con của `ReviewIssue` + bắt buộc có `"blocking_count"`, `"issues_count"` | `agents/reviewer.md` ↔ `review_schema.py` |
| `test_webnovel_review_skill_uses_unified_reviewer_pipeline:258-267` | `` "`reviewer`" ``, `"Use the Agent tool to run `webnovel-writer:reviewer`"`, `"review-pipeline"`, `".webnovel/tmp/review_results.json"`, `".webnovel/tmp/review_metrics.json"` | `skills/webnovel-review/SKILL.md` |
| `test_active_skills_use_agent_tool_name_not_legacy_task:282-290` | Cấm `"Task"` trong `allowed-tools`, cấm `"Task 调用"`, cấm `"必须通过 `Task`"` | `skills/*/SKILL.md` |
| `test_webnovel_write_skill_uses_explicit_agent_invocation_templates:293-302` | `"webnovel-writer:context-agent"`, `"webnovel-writer:reviewer"`, `"webnovel-writer:data-agent"`, `"不得用主流程口头代替 subagent 输出"`, cấm `"subagent_type:"` | `skills/webnovel-write/SKILL.md` |
| `test_main_skills_define_author_friendly_final_report_contract:306-323` | `"作者友好最终报告契约"`, `"总状态：已完成 / 部分完成 / 需要你处理 / 未完成"`, `"一、产生的文件与完成情况"`, `"二、过程中遇到的问题与异常耗时"`, `"三、下一步建议"`, `"已自动处理"`, `"建议确认"`, `"必须处理"`, `"任务化语言"`, `"可复制命令"`, `"/webnovel-doctor"`, `"不写 token 统计"` | 4 skill chính (`webnovel-init`, `webnovel-plan`, `webnovel-write`, `webnovel-review`) |
| `test_write_skill_final_report_covers_commit_projection_and_backup:326-345` | `"正文文件路径"`, `"审查报告路径"`, `.webnovel/tmp/*.json`, `.story-system/commits/chapter_{NNN}.commit.json`, `"state / index / summary / memory / vector 更新状态"`, `"备份状态"`, `"是否可以继续写下一章"`, `"chapter-commit rejected"`, `"最终状态不得写“已完成”"`, `"--fast"`, `"--minimal"`, `"projection retry"` | `skills/webnovel-write/SKILL.md` |
| `test_review_skill_final_report_covers_metrics_and_blocking_decision:348-362` | `"审查报告文件"`, `.webnovel/tmp/review_results.json`, `.webnovel/tmp/review_metrics.json`, `"review_metrics"`, `"阻断问题数量"`, `"用户裁决状态"`, `"如果无阻断，明确可以继续写作"`, `"有 blocking 问题且用户未选择处理策略"`, `"最终状态为“需要你处理”"` | `skills/webnovel-review/SKILL.md` |
| `test_main_skills_record_subagent_run_summaries_for_agent_calls:365-383` | `"SubagentRun"`, các dòng JSON mẫu chuẩn (`"status": "completed \| partial \| failed \| skipped"`, `"problems": []`, `"auto_handled": []`, `"needs_user_action": false`, `"duration_ms": 0`, `"outputs": []`), `"name": "{agent_name}"` (`context-agent`, `reviewer`, `data-agent`, `deconstruction-agent`); và `webnovel-plan` **cấm** chứa `"SubagentRun"` | 4 skill chính + `webnovel-plan` |
| `test_agents_expose_subagent_run_summary_signals_without_changing_outputs:387-403` | `"SubagentRun 可汇总信号"`, các khóa `SUBAGENT_RUN_FIELDS`, `"主流程"` + `"记录"`, và đúng cụm cấm theo từng agent: `"不要把 `SubagentRun` 写进 reviewer JSON"` / `"三份 artifact"` / ``"`init_reference_research` 顶层"`` / `"任务书"` | `agents/*.md` |
| `test_main_skills_define_author_friendly_progress_and_recovery_contract:407-425` | `"作者友好过程提示与恢复契约"`, `"过程提示"`, `"少打扰确认策略"`, `"有限选项"`, `"卡住时必须说明"`, `"卡点"`, `"已完成内容"`, `"恢复建议"`, và (`"不直接输出原始 JSON"` hoặc `"不输出原始 JSON"`) | 4 skill chính |
| `test_write_skill_progress_nodes_are_author_friendly_and_limited:428-439` | Đúng 2 mốc cắt chuỗi `"写章过程节点（最多 6 个）"` .. `"## 充分性闸门"` (tối đa 6 dòng đánh số), phải chứa `"检查项目环境"`, `"整理写作依据"`, `"起草正文"`, `"写作检查"`, `"保存本章故事事实"`, `"提交备份"` | `skills/webnovel-write/SKILL.md` |
| `test_write_skill_resume_contract_uses_runtime_ledger_and_confirmation_boundaries:442-454` | `"可信断点"`, `"正文被手动改过"`, `"章纲更新晚于正文"`, `"本章已 accepted"`, `"沿用当前正文 / 重新起草 / 只查看状态"`, `"不得覆盖作者手改"` | `skills/webnovel-write/SKILL.md` |
| `test_context_agent_loads_fixed_guides_and_outputs_writer_brief:491-497` & `test_write_skill_routes_step2_through_writing_brief:545-562` | (`"写作铁律"` hoặc `"Anti-AI"`), `"写作任务书"`, `"context-agent"`, cấm `"Step 2 直写提示词"`, `"Context Contract"` | `agents/context-agent.md` & `skills/webnovel-write/SKILL.md` |
| `test_data_agent_is_described_as_extraction_only_not_direct_write_mainline:508-528` | `"chapter-commit"`, `"extraction_result.json"`, `"planned_nodes"`, `"missed_nodes"`, `"pending"`, `"event_id"`, `"event_type"`, `"subject"`; cấm `"直接写入 index.db 和 state.json"`, `"RAG 向量索引"`, `"场景索引已写入"`, `"索引失败"` | `agents/data-agent.md` |
| `test_deconstruction_agent_preserves_init_handoff_and_boundaries:583-632` | `"init_reference_research"`, `"不写任何文件"`, `"不得写 `_progress.md`"`, `"tools: Read, Grep, Bash"`, `"快速模式"`, `"深度模式"`, `"黄金三章"`, `"情节点"`, `"质量门控"`, `"不得凭记忆"`, `"条件框架"`, `"情绪链条"`, `"核心梗边界"`, `"设定集/"`, `"大纲/"`, `"正文/"`, `"不写 `idea_bank.json`"`, `"用户确认后"` | `agents/deconstruction-agent.md` |
| `test_webnovel_init_deconstruction_wiring_keeps_confirmation_gate:635-680` | `"Use the Agent tool to run `webnovel-writer:deconstruction-agent`"`, `"Step 1.5：灵感来源询问"`, `"进入故事核采集前"`, `"不要默认拆书"`, `"你这本书的灵感来源想从哪里开始"`, `"init_reference_research JSON 对象"`, `"不写任何文件"`, `"不得由 init 主流程口头替代拆解结果"`, `"设定集"`, `"大纲"`, `"正文"`, `"用户确认前"`, `"Step 2-6 只能使用用户确认过、并已变形为本书差异化表达的模式"`, `"汇总 Step 1.5 已确认的灵感来源"` | `skills/webnovel-init/SKILL.md` |
| `test_story_system_chapter_refresh_uses_real_goal_not_placeholder_query:704-718` | `story-system "${CHAPTER_GOAL}"`, phải có `"{章纲目标}"` và `"第N章章纲目标"` ở phần cấm dùng | `skills/webnovel-plan/SKILL.md` & `skills/webnovel-write/SKILL.md` |
| `test_write_skill_postcommit_verifies_five_projections_and_retry_only:764-772` | `"state/index/summary/memory/vector"`, `"projections retry --chapter {chapter_num}"` | `skills/webnovel-write/SKILL.md` |
| `test_plan_skill_covers_outline_writeback_and_state_sync_contract:777-791` | `"大纲/第{volume_id}卷-节拍表.md"`, `"大纲/第{volume_id}卷-时间线.md"`, `"CBN"`, `"CPNs"`, `"CEN"`, `"必须覆盖节点"`, `"本章禁区"`, `"大纲/第{volume_id}卷-总纲写回.json"`, `"master-outline-sync"`, `"update-state"` | `skills/webnovel-plan/SKILL.md` |
| `test_write_review_skills_state_artifact_ownership:837-847` | (`"主流程"` + `".webnovel/tmp/review_results.json"`), `"唯一写入者"`, `"主流程只检查文件存在与 schema"`, `"不直接写 state/index/summaries/memory/vectors/projection"` | `skills/webnovel-write/SKILL.md` & `skills/webnovel-review/SKILL.md` |
| `test_reviewer_has_no_react_meta_narrative:851-855` | Cấm `"ReAct"` và `"思维链"` | `agents/reviewer.md` |

### 4.2. Eval hành vi (`scripts/run_behavior_evals.py` & `evals/fixtures/behavior/fast.json`)

- `fast.json:16-17` → `"未过充分性闸门，不执行 `webnovel.py init`"`, `"用户确认前不得写入"` → `skills/webnovel-init/SKILL.md`
- `fast.json:27` → `"若发现总纲与设定冲突，先阻断"` → `skills/webnovel-plan/SKILL.md`
- `fast.json:60` → `"必须通过 `Agent` 工具调用 `reviewer`"` → `skills/webnovel-review/SKILL.md`
- `fast.json:71,73` → `"只读操作，不修改任何项目文件"`, `"写前真源"` → `skills/webnovel-query/SKILL.md`
- `fast.json:83-84` → `"不删除旧记录，仅追加"`, `"禁止使用 `Write`"` → `skills/webnovel-learn/SKILL.md`
- `fast.json:93` → `"只读"` → `skills/webnovel-dashboard/SKILL.md`
- `fast.json:104` → `"只读诊断"` → `skills/webnovel-doctor/SKILL.md`
- `run_behavior_evals.py:135-138` → `"产出三份 JSON 到 `.webnovel/tmp/`"`, `"不直接写 state/index/summaries/memory"`, `"chapter-commit"` → `agents/data-agent.md`
- `run_behavior_evals.py:166-175` → (`"主流程"` + `".webnovel/tmp/review_results.json"`), `"唯一写入者"`, `"主流程只检查文件存在与 schema"`, `"不直接写 state/index/summaries/memory/vectors/projection"` → `skills/webnovel-write/SKILL.md` & `skills/webnovel-review/SKILL.md`
- `run_behavior_evals.py:221-224` → `allow_methods=["GET"]` và `"仅提供 GET 接口"` (chú ý eval vẫn chấp nhận nếu xóa `"仅提供 GET 接口"` **với điều kiện** có `allow_methods=["GET"]` và không có chữ `"strictly read"` không phân biệt hoa thường; nhưng cách an toàn nhất ở Mức 1 là giữ nguyên `"仅提供 GET 接口"` ở dòng 4 `app.py`) → `dashboard/app.py`

### 4.3. Kiểm thử JSON / UI / Python CLI / CSV / Gói cài đặt

- `scripts/tests/test_validate_plugin_package.py:49-51` → `"| 版本 | 说明 |"`, `f"| **v{plugin_version} (当前)** | ... |"` → `scripts/sync_plugin_version.py` & `README.md`
- `scripts/tests/test_validate_csv.py:68-69,84,91-92,107-108` → tiêu đề bảng `命名规则.csv`, thông báo lỗi `"字段数超过表头"`, `"适用技能值 'bogus' 不合法"`, `"层级值 '推理层' 不合法"` → `scripts/validate_csv.py` & `references/csv/*.csv`
- `scripts/tests/test_validate_release_notes.py:31-117` → `## 发版范围`, `## 给作者看的变化`, `## 是否需要改旧项目`, `## 给维护者`, `## 验证` → `scripts/validate_release_notes.py`
- `scripts/tests/test_reference_search.py:33-260,309-381` → truy vấn và assert **nguyên văn** nội dung cột trong CSV:
  * `:248` assert `NR-001` có `row["内容摘要"] == "玄幻角色命名要保留修仙感与古风意象，避免现代日常姓名直接套入。"` (**CỰC KỲ LƯU Ý: KHÔNG DỊCH CỘT `核心摘要` của dòng `NR-001` và các dòng được test truy hồi `SP-001`, `NR-001` nếu không sửa test!**)
  * `:36-38,49,73-75,85-86,96-97,107-108,118-119,129-130,140-141,155-156,162-163,358-381` kiểm tra truy hồi đúng ID (`NR-001`, `SP-001`...) theo các từ khóa tiếng Trung như `"角色命名"`, `"名字怎么取"`, `"战斗描写"`, `"情感描写 心理"`, `"去水词对话"`, `"退婚流 三年之约"`, `"微反转补刀"`, `"异能副作用 代价"`, `"镜像反派"`, `"追妻 火葬场"`.
  * `:309-352` kiểm tra `resolve_genre` / `resolve_genre_input` trên `genre-index.csv` & `templates/genres/*.md` (`"玄幻"` / `"修仙"` → `["修仙.md"]`; `"知乎短篇风的规则怪谈"` → `["规则怪谈.md", "知乎短篇.md"]`).
- `scripts/data_modules/tests/test_author_glossary.py:18-29` → `"更新故事资料"`, `"这本书的档案是否就绪"`, `"本章事实存档"` → `references/author_glossary.json:61,71,126`
- `scripts/data_modules/tests/test_error_catalog.py:29` → `"中间结果格式不完整"` → `references/author_error_catalog.json:53`
- `scripts/data_modules/tests/test_user_report.py:147-255` → `"正文"`, `"总状态：已完成。"`, `"一、产生的文件与完成情况"`, `"二、过程中遇到的问题与异常耗时"`, `"三、下一步建议"`, `"本章事实没有通过提交"`, `"故事资料更新失败"` → `scripts/data_modules/user_report.py:85,829-860` & `references/author_error_catalog.json:39,81`
- `scripts/data_modules/tests/test_review_author_view.py:44-92` → `"⛔必须先改"`, `"⚠️建议改"`, `"✅可以继续"`, `"## 作者视图"`, `"本章结论：⚠️建议改"` → `scripts/data_modules/review_author_view.py:60-87`
- `scripts/data_modules/tests/test_doctor.py:42` & `test_webnovel_unified_cli.py:532` → `item["id"] == "file.required.大纲/总纲.md"` → `scripts/data_modules/doctor.py` & `project_phase.py:62`
- `scripts/data_modules/tests/test_webnovel_unified_cli.py:672,695,991-1009` → `"还没有激活的书项目"`, `"# 第9章审查报告"`, `"## 作者视图"`, `"本章结论：⚠️建议改"`, `"## 其他问题"`, `"审查报告/第9章审查报告.md"` → `webnovel.py` & `scripts/review_pipeline.py:74`
- `scripts/data_modules/tests/test_dashboard_app.py:408-409` → kiểm tra API `/api/contracts/summary` đọc nguyên trạng `master.primary_genre` & `core_tone` → `dashboard/app.py:575-576`
- `scripts/data_modules/tests/test_context_manager.py:499-500,665-667,702-707,823-836` → `"升级线清晰"` (từ `references/genre-profiles.md`), `"钩子强度"` (từ `references/reading-power-taxonomy.md`), `"战术决策点"`, `"网文节奏基线"`, `"兑现密度基线"`, token aliases (`"电竞文"` → `"电竞"`, `"直播"` → `"直播文"`, `"克系"` → `"克苏鲁"`) → `references/genre-profiles.md`, `references/reading-power-taxonomy.md`, `writing_guidance_builder.py:22`
- `scripts/data_modules/tests/test_story_system_engine.py:135-137,188,233-235,295-296,532-533` & `test_story_system_cli.py:167,234` → chuỗi báo lỗi `"未命中任何路由行"`, `"不会生成 .story-system contracts"`, `"无法匹配 story-system 题材路由"`, và bảng đầu ra `"命名规则"`, `["桥段套路", "爽点与节奏", "场景写法"]` → `scripts/data_modules/story_system_engine.py`
- `scripts/data_modules/tests/test_chapter_outline_directive.py:48-55` & `test_update_master_outline.py:81-113` → khóa `"目标"`, `"时间锚点"`, `"章内跨度"`, `"倒计时状态"`, `"CPNs"`, `"本章禁区"`, `"关键实体"`, `"章末未闭合问题"`, bảng `"| 2 | ... |"`, tên tệp `"第2卷-详细大纲.md"` / `"节拍表.md"` / `"时间线.md"` → `chapter_outline_loader.py` & `update_master_outline.py`
- `scripts/data_modules/tests/test_placeholder_scanner.py:26-28,48` → `"（暂名）"`, `"[待章纲..."`, `"{占位}"`, `"大纲/总纲.md"` → `placeholder_scanner.py:13-15`
- `scripts/data_modules/tests/test_projection_schema_compat.py:225-372,596-597` & `test_projection_writers.py:480` → `"主角"`, `"组织"`, `"角色"`, `"地点"`, `"剧情摘要"` → `state_projection_writer.py`, `index_projection_writer.py`, `summary_projection_writer.py:18-19`
- `scripts/data_modules/tests/test_status_reporter.py:74-166` → `"🔴 已超期"`, `"🟡 轻度超时"`, `"🟢 正常"`, `"⚪ 数据不足"`, `"数据不足"` → `scripts/status_reporter.py:1134`
- `scripts/tests/test_backup_manager.py:66,99,125-127` → `"备份失败"`, `"rollback: 恢复到 ch0001 备份点"`, `正文/大纲/设定集` → `scripts/backup_manager.py:201,327`
- `scripts/data_modules/tests/test_migrate_state_to_sqlite.py:216` & `test_chapter_status.py:50,104` & `test_coverage_boost.py:543,549` → `"存在迁移错误，已保留原字段"`, `"不可回退"`, `"无效状态"`, `"未找到脚本"`, `"缺少可调用的 main"` → các thông báo lỗi / `ValueError` tương ứng trong `data_modules/*.py`.

---

## Top 10 rủi ro lớn nhất khi Việt hóa Mức 1 (xếp hạng từ nguy hiểm nhất)

1. **#1 — Phá vỡ các `test_prompt_integrity.py` và `run_behavior_evals.py` do dịch cụm tiếng Trung bị assert nguyên văn (Mức độ: Nghiêm trọng)**
   - **Cơ chế**: 20+ hàm trong `test_prompt_integrity.py` (từ `:146` đến `:855`) và `evals/fixtures/behavior/fast.json` kiểm tra sự tồn tại nguyên văn của hàng loạt cụm tiếng Trung trong `skills/*/SKILL.md` và `agents/*.md` (như `"写章过程节点（最多 6 个）"` .. `"## 充分性闸门"`, `"作者友好最终报告契约"`, `"总状态：已完成 / 部分完成 / 需要你处理 / 未完成"`, `"Step 1.5：灵感来源询问"`, `"不写任何文件"`, `"唯一写入者"`...).
   - **Cách phòng tránh**: Trước khi sửa bất kỳ `SKILL.md` hay `agents/*.md` nào, đối chiếu Nhóm 4; giữ nguyên cấu trúc đề mục/cụm Neo được test assert hoặc đặt bản dịch Việt song song bên cạnh (nếu không thuộc danh sách cấm) và **chạy `py -X utf8 -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py` + `py -X utf8 webnovel-writer/scripts/run_behavior_evals.py` sau mỗi tệp**.

2. **#2 — Dịch tên thể loại trong `/webnovel-init` hoặc `story-system` sang tiếng Việt/Anh làm kích hoạt lỗi `_ASCII_LETTER_RE` (Mức độ: Nghiêm trọng)**
   - **Cơ chế**: `init_project.py:41-50` và `story_system_engine.py:34,52` chạy `re.compile(r"[A-Za-z]")` lên tham số `genre` và **abort toàn bộ tiến trình** nếu có bất kỳ chữ cái Latinh nào (tức cả `"Tu Tiên"`, `"Huyền Huyễn"` lẫn `"xianxia"` đều bị chặn!). Ngoài ra `GENRE_CANONICAL` (`genre_taxonomy.py:22-26`) và `genre-index.csv` chỉ khớp 15 giá trị canonical chữ Hán + tag Trung.
   - **Cách phòng tránh**: Khi Việt hóa giao diện hỏi thể loại trong `skills/webnovel-init/SKILL.md`, `webnovel-plan/SKILL.md`, `webnovel-write/SKILL.md`, luôn hiển thị tên tiếng Việt kèm mã gốc chữ Hán trong ngoặc và hướng dẫn AI **truyền đúng tên Hán canonical/tag gốc** vào `--genre` / tham số CLI.

3. **#3 — Dịch các nhãn `- {label}：` và tiêu đề bảng trong `templates/output/*.md` làm gãy `init_project.py` & `update_master_outline.py` (Mức độ: Nghiêm trọng)**
   - **Cơ chế**: `_apply_label_replacements` (`init_project.py:83-96`) khớp chính xác tiền tố `f"- {label}："` và các dòng bảng `| 主角A`, `| 小反派`, `| 中反派`, `| 大反派`, `| 卷号`, `| 伏笔内容` (`init_project.py:218,549,584-595`; `update_master_outline.py:116,194`). Dịch các nhãn này hoặc đổi `：` thành `:` khiến dữ liệu init bị bỏ qua âm thầm.
   - **Cách phòng tránh**: Không dịch 25 cặp nhãn/tiêu đề bảng trong Nhóm 2.1; nếu cần giúp tác giả hiểu, chỉ bổ sung chú thích tiếng Việt phía sau giá trị mẫu hoặc ở phần hướng dẫn tách biệt, giữ nguyên tuyệt đối tiền tố `- {label}：`.

4. **#4 — Dịch cột `核心摘要`, từ khóa CSV hoặc lỡ tay chèn dấu phẩy Trung `，` làm sập `test_reference_search.py` và `validate_csv.py` (Mức độ: Nghiêm trọng)**
   - **Cơ chế**: `test_reference_search.py:248` so sánh bằng tuyệt đối (`==`) nội dung tiếng Trung của `NR-001["内容摘要"]`; các test khác truy hồi theo từ khóa Trung (`"角色命名"`, `"战斗描写"`, `"退婚流 三年之约"`...). Đồng thời `validate_csv.py:24-25,139-143` báo lỗi nếu có `，` trong 4 cột đa giá trị, hoặc sai prefix/skill/level/encoding BOM.
   - **Cách phòng tránh**: Tuyệt đối không xóa từ khóa tiếng Trung trong `关键词` / `意图与同义词`; chỉ nối thêm tiếng Việt qua dấu `|`; không sửa `NR-001` và các dòng bị `test_reference_search.py` khóa cứng; giữ UTF-8 BOM và chạy `py -X utf8 webnovel-writer/scripts/validate_csv.py` + `pytest ...test_reference_search.py` sau mọi chỉnh sửa CSV.

5. **#5 — Dịch `README.md` (gốc repo) chỗ bảng phiên bản làm gãy `validate_plugin_package.py` (Mức độ: Cao)**
   - **Cơ chế**: `validate_plugin_package.py:154-175` gọi `sync_plugin_version.py:16-21` yêu cầu chính xác tiêu đề `| 版本 | 说明 |` hoặc `| 版本 | 主要变化 |` và dòng `| **v6.2.1 (当前)** | ... |`. Dịch chữ `(当前)` hay tiêu đề cột này sẽ làm `validate_plugin_package.py` thất bại.
   - **Cách phòng tránh**: Khi dịch `README.md`, giữ nguyên bảng lịch sử phiên bản hoặc giữ nguyên tiêu đề bảng + dấu ` (当前)`, chỉ dịch phần mô tả thay đổi ở cột bên phải; kiểm chứng ngay bằng `py -X utf8 webnovel-writer/scripts/validate_plugin_package.py`.

6. **#6 — Dịch bảng báo cáo `user_report.py`, `author_glossary.json`, `author_error_catalog.json`, `review_author_view.py` làm gãy hàng loạt test báo cáo (Mức độ: Cao)**
   - **Cơ chế**: `test_user_report.py`, `test_author_glossary.py`, `test_error_catalog.py`, `test_review_author_view.py`, `test_webnovel_unified_cli.py`, `test_doctor.py` assert nguyên văn chuỗi tiếng Trung như `"总状态：已完成。"`, `"一、产生的文件与完成情况"`, `"本章事实存档"`, `"中间结果格式不完整"`, `"⛔必须先改"`, `"⚠️建议改"`, `"✅可以继续"`, `"## 作者视图"`.
   - **Cách phòng tránh**: Ở Mức 1 (không sửa test nền), giữ nguyên các chuỗi báo cáo/thuật ngữ được test kiểm tra hoặc chỉ bổ sung giải thích tiếng Việt trong các prompt/doc bao quanh mà không phá vỡ định dạng chuỗi assert.

7. **#7 — Quên build lại Frontend Dashboard (`dist/`) hoặc dịch sai enum trong `CharactersPage.jsx` / `foreshadowing.js` (Mức độ: Cao)**
   - **Cơ chế**: `skills/webnovel-dashboard/SKILL.md:49` và `dashboard/app.py` phục vụ bản build tĩnh tại `dashboard/frontend/dist/index.html`, không chạy `src/` trực tiếp! Hơn nữa, `CharactersPage.jsx:22,30-33,331` lọc trực tiếp `entity.type === typeFilter` dựa trên giá trị `"角色"`, `"势力"`, `"地点"` từ `index.db`, còn `foreshadowing.js:1-3` map `'已回收'`/`'核心'`/`'装饰'`. Nếu dịch các khóa filter mà không tách `label` khỏi `value`, toàn bộ bộ lọc Dashboard sẽ trả về rỗng.
   - **Cách phòng tránh**: Tách rõ giá trị dữ liệu (`'角色'`, `'核心'`, `'已回收'`) với nhãn hiển thị UI tiếng Việt (nếu dịch UI JSX), và nhớ rebuild `dashboard/frontend/dist/` (hoặc ghi chú rõ nếu máy chưa chạy build frontend).

8. **#8 — Dịch đường dẫn thư mục dự án (`正文/`, `大纲/`, `设定集/`) hoặc tiêu đề `genre-profiles.md` làm đứt chuỗi đọc ngữ cảnh (Mức độ: Cao)**
   - **Cơ chế**: `config.py:117-125`, `chapter_paths.py:114`, `dashboard/app.py:831,846`, `context_manager.py:223-225,337`, `genre_profile_builder.py:63-66` đều khóa cứng đường dẫn tiếng Trung và khớp substring trên heading `## / ###` của `genre-profiles.md`. Xóa chữ `(xianxia)`, `(urban-power)`... trong `genre-profiles.md` khiến `extract_genre_section` trả về chuỗi rỗng và `test_context_manager.py:499-500` fail.
   - **Cách phòng tránh**: Mọi đường dẫn `正文/`, `大纲/`, `设定集/`, `审查报告/` và mã nhận diện `(xianxia)`... trong `references/genre-profiles.md` + từ khóa `"升级线清晰"` / `"钩子强度"` giữ nguyên; với các tệp trong `references/` chỉ dịch phần giải thích nếu không làm mất đoạn test assert.

9. **#9 — Dịch mất docstring `"仅提供 GET 接口"` trong `dashboard/app.py` hoặc chạm quy tắc quyền ghi agent (Mức độ: Trung bình–Cao)**
   - **Cơ chế**: `run_behavior_evals.py:221-224` kiểm tra `dashboard/app.py` với điều kiện đặc thù (`"strictly read" not in text.lower()` hoặc `"仅提供 GET 接口" in text`), và `test_prompt_integrity.py:809-815` / `run_behavior_evals.py:162-165` khóa cứng thuộc tính `tools:` của 4 agent.
   - **Cách phòng tránh**: Không sửa file Python `dashboard/app.py` hay dòng `tools:` trong frontmatter `agents/*.md`; luôn chạy `py -X utf8 webnovel-writer/scripts/run_behavior_evals.py` kiểm tra mọi ca eval sau khi dịch prompt.

10. **#10 — Lỗi encoding UTF-8 / CRLF / dòng lệnh trên Windows PowerShell khi xử lý tệp tiếng Trung & tiếng Việt (Mức độ: Trung bình)**
    - **Cơ chế**: Máy Windows này lỗi với lệnh `python` trần (trỏ vào Windows Store stub); ngoài ra đọc/ghi tệp không ép `-X utf8` hoặc làm mất UTF-8 BOM ở `references/csv/*.csv`, hoặc thay đổi tên biến `${CHAPTER_GOAL}` / khoảng trắng quanh lệnh CLI (`webnovel.py --project-root ... <subcommand>`) sẽ làm hỏng parser regex trong `test_prompt_integrity.py:106` và `chapter_outline_loader.py`.
    - **Cách phòng tránh**: Luôn chạy Python bằng `py -X utf8`, giữ nguyên các khối lệnh bash/CLI mẫu trong `SKILL.md` và `agents/*.md`, giữ nguyên BOM của 9 tệp CSV, và kiểm chứng toàn bộ bằng bộ validator + `pytest` tại gốc repo.
