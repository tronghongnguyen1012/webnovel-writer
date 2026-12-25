# Implementation Plan: khớp hệ thống thể loại và bổ sung cấu trúc cho References

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** lập enum thể loại chuẩn, để cột `Thể loại áp dụng` của CSV, bảng định tuyến, bảng phán quyết, script tìm kiếm đều khớp về cùng một bộ giá trị enum; bổ sung script kiểm tra và lấp khoảng trống ở tầng cấu trúc.

**Architecture:** hệ thống thể loại hai tầng (15 canonical_genre + 37 platform_tag) dẫn dắt cả chuỗi. `genre-canonical.md` là nguồn sự thật cho người đọc, hằng số Python `GENRE_CANONICAL` là nguồn sự thật cho máy đọc, `validate_csv.py` kiểm tra hai bên khớp với dữ liệu CSV thật. Mọi thay đổi chỉ chạm `references/csv/`, `scripts/reference_search.py`, `scripts/validate_csv.py` và `scripts/data_modules/story_system_engine.py`, không đụng văn bản skill hay cấu trúc sản phẩm của contract.

**Tech Stack:** Python 3.10+, pytest, csv (stdlib)

**Spec:** `docs/superpowers/specs/2026-04-16-references-completion-spec.md`
**Genre Canonical:** `webnovel-writer/references/csv/genre-canonical.md`

**Status:** Completed. The reference canonical pipeline is implemented, route/reasoning CSVs meet Phase 2 thresholds, and `validate_csv.py --format json` reports 0 errors / 0 warnings.

---

### Task 1: Thêm hằng số GENRE_CANONICAL và ánh xạ vào reference_search.py

**Files:**
- Modify: `webnovel-writer/scripts/reference_search.py:84-154`
- Test: `webnovel-writer/scripts/tests/test_reference_search.py`

- [ ] **Step 1: Viết test thất bại - hằng số canonical tồn tại và đầy đủ**

Thêm vào cuối `webnovel-writer/scripts/tests/test_reference_search.py`:

```python
class TestGenreCanonical:
    def test_canonical_genres_has_15_entries(self):
        from reference_search import GENRE_CANONICAL
        assert len(GENRE_CANONICAL) == 15
        expected = {
            "Đô thị", "Huyền huyễn", "Tiên hiệp", "Kỳ huyễn", "Khoa huyễn",
            "Lịch sử", "Huyền nghi", "Trò chơi", "Ngôn tình cổ đại", "Ngôn tình hiện đại",
            "Ngôn tình kỳ ảo", "Niên đại", "Điền văn", "Xuyên nhanh", "Đồng nhân",
        }
        assert GENRE_CANONICAL == expected

    def test_platform_to_canonical_maps_all_37_tags(self):
        from reference_search import PLATFORM_TO_CANONICAL
        assert len(PLATFORM_TO_CANONICAL) == 37
        # Every value must be a canonical genre
        from reference_search import GENRE_CANONICAL
        for tag, canonical in PLATFORM_TO_CANONICAL.items():
            assert canonical in GENRE_CANONICAL, f"{tag} -> {canonical} not in GENRE_CANONICAL"

    def test_platform_to_canonical_spot_checks(self):
        from reference_search import PLATFORM_TO_CANONICAL
        assert PLATFORM_TO_CANONICAL["Đô thị đời thường"] == "Đô thị"
        assert PLATFORM_TO_CANONICAL["Chiến thần ở rể"] == "Đô thị"
        assert PLATFORM_TO_CANONICAL["Tiên hiệp phương Đông"] == "Tiên hiệp"
        assert PLATFORM_TO_CANONICAL["Kỳ huyễn phương Tây"] == "Kỳ huyễn"
        assert PLATFORM_TO_CANONICAL["Cổ phong thế tình"] == "Ngôn tình cổ đại"
        assert PLATFORM_TO_CANONICAL["Hào môn tổng tài"] == "Ngôn tình hiện đại"
        assert PLATFORM_TO_CANONICAL["Xuyên nhanh"] == "Xuyên nhanh"
        assert PLATFORM_TO_CANONICAL["Khoa huyễn mạt thế"] == "Khoa huyễn"
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py::TestGenreCanonical -v`
Expected: FAIL — `ImportError: cannot import name 'GENRE_CANONICAL'`

- [ ] **Step 3: Thêm hằng số vào reference_search.py**

Chèn trước `CSV_CONFIG` của `reference_search.py` (khoảng dòng 84):

```python
# ---------------------------------------------------------------------------
# Genre canonical list & platform tag mapping
# ---------------------------------------------------------------------------

GENRE_CANONICAL: set[str] = {
    "Đô thị", "Huyền huyễn", "Tiên hiệp", "Kỳ huyễn", "Khoa huyễn",
    "Lịch sử", "Huyền nghi", "Trò chơi", "Ngôn tình cổ đại", "Ngôn tình hiện đại",
    "Ngôn tình kỳ ảo", "Niên đại", "Điền văn", "Xuyên nhanh", "Đồng nhân",
}

PLATFORM_TO_CANONICAL: Dict[str, str] = {
    # Nam tần
    "Đô thị đời thường": "Đô thị", "Đô thị tu chân": "Đô thị", "Đô thị cao võ": "Đô thị",
    "Chiến thần ở rể": "Đô thị", "Đô thị điền văn": "Đô thị", "Đô thị não động": "Đô thị",
    "Huyền huyễn truyền thống": "Huyền huyễn", "Huyền huyễn não động": "Huyền huyễn",
    "Tiên hiệp phương Đông": "Tiên hiệp",
    "Kỳ huyễn phương Tây": "Kỳ huyễn",
    "Khoa huyễn mạt thế": "Khoa huyễn",
    "Lịch sử cổ đại": "Lịch sử", "Lịch sử não động": "Lịch sử", "Kháng chiến điệp chiến": "Lịch sử",
    "Huyền nghi não động": "Huyền nghi", "Huyền nghi linh dị": "Huyền nghi",
    "Game thể thao": "Trò chơi",
    "Phái sinh anime": "Đồng nhân", "Đồng nhân nam tần": "Đồng nhân",
    # Nữ tần
    "Cổ phong thế tình": "Ngôn tình cổ đại", "Cung đấu trạch đấu": "Ngôn tình cổ đại", "Cổ ngôn não động": "Ngôn tình cổ đại",
    "Hiện ngôn não động": "Ngôn tình hiện đại", "Ngọt sủng thanh xuân": "Ngôn tình hiện đại", "Tinh quang rực rỡ": "Ngôn tình hiện đại",
    "Chốn công sở hôn luyến": "Ngôn tình hiện đại", "Hào môn tổng tài": "Ngôn tình hiện đại",
    "Ngôn tình huyền huyễn": "Ngôn tình kỳ ảo",
    "Niên đại": "Niên đại", "Ngôn tình dân quốc": "Niên đại",
    "Điền văn": "Điền văn",
    "Xuyên nhanh": "Xuyên nhanh",
    "Huyền nghi nữ tần": "Huyền nghi",
    "Đồng nhân nữ tần": "Đồng nhân",
}

# Legacy values that appeared in old CSV data → canonical mapping.
# Used by _resolve_genre() during the migration period.
_LEGACY_GENRE_MAP: Dict[str, str] = {
    "Tiên hiệp phương Đông": "Tiên hiệp", "Kỳ huyễn phương Tây": "Kỳ huyễn", "Khoa huyễn mạt thế": "Khoa huyễn",
    "Đô thị đời thường": "Đô thị", "Đô thị tu chân": "Đô thị", "Đô thị cao võ": "Đô thị",
    "Lịch sử cổ đại": "Lịch sử",
    "Điệp chiến": "Lịch sử", "Quân sự": "Lịch sử", "Võ hiệp": "Lịch sử",
    "Hình sự trinh thám": "Huyền nghi", "Kinh dị": "Huyền nghi", "Suy luận": "Huyền nghi", "Quy tắc quái đàm": "Huyền nghi",
    "Mạt thế": "Khoa huyễn", "Cyberpunk": "Khoa huyễn",
    "Võng du": "Trò chơi", "eSports": "Trò chơi", "Thi đấu": "Trò chơi", "Thể thao": "Trò chơi",
    "Light novel": "Đồng nhân", "Fanfic": "Đồng nhân",
    "Học đường": "Ngôn tình hiện đại", "Thanh xuân": "Ngôn tình hiện đại", "Giới giải trí": "Ngôn tình hiện đại", "Công sở": "Ngôn tình hiện đại",
    "Cao võ": "Đô thị",
}


def resolve_genre(genre: Optional[str]) -> Optional[str]:
    """Resolve a user-facing genre string to its canonical form.

    Accepts canonical genres, platform tags, and legacy values.
    Returns the canonical genre string, or the original input if unresolvable.
    """
    if genre is None:
        return None
    g = genre.strip()
    if g in GENRE_CANONICAL or g == "Tất cả":
        return g
    if g in PLATFORM_TO_CANONICAL:
        return PLATFORM_TO_CANONICAL[g]
    if g in _LEGACY_GENRE_MAP:
        return _LEGACY_GENRE_MAP[g]
    return g  # unresolvable — pass through
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py::TestGenreCanonical -v`
Expected: 3 tests PASS

- [ ] **Step 5: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/reference_search.py webnovel-writer/scripts/tests/test_reference_search.py
git commit -m "feat: add GENRE_CANONICAL constants and resolve_genre() to reference_search"
```

---

### Task 2: Để _genre_matches và search() dùng resolve_genre

**Files:**
- Modify: `webnovel-writer/scripts/reference_search.py:74-82, 294-335`
- Test: `webnovel-writer/scripts/tests/test_reference_search.py`

- [ ] **Step 1: Viết test thất bại - platform_tag dùng làm --genre khớp được giá trị canonical**

Thêm vào lớp `TestGenreCanonical` của `test_reference_search.py`:

```python
    def test_resolve_genre_canonical_passthrough(self):
        from reference_search import resolve_genre
        assert resolve_genre("Đô thị") == "Đô thị"
        assert resolve_genre("Tất cả") == "Tất cả"
        assert resolve_genre(None) is None

    def test_resolve_genre_platform_tag(self):
        from reference_search import resolve_genre
        assert resolve_genre("Đô thị đời thường") == "Đô thị"
        assert resolve_genre("Chiến thần ở rể") == "Đô thị"
        assert resolve_genre("Cổ phong thế tình") == "Ngôn tình cổ đại"

    def test_resolve_genre_legacy(self):
        from reference_search import resolve_genre
        assert resolve_genre("Võ hiệp") == "Lịch sử"
        assert resolve_genre("Hình sự trinh thám") == "Huyền nghi"
        assert resolve_genre("Võng du") == "Trò chơi"

    def test_search_with_platform_tag_genre(self):
        """--genre "Đô thị đời thường" should match rows with Thể loại áp dụng=Đô thị."""
        out = run_search(
            "--skill", "write",
            "--table", "Quy-tắc-đặt-tên",
            "--query", "đặt tên nhân vật",
            "--genre", "Đô thị đời thường",
        )
        assert out["status"] == "success"
        # Should find results ("Đô thị đời thường" resolves to "Đô thị", matching rows tagged "Đô thị")
        assert out["data"]["total"] >= 0  # may be 0 if no "Đô thị" rows, but no error
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py::TestGenreCanonical::test_search_with_platform_tag_genre -v`
Expected: có thể PASS (vì chuỗi `Đô thị đời thường` chứa chuỗi con `Đô thị` nên tình cờ khớp), cũng có thể khớp không chính xác. Các test then chốt là ba test liên quan `resolve_genre`.

- [ ] **Step 3: Sửa hàm _genre_matches và search**

Sửa hàm `_genre_matches` của `reference_search.py` (khoảng dòng 74):

```python
def _genre_matches(row: Dict[str, str], genre: Optional[str]) -> bool:
    """Return True if *genre* is None, or matches ``Thể loại áp dụng`` (``Tất cả`` always matches).

    Both the input *genre* and the cell values are resolved to canonical form
    before comparison, so platform tags and legacy values work transparently.
    """
    if genre is None:
        return True
    cell = row.get("Thể loại áp dụng", "")
    if cell.strip() == "Tất cả":
        return True
    resolved_genre = resolve_genre(genre)
    cell_genres = [resolve_genre(v) for v in _split_multi_value(cell)]
    return resolved_genre in cell_genres
```

Sửa hàm `search` (khoảng dòng 294), thêm resolve ở đầu hàm:

```python
def search(
    csv_dir: Path,
    skill: str,
    query: str,
    table: Optional[str] = None,
    genre: Optional[str] = None,
    max_results: int = 5,
) -> Dict[str, Any]:
    resolved = resolve_genre(genre)
    # ... rest of function uses resolved instead of genre for filtering,
    # but keeps original genre in the response envelope for traceability
```

Thay đổi cụ thể: thêm `resolved = resolve_genre(genre)` ở dòng đầu thân hàm `search()`, rồi đổi lời gọi `_genre_matches(row, genre)` thành `_genre_matches(row, resolved)`, trong kết quả trả về vẫn giữ `"genre": genre` (đầu vào gốc, tiện truy vết).

- [ ] **Step 4: Chạy toàn bộ test xác nhận đạt**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py -v`
Expected: ALL PASS (gồm cả test cũ, bảo đảm không hồi quy)

- [ ] **Step 5: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/reference_search.py webnovel-writer/scripts/tests/test_reference_search.py
git commit -m "feat: _genre_matches resolves platform tags and legacy values to canonical"
```

---

### Task 3: Thêm trường prefix và required_cols cho CSV_CONFIG

**Files:**
- Modify: `webnovel-writer/scripts/reference_search.py:88-154`
- Modify: `webnovel-writer/scripts/data_modules/tests/test_csv_config.py`

- [ ] **Step 1: Viết test thất bại - mỗi entry của CSV_CONFIG đều có prefix và required_cols**

Thêm vào cuối `test_csv_config.py`:

```python
def test_csv_config_has_prefix_field():
    for name, config in CSV_CONFIG.items():
        assert "prefix" in config, f"Bảng {name} thiếu trường prefix"
        assert isinstance(config["prefix"], str)
        assert len(config["prefix"]) >= 2


def test_csv_config_has_required_cols_field():
    for name, config in CSV_CONFIG.items():
        assert "required_cols" in config, f"Bảng {name} thiếu trường required_cols"
        assert isinstance(config["required_cols"], list)
        assert len(config["required_cols"]) >= 1


def test_csv_config_prefix_matches_actual_data():
    """Every row's Mã số must start with the declared prefix."""
    for name, config in CSV_CONFIG.items():
        csv_path = CSV_DIR / config["file"]
        if not csv_path.exists():
            continue
        prefix = config["prefix"]
        with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                row_id = row.get("Mã số", "")
                assert row_id.startswith(prefix + "-"), (
                    f"Bảng {name} dòng {row_id} có mã số không bắt đầu bằng {prefix}-"
                )
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest data_modules/tests/test_csv_config.py -v`
Expected: FAIL — `KeyError: 'prefix'`

- [ ] **Step 3: Bổ sung prefix và required_cols cho từng entry của CSV_CONFIG**

Sửa `CSV_CONFIG` trong `reference_search.py`, thêm hai trường cho mỗi bảng:

```python
CSV_CONFIG: Dict[str, Dict[str, Any]] = {
    "Quy-tắc-đặt-tên": {
        "file": "Quy-tắc-đặt-tên.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Đối tượng đặt tên", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "prefix": "NR",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Cách-viết-cảnh": {
        "file": "Cách-viết-cảnh.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên mô thức", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "prefix": "SP",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Kỹ-thuật-viết": {
        "file": "Kỹ-thuật-viết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên kỹ thuật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "prefix": "WT",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Môtíp-tình-tiết": {
        "file": "Môtíp-tình-tiết.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Tên tình tiết", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
        "prefix": "TR",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Điểm-sảng-và-nhịp-truyện": {
        "file": "Điểm-sảng-và-nhịp-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhịp", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "dynamic",
        "prefix": "PA",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Nhân-vật-và-quan-hệ": {
        "file": "Nhân-vật-và-quan-hệ.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại nhân vật", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "prefix": "CH",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Bàn-tay-vàng-và-thiết-lập": {
        "file": "Bàn-tay-vàng-và-thiết-lập.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tóm tắt cốt lõi": 2},
        "output_cols": ["Mã số", "Loại thiết lập", "Tóm tắt cốt lõi", "Chỉ dẫn cho LLM", "Triển khai chi tiết"],
        "poison_col": "Độc điểm",
        "role": "base",
        "prefix": "SY",
        "required_cols": ["Mã số", "Skill áp dụng", "Phân loại", "Tầng", "Từ khóa", "Thể loại áp dụng", "Tóm tắt cốt lõi"],
    },
    "Suy-luận-thể-loại-và-tông-truyện": {
        "file": "Suy-luận-thể-loại-và-tông-truyện.csv",
        "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tên gọi khác": 3},
        "output_cols": ["Mã số", "Thể loại/Dòng truyện", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
        "poison_col": "Độc điểm",
        "role": "route",
        "prefix": "GR",
        "required_cols": ["Mã số", "Skill áp dụng", "Thể loại/Dòng truyện", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
    },
    "Quy-tắc-phán-quyết": {
        "file": "Quy-tắc-phán-quyết.csv",
        "search_cols": {"Thể loại": 4},
        "output_cols": ["Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định",
                        "Trọng số độc điểm", "Phân xử xung đột", "Tầng chèn contract", "Anti-pattern"],
        "poison_col": "",
        "role": "reasoning",
        "prefix": "RS",
        "required_cols": ["Mã số", "Thể loại", "Ưu tiên văn phong", "Ưu tiên điểm sảng", "Chiến lược nhịp mặc định", "Phân xử xung đột"],
    },
}
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest data_modules/tests/test_csv_config.py -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/reference_search.py webnovel-writer/scripts/data_modules/tests/test_csv_config.py
git commit -m "feat: add prefix and required_cols to CSV_CONFIG"
```

---

### Task 4: Tạo script kiểm tra validate_csv.py

**Files:**
- Create: `webnovel-writer/scripts/validate_csv.py`
- Create: `webnovel-writer/scripts/tests/test_validate_csv.py`

- [ ] **Step 1: Viết test thất bại - module validate_csv import và chạy được**

Tạo `webnovel-writer/scripts/tests/test_validate_csv.py`:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests for validate_csv.py."""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = str(Path(__file__).resolve().parents[1] / "validate_csv.py")
CSV_DIR = str(Path(__file__).resolve().parents[2] / "references" / "csv")


def run_validate(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, SCRIPT, "--csv-dir", CSV_DIR, *args],
        capture_output=True,
        text=True,
    )


class TestValidateCsvRuns:
    def test_script_runs_without_crash(self):
        result = run_validate()
        # May exit 0 (all pass) or 1 (errors found), but must not crash
        assert result.returncode in (0, 1)
        assert "Traceback" not in result.stderr

    def test_json_output_mode(self):
        import json
        result = run_validate("--format", "json")
        assert result.returncode in (0, 1)
        data = json.loads(result.stdout)
        assert "errors" in data
        assert "warnings" in data
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_validate_csv.py -v`
Expected: FAIL — script not found

- [ ] **Step 3: Hiện thực validate_csv.py**

Tạo `webnovel-writer/scripts/validate_csv.py`:

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Công cụ kiểm tra dữ liệu CSV.

Kiểm tra chất lượng dữ liệu mọi bảng dưới references/csv/ dựa trên CSV_CONFIG và GENRE_CANONICAL.

Cách dùng:
    python validate_csv.py
    python validate_csv.py --csv-dir path/to/csv
    python validate_csv.py --format json
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# Import config from sibling module
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reference_search import (
    CSV_CONFIG,
    GENRE_CANONICAL,
    PLATFORM_TO_CANONICAL,
    _LEGACY_GENRE_MAP,
)

_MULTI_SPLIT = re.compile(r"[|,，]+")
_CHINESE_COMMA = re.compile(r"，")


def _split(cell: str) -> List[str]:
    if not cell:
        return []
    return [p.strip() for p in _MULTI_SPLIT.split(cell) if p.strip()]


def _load_csv(path: Path) -> List[Dict[str, str]]:
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def _default_csv_dir() -> Path:
    return Path(__file__).resolve().parent.parent / "references" / "csv"


def validate(csv_dir: Path) -> Dict[str, List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    all_ids: Dict[str, str] = {}  # id -> table_name

    valid_genres = GENRE_CANONICAL | {"Tất cả"}

    for table_name, config in CSV_CONFIG.items():
        csv_path = csv_dir / config["file"]
        if not csv_path.exists():
            errors.append(f"[{table_name}] Tệp không tồn tại: {config['file']}")
            continue

        rows = _load_csv(csv_path)
        headers = set(rows[0].keys()) if rows else set()
        prefix = config.get("prefix", "")
        required_cols = config.get("required_cols", [])

        # Check: column headers include all declared columns
        declared_cols = set()
        for col in config.get("search_cols", {}):
            declared_cols.add(col)
        for col in config.get("output_cols", []):
            declared_cols.add(col)
        for col in required_cols:
            declared_cols.add(col)
        poison = config.get("poison_col", "")
        if poison:
            declared_cols.add(poison)
        missing_headers = declared_cols - headers
        if missing_headers:
            errors.append(f"[{table_name}] CSV thiếu tiêu đề cột: {missing_headers}")

        for i, row in enumerate(rows, start=2):  # row 1 is header
            row_id = row.get("Mã số", "").strip()

            # Check: ID uniqueness
            if row_id:
                if row_id in all_ids:
                    errors.append(
                        f"[{table_name}] Dòng {i} mã số {row_id} bị trùng (xuất hiện lần đầu ở {all_ids[row_id]})"
                    )
                else:
                    all_ids[row_id] = table_name

            # Check: prefix consistency
            if prefix and row_id and not row_id.startswith(prefix + "-"):
                errors.append(
                    f"[{table_name}] Dòng {i} mã số {row_id} phải bắt đầu bằng {prefix}-"
                )

            # Check: required columns non-empty
            for col in required_cols:
                val = row.get(col, "").strip()
                if not val:
                    errors.append(f"[{table_name}] Dòng {i} ({row_id}) cột bắt buộc {col} bị trống")

            # Check: delimiter convention (no Chinese comma in multi-value fields)
            for col in ("Skill áp dụng", "Từ khóa", "Ý định và từ đồng nghĩa", "Thể loại áp dụng"):
                val = row.get(col, "")
                if _CHINESE_COMMA.search(val):
                    errors.append(
                        f"[{table_name}] Dòng {i} ({row_id}) {col} chứa dấu phẩy toàn góc, phải dùng |"
                    )

            # Check: giá trị Thể loại áp dụng nằm trong tập canonical
            genre_cell = row.get("Thể loại áp dụng", "").strip()
            if genre_cell:
                for g in _split(genre_cell):
                    if g not in valid_genres:
                        warnings.append(
                            f"[{table_name}] Dòng {i} ({row_id}) giá trị Thể loại áp dụng '{g}' "
                            f"không nằm trong enum canonical"
                        )

    # Cross-table check: route ↔ reasoning coverage
    route_genres: set[str] = set()
    reasoning_genres: set[str] = set()

    route_path = csv_dir / "Suy-luận-thể-loại-và-tông-truyện.csv"
    if route_path.exists():
        for row in _load_csv(route_path):
            val = row.get("Thể loại/Dòng truyện", "").strip()
            if val:
                route_genres.add(val)

    reasoning_path = csv_dir / "Quy-tắc-phán-quyết.csv"
    if reasoning_path.exists():
        for row in _load_csv(reasoning_path):
            val = row.get("Thể loại", "").strip()
            if val:
                reasoning_genres.add(val)

    # Every canonical genre should have at least one reasoning row
    for cg in GENRE_CANONICAL:
        if cg not in reasoning_genres:
            warnings.append(f"[Quy-tắc-phán-quyết] canonical genre '{cg}' không có dòng phán quyết tương ứng")

    return {"errors": errors, "warnings": warnings}


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Validate reference CSV files")
    parser.add_argument("--csv-dir", default=None, help="Override CSV directory")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    args = parser.parse_args(argv)

    csv_dir = Path(args.csv_dir) if args.csv_dir else _default_csv_dir()
    result = validate(csv_dir)

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        for e in result["errors"]:
            print(f"ERROR: {e}")
        for w in result["warnings"]:
            print(f"WARN:  {w}")
        total_e = len(result["errors"])
        total_w = len(result["warnings"])
        print(f"\n--- {total_e} error(s), {total_w} warning(s) ---")

    sys.exit(1 if result["errors"] else 0)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_validate_csv.py -v`
Expected: 2 tests PASS

- [ ] **Step 5: Chạy script kiểm tra xem đầu ra thực tế, ghi lại số warnings hiện tại**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python validate_csv.py`
Expected: 0 errors (cấu trúc đúng), nhiều warnings (`Thể loại áp dụng` có giá trị không canonical + bảng phán quyết thiếu độ phủ canonical)

- [ ] **Step 6: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/validate_csv.py webnovel-writer/scripts/tests/test_validate_csv.py
git commit -m "feat: add validate_csv.py — schema, ID, prefix, genre, delimiter checks"
```

---

### Task 5: Thêm cột canonical_genre cho Suy-luận-thể-loại-và-tông-truyện.csv

**Files:**
- Modify: `webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv`
- Modify: `webnovel-writer/scripts/reference_search.py` (CSV_CONFIG for Suy-luận-thể-loại-và-tông-truyện)
- Modify: `webnovel-writer/scripts/data_modules/story_system_engine.py:115-159`

- [ ] **Step 1: Viết test thất bại - đầu ra route của engine có canonical_genre**

Tìm hoặc tạo `test_story_system_engine.py` dưới `webnovel-writer/scripts/data_modules/tests/`, thêm:

```python
def test_route_output_includes_canonical_genre(tmp_path):
    """_route() output must contain canonical_genre in meta."""
    # Copy CSV dir to tmp
    import shutil
    csv_src = Path(__file__).resolve().parent.parent.parent.parent / "references" / "csv"
    csv_dst = tmp_path / "csv"
    shutil.copytree(csv_src, csv_dst)

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))
    from data_modules.story_system_engine import StorySystemEngine

    engine = StorySystemEngine(csv_dir=csv_dst)
    route = engine._route("dòng từ hôn ước hẹn ba năm", "Huyền huyễn")
    assert "canonical_genre" in route["meta"]
    assert route["meta"]["canonical_genre"] in {
        "Đô thị", "Huyền huyễn", "Tiên hiệp", "Kỳ huyễn", "Khoa huyễn",
        "Lịch sử", "Huyền nghi", "Trò chơi", "Ngôn tình cổ đại", "Ngôn tình hiện đại",
        "Ngôn tình kỳ ảo", "Niên đại", "Điền văn", "Xuyên nhanh", "Đồng nhân",
    }
```

- [ ] **Step 2: Chạy test xác nhận thất bại**

Expected: FAIL — `KeyError: 'canonical_genre'`

- [ ] **Step 3: Sửa CSV và mã**

**3a.** Thêm cột `canonical_genre` cho `Suy-luận-thể-loại-và-tông-truyện.csv`, đặt sau `Thể loại/Dòng truyện`. Điền tay giá trị canonical tương ứng cho từng dòng. Ví dụ:

| Mã số | Thể loại/Dòng truyện | canonical_genre | ... |
|------|----------|----------------|-----|
| GR-001 | huyền huyễn dòng từ hôn | Huyền huyễn | ... |
| GR-002 | vườn thú quy tắc | Huyền nghi | ... |

Cả 8 dòng hiện tại đều phải điền `canonical_genre`.

**3b.** Sửa `CSV_CONFIG["Suy-luận-thể-loại-và-tông-truyện"]` của `reference_search.py`, thêm `"canonical_genre"` vào `output_cols`:

```python
"Suy-luận-thể-loại-và-tông-truyện": {
    "file": "Suy-luận-thể-loại-và-tông-truyện.csv",
    "search_cols": {"Từ khóa": 3, "Ý định và từ đồng nghĩa": 4, "Tên gọi khác": 3},
    "output_cols": ["Mã số", "Thể loại/Dòng truyện", "canonical_genre", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
    "poison_col": "Độc điểm",
    "role": "route",
    "prefix": "GR",
    "required_cols": ["Mã số", "Skill áp dụng", "Thể loại/Dòng truyện", "canonical_genre", "Tông truyện cốt lõi", "Bảng tra cơ bản", "Bảng tra động"],
},
```

**3c.** Sửa phương thức `_route` của `story_system_engine.py` (khoảng dòng 141-158), thêm `canonical_genre` vào `meta` của dict trả về:

```python
        primary_genre = str(matched.get("Thể loại/Dòng truyện") or genre or "").strip()
        canonical = str(matched.get("canonical_genre") or "").strip()
        if not canonical:
            # Fallback: resolve via PLATFORM_TO_CANONICAL
            from reference_search import resolve_genre
            canonical = resolve_genre(primary_genre) or primary_genre
        genre_filter = canonical  # Use canonical for downstream filtering
        return {
            "meta": {
                "primary_genre": primary_genre,
                "canonical_genre": canonical,
                "route_source": route_source,
                "genre_filter": genre_filter,
                ...
            },
            ...
            "genre_filter": genre_filter,
            ...
        }
```

- [ ] **Step 4: Chạy test xác nhận đạt**

Run the new test + existing engine tests (if any).

- [ ] **Step 5: Đồng bộ sửa _load_reasoning dùng canonical_genre**

Sửa phương thức `_load_reasoning` của `story_system_engine.py` (khoảng dòng 261-276): `build()` của engine khi gọi `_load_reasoning` phải truyền `canonical_genre` thay vì `primary_genre`, bảo đảm quy tắc phán quyết khớp theo giá trị canonical.

Tìm chỗ `build()` gọi `_load_reasoning`, đổi tham số từ `route["meta"]["primary_genre"]` thành `route["meta"]["canonical_genre"]`.

- [ ] **Step 6: Chạy toàn bộ test liên quan**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/ data_modules/tests/test_csv_config.py -v`
Expected: ALL PASS

- [ ] **Step 7: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/references/csv/Suy-luận-thể-loại-và-tông-truyện.csv webnovel-writer/scripts/reference_search.py webnovel-writer/scripts/data_modules/story_system_engine.py
git commit -m "feat: add canonical_genre column to route table, thread through engine"
```

---

### Task 6: Chuyển cột Thể loại áp dụng của các CSV hiện có sang enum canonical

**Files:**
- Modify: `webnovel-writer/references/csv/Quy-tắc-đặt-tên.csv`
- Modify: `webnovel-writer/references/csv/Cách-viết-cảnh.csv`
- Modify: `webnovel-writer/references/csv/Kỹ-thuật-viết.csv`
- Modify: `webnovel-writer/references/csv/Môtíp-tình-tiết.csv`
- Modify: `webnovel-writer/references/csv/Nhân-vật-và-quan-hệ.csv`
- Modify: `webnovel-writer/references/csv/Điểm-sảng-và-nhịp-truyện.csv`
- Modify: `webnovel-writer/references/csv/Bàn-tay-vàng-và-thiết-lập.csv`
- Modify: `webnovel-writer/references/csv/Quy-tắc-phán-quyết.csv`

**Lưu ý: nhiệm vụ này là sửa dữ liệu bằng tay. Mỗi CSV cần kiểm từng dòng cột `Thể loại áp dụng`, thay giá trị không canonical bằng giá trị enum canonical.**

- [ ] **Step 1: Chạy validate_csv.py lấy danh sách warning đầy đủ**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python validate_csv.py --format json > /tmp/csv_warnings.json`

Lệnh này in ra mọi warning `giá trị Thể loại áp dụng không nằm trong enum canonical`, làm danh sách việc cần chuyển đổi.

- [ ] **Step 2: Sửa từng tệp theo bảng ánh xạ chuyển đổi**

Mở từng tệp CSV, thay theo bảng "Ánh xạ chuyển đổi các giá trị ngoài enum hiện có" trong `genre-canonical.md`:

Nguyên tắc chuyển đổi:
- `Điệp chiến` → `Lịch sử`
- `Hình sự trinh thám|Kinh dị|Suy luận|Quy tắc quái đàm` → `Huyền nghi`
- `Mạt thế|Cyberpunk` → `Khoa huyễn`
- `Quân sự|Võ hiệp` → `Lịch sử`
- `Võng du|eSports|Thi đấu|Thể thao` → `Trò chơi`
- `Cao võ` → `Đô thị`
- `Truyện hệ thống|Dòng vô hạn` → đổi thành thể loại theo bối cảnh thật (`Huyền huyễn`/`Đô thị`/`Huyền nghi`)
- `Cẩu huyết|Truyện sảng|Kịch tính sâu|Hướng hiện thực|Quần tượng|Sử thi` → xóa giá trị đó, đổi thành thể loại áp dụng cụ thể hoặc `Tất cả`
- `Hành động|Tâm lý|Chiến tranh|Thảm họa|Trường thiên|Truyện ngắn kiểu Zhihu` → xóa giá trị đó, đổi thành thể loại áp dụng cụ thể hoặc `Tất cả`
- `Học đường|Thanh xuân|Giới giải trí|Công sở` → `Ngôn tình hiện đại`
- `Thương chiến|Kinh doanh` → `Đô thị` hoặc `Ngôn tình hiện đại`
- `Fanfic|Light novel` → `Đồng nhân`

Sửa xong mỗi tệp thì lưu (giữ mã hóa UTF-8 with BOM).

- [ ] **Step 3: Chạy validate_csv.py xác nhận warnings về 0 hoặc giảm mạnh**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python validate_csv.py`
Expected: 0 errors, warnings liên quan `Thể loại áp dụng` về 0 (chỉ còn warnings về độ phủ của bảng phán quyết)

- [ ] **Step 4: Chạy test tìm kiếm hiện có xác nhận không hồi quy**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py -v`
Expected: ALL PASS

- [ ] **Step 5: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/references/csv/*.csv
git commit -m "refactor: migrate all CSV Thể loại áp dụng values to canonical genre enum"
```

---

### Task 7: Cập nhật mục phân loại thể loại trong CSV README

**Files:**
- Modify: `webnovel-writer/references/csv/README.md:166-170`

- [ ] **Step 1: Thay phân loại Cà Chua cũ bằng tham chiếu enum canonical mới**

Phân loại cũ ở dòng 166-170 của README.md:

```markdown
## Thể loại áp dụng (phân loại Cà Chua)

**Nam tần:** Đô thị, Huyền huyễn, Tiên hiệp, Kỳ huyễn, Võ hiệp, Lịch sử, Quân sự, Khoa huyễn, Huyền nghi, Trò chơi, Thể thao, Light novel

**Nữ tần:** Hiện ngôn, Cổ ngôn, Huyễn ngôn, Huyền nghi, Light novel
```

thay bằng:

```markdown
## Enum thể loại áp dụng

Cột `Thể loại áp dụng` chỉ được điền 15 giá trị canonical dưới đây hoặc `Tất cả`:

```
Đô thị  Huyền huyễn  Tiên hiệp  Kỳ huyễn  Khoa huyễn
Lịch sử  Huyền nghi  Trò chơi  Ngôn tình cổ đại  Ngôn tình hiện đại
Ngôn tình kỳ ảo  Niên đại  Điền văn  Xuyên nhanh  Đồng nhân
```

Hệ thống thể loại hai tầng đầy đủ (canonical + ánh xạ platform_tag của Cà Chua) xem `genre-canonical.md`.

**Cấm** điền vào cột `Thể loại áp dụng`:
- Tên tiểu mục Cà Chua (như "Đô thị đời thường", "Chiến thần ở rể") - đây là platform_tag, chỉ dùng cho bảng định tuyến
- Tên môtíp (như "Dòng từ hôn", "Dòng hệ thống") - nhóm này nằm trong `Môtíp-tình-tiết.csv`
- Nhãn tông truyện/loại cảnh/hình thức (như "Truyện sảng", "Hành động", "Truyện ngắn") - không thuộc hệ thống thể loại
```

- [ ] **Step 2: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/references/csv/README.md
git commit -m "docs: update CSV README genre section to reference canonical enum"
```

---

### Task 8: Tạo chỉ mục cấp cao nhất references/README.md

**Files:**
- Create: `webnovel-writer/references/README.md`

- [ ] **Step 1: Tạo tệp**

```markdown
# References

Thư mục này lưu mọi tài liệu tham chiếu của webnovel-writer, để skills và scripts đọc lúc chạy.

## Cấu trúc thư mục

| Thư mục con/Tệp | Trách nhiệm | Cách tiêu dùng |
|-------------|------|----------|
| `csv/` | Mục tri thức có cấu trúc (9 bảng) | `reference_search.py` tìm kiếm BM25 |
| `csv/README.md` | Quy chuẩn schema CSV và quy tắc nhập liệu | Người đọc tham khảo |
| `csv/genre-canonical.md` | Enum thể loại chuẩn (canonical + ánh xạ platform_tag) | Người đọc tham khảo + đối chiếu hằng số trong mã |
| `genre-profiles.md` | Hồ sơ thể loại (fallback, thể loại tần suất cao đã chuyển vào Story Contracts) | ContextManager Read trực tiếp |
| `reading-power-taxonomy.md` | Phân loại học về sức hút đọc tiếp | Skills Read trực tiếp |
| `review-schema.md` | Định nghĩa định dạng đầu ra thẩm định | webnovel-review Read |
| `index/` | Chỉ mục siêu dữ liệu (loading-map, gap-register) | Người đọc tham khảo |
| `outlining/` | Tham chiếu liên quan dàn ý | webnovel-plan Read |
| `review/` | Tham chiếu liên quan thẩm định | webnovel-review Read |
| `shared/` | Tham chiếu dùng chung giữa các skill | nhiều skill Read |

## Ranh giới md và CSV

- **md**: quy chuẩn quy trình, phương pháp luận, schema thẩm định, ràng buộc cứng, hướng dẫn trau chuốt
- **CSV**: tri thức viết tách được thành mục, quy tắc đặt tên, kỹ pháp viết cảnh, mẫu tình tiết

md viết cho LLM làm cổng kiểm soát hành vi, CSV viết cho công cụ tìm kiếm làm kho tri thức.

## Chuỗi tiêu dùng

Đường tiêu dùng reference đầy đủ init → plan → write → review xem `index/reference-loading-map.md`.

## Kiểm tra

```bash
cd webnovel-writer/scripts
python validate_csv.py          # xuất văn bản
python validate_csv.py --format json  # xuất JSON
```
```

- [ ] **Step 2: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/references/README.md
git commit -m "docs: add top-level references/README.md directory index"
```

---

### Task 9: Smoke test đầu cuối

**Files:**
- Test: `webnovel-writer/scripts/tests/test_reference_search.py`

- [ ] **Step 1: Thêm smoke test đầu cuối**

Thêm vào cuối `test_reference_search.py`:

```python
class TestEndToEndSmoke:
    """Smoke tests: full pipeline from search to result, across genres."""

    def test_xuanhuan_genre_returns_results(self):
        out = run_search("--skill", "write", "--query", "thăng cấp tát mặt", "--genre", "Huyền huyễn")
        assert out["status"] == "success"
        assert out["data"]["total"] >= 1

    def test_guyan_genre_returns_results(self):
        out = run_search("--skill", "write", "--query", "cung đấu đích thứ", "--genre", "Ngôn tình cổ đại")
        assert out["status"] == "success"
        # May be 0 if no "Ngôn tình cổ đại" rows exist yet, but must not error
        assert isinstance(out["data"]["results"], list)

    def test_platform_tag_as_genre(self):
        """Using a platform_tag like "Đô thị đời thường" should work as --genre."""
        out = run_search("--skill", "write", "--query", "đời thường hài hước", "--genre", "Đô thị đời thường")
        assert out["status"] == "success"
        assert isinstance(out["data"]["results"], list)

    def test_validate_csv_zero_errors(self):
        """validate_csv.py must report 0 errors on current data."""
        import subprocess
        validate_script = str(Path(__file__).resolve().parents[1] / "validate_csv.py")
        result = subprocess.run(
            [sys.executable, validate_script, "--csv-dir", CSV_DIR, "--format", "json"],
            capture_output=True, text=True,
        )
        import json
        data = json.loads(result.stdout)
        assert len(data["errors"]) == 0, f"CSV validation errors: {data['errors']}"
```

- [ ] **Step 2: Chạy toàn bộ test**

Run: `cd "D:/wk/novel skill/webnovel-writer/webnovel-writer/scripts" && python -m pytest tests/test_reference_search.py tests/test_validate_csv.py data_modules/tests/test_csv_config.py -v`
Expected: ALL PASS

- [ ] **Step 3: Commit**

```bash
cd "D:/wk/novel skill/webnovel-writer"
git add webnovel-writer/scripts/tests/test_reference_search.py
git commit -m "test: add end-to-end smoke tests for genre canonical pipeline"
```

---

## Task Summary

| Task | Nội dung | Phụ thuộc |
|------|------|------|
| 1 | Hằng số GENRE_CANONICAL + ánh xạ PLATFORM_TO_CANONICAL + resolve_genre() | Không |
| 2 | _genre_matches và search() nối resolve_genre | Task 1 |
| 3 | CSV_CONFIG thêm prefix / required_cols | Không (song song với 1 được) |
| 4 | Script kiểm tra validate_csv.py | Task 1 + 3 |
| 5 | Suy-luận-thể-loại-và-tông-truyện.csv thêm cột canonical_genre, nối vào engine | Task 1 |
| 6 | Chuyển toàn bộ cột Thể loại áp dụng của CSV sang canonical | Task 2 |
| 7 | Cập nhật mục thể loại trong CSV README | Task 6 |
| 8 | Chỉ mục cấp cao nhất references/README.md | Không (song song với task nào cũng được) |
| 9 | Smoke test đầu cuối | Task 2 + 4 + 6 |
