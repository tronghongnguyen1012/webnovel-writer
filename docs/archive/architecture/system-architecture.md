# Sơ đồ kiến trúc hệ thống Webnovel Writer

> Ngày tạo: 2026-04-15
> Phạm vi: quan hệ đọc ghi của toàn chuỗi init → plan → write

## Chuỗi tổng

```mermaid
graph TB
    subgraph USER["Người dùng (User)"]
        U_INPUT["Người dùng nhập"]
    end

    subgraph INIT["/webnovel-init (khởi tạo dự án)"]
        INIT_COLLECT["Step 1-7: thu thập tương tác"]
        INIT_GEN["Thực hiện sinh"]
        INIT_STORY["khởi tạo story-system"]
    end

    subgraph PLAN["/webnovel-plan (quy hoạch dàn ý)"]
        PLAN_LOAD["Step 1: nạp dữ liệu"]
        PLAN_SETTING["Step 2: bổ sung thiết lập"]
        PLAN_VOLUME["Step 3-6: quy hoạch cấp quyển"]
        PLAN_CHAPTER["Step 7: tách dàn ý chương"]
        PLAN_WRITEBACK["Step 8: ghi ngược thiết lập"]
        PLAN_STORY["làm mới story-system"]
    end

    subgraph WRITE["/webnovel-write (quy trình viết chương)"]
        W_PREFLIGHT["Chuẩn bị: preflight"]
        W_STORY["Chuẩn bị: story-system làm mới cây hợp đồng"]
        W_STEP1["Step 1: context-agent"]
        W_STEP2["Step 2: phác thảo chính văn"]
        W_STEP3["Step 3: reviewer thẩm định"]
        W_STEP4["Step 4: trau chuốt"]
        W_STEP5["Step 5: data-agent + commit"]
        W_STEP6["Step 6: sao lưu git"]
    end

    U_INPUT --> INIT_COLLECT
    INIT_COLLECT --> INIT_GEN --> INIT_STORY
    INIT_STORY --> PLAN_LOAD
    PLAN_LOAD --> PLAN_SETTING --> PLAN_VOLUME --> PLAN_CHAPTER --> PLAN_WRITEBACK
    PLAN_CHAPTER --> PLAN_STORY
    PLAN_STORY --> W_PREFLIGHT
    W_PREFLIGHT --> W_STORY --> W_STEP1 --> W_STEP2 --> W_STEP3 --> W_STEP4 --> W_STEP5 --> W_STEP6
```

## Đọc ghi ở giai đoạn Init

```mermaid
graph LR
    subgraph INIT["/webnovel-init"]
        I1["Thu thập tương tác (7 bước)"]
        I2["init_project.py"]
        I3["Patch tổng cương"]
        I4["story-system CLI"]
    end

    subgraph STORE_INIT["Tệp tạo ra"]
        S_STATE["state.json"]
        S_SETTING["Thiết-lập/*.md"]
        S_OUTLINE["Dàn-ý/Tổng-cương.md"]
        S_IDEA["idea_bank.json"]
        S_MASTER["MASTER_SETTING.json"]
        S_ANTI["anti_patterns.json"]
    end

    subgraph REF_INIT["Đọc tham khảo"]
        R_GENRE_TROPES["genre-tropes.md"]
        R_GENRE_PROFILE["genre-profiles.md"]
        R_WORLD["worldbuilding/*.md"]
        R_CREATIVE["creativity/*.md"]
        R_CSV_NAME["Quy-tắc-đặt-tên.csv"]
    end

    R_GENRE_TROPES -->|"Read"| I1
    R_GENRE_PROFILE -->|"Read"| I1
    R_WORLD -->|"Read (khi cần)"| I1
    R_CREATIVE -->|"Read (khi cần)"| I1
    R_CSV_NAME -->|"reference_search (đặt tên)"| I1

    I1 --> I2
    I2 -->|"Write"| S_STATE
    I2 -->|"Write"| S_SETTING
    I2 -->|"Write"| S_OUTLINE
    I1 --> I3
    I3 -->|"Write"| S_OUTLINE
    I1 -->|"Write"| S_IDEA

    I2 --> I4
    S_STATE -->|"Read genre"| I4
    I4 -->|"Write"| S_MASTER
    I4 -->|"Write"| S_ANTI

    subgraph CSV_ENGINE["động cơ story-system"]
        CSV_ROUTE["Suy-luận-thể-loại-và-tông-truyện.csv (định tuyến)"]
        CSV_REASON["Quy-tắc-phán-quyết.csv (phán quyết)"]
        CSV_BASE["Bảng cơ bản x5 (đặt tên/nhân vật/kỹ thuật/thiết lập/cảnh)"]
        CSV_DYN["Bảng động x2 (môtíp/điểm sảng)"]
    end

    CSV_ROUTE -->|"Read (khớp định tuyến)"| I4
    CSV_REASON -->|"Read (khớp phán quyết)"| I4
    CSV_BASE -->|"Read (tìm kiếm BM25)"| I4
    CSV_DYN -->|"Read (tìm kiếm BM25)"| I4
```

## Đọc ghi ở giai đoạn Plan

```mermaid
graph LR
    subgraph PLAN["/webnovel-plan"]
        P1["Step 1: nạp"]
        P2["Step 2: bổ sung thiết lập"]
        P3["Step 4-5: bảng tiết tấu + dòng thời gian"]
        P4["Step 6: dàn ý quyển"]
        P5["Step 7: tách dàn ý chương"]
        P6["Step 8: ghi ngược thiết lập"]
        P7["story-system"]
    end

    subgraph READ_PLAN["Đọc"]
        R_STATE2["state.json"]
        R_OUTLINE2["Dàn-ý/Tổng-cương.md"]
        R_SETTING2["Thiết-lập/*.md"]
        R_IDEA2["idea_bank.json"]
        R_SUMMARY["summaries/ (khi xuyên quyển)"]
        R_KNOWLEDGE["knowledge query (khi xuyên quyển)"]
        R_LOOPS["memory-contract get-open-loops (khi xuyên quyển)"]
        R_MASTER2["MASTER_SETTING.json"]
    end

    subgraph WRITE_PLAN["Ghi"]
        W_BEAT["Dàn-ý/Quyển-X-Bảng-tiết-tấu.md"]
        W_TIMELINE["Dàn-ý/Quyển-X-Dòng-thời-gian.md"]
        W_DETAIL["Dàn-ý/Quyển-X-Dàn-ý-chi-tiết.md"]
        W_SETTING2["Thiết-lập/*.md (bổ sung)"]
        W_VOLUME["volumes/volume_NNN.json"]
        W_CHAP_CONTRACT["chapters/chapter_NNN.json"]
        W_REVIEW_CONTRACT["reviews/chapter_NNN.review.json"]
    end

    subgraph REF_PLAN["Tham khảo"]
        R_GP["genre-profiles.md"]
        R_STRAND["strand-weave-pattern.md"]
        R_COOL["cool-points-guide.md"]
        R_CSV_PLAN["Tìm kiếm CSV (cảnh/đặt tên)"]
    end

    R_STATE2 -->|"Read"| P1
    R_OUTLINE2 -->|"Read"| P1
    R_SETTING2 -->|"Read"| P1
    R_IDEA2 -->|"Read (khi cần)"| P1
    R_SUMMARY -->|"Read (xuyên quyển)"| P1
    R_KNOWLEDGE -->|"Bash (xuyên quyển)"| P1
    R_LOOPS -->|"Bash (xuyên quyển)"| P1
    R_MASTER2 -->|"Read (đối chiếu tông truyện)"| P4

    P2 -->|"Write (bổ sung)"| W_SETTING2
    P3 -->|"Write"| W_BEAT
    P3 -->|"Write"| W_TIMELINE
    P4 --> P5
    P5 -->|"Write"| W_DETAIL

    R_GP -->|"Read"| P4
    R_STRAND -->|"Read"| P4
    R_COOL -->|"Read (khi cần)"| P4
    R_CSV_PLAN -->|"Bash (tìm kiếm)"| P4

    P6 -->|"Write (bổ sung)"| W_SETTING2

    P5 --> P7
    R_STATE2 -->|"Read genre"| P7
    P7 -->|"Write"| W_VOLUME
    P7 -->|"Write"| W_CHAP_CONTRACT
    P7 -->|"Write"| W_REVIEW_CONTRACT
```

## Đọc ghi ở giai đoạn Write (chuỗi cốt lõi)

```mermaid
graph TB
    subgraph PREP["Giai đoạn chuẩn bị"]
        PRE1["preflight + where"]
        PRE2["story-system CLI"]
    end

    subgraph STEP1["Step 1: context-agent (subagent)"]
        CA_LOAD["load-context"]
        CA_READ["Read nguyên văn dàn ý chương"]
        CA_QUERY["query-entity / query-rules khi cần"]
        CA_OUT["Đầu ra: phiếu nhiệm vụ viết"]
    end

    subgraph STEP2["Step 2: phác thảo chính văn"]
        S2_WRITE["Write chính văn"]
        S2_CSV["reference_search (khi cần)"]
    end

    subgraph STEP3["Step 3: reviewer (subagent)"]
        REV_READ["Read chính văn"]
        REV_CONTRACT["Read hợp đồng thẩm định"]
        REV_OUT["Write review_results.json"]
        REV_PIPE["review-pipeline --save-metrics"]
    end

    subgraph STEP4["Step 4: trau chuốt"]
        S4_REF["Read polish-guide / typesetting / style-adapter"]
        S4_EDIT["Edit chính văn"]
    end

    subgraph STEP5["Step 5: data-agent + commit"]
        DA_READ["Read chính văn"]
        DA_ENTITY["Bash: get-core-entities / recent-appearances"]
        DA_ARTIFACTS["Write 4 artifacts"]
        COMMIT["chapter-commit CLI"]
        PROJ["projection writers x5"]
    end

    subgraph STEP6["Step 6: Git"]
        GIT["git add + commit"]
    end

    %% Lưu trữ dữ liệu
    subgraph STORES["Lưu trữ dữ liệu"]
        ST_STATE["state.json (trạng thái)"]
        ST_INDEX["index.db (thực thể/quan hệ)"]
        ST_SUMMARY["summaries/chNNNN.md (tóm tắt)"]
        ST_MEMORY["memory_scratchpad.json (trí nhớ)"]
        ST_VECTOR["vector_db (chỉ mục vector)"]
        ST_COMMIT["commits/chapter_NNN.commit.json (nguồn sự thật sau khi viết)"]
        ST_CHAPTER["Chính-văn/Chương-NNNN.md"]
        ST_TMP["tmp/*.json (sản phẩm trung gian)"]
    end

    subgraph CONTRACTS["Cây hợp đồng (.story-system/)"]
        CT_MASTER["MASTER_SETTING.json"]
        CT_VOLUME["volumes/volume_NNN.json"]
        CT_CHAPTER["chapters/chapter_NNN.json"]
        CT_REVIEW["reviews/chapter_NNN.review.json"]
        CT_ANTI["anti_patterns.json"]
    end

    subgraph OUTLINE["Dàn ý"]
        OL_DETAIL["Dàn-ý/Quyển-X-Dàn-ý-chi-tiết.md"]
    end

    subgraph CSV["Tầng tri thức CSV"]
        CSV_R["Suy-luận-thể-loại-và-tông-truyện.csv (định tuyến)"]
        CSV_J["Quy-tắc-phán-quyết.csv (phán quyết)"]
        CSV_ALL["Bảng cơ bản + bảng động x7"]
    end

    subgraph REFS["Tham khảo trau chuốt"]
        REF_POLISH["polish-guide.md"]
        REF_TYPE["typesetting.md"]
        REF_STYLE["style-adapter.md"]
    end

    %% Giai đoạn chuẩn bị
    ST_STATE -->|"Read genre"| PRE2
    CSV_R -->|"Read (định tuyến)"| PRE2
    CSV_J -->|"Read (phán quyết)"| PRE2
    CSV_ALL -->|"Read（BM25）"| PRE2
    PRE2 -->|"Write"| CT_MASTER
    PRE2 -->|"Write"| CT_VOLUME
    PRE2 -->|"Write"| CT_CHAPTER
    PRE2 -->|"Write"| CT_REVIEW
    PRE2 -->|"Write"| CT_ANTI

    %% Step 1
    PRE2 --> CA_LOAD
    CA_LOAD -->|"Bash: load-context"| ST_STATE
    CA_LOAD -.->|"gồm sẵn contracts"| CT_MASTER
    CA_LOAD -.->|"gồm sẵn summaries"| ST_SUMMARY
    CA_LOAD -.->|"gồm sẵn protagonist"| ST_STATE
    CA_LOAD -.->|"gồm sẵn loops"| ST_STATE
    CA_READ -->|"Read"| OL_DETAIL
    CA_QUERY -->|"Bash (khi cần)"| ST_INDEX
    CA_OUT -->|"xuất phiếu nhiệm vụ"| STEP2

    %% Step 2
    S2_CSV -->|"Bash: reference_search"| CSV_ALL
    S2_WRITE -->|"Write"| ST_CHAPTER

    %% Step 3
    REV_READ -->|"Read"| ST_CHAPTER
    REV_CONTRACT -->|"Read"| CT_REVIEW
    REV_OUT -->|"Write"| ST_TMP
    REV_PIPE -->|"Bash + Write index.db"| ST_INDEX

    %% Step 4
    S4_REF -->|"Read"| REF_POLISH
    S4_REF -->|"Read"| REF_TYPE
    S4_REF -->|"Read"| REF_STYLE
    S4_EDIT -->|"Edit"| ST_CHAPTER

    %% Step 5
    DA_READ -->|"Read"| ST_CHAPTER
    DA_ENTITY -->|"Bash"| ST_INDEX
    DA_ARTIFACTS -->|"Write x4"| ST_TMP
    ST_TMP -->|"Read artifacts"| COMMIT
    COMMIT -->|"Write"| ST_COMMIT

    %% Projection
    COMMIT --> PROJ
    PROJ -->|"Write state_deltas"| ST_STATE
    PROJ -->|"Write entity_deltas"| ST_INDEX
    PROJ -->|"Write summary_text"| ST_SUMMARY
    PROJ -->|"Write memory_facts"| ST_MEMORY
    PROJ -->|"Write event+delta chunks"| ST_VECTOR

    %% Step 6
    PROJ --> GIT
```

## Tổng quan mạch chính sáu tầng

```mermaid
graph TB
    subgraph L1["Layer 1: Tầng tri thức (Knowledge)"]
        CSV_TABLES["9 bảng CSV"]
        CSV_CONFIG["CSV_CONFIG (đăng ký theo từng bảng)"]
        REF_MD["tệp reference md"]
    end

    subgraph L2["Layer 2: Tầng phán quyết (Reasoning)"]
        ROUTE["Suy-luận-thể-loại-và-tông-truyện.csv → _route()"]
        REASON["Quy-tắc-phán-quyết.csv → _load_reasoning()"]
        APPLY["_apply_reasoning() + _rank_anti_patterns()"]
    end

    subgraph L3["Layer 3: Tầng hợp đồng (Contract)"]
        MASTER["MASTER_SETTING.json"]
        VOLUME["VOLUME_BRIEF"]
        CHAPTER["CHAPTER_BRIEF + reasoning"]
        REVIEW["REVIEW_CONTRACT"]
        ANTI_P["anti_patterns.json"]
    end

    subgraph L4["Layer 4: Tầng ngữ cảnh (Context)"]
        CTX_MGR["context_manager.py (JSON thuần)"]
        LOAD_CTX["load-context (gói nền gọn nhẹ)"]
        KNOW_Q["knowledge_query.py (truy vấn theo thời điểm)"]
    end

    subgraph L5["Layer 5: Tầng nộp (Commit)"]
        DA["data-agent (trích xuất dữ kiện)"]
        COMMIT_SVC["chapter-commit (nguồn sự thật sau khi viết)"]
        PROJ_ROUTER["EventProjectionRouter"]
    end

    subgraph L6["Layer 6: Tầng projection (Projection)"]
        PW_STATE["state_projection_writer"]
        PW_INDEX["index_projection_writer"]
        PW_SUMMARY["summary_projection_writer"]
        PW_MEMORY["memory_projection_writer"]
        PW_VECTOR["vector_projection_writer"]
    end

    subgraph STORES["Lưu trữ"]
        S_STATE["state.json"]
        S_INDEX["index.db"]
        S_SUMMARY["summaries/"]
        S_MEMORY["memory_scratchpad"]
        S_VECTOR["vector_db"]
    end

    CSV_TABLES --> ROUTE
    CSV_TABLES --> REASON
    ROUTE --> APPLY
    REASON --> APPLY
    APPLY --> MASTER
    APPLY --> CHAPTER
    APPLY --> ANTI_P

    MASTER --> CTX_MGR
    VOLUME --> CTX_MGR
    CHAPTER --> CTX_MGR
    REVIEW --> CTX_MGR
    CTX_MGR --> LOAD_CTX

    S_STATE --> KNOW_Q
    S_INDEX --> KNOW_Q

    DA --> COMMIT_SVC
    COMMIT_SVC --> PROJ_ROUTER

    PROJ_ROUTER --> PW_STATE
    PROJ_ROUTER --> PW_INDEX
    PROJ_ROUTER --> PW_SUMMARY
    PROJ_ROUTER --> PW_MEMORY
    PROJ_ROUTER --> PW_VECTOR

    PW_STATE -->|"Write"| S_STATE
    PW_INDEX -->|"Write"| S_INDEX
    PW_SUMMARY -->|"Write"| S_SUMMARY
    PW_MEMORY -->|"Write"| S_MEMORY
    PW_VECTOR -->|"Write"| S_VECTOR
```

## Đường luân chuyển thể loại

```mermaid
graph LR
    INIT_USER["Người dùng chọn thể loại (như 'Tu tiên')"]
    STATE_GENRE["state.json<br/>project.genre='Tu tiên'<br/>(ảnh chụp cấu hình init / read-model)"]
    
    STORY_CLI["story-system CLI<br/>--genre 'Tu tiên'"]
    
    ROUTE_TABLE["Suy-luận-thể-loại-và-tông-truyện.csv<br/>_route(): fallback"]
    REASON_TABLE["Quy-tắc-phán-quyết.csv<br/>_load_reasoning('Tu tiên')<br/>khớp biệt danh→Tiên hiệp phương Đông"]
    
    MASTER_OUT["MASTER_SETTING.json<br/>route.primary_genre"]
    CHAPTER_OUT["chapter_NNN.json<br/>reasoning.genre='Tiên hiệp phương Đông'<br/>reasoning.style_priority<br/>reasoning.pacing_strategy"]
    
    CTX_AGENT["context-agent<br/>đọc trường reasoning<br/>từ load-context"]
    
    BRIEF["Phiếu nhiệm vụ viết, đoạn 4<br/>'Giữ cảm giác lạnh cứng, toan tính...'"]

    INIT_USER -->|"init ghi vào"| STATE_GENRE
    STATE_GENRE -->|"Read genre"| STORY_CLI
    STORY_CLI -->|"query"| ROUTE_TABLE
    STORY_CLI -->|"genre fallback"| REASON_TABLE
    STORY_CLI -->|"persist"| MASTER_OUT
    STORY_CLI -->|"persist"| CHAPTER_OUT
    CHAPTER_OUT -->|"load-context"| CTX_AGENT
    CTX_AGENT -->|"dịch thành ngôn ngữ tự nhiên"| BRIEF
```
