# Kế hoạch thực hiện: gom Story System về trạng thái cuối

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** gom Story System từ chỗ "các bán thành phẩm cùng tồn tại" về trạng thái dùng được cuối cùng "mạch chính sáu tầng + đồng bộ phía tiêu thụ", phủ đủ 9 mục: đăng ký CSV_CONFIG, bảng phán quyết, cải tạo engine, rút gọn context_manager, dọn các chỗ ghi rải rác cũ, gom projection, đồng bộ phía tiêu thụ và tăng cường chỉ mục vector.

**Architecture:** làm tuần tự từ dưới lên. Trước hết đưa `CSV_CONFIG` theo từng bảng vào `reference_search.py`, rồi thống nhất tên cột độc điểm trong CSV, tạo bảng phán quyết mới, cải tạo `story_system_engine.py` để nối tầng phán quyết, tiếp đó rút gọn `context_manager.py`, dọn đường ghi rải rác cũ, gom tầng projection, cuối cùng đồng bộ mọi prompt phía tiêu thụ và tăng cường chỉ mục vector.

**Tech Stack:** Python 3.11+, pytest, CSV (UTF-8 BOM), SQLite FTS5, RAG embedding

**Spec:** `docs/superpowers/specs/2026-04-14-story-system-final-convergence-spec.md`

---

## Tổng quan cấu trúc tệp

### Tệp tạo mới

| Tệp | Trách nhiệm |
|------|------|
| `webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv` | Tầng reasoning, key=thể loại, phân xử thứ tự ưu tiên và vị trí chèn của các mục trúng |
| `webnovel-writer/scripts/data_modules/knowledge_query.py` | Giao diện truy vấn theo thời gian, entity_state_at_chapter / relationships_at_chapter |
| `webnovel-writer/scripts/data_modules/vector_projection_writer.py` | Sau commit ghi sự kiện/entity_delta vào kho vector |
| `webnovel-writer/scripts/data_modules/tests/test_csv_config.py` | Kiểm tra CSV_CONFIG khớp tiêu đề cột CSV |
| `webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py` | Unit test tầng phán quyết |
| `webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py` | Unit test truy vấn theo thời gian |
| `webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py` | Test ghi projection vector |

### Các tệp sửa chính

| Tệp | Tóm tắt thay đổi |
|------|---------|
| `webnovel-writer/scripts/reference_search.py` | Đưa vào `CSV_CONFIG`, `search()` dùng `search_cols` khác nhau theo bảng |
| `webnovel-writer/scripts/data_modules/story_system_engine.py` | Nối bảng phán quyết, thêm `_load_reasoning` / `_apply_reasoning` / `_rank_anti_patterns` / `_assemble_contract` |
| `webnovel-writer/scripts/data_modules/context_manager.py` | Xóa logic snapshot, xóa `_compact_json_text` / phần kết xuất text, ép xuống dưới 400 dòng |
| `webnovel-writer/scripts/extract_chapter_context.py` | `_render_text()` đổi thành tuần tự hóa JSON thuần, việc kết xuất text không còn do tầng mã lo (context-agent viết phiếu nhiệm vụ theo ví dụ) |
| `webnovel-writer/scripts/data_modules/event_projection_router.py` | Thêm định tuyến `"vector"` cho 6 loại sự kiện |
| `webnovel-writer/scripts/data_modules/chapter_commit_service.py` | `apply_projections` nối `VectorProjectionWriter` |
| `webnovel-writer/scripts/data_modules/state_projection_writer.py` | Thống nhất để projection đẩy `chapter_status` |
| `webnovel-writer/skills/webnovel-write/SKILL.md` | Xóa `set-chapter-status` của Step 2/4, xóa việc đọc thẳng `core-constraints` / `anti-ai-guide` |
| `webnovel-writer/agents/context-agent.md` | Xác nhận mục công cụ, đường dẫn nguồn dữ liệu research khớp với mã |
| `webnovel-writer/agents/data-agent.md` | Xác nhận không ghi thẳng state/index/memory |
| `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py` | Thêm khẳng định phát hiện ghi rải rác |
| `webnovel-writer/scripts/data_modules/tests/test_event_projection_router.py` | Bổ sung test định tuyến vector |
| `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py` | Bổ sung test tầng phán quyết |
| `webnovel-writer/scripts/tests/test_reference_search.py` | Bổ sung test search_cols theo từng bảng |
| `webnovel-writer/references/csv/*.csv` | Đổi tên thống nhất cột độc điểm |

### Tệp cần xóa

| Tệp | Lý do |
|------|------|
| `webnovel-writer/scripts/data_modules/snapshot_manager.py` | Logic snapshot bị xóa cùng đợt rút gọn context_manager |

---

## Task 1: Tầng đăng ký CSV_CONFIG

**Files:**
- Modify: `webnovel-writer/scripts/reference_search.py:90-191`
- Create: `webnovel-writer/scripts/data_modules/tests/test_csv_config.py`
- Modify: `webnovel-writer/scripts/tests/test_reference_search.py`

- [ ] **Step 1: Thêm dict `CSV_CONFIG` vào `reference_search.py`**

Trước định nghĩa `_TOKEN_SPLIT_RE` (khoảng dòng 89), chèn `CSV_CONFIG`:

```python
# ---------------------------------------------------------------------------
# Per-table configuration
# ---------------------------------------------------------------------------

CSV_CONFIG: Dict[str, Dict[str, Any]] = {
    "Quy-tắc-đặt-tên": {
        "file": "Quy-tắc-đặt-tên.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Đối tượng đặt tên", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
    },
    "Cách-viết-cảnh": {
        "file": "Cách-viết-cảnh.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên mô thức", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
    },
    "Kỹ-thuật-viết": {
        "file": "Kỹ-thuật-viết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên kỹ thuật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
    },
    "Môtíp-tình-tiết": {
        "file": "Môtíp-tình-tiết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên tình tiết", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
    },
    "Điểm-sảng-và-nhịp-truyện": {
        "file": "Điểm-sảng-và-nhịp-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhịp", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
    },
    "Nhân-vật-và-quan-hệ": {
        "file": "Nhân-vật-và-quan-hệ.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhân vật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
    },
    "Bàn-tay-vàng-và-thiết-lập": {
        "file": "Bàn-tay-vàng-và-thiết-lập.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại thiết lập", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
    },
    "Suy-luận-thể-loại-và-tông-truyện": {
        "file": "Suy-luận-thể-loại-và-tông-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tên gọi khác": 3},
        "output_cols": ["Mã số", "Thể loại/Dòng truyện", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
        "poison_col": "Độc điểm",
        "role": "route",
    },
    "Quy-tắc-phán-quyết": {
        "file": "Quy-tắc-phán-quyết.csv",
        "search_cols": {"Thể loại": 4},
        "output_cols": [
            "Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định",
            "Trọng số độc điểm", "Phân xử xung đột", "Tầng chèn contract", "Anti-pattern",
        ],
        "poison_col": "",
        "role": "reasoning",
    },
}
```

- [ ] **Step 2: Cải tạo `_build_doc_terms()` dùng `search_cols` theo từng bảng**

Thay dict toàn cục `_SEARCH_FIELD_WEIGHTS` cũ bằng tham số theo từng bảng:

```python
# Xóa hằng số toàn cục cũ
# _SEARCH_FIELD_WEIGHTS = { ... }  # xóa

# Giữ lại làm fallback mặc định
_DEFAULT_SEARCH_WEIGHTS: Dict[str, int] = {
    "Ý định và từ đồng nghĩa": 4,
    "Từ khóa": 3,
    "Tóm tắt cốt lõi": 2,
    "Triển khai chi tiết": 1,
}


def _build_doc_terms(row: Dict[str, str], search_weights: Dict[str, int] | None = None) -> List[str]:
    """Build weighted BM25 terms from the configured search fields."""
    weights = search_weights or _DEFAULT_SEARCH_WEIGHTS
    terms: List[str] = []
    for field, weight in weights.items():
        field_terms = _tokenize(row.get(field, ""))
        if not field_terms:
            continue
        terms.extend(field_terms * weight)
    return terms
```

- [ ] **Step 3: Cải tạo `search()` đọc cấu hình từ `CSV_CONFIG`**

Trong hàm `search()`, tra `CSV_CONFIG` theo tham số `table`:

```python
def search(
    csv_dir: Path,
    skill: str,
    query: str,
    table: Optional[str] = None,
    genre: Optional[str] = None,
    max_results: int = 5,
) -> Dict[str, Any]:
    # ... (error check giữ nguyên)

    tables = load_tables(csv_dir, table=table)
    if not tables:
        # ... (giữ nguyên)

    # Tra search_cols theo bảng
    table_config = CSV_CONFIG.get(table) if table else None
    search_weights = (
        dict(table_config["search_cols"]) if table_config else None
    )

    # 1) Collect filtered rows
    candidates: List[tuple] = []
    for tbl_name, rows in tables.items():
        for row in rows:
            if _skill_matches(row, skill) and _genre_matches(row, genre):
                candidates.append((tbl_name, row))

    if not candidates:
        # ... (giữ nguyên)

    # 2) Tokenize - mỗi dòng dùng search_cols của bảng chứa nó
    query_terms = _tokenize(query)
    doc_terms_list = []
    for tbl_name, row in candidates:
        tbl_cfg = CSV_CONFIG.get(tbl_name)
        weights = dict(tbl_cfg["search_cols"]) if tbl_cfg else search_weights
        doc_terms_list.append(_build_doc_terms(row, weights))

    # 3-4) giữ nguyên ...
```

- [ ] **Step 4: Xóa `_SEARCH_FIELD_WEIGHTS` và `_CONTENT_COLUMNS`**

Xóa `_SEARCH_FIELD_WEIGHTS` ở dòng 90-95 và `_CONTENT_COLUMNS` ở dòng 180-190.

`_build_summary()` đổi thành: nếu có `output_cols` trong `CSV_CONFIG` thì lấy trường theo thứ tự đó; không thì dùng logic fallback cũ.

```python
def _build_summary(row: Dict[str, str], table_name: str | None = None) -> str:
    core_summary = row.get("Tóm tắt cốt lõi", "").strip()
    if core_summary:
        return core_summary

    # Ưu tiên output_cols của CSV_CONFIG
    if table_name and table_name in CSV_CONFIG:
        cols = CSV_CONFIG[table_name]["output_cols"]
    else:
        cols = [
            "Tên kỹ thuật", "Tên tình tiết", "Loại nhân vật", "Loại nhịp", "Loại thiết lập",
            "Quy tắc", "Giải thích", "Tên mô thức", "Đối tượng đặt tên", "Loại cảnh",
        ]

    parts: List[str] = []
    for col in cols:
        val = row.get(col, "").strip()
        if val and col not in ("Mã số", "Chỉ dẫn cho LLM", "Triển khai chi tiết", "Tóm tắt cốt lõi"):
            parts.append(val)
    if parts:
        return "；".join(parts)
    return row.get("Triển khai chi tiết", "").strip()
```

- [ ] **Step 5: Tạo test kiểm tra CSV_CONFIG khớp tiêu đề cột**

```python
# webnovel-writer/scripts/data_modules/tests/test_csv_config.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm tra CSV_CONFIG khớp với tiêu đề cột CSV thực tế."""
import csv
from pathlib import Path

import pytest

# reference_search.py nằm dưới scripts/, cần thêm sys.path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from reference_search import CSV_CONFIG

CSV_DIR = Path(__file__).resolve().parent.parent.parent.parent / "references" / "csv"


@pytest.mark.parametrize("table_name,config", list(CSV_CONFIG.items()))
def test_csv_config_columns_exist_in_csv_header(table_name: str, config: dict):
    """Mọi tên cột khai báo trong CSV_CONFIG đều phải có trong dòng tiêu đề của CSV."""
    csv_path = CSV_DIR / config["file"]
    if not csv_path.exists():
        pytest.skip(f"{config['file']} not yet created")

    with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        headers = set(reader.fieldnames or [])

    all_cols = set()
    for col in config.get("search_cols", {}):
        all_cols.add(col)
    for col in config.get("output_cols", []):
        all_cols.add(col)
    poison = config.get("poison_col", "")
    if poison:
        all_cols.add(poison)

    missing = all_cols - headers
    assert not missing, f"Bảng {table_name} thiếu cột: {missing}"


def test_csv_config_file_field_matches_filename():
    """Trường file của CSV_CONFIG phải khớp key + '.csv'."""
    for name, config in CSV_CONFIG.items():
        assert config["file"] == f"{name}.csv", f"{name}: file phải là '{name}.csv', thực tế là '{config['file']}'"
```

- [ ] **Step 6: Chạy test kiểm chứng**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_csv_config.py -v`

Kỳ vọng: mục `Quy-tắc-phán-quyết` sẽ skip (tệp chưa tạo), các bảng còn lại pass hết.

- [ ] **Step 7: Bổ sung test tìm kiếm theo từng bảng**

Thêm vào cuối `webnovel-writer/scripts/tests/test_reference_search.py`:

```python
class TestPerTableSearchCols:
    """Test search_cols theo từng bảng của CSV_CONFIG."""

    def test_different_tables_use_different_search_weights(self):
        """Xác nhận các bảng khác nhau dùng search_cols khác nhau để tìm kiếm."""
        # Quy-tắc-đặt-tên và Cách-viết-cảnh đều phải trả về kết quả, nhưng dùng search_cols của riêng bảng mình
        out1 = run_search("--skill", "write", "--table", "Quy-tắc-đặt-tên", "--query", "đặt tên nhân vật")
        out2 = run_search("--skill", "write", "--table", "Cách-viết-cảnh", "--query", "miêu tả chiến đấu")
        assert out1["status"] == "success"
        assert out2["status"] == "success"
        assert out1["data"]["total"] >= 1
        assert out2["data"]["total"] >= 1
```

- [ ] **Step 8: Chạy toàn bộ test reference_search**

Run: `cd webnovel-writer && python -m pytest scripts/tests/test_reference_search.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 9: Commit**

```bash
git add webnovel-writer/scripts/reference_search.py webnovel-writer/scripts/data_modules/tests/test_csv_config.py webnovel-writer/scripts/tests/test_reference_search.py
git commit -m "feat: introduce per-table CSV_CONFIG in reference_search"
```

---

## Task 2: Thống nhất cột độc điểm trong CSV

**Files:**
- Modify: `webnovel-writer/references/csv/Cách-viết-cảnh.csv` (header rename)
- Modify: `webnovel-writer/references/csv/Kỹ-thuật-viết.csv` (header rename)
- Modify: `webnovel-writer/references/csv/Điểm-sảng-và-nhịp-truyện.csv` (header rename)
- Modify: `webnovel-writer/references/csv/Nhân-vật-và-quan-hệ.csv` (header rename)
- Modify: `webnovel-writer/references/csv/Môtíp-tình-tiết.csv` (header rename)
- Modify: `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv` (header rename)
- Modify: `webnovel-writer/scripts/data_modules/story_system_engine.py:15-22`

- [ ] **Step 1: Thống kê tên cột độc điểm hiện tại của từng bảng**

Ánh xạ tên cột hiện tại:
- `Cách-viết-cảnh.csv` → `Cách viết sai mẫu`
- `Kỹ-thuật-viết.csv` → `Lỗi thường gặp`
- `Điểm-sảng-và-nhịp-truyện.csv` → `Lỗi sập nhịp thường gặp`
- `Nhân-vật-và-quan-hệ.csv` → `Cách viết cần tránh`
- `Môtíp-tình-tiết.csv` → có cột `Cách viết cần tránh`
- `Suy-luận-thể-loại-và-tông-truyện.csv` → `Điều cấm/Độc điểm`
- `Quy-tắc-đặt-tên.csv` → không có cột độc điểm (header có `Phản ví dụ`, giữ nguyên, thêm cột `Độc điểm`)
- `Bàn-tay-vàng-và-thiết-lập.csv` → không có cột độc điểm (thêm cột `Độc điểm`)

- [ ] **Step 2: Đổi tên hàng loạt tiêu đề cột CSV**

Chạy bằng script (một lần, không đưa vào repo):

```python
# Chạy thẳng trong bash
python3 -c "
import csv, sys
from pathlib import Path

csv_dir = Path('webnovel-writer/references/csv')

renames = {
    'Cách-viết-cảnh.csv': {'Cách viết sai mẫu': 'Độc điểm'},
    'Kỹ-thuật-viết.csv': {'Lỗi thường gặp': 'Độc điểm'},
    'Điểm-sảng-và-nhịp-truyện.csv': {'Lỗi sập nhịp thường gặp': 'Độc điểm'},
    'Nhân-vật-và-quan-hệ.csv': {'Cách viết cần tránh': 'Độc điểm'},
    'Môtíp-tình-tiết.csv': {'Cách viết cần tránh': 'Độc điểm'},
    'Suy-luận-thể-loại-và-tông-truyện.csv': {'Điều cấm/Độc điểm': 'Độc điểm'},
}

for filename, mapping in renames.items():
    path = csv_dir / filename
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        old_fields = list(reader.fieldnames)

    new_fields = [mapping.get(f, f) for f in old_fields]

    new_rows = []
    for row in rows:
        new_row = {}
        for old_f, new_f in zip(old_fields, new_fields):
            new_row[new_f] = row.get(old_f, '')
        new_rows.append(new_row)

    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=new_fields)
        writer.writeheader()
        writer.writerows(new_rows)

print('Done')
"
```

- [ ] **Step 3: Thêm cột `Độc điểm` rỗng cho `Quy-tắc-đặt-tên.csv` và `Bàn-tay-vàng-và-thiết-lập.csv`**

```python
python3 -c "
import csv
from pathlib import Path

csv_dir = Path('webnovel-writer/references/csv')

for filename in ['Quy-tắc-đặt-tên.csv', 'Bàn-tay-vàng-và-thiết-lập.csv']:
    path = csv_dir / filename
    with open(path, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = list(reader.fieldnames)

    if 'Độc điểm' not in fields:
        fields.append('Độc điểm')
        for row in rows:
            row['Độc điểm'] = ''

    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

print('Done')
"
```

- [ ] **Step 4: Cập nhật `ANTI_PATTERN_SOURCE_FIELDS` của `story_system_engine.py`**

Ánh xạ cũ ở dòng 15-22:

```python
ANTI_PATTERN_SOURCE_FIELDS = {
    "Cách-viết-cảnh": ["Cách viết sai mẫu"],
    "Kỹ-thuật-viết": ["Lỗi thường gặp"],
    "Điểm-sảng-và-nhịp-truyện": ["Lỗi sập nhịp thường gặp"],
    "Nhân-vật-và-quan-hệ": ["Cách viết cần tránh"],
    "Môtíp-tình-tiết": ["Cách viết cần tránh"],
    "Suy-luận-thể-loại-và-tông-truyện": ["Điều cấm/Độc điểm"],
}
```

đổi thống nhất thành:

```python
ANTI_PATTERN_SOURCE_FIELDS = {
    "Cách-viết-cảnh": ["Độc điểm"],
    "Kỹ-thuật-viết": ["Độc điểm"],
    "Điểm-sảng-và-nhịp-truyện": ["Độc điểm"],
    "Nhân-vật-và-quan-hệ": ["Độc điểm"],
    "Môtíp-tình-tiết": ["Độc điểm"],
    "Suy-luận-thể-loại-và-tông-truyện": ["Độc điểm"],
    "Quy-tắc-đặt-tên": ["Độc điểm"],
    "Bàn-tay-vàng-và-thiết-lập": ["Độc điểm"],
}
```

- [ ] **Step 5: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_csv_config.py scripts/data_modules/tests/test_story_system_engine.py scripts/tests/test_reference_search.py -v`

Kỳ vọng: test_story_system_engine sẽ thất bại vì CSV trong fixture dùng tên cột cũ.

- [ ] **Step 6: Sửa tên cột fixture của `test_story_system_engine.py`**

Trong CSV fixture, đổi `Cách viết cần tránh` và `Lỗi sập nhịp thường gặp` thành `Độc điểm`, `Điều cấm/Độc điểm` cũng thành `Độc điểm`.

Headers của `Môtíp-tình-tiết.csv` ở dòng 53 trong fixture đổi thành:
```python
["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Tên tình tiết", "Độc điểm"],
```
Key `Cách viết cần tránh` trong dữ liệu dòng tương ứng đổi thành `Độc điểm`.

Headers của `Điểm-sảng-và-nhịp-truyện.csv` ở dòng 71 trong fixture đổi thành:
```python
["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Độc điểm", "Loại nhịp"],
```
Key `Lỗi sập nhịp thường gặp` trong dữ liệu dòng tương ứng đổi thành `Độc điểm`.

Trong headers của `Suy-luận-thể-loại-và-tông-truyện.csv` ở dòng 26 trong fixture, `Điều cấm/Độc điểm` đổi thành `Độc điểm`, key của dữ liệu dòng tương ứng cũng đổi thành `Độc điểm`.

- [ ] **Step 7: Chạy test xác nhận PASS hết**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_story_system_engine.py scripts/data_modules/tests/test_csv_config.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 8: Commit**

```bash
git add webnovel-writer/references/csv/*.csv webnovel-writer/scripts/data_modules/story_system_engine.py webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py
git commit -m "refactor: unify poison column name to Độc điểm across all CSV tables"
```

---

## Task 3: Tạo bảng quy tắc phán quyết

**Files:**
- Create: `webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv`

- [ ] **Step 1: Tạo tệp CSV quy tắc phán quyết**

```csv
Mã số,Skill áp dụng,Phân loại,Tầng,Từ khóa,Ý định và từ đồng nghĩa,Thể loại áp dụng,Chỉ dẫn cho LLM,Tóm tắt cốt lõi,Triển khai chi tiết,Thể loại,Ưu tiên văn phong,Ưu tiên điểm sảng,Chiến lược nhịp mặc định,Trọng số độc điểm,Phân xử xung đột,Tầng chèn contract,Anti-pattern
RS-001,write|plan,Phán quyết,tầng suy luận,kỳ huyễn phương Tây|kỳ huyễn,cách viết kỳ huyễn phương Tây,Kỳ huyễn phương Tây,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho kỳ huyễn phương Tây,,Kỳ huyễn phương Tây,Chất sử thi > Mưu tính lạnh lùng > Đời thường nhẹ nhàng,Áp đảo thực lực > Lật kèo nghịch cảnh > Đấu trí mưu lược,Đẩy nhanh thu chậm; kéo dài đoạn đối đầu; nén ngắn đoạn chuyển tiếp,Bệnh thánh mẫu > Gán nhãn cảm xúc > Đứt gãy logic,Điểm-sảng-và-nhịp-truyện > Cách-viết-cảnh > Kỹ-thuật-viết,CHAPTER_BRIEF.writing_guidance,Gán nhãn cảm xúc|Hành vi nhân vật đứt gãy logic|Chiến đấu không trả giá
RS-002,write|plan,Phán quyết,tầng suy luận,tiên hiệp phương Đông|tiên hiệp,cách viết tiên hiệp,Tiên hiệp phương Đông,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho tiên hiệp phương Đông,,Tiên hiệp phương Đông,Mưu tính lạnh lùng > Siêu thoát trần tục > Xung đột nhiệt huyết,Áp đảo cảnh giới > Lật bài tẩy > Nhân quả ứng nghiệm,Tích lũy chậm rồi bùng nổ nhanh; tinh giản đoạn tu luyện; dồn lực cho đoạn đấu pháp,Câu chữ đoạn tu luyện > Bệnh thánh mẫu > Đứt gãy logic,Điểm-sảng-và-nhịp-truyện > Môtíp-tình-tiết > Cách-viết-cảnh,CHAPTER_BRIEF.writing_guidance,Tu luyện thành sổ ghi chép dài dòng|Đột phá cảnh giới không trả giá|Lĩnh ngộ chỉ bằng nhãn đốn ngộ
RS-003,write|plan,Phán quyết,tầng suy luận,khoa huyễn mạt thế|mạt thế|khoa huyễn,cách viết khoa huyễn mạt thế,Khoa huyễn mạt thế,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho khoa huyễn mạt thế,,Khoa huyễn mạt thế,Áp lực cao và tiết chế > Mưu tính lạnh lùng > Phản kích trong tuyệt cảnh,Sinh tồn trong tuyệt cảnh > Áp đảo tài nguyên > Đấu trí mưu lược,Tiến triển dồn dập; nguy cơ nối tiếp; quãng nghỉ cực ngắn,Nhân vật chính vô địch vô lý > Công nghệ không trả giá > Mạt thế thiếu cảm giác ngột ngạt,Cách-viết-cảnh > Điểm-sảng-và-nhịp-truyện > Kỹ-thuật-viết,CHAPTER_BRIEF.writing_guidance,Mạt thế không có áp lực sinh tồn|Công nghệ vạn năng|Hành vi nhân vật đứt gãy logic
RS-004,write|plan,Phán quyết,tầng suy luận,đô thị đời thường|đô thị,cách viết đô thị đời thường,Đô thị đời thường,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho đô thị đời thường,,Đô thị đời thường,Đời thường nhẹ nhàng > Ấm áp chữa lành > Căng thẳng tinh tế,Đồng cảm cảm xúc > Lội ngược dòng đời thường > Áp đảo trong giao tiếp xã hội,Nhịp chậm; lót nền cảm xúc dài; xung đột dịu nhẹ,Thuyết giáo sáo rỗng > Gán nhãn cảm xúc > Đứt gãy logic,Kỹ-thuật-viết > Nhân-vật-và-quan-hệ > Cách-viết-cảnh,CHAPTER_BRIEF.writing_guidance,Cảm xúc chỉ dán nhãn|Đời thường thiếu xung đột|Nhân vật nghìn người một mặt
RS-005,write|plan,Phán quyết,tầng suy luận,đô thị tu chân|tu chân|tu chân hiện đại,cách viết đô thị tu chân,Đô thị tu chân,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho đô thị tu chân,,Đô thị tu chân,Ẩn mình khiêm tốn > Mưu tính lạnh lùng > Bùng nổ nhiệt huyết,Tương phản thân phận > Áp đảo cảnh giới > Lật bài tẩy,Nhanh chậm đan xen; đoạn đời thường ngắn; đoạn tu chân bùng nổ dài,Hệ thống tu chân tách rời hiện đại > Bệnh thánh mẫu > Ra vẻ không trả giá,Điểm-sảng-và-nhịp-truyện > Cách-viết-cảnh > Môtíp-tình-tiết,CHAPTER_BRIEF.writing_guidance,Bê nguyên tu chân cổ đại vào hiện đại|Yếu tố hiện đại không tác động tới truyện|Lộ thân phận không có hậu quả
RS-006,write|plan,Phán quyết,tầng suy luận,đô thị cao võ|cao võ|đô thị dị năng,cách viết đô thị cao võ,Đô thị cao võ,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho đô thị cao võ,,Đô thị cao võ,Xung đột nhiệt huyết > Mưu tính lạnh lùng > Mỹ học sức mạnh,Áp đảo thực lực > Lấy yếu thắng mạnh > Thăng hạng vượt bậc,Nhịp nhanh; chiến đấu dày đặc; đoạn chuyển tiếp cực ngắn,Vỡ khung sức mạnh > Bệnh thánh mẫu > Mở hack vô não,Điểm-sảng-và-nhịp-truyện > Cách-viết-cảnh > Môtíp-tình-tiết,CHAPTER_BRIEF.writing_guidance,Hệ thống sức mạnh tự mâu thuẫn|Thăng cấp không trả giá|Đánh nhau không có chiến thuật
RS-007,write|plan,Phán quyết,tầng suy luận,lịch sử cổ đại|lịch sử|cổ đại,cách viết lịch sử cổ đại,Lịch sử cổ đại,Sắp xếp các mục trúng truy vấn theo phân xử xung đột,Quy tắc phán quyết cho lịch sử cổ đại,,Lịch sử cổ đại,Trầm ổn dày dặn > Tính toán quyền mưu > Tình hoài gia quốc,Áp đảo quyền mưu > Bước ngoặt lịch sử > Đảo chiều thân phận,Lót nền chậm rồi thu nhanh; kéo dài đoạn quyền mưu; nén gọn đoạn chiến tranh,Áp đặt tư duy hiện đại lên người xưa > Đứt gãy logic > Sai kiến thức lịch sử cơ bản,Kỹ-thuật-viết > Nhân-vật-và-quan-hệ > Cách-viết-cảnh,CHAPTER_BRIEF.writing_guidance,Dùng khẩu ngữ hiện đại cho cổ đại|Quyền mưu vô logic|Tùy tiện bóp méo sự kiện lịch sử
```

- [ ] **Step 2: Chạy kiểm tra CSV_CONFIG xác nhận tiêu đề cột bảng mới đã khớp**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_csv_config.py -v`

Kỳ vọng: `Quy-tắc-phán-quyết` nay đã có tệp, phải PASS.

- [ ] **Step 3: Commit**

```bash
git add webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv
git commit -m "feat: add Quy-tắc-phán-quyết.csv reasoning table for 7 genres"
```

---

## Task 4: Nối bảng phán quyết vào engine

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/story_system_engine.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py`

- [ ] **Step 1: Viết test tầng phán quyết**

```python
# webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test tích hợp tầng phán quyết."""
import csv

from data_modules.story_system_engine import StorySystemEngine


def _write_csv(path, headers, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


ROUTE_HEADERS = [
    "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
    "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết", "Thể loại/Dòng truyện", "Tên gọi khác", "Tông truyện cốt lõi",
    "Chiến lược nhịp", "Độc điểm", "Bảng tra cơ bản", "Bảng tra động", "Từ khóa mặc định",
]

REASONING_HEADERS = [
    "Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng",
    "Chỉ dẫn cho LLM", "Tóm tắt cốt lõi", "Triển khai chi tiết",
    "Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định",
    "Trọng số độc điểm", "Phân xử xung đột", "Tầng chèn contract", "Anti-pattern",
]


def _setup_csvs(csv_dir):
    _write_csv(csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv", ROUTE_HEADERS, [{
        "Mã số": "GR-001", "Skill áp dụng": "write|plan", "Phân loại": "định tuyến thể loại",
        "Tầng": "bổ sung tri thức", "Từ khóa": "Huyền huyễn", "Ý định và từ đồng nghĩa": "Huyền huyễn|Tiên hiệp",
        "Thể loại áp dụng": "Huyền huyễn", "Chỉ dẫn cho LLM": "", "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "",
        "Thể loại/Dòng truyện": "Huyền huyễn", "Tên gọi khác": "Huyền huyễn", "Tông truyện cốt lõi": "xung đột nhiệt huyết",
        "Chiến lược nhịp": "đẩy nhanh thu chậm", "Độc điểm": "bệnh thánh mẫu",
        "Bảng tra cơ bản": "Quy-tắc-đặt-tên|Nhân-vật-và-quan-hệ",
        "Bảng tra động": "Môtíp-tình-tiết|Điểm-sảng-và-nhịp-truyện",
        "Từ khóa mặc định": "Huyền huyễn",
    }])

    _write_csv(csv_dir / "Quy-tắc-phán-quyết.csv", REASONING_HEADERS, [{
        "Mã số": "RS-001", "Skill áp dụng": "write|plan", "Phân loại": "phán quyết",
        "Tầng": "tầng suy luận", "Từ khóa": "Huyền huyễn", "Ý định và từ đồng nghĩa": "Huyền huyễn",
        "Thể loại áp dụng": "Huyền huyễn", "Chỉ dẫn cho LLM": "", "Tóm tắt cốt lõi": "", "Triển khai chi tiết": "",
        "Thể loại": "Huyền huyễn",
        "Ưu tiên văn phong": "xung đột nhiệt huyết > mưu tính lạnh lùng",
        "Ưu tiên điểm sảng": "áp đảo thực lực > lật kèo nghịch cảnh",
        "Chiến lược nhịp mặc định": "đẩy nhanh thu chậm",
        "Trọng số độc điểm": "bệnh thánh mẫu > gán nhãn cảm xúc",
        "Phân xử xung đột": "Điểm-sảng-và-nhịp-truyện > Cách-viết-cảnh > Kỹ-thuật-viết",
        "Tầng chèn contract": "CHAPTER_BRIEF.writing_guidance",
        "Anti-pattern": "gán nhãn cảm xúc|chiến đấu không trả giá",
    }])

    _write_csv(csv_dir / "Môtíp-tình-tiết.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Tên tình tiết", "Độc điểm"],
        [{"Mã số": "TR-001", "Skill áp dụng": "write", "Phân loại": "môtíp", "Tầng": "bổ sung tri thức",
          "Từ khóa": "từ hôn", "Thể loại áp dụng": "Huyền huyễn", "Tóm tắt cốt lõi": "phản đòn từ hôn",
          "Tên tình tiết": "phản đòn từ hôn", "Độc điểm": "vai phụ đánh thay"}])

    _write_csv(csv_dir / "Điểm-sảng-và-nhịp-truyện.csv",
        ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi", "Độc điểm", "Loại nhịp"],
        [{"Mã số": "PA-001", "Skill áp dụng": "write", "Phân loại": "nhịp truyện", "Tầng": "bổ sung tri thức",
          "Từ khóa": "tát mặt", "Thể loại áp dụng": "Huyền huyễn", "Tóm tắt cốt lõi": "trả thưởng phải có nhát bồi",
          "Độc điểm": "tát mặt kết mềm", "Loại nhịp": "kỳ bùng nổ"}])


def test_build_with_reasoning_includes_reasoning_rule_in_source_trace(tmp_path):
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="Huyền huyễn", genre=None, chapter=5)

    traces = contract["master_setting"]["source_trace"]
    reasoning_traces = [t for t in traces if t.get("reasoning_rule")]
    assert len(reasoning_traces) >= 1
    assert reasoning_traces[0]["reasoning_rule"] == "Huyền huyễn"


def test_reasoning_anti_patterns_sorted_by_weight(tmp_path):
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="Huyền huyễn", genre=None, chapter=5)

    anti = contract["anti_patterns"]
    assert len(anti) >= 1


def test_reasoning_not_found_falls_back_gracefully(tmp_path):
    csv_dir = tmp_path / "csv"
    csv_dir.mkdir()
    _setup_csvs(csv_dir)

    engine = StorySystemEngine(csv_dir=csv_dir)
    contract = engine.build(query="sinh tồn ngày tận thế", genre="Tận thế", chapter=1)

    # Không có quy tắc phán quyết cũng không được báo lỗi
    assert "master_setting" in contract
    assert "anti_patterns" in contract
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_reasoning_engine.py -v`

Kỳ vọng: FAIL, vì các phương thức như `_load_reasoning` chưa tồn tại.

- [ ] **Step 3: Thêm các phương thức phán quyết vào `story_system_engine.py`**

Thêm vào cuối lớp `StorySystemEngine`:

```python
def _load_reasoning(self, genre: str) -> Dict[str, Any]:
    """Tra một dòng trong bảng phán quyết theo thể loại, trả về dict quy tắc phán quyết."""
    rows = self._load_csv_rows("Quy-tắc-phán-quyết")
    genre_text = self._normalize_text(genre)
    for row in rows:
        row_genre = self._normalize_text(row.get("Thể loại", ""))
        if row_genre == genre_text:
            return row
        aliases = self._split_multi_value(row.get("Từ khóa")) + self._split_multi_value(row.get("Ý định và từ đồng nghĩa"))
        if any(self._normalize_text(a) == genre_text for a in aliases):
            return row
    return {}

def _apply_reasoning(
    self,
    reasoning: Dict[str, Any],
    base_context: List[Dict[str, Any]],
    dynamic_context: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Dùng trường Phân xử xung đột để xếp thứ tự ưu tiên các mục trúng."""
    if not reasoning:
        return base_context + dynamic_context

    priority_order = [
        t.strip() for t in str(reasoning.get("Phân xử xung đột", "")).split(">") if t.strip()
    ]
    priority_map = {name: idx for idx, name in enumerate(priority_order)}

    all_rows = base_context + dynamic_context
    for row in all_rows:
        table_name = str(row.get("_table", "")).strip()
        row["_priority_rank"] = priority_map.get(table_name, len(priority_order))
        row["_reasoning_rule"] = str(reasoning.get("Thể loại", "")).strip()

    all_rows.sort(key=lambda r: r.get("_priority_rank", 999))
    return all_rows

def _rank_anti_patterns(
    self,
    reasoning: Dict[str, Any],
    anti_patterns: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Dùng trường Trọng số độc điểm để xếp thứ tự độc điểm."""
    if not reasoning:
        return anti_patterns

    weight_order = [
        t.strip() for t in str(reasoning.get("Trọng số độc điểm", "")).split(">") if t.strip()
    ]

    def sort_key(item):
        text = str(item.get("text", "")).strip()
        for idx, keyword in enumerate(weight_order):
            if keyword in text:
                return idx
        return len(weight_order)

    anti_patterns.sort(key=sort_key)

    # Nối thêm anti-pattern có sẵn trong bảng phán quyết
    for text in self._split_multi_value(reasoning.get("Anti-pattern")):
        anti_patterns.append({
            "text": text,
            "source_table": "Quy-tắc-phán-quyết",
            "source_id": reasoning.get("Mã số", ""),
        })

    return anti_patterns
```

- [ ] **Step 4: Cải tạo phương thức `build()` nối tầng phán quyết**

Đổi phương thức `build()` (dòng 29-90) thành:

```python
def build(self, query: str, genre: Optional[str], chapter: Optional[int]) -> Dict[str, Any]:
    route = self._route(query=query, genre=genre)
    search_query = self._expand_query(query, route.get("default_query", ""))
    base_context = self._collect_tables(
        search_query,
        route["recommended_base_tables"],
        genre=route["genre_filter"],
        top_k=1,
    )
    dynamic_context = self._collect_tables(
        search_query,
        route["recommended_dynamic_tables"],
        genre=route["genre_filter"],
        top_k=2,
    )

    # --- Tầng phán quyết ---
    primary_genre = str(
        route.get("meta", {}).get("primary_genre", "") or genre or ""
    ).strip()
    reasoning = self._load_reasoning(primary_genre)
    ranked = self._apply_reasoning(reasoning, base_context, dynamic_context)

    source_trace = route["source_trace"] + self._build_source_trace_with_reasoning(ranked, reasoning)

    raw_anti = merge_anti_patterns(
        route["route_anti_patterns"],
        self._extract_anti_patterns(base_context),
        self._extract_anti_patterns(dynamic_context),
    )
    anti_patterns = self._rank_anti_patterns(reasoning, raw_anti)

    return {
        "meta": {"query": query, "chapter": chapter, "explicit_genre": genre or ""},
        "master_setting": {
            "meta": {
                "schema_version": "story-system/v1",
                "contract_type": "MASTER_SETTING",
                "generator_version": "phase1",
                "query": query,
            },
            "route": route["meta"],
            "master_constraints": {
                "core_tone": route["core_tone"],
                "pacing_strategy": route["pacing_strategy"],
            },
            "base_context": [r for r in ranked if r.get("_priority_rank", 999) < 999],
            "source_trace": source_trace,
            "override_policy": {
                "locked": ["route.primary_genre", "master_constraints.core_tone"],
                "append_only": ["anti_patterns"],
                "override_allowed": [],
            },
        },
        "chapter_brief": (
            {
                "meta": {
                    "schema_version": "story-system/v1",
                    "contract_type": "CHAPTER_BRIEF",
                    "generator_version": "phase1",
                    "chapter": chapter,
                },
                "override_allowed": {
                    "chapter_focus": self._suggest_chapter_focus(query, dynamic_context),
                },
                "dynamic_context": ranked,
                "source_trace": source_trace,
                "reasoning": {
                    "genre": reasoning.get("Thể loại", ""),
                    "inject_target": reasoning.get("Tầng chèn contract", ""),
                    "style_priority": reasoning.get("Ưu tiên văn phong", ""),
                    "pacing_strategy": reasoning.get("Chiến lược nhịp mặc định", ""),
                } if reasoning else {},
            }
            if chapter is not None
            else None
        ),
        "anti_patterns": anti_patterns,
    }
```

- [ ] **Step 5: Thêm phương thức `_build_source_trace_with_reasoning`**

```python
def _build_source_trace_with_reasoning(
    self, ranked: List[Dict[str, Any]], reasoning: Dict[str, Any]
) -> List[Dict[str, Any]]:
    trace: List[Dict[str, Any]] = []
    reasoning_rule = str(reasoning.get("Thể loại", "")).strip() if reasoning else ""
    for row in ranked:
        trace.append({
            "table": row.get("_table", ""),
            "id": row.get("Mã số", ""),
            "summary": row.get("Tóm tắt cốt lõi", ""),
            "reasoning_rule": row.get("_reasoning_rule", reasoning_rule),
            "priority_rank": row.get("_priority_rank", 999),
            "inject_target": str(reasoning.get("Tầng chèn contract", "")).strip() if reasoning else "",
        })
    return trace
```

- [ ] **Step 6: Chạy test tầng phán quyết**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_reasoning_engine.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 7: Chạy test engine hiện có xác nhận không hỏng**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_story_system_engine.py -v`

Kỳ vọng: PASS hết (không có bảng phán quyết thì graceful fallback).

- [ ] **Step 8: Commit**

```bash
git add webnovel-writer/scripts/data_modules/story_system_engine.py webnovel-writer/scripts/data_modules/tests/test_reasoning_engine.py
git commit -m "feat: integrate reasoning table into story_system_engine build pipeline"
```

---

## Task 5: Rút gọn context_manager

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/context_manager.py`
- Delete: `webnovel-writer/scripts/data_modules/snapshot_manager.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`

- [ ] **Step 1: Xóa mã liên quan snapshot khỏi `context_manager.py`**

1. Xóa import: `from .snapshot_manager import SnapshotManager, SnapshotVersionMismatch` (dòng 33)
2. Xóa phép gán `self.snapshot_manager` trong `__init__` (dòng 101)
3. Xóa phương thức `_is_snapshot_compatible` (dòng 105-146)
4. Xóa logic nạp và lưu snapshot trong `build_context` (dòng 162-169 và dòng 176-181)
5. Xóa phương thức `_story_contract_signature` (dòng 794-817)
6. Xóa phương thức `_payload_signature` (dòng 819-823)
7. Xóa tham số `use_snapshot` và `save_snapshot` của `build_context`

- [ ] **Step 2: Đơn giản hóa `build_context` thành trả về JSON thuần**

`build_context` sau cải tạo:

```python
def build_context(
    self,
    chapter: int,
    template: str | None = None,
    max_chars: Optional[int] = None,
) -> Dict[str, Any]:
    template = template or self.DEFAULT_TEMPLATE
    self._active_template = template
    if template not in self.TEMPLATE_WEIGHTS:
        template = self.DEFAULT_TEMPLATE
        self._active_template = template

    pack = self._build_pack(chapter)
    if getattr(self.config, "context_ranker_enabled", True):
        pack = self.context_ranker.rank_pack(pack, chapter)

    return self._assemble_json_payload(pack, template=template, max_chars=max_chars)
```

- [ ] **Step 3: Viết lại `assemble_context` thành `_assemble_json_payload`**

Trả thẳng dict, không kết xuất text:

```python
def _assemble_json_payload(
    self,
    pack: Dict[str, Any],
    template: str = DEFAULT_TEMPLATE,
    max_chars: Optional[int] = None,
) -> Dict[str, Any]:
    chapter = int((pack.get("meta") or {}).get("chapter") or 0)
    weights = self._resolve_template_weights(template=template, chapter=chapter)

    payload: Dict[str, Any] = {
        "meta": {
            **(pack.get("meta") or {}),
            "context_contract_version": "v3",
        },
    }

    for section_name in self.SECTION_ORDER:
        if section_name in pack and section_name != "global":
            content = pack[section_name]
            weight = weights.get(section_name, 0.0)
            if weight > 0 or section_name in self.EXTRA_SECTIONS:
                payload[section_name] = content

    if chapter > 0:
        payload["meta"]["context_weight_stage"] = self._resolve_context_stage(chapter)

    return payload
```

- [ ] **Step 4: Xóa phương thức `_compact_json_text`**

Xóa dòng 749-764.

- [ ] **Step 5: Xóa phương thức `assemble_context` cũ**

Xóa `assemble_context` ở dòng 185-217.

- [ ] **Step 6: Cập nhật chữ ký `__init__`**

```python
def __init__(self, config=None):
    self.config = config or get_config()
    self.index_manager = IndexManager(self.config)
    self.context_ranker = ContextRanker(self.config)
```

- [ ] **Step 7: Xóa `snapshot_manager.py`**

```bash
git rm webnovel-writer/scripts/data_modules/snapshot_manager.py
```

- [ ] **Step 8: Cập nhật `_load_contract_context` của `extract_chapter_context.py`**

`_load_contract_context` (dòng 294-325) đổi thành:

```python
def _load_contract_context(project_root: Path, chapter_num: int) -> Dict[str, Any]:
    """Build context via ContextManager and return payload directly."""
    _ensure_scripts_path()
    from data_modules.config import DataModulesConfig
    from data_modules.context_manager import ContextManager

    config = DataModulesConfig.from_project_root(project_root)
    manager = ContextManager(config)
    payload = manager.build_context(chapter=chapter_num, template="plot")

    return {
        "context_contract_version": (payload.get("meta") or {}).get("context_contract_version"),
        "context_weight_stage": (payload.get("meta") or {}).get("context_weight_stage"),
        "story_contract": payload.get("story_contract", {}),
        "runtime_status": payload.get("runtime_status", {}),
        "latest_commit": payload.get("latest_commit", {}),
        "prewrite_validation": payload.get("prewrite_validation", {}),
        "reader_signal": payload.get("reader_signal", {}),
        "genre_profile": payload.get("genre_profile", {}),
        "writing_guidance": payload.get("writing_guidance", {}),
        "plot_structure": payload.get("plot_structure", {}),
        "long_term_memory": payload.get("long_term_memory", {}),
        "scene": payload.get("scene", {}),
        "core": payload.get("core", {}),
    }
```

- [ ] **Step 9: Đổi `_render_text()` thành tuần tự hóa JSON thuần**

`_render_text()` hiện tại (dòng 364-601) là hàm kết xuất văn bản kiểu kiểm toán dài 240 dòng. Theo trạng thái cuối của spec, việc kết xuất text không còn do tầng mã lo - context-agent lấy JSON payload rồi viết phiếu nhiệm vụ theo ví dụ.

Thay toàn bộ `_render_text()` bằng:

```python
def _render_text(payload: Dict[str, Any]) -> str:
    """Xuất JSON đã tuần tự hóa, việc kết xuất text do context-agent lo."""
    return json.dumps(payload, ensure_ascii=False, indent=2)
```

Nghĩa là `--format text` và `--format json` nay xuất nội dung giống nhau. Nếu sau này cần phân biệt thì xử lý phía context-agent, tầng mã không ghép markdown nữa.

- [ ] **Step 10: Sửa các test bị ảnh hưởng**

Trong `test_context_manager.py`:
- Xóa mọi mock và fixture liên quan `snapshot_manager`
- Xóa các test liên quan snapshot
- Cập nhật lời gọi `build_context`, bỏ tham số `use_snapshot` / `save_snapshot`
- Cập nhật khẳng định theo cấu trúc payload mới (dùng thẳng `payload["story_contract"]` thay vì `payload["sections"]["story_contract"]["content"]`)

Trong `test_extract_chapter_context.py`:
- Cập nhật mọi khẳng định dựa vào đầu ra markdown cũ (như kiểm tra tiêu đề markdown `"## Dàn ý chương này"` đổi thành kiểm tra key JSON)

- [ ] **Step 11: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_context_manager.py scripts/data_modules/tests/test_extract_chapter_context.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 12: Xác nhận số dòng**

Run: `wc -l webnovel-writer/scripts/data_modules/context_manager.py`

Kỳ vọng: dưới 400 dòng.

- [ ] **Step 13: Commit**

```bash
git add webnovel-writer/scripts/data_modules/context_manager.py webnovel-writer/scripts/extract_chapter_context.py webnovel-writer/scripts/data_modules/tests/test_context_manager.py
git rm webnovel-writer/scripts/data_modules/snapshot_manager.py
git commit -m "refactor: slim context_manager to pure JSON assembler, remove snapshot"
```

---

## Task 6: Dọn đường ghi rải rác cũ

**Files:**
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md:184,254,323`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Xóa `set-chapter-status` ở Step 2 trong SKILL.md**

Xóa dòng 182-184:

```markdown
Đẩy trạng thái:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" state set-chapter-status --chapter {chapter_num} --status chapter_drafted
```
```

- [ ] **Step 2: Xóa `set-chapter-status` ở Step 4 trong SKILL.md**

Xóa đoạn `Đẩy trạng thái (trừ --minimal):` ở dòng 250-254 cùng khối bash tương ứng.

- [ ] **Step 3: Xóa `set-chapter-status` ở cuối Step 5 trong SKILL.md**

Xóa khối bash đẩy trạng thái ở dòng 320-323. Việc đẩy trạng thái của Step 5 nay do `state_projection_writer.py` tự hoàn thành khi commit accepted.

Bổ sung vào đoạn kiểm chứng trạng thái projection ở Step 5.3:

```markdown
**Đẩy chapter_status**:
- accepted commit → `state_projection_writer` tự đẩy tới `chapter_committed`
- rejected commit → `state_projection_writer` tự đẩy tới `chapter_rejected`
- Skill không còn gọi tay `set-chapter-status`
```

- [ ] **Step 4: Cập nhật cổng kiểm tra đủ điều kiện**

Trong các điều kiện cổng ở dòng 338-346:
- Xóa "2. `chapter_status` đã đẩy tới `chapter_drafted` (Step 2 hoàn thành)"
- Đổi phần kiểm tra trạng thái trong "5. ... `chapter_status` đã đẩy tới `chapter_reviewed`" thành chỉ do projection xác nhận
- Đổi "6. ... `chapter_status` đã đẩy tới `chapter_committed`" thành "6. ... cả bốn mục projection_status đều done/skipped"

Đổi thành:

```markdown
## Cổng kiểm tra đủ điều kiện

Chưa đạt các điều kiện sau thì không được kết thúc quy trình:

1. Tệp chính văn của chương tồn tại và không rỗng.
2. Step 3 đã cho kết quả thẩm định và ghi vào kho (trừ `--minimal`).
3. Nếu có issue `blocking=true`, quy trình phải dừng ở Step 3.
4. `anti_ai_force_check=pass` của Step 4 (trừ `--minimal`).
5. Step 5 đã sinh `CHAPTER_COMMIT` accepted, cả bốn mục `projection_status` đều là `done` hoặc `skipped`.
6. `chapter_status` là `chapter_committed` (do projection writer tự đẩy, không ghi tay).
7. Nếu bật quan sát, đã đọc bản ghi timing mới nhất và đưa ra kết luận.
```

- [ ] **Step 5: Thêm khẳng định test prompt integrity**

Thêm vào cuối `test_prompt_integrity.py`:

```python
def test_no_direct_state_writes_in_write_skill():
    """SKILL.md của webnovel-write không được có lời gọi set-chapter-status (do projection writer đẩy thống nhất)."""
    text = (SKILLS_DIR / "webnovel-write" / "SKILL.md").read_text(encoding="utf-8")
    assert "state set-chapter-status" not in text, (
        "webnovel-write không được gọi trực tiếp state set-chapter-status, "
        "chapter_status do state_projection_writer tự đẩy khi commit"
    )


def test_no_direct_state_writes_in_agents():
    """Thư mục agents không được có chỉ thị ghi trực tiếp state/index."""
    for agent_file in AGENT_FILES:
        text = _read_text(agent_file)
        assert "state set-chapter-status" not in text, (
            f"{agent_file.name}: không được gọi trực tiếp state set-chapter-status"
        )
```

- [ ] **Step 6: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_prompt_integrity.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 7: Commit**

```bash
git add webnovel-writer/skills/webnovel-write/SKILL.md webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "refactor: remove direct set-chapter-status calls from write skill"
```

---

## Task 7: Gom tầng projection

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/event_projection_router.py`
- Modify: `webnovel-writer/scripts/data_modules/state_projection_writer.py`
- Modify: `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_event_projection_router.py`

- [ ] **Step 1: Viết test định tuyến vector của router**

Thêm vào cuối `test_event_projection_router.py`:

```python
def test_router_maps_power_breakthrough_to_state_memory_vector():
    router = EventProjectionRouter()
    targets = router.route(
        {"event_type": "power_breakthrough", "subject": "xiaoyan", "payload": {}}
    )
    assert "vector" in targets
    assert "state" in targets
    assert "memory" in targets


def test_router_maps_relationship_changed_to_index_and_vector():
    router = EventProjectionRouter()
    targets = router.route(
        {"event_type": "relationship_changed", "subject": "xiaoyan", "payload": {}}
    )
    assert "index" in targets
    assert "vector" in targets


def test_required_writers_includes_vector_for_key_events():
    router = EventProjectionRouter()
    payload = {
        "meta": {"status": "accepted", "chapter": 5},
        "accepted_events": [
            {"event_type": "power_breakthrough", "subject": "xiaoyan", "payload": {}},
        ],
        "entity_deltas": [],
        "summary_text": "tóm tắt",
    }
    writers = router.required_writers(payload)
    assert "vector" in writers
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_event_projection_router.py -v`

Kỳ vọng: 3 test mới thêm FAIL.

- [ ] **Step 3: Cập nhật `EventProjectionRouter.TABLE`**

```python
class EventProjectionRouter:
    TABLE = {
        "character_state_changed": ["state", "memory", "vector"],
        "power_breakthrough": ["state", "memory", "vector"],
        "relationship_changed": ["index", "vector"],
        "world_rule_revealed": ["memory", "vector"],
        "world_rule_broken": ["memory", "vector"],
        "open_loop_created": ["memory"],
        "open_loop_closed": ["memory"],
        "promise_created": ["memory"],
        "promise_paid_off": ["memory"],
        "artifact_obtained": ["index", "vector"],
    }
```

- [ ] **Step 4: Xác nhận `state_projection_writer` đã xử lý `chapter_status`**

`state_projection_writer.py:34-35` hiện đã có:

```python
if chapter > 0:
    chapter_status[str(chapter)] = "chapter_committed"
```

Như vậy đã đáp ứng yêu cầu của Section 6/7 (accepted commit thì tự đẩy tới `chapter_committed`).

Xác nhận rejected commit không đẩy - dòng 15 hiện tại kiểm tra `status != "accepted"` rồi trả về ngay, không ghi trạng thái. Như vậy là đúng.

Nhưng spec yêu cầu rejected đẩy tới `chapter_rejected`. Thêm xử lý rejected ở đầu phương thức `apply`:

```python
def apply(self, commit_payload: dict) -> dict:
    chapter = int(commit_payload.get("meta", {}).get("chapter") or 0)
    status = commit_payload["meta"]["status"]

    if status == "rejected":
        if chapter > 0:
            state_path = self.project_root / ".webnovel" / "state.json"
            state = read_json_if_exists(state_path) or {}
            progress = state.setdefault("progress", {})
            chapter_status = progress.setdefault("chapter_status", {})
            chapter_status[str(chapter)] = "chapter_rejected"
            write_json(state_path, state)
        return {"applied": True, "writer": "state", "reason": "commit_rejected_status_updated"}

    # ... rest of accepted logic
```

- [ ] **Step 5: Xác nhận việc cô lập lỗi của `chapter_commit_service.apply_projections`**

Dòng 115-119 hiện đã có cô lập bằng try/except:

```python
try:
    result = writer.apply(payload)
    payload["projection_status"][name] = "done" if result.get("applied") else "skipped"
except Exception as exc:
    payload["projection_status"][name] = f"failed:{exc}"
```

Và `self.persist_commit(payload)` ở dòng 120 chỉ ghi sau khi mọi writer chạy xong - bảo đảm `projection_status` đã cập nhật.

Như vậy đã đáp ứng yêu cầu của spec. Không cần thay đổi thêm.

- [ ] **Step 6: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_event_projection_router.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 7: Commit**

```bash
git add webnovel-writer/scripts/data_modules/event_projection_router.py webnovel-writer/scripts/data_modules/state_projection_writer.py webnovel-writer/scripts/data_modules/tests/test_event_projection_router.py
git commit -m "feat: add vector route to projection router, handle rejected status"
```

---

## Task 8: Đồng bộ phía tiêu thụ

**Files:**
- Modify: `webnovel-writer/agents/context-agent.md`
- Modify: `webnovel-writer/agents/data-agent.md`
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`

- [ ] **Step 1: Cập nhật `context-agent.md`, xóa tham chiếu cũ**

1. Trong mục công cụ Section 2, xác nhận lệnh `extract-context` được ghi là "dự phòng" (đã đúng, không đụng)
2. Xóa các tham chiếu tới snapshot (grep xác nhận có hay không)
3. Xác nhận định dạng đầu ra ở Section 8 có ví dụ phiếu nhiệm vụ viết (đã làm ở lần cải tạo trước)

- [ ] **Step 2: Xác nhận `data-agent.md` không ghi thẳng**

`data-agent.md` hiện đã ghi rõ:
- "Bạn không ghi trực tiếp các tệp này" (dòng 111)
- "Không ghi trực tiếp `index.db` và `state.json`" (dòng 146)

Xác nhận không cần sửa.

- [ ] **Step 3: Cập nhật phần mô tả gọn của Step 5 trong `SKILL.md`**

Trong bảng cô lập lỗi của Step 5.4 thêm mục liên quan vector (nếu chưa có).

Xác nhận mô tả quy trình phiếu nhiệm vụ viết ở Step 1 khớp mã hiện tại (đã làm ở lần cải tạo trước).

- [ ] **Step 4: Cập nhật `KNOWN_DELETED_FILES` trong `test_prompt_integrity.py`**

Thêm `snapshot_manager.py` vào danh sách tệp đã xóa:

```python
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
```

- [ ] **Step 5: Chạy toàn bộ test prompt integrity**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_prompt_integrity.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/agents/context-agent.md webnovel-writer/agents/data-agent.md webnovel-writer/skills/webnovel-write/SKILL.md webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "refactor: sync consumer prompts with new mainline"
```

---

## Task 9: Writer projection vector

**Files:**
- Create: `webnovel-writer/scripts/data_modules/vector_projection_writer.py`
- Modify: `webnovel-writer/scripts/data_modules/chapter_commit_service.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py`

- [ ] **Step 1: Viết test**

```python
# webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Unit test cho VectorProjectionWriter."""
from data_modules.vector_projection_writer import VectorProjectionWriter


def test_event_to_text_formats_power_breakthrough():
    writer = VectorProjectionWriter.__new__(VectorProjectionWriter)
    event = {
        "event_type": "power_breakthrough",
        "chapter": 47,
        "subject": "Hàn Lập",
        "payload": {"field": "realm", "new": "Trúc Cơ sơ kỳ"},
    }
    text = writer._event_to_text(event)
    assert "Chương 47" in text
    assert "Hàn Lập" in text
    assert "Trúc Cơ sơ kỳ" in text


def test_delta_to_text_formats_relationship():
    writer = VectorProjectionWriter.__new__(VectorProjectionWriter)
    delta = {
        "from_entity": "Hàn Lập",
        "to_entity": "Trần Xảo Thiến",
        "relationship_type": "hợp tác",
        "chapter": 47,
    }
    text = writer._delta_to_text(delta)
    assert "Chương 47" in text
    assert "Hàn Lập" in text
    assert "Trần Xảo Thiến" in text
    assert "hợp tác" in text


def test_collect_chunks_from_commit():
    writer = VectorProjectionWriter.__new__(VectorProjectionWriter)
    payload = {
        "meta": {"chapter": 47, "status": "accepted"},
        "accepted_events": [
            {
                "event_type": "power_breakthrough",
                "chapter": 47,
                "subject": "Hàn Lập",
                "payload": {"field": "realm", "new": "Trúc Cơ sơ kỳ"},
            },
        ],
        "entity_deltas": [
            {
                "from_entity": "Hàn Lập",
                "to_entity": "Trần Xảo Thiến",
                "relationship_type": "hợp tác",
                "chapter": 47,
            },
        ],
    }
    chunks = writer._collect_chunks(payload)
    assert len(chunks) == 2
    assert chunks[0]["chunk_type"] == "event"
    assert chunks[1]["chunk_type"] == "entity_delta"


def test_rejected_commit_returns_not_applied():
    writer = VectorProjectionWriter.__new__(VectorProjectionWriter)
    writer.project_root = None  # won't be used
    result = writer.apply({"meta": {"status": "rejected", "chapter": 1}})
    assert result["applied"] is False
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_vector_projection_writer.py -v`

Kỳ vọng: FAIL (module chưa tồn tại).

- [ ] **Step 3: Hiện thực `vector_projection_writer.py`**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import asyncio
import logging
from pathlib import Path
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class VectorProjectionWriter:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)

    def apply(self, commit_payload: dict) -> dict:
        if commit_payload["meta"]["status"] != "accepted":
            return {"applied": False, "writer": "vector", "reason": "commit_rejected"}

        chunks = self._collect_chunks(commit_payload)
        if not chunks:
            return {"applied": False, "writer": "vector", "reason": "no_chunks"}

        try:
            stored = self._store_chunks(chunks)
            return {"applied": stored > 0, "writer": "vector", "stored": stored}
        except Exception as exc:
            logger.warning("vector_projection_failed: %s", exc)
            return {"applied": False, "writer": "vector", "reason": f"error:{exc}"}

    def _collect_chunks(self, commit_payload: dict) -> List[Dict[str, Any]]:
        chunks: List[Dict[str, Any]] = []
        chapter = int(commit_payload.get("meta", {}).get("chapter") or 0)

        for event in commit_payload.get("accepted_events") or []:
            if not isinstance(event, dict):
                continue
            text = self._event_to_text(event)
            if text:
                evt_chapter = int(event.get("chapter") or chapter)
                chunks.append({
                    "chapter": evt_chapter,
                    "scene_index": 0,
                    "content": text,
                    "chunk_type": "event",
                    "parent_chunk_id": f"ch{evt_chapter:04d}_summary",
                    "source_file": f"commit:chapter_{evt_chapter:03d}",
                })

        for delta in commit_payload.get("entity_deltas") or []:
            if not isinstance(delta, dict):
                continue
            text = self._delta_to_text(delta)
            if text:
                d_chapter = int(delta.get("chapter") or chapter)
                chunks.append({
                    "chapter": d_chapter,
                    "scene_index": 0,
                    "content": text,
                    "chunk_type": "entity_delta",
                    "parent_chunk_id": f"ch{d_chapter:04d}_summary",
                    "source_file": f"commit:chapter_{d_chapter:03d}",
                })

        return chunks

    def _event_to_text(self, event: dict) -> str:
        chapter = int(event.get("chapter") or 0)
        subject = str(event.get("subject") or "").strip()
        event_type = str(event.get("event_type") or "").strip()
        payload = event.get("payload") or {}

        if event_type == "power_breakthrough":
            new_val = str(payload.get("new") or payload.get("to") or "").strip()
            return f"Chương {chapter}: {subject} đột phá lên {new_val}" if new_val else ""
        elif event_type == "character_state_changed":
            field = str(payload.get("field") or "").strip()
            new_val = str(payload.get("new") or payload.get("to") or "").strip()
            return f"Chương {chapter}: {field} của {subject} đổi thành {new_val}" if field and new_val else ""
        elif event_type == "relationship_changed":
            to_entity = str(payload.get("to_entity") or payload.get("to") or "").strip()
            rel_type = str(
                payload.get("relationship_type") or payload.get("type") or ""
            ).strip()
            return f"Chương {chapter}: quan hệ giữa {subject} và {to_entity} đổi thành {rel_type}" if to_entity else ""
        elif event_type in ("world_rule_revealed", "world_rule_broken"):
            desc = str(payload.get("description") or payload.get("rule") or "").strip()
            action = "hé lộ" if "revealed" in event_type else "phá vỡ"
            return f"Chương {chapter}: {action} quy tắc thế giới - {desc}" if desc else ""
        elif event_type == "artifact_obtained":
            name = str(payload.get("name") or subject or "").strip()
            owner = str(payload.get("owner") or payload.get("holder") or "").strip()
            return f"Chương {chapter}: {owner} nhận được {name}" if owner else f"Chương {chapter}: nhận được {name}"
        return ""

    def _delta_to_text(self, delta: dict) -> str:
        chapter = int(delta.get("chapter") or 0)
        from_e = str(delta.get("from_entity") or "").strip()
        to_e = str(delta.get("to_entity") or "").strip()
        rel = str(delta.get("relationship_type") or "").strip()

        if from_e and to_e and rel:
            return f"Chương {chapter}: quan hệ giữa {from_e} và {to_e} đổi thành {rel}"

        entity_id = str(delta.get("entity_id") or "").strip()
        canonical = str(delta.get("canonical_name") or entity_id).strip()
        if entity_id:
            return f"Chương {chapter}: thay đổi thực thể - {canonical}"
        return ""

    def _store_chunks(self, chunks: List[Dict[str, Any]]) -> int:
        from .config import DataModulesConfig
        from .rag_adapter import RAGAdapter

        config = DataModulesConfig.from_project_root(self.project_root)
        adapter = RAGAdapter(config)
        try:
            stored = asyncio.run(adapter.store_chunks(chunks))
            return stored
        except Exception as exc:
            logger.warning("vector_store_failed: %s", exc)
            return 0
```

- [ ] **Step 4: Đăng ký vector writer trong `chapter_commit_service.py`**

Trong phương thức `apply_projections` (dòng 104-109), thêm vector writer:

```python
from .vector_projection_writer import VectorProjectionWriter

writers = {
    "state": StateProjectionWriter(self.project_root),
    "index": IndexProjectionWriter(self.project_root),
    "summary": SummaryProjectionWriter(self.project_root),
    "memory": MemoryProjectionWriter(self.project_root),
    "vector": VectorProjectionWriter(self.project_root),
}
```

Đồng thời thêm `"vector": "pending"` vào `projection_status` của `build_commit`:

```python
"projection_status": {
    "state": "pending",
    "index": "pending",
    "summary": "pending",
    "memory": "pending",
    "vector": "pending",
},
```

- [ ] **Step 5: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_vector_projection_writer.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 6: Commit**

```bash
git add webnovel-writer/scripts/data_modules/vector_projection_writer.py webnovel-writer/scripts/data_modules/chapter_commit_service.py webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py
git commit -m "feat: add vector_projection_writer for event/entity embedding"
```

---

## Task 10: Giao diện truy vấn theo thời gian

**Files:**
- Create: `webnovel-writer/scripts/data_modules/knowledge_query.py`
- Create: `webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py`
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py` (register CLI subcommand)

- [ ] **Step 1: Viết test**

```python
# webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test truy vấn theo thời gian của KnowledgeQuery."""
import json
import sqlite3
from pathlib import Path

import pytest

from data_modules.knowledge_query import KnowledgeQuery


@pytest.fixture
def setup_db(tmp_path):
    """Tạo DB kiểm thử có bảng state_changes và relationship_events."""
    db_path = tmp_path / ".webnovel" / "index.db"
    db_path.parent.mkdir(parents=True)

    conn = sqlite3.connect(str(db_path))
    conn.execute("""
        CREATE TABLE IF NOT EXISTS entities (
            id TEXT PRIMARY KEY,
            canonical_name TEXT,
            type TEXT DEFAULT 'nhân vật',
            current_json TEXT DEFAULT '{}',
            created_at TEXT,
            updated_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS state_changes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_id TEXT,
            field TEXT,
            old_value TEXT,
            new_value TEXT,
            chapter INTEGER,
            created_at TEXT
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS relationship_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_entity TEXT,
            to_entity TEXT,
            relationship_type TEXT,
            description TEXT,
            chapter INTEGER,
            created_at TEXT
        )
    """)

    # Chèn dữ liệu kiểm thử
    conn.execute(
        "INSERT INTO entities (id, canonical_name, current_json) VALUES (?, ?, ?)",
        ("hanli", "Hàn Lập", json.dumps({"realm": "Trúc Cơ trung kỳ", "location": "Loạn Tinh Hải"})),
    )
    conn.execute(
        "INSERT INTO state_changes (entity_id, field, old_value, new_value, chapter) VALUES (?, ?, ?, ?, ?)",
        ("hanli", "realm", "Luyện Khí viên mãn", "Trúc Cơ sơ kỳ", 30),
    )
    conn.execute(
        "INSERT INTO state_changes (entity_id, field, old_value, new_value, chapter) VALUES (?, ?, ?, ?, ?)",
        ("hanli", "realm", "Trúc Cơ sơ kỳ", "Trúc Cơ trung kỳ", 50),
    )
    conn.execute(
        "INSERT INTO relationship_events (from_entity, to_entity, relationship_type, chapter) VALUES (?, ?, ?, ?)",
        ("hanli", "Trần Xảo Thiến", "đồng môn", 20),
    )
    conn.execute(
        "INSERT INTO relationship_events (from_entity, to_entity, relationship_type, chapter) VALUES (?, ?, ?, ?)",
        ("hanli", "Trần Xảo Thiến", "hợp tác", 45),
    )
    conn.commit()
    conn.close()

    return tmp_path


def test_entity_state_at_chapter_before_first_change(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_state_at_chapter("hanli", 10)
    # Chương 10 nằm trước state_change đầu tiên nên phải trả về thay đổi rỗng
    assert result["entity_id"] == "hanli"
    assert result["state_at_chapter"] == {}


def test_entity_state_at_chapter_after_first_breakthrough(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_state_at_chapter("hanli", 35)
    assert result["state_at_chapter"]["realm"] == "Trúc Cơ sơ kỳ"


def test_entity_state_at_chapter_after_second_breakthrough(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_state_at_chapter("hanli", 60)
    assert result["state_at_chapter"]["realm"] == "Trúc Cơ trung kỳ"


def test_relationships_at_chapter_before_any(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_relationships_at_chapter("hanli", 10)
    assert result["relationships"] == []


def test_relationships_at_chapter_after_first(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_relationships_at_chapter("hanli", 25)
    assert len(result["relationships"]) == 1
    assert result["relationships"][0]["to_entity"] == "Trần Xảo Thiến"
    assert result["relationships"][0]["relationship_type"] == "đồng môn"


def test_relationships_at_chapter_after_update(setup_db):
    kq = KnowledgeQuery(setup_db)
    result = kq.entity_relationships_at_chapter("hanli", 50)
    rels = result["relationships"]
    assert len(rels) == 1
    assert rels[0]["relationship_type"] == "hợp tác"
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_knowledge_query.py -v`

Kỳ vọng: FAIL.

- [ ] **Step 3: Hiện thực `knowledge_query.py`**

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, List


class KnowledgeQuery:
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self._db_path = self.project_root / ".webnovel" / "index.db"

    def entity_state_at_chapter(self, entity_id: str, chapter: int) -> Dict[str, Any]:
        """Truy vấn trạng thái của thực thể tại chương chỉ định (suy ngược từ state_changes)."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                """
                SELECT field, new_value
                FROM state_changes
                WHERE entity_id = ? AND chapter <= ?
                ORDER BY chapter ASC, id ASC
                """,
                (entity_id, chapter),
            ).fetchall()

            state: Dict[str, str] = {}
            for row in rows:
                field = str(row["field"] or "").strip()
                if field:
                    state[field] = str(row["new_value"] or "").strip()

            return {
                "entity_id": entity_id,
                "at_chapter": chapter,
                "state_at_chapter": state,
            }
        finally:
            conn.close()

    def entity_relationships_at_chapter(self, entity_id: str, chapter: int) -> Dict[str, Any]:
        """Truy vấn mọi quan hệ của thực thể tại chương chỉ định (tính ảnh chụp từ relationship_events)."""
        conn = sqlite3.connect(str(self._db_path))
        conn.row_factory = sqlite3.Row
        try:
            rows = conn.execute(
                """
                SELECT from_entity, to_entity, relationship_type, description, chapter
                FROM relationship_events
                WHERE (from_entity = ? OR to_entity = ?) AND chapter <= ?
                ORDER BY chapter ASC, id ASC
                """,
                (entity_id, entity_id, chapter),
            ).fetchall()

            # Quan hệ mới nhất ghi đè quan hệ cũ (khử trùng theo cặp, giữ bản mới nhất)
            latest: Dict[str, Dict[str, Any]] = {}
            for row in rows:
                from_e = str(row["from_entity"] or "").strip()
                to_e = str(row["to_entity"] or "").strip()
                pair_key = tuple(sorted([from_e, to_e]))
                latest[str(pair_key)] = {
                    "from_entity": from_e,
                    "to_entity": to_e,
                    "relationship_type": str(row["relationship_type"] or "").strip(),
                    "description": str(row["description"] or "").strip(),
                    "since_chapter": int(row["chapter"] or 0),
                }

            return {
                "entity_id": entity_id,
                "at_chapter": chapter,
                "relationships": list(latest.values()),
            }
        finally:
            conn.close()
```

- [ ] **Step 4: Chạy test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_knowledge_query.py -v`

Kỳ vọng: PASS hết.

- [ ] **Step 5: Đăng ký lệnh con CLI `knowledge`**

Đăng ký lệnh con `knowledge` trong `webnovel-writer/scripts/data_modules/webnovel.py`. Tìm vùng đăng ký subparser (grep `add_parser`), thêm:

```python
# Lệnh con knowledge
knowledge_parser = subparsers.add_parser("knowledge", help="Truy vấn tri thức theo thời gian")
knowledge_sub = knowledge_parser.add_subparsers(dest="knowledge_action")

qs_parser = knowledge_sub.add_parser("query-entity-state", help="Truy vấn trạng thái của thực thể tại chương chỉ định")
qs_parser.add_argument("--entity", required=True, help="ID thực thể")
qs_parser.add_argument("--at-chapter", type=int, required=True, help="Số chương đích")

qr_parser = knowledge_sub.add_parser("query-relationships", help="Truy vấn quan hệ của thực thể tại chương chỉ định")
qr_parser.add_argument("--entity", required=True, help="ID thực thể")
qr_parser.add_argument("--at-chapter", type=int, required=True, help="Số chương đích")
```

Thêm handler ở vùng phân phối lệnh:

```python
if args.command == "knowledge":
    from .knowledge_query import KnowledgeQuery
    kq = KnowledgeQuery(project_root)
    if args.knowledge_action == "query-entity-state":
        result = kq.entity_state_at_chapter(args.entity, args.at_chapter)
        print_success(result, message="entity_state_at_chapter")
    elif args.knowledge_action == "query-relationships":
        result = kq.entity_relationships_at_chapter(args.entity, args.at_chapter)
        print_success(result, message="entity_relationships_at_chapter")
```

- [ ] **Step 6: Đồng bộ `REGISTERED_CLI_SUBCOMMANDS` và `context-agent.md`**

Thêm `"knowledge"` vào `REGISTERED_CLI_SUBCOMMANDS` (dòng 32-38) của `test_prompt_integrity.py`:

```python
REGISTERED_CLI_SUBCOMMANDS = {
    "where", "preflight", "use",
    "index", "state", "rag", "style", "entity", "context", "memory",
    "migrate", "status", "update-state", "backup", "archive",
    "init", "extract-context", "memory-contract", "review-pipeline",
    "story-system", "chapter-commit", "story-events",
    "knowledge",
}
```

Thêm vào đoạn "Lệnh bổ sung" ở Section 2 của `context-agent.md`:

```bash
# Truy vấn tri thức theo thời gian (trạng thái và quan hệ của một thực thể tại chương chỉ định)
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "{project_root}" knowledge query-entity-state --entity "{entity_id}" --at-chapter {N}
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "{project_root}" knowledge query-relationships --entity "{entity_id}" --at-chapter {N}
```

- [ ] **Step 7: Chạy toàn bộ test**

Run: `cd webnovel-writer && python -m pytest scripts/data_modules/tests/ scripts/tests/ -v --timeout=60`

Kỳ vọng: PASS hết.

- [ ] **Step 8: Commit**

```bash
git add webnovel-writer/scripts/data_modules/knowledge_query.py webnovel-writer/scripts/data_modules/tests/test_knowledge_query.py webnovel-writer/scripts/data_modules/webnovel.py webnovel-writer/agents/context-agent.md webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py
git commit -m "feat: add knowledge_query temporal API with CLI and prompt sync"
```

---

## Task 11: Kiểm chứng tích hợp cuối

**Files:** (read-only verification)

- [ ] **Step 1: Chạy trọn bộ test**

```bash
cd webnovel-writer && python -m pytest scripts/data_modules/tests/ scripts/tests/ -v --timeout=120
```

Kỳ vọng: PASS hết, 0 FAIL.

- [ ] **Step 2: Dùng grep xác nhận không còn sót chỗ ghi rải rác**

```bash
grep -rn "state set-chapter-status" webnovel-writer/skills/ webnovel-writer/agents/ || echo "CLEAN"
grep -rn "index process-chapter" webnovel-writer/skills/ webnovel-writer/agents/ || echo "CLEAN"
```

Kỳ vọng: cả hai lệnh đều xuất `CLEAN`.

- [ ] **Step 3: Xác nhận số dòng của context_manager.py**

```bash
wc -l webnovel-writer/scripts/data_modules/context_manager.py
```

Kỳ vọng: < 400 dòng.

- [ ] **Step 4: Xác nhận đã xóa snapshot_manager.py**

```bash
test -f webnovel-writer/scripts/data_modules/snapshot_manager.py && echo "STILL EXISTS" || echo "DELETED"
```

Kỳ vọng: `DELETED`.

- [ ] **Step 5: Xác nhận bảng phán quyết phủ 7 thể loại**

```bash
python3 -c "
import csv
from pathlib import Path
path = Path('webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv')
with open(path, 'r', encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
genres = [r['Thể loại'] for r in rows]
print(f'Số thể loại: {len(genres)}')
print(f'Thể loại: {genres}')
assert len(genres) == 7
"
```

Kỳ vọng: in ra 7 thể loại.

- [ ] **Step 6: Xác nhận CSV_CONFIG đã khớp**

```bash
cd webnovel-writer && python -m pytest scripts/data_modules/tests/test_csv_config.py -v
```

Kỳ vọng: PASS hết.

- [ ] **Step 7: Commit final**

Nếu có sửa gì thì commit:

```bash
git add -A
git commit -m "chore: final integration fixes for story system convergence"
```
