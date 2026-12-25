# Kế hoạch tái cấu trúc giảm tải ngữ cảnh cho quy trình viết

> Ngày: 2026-06-05
> Trạng thái: bản nháp v3
> Phạm vi: tái cấu trúc prompt và cách đọc của `skills/`, `agents/` và `references/`, giảm ngữ cảnh không cần thiết cho agent chính, hạ mức tiêu thụ token
> Nguyên tắc cốt lõi: giữ được quy trình đầu cuối trước, rồi mới nén prompt; Skill chỉ viết hợp đồng điều phối, Agent tự mang quy trình chuyên môn, Runtime lo kiểm tra cứng
> Cương lĩnh cắt giảm: mọi quyết định giữ / hạ xuống / xóa đều suy từ bốn tiêu chí cắt giảm ở mục 4 (trách nhiệm, token, nhiễu, cách đọc), không quyết theo danh sách từng dòng
> Thay đổi ở v3: ① thêm mục 4 tiêu chí cắt giảm; ② danh sách không được xóa ở mục 5 thu về lằn ranh đỏ xuyên tầng; ③ mục 6 đưa thêm references và tối ưu cách đọc (lấy reference-loading-map làm mốc); ④ nghiệm thu ở mục 12 đổi từ khẳng định mức câu chữ sang mức hành vi / hợp đồng; ⑤ nêu rõ host cố định là Claude Code, năng lực công cụ lấy tài liệu chính thức + phiên bản Claude Code trên máy + tên plugin đăng ký làm chuẩn
> Mốc năng lực công cụ: host của kế hoạch này cố định là Claude Code; mặc định dùng các công cụ có sẵn của Claude Code liên quan tới đợt này (`Read` offset/limit, `Grep`, `Glob`, `Agent`, `Skill`, `AskUserQuestion`, `Write`, `Edit`, `WebSearch`, `WebFetch`) và Bash đa nền tảng; không khuyến nghị dùng PowerShell; hành vi subagent / Skill cố định theo tài liệu chính thức, rồi rà lại tên đăng ký của plugin này

---

## 0. Cách đọc bản này

Kế hoạch này không nhằm nén mọi tệp vào một định dạng cố định, cũng không nhằm giữ cho bộ test hiện tại tiếp tục xanh.

Việc thật sự cần làm ở đợt này:

1. Xác nhận trước mạch nghiệp vụ đầy đủ của init / plan / write / review / query / learn / dashboard / doctor (mục 3).
2. Đưa lằn ranh đỏ nghiệp vụ xuyên tầng thành khẳng định hành vi (mục 5, mục 12).
3. Rút gọn Skill, Agent, references theo bốn tiêu chí ở mục 4, và định cách đọc cho từng thao tác đọc (mục 4, mục 6).
4. Nghiệm thu bằng runtime, prompt integrity, behavior eval và package validator; đối tượng nghiệm thu là hành vi và hợp đồng, không phải câu chữ của prompt (mục 12).

Hai lập trường xuyên suốt:

- **Test là đầu dò, không phải ràng buộc.** Rút gọn sẽ làm một loạt khẳng định mức câu chữ (`assert "chuỗi" in text`) đỏ, bản thân chúng chính là thứ nhiễu cần dọn; nếu chúng bảo vệ lằn ranh đỏ thật thì viết lại thành khẳng định mức hành vi và chuyển về bên sản xuất, chứ không giữ lời thừa để qua test.
- **Không được xóa quy trình đầu cuối ở mục 3.** Mọi việc định dạng, rút gọn, hạ xuống reference, nén schema, đổi cách đọc đều không được làm mất bước nghiệp vụ ở mục 3. Mục 3 là nguồn của lằn ranh đỏ, mục 4 là căn cứ cắt giảm, hai mục không mâu thuẫn.
- **Năng lực công cụ lấy Claude Code làm chuẩn, không bịa cũng không phòng thủ quá mức.** Host chạy kế hoạch này cố định là Claude Code; không lấy vỏ chat tạm, môi trường agent khác hay tên công cụ cũ trong trí nhớ thay cho định nghĩa chính thức của Claude Code. Khi thiết kế việc đọc và điều phối, mặc định dùng công cụ có sẵn của Claude Code (`Read` offset/limit, `Grep`, `Glob`, `Agent`, `Skill`, `AskUserQuestion`, `Write`, `Edit`) và Bash, không viết cứng phụ thuộc vào việc host có cài `sed` / `jq` không. PowerShell không phải cách chạy mặc định, để tránh vấn đề tương thích chỉ có trên Windows; chỉ dùng khi thật sự cần phương án dự phòng riêng cho Windows và phải ghi lại rủi ro tương thích. Hành vi đã biết của subagent / Skill cố định theo tài liệu chính thức: subagent không spawn được subagent, `tools` là allowlist của subagent, trường `skills` nạp trước toàn bộ Skill vào ngữ cảnh subagent, `allowed-tools` của Skill là phê duyệt trước chứ không phải giới hạn. Phase 0 chỉ rà lại phiên bản Claude Code hiện tại, tên đăng ký thật của plugin, frontmatter có đúng plugin-dev trên máy không, và repo này có bật các công cụ liên quan không.

---

## 1. Bối cảnh

Webnovel Writer hiện nay không còn là một Skill chỉ có prompt, mà là một plugin viết có mạch chính lúc chạy:

- `project-status` xác định trạng thái ngắn của dự án.
- `doctor` kiểm tra sức khỏe theo giai đoạn.
- `placeholder-scan` bắt placeholder và nội dung chưa điền.
- `story-system` tạo cây hợp đồng trước khi viết `.story-system/`.
- `write-gate` kiểm tra theo lô trước khi viết, trước khi commit, sau khi commit.
- `context-agent` lo dựng ngữ cảnh trước khi viết.
- `reviewer` lo thẩm định có cấu trúc.
- `review-pipeline` tạo báo cáo, chỉ số và ghi vào kho.
- `data-agent` lo trích xuất commit artifacts.
- `chapter-commit` lo nộp dữ kiện sau khi viết và projection.
- `projections retry` lo chạy bù projection lỗi.
- `backup` lo sao lưu theo thư mục gốc dự án truyện.

Vấn đề không phải thiếu ngữ cảnh, mà là:

1. Agent chính biết quá nhiều về quy trình bên trong subagent.
2. Văn bản Skill trộn lẫn điều phối, hướng dẫn, schema, ví dụ và quy tắc khi lỗi.
3. Có thông tin đáng ra để công cụ lấy khi cần, lại nhồi sớm vào ngữ cảnh chính.
4. Cùng một mảng ngữ cảnh lặp lại giữa Skill, Agent và runtime.
5. Schema dài và ví dụ dài chiếm token, mà lúc thực thi chỉ cần đầu vào, đầu ra và tiêu chuẩn nghiệm thu.

Đợt tái cấu trúc này đổi quy trình viết từ "agent chính học thuộc cả bài hướng dẫn" thành "agent chính điều phối, subagent thực thi chuyên môn, runtime nghiệm thu".

---

## 2. Mục tiêu trong một câu

> Agent chính không truyền bài hướng dẫn, chỉ truyền nhiệm vụ; subagent tự mang hướng dẫn; runtime lo nghiệm thu; bảng khẳng định chốt chặn tính trọn vẹn của quy trình.

---

## 3. Chuẩn quy trình đầu cuối

Mục này là chuẩn nghiệp vụ của đợt tái cấu trúc. Mọi lần nén về sau đều phải đối chiếu mục này trước.

### 3.1 Bất biến toàn cục

Mọi Skill / Agent khi viết lại phải giữ các quy tắc sau:

- Skill cho dự án đã có phải phân giải thư mục gốc dự án truyện thật trước, không được ghi tệp dự án trong thư mục plugin.
- `/webnovel-init` khi dự án mới chưa tạo thì không được dùng `where` để phân giải không gian làm việc thành dự án cũ; phải lấy thư mục đích từ tên truyện đã làm sạch.
- `.story-system/` là nguồn dữ kiện mạch chính của hợp đồng trước khi viết và commit sau khi viết.
- `.webnovel/state.json` là projection tương thích / read model, không quay lại làm nguồn sự thật sau khi viết.
- Khi gọi `story-system`, query cấp chương phải lấy từ mục tiêu thật của chương trong dàn ý chi tiết, cấm truyền văn bản giữ chỗ như `{Mục tiêu chương}`, `Chương N mục tiêu chương`.
- Khi viết / thẩm định / làm mới hợp đồng cho chương cụ thể, phải tạo hoặc xác nhận `.story-system/MASTER_SETTING.json`, `.story-system/volumes/`, `.story-system/chapters/`, `.story-system/reviews/`.
- Mạch viết chương phải giữ ba cửa `write-gate --stage prewrite`, `precommit`, `postcommit`.
- Phải dùng công cụ `Agent` để gọi subagent một cách tường minh, quy trình chính không được nói miệng thay cho sản phẩm của `context-agent`, `reviewer`, `data-agent`, `deconstruction-agent`.
- Lỗi thì chỉ chạy bù bước lỗi, không quay lui toàn bộ.
- Nội dung nào runtime kiểm tra được một cách tất định thì prompt chỉ giữ lời giải thích tối thiểu và ranh giới chặn.
- reference chỉ đọc khi cần; đừng thêm reference không có giá trị dùng lại thật chỉ để "cấu trúc đẹp".
- Mỗi tệp sản phẩm phải có đúng một bên ghi; prompt phải nói rõ "ai ghi, ai chỉ trả về, ai chỉ kiểm tra". Cấm quy trình chính và subagent/runtime cùng ghi một sản phẩm, cũng cấm ai cũng chỉ nói miệng mà không ai ghi ra đĩa.
- Trước mỗi lần `chapter-commit`, phải kiểm tra bề mặt thay đổi bằng `git diff` trong thư mục gốc dự án một lần, xác nhận thay đổi văn bản / đường dẫn tệp nhìn thấy được chỉ gồm chương hiện tại và tệp mà quy trình chương này phải tạo; đây là sanity check về quyền ghi, không thay cho `write-gate precommit`, cũng không chứng minh được ngữ nghĩa bên trong SQLite / `.webnovel/` là đúng.

### 3.2 Quy trình đầy đủ của `/webnovel-init`

init không chỉ là bộ thu thập. Khi rút gọn phải giữ nguyên cả chuỗi tạo dự án:

1. Xác nhận `CLAUDE_PLUGIN_ROOT` và `${CLAUDE_PLUGIN_ROOT}/scripts/webnovel.py` dùng được.
2. Trước khi khởi tạo, không dùng `where` để phân giải dự án cũ.
3. Nạp tham khảo tối thiểu: quy chuẩn luồng dữ liệu, kho môtíp thể loại, hồ sơ thể loại; reference khác nạp khi cần.
4. Trước khi thu thập phần cốt lõi câu chuyện, hỏi nguồn cảm hứng; phân tích sách tham khảo là mục tùy chọn, mặc định không chạy.
5. Khi người dùng đưa đường dẫn văn bản hoặc trích đoạn tham khảo, phải gọi `webnovel-writer:deconstruction-agent`, quy trình init không được nói miệng thay.
6. `deconstruction-agent` chỉ trả về `init_reference_research`, không ghi tệp nào, không tạo `.story-system`, `.webnovel`, `Thiết-lập`, `Dàn-ý`, `Chính-văn` hay canon/read model.
7. Kết quả phân tích chỉ lấy mô thức chuyển giao được và yêu cầu khác biệt hóa; khi `quality.passed=false`, `confidence < 0.85` hoặc có warnings thì không được gộp vào gói ràng buộc sáng tạo, chỉ được nêu rủi ro và để người dùng xác nhận.
8. Step 2-6 chỉ được dùng mô thức người dùng đã xác nhận và đã biến đổi thành cách thể hiện khác biệt của truyện này.
9. Thu thập phần cốt lõi câu chuyện, nhân vật, bàn tay vàng, thế giới quan, quy tắc sức mạnh, gói ràng buộc sáng tạo.
10. In bản nháp tóm tắt khởi tạo và chờ người dùng xác nhận rõ ràng.
11. Dùng tên truyện đã làm sạch để tạo `PROJECT_SLUG` và `PROJECT_ROOT`, hiện `WORKSPACE_ROOT`, `PROJECT_SLUG`, `PROJECT_ROOT`, xác nhận rồi mới ghi tệp.
12. Chạy `webnovel.py init`.
13. Ghi `.webnovel/idea_bank.json`, chỉ ghi ràng buộc sáng tạo đã chốt cuối cùng.
14. patch `Dàn-ý/Tổng-cương.md`, bổ sung câu chuyện trong một câu, tuyến chính / tuyến ngầm cốt lõi, ràng buộc sáng tạo, phân tầng phản diện, cột mốc điểm sảng.
15. Xong init thì tạo ngay hợp đồng MASTER:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${GENRE}" --genre "${GENRE}" --persist --format json
```

Ở đây không truyền `--chapter`, chỉ tạo `MASTER_SETTING.json` và `anti_patterns.json`.

16. Kiểm chứng `state.json`, bộ thiết lập cốt lõi, `Dàn-ý/Tổng-cương.md`, `idea_bank.json`, `.story-system/MASTER_SETTING.json`.
17. Khôi phục khi lỗi chỉ bổ sung trường thiếu, chạy lại bước nhỏ nhất, không hỏi lại từ đầu.

### 3.3 Quy trình đầy đủ của `/webnovel-plan`

plan không chỉ tạo dàn ý chương. Khi rút gọn phải giữ cây cầu từ quy hoạch tới hợp đồng viết:

1. Phân giải thư mục gốc dự án thật, chạy `placeholder-scan`.
2. Đọc bản chụp cấu hình khởi tạo trong `.webnovel/state.json` để lấy genre; nguồn sự thật khi viết về sau vẫn là `.story-system/`.
3. Đọc `Dàn-ý/Tổng-cương.md`, xác nhận tên quyển, khoảng chương, xung đột cốt lõi, cao trào cuối quyển, thiếu thì chặn.
4. Khi quy hoạch xuyên quyển, đọc tóm tắt gần nhất, trạng thái nhân vật cốt lõi, quan hệ cốt lõi, phục bút đang hoạt động.
5. Bổ sung mốc nền thiết lập: thế giới quan, hệ thống sức mạnh, hồ sơ nhân vật chính, thiết kế phản diện; phát hiện xung đột thì chặn trước.
6. Chọn quyển mục tiêu và xác nhận phạm vi.
7. Tạo bảng tiết tấu quyển, phải có cú lật giữa chặng hoặc lý do rõ ràng vì sao không lật, chuỗi nguy cơ tăng dần ít nhất 3 lần.
8. Tạo bảng dòng thời gian quyển, phải rõ hệ thời gian, khoảng thời gian, sự kiện đếm ngược.
9. Tạo khung dàn ý quyển, gồm tóm tắt quyển, nhân vật và tầng phản diện, Strand, điểm sảng, phục bút, kích hoạt ràng buộc.
10. Tạo dàn ý chương theo lô, mặc định `10 chương/lô`, thể loại phức tạp có thể giảm còn `8 chương/lô`, không nên vượt `12 chương/lô`.
11. Mỗi chương phải có mục tiêu, trở lực, cái giá, mốc thời gian, khoảng thời gian trong chương, chênh lệch thời gian với chương trước, đếm ngược, điểm sảng, Strand, tầng phản diện, góc nhìn / nhân vật chính, thực thể then chốt, biến đổi trong chương, câu hỏi mở cuối chương, móc câu.
12. Nút có cấu trúc phải giữ: `CBN`, `CPNs`, `CEN`, `Nút bắt buộc phải chạm`, `Vùng cấm của chương`.
13. Thiết lập mới chỉ ghi ngược phần tăng thêm vào bộ thiết lập hiện có.
14. Kiểm chứng bảng tiết tấu, dòng thời gian, dàn ý chi tiết, trường thời gian, đếm ngược, BLOCKER, nối tiếp nút.
15. Tạo tệp ghi ngược có cấu trúc tường minh `Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json`.
16. Gọi `master-outline-sync`, chỉ được cập nhật neo của quyển V+1 và phục bút / open loop tường minh, không suy từ văn bản tự do.
17. Gọi `update-state -- --volume-planned ... --chapters-range ...`.
18. Khi lần quy hoạch này đã xuống tới chương cụ thể, phải dùng mục tiêu dàn ý chương thật để làm mới hợp đồng runtime của Story System:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${CHAPTER_GOAL}" --genre "${GENRE}" --chapter {chapter_num} \
  --persist --emit-runtime-contracts --format both
```

Trước khi vào viết chương, không được để sót `[Chờ...]`, `tên tạm`, `{giữ chỗ}` của thực thể liên quan chương hiện tại.

### 3.4 Quy trình đầy đủ của `/webnovel-write`

write là đối tượng nghiệm thu quan trọng nhất của đợt này. Khi rút gọn phải giữ:

#### Chuẩn bị

1. Đặt `WORKSPACE_ROOT`, `SCRIPTS_DIR`, `SKILL_ROOT`.
2. Chạy `preflight`.
3. Dùng `where` phân giải `PROJECT_ROOT` thật.
4. Chạy `placeholder-scan`.
5. Phân giải `CHAPTER_GOAL` thật từ dàn ý chi tiết.
6. Đọc genre từ bản chụp cấu hình khởi tạo trong `.webnovel/state.json`.
7. Làm mới hợp đồng runtime Story System cấp chương:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  story-system "${CHAPTER_GOAL}" --genre "${GENRE}" --chapter {chapter_num} \
  --persist --emit-runtime-contracts --format both
```

8. Chạy cửa prewrite:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage prewrite --format json
```

prewrite cần có: `MASTER_SETTING.json`, `volume_{NNN}.json`, `chapter_{NNN}.json`, `chapter_{NNN}.review.json`.

#### Step 1: Phiếu nhiệm vụ viết

Phải gọi `webnovel-writer:context-agent`.

Đầu vào chỉ đưa tham số cần thiết: số chương, thư mục gốc dự án, thư mục script, đường dẫn lưu trữ / đường đọc tương thích của state, yêu cầu đầu ra.

Đầu ra phải là phiếu nhiệm vụ viết năm đoạn, tự nó đủ để phác thảo. Khi thiếu ngữ cảnh thì trả về blocker, không để quy trình chính tự bịa thêm.

#### Step 2: Phác thảo chính văn

Chỉ phác thảo theo phiếu nhiệm vụ. Đừng nạp lại core constraints hay anti-AI guide dài dòng.

Có nút có cấu trúc thì triển khai quanh `CBN -> CPNs -> CEN`. Chính văn không được còn placeholder.

#### Step 3: Thẩm định

Chế độ mặc định và `--fast` bắt buộc gọi `webnovel-writer:reviewer`, `--minimal` được bỏ qua.

Trách nhiệm ghi mặc định: reviewer chỉ trả về JSON nghiêm ngặt; quy trình chính ghi giá trị trả về vào `${PROJECT_ROOT}/.webnovel/tmp/review_results.json`. Nếu sau này đổi sang reviewer tự ghi ra đĩa thì phải thêm `Write` vào frontmatter của reviewer và bỏ thao tác ghi của quy trình chính, hai cách không được cùng tồn tại.

Sau khi `review_results.json` đã ghi ra đĩa, bắt buộc gọi:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" review-pipeline \
  --chapter {chapter_num} \
  --review-results "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --metrics-out "${PROJECT_ROOT}/.webnovel/tmp/review_metrics.json" \
  --report-file "Báo-cáo-thẩm-định/Chương-{chapter_num}-báo-cáo-thẩm-định.md" \
  --save-metrics
```

Trong mạch viết chương, reviewer chỉ gọi một lượt. Vấn đề `blocking=true` phải sửa điểm, hoặc người dùng phân xử rồi mới sang trau chuốt / commit. Issue không blocking giao cho bước trau chuốt.

#### Step 4: Trau chuốt

Chỉ sửa cách diễn đạt, không sửa dữ kiện.

Có thể giữ việc nạp reference hiện có, nhưng đừng để Skill chính mang bài hướng dẫn dài:

- `references/polish-guide.md`
- `references/writing/typesetting.md`
- `references/style-adapter.md`

Thứ tự: sửa issue không blocking -> thích ứng văn phong -> trình bày -> kiểm tra Anti-AI cuối.

Khi `anti_ai_force_check=fail` thì không sang commit. `--minimal` chỉ làm trình bày.

#### Step 5: Commit

Phải gọi `webnovel-writer:data-agent` để tạo ba artifacts:

- `.webnovel/tmp/fulfillment_result.json`
- `.webnovel/tmp/disambiguation_result.json`
- `.webnovel/tmp/extraction_result.json`

data-agent là bên ghi duy nhất của ba tmp artifact. Quy trình chính chỉ kiểm tra tệp tồn tại và schema, không viết lại, không viết bù artifact; nếu artifact không đạt thì yêu cầu data-agent chạy lại đúng sản phẩm đó.

data-agent không ghi thẳng state / index / summaries / memory / vectors, cũng không ghi thẳng projection.

Sau đó chạy cửa precommit:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage precommit --format json
```

Khi `write-gate precommit` đạt, chạy kiểm tra cuối bằng `git diff` trước khi commit, xác nhận phạm vi ghi đúng:

```bash
if git -C "${PROJECT_ROOT}" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git -C "${PROJECT_ROOT}" diff --name-status -- .
  git -C "${PROJECT_ROOT}" diff --check -- .
fi
```

Quy tắc kiểm tra:

- `diff --name-status` không được có thư mục plugin, dự án truyện khác, chính văn chương khác hay tệp trạng thái viết tay không thuộc quy trình chương này.
- `git diff` chỉ kiểm tra được đường dẫn tệp và khác biệt văn bản mà git nhìn thấy; nếu `.webnovel/` bị `.gitignore` bỏ qua, hoặc `index.db` / `vectors.db` là cơ sở dữ liệu nhị phân, thì `git diff` không thấy được thay đổi cấp bảng / cấp dòng bên trong.
- Trước `chapter-commit` không được có thao tác ghi thuộc độc quyền của projection, ví dụ summaries / memory / vectors; những thứ này chỉ do `chapter-commit` hoặc `projections retry` tạo ra. Quy tắc này không thể chỉ dựa vào `git diff` để chứng minh, phải kết hợp runtime gate / truy vấn read-model.
- Nếu thư mục gốc dự án không phải git worktree, ghi rõ "bỏ qua kiểm tra git diff", không được vì thế mà bỏ `write-gate precommit`.
- Cấm chạy `git add` / `git commit` ở đây; bước này chỉ đọc.

Ngữ nghĩa cơ sở dữ liệu / read-model kiểm tra riêng bằng đường chỉ đọc:

- Sau `review-pipeline --save-metrics`, dùng đầu ra runtime và truy vấn chỉ đọc để xác nhận `review_metrics` đã ghi cho chương mục tiêu; đừng dùng `git diff` để đánh giá nội dung SQLite.
- Sau `chapter-commit`, dùng `projection_status` của `write-gate postcommit` để kiểm chứng state / index / summary / memory / vector đều `done` hoặc `skipped`.
- Khi cần tra SQLite, ưu tiên lệnh truy vấn runtime hiện có; runtime chưa có lệnh thì dùng `sqlite3` của Python để truy vấn chỉ đọc, nhưng không được biến script truy vấn thành đường ghi.

Rồi chạy `chapter-commit`:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" chapter-commit \
  --chapter {chapter_num} \
  --review-result "${PROJECT_ROOT}/.webnovel/tmp/review_results.json" \
  --fulfillment-result "${PROJECT_ROOT}/.webnovel/tmp/fulfillment_result.json" \
  --disambiguation-result "${PROJECT_ROOT}/.webnovel/tmp/disambiguation_result.json" \
  --extraction-result "${PROJECT_ROOT}/.webnovel/tmp/extraction_result.json"
```

Tự phán định: `blocking_count > 0`, `missed_nodes` khác rỗng hoặc `pending` khác rỗng -> rejected, ngược lại accepted.

#### Step 6: Kiểm chứng sau commit và sao lưu

Phải chạy cửa postcommit:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  write-gate --chapter {chapter_num} --stage postcommit --format json
```

Năm mục `state/index/summary/memory/vector` của projection_status phải đều `done` hoặc `skipped`.

projection lỗi thì chỉ chạy bù:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" \
  projections retry --chapter {chapter_num} --format json
```

Sao lưu cuối cùng phải theo `PROJECT_ROOT` đã phân giải:

```bash
python -X utf8 "${SCRIPTS_DIR}/webnovel.py" --project-root "${PROJECT_ROOT}" backup \
  --chapter {chapter_num} \
  --chapter-title "{title}"
```

Cấm chạy `git add .` trần từ thư mục cha của không gian làm việc.

### 3.5 Quy trình đầy đủ của `/webnovel-review`

Skill review độc lập có thể đầy đủ hơn Step 3 của viết chương, nhưng không được làm giả kết quả reviewer:

1. Phân giải thư mục gốc dự án thật.
2. Nếu chương mục tiêu thiếu hợp đồng runtime, dùng `CHAPTER_GOAL` thật làm mới `story-system --emit-runtime-contracts` trước.
3. Đọc reference cần thiết: core constraints, review schema; còn lại đọc theo issue.
4. Nạp projection tương thích `.webnovel/state.json` và chính văn chờ thẩm định.
5. Gọi `webnovel-writer:reviewer` trả về JSON nghiêm ngặt, quy trình chính ghi vào `.webnovel/tmp/review_results.json`.
6. Gọi `review-pipeline --save-metrics` để tạo báo cáo và metrics, ghi vào `review_metrics`.
7. Gọi `update-state -- --add-review ...` để ghi bản ghi thẩm định tương thích.
8. Khi có `blocking=true`, hỏi người dùng sửa ngay hay để sau.

### 3.6 Quy trình đầy đủ của truy vấn, học, bảng điều khiển, kiểm tra sức khỏe

`webnovel-query`：

- Chỉ đọc.
- Phân giải thư mục gốc dự án trước.
- Nhận diện loại truy vấn trước, rồi dùng công cụ hẹp nhất.
- Thứ tự ưu tiên nguồn dữ liệu cố định: hợp đồng trước khi viết `.story-system` -> latest accepted `CHAPTER_COMMIT` -> `memory-contract` -> fallback `.webnovel/state.json` / `index.db`.
- Truy vấn theo thời điểm ưu tiên `knowledge query-entity-state` / `knowledge query-relationships`.
- Khi hạ xuống legacy fallback phải nói rõ.

`webnovel-learn`：

- Phân giải thư mục gốc dự án.
- Đọc state để lấy số chương hiện tại, lỗi thì dùng `source_chapter: null`.
- Phải gọi `project-memory add-pattern`, không được viết tay JSON.

`webnovel-dashboard`：

- Chỉ đọc.
- Phân giải module dashboard và thư mục gốc dự án.
- Thiếu frontend dist thì nhắc, không ghi tệp dự án.
- Bảng điều khiển phải phơi bày trạng thái mạch chính Story Runtime, ví dụ `/api/story-runtime/health`.

`webnovel-doctor`：

- Chỉ chẩn đoán đọc, không sửa, không cài phụ thuộc, không khởi động dashboard.
- Chạy `project-status --format summary` trước, rồi `doctor --format text`.
- Mục thiếu được giải thích theo giai đoạn do runtime suy ra, không đánh nhầm dự án vừa init thành dự án đã viết nhiều chương.

---

## 4. Tiêu chí cắt giảm và ranh giới trách nhiệm

Mục này là cương lĩnh cho mọi Phase về sau. Mỗi quyết định "giữ / hạ xuống / xóa / đọc thế nào" đều suy từ bốn tiêu chí dưới đây, không liệt kê từng dòng "phải giữ" trong mỗi Phase.

### 4.1 Bốn tiêu chí cắt giảm

**Tiêu chí một · Trách nhiệm (ai sản xuất, ai tiêu dùng, thông tin thuộc về người đó)**

- Agent chính là người điều phối, chỉ giữ **hình dạng của hợp đồng**: gọi subagent nào, nhận mấy sản phẩm, sản phẩm chảy vào lệnh runtime nào, trường hợp nào tính là blocker.
- Chi tiết cấp trường thuộc về bên sản xuất: tên trường artifact do data-agent sản xuất, do runtime validator kiểm tra, nên để ở `data-agent.md` và runtime, không đưa vào Skill chính.
- Một mảng thông tin chỉ nên có một nguồn sự thật; xuất hiện ở chỗ thứ hai là trùng lặp, xóa tới khi chỉ còn bên sản xuất.

**Tiêu chí hai · token (đo đầu vào thường trú của agent chính, không đo số dòng tệp)**

- Đối tượng tối ưu là "token ngữ cảnh mà agent chính thật sự nạp khi viết một chương", không phải tệp dài bao nhiêu.
- Nội dung chỉ cần khi một subagent / một step nào đó chạy thì tuyệt đối không vào ngữ cảnh thường trú của agent chính.
- Tệp ngắn đọc toàn văn không sao, đừng gầy vì muốn gầy; hồng tâm là "tệp lớn đọc toàn văn kiểu `always`" (xem mục 6).

**Tiêu chí ba · Nhiễu (chỉ giữ chỉ thị và lằn ranh đỏ, xóa lời tự sự và dặn dò)**

| Loại nhiễu | Ví dụ | Xử lý |
|---|---|---|
| Trùng lặp | Trường schema viết ở cả Skill lẫn Agent | Xóa một chỗ, giữ bên sản xuất |
| Tự sự về cách nghĩ (dạy nó nghĩ thế nào) | "Chuỗi tư duy (ReAct): đọc trước → so sánh → phán đoán" của reviewer | Xóa, đầu ra không đổi |
| Chồng quá nhiều phủ định | Một tràng "đừng… cấm…" | Phân biệt lằn ranh đỏ và lời dặn: giữ lằn ranh, xóa lời dặn |
| Đưa nhầm đối tượng | Agent chính nhận chi tiết chỉ subagent mới dùng | Chuyển đi theo tiêu chí một |
| Gượng cấu trúc | Mục rỗng cố giữ cho đủ khuôn mẫu | Xóa, và nới lỏng test kiểu cấu trúc tương ứng |

**Tiêu chí bốn · Cách đọc (đáng đọc toàn văn thì đọc toàn văn, đáng đọc một phần thì đọc khi cần)**

Mỗi thao tác "đọc tệp" phải ghi rõ cách đọc, không mặc định `cat` toàn văn:

- **Đọc toàn văn**: tệp ngắn và phải hiểu tổng thể (schema, luật thép, cương lĩnh phương pháp).
- **Đọc theo vùng**: khi chỉ cần một mục, dùng đầu ra content của `Grep` có sẵn để tìm số dòng neo tiêu đề, rồi dùng offset/limit của `Read` lấy đoạn — cả hai là công cụ có sẵn của Claude Code, không phụ thuộc nền tảng, không trông vào việc host có cài `sed` / `jq` không; prompt đã chỉ tên mục thì đưa thẳng neo.
- **Đọc bằng tìm kiếm**: dữ liệu có cấu trúc (CSV / JSON) ưu tiên công cụ runtime của dự án (`reference_search.py`, `knowledge query-*`, schema/validator chuyên biệt); khi runtime không có lệnh tương ứng mà cần lấy tạm theo trường thì ưu tiên Bash, tuyệt đối không mặc định `cat` cả bảng; PowerShell chỉ là dự phòng riêng cho Windows.
- **Không đọc**: tệp có nội dung đã chuyển đi hoặc không còn ai tiêu dùng, dọn đi (xem mục 6).

### 4.2 Ranh giới trách nhiệm

| Tầng | Giữ gì | Không làm gì |
|---|---|---|
| Skill | Bảo vệ thư mục gốc dự án, thứ tự điều phối, lệnh runtime, hình dạng hợp đồng đầu vào của Agent, tiêu chuẩn thành công, khôi phục khi lỗi | Không giảng bài nội bộ của subagent, không chép schema dài, không nuốt mất runtime gate |
| Agent | Quy trình chuyên môn, quy tắc tối thiểu cần thiết, hợp đồng đầu ra, ranh giới | Không phụ thuộc `agents/references/*`, không ghi projection của mạch chính, không commit thay runtime |
| Runtime | schema, gate, commit, projection, backup, đẩy trạng thái | Không gánh phán đoán viết của LLM |
| Skill references | Ví dụ dài, trường thu thập chi tiết, quy tắc nút chương, danh mục trau chuốt | Không làm sổ tay ẩn của subagent; không bị nạp toàn văn vô điều kiện |

### 4.3 Ràng buộc Agent một tệp

Dự án này mặc định không thêm `agents/references/*`, tránh xé sổ tay của subagent thành mảnh vụn không nhìn thấy. Quy tắc chuyên môn mà Agent cần (gồm schema đầy đủ của sản phẩm nó tạo) phải nén lại và giữ trong một tệp — đây chính là chỗ đặt chân của tiêu chí một "chi tiết trường thuộc về bên sản xuất".

Claude Code chính thức cho phép subagent nạp trước Skills qua trường `skills`; nếu công cụ `Skill` còn trong bộ công cụ của subagent, nó cũng có thể gọi các project / user / plugin Skills chưa nạp trước trong lúc chạy. Nhưng đợt này không lấy đó làm phương án mặc định:

- Nạp trước Skill sẽ đưa toàn bộ nội dung Skill vào ngữ cảnh subagent, có thể triệt tiêu lợi ích giảm tải của đợt này.
- `skills` là ngữ cảnh nạp trước; `tools: Skill` là cho phép gọi Skill lúc chạy, hai việc khác nhau.
- subagent không spawn được subagents khác; nối nhiều agent phải do quy trình chính điều phối.
- Không thiết kế `Agent` và `AskUserQuestion` làm công cụ của subagent; cần người dùng phân xử thì quay về quy trình chính.
- Nếu sau này thật sự cần subagent dùng một Skill nào đó, phải ghi lại ở Phase 0: nạp trước qua `skills` hay gọi lúc chạy qua `tools: Skill`; vì sao không gộp vào Agent được; tăng bao nhiêu ngữ cảnh; có còn dưới ngân sách token không.

### 4.4 Thực hành tốt nhất khi gọi công cụ Claude Code

Mục này ràng buộc cách viết công cụ trong `SKILL.md` / `agents/*.md` về sau. Nguyên tắc: frontmatter viết tên công cụ chính thức và quy tắc quyền; nội dung giao việc cho công cụ bằng ngôn ngữ tự nhiên; đừng dựng giả API hàm nội bộ không ổn định trong prompt.

#### 4.4.1 Cách viết frontmatter

`allowed-tools` của Skill là quy tắc phê duyệt trước, không phải giới hạn công cụ. Công cụ không liệt kê vẫn gọi được, chỉ là tiếp tục chịu cài đặt quyền.

```yaml
allowed-tools: Read, Grep, Glob, Bash, Agent, AskUserQuestion
```

Khi cần thu hẹp quyền, dùng định dạng permission rule chính thức, và xác nhận tên đăng ký thật trước:

```yaml
allowed-tools: Read, Grep, Glob, Bash(python -X utf8 *), Agent
```

Đừng viết quy tắc kiểu đoán mò khi chưa xác minh, ví dụ `Agent(webnovel-writer:context-agent)`. Tên đăng ký thật của plugin scoped agent phải rà lại ở Phase 0.

`tools` của Agent là allowlist; bỏ trống thì kế thừa công cụ của phiên chính, không hợp làm mặc định cho agent sản xuất. Agent sản xuất liệt kê bộ công cụ tối thiểu theo trách nhiệm, chứ không dùng một mẫu cố định:

```yaml
# research chỉ đọc, hoặc review chỉ trả JSON để quy trình chính ghi ra đĩa
tools: Read, Grep, Glob, Bash

# khi cần ghi tmp JSON artifact hoặc reviewer raw JSON ra đĩa
tools: Read, Grep, Bash, Write
```

Nếu agent cần nạp trước Skill thì dùng trường `skills:`; đừng coi `Skill` như "nạp trước reference" mà viết vào `tools`. Chỉ khi thật sự muốn subagent gọi Skills khác lúc chạy mới giữ `Skill` trong `tools`, và ghi lại lý do:

```yaml
skills:
  - api-conventions
```

#### 4.4.2 Cách viết lời gọi Agent trong nội dung

Đừng viết thành hàm giả:

```text
Agent(
  subagent_type: "...",
  prompt: "..."
)
```

Nên viết thành chỉ thị nhiệm vụ:

```text
Use the Agent tool to run `webnovel-writer:context-agent`.

Task:
- chapter={chapter_num}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- Return a five-part writing brief.
- If context is insufficient, return a blocker.
```

Như vậy vẫn giữ lằn ranh đỏ "bắt buộc dùng công cụ Agent", mà không viết cứng tool-call schema nội bộ của Claude Code vào văn bản Skill.

#### 4.4.3 Bảng dùng công cụ

| Công cụ | Công dụng mặc định | Thực hành tốt nhất |
|---|---|---|
| `Read` | Đọc nội dung tệp | Truyền đường dẫn tuyệt đối; tệp dài ưu tiên đọc theo vùng bằng offset/limit; dùng `Grep` định vị neo trước; đừng để quy trình chính đọc toàn văn reference lớn |
| `Grep` | Tìm văn bản và định vị neo tiêu đề | Dùng đầu ra content để lấy đường dẫn tệp và số dòng; dùng glob/type thu hẹp phạm vi; đừng coi `Grep -n` là API công cụ |
| `Glob` | Tìm tệp | Dùng pattern hẹp; quá nhiều kết quả thì thu hẹp tiếp; đừng dùng shell liệt kê thay cho việc tìm tệp đơn giản |
| `Bash` | Chạy lệnh shell đa nền tảng và script runtime | Mỗi lần gọi là một tiến trình riêng, biến môi trường không giữ qua các lần gọi; nhóm lệnh phụ thuộc cùng biến môi trường đặt chung một lần gọi, hoặc mỗi lần phân giải lại biến; ưu tiên gọi runtime như `webnovel.py`, không dùng script tạm thay lệnh đã có |
| `PowerShell` | Dự phòng riêng cho Windows | Không phải quy trình mặc định; không chủ động viết `shell: powershell` trong Skill / hook của plugin; chỉ dùng khi Bash / công cụ có sẵn không đáp ứng được và nhiệm vụ rõ ràng chỉ dành cho Windows, kèm ghi rủi ro tương thích |
| `Agent` | Gọi subagent | Quy trình chính điều phối subagent; nội dung dùng cách viết "Use the Agent tool to run ... / Task ..."; subagent chỉ trả kết quả cuối, quy trình chính không được dựa vào đầu ra công cụ trung gian của nó |
| `Skill` | Gọi Skill dùng lại được | Phiên chính gọi khi cần; nạp trước cho subagent dùng `skills`, gọi lúc chạy mới cần `tools: Skill`; tránh lạm dụng nạp trước để subagent thấy tài liệu dài; `Skill(...)` trong `allowed-tools` là permission rule, không phải mẫu lời gọi trong nội dung |
| `AskUserQuestion` | Người dùng phân xử và xác nhận bất đồng then chốt | Chỉ dùng khi cần người dùng chọn như bị chặn, phân xử cốt truyện, xác nhận khởi tạo; không đưa vào thiết kế subagent |
| `Write` / `Edit` | LLM ghi tệp trực tiếp | Ưu tiên để runtime ghi trạng thái có cấu trúc và projection; khi thật sự cần LLM viết markdown, nêu rõ tệp đích và phạm vi sửa tối thiểu trước; nếu prompt yêu cầu subagent lưu tmp JSON thì frontmatter phải cấp `Write`, không thì đổi thành "subagent trả JSON, quy trình chính ghi" |
| `WebSearch` / `WebFetch` | Tìm thông tin bên ngoài | Chỉ dùng khi người dùng hỏi xu hướng thị trường, hướng gió nền tảng hoặc tư liệu nhạy thời gian; search trước rồi fetch để xác định nguồn; không ghi thông tin bên ngoài chưa được người dùng xác nhận vào canon |

### 4.5 Ma trận quyền ghi

Đợt rút gọn này không thể chỉ viết "tạo ra tệp nào đó", phải viết rõ bên ghi duy nhất. Ma trận mặc định như sau; về sau sửa bất kỳ Skill / Agent nào đều phải kiểm tra lại bảng này.

| Sản phẩm / đường dẫn | Bên ghi duy nhất | Trách nhiệm tầng khác |
|---|---|---|
| Thư mục dự án mới, `.webnovel/` cơ bản, khung bộ thiết lập | `webnovel.py init` | Skill init chỉ thu thập, xác nhận, gọi runtime |
| `.webnovel/idea_bank.json`, bản vá khởi tạo của `Dàn-ý/Tổng-cương.md` | Quy trình chính init | deconstruction-agent không ghi canon; runtime chỉ kiểm tra |
| `.story-system/MASTER_SETTING.json`, runtime contracts cấp quyển / chương | `story-system --persist` | Skill / Agent không viết tay JSON hợp đồng |
| `Chính-văn/Chương-{chapter}-*.md` | Quy trình chính write Step 2 / Step 4 | context-agent chỉ trả phiếu nhiệm vụ; reviewer/data-agent không sửa chính văn |
| `.webnovel/tmp/review_results.json` | Mặc định quy trình chính write/review ghi JSON do reviewer trả về | reviewer chỉ trả JSON nghiêm ngặt; nếu đổi sang reviewer ghi thì phải cấp `Write` và bỏ thao tác ghi của quy trình chính |
| `.webnovel/tmp/review_metrics.json`, báo cáo thẩm định, bảng `review_metrics` | `review-pipeline --save-metrics` | Quy trình chính chỉ gọi; reviewer không ghi metrics / report |
| `.webnovel/tmp/fulfillment_result.json`, `disambiguation_result.json`, `extraction_result.json` | data-agent | Quy trình chính chỉ kiểm tra tồn tại và schema; không viết lại artifact |
| accepted commit, projection, `.webnovel/state.json`, index, summaries, memory, vectors | `chapter-commit` / `projections retry` | data-agent không ghi thẳng; quy trình chính không viết tay read-model |
| Sản phẩm sao lưu | `backup --project-root "${PROJECT_ROOT}"` | Quy trình chính chỉ gọi và kiểm tra kết quả |

Quy ước nghiệm thu:

- Mỗi sản phẩm phải trả lời được "ai ghi, ai không được ghi, lỗi thì ai chạy bù".
- Cùng một sản phẩm mà có hai bên ghi thì xóa tới khi chỉ còn bên ghi mặc định.
- Nếu một agent được yêu cầu ghi tệp, `tools` trong frontmatter phải có `Write`; không thì agent đó chỉ được trả nội dung, quy trình chính ghi.
- Trước mỗi lần `chapter-commit`, dùng `git diff --name-status` kiểm tra cuối bề mặt thay đổi git nhìn thấy, chỉ đọc, không stage, không commit; thay đổi bên trong cơ sở dữ liệu xác nhận bằng runtime / truy vấn SQLite chỉ đọc.

---

## 5. Lằn ranh đỏ không được xóa và nội dung có thể hạ xuống

Mục này không liệt kê từng trường "phải giữ" nữa. Việc giữ hay bỏ trường, ví dụ, chi tiết thu thập giao cho tiêu chí ở mục 4; mục này chỉ chốt hai việc: phạm vi đối tượng có thể hạ xuống, và **lằn ranh đỏ xuyên tầng tuyệt đối không được xóa**.

### 5.1 Có thể hạ xuống / nén / đổi sang đọc khi cần (ví dụ, không đầy đủ, cắt theo tiêu chí mục 4)

- Quy trình tra cứu và lời giải thích suy luận bên trong subagent.
- Giải thích các chiều của reviewer, lời tự sự (ReAct) và ví dụ dài.
- Chi tiết payload đầy đủ của data artifact (chuyển về tệp data-agent, không lặp trong Skill chính).
- Trường thu thập chi tiết, danh sách thể loại, kho phản khuôn sáo của init.
- Quy tắc chi tiết và ví dụ CBN / CPN / CEN của plan.
- Checklist polish dài.
- Các reference lớn đọc toàn văn kiểu `always` liệt kê ở mục 6 (đổi sang đọc theo vùng / đọc bằng tìm kiếm / tách thành mục).

### 5.2 Lằn ranh đỏ xuyên tầng không được xóa (liệt kê đầy đủ, do test hành vi ở mục 12 canh giữ)

Đây là lằn ranh đỏ nghiệp vụ xuyên Skill / Agent / Runtime, mọi đợt rút gọn đều không được xóa, và phải có khẳng định mức hành vi / hợp đồng tương ứng (mục 12). Chia hai loại theo việc "có làm xanh được trước khi rút gọn ở Phase 0 không":

**A. Canh giữ hiện trạng (hành vi đã hiện thực, Phase 0 bổ sung / tăng cường khẳng định là xanh)**

- Bảo vệ thư mục gốc dự án, làm sạch tên thư mục init, không ghi canon trước khi người dùng xác nhận.
- `placeholder-scan` có mặt ở các nút then chốt của plan / write.
- Phân giải `CHAPTER_GOAL` thật, cấm query giữ chỗ.
- Làm mới cấp chương bằng `story-system --persist --emit-runtime-contracts`.
- Ba cửa `write-gate` prewrite / precommit / postcommit, không được đảo thứ tự.
- Phải dùng công cụ `Agent` gọi subagent tường minh, quy trình chính không được nói miệng thay.
- JSON gốc của reviewer ghi vào kho qua `review-pipeline --save-metrics`.
- data-agent tạo ba artifacts; trường của artifact do runtime validator canh, không dựa vào câu chữ Skill chính.
- `chapter-commit` là cửa nộp dữ kiện duy nhất, dẫn động projection.
- Kiểm chứng năm projection ở postcommit; lỗi chỉ `projections retry`, không quay lui bước viết.
- `backup --project-root "${PROJECT_ROOT}"`, cấm `git add .` trần.
- Bảng tiết tấu, dòng thời gian, nút dàn ý chương, ghi ngược thiết lập, ghi ngược tổng cương có cấu trúc, cập nhật trạng thái của plan.

**B. Hợp đồng mới của đợt này (hiện chưa có hiện thực và khẳng định, xanh dần theo Phase tương ứng; Phase 0 chỉ viết khẳng định và đánh dấu chờ hiện thực)**

- Ma trận quyền ghi phải đúng: kết quả reviewer, data artifacts, review metrics, commit/projection/read-model mỗi thứ có một bên ghi duy nhất, không ghi trùng, không bỏ sót; gồm cả việc `tools` của agent khớp với trách nhiệm ghi ra đĩa (reviewer không được cấp `Write`, chỉ trả JSON; data-agent được cấp `Write`, ghi ba artifact). (Đưa vào ở 4.5; xanh sau khi Phase 1–3 căn chỉnh prompt / frontmatter)
- Trước mỗi lần `chapter-commit` phải chạy kiểm tra bề mặt thay đổi `git diff` chỉ đọc; không được có thay đổi ở thư mục plugin, chương khác, dự án truyện khác hay tệp trạng thái chưa được phép; thay đổi bên trong cơ sở dữ liệu xác nhận riêng bằng runtime / truy vấn SQLite chỉ đọc. (Skill write hiện chưa có bước này; xanh sau khi Phase 1 thêm vào)

> Các mục cấp trường (như tên trường cụ thể `planned_nodes`) **không nằm trong danh sách này** — tiêu chí một đưa chúng về agent sản xuất và runtime schema, do test mức hợp đồng ở mục 12 canh giữ, không còn là lằn ranh đỏ câu chữ của Skill chính.

---

## 6. Phạm vi sửa đổi

### 6.1 Tệp trọng điểm

| Loại | Tệp |
|---|---|
| Skill viết chương | `webnovel-writer/skills/webnovel-write/SKILL.md` |
| Agent trước khi viết | `webnovel-writer/agents/context-agent.md` |
| Agent dữ liệu | `webnovel-writer/agents/data-agent.md` |
| Agent thẩm định | `webnovel-writer/agents/reviewer.md` |
| Agent phân tích sách | `webnovel-writer/agents/deconstruction-agent.md` |
| Skill khởi tạo | `webnovel-writer/skills/webnovel-init/SKILL.md` |
| Skill quy hoạch | `webnovel-writer/skills/webnovel-plan/SKILL.md` |
| Skill thẩm định | `webnovel-writer/skills/webnovel-review/SKILL.md` |
| Skill truy vấn | `webnovel-writer/skills/webnovel-query/SKILL.md` |
| Skill gọn nhẹ | `webnovel-learn`, `webnovel-dashboard`, `webnovel-doctor` |

### 6.2 Tối ưu references và cách đọc

references là mặt token bị đánh giá thấp ở đợt này: `references/` tầng trên cùng cộng với `references/` của từng Skill có hơn 60 tệp. Tối ưu không dựa vào thêm mới, mà dựa vào ba việc — lấy bản đồ nạp hiện có làm mốc, định cách đọc cho từng thao tác đọc, dọn tệp chết đã chuyển đi.

#### 6.2.1 Mốc: reference-loading-map

`references/index/reference-loading-map.md` đã đăng ký reference thật sự được tiêu dùng ở mỗi step của mỗi Skill, và đã chia ba loại:

- **md được Read trực tiếp** (nạp cả tệp) — vấn đề tập trung ở đây.
- `reference_search.py` tìm trong CSV (trả mục theo `--table --query --genre`) — đã là hình mẫu "đọc theo trường".
- `story-system` tiêu dùng CSV gián tiếp — đã theo nhu cầu.

Tuyến CSV đã làm đúng, đợt này **không làm lại tầng tìm kiếm**; chỉ trị "md Read trực tiếp nạp toàn văn", và đăng ký cách đọc vào loading-map, nâng nó từ "đọc những tệp nào" thành "đọc những tệp này thế nào".

#### 6.2.2 Hồng tâm token: các md lớn đọc toàn văn kiểu `always` (số dòng đã đo thật, cách đọc đã đối chiếu cấu trúc)

Dưới đây là các tệp lớn "Read trực tiếp và always / kích hoạt thường xuyên", là chi phí thường trú mà init / plan / write lần chạy nào cũng phải nuốt. Số dòng đo bằng script đọc từng dòng, "đọc đoạn nào" đã đối chiếu với cấu trúc tiêu đề của từng tệp, có thể làm theo ngay:

| Tệp | Số dòng | Ai đọc toàn văn | Đọc đoạn nào (thay vì toàn văn) |
|---|---|---|---|
| `references/genre-profiles.md` | 696 | init + plan đều always | **Một** đoạn thể loại `### 2.x` của genre hiện tại (13 thể loại, mỗi thể loại khoảng 44 dòng, khi cần thì thêm "I. Giải thích các trường Profile"); một truyện chỉ dùng 1 thể loại → tiết kiệm khoảng 90% |
| `skills/webnovel-init/references/creativity/selling-points.md` | 687 | init Step5 always | Lấy "## 9. Mẫu định vị điểm bán cốt lõi" làm khung, khi cần thì thêm "### 1.3 Công thức vàng cho điểm bán cốt lõi" và "## 7. Danh sách kiểm tra thực chiến" |
| `references/reading-power-taxonomy.md` | 361 | plan Step7 | Đọc đoạn loại theo nhu cầu phân tích: "## I. Phân loại móc câu" / "## II. Mẫu điểm sảng" / "## III. Thỏa mãn tức thời / Vi trả thưởng" |
| `skills/webnovel-plan/references/outlining/chapter-planning.md` | 322 | plan Step7 | "## 10. Quy chuẩn nút cấu trúc (CBN/CPNs/CEN)" ở cuối tệp (+ "## 7. Mẫu lập kế hoạch chương" khi cần mẫu) |
| `skills/webnovel-init/references/creativity/creativity-constraints.md` | 327 | init Step5 always | Hiện điểm số chỉ lấy "### 8.1 Chấm điểm 5 chiều" (khoảng 10 dòng); thu thập sáng tạo đọc "I Schema / VI Ràng buộc cứng / VIII Chấm điểm" |
| `skills/webnovel-write/references/polish-guide.md` | 351 | write Step4 always | Theo "## 2. Thứ tự thực hiện (bắt buộc theo thứ tự)", đoạn kho từ "Phase 1 bổ sung: Quy chuẩn Anti-AI" lấy theo vùng riêng; **không được tách thành mục đưa vào CSV (ranh giới cứng của csv/README)** |
| `references/shared/cool-points-guide.md` | 313 | plan / review kích hoạt | Đoạn chiều điểm sảng cần dùng; thích ứng thể loại lấy thể loại tương ứng trong "## IX. Tương thích thể loại" |

Tệp ngắn (như `references/shared/strand-weave-pattern.md` 111 dòng) vẫn đọc toàn văn, không động vào.

> Thao tác chuẩn khi đọc theo vùng: dùng đầu ra content của `Grep` có sẵn khớp `^#{2,4} ` để lấy số dòng neo tiêu đề, rồi dùng `Read` offset/limit lấy đoạn đích. Các neo trong bảng trên (gồm "8.1 Chấm điểm 5 chiều", "Quy chuẩn nút cấu trúc") đã xác minh là có thật, định vị được ngay.
> Lưu ý: số dòng thống kê bằng đường ống shell trước đó thấp hơn thực tế một cách hệ thống, bảng này đã đổi sang đo bằng script đọc từng dòng; các references khác khi đưa vào tài liệu cũng lấy số đo thật.

#### 6.2.3 Dọn reference chết (trước khi xử lý phải xác minh CSV đã bao phủ)

Việc chuyển `skills/webnovel-write/references/writing/*.md → CSV` ghi trong `reference-gap-register.md` đã xong một phần: mục "Hiện không gọi trực tiếp" của loading-map xác nhận `combat-scenes`, `dialogue-writing`, `emotion-psychology`, `scene-description`, `desire-description`, `genre-hook-payoff-library`, v.v. không còn bị Read trực tiếp (CSV đảm nhận việc kích hoạt), nhưng tệp vẫn còn, tổng khoảng 1400 dòng nội dung chết. Các bước xử lý:

1. Với mỗi md ứng viên, xác minh trước xem `Cách-viết-cảnh.csv` / `Kỹ-thuật-viết.csv` có thật sự bao phủ nội dung không — không xóa mù.
2. Đã bao phủ: xóa, hoặc giữ làm vỏ rỗng trỏ tới CSV.
3. Chưa bao phủ: bổ sung thủ công mục còn thiếu vào CSV trước (theo quy tắc chuyển tay của `csv/README.md`), rồi mới xử lý md.

#### 6.2.4 Sửa các "ứng viên thêm mới" đã lỗi thời

Các ứng viên liệt kê ở mục 6.2 của v2 đã lệch hiện trạng, đánh giá lại theo hiện trạng:

| Ứng viên v2 | Hiện trạng | Xử lý |
|---|---|---|
| `blocking-override-guidelines.md` | Đã có và đặt đúng chỗ (gap-register 2026-04-16) | Bỏ ứng viên, đổi thành "dùng tiếp bản hiện có" |
| `chapter-node-rules.md` | Trùng với "Quy chuẩn nút cấu trúc" của `skills/webnovel-plan/references/outlining/chapter-planning.md` hiện có | Không tạo mới, đọc theo vùng mục đó |
| `init-flow.md` | Trùng với `skills/webnovel-init/references/init-collection-schema.md` hiện có | Không tạo mới, dùng tiếp và đổi sang đọc theo vùng |
| `subagent-contracts.md` | Xung đột tiêu chí một (hình dạng hợp đồng ở Skill chính, schema ở agent sản xuất) | Không tạo mới |
| `polish-checklist.md` | Có thể làm bản tóm tắt checklist ngắn của `polish-guide.md` | Đợt này mặc định không tạo; nếu thật sự cần thì chỉ làm danh mục ngắn trong Skill hoặc chỉ mục đọc theo vùng, không chuyển vào CSV |

Nguyên tắc không đổi: không gượng thêm reference vì "cấu trúc ba đoạn"; ưu tiên đổi cách đọc và dọn tệp chết, thay vì thêm tệp.

---

## 7. Phase 0: Thống kê mốc nền, rà cách đọc và test lằn ranh đỏ

### 7.1 Mục tiêu

Xác nhận trước văn bản nào nên giữ, hạ xuống, xóa, đổi cách đọc, và đưa lằn ranh đỏ xuyên tầng thành test hành vi trước, tạo mốc nền xanh trước khi rút gọn.

### 7.2 Việc cần làm

1. Thống kê khối lượng của 8 Skill, 4 Agent và references; references dùng thẳng reference-loading-map + bảng số dòng (xem mục 6), không làm lại từ đầu.
2. Với mỗi tệp, đánh dấu nơi thuộc về theo tiêu chí mục 4: agent chính (hình dạng hợp đồng) / subagent / runtime / hạ xuống references / đổi cách đọc / lằn ranh đỏ mục 3.
3. **Mốc token (tham khảo về hướng, không phải chỉ tiêu cứng)**: có thể ước lượng token gần đúng của "ngữ cảnh agent chính thật sự nạp" khi mạch chính webnovel-write viết một chương mặc định (Skill chính + nội dung nhúng + reference đọc toàn văn), chỉ để xét hướng rút gọn, không làm ngưỡng đạt / trượt.
4. **Rà cách đọc**: đối chiếu mục "md được Read trực tiếp" của loading-map, đánh dấu từng mục toàn văn / theo vùng / tìm kiếm / không đọc (ưu tiên hồng tâm ở 6.2.2).
5. **Bổ sung test lằn ranh đỏ trước rồi mới rút gọn (phân biệt loại A / B ở 5.2)**: loại A (canh giữ hiện trạng) hiện chỉ có khẳng định mức câu chữ hoặc chưa có khẳng định thì bổ sung thành khẳng định mức hành vi / hợp đồng (mục 12) và cho xanh trước khi sửa; loại B (hợp đồng mới của đợt này: ma trận quyền ghi, `tools` của agent khớp trách nhiệm ghi, kiểm tra `git diff` chỉ đọc trước khi commit) hiện chưa hiện thực, Phase 0 chỉ viết sẵn khẳng định và đánh dấu rõ là chờ hiện thực (pytest `xfail` / `skip`, hoặc ghi pending trong eval), chuyển thành chính thức khi Phase tương ứng hoàn thành, không yêu cầu Phase 0 đạt.
6. **Xác nhận năng lực công cụ (cố định kết luận chính thức + rà lại plugin này)**: ghi lại phiên bản Claude Code, URL / ngày của tài liệu chính thức, tóm tắt công cụ của phiên Claude Code đang chạy, tên agent / skill plugin thật sự đăng ký. Công cụ có sẵn (`Read` offset/limit, `Grep`, `Glob`, `Agent`, `Skill`, `AskUserQuestion`, `Write`, `Edit`) và Bash thiết kế theo hành vi chính thức; PowerShell không vào quy trình mặc định, chỉ ghi có dùng được không, có bật PowerShell tool không, và ranh giới dự phòng riêng cho Windows; ghi kết luận chính thức ra đĩa: subagent không spawn được subagent, `Agent` / `AskUserQuestion` không thiết kế làm công cụ subagent, `tools` / `disallowedTools` khống chế ranh giới công cụ của subagent, trường `skills` nạp trước được toàn bộ Skill, `allowed-tools` của Skill là phê duyệt trước chứ không phải giới hạn; rà lại tên đăng ký thật, frontmatter và `allowed-tools` của plugin có đúng plugin-dev trên máy không.
7. Chạy kiểm chứng mốc nền:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov
python -X utf8 webnovel-writer/scripts/run_behavior_evals.py --format json
python -X utf8 webnovel-writer/scripts/validate_plugin_package.py --format json
```

### 7.3 Nghiệm thu

- Có danh sách "giữ / hạ xuống / xóa / cách đọc" cho từng Skill / Agent / reference, **ghi ra đĩa thành tệp theo dõi được**, không chỉ là kết luận bằng miệng.
- (Tùy chọn) Mốc token đã ghi làm tham khảo về hướng; token không phải chỉ tiêu cứng, thiếu số này không chặn nghiệm thu.
- Lằn ranh đỏ ở 5.2 đều có khẳng định mức hành vi / hợp đồng: loại A (canh giữ hiện trạng) đạt hết; loại B (hợp đồng mới của đợt này) đã viết khẳng định và đánh dấu chờ hiện thực, không yêu cầu Phase 0 đạt.
- Ma trận quyền ghi được ghi ra đĩa thành tệp theo dõi được; khẳng định bắt buộc của nó thuộc loại B ở 5.2, Phase 0 viết sẵn chờ hiện thực, khi Phase tương ứng hoàn thành thì prompt integrity / behavior eval kiểm tra đạt.
- Các lệnh kiểm chứng hiện tại đạt.

---

## 8. Phase 1: Rút gọn `webnovel-write`

### 8.1 Mục tiêu

Để Skill viết chương đi từ "bài hướng dẫn chi tiết" thành "hợp đồng điều phối", nhưng giữ trọn mạch viết chương.

### 8.2 Bắt buộc giữ

- Chế độ: mặc định / `--fast` / `--minimal`.
- Chuẩn bị: `preflight`, `where`, `placeholder-scan`, `CHAPTER_GOAL` thật, làm mới hợp đồng `story-system`, `write-gate prewrite`.
- Ba lời gọi Agent: `context-agent`, `reviewer`, `data-agent`.
- Phác thảo chỉ ăn phiếu nhiệm vụ viết năm đoạn.
- JSON gốc của reviewer + `review-pipeline --save-metrics`.
- blocking issue chỉ sửa điểm hoặc người dùng phân xử, không giả là đã đạt.
- Thứ tự trau chuốt và kiểm tra anti-AI cuối.
- Ba artifacts của data-agent.
- `write-gate precommit`。
- `chapter-commit`。
- `write-gate postcommit`。
- `projections retry`。
- `backup --project-root "${PROJECT_ROOT}"`。
- Tiêu chuẩn thành công và khôi phục khi lỗi.

### 8.3 Có thể nén

- context-agent tra ngữ cảnh thế nào.
- reviewer thẩm định từng chiều thế nào.
- payload schema đầy đủ của data-agent.
- Bài hướng dẫn trau chuốt dài và ví dụ lớn.

### 8.4 Hình thái đích của lời gọi Agent

context-agent：

```text
Use the Agent tool to run `webnovel-writer:context-agent`.

Task:
- chapter={chapter_num}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- storage_path=${PROJECT_ROOT}/.webnovel
- state_file=${PROJECT_ROOT}/.webnovel/state.json (projection/read-model, chỉ đọc tương thích)
- Research trước, rồi in phiếu nhiệm vụ viết năm đoạn theo thứ tự Ràng buộc cứng của chương -> CBN/CPNs/CEN -> Vùng cấm của chương -> Chỉ dẫn văn phong -> Tham khảo bổ sung dynamic_context.
- Thiếu ngữ cảnh thì trả về blocker.
```

reviewer：

```text
Use the Agent tool to run `webnovel-writer:reviewer`.

Task:
- chapter={chapter_num}
- chapter_file=${CHAPTER_FILE}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- Return strict raw JSON only; do not write files.
- Main flow writes the returned JSON to ${PROJECT_ROOT}/.webnovel/tmp/review_results.json.
- Không chấm điểm, không tổng kết bằng miệng.
```

data-agent：

```text
Use the Agent tool to run `webnovel-writer:data-agent`.

Task:
- chapter={chapter_num}
- chapter_file=${CHAPTER_FILE}
- project_root=${PROJECT_ROOT}
- scripts_dir=${SCRIPTS_DIR}
- output_dir=${PROJECT_ROOT}/.webnovel/tmp
- Tạo fulfillment_result.json, disambiguation_result.json, extraction_result.json.
- Không ghi thẳng state/index/summaries/memory/vectors/projection.
```

Trách nhiệm ghi ra đĩa phải khớp với frontmatter của agent: kế hoạch này mặc định reviewer không được cấp `Write`, chỉ trả JSON, quy trình chính ghi `review_results.json`; data-agent được cấp `Write`, ghi thẳng ba artifact. Nếu sau này điều chỉnh thì phải sửa đồng thời mẫu, frontmatter, prompt integrity, bảo đảm mỗi sản phẩm chỉ có một bên ghi.

### 8.5 Kiểm soát rủi ro

- `write-gate precommit` và `artifact_validator` chốt chặn schema.
- behavior eval kiểm tra ba cửa, ba loại artifacts, kiểm tra bề mặt thay đổi git diff trước khi commit, chapter-commit, postcommit, backup.
- prompt integrity kiểm tra cấm `git add .` trần, cấm quy trình chính nói miệng thay subagent, ma trận quyền ghi khớp `tools` của agent.

---

## 9. Phase 2: Rút gọn 4 Agent

### 9.1 `context-agent`

Mục tiêu: trở thành bộ nén ngữ cảnh, cho ra `chapter_task_brief` ổn định.

Bắt buộc giữ:

- `memory-contract load-context`。
- `query-entity`, `query-rules`, `get-timeline` tra khi cần.
- Nội dung đã có trong load-context thì không tra lại.
- Hợp đồng `.story-system/` ưu tiên, `state.json` chỉ đọc tương thích.
- `chapter_directive.goal` / mục tiêu thật trong dàn ý chương ưu tiên, `dynamic_context` chỉ làm tham khảo cách viết.
- Phiếu nhiệm vụ năm đoạn: lời ủy thác mở đầu, câu chuyện của chương này, nhân vật của chương này, viết sao cho thuận hơn, dừng ở đâu.
- Kiểm tra lằn ranh đỏ và blocker khi thiếu ngữ cảnh.

Có thể xóa hoặc nén:

- Ví dụ dài.
- Lời giải thích suy luận quá chi tiết.
- Giải nghĩa thuật ngữ không cần thiết.

### 9.2 `data-agent`

Mục tiêu: chỉ trích xuất dữ kiện và tạo artifacts.

Bắt buộc giữ:

- Đọc chính văn, chỉ mục thực thể và biệt danh.
- Ba tên tệp artifact.
- `planned_nodes`, `covered_nodes`, `missed_nodes`, `extra_nodes` ở tầng trên cùng của `fulfillment_result.json`.
- `pending` ở tầng trên cùng của `disambiguation_result.json`.
- `accepted_events`, `state_deltas`, `entity_deltas`, `entities_appeared`, `scenes`, `summary_text` ở tầng trên cùng của `extraction_result.json`.
- Trường tối thiểu của mục con `accepted_events`: `event_id`, `chapter`, `event_type`, `subject`, `payload`.
- Tên trường của `state_deltas`: `field`, `old`, `new`.
- Tên trường của `entity_deltas`: `entity_type`.
- Cấm ghi thẳng state / index / summaries / memory / vectors / projection.

Có thể xóa hoặc nén:

- Lời giải thích dài về payload đầy đủ của từng event_type.
- Ví dụ JSON dài.
- Giải thích chi tiết việc tương thích tên trường cũ.

### 9.3 `reviewer`

Mục tiêu: chỉ thẩm định dữ kiện kiểm chứng được.

Bắt buộc giữ:

- Năm chiều: setting, timeline, continuity, character, logic.
- Chiều nào cũng có `dimension_results`, không có vấn đề cũng ghi `pass`.
- Mỗi issue có evidence và fix_hint.
- Không chấm điểm, không bình văn, không đề nghị thêm cốt truyện, không để lộ dàn ý chưa xảy ra.
- Xuất JSON nghiêm ngặt.

Bắt buộc xóa hoặc viết lại:

- Cách nói kiểu "chuỗi tư duy / ReAct".
- Bài hướng dẫn thẩm định quá dài.

### 9.4 `deconstruction-agent`

Mục tiêu: tách mô thức chuyển giao được của sách tham khảo, không làm bẩn canon truyện mới.

Bắt buộc giữ:

- Định tuyến quick / deep / auto.
- Khi chỉ có tên sách/nền tảng mà không có văn bản, không được dựa vào trí nhớ bịa ra ba chương vàng, nhân vật, thiết lập, cốt truyện.
- Không ghi tệp nào.
- Không tạo canon truyện mới.
- Xuất JSON `init_reference_research`.
- `quality`、`resume_state`、`do_not_copy`、`canon_contamination_warnings`。
- Chế độ nhanh, chế độ sâu, điểm cốt truyện, cửa chất lượng, quy tắc chuyển hóa trừu tượng.

Có thể nén:

- Bảng cửa chất lượng dài.
- Chi tiết schema quá dài.
- Lời giải thích dài theo giai đoạn của phân tích sâu.

---

## 10. Phase 3: Rút gọn Skills init / plan / review

### 10.1 `webnovel-init`

Skill có thể ngắn hơn, nhưng phải giữ trọn chuỗi ở mục 3.2.

Hướng nén:

- Trường thu thập chi tiết giữ trong `skills/webnovel-init/references/init-collection-schema.md` hiện có, đọc theo vùng; không tạo init-flow.md (xem 6.2.4).
- Danh sách thể loại chỉ giữ tập canonical và vài ví dụ.
- Bảng tham số CLI dài có thể gọn lại thành "tham số lấy từ đối tượng thu thập", nhưng phải giữ việc có chạy init.
- Quy tắc chi tiết ràng buộc sáng tạo, kho phản khuôn sáo, hướng dẫn thiết kế thế giới quan đọc khi cần.

Không được xóa:

- Step 1.5 hỏi nguồn cảm hứng.
- Ranh giới gọi deconstruction-agent.
- Không ghi canon trước khi người dùng xác nhận.
- Làm sạch và xác nhận project root.
- `idea_bank.json`。
- patch tổng cương.
- Tạo MASTER_SETTING sau init.
- Kiểm chứng và quay lui tối thiểu.

### 10.2 `webnovel-plan`

Skill có thể ngắn hơn, nhưng phải giữ trọn chuỗi ở mục 3.3.

Hướng nén:

- Quy tắc chi tiết CBN / CPN / CEN giữ ở "Quy chuẩn nút cấu trúc" của `skills/webnovel-plan/references/outlining/chapter-planning.md` hiện có, đọc theo vùng mục đó; không tạo chapter-node-rules.md (xem 6.2.4).
- Bảng reference dài có thể đổi thành "đọc theo kích hoạt của giai đoạn".
- Ví dụ nút có cấu trúc hạ xuống.

Không được xóa:

- placeholder-scan。
- Đọc trạng thái xuyên quyển.
- Bổ sung mốc nền thiết lập.
- Bảng tiết tấu quyển.
- Dòng thời gian quyển.
- Dàn ý quyển.
- Dàn ý chương theo lô.
- Ghi ngược thiết lập.
- `Dàn-ý/Quyển-{volume_id}-Ghi-ngược-tổng-cương.json` tường minh.
- `master-outline-sync`。
- `update-state`。
- Làm mới hợp đồng Story System bằng `CHAPTER_GOAL` thật.

### 10.3 `webnovel-review`

Skill có thể ngắn hơn, nhưng phải giữ trọn chuỗi ở mục 3.5.

Hướng nén:

- Phương pháp thẩm định để cho reviewer.
- Quá trình tra bằng chứng không trình bày trong Skill.

Không được xóa:

- Thiếu hợp đồng thì bổ sung `story-system`.
- Lời gọi reviewer Agent.
- `review-pipeline --save-metrics`。
- `update-state --add-review`。
- Người dùng phân xử blocking.

---

## 11. Phase 4: Rút gọn các Skill nhẹ

### 11.1 `webnovel-query`

Mục tiêu: truy vấn thì phân loại trước, rồi dùng công cụ hẹp nhất.

Giữ:

- Chỉ đọc.
- Bảo vệ thư mục gốc dự án.
- Thứ tự ưu tiên `.story-system` -> latest accepted commit -> memory-contract -> projection fallback.
- Lời giải thích khi hạ cấp.

Tối ưu:

- Không mặc định chạy toàn bộ `memory-contract load-context`; gọi công cụ hẹp nhất theo loại truy vấn.
- Trạng thái nhân vật dùng `knowledge query-entity-state`.
- Quan hệ dùng `knowledge query-relationships`.
- Quy tắc dùng `memory-contract query-rules`.
- Phục bút dùng truy vấn open-loop.

### 11.2 `webnovel-learn`

Mục tiêu: giữ tối giản.

Giữ:

- Bảo vệ thư mục gốc dự án.
- Đọc số chương hiện tại.
- `project-memory add-pattern`。
- Không viết tay JSON.

### 11.3 `webnovel-dashboard`

Mục tiêu: giữ là bảng chỉ đọc.

Giữ:

- Ranh giới chỉ đọc.
- `story-runtime/health`。
- Phân giải thư mục gốc dự án.
- Kiểm tra frontend dist.

Có thể điều chỉnh:

- Không mặc định cài phụ thuộc; thiếu thì nhắc lệnh.
- Trước khi khởi động có thể chạy kiểm tra nhẹ.

### 11.4 `webnovel-doctor`

Mục tiêu: giữ là chẩn đoán chỉ đọc.

Giữ:

- `project-status` chạy trước.
- `doctor` kiểm tra theo giai đoạn.
- Không sửa, không cài, không khởi động dashboard.

Có thể điều chỉnh:

- description trong frontmatter đổi thành câu mô tả kích hoạt ngắn gọn.

---

## 12. Phase 5: Kiểm thử và kiểm chứng hành vi

### 12.1 Tệp sửa đổi

- `webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py`
- `webnovel-writer/evals/fixtures/behavior/fast.json`
- Thêm khẳng định mức hành vi / hợp đồng; xóa hoặc chuyển khẳng định mức câu chữ lỗi thời (xem 12.2).

### 12.2 Nguyên tắc nghiệm thu: mức hành vi / hợp đồng, không neo câu chữ

Nguyên tắc chung: khẳng định "làm có đúng không", không khẳng định "trong văn bản có chuỗi nào đó không". `commit_projection_runtime` của `fast.json` (chạy thật commit → projection và khẳng định trạng thái) là hình mẫu; `assert "chuỗi" in text` là hình thức cần cho nghỉ dần.

#### Hành vi bắt buộc giữ (canh bằng khẳng định hành vi / hợp đồng, không neo câu chữ cụ thể)

- Mạch viết chương: ba cửa (prewrite / precommit / postcommit) chạy đúng thứ tự; reviewer một lượt; blocking chỉ sửa điểm hoặc người dùng phân xử; ba artifacts của data-agent; sau `write-gate precommit` và trước `chapter-commit` chạy kiểm tra bề mặt thay đổi `git diff` chỉ đọc; ngữ nghĩa cấp bảng của cơ sở dữ liệu / read-model `.webnovel/` xác nhận bằng runtime / truy vấn SQLite chỉ đọc; `chapter-commit` nộp và dẫn động projection; năm projection ở postcommit đều done/skipped; lỗi chỉ `projections retry`; `backup --project-root`.
- Hợp đồng artifact: trường của ba artifact do runtime schema (`chapter_commit_schema` / `story_event_schema` / `schemas`) kiểm tra; **thêm ca phủ định cho precommit** — thiếu `missed_nodes` / `pending` / trường then chốt thì precommit phải chặn. Cách này thay cho kiểm tra "Skill chính bắt buộc có tên trường trong câu chữ".
- 8 Skill được phát hiện, frontmatter hợp lệ, description kích hoạt được, ưu tiên ngôn ngữ của tác giả.
- 4 Agent một tệp, frontmatter có `name`/`description`/`model`/`color`, `tools` là bộ tối thiểu và khớp trách nhiệm ghi ra đĩa, không phụ thuộc `agents/references/*`.
- Ranh giới Agent: data-agent không ghi thẳng projection; reviewer chỉ xuất JSON có cấu trúc và bao phủ 5 chiều; context-agent xuất phiếu nhiệm vụ năm đoạn, dùng `load-context`; deconstruction-agent không ghi tệp, tạo `init_reference_research`, chống làm bẩn canon, giữ Step 1.5 và cửa xác nhận.
- Quyền ghi: `review_results.json`, ba data artifacts, review metrics/report, state/index/summaries/memory/vector đều có một bên ghi duy nhất; trong prompt không được cùng lúc yêu cầu hai tầng ghi một tệp, cũng không được chỉ yêu cầu "tạo ra" mà không nói bên nào ghi; với SQLite / read-model nhị phân, nghiệm thu nhìn kết quả truy vấn runtime, không nhìn nội dung `git diff`.
- plan giữ mạch chính `.story-system/` và bảng tiết tấu/dòng thời gian/nút dàn ý chương/ghi ngược tổng cương/cập nhật trạng thái; query / dashboard / doctor chỉ đọc, không ghi tệp dự án.

#### Khẳng định hiện có cần xóa / chuyển / nới lỏng

| Khẳng định hiện có | Vấn đề | Xử lý |
|---|---|---|
| `test_webnovel_write_data_agent_prompt_requires_extraction_schema` | Bắt Skill chính viết từng chữ tên trường schema, xung đột tiêu chí một | **Xóa**; bảo đảm trường chuyển về tệp data-agent + ca phủ định precommit |
| Danh sách tên trường của `test_data_agent_is_described_as_extraction_only...` | Kiểm tra data-agent.md có tên trường (mức câu chữ) | Giữ và tăng cường thành kiểm tra hợp đồng schema của tệp data-agent |
| `test_agent_template_structure` (đòi các mục đánh số liên tục 1–8) | Ép gượng cấu trúc; xóa mục ReAct của reviewer sẽ bị dính oan | **Nới lỏng**: sau khi xóa ReAct thì đánh số lại hoặc hạ yêu cầu số mục, đừng để mục rỗng chỉ để qua test |
| Các mục neo câu chữ `assert "chuỗi" in SKILL.md` | Neo câu chữ, cản việc rút gọn | Đổi thành khẳng định hành vi / hợp đồng, hoặc chuyển về bên sản xuất |

### 12.3 Lệnh kiểm chứng

Tầng tài liệu và prompt:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests/test_prompt_integrity.py -q --no-cov
python -X utf8 webnovel-writer/scripts/run_behavior_evals.py --format json
python -X utf8 webnovel-writer/scripts/validate_plugin_package.py --format json
```

Hồi quy chắc chắn:

```bash
python -m pytest webnovel-writer/scripts/data_modules/tests webnovel-writer/scripts/tests -q --no-cov
```

### 12.4 Tiêu chuẩn nghiệm thu

- 8 Skill vẫn được phát hiện; frontmatter của 4 Agent hợp lệ.
- Cấu trúc plugin đúng `plugin-structure` chính thức; sửa Skill / Agent đúng `plugin-dev`.
- behavior eval, package validator, prompt integrity đều đạt (sau khi cho nghỉ khẳng định câu chữ và bổ sung khẳng định hành vi / hợp đồng).
- Lằn ranh đỏ xuyên tầng ở 5.2 đều có khẳng định mức hành vi / hợp đồng canh giữ.
- Ma trận quyền ghi qua kiểm tra: bên ghi duy nhất của từng sản phẩm rõ ràng, `tools` của agent khớp trách nhiệm ghi, có kiểm tra git diff trước khi commit và chỉ đọc; kiểm tra ngữ nghĩa cơ sở dữ liệu được bao phủ bằng runtime / truy vấn SQLite chỉ đọc.
- token: "ngữ cảnh agent chính nạp khi viết một chương" của mạch viết chương phải giảm so với Phase 0 về hướng; token chỉ là tham khảo về hướng, không là ngưỡng số cứng, không vì thiếu số hay giảm chưa đủ mà đánh trượt nghiệm thu.
- Skill chính không còn mang quy trình dài của subagent và data schema; nguồn sự thật duy nhất của schema nằm ở agent sản xuất + runtime.
- references: các tệp lớn hồng tâm ở 6.2.2 đã đổi sang đọc khi cần; reference chết đã xác minh và xử lý.
- Quy trình đầu cuối ở mục 3 không bị rút gọn làm mất.

---

## 13. Ràng buộc plugin-dev chính thức

Mọi sửa đổi về sau phải theo chỉ dẫn plugin chính thức trên máy:

```text
C:\Users\lcy\.claude\plugins\marketplaces\claude-plugins-official\plugins\plugin-dev
```

Quy tắc áp dụng:

- Cấu trúc plugin theo `plugin-structure`: `.claude-plugin/plugin.json` nằm ở `.claude-plugin/` của gốc plugin; `skills/`, `agents/`, `hooks/`, `scripts/` giữ ở tầng gốc plugin.
- Skill theo `skill-development`: mỗi Skill một thư mục, phải có `SKILL.md`; frontmatter ít nhất gồm `name` và `description` kiểu kích hoạt cụ thể; tài liệu chi tiết có thể để trong `references/` của chính Skill đó, đọc khi cần.
- Agent theo `agent-development`: mỗi Agent là một tệp `agents/*.md`; frontmatter gồm `name`, `description`, `model`, `color`, `tools` giới hạn ở tập tối thiểu cần thiết.
- 4 Agent của dự án này do Skill gọi tường minh, không dựa vào tự kích hoạt; `description` của Agent chỉ cần nêu bên gọi, trách nhiệm và sản phẩm bàn giao.
- Agent không dùng reference bên ngoài làm sổ tay ẩn.
- Sửa đổi liên quan Hook tiếp tục theo `hook-development`: `hooks/hooks.json` cấp plugin dùng định dạng wrapper, đường dẫn lệnh dùng `${CLAUDE_PLUGIN_ROOT}`.
- Sau mỗi lượt sửa thành phần plugin, kiểm tra manifest, skills, agents, hooks, README, LICENSE, thông tin nhạy cảm và tính di động của đường dẫn theo cách của `plugin-validator`.

---

## 14. Rủi ro và kiểm soát

| Rủi ro | Ảnh hưởng | Kiểm soát |
|---|---|---|
| Xóa quy trình thật chỉ để định dạng gọn | Đứt mạch viết | Mục 3 làm khẳng định quy trình, prompt integrity / behavior eval bao phủ |
| Skill chính rút gọn quá mức | Agent thiếu đầu vào | Skill giữ hợp đồng đầu vào tối thiểu của Agent |
| Nén schema xong agent sót trường | Lỗi trước khi commit | `artifact_validator` và `write-gate precommit` chặn |
| Tệp Agent quá ngắn | Chất lượng thực thi chuyên môn giảm | Một tệp giữ quy trình tối thiểu cần thiết, ranh giới và hợp đồng đầu ra |
| Trách nhiệm ghi ra đĩa của subagent không khớp `tools` | Thiếu sản phẩm reviewer / data-agent, runtime về sau không tìm thấy tmp JSON | Hoặc cấp `Write` cho agent tương ứng, hoặc quy trình chính nhận JSON rồi ghi tệp; prompt integrity kiểm tra hai bên khớp nhau |
| Sản phẩm ghi trùng hoặc không ai ghi | Kết quả ghi đè nhau, hoặc runtime về sau không tìm thấy tệp | Ma trận quyền ghi ở 4.5; test hành vi kiểm tra bên ghi duy nhất của từng sản phẩm |
| Kiểm tra `git diff` lỡ biến thành quy trình git commit | Làm bẩn không gian làm việc hoặc stage tệp không liên quan | Chỉ cho phép `git diff --name-status` / `git diff --check`; cấm `git add` / `git commit` |
| Lầm tưởng `git diff` kiểm tra được nội dung cơ sở dữ liệu | Bỏ lọt lỗi bên trong SQLite / kho vector / `.webnovel/` bị ignore | `git diff` chỉ xem bề mặt tệp; cơ sở dữ liệu và read-model phải kiểm chứng bằng runtime gate, projection_status, truy vấn SQLite chỉ đọc |
| Hạ quá nhiều xuống reference | Lúc chạy quên đọc | reference chỉ chứa quy tắc dài, quy trình chính giữ điều kiện kích hoạt |
| Neo đọc theo vùng bị trôi | Đọc nhầm đoạn hoặc rỗng | reference dùng neo tiêu đề ổn định; đọc theo vùng thất bại thì lùi về đọc toàn văn và cảnh báo |
| Khẳng định mức câu chữ cản việc rút gọn | Lầm test là ràng buộc | Cho nghỉ khẳng định câu chữ, đổi sang mức hành vi / hợp đồng (mục 12); trước khi xóa / chuyển phải xác nhận không phải lằn ranh đỏ |
| query mặc định tra ít khiến câu trả lời thiếu | Chất lượng truy vấn giảm | Phân loại xong thì tra bù khi cần, câu trả lời có nói việc hạ cấp |
| state.json bị lầm là nguồn dữ kiện | Dữ kiện sau khi viết trôi dạt | Nêu rõ thứ tự ưu tiên `.story-system` và accepted commit |
| Phân tích sách ở init làm bẩn canon | Thiết lập truyện mới xâm phạm bản quyền hoặc trùng ý tưởng | deconstruction-agent không ghi tệp, init chỉ ghi mô thức khác biệt sau khi người dùng xác nhận |

---

## 15. Thứ tự thi công khuyến nghị

1. Phase 0: thống kê mốc nền, rà cách đọc, mốc token, **bổ sung lằn ranh đỏ loại A ở 5.2 thành test hành vi trước để có mốc nền xanh (hợp đồng mới loại B viết sẵn khẳng định, đánh dấu chờ hiện thực)**.
2. `webnovel-write`: giữ trọn mạch viết chương trước, rồi mới làm gọn Skill chính; đồng thời cho nghỉ khẳng định schema neo câu chữ.
3. `context-agent`: ổn định phiếu nhiệm vụ năm đoạn và việc nén ngữ cảnh.
4. `data-agent`: schema nằm trong một tệp làm nguồn sự thật duy nhất, xóa bài hướng dẫn payload dài; thêm ca phủ định precommit.
5. `reviewer` + `webnovel-review`: xóa lời tự sự ReAct và đánh số lại mục, thống nhất chuỗi thẩm định có cấu trúc.
6. `webnovel-init` + `deconstruction-agent`: giữ cửa xác nhận và việc chống làm bẩn canon.
7. `webnovel-plan`: giữ cây cầu từ quy hoạch tới hợp đồng.
8. references và cách đọc: theo 6.2 đổi cách đọc tệp lớn hồng tâm, dọn tệp chết, đăng ký vào loading-map.
9. `webnovel-query` / `webnovel-learn` / `webnovel-dashboard` / `webnovel-doctor`。
10. Chốt kiểm thử và eval.

Lý do:

- Mạch viết chương ngốn token nhất, cũng dễ bị ngữ cảnh làm nhiễu nhất; `webnovel-write` gánh nhiều chi tiết nội bộ của subagent nhất, sửa trước là lợi nhất.
- Bổ sung test hành vi cho lằn ranh đỏ và cố định mốc nền xanh trước, về sau mỗi Skill mới yên tâm rút gọn mà không xóa nhầm lằn ranh đỏ.
- Tối ưu việc đọc reference tách thành bước riêng, vì nó xuyên nhiều Skill và lấy loading-map làm mốc thống nhất.

---

## 16. Hiệu quả cuối cùng

Khi đạt mục tiêu, mạch viết chương phải là:

```text
preflight / where / placeholder-scan
  ↓
Phân giải CHAPTER_GOAL thật
  ↓
story-system làm mới runtime contracts
  ↓
write-gate prewrite
  ↓
context-agent tạo phiếu nhiệm vụ viết năm đoạn
  ↓
agent chính phác thảo theo phiếu
  ↓
reviewer thẩm định
  ↓
review-pipeline ghi vào kho
  ↓
agent chính sửa điểm và trau chuốt
  ↓
data-agent tạo artifacts
  ↓
write-gate precommit
  ↓
chapter-commit
  ↓
write-gate postcommit
  ↓
projection retry (chỉ khi lỗi)
  ↓
backup
```

Mỗi tầng chỉ biết thứ mình cần biết:

- Agent chính biết điều phối và các lệnh runtime không được bỏ qua.
- context-agent biết nén ngữ cảnh.
- reviewer biết thẩm định.
- data-agent biết trích xuất dữ kiện.
- runtime biết kiểm tra, commit, projection và đẩy trạng thái.

Đây mới là cốt lõi của việc giảm tải ngữ cảnh đợt này: không phải làm tài liệu ngắn đi, mà là để mỗi đoạn ngữ cảnh chỉ xuất hiện đúng lúc.
