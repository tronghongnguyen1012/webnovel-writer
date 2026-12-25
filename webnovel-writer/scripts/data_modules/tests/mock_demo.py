"""
Tạo dữ liệu mô phỏng và khởi động Dashboard để nghiệm thu giao diện.

Cách dùng:
    python -m data_modules.tests.mock_demo
    Sau đó mở trình duyệt tại http://localhost:8765
"""

from __future__ import annotations

import json
import math
import random
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

# ---------------------------------------------------------------------------
# Cấu hình
# ---------------------------------------------------------------------------

TOTAL_CHAPTERS = 120
TOTAL_VOLUMES = 4
VOLUME_RANGES = [
    (1, 1, 30),
    (2, 31, 60),
    (3, 61, 90),
    (4, 91, 120),
]

STRANDS = ["quest", "fire", "constellation"]
HOOK_STRENGTHS = ["weak", "medium", "strong"]
LOCATIONS = [
    "Thanh Nguyên Tông","Bí cảnh Thanh Nguyên","Đông Hải Tiên Thành","Hắc thị","Tổng đàn Thiên Ma Giáo",
    "Động phủ long mạch","Thái Hư Điện","Thung lũng Phượng Minh","Kiếm Trủng","Tinh Hà ảo cảnh",
    "Bạch Cốt hoang nguyên","Tử Tiêu Sơn","Bích Lạc Thiên Trì","Bến đò U Minh","Cửu Thiên Lôi Vực",
]
CHARACTERS = [
    "lintian", "fenglinger", "laodaoshi", "baiyujing", "heishifanzi",
    "jianling", "tianyao", "zixiao", "qingyun", "mozu",
]
CHARACTER_NAMES = {
    "lintian":"Lâm Trường Thanh",
    "fenglinger":"Phượng Linh Nhi",
    "laodaoshi":"Lão đạo sĩ",
    "baiyujing":"Bạch Ngọc Kinh",
    "heishifanzi":"Tay môi giới hắc thị",
    "jianling":"Kiếm linh",
    "tianyao":"Thiên Yêu",
    "zixiao":"Tử Tiêu chân nhân",
    "qingyun":"Thanh Vân",
    "mozu":"Tàn niệm Ma Tổ",
}

FORESHADOWING = [
    {"content":"Tung tích mảnh chìa khóa bí cảnh Thanh Nguyên","status":"chưa thu hồi","tier":"cốt lõi","planted_chapter": 15,"target_chapter": 45},
    {"content":"Ám chỉ thân phận thật của Phượng Linh Nhi","status":"chưa thu hồi","tier":"cốt lõi","planted_chapter": 28,"target_chapter": 80},
    {"content":"Con số trong di ngôn của lão đạo sĩ","status":"chưa thu hồi","tier":"cốt lõi","planted_chapter": 42,"target_chapter": 100},
    {"content":"Thế lực đứng sau phiên đấu giá hắc thị","status":"chưa thu hồi","tier":"tuyến phụ","planted_chapter": 55,"target_chapter": 90},
    {"content":"Nguyên nhân thật khiến công pháp nhân vật chính dị biến","status":"chưa thu hồi","tier":"cốt lõi","planted_chapter": 65,"target_chapter": 130},
    {"content":"Điềm báo huyết mạch Thiên Ma thức tỉnh","status":"chưa thu hồi","tier":"tuyến phụ","planted_chapter": 70,"target_chapter": 140},
    {"content":"Bí mật cấm địa Tiên Thành","status":"chưa thu hồi","tier":"tuyến phụ","planted_chapter": 38,"target_chapter": 110},
    {"content":"Manh mối sư môn bị diệt","status":"đã thu hồi","tier":"cốt lõi","planted_chapter": 3,"target_chapter": 50,"resolved_chapter": 48},
    {"content":"Công dụng di vật của chưởng môn đời đầu","status":"đã thu hồi","tier":"tuyến phụ","planted_chapter": 10,"target_chapter": 40,"resolved_chapter": 38},
    {"content":"Lai lịch phong ấn long mạch","status":"đã thu hồi","tier":"trang trí","planted_chapter": 25,"target_chapter": 60,"resolved_chapter": 58},
    {"content":"Thân phận người giữ Kiếm Trủng","status":"đã thu hồi","tier":"tuyến phụ","planted_chapter": 50,"target_chapter": 85,"resolved_chapter": 82},
    {"content":"Cấm thuật Tử Tiêu Sơn","status":"chưa thu hồi","tier":"trang trí","planted_chapter": 78,"target_chapter": 150},
    {"content":"Bí mật nguồn nước Bích Lạc Thiên Trì","status":"chưa thu hồi","tier":"trang trí","planted_chapter": 90,"target_chapter": 160},
    {"content":"Điều kiện thức tỉnh tàn niệm Ma Tổ","status":"chưa thu hồi","tier":"cốt lõi","planted_chapter": 95,"target_chapter": 180},
    {"content":"Trận pháp thượng cổ ở Cửu Thiên Lôi Vực","status":"chưa thu hồi","tier":"tuyến phụ","planted_chapter": 105,"target_chapter": 170},
]

ENTITIES = [
    {"id":"lintian","canonical_name":"Lâm Trường Thanh","type":"nhân vật","tier":"S","is_protagonist": True,"first_appearance": 1,"last_appearance": 120,"desc":"Đệ tử Thái Hư Tông, mang huyết mạch Thiên Ma, tu luyện Vô Cực Chân Kinh."},
    {"id":"fenglinger","canonical_name":"Phượng Linh Nhi","type":"nhân vật","tier":"S","is_protagonist": False,"first_appearance": 8,"last_appearance": 118,"desc":"Sư muội của Lâm Trường Thanh, thân phận thật còn là bí ẩn."},
    {"id":"laodaoshi","canonical_name":"Lão đạo sĩ","type":"nhân vật","tier":"A","is_protagonist": False,"first_appearance": 1,"last_appearance": 42,"desc":"Sư phụ của Lâm Trường Thanh, cựu trưởng lão Thái Hư Tông, lúc lâm chung để lại câu đố bằng con số."},
    {"id":"baiyujing","canonical_name":"Bạch Ngọc Kinh","type":"nhân vật","tier":"A","is_protagonist": False,"first_appearance": 20,"last_appearance": 115,"desc":"Thiếu chủ Thiên Ma Giáo, túc địch của Lâm Trường Thanh."},
    {"id":"heishifanzi","canonical_name":"Tay môi giới hắc thị","type":"nhân vật","tier":"B","is_protagonist": False,"first_appearance": 50,"last_appearance": 110,"desc":"Kẻ buôn tình báo hắc thị, lập trường mập mờ."},
    {"id":"jianling","canonical_name":"Kiếm linh","type":"nhân vật","tier":"A","is_protagonist": False,"first_appearance": 75,"last_appearance": 120,"desc":"Ý thức kiếm linh trong di vật của chưởng môn đời đầu."},
    {"id":"tianyao","canonical_name":"Thiên Yêu","type":"nhân vật","tier":"B","is_protagonist": False,"first_appearance": 35,"last_appearance": 95,"desc":"Hộ pháp Thiên Ma Giáo, thực lực sâu không lường được."},
    {"id":"zixiao","canonical_name":"Tử Tiêu chân nhân","type":"nhân vật","tier":"A","is_protagonist": False,"first_appearance": 60,"last_appearance": 120,"desc":"Chưởng môn Thái Hư Tông, ngấm ngầm bày bố cả trăm năm."},
    {"id":"qingyun","canonical_name":"Thanh Vân","type":"nhân vật","tier":"B","is_protagonist": False,"first_appearance": 15,"last_appearance": 100,"desc":"Sư huynh đồng môn của Lâm Trường Thanh, lòng đố kỵ rất nặng."},
    {"id":"mozu","canonical_name":"Tàn niệm Ma Tổ","type":"nhân vật","tier":"S","is_protagonist": False,"first_appearance": 95,"last_appearance": 120,"desc":"Ý chí còn sót lại của Ma Tổ thượng cổ, ngủ say dưới phong ấn long mạch."},
    {"id":"taixuzong","canonical_name":"Thái Hư Tông","type":"thế lực","tier":"S","is_protagonist": False,"first_appearance": 1,"last_appearance": 120,"desc":"Tiên môn số một Đông Hoang."},
    {"id":"tianmojiao","canonical_name":"Thiên Ma Giáo","type":"thế lực","tier":"A","is_protagonist": False,"first_appearance": 20,"last_appearance": 120,"desc":"Thế lực số một ma đạo."},
    {"id":"donghaixiancheng","canonical_name":"Đông Hải Tiên Thành","type":"thế lực","tier":"B","is_protagonist": False,"first_appearance": 40,"last_appearance": 110,"desc":"Cứ điểm của liên minh tán tu."},
    {"id":"qingyuanmianjing","canonical_name":"Bí cảnh Thanh Nguyên","type":"địa điểm","tier":"A","is_protagonist": False,"first_appearance": 15,"last_appearance": 90,"desc":"Bí cảnh thượng cổ do Thái Hư Tông quản lý."},
    {"id":"longmaidonfu","canonical_name":"Động phủ long mạch","type":"địa điểm","tier":"B","is_protagonist": False,"first_appearance": 55,"last_appearance": 120,"desc":"Nơi phong ấn tàn niệm Ma Tổ."},
]

RELATIONSHIPS = [
    {"from_entity": "lintian", "to_entity": "laodaoshi", "type": "thầy trò", "chapter": 1, "description": "thầy trò"},
    {"from_entity":"lintian","to_entity":"taixuzong","type":"trực thuộc","chapter": 3,"description":"đệ tử nhập môn"},
    {"from_entity":"lintian","to_entity":"fenglinger","type":"đồng môn","chapter": 8,"description":"sư huynh muội đồng môn"},
    {"from_entity":"lintian","to_entity":"qingyun","type":"đồng môn","chapter": 15,"description":"sư huynh đệ đồng môn"},
    {"from_entity":"baiyujing","to_entity":"tianmojiao","type":"trực thuộc","chapter": 20,"description":"thiếu chủ"},
    {"from_entity":"lintian","to_entity":"baiyujing","type":"đối địch","chapter": 25,"description":"lần đầu giao thủ"},
    {"from_entity":"taixuzong","to_entity":"tianmojiao","type":"đối địch","chapter": 30,"description":"kẻ thù truyền kiếp"},
    {"from_entity":"tianyao","to_entity":"tianmojiao","type":"trực thuộc","chapter": 35,"description":"hộ pháp"},
    {"from_entity":"laodaoshi","to_entity":"donghaixiancheng","type":"ẩn cư","chapter": 40,"description":"ẩn cư"},
    {"from_entity":"heishifanzi","to_entity":"tianmojiao","type":"người cung cấp tin","chapter": 55,"description":"ngấm ngầm hợp tác"},
    {"from_entity":"lintian","to_entity":"longmaidonfu","type":"phát hiện","chapter": 60,"description":"phát hiện long mạch"},
    {"from_entity":"zixiao","to_entity":"taixuzong","type":"trực thuộc","chapter": 60,"description":"chưởng môn"},
    {"from_entity":"lintian","to_entity":"jianling","type":"khế ước","chapter": 75,"description":"ký kết khế ước kiếm linh"},
    {"from_entity":"jianling","to_entity":"longmaidonfu","type":"phong ấn","chapter": 80,"description":"canh giữ phong ấn"},
    {"from_entity":"mozu","to_entity":"longmaidonfu","type":"phong ấn","chapter": 95,"description":"ngủ say tại đây"},
    {"from_entity":"lintian","to_entity":"mozu","type":"đối đầu","chapter": 100,"description":"lần đầu cảm nhận"},
]

RELATIONSHIP_EVENTS = [
    {"from_entity":"lintian","to_entity":"fenglinger","chapter": 45,"event_type":"nồng ấm lên","description":"đồng sinh cộng tử trong bí cảnh"},
    {"from_entity":"lintian","to_entity":"baiyujing","chapter": 60,"event_type":"xấu đi","description":"trận tranh đoạt long mạch"},
    {"from_entity":"lintian","to_entity":"baiyujing","chapter": 90,"event_type":"xấu đi","description":"quyết chiến Tiên Thành"},
    {"from_entity":"qingyun","to_entity":"lintian","chapter": 70,"event_type":"phản bội","description":"tiết lộ bí mật cho Thiên Ma Giáo"},
    {"from_entity":"lintian","to_entity":"zixiao","chapter": 85,"event_type":"tin tưởng","description":"được truyền bí kíp chưởng môn"},
    {"from_entity":"lintian","to_entity":"jianling","chapter": 100,"event_type":"thức tỉnh","description":"kiếm linh hoàn toàn thức tỉnh"},
    {"from_entity":"fenglinger","to_entity":"tianmojiao","chapter": 110,"event_type":"hé lộ","description":"khủng hoảng thân phận"},
]


# ---------------------------------------------------------------------------
# Tạo dữ liệu
# ---------------------------------------------------------------------------

def volume_for_chapter(ch: int) -> int:
    for vol, start, end in VOLUME_RANGES:
        if start <= ch <= end:
            return vol
    return TOTAL_VOLUMES


def generate_state(project_root: Path) -> None:
    webnovel = project_root / ".webnovel"
    webnovel.mkdir(parents=True, exist_ok=True)

    chapter_meta = {}
    for ch in range(1, TOTAL_CHAPTERS + 1):
        chapter_meta[f"{ch:04d}"] = {"summary": f"Chương {ch}Tóm lược: diễn biến tình tiết của chương này."}

    state = {
        "project_info": {
            "title":"“Tiên Đạo Trường Thanh”",
            "genre": "Tiên hiệp",
            "target_words": 2000000,
            "target_chapters": 800,
        },
        "progress": {
            "current_chapter": TOTAL_CHAPTERS,
            "current_volume": volume_for_chapter(TOTAL_CHAPTERS),
            "total_words": sum(2800 + int(math.sin(ch / 10) * 500 + random.randint(-200, 400)) for ch in range(1, TOTAL_CHAPTERS + 1)),
            "volumes_planned": [
                {"volume": v, "chapters_range": f"{s}-{e}"} for v, s, e in VOLUME_RANGES
            ],
        },
        "protagonist_state": {
            "name":"Lâm Trường Thanh",
            "power": {"realm":"Kim Đan trung kỳ","level": 7},
            "location": {"current":"Động phủ long mạch"},
        },
        "strand_tracker": {
            "current_dominant": "constellation",
            "history": [
                {"chapter": ch, "strand": STRANDS[(ch * 7 + ch // 3) % 3]}
                for ch in range(1, TOTAL_CHAPTERS + 1)
            ],
        },
        "plot_threads": {
            "foreshadowing": FORESHADOWING,
        },
        "chapter_meta": chapter_meta,
    }

    (webnovel / "state.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def generate_index_db(project_root: Path) -> None:
    db_path = project_root / ".webnovel" / "index.db"
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()

    # chapters
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chapters (
            chapter INTEGER PRIMARY KEY,
            title TEXT,
            location TEXT,
            word_count INTEGER,
            characters TEXT,
            summary TEXT
        )
    """)

    titles = [
        "Mới vào sơn môn","Sư phụ ban kiếm","Đại hội tông môn","Bí cảnh mở ra","Huyết chiến yêu thú",
        "Con đường Kim Đan","Phong vân hắc thị","Long mạch dị động","Thiên Ma tập kích","Kiếm linh thức tỉnh",
        "Biến cố Tiên Thành","Bí truyền Tử Tiêu","Thí luyện Lôi Vực","Bóng dáng Ma Tổ","Trận chiến định mệnh",
    ]

    random.seed(42)
    for ch in range(1, TOTAL_CHAPTERS + 1):
        title = titles[(ch - 1) % len(titles)] + f" ({ch})"
        location = LOCATIONS[(ch * 3 + ch // 7) % len(LOCATIONS)]
        word_count = 2800 + int(math.sin(ch / 10) * 500) + random.randint(-200, 400)
        chars = random.sample(CHARACTERS[:6], k=random.randint(1, 3))
        if ch <= 5:
            chars = ["lintian"]
        summary = f"Chương {ch}: Lâm Trường Thanh ở{location}triển khai cuộc phiêu lưu."

        cursor.execute(
            "INSERT INTO chapters VALUES (?,?,?,?,?,?)",
            (ch, title, location, word_count, json.dumps(chars), summary),
        )

    # entities
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS entities (
            id TEXT PRIMARY KEY,
            canonical_name TEXT,
            type TEXT,
            tier TEXT,
            is_protagonist INTEGER DEFAULT 0,
            is_archived INTEGER DEFAULT 0,
            first_appearance INTEGER,
            last_appearance INTEGER,
            desc TEXT,
            current_json TEXT
        )
    """)
    for e in ENTITIES:
        current_json = json.dumps({
            "realm":"Kim Đan trung kỳ" if e["id"] == "lintian" else "không rõ",
            "location": LOCATIONS[hash(e["id"]) % len(LOCATIONS)],
        }, ensure_ascii=False)
        cursor.execute(
            "INSERT INTO entities VALUES (?,?,?,?,?,0,?,?,?,?)",
            (e["id"], e["canonical_name"], e["type"], e["tier"],
             1 if e.get("is_protagonist") else 0,
             e["first_appearance"], e["last_appearance"],
             e.get("desc", ""), current_json),
        )

    # relationships
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS relationships (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_entity TEXT,
            to_entity TEXT,
            type TEXT,
            chapter INTEGER,
            description TEXT
        )
    """)
    for r in RELATIONSHIPS:
        cursor.execute(
            "INSERT INTO relationships (from_entity, to_entity, type, chapter, description) VALUES (?,?,?,?,?)",
            (r["from_entity"], r["to_entity"], r["type"], r["chapter"], r["description"]),
        )

    # relationship_events
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS relationship_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_entity TEXT,
            to_entity TEXT,
            chapter INTEGER,
            event_type TEXT,
            description TEXT
        )
    """)
    for ev in RELATIONSHIP_EVENTS:
        cursor.execute(
            "INSERT INTO relationship_events (from_entity, to_entity, chapter, event_type, description) VALUES (?,?,?,?,?)",
            (ev["from_entity"], ev["to_entity"], ev["chapter"], ev["event_type"], ev["description"]),
        )

    # state_changes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS state_changes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_id TEXT,
            chapter INTEGER,
            field TEXT,
            old_value TEXT,
            new_value TEXT
        )
    """)
    state_changes = [
        ("lintian", 1,"realm","phàm nhân","Luyện Khí tầng một"),
        ("lintian", 15,"realm","Luyện Khí tầng chín","Trúc Cơ sơ kỳ"),
        ("lintian", 40,"realm","Trúc Cơ đại viên mãn","Kim Đan sơ kỳ"),
        ("lintian", 80,"realm","Kim Đan sơ kỳ","Kim Đan trung kỳ"),
        ("lintian", 25,"location","Thanh Nguyên Tông","Bí cảnh Thanh Nguyên"),
        ("lintian", 50,"location","Đông Hải Tiên Thành","Hắc thị"),
        ("lintian", 75,"location","Kiếm Trủng","Động phủ long mạch"),
        ("fenglinger", 8,"realm","không rõ","Luyện Khí tầng năm"),
        ("fenglinger", 35,"realm","Luyện Khí tầng chín","Trúc Cơ sơ kỳ"),
        ("fenglinger", 70,"realm","Trúc Cơ đại viên mãn","Kim Đan sơ kỳ"),
        ("baiyujing", 25,"realm","Kim Đan sơ kỳ","Kim Đan trung kỳ"),
        ("baiyujing", 60,"realm","Kim Đan trung kỳ","Kim Đan đại viên mãn"),
        ("baiyujing", 90,"attitude","thù địch","sát ý"),
        ("qingyun", 70,"loyalty","Thái Hư Tông","Thiên Ma Giáo"),
    ]
    for entity_id, chapter, field, old_val, new_val in state_changes:
        cursor.execute(
            "INSERT INTO state_changes (entity_id, chapter, field, old_value, new_value) VALUES (?,?,?,?,?)",
            (entity_id, chapter, field, old_val, new_val),
        )

    # aliases
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aliases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entity_id TEXT,
            alias TEXT
        )
    """)
    aliases = [
        ("lintian","Trường Thanh"), ("lintian","Lâm sư đệ"),
        ("fenglinger","Linh Nhi"), ("fenglinger","Phượng sư muội"),
        ("baiyujing","Bạch thiếu chủ"), ("laodaoshi","lão đạo vô danh"),
    ]
    for entity_id, alias in aliases:
        cursor.execute("INSERT INTO aliases (entity_id, alias) VALUES (?,?)", (entity_id, alias))

    # chapter_reading_power
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chapter_reading_power (
            chapter INTEGER PRIMARY KEY,
            hook_type TEXT,
            hook_strength TEXT,
            is_transition INTEGER DEFAULT 0,
            override_count INTEGER DEFAULT 0,
            debt_balance REAL DEFAULT 0.0,
            coolpoint_patterns TEXT
        )
    """)
    hook_types = ["móc câu huyền nghi","móc câu đảo chiều","móc câu truy sát","móc câu cảm xúc","móc câu bí mật"]
    for ch in range(1, TOTAL_CHAPTERS + 1):
        strength = HOOK_STRENGTHS[min(2, max(0, int(math.sin(ch / 8) * 1.5 + 1.2)))]
        is_transition = 1 if ch % 30 in (0, 1) else 0
        override_count = random.randint(0, 2) if ch > 50 else 0
        debt = round(random.uniform(-0.5, 2.0), 2) if ch > 30 else 0.0
        cursor.execute(
            "INSERT INTO chapter_reading_power VALUES (?,?,?,?,?,?,?)",
            (ch, hook_types[ch % len(hook_types)], strength, is_transition,
             override_count, debt, json.dumps([hook_types[ch % len(hook_types)]])),
        )

    # review_metrics
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS review_metrics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            start_chapter INTEGER,
            end_chapter INTEGER,
            overall_score REAL,
            dimension_scores TEXT,
            severity_counts TEXT,
            critical_issues TEXT
        )
    """)
    for ch in range(1, TOTAL_CHAPTERS + 1):
        base = 65 + math.sin(ch / 15) * 12 + random.uniform(-5, 5)
        score = round(min(98, max(50, base)), 1)
        dims = json.dumps({"plot": round(score + random.uniform(-3, 3), 1),
                           "character": round(score + random.uniform(-3, 3), 1),
                           "pacing": round(score + random.uniform(-5, 5), 1)})
        severity = json.dumps({"high": random.randint(0, 1),
                               "medium": random.randint(0, 2),
                               "low": random.randint(0, 3)})
        critical = json.dumps([]) if score > 60 else json.dumps(["nhịp quá chậm"])
        cursor.execute(
            "INSERT INTO review_metrics (start_chapter, end_chapter, overall_score, dimension_scores, severity_counts, critical_issues) VALUES (?,?,?,?,?,?)",
            (ch, ch, score, dims, severity, critical),
        )

    # Bảng mở rộng (bảng rỗng, tránh _fetchall_safe báo lỗi)
    for table_sql in [
        "CREATE TABLE IF NOT EXISTS override_contracts (id INTEGER PRIMARY KEY AUTOINCREMENT, chapter INTEGER, status TEXT, record_type TEXT, description TEXT)",
        "CREATE TABLE IF NOT EXISTS chase_debt (id INTEGER PRIMARY KEY AUTOINCREMENT, status TEXT, updated_at TEXT)",
        "CREATE TABLE IF NOT EXISTS debt_events (id INTEGER PRIMARY KEY AUTOINCREMENT, debt_id INTEGER, chapter INTEGER)",
        "CREATE TABLE IF NOT EXISTS invalid_facts (id INTEGER PRIMARY KEY AUTOINCREMENT, status TEXT, marked_at TEXT)",
        "CREATE TABLE IF NOT EXISTS rag_query_log (id INTEGER PRIMARY KEY AUTOINCREMENT, query_type TEXT, created_at TEXT)",
        "CREATE TABLE IF NOT EXISTS tool_call_stats (id INTEGER PRIMARY KEY AUTOINCREMENT, tool_name TEXT, created_at TEXT)",
        "CREATE TABLE IF NOT EXISTS writing_checklist_scores (id INTEGER PRIMARY KEY AUTOINCREMENT, chapter INTEGER)",
        "CREATE TABLE IF NOT EXISTS story_events (id INTEGER PRIMARY KEY AUTOINCREMENT, event_id TEXT, chapter INTEGER, event_type TEXT, subject TEXT, payload_json TEXT, created_at TEXT)",
    ]:
        cursor.execute(table_sql)

    # scenes
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chapter INTEGER,
            scene_index INTEGER,
            content TEXT
        )
    """)

    # vector db (mô phỏng)
    vector_db_path = project_root / ".webnovel" / "vectors.db"
    with sqlite3.connect(str(vector_db_path)) as vconn:
        vconn.execute("""
            CREATE TABLE IF NOT EXISTS vectors (
                chunk_id TEXT PRIMARY KEY,
                chapter INTEGER,
                scene_index INTEGER,
                content TEXT,
                embedding BLOB,
                parent_chunk_id TEXT,
                chunk_type TEXT,
                source_file TEXT
            )
        """)
        for ch in range(1, TOTAL_CHAPTERS + 1):
            for scene in range(1, random.randint(2, 5)):
                vconn.execute(
                    "INSERT INTO vectors VALUES (?,?,?,?,?,?,?,?)",
                    (f"ch{ch:04d}_s{scene}", ch, scene,
                     f"Chương {ch}cảnh{scene}đoạn nội dung",
                     b"\x00" * 16, None, "scene", f"Chính-văn/Chương-{ch:04d}.md"),
                )
        vconn.commit()

    conn.commit()
    conn.close()


def generate_story_system(project_root: Path) -> None:
    story_root = project_root / ".story-system"
    for subdir in ("chapters", "volumes", "reviews", "commits", "events"):
        (story_root / subdir).mkdir(parents=True, exist_ok=True)

    # MASTER_SETTING
    (story_root / "MASTER_SETTING.json").write_text(json.dumps({
        "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING"},
        "route": {"primary_genre":"tiên hiệp dòng thăng cấp"},
        "master_constraints": {"core_tone":"nén trước bùng nổ sau"},
    }, ensure_ascii=False, indent=2), encoding="utf-8")

    # Volumes
    for vol, start, end in VOLUME_RANGES:
        (story_root / "volumes" / f"volume_{vol:03d}.json").write_text(json.dumps({
            "meta": {"contract_type": "VOLUME_BRIEF", "volume": vol},
            "chapters_range": f"{start}-{end}",
        }, ensure_ascii=False), encoding="utf-8")

    # Chapter briefs + reviews + commits
    random.seed(99)
    for ch in range(max(1, TOTAL_CHAPTERS - 15), TOTAL_CHAPTERS + 1):
        (story_root / "chapters" / f"chapter_{ch:03d}.json").write_text(json.dumps({
            "meta": {"contract_type": "CHAPTER_BRIEF", "chapter": ch},
        }, ensure_ascii=False), encoding="utf-8")

        (story_root / "reviews" / f"chapter_{ch:03d}.review.json").write_text(json.dumps({
            "meta": {"contract_type": "REVIEW_CONTRACT", "chapter": ch},
        }, ensure_ascii=False), encoding="utf-8")

        status = "accepted" if random.random() > 0.15 else "rejected"
        proj_state = "done" if status == "accepted" else "skipped"
        (story_root / "commits" / f"chapter_{ch:03d}.commit.json").write_text(json.dumps({
            "meta": {"schema_version": "story-system/v1", "chapter": ch, "status": status},
            "provenance": {"write_fact_role": "chapter_commit"},
            "projection_status": {
                "state": proj_state,
                "index": proj_state,
                "summary": proj_state,
                "memory": proj_state,
                "vector": proj_state,
            },
        }, ensure_ascii=False, indent=2), encoding="utf-8")


def generate_content_files(project_root: Path) -> None:
    for folder in ("Chính-văn", "Dàn-ý", "Thiết-lập"):
        (project_root / folder).mkdir(parents=True, exist_ok=True)

    # Chính-văn
    for ch in range(1, TOTAL_CHAPTERS + 1):
        vol = volume_for_chapter(ch)
        vol_dir = project_root / "Chính-văn" / f"Quyển {vol}"
        vol_dir.mkdir(exist_ok=True)
        content = f"# Chương {ch}\n\nLâm Trường Thanh từ từ mở mắt, linh lực lưu chuyển không ngừng trong kinh mạch.\n\n" + "Đây là nội dung chính văn mô phỏng.\n" * 10
        (vol_dir / f"Chương-{ch:04d}.md").write_text(content, encoding="utf-8")

    # Dàn-ý
    (project_root / "Dàn-ý" / "Tổng-cương.md").write_text("# Tiên Đạo Trường Thanh Tổng-cương\n\nThế giới tu tiên, thiếu niên Lâm Trường Thanh bước lên con đường tu tiên……\n", encoding="utf-8")
    for vol, _, _ in VOLUME_RANGES:
        (project_root / "Dàn-ý" / f"Quyển {vol}Dàn-ý.md").write_text(f"# Quyển {vol}Dàn-ý\n\nTình tiết tuyến chính của quyển này……\n", encoding="utf-8")

    # Thiết-lập
    (project_root / "Thiết-lập" / "Hệ thống tu luyện.md").write_text("# Hệ thống tu luyện\n\nLuyện Khí → Trúc Cơ → Kim Đan → Nguyên Anh → Hóa Thần\n", encoding="utf-8")
    (project_root / "Thiết-lập" / "Thế lực môn phái.md").write_text("# Thế lực môn phái\n\nThái Hư Tông, Thiên Ma Giáo, Đông Hải Tiên Thành……\n", encoding="utf-8")
    (project_root / "Thiết-lập" / "Danh mục pháp bảo.md").write_text("# Danh mục pháp bảo\n\nVô Cực Kiếm, Thiên Ma Phiên, Thanh Nguyên Kính……\n", encoding="utf-8")


def generate_env(project_root: Path) -> None:
    (project_root / ".env").write_text("\n".join([
        "EMBED_BASE_URL=https://api.voyageai.com/v1",
        "EMBED_MODEL=voyage-3-lite",
        "EMBED_API_KEY=demo-embed-key-xxxxx",
        "RERANK_BASE_URL=https://api.cohere.com/v2",
        "RERANK_MODEL=rerank-v3.5",
        "RERANK_API_KEY=demo-rerank-key-xxxxx",
    ]), encoding="utf-8")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    demo_root = Path(tempfile.mkdtemp(prefix="pixelwriter_demo_"))
    print(f"[mock_demo] Tạo dữ liệu mô phỏng → {demo_root}")

    generate_state(demo_root)
    generate_index_db(demo_root)
    generate_story_system(demo_root)
    generate_content_files(demo_root)
    generate_env(demo_root)

    print(f"[mock_demo] Dữ liệu đã sẵn sàng:")
    print(f"  state.json  : {demo_root / '.webnovel' / 'state.json'}")
    print(f"  index.db    : {demo_root / '.webnovel' / 'index.db'}")
    print(f"  vectors.db  : {demo_root / '.webnovel' / 'vectors.db'}")
    print(f"  .story-system/commits: {len(list((demo_root / '.story-system' / 'commits').glob('*.json')))} files")
    print(f"  Chính-văn/        : {sum(1 for _ in (demo_root / 'Chính-văn').rglob('*.md'))} chapters")
    print()

    # Khởi động
    plugin_root = Path(__file__).resolve().parents[3]
    scripts_dir = plugin_root / "scripts"
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    if str(plugin_root) not in sys.path:
        sys.path.insert(0, str(plugin_root))

    from dashboard.app import create_app

    app = create_app(demo_root)

    import uvicorn

    print("[mock_demo] Khởi động Dashboard → http://localhost:8765")
    print("[mock_demo] Ctrl+C Dừng\n")

    try:
        uvicorn.run(app, host="0.0.0.0", port=8765, log_level="info")
    finally:
        print(f"\n[mock_demo] Dọn thư mục tạm: {demo_root}")
        shutil.rmtree(demo_root, ignore_errors=True)


if __name__ == "__main__":
    main()
