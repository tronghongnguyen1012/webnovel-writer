# Báo cáo rà soát chữ Hán (CJK) còn lại sau Giai đoạn 1–2 — Nhánh `viet-hoa`

Tài liệu này ghi nhận kết quả kiểm tra toàn bộ phạm vi Việt hóa Mức 1 đối với các ký tự CJK (`[\u4e00-\u9fff]`) sau khi gộp `vh/py-l10n` (`099851f`) vào nhánh `viet-hoa`, tách rõ hai nhóm **"Sót cần dịch"** (đã dịch dứt điểm trong Task B) và **"Cố ý giữ"** (bắt buộc giữ nguyên theo `viet-hoa/PROTECTED.md`, `viet-hoa/CHOT2_NGHI_NGO.md` và quy chuẩn song ngữ BM25/schema).

## 1. Phạm vi rà soát & Loại trừ

- **Biểu thức quét**: `[\u4e00-\u9fff]+` và dấu câu CJK đi kèm (`[。，；？！、（）《》【】「」：]`).
- **Tệp/thư mục loại trừ khỏi phạm vi Mức 1**:
  - `docs/**`, `CHANGELOG.md`, `releases/**`, `.github/workflows/**`, `LICENSE`, `viet-hoa/*.md`
  - `webnovel-writer/agents/evals/files/test-project/**` (dự án truyện mẫu tiếng Trung phục vụ eval)
  - `webnovel-writer/dashboard/frontend/dist/**`, `node_modules/**`, `package-lock.json`
  - Docstrings/comments trong mã nguồn Python (`hooks/`, `scripts/`, `dashboard/`) và các tệp unit test trong `scripts/**/tests/` (trừ đối chiếu không làm vỡ test so khớp chuỗi prompt).

---

## 2. Nhóm "Sót cần dịch" — Đã phát hiện và dịch hoàn tất (sau quét lại: 0 mục)

Trong lần rà soát tích hợp Giai đoạn 3 (Task B và đối soát chéo với `@verifier`), hệ thống phát hiện **5 tệp** (6 vị trí) còn chuỗi tiếng Trung hiển thị cho người dùng hoặc chưa đồng nhất. Toàn bộ đã được dịch sang tiếng Việt và kiểm tra không phá vỡ bất kỳ test nền nào:

| # | Tệp | Vị trí | Nội dung sót trước khi sửa | Xử lý tại Giai đoạn 3 | Chuỗi cố ý giữ lại trong cùng tệp |
|---|---|---|---|---|---|
| 1 | `webnovel-writer/scripts/security_utils.py` | `:554-619` (`_run_self_tests`) | 26 chuỗi `print(...)` và thông báo `assert` tiếng Trung trong hàm tự kiểm tra CLI (`🔍 运行安全工具函数自检...`, `路径遍历测试失败`, v.v.) | Dịch toàn bộ 26 chuỗi thông báo/assert tự kiểm tra sang tiếng Việt; chạy kiểm chứng trực tiếp `py -X utf8 webnovel-writer/scripts/security_utils.py` đạt (exit 0) | Giữ giá trị dữ liệu kiểm thử `"正常角色名"` (`:559`) và `{"chapter": 10, "中文键": "中文值"}` (`:590`) để bảo toàn phạm vi test Unicode/CJK |
| 2 | `webnovel-writer/scripts/run_behavior_evals.py` | `:163, :165, :168, :175, :180, :453` | 5 thông điệp chẩn đoán `missing`/`evidence` trong `eval_artifact_ownership` và chuỗi `help` của cờ `--root` (`"仓库根目录，默认自动推断"`) | Dịch cả 5 thông điệp chẩn đoán và `--root help` sang tiếng Việt (khớp `test_run_behavior_evals.py` chỉ kiểm tra `report["ok"]` & `total`) | Giữ `:224` (`"仅提供 GET 接口"`, `PROTECTED.md` Nhóm 1.8 & 4.2) và `:243-330` (fixture dự án thử nghiệm nội bộ `测试书` / `正文/` / `审查报告/` phục vụ eval runtime) |
| 3 | `webnovel-writer/scripts/validate_release_notes.py` | `:102, :112, :123, :133, :142, :151, :163, :174, :183, :219-221` | 9 gợi ý `repair=...` và 3 chuỗi `argparse help` (`--root`, `--version`, `--previous-tag`) bằng tiếng Trung | Dịch toàn bộ 9 `repair=` và 3 `help=` sang tiếng Việt, vẫn giữ tham chiếu chính xác tới tệp/heading kiểm tra (`releases/vX.Y.Z.md`, `releases/README.md`, `CHANGELOG.md`, `## 发版范围`) | Giữ `:18-24` (`REQUIRED_RELEASE_HEADINGS` gồm `## 发版范围`, `## 给作者看的变化`, `## 是否需要改旧项目`, `## 给维护者`, `## 验证` và `AUTHOR_WORDS`) theo `PROTECTED.md` Nhóm 1.8 & `test_validate_release_notes.py` |
| 4 | `README.md` | `:212, :275` | Ví dụ lệnh `/webnovel-query 伏笔` (`:212`) và `/webnovel-query 萧炎` (`:275`) chưa Việt hóa phần tham số tra cứu minh họa | Đổi `:212` thành `/webnovel-query "phục bút"` (khớp `skills/webnovel-query/SKILL.md:5`) và `:275` thành `/webnovel-query Tiêu Viêm` (đồng bộ với `data-agent.md` và `evals.json`) | Giữ `Infistar.cc 无限星河` (`:76-77`, tên thương hiệu), các nhãn trạng thái/thể loại song ngữ (`:243-261`) và bảng phiên bản `\| 版本 \| 主要变化 \|` + `(当前)` (`:383-385`, `sync_plugin_version.py`) |
| 5 | `webnovel-writer/scripts/run_tests.ps1` | `:50-51` | 2 dòng `Write-Host` tiếng Trung khi kiểm tra trước thư mục tạm Python thất bại | Dịch cả 2 dòng `Write-Host` sang tiếng Việt | Giữ các dòng chú thích `#` nội bộ trong `run_tests.ps1` (`:24, :32-33, :41`) |

**Kết quả quét lại sau khi sửa**: **0 mục "Sót cần dịch" còn sót lại** trong toàn bộ phạm vi Mức 1 (0 dòng văn xuôi/UI/CLI tiếng Trung ngoài danh sách bảo vệ ở cả `.py`, CSV, `.md`, `.json`, `.js`, `.jsx`, `.html`, `.yml`).

---

## 3. Nhóm "Cố ý giữ" — Thống kê sau rà soát cuối

### 3.1. Mã nguồn Python không thuộc `tests/` (48 tệp chứa string literal CJK, `hooks/` = 0)

Phân bố theo thư mục qua phân tích AST (đã loại bỏ docstrings và comments):
- `webnovel-writer/dashboard/` (1 tệp): `app.py` (`:831, :846` danh sách thư mục hợp lệ `正文`/`大纲`/`设定集`; `:848` thông báo tiếng Việt có tên 3 thư mục; `:4` docstring `'仅提供 GET 接口'` được giữ cho `run_behavior_evals.py`).
- `webnovel-writer/scripts/` (16 tệp), `webnovel-writer/scripts/data_modules/` (28 tệp), `webnovel-writer/scripts/data_modules/memory/` (2 tệp), `webnovel-writer/scripts/data_modules/write_gates/` (1 tệp):
  - **Đường dẫn & cấu trúc tệp cố định (`PROTECTED.md` Nhóm 1.1–1.2)**: `正文/`, `大纲/`, `设定集/`, `审查报告/`, `总纲.md`, `第{N}卷-详细大纲.md`, `节拍表.md`, `时间线.md`, `总纲写回.json`, bảng CSV và trường JSON tìm kiếm (`chapter_paths.py`, `chapter_outline_loader.py`, `update_master_outline.py`, `reference_search.py`, `project_phase.py`, `backup_manager.py`, `user_report.py`, `write_gates/precommit.py`, `rag_adapter.py`, `init_project.py`).
  - **Enum, regex & từ khóa phân tích ngôn ngữ (`PROTECTED.md` Nhóm 1.3–1.4)**: 15 thể loại chuẩn + `"全部"` (`genre_taxonomy.py`, `genre_aliases.py`, `validate_csv.py`, `story_system_engine.py`, `init_project.py`), loại thực thể `角色/地点/物品/势力/招式` và tầng `核心/重要/次要/装饰/支线` (`state_manager.py`, `sql_state_manager.py`, `index_manager.py`, `entity_linker.py`, `archive_manager.py`, `schemas.py`, `memory/*.py`, `memory_contract*.py`, `*projection_writer.py`), trạng thái phục bút `未回收`/`已回收` (`state_validator.py`, `update_state.py`), mẫu placeholder (`placeholder_scanner.py`), từ loại cảnh & bộ định tuyến (`style_sampler.py`, `query_router.py`), kiểm tra `| 版本 | 主要变化 |` & `(当前)` (`sync_plugin_version.py`), tiêu đề phát hành (`validate_release_notes.py`).
  - **10 nhóm dữ liệu/nội bộ truyện được duyệt giữ nguyên tại Chốt 2 (`viet-hoa/CHOT2_NGHI_NGO.md`)** trên 12 tệp Python: `context_ranker.py:23`, `config.py:222-227`, `extract_chapter_context.py:40-53,181-191`, `vector_projection_writer.py:153-212`, `override_ledger_service.py:121`, `state_manager.py:605` / `sql_state_manager.py:415` / `migrate_state_to_sqlite.py:222`, `index_debt_mixin.py:200,308,331,385,425`, `index_entity_mixin.py:966-1036` (gồm `EMPTY[暂无关系数据]`), `status_reporter.py:386-387,586-635`.
  - **Dữ liệu fixture / test nội bộ có chủ đích**: `run_behavior_evals.py:224,243-330`, `security_utils.py:559,590`.
  - **Ghi chú minh họa bắt buộc mã Hán cho CLI** (`_ASCII_LETTER_RE` trong `init_project.py:49,708-725` và `story_system_engine.py:55,597`, cộng giá trị bảng mặc định `主线/副线` ở `init_project.py:129` khớp `设定集-主角组.md`).

### 3.2. Bảng CSV tham chiếu (10 tệp — toàn bộ sạch lỗi cấu trúc)

Kiểm tra trực tiếp toàn bộ 10 tệp CSV cho thấy **0 dòng lệch cột (`col_mismatch = 0`)**, giữ nguyên **UTF-8 with BOM** cho toàn bộ 9 bảng `references/csv/*.csv` và UTF-8 không BOM cho `references/taxonomy/genre-index.csv`:
- 8/9 bảng `references/csv/*.csv` (`人设与关系.csv` [101 dòng], `写作技法.csv` [104], `命名规则.csv` [79], `场景写法.csv` [96], `桥段套路.csv` [108], `爽点与节奏.csv` [104], `金手指与设定.csv` [104]): 0 ô văn xuôi tiếng Trung; chữ Hán chỉ nằm trong `编号`, enum (`适用技能`, `层级`, `适用题材`) và cặp từ khóa BM25 song ngữ `Trung|Việt` (`关键词`, `意图与同义词`). *(Lưu ý: ngay cả `NR-001["核心摘要"]` trong `命名规则.csv` và kiểm thử `test_reference_search.py:248` đã được đồng bộ sang tiếng Việt từ Giai đoạn 1.)*
- `裁决规则.csv` (17 dòng): ngoài enum/BM25, cột `冲突裁决` giữ tên bảng CSV nội bộ (`爽点与节奏 > 场景写法 > 写作技法`, được `story_system_engine.py:427` tách theo `>` để xếp hạng `_table`).
- `题材与调性推理.csv` (26 dòng): ngoài enum/BM25/`题材/流派`/`题材别名`/`推荐*检索表`, cột `默认查询词` giữ cặp BM25 song ngữ `Trung|Việt`.
- `references/taxonomy/genre-index.csv` (56 dòng): giữ khóa chuẩn `label`, `canonical_genre`, `template_file` (`*.md`) và các nhãn/alias phân loại khớp 1-1 với 37 tệp trong `templates/genres/*.md`.

### 3.3. Tệp Markdown, JSON, JS/JSX và cấu hình/script khác trong phạm vi Mức 1 (98 tệp)

Phân bố theo nhóm thư mục:
- `README.md` (1 tệp): thương hiệu `Infistar.cc 无限星河`, chú thích song ngữ thẻ trạng thái/thể loại, và bảng `| 版本 | 主要变化 |` + `(当前)`.
- `webnovel-writer/agents` (5 tệp: 4 agent + `evals/evals.json`): giữ thẻ/đường dẫn (`正文/`, `大纲/`, `设定集/`, `审查报告/`, `风格契约`, `## 剧情摘要`, `## 伏笔`, `## 承接点`, `"危机钩"`, enum `角色|组织|地点|物品|势力`, `核心|重要|次要|装饰`) và đường dẫn/trích dẫn khớp dự án mẫu `agents/evals/files/test-project/正文/第0004章-迦南学院的考验.md` (`'吸力控制'`, `'晨光'`).
- `webnovel-writer/dashboard` (5 tệp): `src/lib/foreshadowing.js`, `src/lib/story.js`, `src/pages/CharactersPage.jsx`, `src/pages/FilesPage.jsx` giữ khóa enum SQLite/JSON nội bộ (`已回收`, `核心`, `装饰`, `支线`, `角色`, `势力`, `地点`, `法宝`, `物品`, `组织`, `招式`, 33 mã thể loại, tên thư mục thực tế `正文`/`大纲`/`设定集`) làm khóa ánh xạ sang nhãn tiếng Việt; `dashboard/frontend/design.md:143` chú thích tên loại thực thể `角色`/`势力`/`地点`.
- `webnovel-writer/references` (9 tệp): `author_error_catalog.json:50` giữ từ khóa bắt lỗi `"字段"`; các tệp `.md` (`genre-profiles.md`, `reading-power-taxonomy.md`, `shared/cool-points-guide.md`, `shared/core-constraints.md`, `csv/README.md`, `csv/genre-canonical.md`, `index/reference-gap-register.md`, `index/reference-loading-map.md`) giữ neo heading `(shuangwen)`/`(xianxia)`..., khóa bảng CSV, tên placeholder (`[待补充]`, `...（省略）...`) và thuật ngữ đối chiếu song ngữ `Việt (Trung)`.
- `webnovel-writer/scripts` (3 tệp phi-Python): `requirements.txt`, `.coveragerc` và `run_tests.ps1` chỉ giữ các dòng chú thích `#` sau ký tự comment.
- `webnovel-writer/skills` (27 tệp): giữ đường dẫn `正文/`, `大纲/`, `设定集/`, `审查报告/`, lệnh `reference_search.py --table ... --genre ...`, khóa đầu dòng `- 目标：` ... `- 反派层级：` trong `webnovel-plan/SKILL.md`, các cụm neo tương ứng `test_prompt_integrity.py` / `run_behavior_evals.py`, ví dụ cấu trúc trong `references/`, và tham chiếu `agents/evals/files/test-project/` trong `evals.json`.
- `webnovel-writer/templates` (48 tệp): `golden-finger-templates.md` + 37 tệp `templates/genres/*.md` chỉ giữ giá trị thuộc tính XML `tier="核心|重要|次要|装饰"` (hoặc chú thích song ngữ `角色 (Nhân vật)`, `势力 (Thế lực)`, `组织 (Tổ chức)`, `地点`, `法宝`); 10 tệp `templates/output/*.md` (`设定集-世界观.md`, `设定集-主角卡.md`, `设定集-女主卡.md`, `设定集-力量体系.md`, `设定集-主角组.md`, `设定集-反派设计.md`, `设定集-金手指.md`, `大纲-总纲.md`, `大纲-卷时间线.md`, `state-schema.md`) giữ đúng 25 cặp nhãn/tiêu đề bảng trong `PROTECTED.md` Nhóm 2.1, khóa `时间锚点`/`章内跨度`/`倒计时状态`/`无金手指`, và ví dụ JSON tham chiếu trong `state-schema.md`.
