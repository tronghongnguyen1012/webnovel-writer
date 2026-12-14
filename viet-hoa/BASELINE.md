# Báo cáo Kiểm thử Nền (Baseline) — Trước khi Việt hóa

- **Nhánh Git**: `viet-hoa` (tách từ `master` tại commit `04e485d`)
- **Remote**: `origin` → `https://github.com/tronghongnguyen1012/webnovel-writer.git`
- **Thư mục chạy kiểm tra**: `C:\Users\Administrator\.gemini\antigravity\scratch\webnovel-writer`
- **Ghi chú chỉnh sửa mã nguồn/test gốc**: Không sửa bất kỳ tệp mã nguồn hay tệp kiểm thử nào trong repo.

## 1. Môi trường & Dependencies

- **Hệ điều hành**: Windows (`win32`)
- **Python**: `Python 3.14.0` (chạy qua `py -X utf8`, không dùng `python` trần)
- **pytest**: `pytest 8.4.2` (cùng `pytest-cov 7.1.0`, `pytest-asyncio 1.4.0`, `pytest-timeout 2.4.0`, `coverage 7.15.2`)
- **Kiểm tra cấu hình**:
  - `requirements.txt`: gộp `-r webnovel-writer/scripts/requirements.txt` và `-r webnovel-writer/dashboard/requirements.txt`.
  - `webnovel-writer/scripts/requirements.txt`: `aiohttp>=3.8.0`, `filelock>=3.0.0`, `pydantic>=2.0.0`, `pytest>=7.0.0`, `pytest-cov>=4.1.0`, `pytest-asyncio>=0.23.0`, `pytest-timeout>=2.3.0` (đã có sẵn).
  - `webnovel-writer/dashboard/requirements.txt`: `fastapi>=0.115.0`, `httpx>=0.27.0`, `uvicorn[standard]>=0.32.0`, `watchdog>=5.0.0` (ban đầu chưa cài trên máy).
  - `pytest.ini`:
    - `testpaths = webnovel-writer/scripts/data_modules/tests webnovel-writer/scripts/tests`
    - `pythonpath = webnovel-writer/scripts`
    - `asyncio_mode = auto`
    - `addopts = -p no:debugging -p pytest_cov -q --cov --cov-report=term-missing --cov-fail-under=90 -p no:cacheprovider`
  - `.coveragerc`: đo coverage trên `source = webnovel-writer/scripts/data_modules`, loại trừ `*/tests/*`.
  - `sitecustomize.py`: tự bật `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` khi chạy pytest để tránh lỗi autoload plugin toàn cục trên Windows.
- **Lệnh cài gói bổ sung đã chạy**:
  ```powershell
  py -X utf8 -m pip install -r requirements.txt
  ```
  Đã cài mới: `fastapi-0.168.0`, `httpx-0.29.0`, `uvicorn-0.56.0`, `watchdog-7.1.1` cùng các gói phụ thuộc (`starlette-1.10.0`, `httpcore-1.0.9`, `anyio-4.16.0`, `h11-0.16.0`, `httptools-0.9.0`, `pyyaml-6.0.4`, `watchfiles-1.3.0`, `websockets-17.4`, `annotated_doc-0.0.7`, `opentelemetry_api-1.46.1`) và nâng cấp `typing_extensions` từ `4.15.0` lên `4.16.0`.

## 2. Kết quả `py -X utf8 -m pytest`

- **Lệnh đã chạy**:
  ```powershell
  py -X utf8 -m pytest
  ```
- **Mã thoát (Exit code)**: `1`
- **Thời gian chạy**: `35.79s`
- **Tổng hợp số lượng test case**:
  - **Passed**: `799`
  - **Failed**: `0`
  - **Skipped**: `0`
  - **Xfailed**: `0`
  - **Errors**: `0`
  - **Warnings**: `8` (1 `StarletteDeprecationWarning` từ `fastapi/testclient.py:1` về `httpx`, và 7 `ResourceWarning: unclosed database` cho `sqlite3.Connection` trong `test_dashboard_app.py`, `test_data_modules.py`, `test_projections_cli.py`, `test_webnovel_unified_cli.py`)
- **Độ phủ (Coverage)**:
  - **Tổng câu lệnh (`Stmts`)**: `10942`
  - **Chưa phủ (`Miss`)**: `1239`
  - **% Coverage tổng**: **`88.68%`** (hiển thị làm tròn ở cột `TOTAL` là `89%`)
  - **Ngưỡng yêu cầu (`--cov-fail-under`)**: `90%`

### Chi tiết các lỗi / fail sẵn có ở baseline

- **Không có test case nào fail hoặc error**: toàn bộ `799/799` test case đều `passed`.
- **Lỗi cổng coverage (Exit code 1)**:
  - Thông báo gốc:
    - `ERROR: Coverage failure: total of 89 is less than fail-under=90`
    - `FAIL Required test coverage of 90% not reached. Total coverage: 88.68%`
  - Nguyên nhân nền sẵn có của repo: độ phủ thực tế trên `webnovel-writer/scripts/data_modules` đạt `88.68%`, thấp hơn ngưỡng cứng `--cov-fail-under=90` trong `pytest.ini`. Một số mô-đun có độ phủ thấp góp phần kéo tổng xuống dưới 90%:
    - `projections.py` (`57%`, miss 33/77)
    - `project_status.py` (`63%`, miss 26/70)
    - `write_gates/__init__.py` (`64%`, miss 14/39)
    - `run_logger.py` (`67%`, miss 20/61)
    - `doctor.py` (`69%`, miss 65/207)
    - `run_ledger.py` (`70%`, miss 71/234)
    - `write_gates/postcommit.py` (`79%`, miss 12/58)
    - `state_validator.py` (`80%`, miss 37/185)
    - `story_runtime_health.py` (`80%`, miss 10/51)
    - `user_report.py` (`80%`, miss 74/378)
    - `memory_contract_adapter.py` (`82%`, miss 49/266)
    - `context_manager.py` (`83%`, miss 72/432)
    - `rag_adapter.py` (`86%`, miss 109/758)

## 3. Kết quả hai Validator baseline

### 3.1 `validate_csv.py`

- **Lệnh đã chạy**:
  ```powershell
  py -X utf8 webnovel-writer/scripts/validate_csv.py
  ```
  (và kiểm tra thêm với `--format json`)
- **Mã thoát**: `0`
- **Kết quả**: `0 error(s), 0 warning(s)` (`{"errors": [], "warnings": []}`)

### 3.2 `validate_plugin_package.py`

- **Lệnh đã chạy**:
  ```powershell
  py -X utf8 webnovel-writer/scripts/validate_plugin_package.py
  ```
  (và kiểm tra thêm với `--format json`)
- **Mã thoát**: `0`
- **Kết quả**: `OK plugin package` — `errors: 0`, `warnings: 0`, `"ok": true`
