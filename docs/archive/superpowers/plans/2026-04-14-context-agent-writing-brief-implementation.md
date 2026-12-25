# Implementation Plan: gom phiếu nhiệm vụ viết về Context Agent

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** để `context-agent` thành cửa vào duy nhất trước khi viết, tầng mã chỉ chuẩn bị bản nền research, cuối cùng `context-agent` theo ví dụ viết thẳng ra phiếu nhiệm vụ viết cho Step 2 dùng.

**Architecture:** không đưa bộ sinh theo mẫu vào nữa. `extract_chapter_context.py` tiếp tục lo lắp bản nền research; `context-agent` dựa vào bản nền, quy tắc cố định và ví dụ trong tài liệu để tạo thẳng phiếu nhiệm vụ viết cuối cùng; Step 2 của `webnovel-write` chỉ tiêu dùng phiếu này, không tự bổ sung quy tắc hay ráp khối trung gian nữa.

**Tech Stack:** Python 3、pytest、Markdown agent/skill prompt、`webnovel.py` CLI

---

## Cấu trúc tệp

### Tệp cần sửa

- `webnovel-writer/scripts/extract_chapter_context.py`
  - Giữ vai trò bộ lắp bản nền, không phụ trách sinh văn bản cuối
- `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`
  - Kiểm chứng trường của bản nền và khả năng xuất văn bản cũ
- `webnovel-writer/agents/context-agent.md`
  - Thu hồi trách nhiệm Step 0.5, nêu rõ xuất thẳng phiếu nhiệm vụ viết theo ví dụ
- `webnovel-writer/skills/webnovel-write/SKILL.md`
  - Xóa Step 0.5, Step 2 đổi thành chỉ tiêu dùng phiếu nhiệm vụ viết
- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
  - Khóa ranh giới prompt mới
- `webnovel-writer/skills/webnovel-write/evals/evals.json`
  - Cập nhật kỳ vọng quy trình
- `docs/guides/commands.md`
  - Cập nhật mô tả `/webnovel-write`

### Tệp cần xóa

- `webnovel-writer/scripts/data_modules/writing_brief_renderer.py`
- `webnovel-writer/scripts/data_modules/tests/test_writing_brief_renderer.py`

---

### Task 1: Bỏ hướng bộ sinh và khôi phục trách nhiệm bản nền

**Files:**
- Delete: `webnovel-writer/scripts/data_modules/writing_brief_renderer.py`
- Delete: `webnovel-writer/scripts/data_modules/tests/test_writing_brief_renderer.py`
- Modify: `webnovel-writer/scripts/extract_chapter_context.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`

- [ ] **Step 1: Xóa tệp bộ sinh**

```bash
git rm webnovel-writer/scripts/data_modules/writing_brief_renderer.py
git rm webnovel-writer/scripts/data_modules/tests/test_writing_brief_renderer.py
```

- [ ] **Step 2: Gỡ lời gọi bộ sinh trong `extract_chapter_context.py`**

```python
# webnovel-writer/scripts/extract_chapter_context.py
# Xóa:
from data_modules.writing_brief_renderer import render_writer_brief

# Xóa:
def _plugin_root() -> Path: ...
def _load_fixed_guides() -> Dict[str, str]: ...
def _extract_book_title(project_root: Path, state: Dict[str, Any]) -> str: ...
def _extract_chapter_title(outline: str, chapter_num: int) -> str: ...

# build_chapter_context_payload giữ làm đầu ra bản nền:
return {
    "chapter": chapter_num,
    "outline": outline,
    "previous_summaries": prev_summaries,
    "state_summary": state_summary,
    "context_contract_version": contract_context.get("context_contract_version"),
    "context_weight_stage": contract_context.get("context_weight_stage"),
    "story_contract": contract_context.get("story_contract", {}),
    "runtime_status": contract_context.get("runtime_status", {}),
    "latest_commit": contract_context.get("latest_commit", {}),
    "prewrite_validation": contract_context.get("prewrite_validation", {}),
    "reader_signal": contract_context.get("reader_signal", {}),
    "genre_profile": contract_context.get("genre_profile", {}),
    "writing_guidance": contract_context.get("writing_guidance", {}),
    "plot_structure": plot_structure,
    "long_term_memory": contract_context.get("long_term_memory", {}),
    "scene": contract_context.get("scene", {}),
    "core": contract_context.get("core", {}),
    "rag_assist": rag_assist,
}
```

- [ ] **Step 3: Xóa test liên quan `writer_brief`, khôi phục khẳng định đầu ra văn bản cũ**

```python
# webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
# Xóa:
def test_build_chapter_context_payload_includes_writer_brief(...): ...
def test_render_text_returns_writer_brief_instead_of_old_audit_sections(...): ...

# Giữ:
def test_render_text_contains_writing_guidance_section(...): ...
def test_render_text_contains_contract_first_runtime_section(...): ...
```

- [ ] **Step 4: Chạy test xác nhận chuỗi bản nền trở lại bình thường**

Run:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py -q --no-cov
```

Expected:

```text
Đạt hết, 0 thất bại
```

- [ ] **Step 5: Commit phần này**

```bash
git add webnovel-writer/scripts/extract_chapter_context.py \
        webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py
git commit -m "refactor: keep chapter context as research draft only"
```

---

### Task 2: Để `context-agent` xuất thẳng phiếu nhiệm vụ viết theo ví dụ

**Files:**
- Modify: `webnovel-writer/agents/context-agent.md`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Bổ sung test tĩnh trước, khóa đầu ra dẫn dắt bằng ví dụ**

```python
# webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
def test_context_agent_loads_fixed_guides_and_outputs_writer_brief():
    text = (AGENTS_DIR / "context-agent.md").read_text(encoding="utf-8")
    assert "core-constraints.md" in text
    assert "anti-ai-guide.md" in text
    assert "phiếu nhiệm vụ viết" in text
    assert "### Ví dụ" in text
    assert "Bây giờ bạn viết chương 47 'Dò xét phường thị' của truyện 'Phàm Nhân Tu Tiên Truyện'." in text
    assert "Prompt viết thẳng Step 2" not in text
    assert "Context Contract" not in text
```

- [ ] **Step 2: Sửa `context-agent.md`**

```md
### webnovel-writer/agents/context-agent.md

## 8. Định dạng đầu ra

Cuối cùng chỉ xuất một phiếu nhiệm vụ viết.

Phiếu cố định viết thành năm đoạn, mỗi đoạn nên đan nguồn dữ liệu nào xem giải thích và ví dụ bên dưới.

### 1. Lời ủy thác mở đầu
### 2. Câu chuyện của chương này
### 3. Nhân vật của chương này
### 4. Chương này viết thế nào cho thuận
### 5. Chương này khép ở đâu

### Ví dụ

Bây giờ bạn viết chương 47 'Dò xét phường thị' của truyện 'Phàm Nhân Tu Tiên Truyện'.
...
Để độc giả mang theo câu hỏi "rốt cuộc người này là ai" mà lật sang chương sau.
```

- [ ] **Step 3: Chạy test tĩnh**

Run:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov
```

Expected:

```text
Các khẳng định liên quan đều đạt
```

- [ ] **Step 4: Commit phần này**

```bash
git add webnovel-writer/agents/context-agent.md \
        webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "feat: make context agent write briefs from example"
```

---

### Task 3: Gom mạch chính `/webnovel-write`

**Files:**
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/skills/webnovel-write/evals/evals.json`
- Modify: `docs/guides/commands.md`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Bổ sung test tĩnh trước, khóa quy trình mới**

```python
# webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
def test_webnovel_write_skill_routes_step2_through_writing_brief():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "phiếu nhiệm vụ viết" in text
    assert "context-agent" in text
    assert "Step 0.5" not in text
    assert 'cat "${SKILL_ROOT}/../../references/shared/core-constraints.md"' not in text
    assert 'cat "${SKILL_ROOT}/references/anti-ai-guide.md"' not in text
```

- [ ] **Step 2: Sửa `webnovel-write/SKILL.md`**

```md
### Step 1: Gọi Context Agent sinh phiếu nhiệm vụ viết

### Step 2: Phác thảo chính văn

Yêu cầu cứng:
- Step 2 chỉ dựa vào phiếu nhiệm vụ viết do Step 1 sinh ra để phác thảo chính văn
- Step 2 không nạp trực tiếp `core-constraints.md` nữa
- Step 2 không nạp trực tiếp `anti-ai-guide.md` nữa
- Step 2 không tự ráp khối trung gian hay khối viết thẳng bản cũ nữa
```

- [ ] **Step 3: Sửa eval và tài liệu lệnh**

```json
// webnovel-writer/skills/webnovel-write/evals/evals.json
"expected_output": "Hoàn thành trọn quy trình Step 1 tới Step 6, context-agent sinh phiếu nhiệm vụ viết trước, rồi phác thảo chính văn chương 4..."
```

```md
### docs/guides/commands.md

Chạy trọn quy trình sáng tác chương (`context-agent` research trước và sinh phiếu nhiệm vụ viết → phác thảo chính văn theo phiếu → thẩm định → trau chuốt → ghi dữ liệu xuống đĩa).
```

- [ ] **Step 4: Chạy test tĩnh**

Run:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov
```

Expected:

```text
Các khẳng định liên quan đều đạt
```

- [ ] **Step 5: Commit phần này**

```bash
git add webnovel-writer/skills/webnovel-write/SKILL.md \
        webnovel-writer/skills/webnovel-write/evals/evals.json \
        docs/guides/commands.md \
        webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "feat: make write step consume only final brief"
```

---

### Task 4: Kiểm chứng hồi quy

**Files:**
- Test: `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`
- Test: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Chạy test hồi quy**

Run:

```bash
python -m pytest \
  webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py \
  webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py \
  -q --no-cov
```

Expected:

```text
Đạt hết, 0 thất bại
```

- [ ] **Step 2: Tự kiểm bằng grep**

Run:

```bash
rg -n "Step 0\\.5|writing_brief_renderer|test_writing_brief_renderer|Context Contract|Prompt viết thẳng Step 2|cat \\\"\\$\\{SKILL_ROOT\\}/../../references/shared/core-constraints.md\\\"|cat \\\"\\$\\{SKILL_ROOT\\}/references/anti-ai-guide.md\\\"" \
  webnovel-writer \
  docs/guides/commands.md
```

Expected:

```text
Ngoài ghi chép lịch sử trong tài liệu kế hoạch, không còn sót trong mã nghiệp vụ
```

---

## Kiểm tra độ phủ

Kế hoạch này phủ phương án thật hiện tại:

1. Tầng mã chỉ chuẩn bị bản nền
2. `context-agent` viết thẳng phiếu nhiệm vụ theo ví dụ
3. Step 2 của `/webnovel-write` chỉ tiêu dùng phiếu nhiệm vụ
4. Không dùng bộ sinh theo mẫu nữa
5. `anti-ai-guide.md` và `core-constraints.md` vẫn tồn tại, nhưng do `context-agent` hấp thụ rồi viết lại

## Tự kiểm

- Đã gỡ hướng bộ sinh theo mẫu
- Không còn đòi bảng ánh xạ trường
- Khớp hướng hiện thực chưa commit hiện tại
