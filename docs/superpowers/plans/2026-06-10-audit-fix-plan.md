# Kế hoạch sửa lỗi sau rà soát toàn dự án 2026-06-10

> **Trạng thái (chốt cắt 2026-06-11):** kế hoạch này được cắt và chốt theo việc hội tụ kiểu bóp nghẹt dần của v7 (`docs/architecture/story-repo-spec-2026-06-10.md`).
> - **Đã xong và giữ lại**: toàn bộ Phase 0 (Task 1-6, an toàn dữ liệu chính văn) + Task 7 — đây là nền cho dữ liệu người dùng v6 và phần đọc của bộ chuyển đổi v7.
> - **Hủy bỏ**: Task 8-24 (chuỗi dữ liệu Phase 1), Task 26-27, Task 29-34 — các module đích (projection SQLite, event log, prompt v6, dashboard, mã khuôn CLI) bị xóa trọn trong v7, không sửa sang nữa.
> - **Ngoại lệ giữ làm ứng viên độc lập**: Task 25 (embedding mặc định gửi ra ngoài, vấn đề riêng tư, nếu nhánh v6 còn ra bản bảo trì thì bắt buộc sửa), Task 28 (gia cố CI, ở tầng repo, v7 dùng tiếp, làm riêng lúc nào cũng được).
> - Nhánh `fix/audit-2026-06-10` chốt với Phase 0 + Task 7 rồi hợp vào master, là đợt bảo trì an toàn dữ liệu cuối cùng của v6.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** sửa toàn bộ vấn đề mức cao/trung phát hiện trong đợt rà soát sâu 2026-06-10: đường gây mất dữ liệu, chuỗi dữ liệu không nhất quán, quy trình skill bế tắc, giá trị mặc định gửi dữ liệu ra ngoài và lách bộ canh.

**Architecture:** chia bốn giai đoạn theo mức gây hại (P0 an toàn dữ liệu → P1 chuỗi dữ liệu và quy trình → P2 an ninh, riêng tư → P3 chất lượng, vệ sinh). Mỗi giai đoạn giao độc lập được, xanh hết rồi mới sang giai đoạn sau. Nhịp sửa là "viết test dò để tái hiện vấn đề → sửa → kiểm chứng"; các khẳng định cấp câu chữ đã lỗi thời thì viết lại thẳng theo nguyên tắc "test là đầu dò, không phải ràng buộc".

**Tech Stack:** Python 3.10+ / pytest (trên Windows đặt `PYTHONUTF8=1`) / SQLite / FastAPI.

**Nguồn báo cáo rà soát:** kế hoạch này ứng với kết luận rà soát sáu chiều trong phiên 2026-06-10 (chuỗi dữ liệu, prompt, chất lượng mã, dashboard+hooks, an toàn dữ liệu+CI, vệ sinh repo+module còn sót).

**Chạy test:** `python -m pytest` (pytest.ini ở thư mục gốc đã cấu hình testpaths và cov-fail-under=90).

---

## Phase 0 — P0 An toàn dữ liệu (chính văn là dữ liệu không tái tạo được)

### Task 1: backup_manager sao lưu lỗi thì không được báo thành công

**Files:**
- Modify: `webnovel-writer/scripts/backup_manager.py:150-166, 228-254`
- Test: `webnovel-writer/scripts/tests/test_backup_manager.py`

- [x] **Step 1: viết test thất bại**: trong git repo tạm cố ý không cấu hình `user.name/user.email` (`git config --local --unset` hoặc `-c user.useConfigOnly=true`), gọi `backup()`, khẳng định trả về thất bại và đầu ra có "sao lưu thất bại", không tạo tag `ch{N}`.
- [x] **Step 2: chạy để xác nhận hiện trạng là thành công giả** (hiện sẽ in ✅ và gắn tag vào HEAD cũ).
- [x] **Step 3: sửa `_run_git_command`**: nhánh `check=False` đổi thành trả về `(result.returncode == 0, stdout, stderr)`; bên gọi phán đoán theo mã thoát thật. "nothing to commit" đổi thành phán đoán từ văn bản stdout/stderr (`if not success and "nothing to commit"` ở `:233` hiện nay là mã chết luôn sai, xóa đi viết lại luôn):

```python
def _run_git_command(self, args, check=True):
    result = subprocess.run(
        ["git", *args], cwd=self.project_root,
        capture_output=True, text=True, encoding="utf-8",
    )
    ok = result.returncode == 0
    if check and not ok:
        raise BackupError(f"git {' '.join(args)} thất bại: {result.stderr.strip()}")
    return ok, result.stdout, result.stderr
```

- [x] **Step 4: `backup()` dừng khi commit lỗi**: không gắn tag, trả về khác 0, đầu ra có hướng dẫn sửa (nhắc chạy `git config user.name/user.email`); "nothing to commit" coi là thành công nhưng nhắc "chương này không có thay đổi".
- [x] **Step 5: chạy toàn bộ test backup đạt rồi commit** `fix: backup reports real git failures and aborts tagging`.

### Task 2: rollback đổi thành khôi phục kiểu tiến tới, bỏ detached HEAD và master viết cứng

**Files:**
- Modify: `webnovel-writer/scripts/backup_manager.py:294-307`
- Test: `webnovel-writer/scripts/tests/test_backup_manager.py`

- [x] **Step 1: viết test**: dựng repo tạm (nhánh mặc định đặt tên `main`), gắn hai tag ch, quay lui về ch1 rồi khẳng định: (a) vẫn ở nhánh gốc (`git symbolic-ref HEAD` thành công và là main); (b) nội dung vùng làm việc bằng ch1; (c) `git log` có thêm một commit "rollback" (không mất lịch sử).
- [x] **Step 2: hiện thực quay lui kiểu tiến tới**:

```python
def rollback(self, chapter: int) -> bool:
    tag = f"ch{chapter}"
    ok, _, _ = self._run_git_command(["rev-parse", "--verify", tag], check=False)
    if not ok:
        print(f"❌ Điểm sao lưu {tag} không tồn tại"); return False
    ok, _, err = self._run_git_command(["checkout", tag, "--", "."], check=False)
    if not ok:
        print(f"❌ Quay lui thất bại: {err}"); return False
    self._run_git_command(["add", "-A"], check=False)
    ok, _, err = self._run_git_command(
        ["commit", "-m", f"rollback: khôi phục về điểm sao lưu {tag}"], check=False)
    # Vùng làm việc giống tag thì commit báo nothing to commit, coi là thành công
    return True
```

- [x] **Step 3: xóa mọi `checkout master` viết cứng**; chỗ nào cần tên nhánh thì dò bằng `git symbolic-ref --short HEAD`.
- [x] **Step 4: test đạt rồi commit** `fix: rollback is forward-only, never detaches HEAD`.

### Task 3: khi không có Git, sao lưu hạ cấp phải phủ chính văn, hoặc nói rõ là không có

**Files:**
- Modify: `webnovel-writer/scripts/backup_manager.py:175-195`
- Test: `webnovel-writer/scripts/tests/test_backup_manager.py`

- [x] **Step 1: viết test**: giả lập git không dùng được (monkeypatch `_git_available` thành False), dự án có `Chính-văn/Chương-0001-x.md`, gọi `backup()` rồi khẳng định thư mục sao lưu có bản sao của tệp chính văn đó.
- [x] **Step 2: hiện thực**: đường hạ cấp đưa toàn bộ `Chính-văn/`, `Dàn-ý/`, `Thiết-lập/`, `.webnovel/state.json` vào `.webnovel/backups/snapshot_ch{N}_{ts}/` bằng `shutil.copytree/copy2`; đầu ra liệt kê rõ đã sao lưu gì. Giữ theo số lượng và dọn cuốn chiếu (nhiều nhất 10 snapshot).
- [x] **Step 3: commit** `fix: degraded backup covers manuscript files`.

### Task 4: chạy lại init không được âm thầm ghi đè state.json bị hỏng

**Files:**
- Modify: `webnovel-writer/scripts/init_project.py:294-300,366`
- Test: `webnovel-writer/scripts/data_modules/tests/test_init_project_pruning.py`

- [x] **Step 1: viết test**: đặt một state.json có JSON sai trong dự án, chạy lại init, khẳng định (a) sinh bản sao `state.corrupt_*.json` có nội dung bằng văn bản hỏng ban đầu; (b) đầu ra có cảnh báo.
- [x] **Step 2: hiện thực**: khi bắt `json.JSONDecodeError` thì `shutil.copy2(state_path, state_path.with_name(f"state.corrupt_{ts}.json"))` trước rồi mới dựng lại, in "⚠️ state.json gốc đã hỏng, đã lưu thành ... để cứu bằng tay".
- [x] **Step 3: commit** `fix: preserve corrupt state.json before rebuilding`.

### Task 5: script chuyển đổi có lỗi thì không rút gọn, ghi lại phải nguyên tử

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/migrate_state_to_sqlite.py:235-258`
- Test: `webnovel-writer/scripts/data_modules/tests/test_migrate_state_to_sqlite.py`

- [x] **Step 1: viết test**: dựng một thực thể sẽ chuyển đổi lỗi (như loại không hợp lệ làm `stats["errors"] += 1`), chạy chuyển đổi, khẳng định trường `entities_v3` trong state.json vẫn còn, mã thoát CLI khác 0.
- [x] **Step 2: hiện thực**: `if stats["errors"]: bỏ qua phần rút gọn ở bước 5, in "Có lỗi khi chuyển đổi, đã giữ trường gốc"`; `open('w')+json.dump` trần ở bước 5 đổi thành `security_utils.atomic_write_json(state_path, state, use_lock=True)`.
- [x] **Step 3: commit** `fix: migration never prunes state on partial failure`.

### Task 6: archive_manager ghi nguyên tử + đảo thứ tự khôi phục

**Files:**
- Modify: `webnovel-writer/scripts/archive_manager.py:125-128, 494-508`
- Test: `webnovel-writer/scripts/data_modules/tests/test_archive_manager.py`

- [x] **Step 1: `save_archive` đổi sang `atomic_write_json`** (bản lưu trữ là bản duy nhất sau khi dữ liệu bị dời khỏi state).
- [x] **Step 2: đảo thứ tự `restore_character`**: khôi phục SQLite trước, xác nhận thành công rồi mới xóa nhân vật đó khỏi JSON lưu trữ; SQLite lỗi thì giữ nguyên bản lưu trữ và trả về lỗi. Viết test: monkeypatch để khôi phục SQLite ném ngoại lệ, khẳng định tệp lưu trữ không bị sửa.
- [x] **Step 3: commit** `fix: archive writes atomic, restore is delete-last`.

---

## Phase 1 — P1 Nhất quán chuỗi dữ liệu và bế tắc quy trình

### Task 7: đồng bộ SQLite lỗi thì phải nhìn thấy được

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py:393-416, 450-451, 606-609`
- Test: `webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py`

- [x] Khi `_sync_to_sqlite` lỗi: giá trị trả về của `save_state` mang `sqlite_sync_ok=False`; CLI `process-chapter` dựa vào đó `emit_error` (mã thoát khác 0), thông báo lỗi nhắc chạy `webnovel.py projections retry --chapter N` để bù. Test: monkeypatch `_sync_pending_patches_to_sqlite` ném ngoại lệ, khẳng định CLI thoát khác 0 và JSON ở stdout có hướng dẫn bù.
- [x] commit `fix: surface sqlite sync failures in process-chapter`.

### Task 8: get_state_changes / get_relationships đi qua đường lùi SQLite

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py:972-977, 1005-1013`
- Test: `webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py`

- [ ] Theo mô thức SQLite-first của `get_entity`: tra `self._sql_state_manager.get_entity_state_changes / get_recent_relationships` trước, không có kết quả mới lùi về bộ nhớ. Test: dùng một instance StateManager mới (giả lập xuyên tiến trình) đọc state_changes đã lưu trước đó, khẳng định không rỗng.
- [ ] Đồng thời đổi `record_state_change` (:953-966) thành chỉ vào `_pending_state_changes`, xóa việc thêm vào `self._state["state_changes"]`.
- [ ] commit `fix: state change reads hit sqlite, not stale memory`.

### Task 9: bản gương sự kiện xóa trước chèn sau theo chương

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/event_log_store.py:109-146`
- Test: `webnovel-writer/scripts/data_modules/tests/test_event_log_store.py`

- [ ] Test: cùng một chương ghi events A trước, rồi ghi đè toàn bộ bằng events B (event_id khác), khẳng định bảng `story_events` chỉ còn B. Hiện thực: `_write_sqlite_mirror` trong cùng một giao dịch `DELETE FROM story_events WHERE chapter = ?` rồi mới INSERT (tệp JSON là nguồn dữ kiện của chương đó).
- [ ] commit `fix: event mirror mirrors, not accumulates`.

### Task 10: projection writer dùng lại máy trạng thái đơn điệu chapter_status

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_projection_writer.py:59-65, 95`
- Test: `webnovel-writer/scripts/data_modules/tests/test_projection_writers.py`

- [ ] Rút logic so rank của `StateManager.set_chapter_status` thành hàm cấp module `should_transition(old, new) -> bool` (cùng tệp hoặc schemas.py), hai nơi dùng chung. Test: chiếu commit accepted trước rồi phát lại commit rejected trong lịch sử, khẳng định trạng thái vẫn là `chapter_committed`.
- [ ] commit `fix: projection respects chapter status monotonicity`.

### Task 11: total_words thống nhất theo cách tính lại của projection

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py:280-285`
- Test: viết lại các khẳng định cũ liên quan tới cách tính cộng dồn của `update_progress` (nguyên tắc đầu dò)

- [ ] `update_progress` không cộng dồn `total_words` nữa, chỉ cập nhật `current_chapter/last_updated`; số chữ luôn do `StateProjectionWriter` tính lại toàn bộ. grep toàn repo các điểm ghi `total_words`, xác nhận chỉ còn một chỗ ở projection.
- [ ] commit `fix: single source of truth for total_words`.

### Task 12: biệt danh của add_entity gộp vào giao dịch pending

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py:839-854`
- Test: `webnovel-writer/scripts/data_modules/tests/test_state_manager_extra.py`

- [ ] Ghi biệt danh đổi thành thêm vào `_pending_alias_entries`, thống nhất ghi xuống kho trong `_sync_pending_patches_to_sqlite`. Test: sau `add_entity` mà không gọi `save_state`, tra thẳng SQLite, khẳng định biệt danh chưa xuống kho; sau `save_state` khẳng định đã xuống kho.
- [ ] commit `fix: alias writes go through pending patch transaction`.

### Task 13: kết nối SQLite thống nhất WAL + busy_timeout + giao dịch theo lô

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/index_manager.py:626-634`（`_get_conn`）
- Test: chạy hồi quy test hiện có là được

- [ ] Trong `_get_conn` chạy `PRAGMA journal_mode=WAL; PRAGMA busy_timeout=8000`. Trên đường projection gộp "mỗi phương thức một commit" thành một kết nối một giao dịch (`IndexProjectionWriter.apply` giữ một kết nối truyền vào các phương thức ghi).
- [ ] commit `perf: WAL + single transaction per projection`.

### Task 14: projection_log thêm dòng khi giữ khóa + compact

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/projection_log.py:101-119`
- Test: `webnovel-writer/scripts/data_modules/tests/test_projection_log.py`

- [ ] Trước khi thêm thì giữ `FileLock(path + ".lock")`; thêm hàm `compact_projection_log(project_root, keep_per_chapter=3)` và gắn vào lệnh con `webnovel.py projections compact`. Test: ghi 5 run của cùng một chương rồi compact, khẳng định còn 3 dòng và là mới nhất.
- [ ] commit `fix: projection log locked appends + compact command`.

### Task 15: thêm rào chắn cho đường commit legacy

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/memory_contract_adapter.py:71-120, 147-156`
- Test: `webnovel-writer/scripts/data_modules/tests/test_memory_contract_adapter.py`

- [ ] Cửa vào của `_commit_chapter_legacy` kiểm tra: chương đó đã có tệp accepted commit thì từ chối chạy và báo lỗi "chương này đã đi mạch chính Story System, cấm ghi đôi bằng legacy". docstring ghi deprecated.
- [ ] `chapter_commit_service.py:182-188`: việc lưu bền amend proposal dời ra sau khi projection thành công (hoặc khi ghi thì mang `projection_run_id`, đề xuất ứng với run có projection lỗi không vào danh sách pending cho tới khi `projections retry` thành công). Test: khi projection lỗi toàn bộ, khẳng định override_ledger không có đề xuất pending mới.
- [ ] commit `fix: legacy commit path refuses to double-write mainline chapters`.

### Task 16: dọn mã chết nguy hiểm

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/state_manager.py:708-711`

- [ ] Xóa `_save_state` (toàn repo không có bên gọi, lách ngữ nghĩa gộp pending). grep xác nhận không còn tham chiếu rồi commit `chore: remove dangerous dead _save_state`.

### Task 17: gỡ bế tắc blocking của write SKILL

**Files:**
- Modify: `webnovel-writer/skills/webnovel-write/SKILL.md`（L162 Step 3、L245、L327-331）
- Test: `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py` (có khẳng định liên quan thì sửa theo)

- [ ] Step 3 đổi thành: sau khi sửa đúng điểm blocking thì **phải chạy lại review-pipeline để sinh lại review_results.json** (xóa các mục đã sửa), rồi mới vào Step 4; đồng thời bổ sung lối ra "tác giả phân xử giữ bản hiện tại": dẫn `references/review/blocking-override-guidelines.md`, viết rõ sau khi ghi nhận bằng lệnh override ledger thì commit có thể mang `--override-ref` để đi qua. Cả hai đường phải nhất quán với phán định `rejected = bool(review.blocking_count)` ở `chapter_commit_service.py:45` (đường override cần xác nhận service có hỗ trợ, không thì thêm logic miễn trừ override_ref trong service — đọc `chapter_commit_service.py` và `override_ledger_service.py` xác nhận cơ chế hiện có trước rồi mới sửa).
- [ ] commit `fix(skill): unblock the blocking-fix path in write flow`.

### Task 18: sửa các lệnh sai trong prompt

**Files:**
- Modify: `webnovel-writer/skills/webnovel-query/SKILL.md:78`、`webnovel-writer/agents/reviewer.md:30`

- [ ] `memory-contract query-rules --chapter {n}` → `--domain {domain}` (đối chiếu tham số thật ở `memory_cli.py:90`); `index get-state-changes --limit 20` trong reviewer.md bổ sung `--entity "{entity_id}"` bắt buộc. Chạy thật từng lệnh một lần trên máy để xác nhận không báo lỗi argparse.
- [ ] commit `fix(skill): correct CLI invocations in query skill and reviewer agent`.

### Task 19: căn khớp tham số giữa cửa vào thống nhất và chapter_commit

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/webnovel.py:554-559` hoặc `webnovel-writer/scripts/chapter_commit.py:23-26`
- Test: `webnovel-writer/scripts/data_modules/tests/test_webnovel_unified_cli.py`

- [ ] Thống nhất thành required (khuyến nghị, hợp đồng bắt buộc): bốn tham số phía `webnovel.py` thêm `required=True`, thiếu tham số thì lỗi phát sinh ngay ở tầng cửa vào thống nhất, thông báo hướng tới tác giả. Test: gọi thiếu `--review-result`, khẳng định thông báo lỗi có tên tham số và ví dụ.
- [ ] commit `fix: align chapter-commit arg contract between entrypoints`.

### Task 20: sửa đường dẫn chết genre-profiles (hồi sinh chân dung thể loại)

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/config.py` (thêm phân giải `references_dir`), `webnovel-writer/scripts/data_modules/context_manager.py:337-338`, `webnovel-writer/scripts/data_modules/memory_contract_adapter.py:245`
- Test: `webnovel-writer/scripts/data_modules/tests/test_context_manager.py`

- [ ] config thêm thứ tự phân giải: `{project_root}/.claude/references/` (người dùng ghi đè) → `{plugin_root}/references/` (mặc định, suy ra từ `Path(__file__).resolve().parents[2] / "references"`). Hai điểm đọc đổi sang `config.references_dir / "genre-profiles.md"`.
- [ ] Cải tạo test: giữ các test tự dựng `.claude/references` (kiểm chứng thứ tự ưu tiên ghi đè), thêm test "không có tệp cấp dự án thì lùi về thư mục plugin".
- [ ] commit `fix: genre profiles resolve to plugin references by default`.

### Task 21: lỗi base_context của story_system_engine luôn rỗng

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/story_system_engine.py:125, 412-423`
- Test: `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py`

- [ ] Nhánh thoát sớm của `_apply_reasoning` cũng đặt `_priority_rank` cho từng dòng: dòng nguồn base_context đặt 0, dòng dynamic đặt 1 (giữ base ưu tiên), bảo đảm bộ lọc `< 999` của `build()` không loại nhầm nữa. Test: dùng thể loại không có dòng quy tắc phán quyết để chạy `build()`, khẳng định `master_setting.base_context` không rỗng.
- [ ] commit `fix: base_context survives the no-reasoning path`.

### Task 22: bỏ trùng tải trọng của extract_chapter_context

**Files:**
- Modify: `webnovel-writer/scripts/extract_chapter_context.py:321-354`
- Test: `webnovel-writer/scripts/data_modules/tests/test_extract_chapter_context.py`

- [ ] Chọn một giữa `outline`/`previous_summaries`/`state_summary` ở tầng trên cùng và `core.*`: giữ `core.*` (ContextManager đã sắp thứ tự), xóa các trường tầng trên cùng; bên tiêu dùng (context-agent.md dẫn những key nào thì grep xác nhận trước) cập nhật theo. Test khẳng định văn bản dàn ý chỉ xuất hiện một lần trong payload.
- [ ] commit `fix: dedupe chapter context payload`.

### Task 23: thống nhất thang đo độ khẩn của phục bút

**Files:**
- Modify: `webnovel-writer/skills/webnovel-query/references/advanced/foreshadowing.md`

- [ ] Công thức đổi sang thang 0-100: `độ khẩn = min(100, (số chương đã qua/chương mục tiêu) × trọng số tầng × 33.3)` hoặc đổi thẳng sang bảng ngưỡng khớp high/medium/low≈100/60/20 của `urgency_utils`; xóa dòng "cốt lõi >50 chương chưa thu hồi là Critical" mâu thuẫn với "cốt lõi 50-300 chương", đổi thành "vượt số chương target của chính phục bút đó là Critical". Tính lại số ví dụ theo.
- [ ] commit `fix(ref): foreshadowing urgency uses runtime 0-100 scale`.

### Task 24: gói sửa đúng đắn cho các mảnh lẻ

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/rag_adapter.py:1477, 615-649`, `api_client.py` (9 chỗ print), `knowledge_query.py:17,46`, `webnovel.py:127, 583`, `update_state.py:344-351,609-611`, `config.py:30-48,60`, `context_manager.py:790-829`
- Test: các tệp test tương ứng

- [ ] `index-chapter` của rag_adapter dùng `adapter.config.project_root` thay cho `config` chưa định nghĩa; biến tách `chapter` trong dòng `vector_search` đổi tên thành `row_chapter`.
- [ ] Toàn bộ `[WARN]/[ERR]/[WARMUP]` của api_client đổi sang `file=sys.stderr`.
- [ ] knowledge_query kiểm tra `is_file()` trước khi kết nối, thiếu thì in lỗi thân thiện kèm đề nghị sửa.
- [ ] `int(e.code or 0)` của `webnovel.py` gặp code không phải int thì in ra rồi trả về 1; subparsers `knowledge` thêm `required=True`.
- [ ] `update_strand_tracker` của update_state lỗi thì cộng dồn và thoát với mã khác 0.
- [ ] Giá trị `.env` của config dùng `strip().strip("\"'")`; `_load_dotenv` dời từ lúc nạp module sang gọi tường minh trong `from_project_root`.
- [ ] Đường lỗi của CLI context_manager gọi `sys.exit(1)`.
- [ ] Mỗi chỗ sửa đều thêm test dò vào tệp test tương ứng trước. Xong thì commit `fix: batch correctness fixes from audit`.

---

## Phase 2 — P2 An ninh và riêng tư

### Task 25: embedding gửi ra ngoài phải được cấu hình tường minh

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/api_client.py` (cửa gọi embed/rerank), `vector_projection_writer.py:236-246`
- Test: `webnovel-writer/scripts/data_modules/tests/test_vector_projection_writer.py`
- Docs: `webnovel-writer/README.md`、`docs/guides/rag-and-config.md`

- [ ] Khi `EMBED_API_KEY` trống, projection vector trả về thẳng `{"status": "skipped", "reason": "no_api_key"}`, không gửi bất kỳ yêu cầu HTTP nào. Test: key trống + monkeypatch aiohttp, khẳng định không có yêu cầu nào.
- [ ] Tài liệu thêm mục "Giải thích dữ liệu gửi ra ngoài": viết rõ endpoint mặc định, nội dung gửi (tóm tắt/cảnh/văn bản sự kiện), cách tắt.
- [ ] commit `fix: no network egress without explicit api key`.

### Task 26: gia cố hook canh ghi

**Files:**
- Modify: `webnovel-writer/hooks/guard_runtime_write.py:61-67, 101-110`
- Test: `webnovel-writer/scripts/tests/test_hooks.py`

- [ ] Sửa regex: trong `\b(>|out-file|...)` xử lý riêng `>` (`(?:^|\s)>{1,2}(?:\s|$)|\b(out-file|set-content|add-content|copy-item|move-item|cp|mv|rm|tee|sed|python|python3)\b`); test phủ `echo x > .webnovel/state.json`, `mv a .webnovel/state.json`, `tee .webnovel/index.db`.
- [ ] Đầu ra JSON quyết định của `_deny` đổi sang in ra stdout (giữ mã thoát 2), như vậy host mới phân tích được `systemMessage`.
- [ ] commit `fix(hooks): close redirect/unix-command bypass in write guard`.

### Task 27: bảo vệ tối thiểu cho dashboard

**Files:**
- Modify: `webnovel-writer/dashboard/app.py`、`server.py`
- Test: `webnovel-writer/scripts/tests/test_dashboard_security.py`

- [ ] Thêm `TrustedHostMiddleware(allowed_hosts=["localhost", "127.0.0.1"])` (chống DNS rebinding); `--host` không phải địa chỉ loopback thì in cảnh báo nổi bật "toàn bộ dự án sẽ nhìn thấy được trên mạng"; hỗ trợ biến môi trường `WEBNOVEL_DASHBOARD_TOKEN`, đặt rồi thì mọi `/api/*` kiểm tra `Authorization: Bearer`. Test: yêu cầu mang Host giả trả về 400; mang token sai trả về 401.
- [ ] Tiện tay sửa rò rỉ kết nối của `_inspect_vector_db` ở `app.py:175` (bọc `closing()`).
- [ ] commit `fix(dashboard): trusted host + optional token auth`.

### Task 28: gia cố CI

**Files:**
- Modify: `.github/workflows/plugin-version.yml`、`.github/workflows/plugin-release.yml:43-51, 108`

- [ ] Đầu plugin-version.yml thêm `permissions: contents: read`.
- [ ] Đầu vào version của `workflow_dispatch` ở release thêm kiểm tra trước `[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || exit 1`; `softprops/action-gh-release@v2` ghim vào commit SHA cụ thể; `git ls-remote` phân biệt truy vấn lỗi (mã thoát khác 0 và không phải "không tìm thấy") với tag không tồn tại.
- [ ] Lưu ý: không đụng các kiểm tra liên quan bảng phiên bản trong README (ràng buộc cứng của CI). commit `ci: least privilege + input validation + pinned action`.

### Task 29: trải nghiệm chạy lần đầu

**Files:**
- Modify: `webnovel-writer/skills/webnovel-init/SKILL.md` (kiểm tra trước ở Step 0), `webnovel-writer/hooks/hooks.json`
- Test: kiểm chứng tay

- [ ] Step 0 của init SKILL thêm một dòng chỉ thị: chạy `python -X utf8 "{plugin_root}/scripts/webnovel.py" doctor --format json` trước, có blocker (thiếu pydantic/aiohttp, v.v.) thì đưa tác giả lệnh cài một phát `python -m pip install -r "{plugin_root}/scripts/requirements.txt"` và chờ xong mới tiếp tục (doctor đã có kiểm tra `python.import.*`, không cần mã mới).
- [ ] hooks.json giữ `python`, nhưng `session_start.py` khi gọi `webnovel.py` lỗi (FileNotFoundError/thoát khác 0) thì in một dòng "⚠️ Môi trường Python bất thường, chạy /webnovel-doctor để kiểm tra" — rủi ro fail-open của hook canh ghi được thể hiện trong báo cáo doctor (thêm check: dò `shutil.which("python")`).
- [ ] commit `feat: dependency preflight in init + doctor python check`.

---

## Phase 3 — P3 Chất lượng và vệ sinh (chạy song song với Phase 2 được)

### Task 30: hạ xuống phần prompt lặp lại

**Files:**
- Create: `webnovel-writer/references/shared/author-report-contract.md`
- Modify: `webnovel-writer/skills/{webnovel-init,webnovel-plan,webnovel-write,webnovel-review}/SKILL.md`、`webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`、`webnovel-writer/references/index/reference-loading-map.md`

- [ ] Hai mục "Lời nhắc quá trình thân thiện với tác giả và hợp đồng khôi phục" + "Hợp đồng báo cáo cuối" (4 skill lặp khoảng 60-70 dòng) rút ra tệp dùng chung, mỗi SKILL để lại một dòng dẫn + tham số khác biệt theo stage. Mẫu JSON SubagentRun cũng vậy, chỉ giữ một bản trong tệp dùng chung. Khẳng định câu chữ của `test_prompt_integrity.py` đổi thành khẳng định dòng dẫn tồn tại theo nguyên tắc đầu dò. loading-map đăng ký tệp mới. Sửa SKILL tuân theo nguyên tắc "chỉ viết chỉ thị" — không để chú thích giải thích.
- [ ] commit `refactor(skill): hoist author report contract to shared reference`.

### Task 31: dọn nội dung lỗi thời trong prompt

**Files:**
- Modify: `webnovel-writer/templates/genres/*.md` (34 đoạn thực thể XML + 30 mã số Pack), `webnovel-writer/references/index/reference-loading-map.md`, `webnovel-writer/references/genre-profiles.md`, `webnovel-writer/references/shared/core-constraints.md:6-7`, `webnovel-writer/references/review-schema.md:3`, `webnovel-writer/references/review/blocking-override-guidelines.md:3,8,39`, `webnovel-writer/skills/webnovel-write/references/style-adapter.md:9`, `webnovel-writer/skills/webnovel-write/references/anti-ai-guide.md`

- [ ] Xóa hàng loạt đoạn mở rộng `<entity .../>` và dòng mã số Pack treo lơ lửng trong mẫu thể loại (sửa hàng loạt bằng sed/python rồi kiểm mẫu 3 tệp).
- [ ] loading-map đối chiếu lại số bước theo 8 SKILL; genre-profiles bổ sung đoạn cho thể loại còn thiếu hoặc viết rõ quy tắc fallback ở đầu §2 (không trúng → dùng đoạn mốc shuangwen); §3 xóa tham chiếu cũ Checkers/`project.genre`.
- [ ] Phân xử mâu thuẫn ba phía của anti-ai-guide: giữ tệp, "Thời điểm nạp" ở đầu đổi thành "giai đoạn trau chuốt, khi cần", gộp mục trùng với polish-guide, đăng ký vào bảng không gọi trực tiếp của loading-map.
- [ ] Sửa số bước ở đầu các tệp (core-constraints/review-schema/blocking-override/style-adapter).
- [ ] commit `docs(ref): purge stale protocol fragments and fix loading map drift`.

### Task 32: rút mã khuôn CLI

**Files:**
- Create: `webnovel-writer/scripts/data_modules/cli_runtime.py`
- Modify: `main()` của `entity_linker.py`, `index_manager.py`, `rag_adapter.py`, `state_manager.py`, `sql_state_manager.py`, `style_sampler.py`, và `webnovel.py:306-381`

- [ ] Cung cấp `resolve_config(args) -> DataModulesConfig` (bọc normalize_global_project_root + resolve_project_root + from_project_root) và decorator `run_cli(fn)` (thống nhất emit_success/emit_error + mã thoát). Chuyển sáu cửa vào; đoạn chép lại run-ledger/run-log của `webnovel.py` đổi thành chuyển tiếp. Chạy hồi quy toàn bộ test CLI hiện có.
- [ ] commit `refactor: extract cli_runtime, dedupe six entrypoints`.

### Task 33: sửa hiệu năng

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/rag_adapter.py:583-650, 721-758`、`webnovel-writer/scripts/status_reporter.py:370-460`

- [ ] Đường vector trực tiếp dùng lại bước lọc trước `vector_full_scan_max_vectors` của hybrid; chunk trúng bm25 đổi sang `WHERE chunk_id IN (...)` lấy một lần; đầu status_reporter `SELECT * FROM entities/chapters` một lần để dựng dict, xóa truy vấn lẻ trong vòng lặp. Hồi quy bằng test hiện có + đo tay so thời gian với dữ liệu giả lập nghìn chương (tùy chọn).
- [ ] commit `perf: kill N+1 queries in rag and status reporter`.

### Task 34: vệ sinh repo và test

**Files:**
- Modify: `webnovel-writer/scripts/data_modules/tests/test_story_system_engine.py` (hoặc fixture của nó), `sitecustomize.py`, `.github/workflows/plugin-version.yml`, ba bản `requirements.txt` ở gốc, `webnovel-writer/scripts/update_state.py:159-178`, `webnovel-writer/scripts/data_modules/summary_projection_writer.py:20`

- [ ] Tìm test ghi `.tmp_story_system_engine/case_*` vào gốc repo, đổi sang `tmp_path` của pytest; xóa 231 thư mục sót hiện có ở gốc.
- [ ] `sitecustomize.py`: dời khỏi repo (hoặc đổi tên `sitecustomize.py.example` + giải thích trong README), tránh ảnh hưởng người dùng bản phân phối.
- [ ] CI thêm step kiểm tra dist đồng bộ: `npm ci && npm run build` rồi `git diff --exit-code webnovel-writer/dashboard/frontend/dist` (hoặc so hash bản build), chống mã nguồn frontend trôi lệch với dist.
- [ ] Phụ thuộc then chốt trong requirements thêm cận trên (`fastapi>=0.110,<1`, `pydantic>=2,<3`, v.v.); xác nhận httpx của dashboard có phải chỉ dùng cho test không, đúng thì chuyển sang phụ thuộc test.
- [ ] Tệp sao lưu của update_state dọn cuốn chiếu theo số lượng (giữ 20 bản gần nhất); việc ghi projection của summary đổi sang tmp+replace.
- [ ] commit `chore: test/repo hygiene batch`.

---

## Danh sách nghiệm thu (tổng thể)

- [ ] `python -m pytest` (PYTHONUTF8=1) xanh hết, độ phủ ≥90% không thụt lùi
- [ ] Chạy thử tay: dự án tạm mới chạy init → viết một chương → review → chapter-commit → projections retry → khởi động dashboard
- [ ] `git grep -n "checkout master"` không trúng gì dưới scripts
- [ ] Môi trường không có key chạy một lần chapter-commit, bắt gói/xem log xác nhận không có yêu cầu nào gửi ra ngoài
- [ ] Bảng phiên bản trong README không bị đụng (ràng buộc cứng của CI)
