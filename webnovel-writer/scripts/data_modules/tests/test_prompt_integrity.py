#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Kiểm tra tĩnh tính toàn vẹn của Prompt.

Kiểm tra cấu trúc, tham chiếu, lệnh CLI... của agents/*.md và skills/*/SKILL.md,
không cần gọi LLM, có thể đưa vào CI.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Đường dẫn cơ sở
# ---------------------------------------------------------------------------

PLUGIN_ROOT = Path(__file__).resolve().parent.parent.parent.parent
AGENTS_DIR = PLUGIN_ROOT / "agents"
SKILLS_DIR = PLUGIN_ROOT / "skills"
REFERENCES_DIR = PLUGIN_ROOT / "references"
SCRIPTS_DIR = PLUGIN_ROOT / "scripts"

AGENT_FILES = sorted(AGENTS_DIR.glob("*.md"))
SKILL_FILES = sorted(SKILLS_DIR.glob("*/SKILL.md"))
ALL_PROMPT_FILES = AGENT_FILES + SKILL_FILES
AUTHOR_REPORT_SKILLS = (
    "webnovel-init",
    "webnovel-plan",
    "webnovel-write",
    "webnovel-review",
)
SUBAGENT_RUN_FIELDS = (
    '"status": "completed | partial | failed | skipped"',
    '"problems": []',
    '"auto_handled": []',
    '"needs_user_action": false',
    '"duration_ms": 0',
    '"outputs": []',
)
SUBAGENT_PROMPT_FILES = (
    "context-agent.md",
    "reviewer.md",
    "data-agent.md",
    "deconstruction-agent.md",
)

# Các lệnh con đăng ký trong webnovel.py (trích từ add_parser)
REGISTERED_CLI_SUBCOMMANDS = {
    "where", "preflight", "project-status", "doctor", "write-gate", "projections", "user-report",
    "run-ledger", "run-log", "use", "localize-project",
    "index", "state", "rag", "style", "entity", "context", "memory",
    "migrate", "status", "update-state", "backup", "archive",
    "init", "extract-context", "memory-contract", "project-memory", "review-pipeline",
    "placeholder-scan", "master-outline-sync",
    "story-system", "chapter-commit", "story-events", "knowledge",
}


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _extract_frontmatter(text: str) -> dict:
    """Trích YAML frontmatter thành dict."""
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return {}
    result = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            result[key.strip()] = value.strip()
    return result


def _extract_referenced_paths(text: str, base_dir: Path) -> list[tuple[str, Path]]:
    """Trích các đường dẫn tệp được tham chiếu trong markdown (references/, skills/, agents/...).

    Trả về danh sách (raw_ref, resolved_path).
    """
    refs = []
    # Khớp đường dẫn tương đối như `references/xxx.md`, `../../references/xxx.md`, `skills/xxx`
    for m in re.finditer(r'[`"]((?:\.\./)*(?:references|skills|agents)/[^\s`"]+\.md)[`"]', text):
        raw = m.group(1)
        resolved = (base_dir / raw).resolve()
        refs.append((raw, resolved))
    # Khớp đường dẫn liệt kê trong đoạn references (không có dấu nháy)
    for m in re.finditer(r'^- `((?:\.\./)*(?:references|skills|agents)/[^\s`]+\.md)`', text, re.MULTILINE):
        raw = m.group(1)
        resolved = (base_dir / raw).resolve()
        refs.append((raw, resolved))
    return refs


def _extract_cli_subcommands(text: str) -> list[str]:
    """Trích các lệnh con webnovel.py được gọi trong prompt."""
    cmds = set()
    for m in re.finditer(r'webnovel\.py["\s]+--project-root\s+[^\s]+\s+([a-z][\w-]*)', text):
        cmd = m.group(1)
        cmds.add(cmd)
    return sorted(cmds)


# ---------------------------------------------------------------------------
# 1. Tính toàn vẹn của Frontmatter
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("agent_file", AGENT_FILES, ids=lambda f: f.name)
def test_agent_frontmatter_complete(agent_file: Path):
    """Mỗi agent phải có name, description, tools."""
    fm = _extract_frontmatter(_read_text(agent_file))
    assert "name" in fm, f"{agent_file.name}: thiếu name"
    assert "description" in fm, f"{agent_file.name}: thiếu description"
    assert "tools" in fm, f"{agent_file.name}: thiếu tools"


@pytest.mark.parametrize("skill_file", SKILL_FILES, ids=lambda f: f.parent.name)
def test_skill_frontmatter_complete(skill_file: Path):
    """Mỗi skill phải có name, description."""
    fm = _extract_frontmatter(_read_text(skill_file))
    assert "name" in fm, f"{skill_file.parent.name}: thiếu name"
    assert "description" in fm, f"{skill_file.parent.name}: thiếu description"


# ---------------------------------------------------------------------------
# 2. Cấu trúc mẫu của Agent (≥4 mục)
# ---------------------------------------------------------------------------

EXPECTED_AGENT_SECTIONS = [
    "1.",
    "2.",
    "3.",
    "4.",
]


@pytest.mark.parametrize("agent_file", AGENT_FILES, ids=lambda f: f.name)
def test_agent_template_structure(agent_file: Path):
    """Mỗi agent có ít nhất 4 mục đánh số (§12.2 nới lỏng: không ép đủ 8 mục, tránh để mục rỗng cho qua test)."""
    text = _read_text(agent_file)
    missing = []
    for section in EXPECTED_AGENT_SECTIONS:
        # Khớp "## 1. Danh tính và mục tiêu" hoặc "## 2. Công cụ và script khả dụng" (cho phép hậu tố)
        pattern = rf"^## {re.escape(section)}"
        if not re.search(pattern, text, re.MULTILINE):
            missing.append(section)
    assert not missing, f"{agent_file.name}: thiếu mục {missing}"


# ---------------------------------------------------------------------------
# 3. Tính toàn vẹn của tham chiếu
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("prompt_file", ALL_PROMPT_FILES, ids=lambda f: f.name)
def test_all_references_exist(prompt_file: Path):
    """Mọi đường dẫn tệp được tham chiếu trong prompt phải tồn tại thật."""
    text = _read_text(prompt_file)
    base_dir = prompt_file.parent
    refs = _extract_referenced_paths(text, base_dir)
    missing = []
    for raw, resolved in refs:
        if not resolved.exists():
            missing.append(raw)
    assert not missing, f"{prompt_file.name}: tham chiếu tới tệp không tồn tại {missing}"


# ---------------------------------------------------------------------------
# 4. Tính hợp lệ của lệnh CLI
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("prompt_file", ALL_PROMPT_FILES, ids=lambda f: f.name)
def test_cli_commands_valid(prompt_file: Path):
    """Mọi lệnh con webnovel.py trong prompt phải có trong bảng đăng ký CLI."""
    text = _read_text(prompt_file)
    cmds = _extract_cli_subcommands(text)
    # Loại trừ ngoại lệ đã biết (ví dụ lệnh workflow của webnovel-review chờ tái cấu trúc)
    skill_name = prompt_file.parent.name
    exceptions = _KNOWN_CLI_EXCEPTIONS.get(skill_name, set())
    invalid = [c for c in cmds if c not in REGISTERED_CLI_SUBCOMMANDS and c not in exceptions]
    assert not invalid, f"{prompt_file.name}: dùng lệnh con CLI chưa đăng ký {invalid}"


# ---------------------------------------------------------------------------
# 5. Tính nhất quán với Review Schema
# ---------------------------------------------------------------------------

def test_review_schema_consistency():
    """Trường trong định dạng đầu ra của reviewer.md phải khớp với định nghĩa trong review_schema.py."""
    reviewer_text = _read_text(AGENTS_DIR / "reviewer.md")

    # Trích trường issue từ ví dụ JSON trong reviewer.md
    issue_fields_in_prompt = set()
    json_block = re.search(r'"issues":\s*\[\s*\{([^}]+)\}', reviewer_text, re.DOTALL)
    if json_block:
        for m in re.finditer(r'"(\w+)":', json_block.group(1)):
            issue_fields_in_prompt.add(m.group(1))

    # Trích trường ReviewIssue từ review_schema.py
    schema_path = SCRIPTS_DIR / "data_modules" / "review_schema.py"
    schema_text = _read_text(schema_path)
    schema_fields = set()
    in_review_issue = False
    for line in schema_text.splitlines():
        if "class ReviewIssue" in line:
            in_review_issue = True
            continue
        if in_review_issue:
            if line.strip().startswith("class ") or line.strip().startswith("def "):
                break
            m = re.match(r"\s+(\w+):\s+", line)
            if m:
                schema_fields.add(m.group(1))

    # Trường trong prompt reviewer phải là tập con của trường trong schema
    assert issue_fields_in_prompt, "không trích được trường issue từ reviewer.md"
    assert schema_fields, "không trích được trường từ review_schema.py"
    extra = issue_fields_in_prompt - schema_fields
    assert not extra, f"reviewer.md có trường không nằm trong review_schema.py: {extra}"
    assert "blocking_count" in reviewer_text
    assert "issues_count" in reviewer_text


# ---------------------------------------------------------------------------
# 6. Không còn tham chiếu sót (tệp đã xóa)
# ---------------------------------------------------------------------------

KNOWN_DELETED_FILES = [
    "step-1.5-contract.md",
    "step-3-review-gate.md",
    "step-5-debt-switch.md",
    "workflow-details.md",
    "checker-output-schema.md",
    "workflow_manager.py",
    "webnovel-resume",
    "golden_three_checker.py",
    "snapshot_manager.py",
]

_KNOWN_CLI_EXCEPTIONS = {}


@pytest.mark.parametrize("prompt_file", ALL_PROMPT_FILES, ids=lambda f: f.name)
def test_no_stale_references(prompt_file: Path):
    """Không được tham chiếu tệp đã biết là bị xóa."""
    text = _read_text(prompt_file)
    found = [name for name in KNOWN_DELETED_FILES if name in text]
    assert not found, f"{prompt_file.name}: còn sót tham chiếu tới tệp đã xóa {found}"


def test_webnovel_review_skill_uses_unified_reviewer_pipeline():
    """webnovel-review phải dùng chung chuỗi reviewer + review-pipeline với webnovel-write."""
    skill_text = _read_text(SKILLS_DIR / "webnovel-review" / "SKILL.md")

    assert "`reviewer`" in skill_text
    assert "Use the Agent tool to run `webnovel-writer:reviewer`" in skill_text
    assert "subagent_type:" not in skill_text
    assert "review-pipeline" in skill_text
    assert ".webnovel/tmp/review_results.json" in skill_text
    assert ".webnovel/tmp/review_metrics.json" in skill_text

    for legacy_agent in (
        "consistency-checker",
        "continuity-checker",
        "ooc-checker",
        "reader-pull-checker",
        "high-point-checker",
        "pacing-checker",
    ):
        assert legacy_agent not in skill_text

    assert " workflow " not in skill_text


def test_active_skills_use_agent_tool_name_not_legacy_task():
    """Claude Code 2.1.63+ đổi tên công cụ Task thành Agent; các skill đang dùng không được khai báo Task nữa."""
    for skill_file in SKILL_FILES:
        text = _read_text(skill_file)
        fm = _extract_frontmatter(text)
        allowed_tools = fm.get("allowed-tools", "")
        assert "Task" not in allowed_tools, f"{skill_file.parent.name}: allowed-tools vẫn khai báo Task"
        assert "gọi qua `Task`" not in text, (
            f"{skill_file.parent.name}: vẫn mô tả lời gọi Task kiểu mềm"
        )
        assert "Phải gọi `Task`" not in text, (
            f"{skill_file.parent.name}: vẫn yêu cầu tên công cụ Task cũ"
        )


def test_webnovel_write_skill_uses_explicit_agent_invocation_templates():
    """Subagent then chốt phải được gọi tường minh qua công cụ Agent theo tên đăng ký webnovel-writer:X; không dùng khối hàm giả subagent_type nữa (plan §4.4.2/§8.4)."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    fm = _extract_frontmatter(text)

    assert "Agent" in fm.get("allowed-tools", "")
    for subagent in ("context-agent", "reviewer", "data-agent"):
        assert f"webnovel-writer:{subagent}" in text, f"thiếu lời gọi tường minh theo tên đăng ký của {subagent}"
    assert "subagent_type:" not in text, "không được dùng khối gọi hàm giả subagent_type nữa"
    assert "không được để luồng chính trả lời miệng thay cho output của subagent" in text


@pytest.mark.parametrize("skill_name", AUTHOR_REPORT_SKILLS)
def test_main_skills_define_author_friendly_final_report_contract(skill_name: str):
    """Bốn Skill chính phải có hợp đồng trạng thái tổng thân thiện với tác giả + báo cáo cuối ba phần."""
    text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")

    assert "Khế ước báo cáo cuối thân thiện với tác giả" in text
    assert "Trạng thái chung: Đã hoàn thành / Hoàn thành một phần / Cần bạn xử lý / Chưa hoàn thành" in text
    for section in (
        "I. Tệp đã tạo và tình trạng hoàn thành",
        "II. Vấn đề gặp phải và thời gian xử lý bất thường",
        "III. Đề xuất bước tiếp theo",
    ):
        assert section in text, f"{skill_name}: thiếu mục báo cáo cuối {section}"
    for issue_type in ("Đã tự động xử lý", "Đề xuất xác nhận", "Bắt buộc xử lý"):
        assert issue_type in text, f"{skill_name}: thiếu phân loại bất thường {issue_type}"
    assert "ngôn ngữ hành động rõ việc" in text
    assert "câu lệnh sao chép dùng ngay" in text
    assert "/webnovel-doctor" in text
    assert "Không ghi thống kê token" in text


def test_write_skill_final_report_covers_commit_projection_and_backup():
    """Báo cáo cuối của bước viết chương phải bao phủ chính văn, thẩm định, data artifacts, commit, projection, backup."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    for required in (
        "Đường dẫn tệp chính văn",
        "Đường dẫn báo cáo thẩm định",
        ".webnovel/tmp/review_results.json",
        ".webnovel/tmp/fulfillment_result.json",
        ".webnovel/tmp/disambiguation_result.json",
        ".webnovel/tmp/extraction_result.json",
        ".story-system/commits/chapter_{NNN}.commit.json",
        "Trạng thái cập nhật state / index / summary / memory / vector",
        "Trạng thái sao lưu",
        "Có thể viết tiếp chương sau hay chưa",
    ):
        assert required in text
    assert "chapter-commit rejected" in text
    assert 'trạng thái cuối không được ghi "Đã hoàn thành"' in text
    assert "--fast" in text and "--minimal" in text
    assert "projection retry" in text


def test_review_skill_final_report_covers_metrics_and_blocking_decision():
    """Báo cáo cuối của bước thẩm định phải bao phủ báo cáo, metrics, số blocking và trạng thái phán quyết của người dùng."""
    text = _read_text(SKILLS_DIR / "webnovel-review" / "SKILL.md")
    for required in (
        "Tệp báo cáo thẩm định",
        ".webnovel/tmp/review_results.json",
        ".webnovel/tmp/review_metrics.json",
        "review_metrics",
        "Số lượng vấn đề gây chặn",
        "Trạng thái phán quyết của bạn",
        "Nếu không có vấn đề gây chặn, khẳng định rõ có thể tiếp tục viết chương sau",
    ):
        assert required in text
    assert "Khi có vấn đề `blocking` mà bạn chưa chọn phương án xử lý" in text
    assert 'trạng thái cuối là "Cần bạn xử lý"' in text


def test_main_skills_record_subagent_run_summaries_for_agent_calls():
    """Sau khi gọi Agent, Skill chính phải ghi tổng hợp SubagentRun để báo cáo cuối sử dụng."""
    expected = {
        "webnovel-init": ("deconstruction-agent",),
        "webnovel-write": ("context-agent", "reviewer", "data-agent"),
        "webnovel-review": ("reviewer",),
    }

    for skill_name, agents in expected.items():
        text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")
        assert "SubagentRun" in text, f"{skill_name}: thiếu hợp đồng tổng hợp SubagentRun"
        for field in SUBAGENT_RUN_FIELDS:
            assert field in text, f"{skill_name}: thiếu trường SubagentRun {field}"
        for agent_name in agents:
            assert f'"name": "{agent_name}"' in text, (
                f"{skill_name}: thiếu name SubagentRun của {agent_name}"
            )
    plan_text = _read_text(SKILLS_DIR / "webnovel-plan" / "SKILL.md")
    assert "SubagentRun" not in plan_text, "webnovel-plan hiện không gọi Agent, không được bịa SubagentRun"


@pytest.mark.parametrize("agent_file_name", SUBAGENT_PROMPT_FILES)
def test_agents_expose_subagent_run_summary_signals_without_changing_outputs(agent_file_name: str):
    """Agent prompt phải lộ ra tín hiệu tổng hợp được, nhưng không được ghi SubagentRun vào sản phẩm gốc."""
    text = _read_text(AGENTS_DIR / agent_file_name)

    assert "Tín hiệu có thể tổng hợp cho SubagentRun" in text
    for field in ("`status`", "`problems`", "`auto_handled`", "`needs_user_action`", "`duration_ms`", "`outputs`"):
        assert field in text, f"{agent_file_name}: thiếu trường tổng hợp được {field}"
    assert "Luồng chính" in text and "ghi nhận" in text

    if agent_file_name == "reviewer.md":
        assert "Không ghi `SubagentRun` vào JSON của `reviewer`" in text
    elif agent_file_name == "data-agent.md":
        assert "Không ghi `SubagentRun` vào ba artifact" in text
    elif agent_file_name == "deconstruction-agent.md":
        assert "Không ghi `SubagentRun` vào tầng ngoài cùng của `init_reference_research`" in text
    elif agent_file_name == "context-agent.md":
        assert "Không ghi `SubagentRun` JSON vào phiếu nhiệm vụ" in text


@pytest.mark.parametrize("skill_name", AUTHOR_REPORT_SKILLS)
def test_main_skills_define_author_friendly_progress_and_recovery_contract(skill_name: str):
    """Bốn Skill chính phải có nhắc tiến trình, xác nhận ít làm phiền, khôi phục khi kẹt và ranh giới log."""
    text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")

    for required in (
        "Khế ước nhắc tiến trình và khôi phục thân thiện với tác giả",
        "Nhắc tiến trình",
        "Chiến lược xác nhận ít làm phiền",
        "lựa chọn giới hạn",
        "Khi bị kẹt phải nêu rõ",
        "điểm kẹt",
        "phần đã hoàn thành",
        "gợi ý khôi phục",
        ".webnovel/logs/run_last.log",
        "run-log",
        "user-report",
    ):
        assert required in text, f"{skill_name}: thiếu hợp đồng tiến trình/khôi phục {required}"
    assert "không xuất trực tiếp JSON thô" in text


def test_write_skill_progress_nodes_are_author_friendly_and_limited():
    """Các nút tiến trình khi viết chương phải nén còn không quá 6 giai đoạn mà tác giả hiểu được."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    marker = "Các chặng viết chương (tối đa 6 chặng):"
    assert marker in text
    section = text[text.find(marker): text.find("## Cổng kiểm tra đủ điều kiện")]
    nodes = re.findall(r"^\d+\.\s+(.+)$", section, flags=re.MULTILINE)
    assert 1 <= len(nodes) <= 6
    for forbidden in ("write-gate", "chapter-commit", "projection_status", "artifact", "schema"):
        assert forbidden not in "\n".join(nodes)
    for friendly in (
        "Kiểm tra môi trường dự án",
        "Thu thập căn cứ viết chương",
        "Viết nháp chính văn",
        "Kiểm tra bản viết",
        "Lưu dữ kiện cốt truyện chương",
        "Commit và sao lưu",
    ):
        assert any(friendly in node for node in nodes), f"thiếu nút thân thiện với tác giả {friendly}"


def test_write_skill_resume_contract_uses_runtime_ledger_and_confirmation_boundaries():
    """Chạy lại viết chương phải tra điểm dừng đáng tin trước, và dừng xác nhận ở chỗ có rủi ro ghi đè."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    for required in (
        "run-ledger write-resume",
        "điểm dừng tin cậy",
        "chính văn đã bị sửa tay",
        "dàn ý chương được cập nhật muộn hơn chính văn",
        "chương này đã accepted",
        "giữ nguyên chính văn hiện tại / viết nháp lại / chỉ xem trạng thái",
        "không được ghi đè phần tác giả đã sửa tay",
    ):
        assert required in text


def test_story_system_runtime_contract_commands_exist():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "story-system" in text
    assert "--emit-runtime-contracts" in text


def test_webnovel_write_skill_uses_chapter_commit_as_step5_mainline():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "chapter-commit" in text
    assert "CHAPTER_COMMIT" in text
    assert "state process-chapter" not in text


def test_webnovel_write_skill_uses_project_root_backup_not_bare_git_add():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "webnovel.py" in text
    assert "--project-root \"${PROJECT_ROOT}\" backup" in text
    assert "git add ." not in text


def test_webnovel_query_skill_prefers_story_system_and_memory_contract():
    text = (SKILLS_DIR / "webnovel-query" / "SKILL.md").read_text(encoding="utf-8")
    assert "memory-contract load-context" in text
    assert ".story-system/" in text
    assert 'cat "$PROJECT_ROOT/.webnovel/state.json"' not in text


def test_context_agent_prefers_contract_and_latest_commit_mainline():
    text = (AGENTS_DIR / "context-agent.md").read_text(encoding="utf-8")
    assert "story_contracts" in text or ".story-system/" in text
    assert "CHAPTER_COMMIT" in text or "chapter-commit" in text
    assert "load-context" in text


def test_context_agent_loads_fixed_guides_and_outputs_writer_brief():
    text = (AGENTS_DIR / "context-agent.md").read_text(encoding="utf-8")
    # core-constraints và anti-ai-guide đã được đưa vào mục "luật sắt khi viết"
    assert "Thiết luật viết lách" in text or "Anti-AI" in text
    assert "phiếu nhiệm vụ viết chương" in text
    assert "viết thẳng prompt ở Step 2" not in text
    assert "Context Contract" not in text


def test_agents_do_not_name_nonexistent_writing_dna_files():
    for filename in ("context-agent.md", "reviewer.md"):
        text = (AGENTS_DIR / filename).read_text(encoding="utf-8")
        assert "P20_WRITING_DNA" not in text
        assert "WRITING_DNA.md" not in text
        assert ".claude/rules/P20_" not in text


def test_data_agent_is_described_as_extraction_only_not_direct_write_mainline():
    text = (AGENTS_DIR / "data-agent.md").read_text(encoding="utf-8")
    assert "chapter-commit" in text
    assert "extraction_result.json" in text
    assert "planned_nodes" in text
    assert "missed_nodes" in text
    assert "pending" in text
    assert "event_id" in text
    assert "event_type" in text
    assert "subject" in text
    assert "ghi trực tiếp vào index.db và state.json" not in text
    assert "ghi trực tiếp vào index.db và state.json" not in text
    for forbidden in (
        "chỉ mục vector RAG",
        "chỉ mục vector RAG",
        "observability",
        "đã ghi chỉ mục cảnh",
        "chỉ mục phân cảnh đã ghi",
        "lập chỉ mục thất bại",
        "ghi chỉ mục thất bại",
    ):
        assert forbidden not in text, f"data-agent.md không được giữ ngữ nghĩa ghi projection: {forbidden}"
    # data-agent không được mang lệnh chapter-commit chạy được (commit là cửa nộp dữ kiện của luồng chính, data-agent chỉ tạo artifact)
    assert not re.search(r"webnovel\.py[^\n]+chapter-commit", text), (
        "data-agent.md không được có lệnh webnovel.py ... chapter-commit chạy được"
    )


# (Đã bỏ theo plan §12.2) test_webnovel_write_data_agent_prompt_requires_extraction_schema:
# test đó đòi Skill chính viết nguyên văn tên trường schema của data artifact, trái với tiêu chí một. Việc bảo đảm trường schema đã chuyển sang
# phía sinh data-agent.md (test_data_agent_is_described_as_extraction_only_not_direct_write_mainline)
# + ca âm tính của precommit (Task 7). Skill chính không nhúng schema dài nữa.


def test_dashboard_and_plan_skills_surface_story_runtime_mainline():
    dashboard_text = (SKILLS_DIR / "webnovel-dashboard" / "SKILL.md").read_text(encoding="utf-8")
    plan_text = (SKILLS_DIR / "webnovel-plan" / "SKILL.md").read_text(encoding="utf-8")
    assert "story-runtime/health" in dashboard_text
    assert ".story-system/" in plan_text


def test_webnovel_write_skill_routes_step2_through_writing_brief():
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "phiếu nhiệm vụ viết chương" in text
    assert "context-agent" in text
    assert "Step 0.5" not in text
    assert 'cat "${SKILL_ROOT}/../../references/shared/core-constraints.md"' not in text
    assert 'cat "${SKILL_ROOT}/references/anti-ai-guide.md"' not in text


def test_context_agent_and_write_skill_form_isolated_write_chain():
    context_text = (AGENTS_DIR / "context-agent.md").read_text(encoding="utf-8")
    skill_text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")

    assert "phiếu nhiệm vụ viết chương" in context_text
    assert "phiếu nhiệm vụ viết chương" in skill_text
    assert "context-agent" in skill_text
    assert "Context Contract" not in context_text
    assert "viết thẳng prompt ở Step 2" not in context_text


def test_no_direct_state_writes_in_write_skill():
    """webnovel-write SKILL.md không được có lời gọi set-chapter-status."""
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "state set-chapter-status" not in text, (
        "webnovel-write không được gọi trực tiếp state set-chapter-status, "
        "chapter_status do state_projection_writer tự đẩy tiến lúc commit"
    )


def test_no_direct_state_writes_in_agents():
    """Thư mục agents không được có chỉ dẫn ghi trực tiếp state/index."""
    for agent_file in AGENT_FILES:
        text = _read_text(agent_file)
        assert "state set-chapter-status" not in text, (
            f"{agent_file.name}: không được gọi trực tiếp state set-chapter-status"
        )


def test_deconstruction_agent_preserves_init_handoff_and_boundaries():
    """reference deconstruction must remain extraction-only and init-scoped."""
    text = _read_text(AGENTS_DIR / "deconstruction-agent.md")

    assert "init_reference_research" in text
    assert ".webnovel/tmp/reference_analyses/<safe-title>/" not in text
    assert "không ghi bất kỳ tệp nào" in text
    assert "không được ghi `_progress.md`" in text
    assert "resume_state" in text
    assert "tools: Read, Grep, Bash" in text
    assert "chế độ nhanh" in text
    assert "chế độ sâu" in text
    assert "ba chương vàng" in text
    assert "nút tình tiết" in text
    assert "cổng kiểm tra chất lượng" in text
    assert "không được dựa vào trí nhớ" in text
    assert "khung điều kiện" in text
    assert "chuỗi cảm xúc" in text
    assert "ranh giới mô-típ cốt lõi" in text

    for field in (
        "reader_promise",
        "opening_hook_patterns",
        "cool_point_loops",
        "protagonist_patterns",
        "antagonist_pressure_patterns",
        "pacing_notes",
        "borrowable_structures",
        "do_not_copy",
        "differentiation_requirements",
        "init_candidates",
        "quality",
        "resume_state",
        "orphan_plot_fallback",
        "canon_contamination_warnings",
    ):
        assert f'"{field}"' in text

    for forbidden_path in (
        ".story-system/",
        "Thiết-lập/",
        "Dàn-ý/",
        "Chính-văn/",
        ".webnovel/",
    ):
        assert forbidden_path in text

    assert "Không ghi `idea_bank.json`" in text
    assert "sau khi người dùng xác nhận" in text
    assert "MIT License attribution" not in text


def test_webnovel_init_deconstruction_wiring_keeps_confirmation_gate():
    """init may consume only confirmed, transformed reference patterns."""
    text = _read_text(SKILLS_DIR / "webnovel-init" / "SKILL.md")

    assert "Use the Agent tool to run `webnovel-writer:deconstruction-agent`" in text
    assert "subagent_type:" not in text
    assert "Step 1.5: Hỏi nguồn cảm hứng" in text
    assert "Trước khi bước vào thu thập hạt nhân câu chuyện" in text
    assert "Không mặc định phân tích truyện mẫu (tách sách)" in text
    assert "Bạn muốn bắt đầu nguồn cảm hứng cho bộ truyện này từ đâu" in text
    assert "init_reference_research" in text
    assert "đối tượng JSON init_reference_research" in text
    assert ".webnovel/tmp/reference_analyses/<safe-title>/" not in text
    assert "project_root=${PROJECT_ROOT" not in text
    assert "không ghi bất kỳ tệp nào" in text
    assert "không được để luồng chính init trả lời miệng thay cho kết quả phân rã" in text
    assert "`quality`" in text
    assert "`quality.passed=false`" in text
    assert "`confidence < 0.85`" in text

    for handoff_field in (
        "reader_promise",
        "opening_hook_patterns",
        "cool_point_loops",
        "protagonist_patterns",
        "antagonist_pressure_patterns",
        "pacing_notes",
        "borrowable_structures",
        "differentiation_requirements",
        "init_candidates",
    ):
        assert handoff_field in text

    for forbidden_path in (
        "idea_bank.json",
        ".story-system",
        "Thiết-lập",
        "Dàn-ý",
        "Chính-văn",
        ".webnovel/state.json",
    ):
        assert forbidden_path in text

    assert "trước khi người dùng xác nhận" in text
    assert "Step 2–6 chỉ được dùng các mô thức đã được người dùng xác nhận và đã biến đổi thành cách thể hiện khác biệt cho bộ truyện này" in text
    assert "Tổng hợp các nguồn cảm hứng đã xác nhận ở Step 1.5" in text


# ---------------------------------------------------------------------------
# 7. Lằn ranh đỏ xuyên tầng loại A: khẳng định ở cấp hành vi/hợp đồng (canh giữ Phase 0)
#    Các khẳng định này canh giữ lằn ranh nghiệp vụ "đã hiện thực", tất cả phải xanh. Ưu tiên khẳng định bất biến về cấu trúc
#    (lệnh có tồn tại/đúng thứ tự, schema của nút, tham số thật được đưa vào biến), không so khớp câu chữ dễ vỡ.
# ---------------------------------------------------------------------------

# Lằn ranh A-2: placeholder-scan phải xuất hiện ở nút then chốt của cả hai tầng plan và write.
def test_placeholder_scan_runs_in_both_plan_and_write_skills():
    """Lằn ranh 2: plan và write đều phải gọi tường minh placeholder-scan CLI."""
    plan_text = _read_text(SKILLS_DIR / "webnovel-plan" / "SKILL.md")
    write_text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    for name, text in (("webnovel-plan", plan_text), ("webnovel-write", write_text)):
        cmds = _extract_cli_subcommands(text)
        assert "placeholder-scan" in cmds, (
            f"{name}: nút then chốt thiếu lời gọi placeholder-scan CLI"
        )


# Lằn ranh A-3: làm mới story-system cấp chương phải truyền biến CHAPTER_GOAL thật,
# không được dùng văn bản giữ chỗ như {Mục tiêu chương} / Chương N mục tiêu chương làm positional query.
@pytest.mark.parametrize("skill_name", ["webnovel-plan", "webnovel-write"])
def test_story_system_chapter_refresh_uses_real_goal_not_placeholder_query(skill_name: str):
    """Lằn ranh 3: đối số query của story-system là biến ${CHAPTER_GOAL}, và cấm viết văn bản giữ chỗ trong lệnh."""
    text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")
    # Lệnh phải dùng mục tiêu thật đã đưa vào biến làm đối số query
    assert 'story-system "${CHAPTER_GOAL}"' in text, (
        f"{skill_name}: story-system không dùng ${{CHAPTER_GOAL}} thật làm đối số query"
    )
    # Query giữ chỗ tuyệt đối không được xuất hiện làm đối số positional của story-system
    for placeholder in ("{Mục tiêu chương}", "Chương N mục tiêu chương"):
        assert f'story-system "{placeholder}"' not in text, (
            f"{skill_name}: story-system không được dùng văn bản giữ chỗ {placeholder} làm query"
        )
    # Phải nêu rõ ràng buộc "cấm query giữ chỗ" (chỉ khẳng định có nêu, không khóa cách diễn đạt)
    assert "{Mục tiêu chương}" in text and "Chương N mục tiêu chương" in text, (
        f"{skill_name}: thiếu câu cấm rõ ràng đối với query giữ chỗ"
    )


# Lằn ranh A-4: làm mới story-system cấp chương phải có --persist và --emit-runtime-contracts.
@pytest.mark.parametrize("skill_name", ["webnovel-plan", "webnovel-write"])
def test_story_system_chapter_refresh_persists_runtime_contracts(skill_name: str):
    """Lằn ranh 4: làm mới story-system cấp chương phải có đồng thời --persist và --emit-runtime-contracts."""
    text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")
    cmd_start = text.find('story-system "${CHAPTER_GOAL}"')
    assert cmd_start >= 0, f"{skill_name}: thiếu lời gọi story-system cấp chương"
    # Lấy dòng lệnh chứa lời gọi (đến dòng trống kế tiếp/hết đoạn), khẳng định có đủ hai cờ then chốt
    cmd_tail = text[cmd_start:cmd_start + 400]
    assert "--persist" in cmd_tail, f"{skill_name}: story-system cấp chương thiếu --persist"
    assert "--emit-runtime-contracts" in cmd_tail, (
        f"{skill_name}: story-system cấp chương thiếu --emit-runtime-contracts"
    )
    assert "--chapter" in cmd_tail, f"{skill_name}: story-system cấp chương thiếu --chapter"


# Lằn ranh A-5: ba cổng write-gate phải đủ và đúng thứ tự prewrite→precommit→postcommit.
def test_write_skill_gate_stages_ordered_prewrite_precommit_postcommit():
    """Lằn ranh 5: thứ tự ba cổng write-gate không được đảo lộn."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    prewrite = text.find("write-gate --chapter {chapter_num} --stage prewrite")
    precommit = text.find("write-gate --chapter {chapter_num} --stage precommit")
    postcommit = text.find("write-gate --chapter {chapter_num} --stage postcommit")
    assert prewrite >= 0,"thiếu prewrite gate"
    assert precommit >= 0,"thiếu precommit gate"
    assert postcommit >= 0,"thiếu postcommit gate"
    assert prewrite < precommit < postcommit, (
        "thứ tự ba cổng write-gate phải là prewrite→precommit→postcommit"
    )


# Lằn ranh A-7: JSON gốc của reviewer phải được ghi xuống qua review-pipeline --save-metrics (cả hai tầng write và review).
@pytest.mark.parametrize("skill_name", ["webnovel-write", "webnovel-review"])
def test_review_pipeline_persists_metrics_in_review_chain(skill_name: str):
    """Lằn ranh 7: JSON của reviewer được ghi xuống qua review-pipeline --save-metrics."""
    text = _read_text(SKILLS_DIR / skill_name / "SKILL.md")
    cmds = _extract_cli_subcommands(text)
    assert "review-pipeline" in cmds, f"{skill_name}: thiếu lời gọi review-pipeline CLI"
    assert "--save-metrics" in text, f"{skill_name}: review-pipeline không kèm --save-metrics để ghi xuống"


# Lằn ranh A-10: postcommit phải kiểm tra đủ năm phép chiếu; thất bại thì chỉ projections retry.
def test_write_skill_postcommit_verifies_five_projections_and_retry_only():
    """Lằn ranh 10: kiểm tra năm phép chiếu (state/index/summary/memory/vector), thất bại chỉ retry."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    assert "state/index/summary/memory/vector" in text, (
        "thiếu phần nói về kiểm tra năm phép chiếu (state/index/summary/memory/vector)"
    )
    # Cách dự phòng duy nhất khi thất bại là projections retry (lệnh viết xuống dòng, khẳng định thẳng lời gọi)
    assert "projections retry --chapter {chapter_num}" in text, (
        "dự phòng khi projection thất bại phải là projections retry --chapter {chapter_num}"
    )


# Lằn ranh A-12: plan phải bao phủ bảng tiết tấu/dòng thời gian/nút dàn ý chương có cấu trúc/ghi ngược tổng cương/cập nhật trạng thái.
def test_plan_skill_covers_outline_writeback_and_state_sync_contract():
    """Lằn ranh 12: Bảng-tiết-tấu/Dòng-thời-gian/nút dàn ý chương/Ghi-ngược-tổng-cương JSON/master-outline-sync/update-state của plan."""
    text = _read_text(SKILLS_DIR / "webnovel-plan" / "SKILL.md")
    # Đầu ra Bảng-tiết-tấu / Dòng-thời-gian
    assert "Dàn-ý/Quyển-{volume_id}-Bảng-tiết-tấu.md" in text
    assert "Dàn-ý/Quyển-{volume_id}-Dòng-thời-gian.md" in text
    # Nút dàn ý chương có cấu trúc
    for node in ("CBN", "CPNs", "CEN", "Nút bắt buộc phải chạm", "Vùng cấm của chương"):
        assert node in text, f"plan thiếu ký hiệu nút dàn ý chương có cấu trúc {node}"
    # Tệp ghi ngược tổng cương có cấu trúc (không được suy đoán phục bút từ văn bản tự do)
    assert "Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json" in text
    # Lệnh ghi bù thiết lập + đồng bộ trạng thái
    cmds = _extract_cli_subcommands(text)
    assert "master-outline-sync" in cmds, "plan thiếu lệnh ghi ngược master-outline-sync"
    assert "update-state" in cmds, "plan thiếu lệnh cập nhật trạng thái update-state"


# ---------------------------------------------------------------------------
# 8. Hợp đồng xuyên tầng mới loại B (plan §5.2-B / §4.5 ma trận quyền ghi)
#    tools↔ghi đĩa hiện đã nhất quán → làm test canh giữ dạng phải đạt;
#    bước kiểm tra phạm vi thay đổi bằng git diff chỉ đọc trước khi commit từng thiếu → xfail, Task 5 (Phase 1) xong thì bỏ nhãn.
# ---------------------------------------------------------------------------

def _agent_tools(agent_name: str) -> list[str]:
    """Phân tích danh sách tools trong frontmatter của một agent."""
    fm = _extract_frontmatter(_read_text(AGENTS_DIR / f"{agent_name}.md"))
    return [t.strip() for t in fm.get("tools", "").split(",") if t.strip()]


# Lằn ranh B (quyền ghi ↔ tools nhất quán, một bên ghi duy nhất):
# data-agent là bên ghi duy nhất của ba tmp artifact → bắt buộc có Write;
# reviewer/context-agent/deconstruction-agent chỉ trả kết quả, luồng chính ghi đĩa → không được có Write.
def test_agent_write_ownership_matches_tools_frontmatter():
    """Lằn ranh (quyền ghi): chỉ data-agent có Write, ba agent còn lại không có Write."""
    assert "Write" in _agent_tools("data-agent"), (
        "data-agent phải có Write (là bên ghi duy nhất của ba tmp artifact)"
    )
    for agent_name in ("reviewer", "context-agent", "deconstruction-agent"):
        assert "Write" not in _agent_tools(agent_name), (
            f"{agent_name} không được có Write (chỉ trả kết quả, luồng chính ghi đĩa)"
        )


# Lằn ranh B (kiểm tra phạm vi thay đổi trước commit): write SKILL phải chạy git diff chỉ đọc trước chapter-commit.
# Lúc trước write SKILL chưa có bước này → gắn xfail; Task 5 (Phase 1) hiện thực xong thì bỏ nhãn, chuyển thành canh giữ cứng.
# Lằn ranh B (kiểm tra phạm vi thay đổi trước commit): write SKILL phải chạy git diff chỉ đọc trước chapter-commit.
# Phase 1 (Task 5) đã xong → chuyển thành canh giữ cứng (bỏ nhãn xfail).
def test_write_skill_has_readonly_git_diff_change_surface_check():
    """Lằn ranh (kiểm tra phạm vi thay đổi trước commit): write SKILL chạy git diff chỉ đọc trước chapter-commit."""
    text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    assert "diff --name-status" in text, (
        "write SKILL thiếu bước kiểm tra phạm vi thay đổi bằng git diff --name-status chỉ đọc trước commit"
    )
    assert "diff --check" in text, (
        "write SKILL thiếu bước kiểm tra khoảng trắng/dấu xung đột bằng git diff --check"
    )


# Lằn ranh B (quyền ghi ở tầng prompt): write/review phải nêu quyền ghi ngay trong văn bản,
# đối chiếu ba chiều với frontmatter (test_agent_write_ownership_matches_tools_frontmatter) + behavior eval (artifact_ownership).
def test_write_review_skills_state_artifact_ownership():
    """reviewer trả JSON, luồng chính ghi review_results.json, data-agent là bên ghi duy nhất."""
    write_text = _read_text(SKILLS_DIR / "webnovel-write" / "SKILL.md")
    review_text = _read_text(SKILLS_DIR / "webnovel-review" / "SKILL.md")
    for name, text in (("webnovel-write", write_text), ("webnovel-review", review_text)):
        assert "luồng chính" in text and ".webnovel/tmp/review_results.json" in text, (
            f"{name}: thiếu phần nêu quyền ghi reviewer→luồng chính ghi review_results.json"
        )
    assert "bên ghi duy nhất" in write_text, "webnovel-write thiếu phần nêu data-agent là bên ghi duy nhất"
    assert "luồng chính chỉ kiểm tra sự tồn tại của tệp và schema" in write_text
    assert "không ghi trực tiếp `state/index/summaries/memory/vectors/projection`" in write_text


# §9.3/§12.3: canh giữ sau khi reviewer bỏ phần tự thuật ReAct/chuỗi suy nghĩ (thẩm định chỉ đưa hợp đồng đầu ra, không dạy nó nghĩ thế nào).
def test_reviewer_has_no_react_meta_narrative():
    """reviewer.md không được giữ phần tự thuật ReAct/chuỗi suy nghĩ."""
    text = _read_text(AGENTS_DIR / "reviewer.md")
    assert "ReAct" not in text, "reviewer không được có chữ ReAct"
    assert "tư duy chuỗi" not in text and "chuỗi suy nghĩ" not in text, "reviewer không được giữ phần tự thuật chuỗi suy nghĩ"


@pytest.mark.parametrize("path", ALL_PROMPT_FILES, ids=lambda p: f"{p.parent.name}/{p.name}")
def test_frontmatter_values_with_colon_are_quoted(path):
    """Giá trị frontmatter chứa ": " phải đặt trong ngoặc kép, nếu không YAML sẽ báo lỗi."""
    frontmatter = path.read_text(encoding="utf-8").split("---", 2)[1]
    for line in frontmatter.splitlines():
        match = re.match(r"^[\w-]+:\s+(.*)$", line)
        if match and not match.group(1).startswith(('"', "'")):
            assert ": " not in match.group(1), line
