#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
RAG Adapter - module thích ứng tìm kiếm RAG

Đóng gói chức năng tìm kiếm vector:
- Nhúng vector (gọi Modal API)
- Tìm kiếm ngữ nghĩa
- Xếp hạng lại
- Tìm kiếm lai (vector + BM25)
"""

import asyncio
import sqlite3
import json
import math
import logging
import shutil
from pathlib import Path

from runtime_compat import enable_windows_utf8_stdio
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from collections import Counter
import re
from contextlib import contextmanager
import itertools
import time
from datetime import datetime

from .config import get_config
from .api_client import get_client
from .index_manager import IndexManager
from .query_router import QueryRouter
from .observability import safe_append_perf_timing, safe_log_tool_call
from .text_utils import extract_query_ngrams, normalize_nfc, tokenize_for_bm25


logger = logging.getLogger(__name__)

RAG_SCHEMA_VERSION = "2"
VECTOR_REQUIRED_COLUMNS = (
    "chunk_id",
    "chapter",
    "scene_index",
    "content",
    "embedding",
    "parent_chunk_id",
    "chunk_type",
    "source_file",
    "created_at",
)


@dataclass
class SearchResult:
    """Kết quả tìm kiếm"""
    chunk_id: str
    chapter: int
    scene_index: int
    content: str
    score: float
    source: str  # "vector" | "bm25" | "hybrid"
    parent_chunk_id: str | None = None
    chunk_type: str | None = None
    source_file: str | None = None


class RAGAdapter:
    """Bộ thích ứng tìm kiếm RAG"""

    def __init__(self, config=None):
        self.config = config or get_config()
        self.api_client = get_client(config)
        self.index_manager = IndexManager(self.config)
        self.query_router = QueryRouter()
        self._degraded_mode_reason: Optional[str] = None
        self._init_db()

    @property
    def degraded_mode_reason(self) -> Optional[str]:
        return self._degraded_mode_reason

    def _update_degraded_mode(self) -> None:
        self._degraded_mode_reason = None
        embed_client = getattr(self.api_client, "_embed_client", None)
        status = getattr(embed_client, "last_error_status", None)
        if status == 401:
            self._degraded_mode_reason = "embedding_auth_failed"

    def _init_db(self):
        """Khởi tạo cơ sở dữ liệu vector"""
        self.config.ensure_dirs()
        needs_migration, existing_cols = self._inspect_vectors_schema()
        if needs_migration:
            backup_path = self._backup_vector_db(reason="schema_migration")
            try:
                with self._get_conn() as conn:
                    cursor = conn.cursor()
                    self._rebuild_vectors_table(cursor, existing_cols)
                    conn.commit()
                logger.warning(
                    "Đã di trú cấu trúc bảng vectors (sao lưu: %s)",
                    str(backup_path),
                )
            except Exception:
                try:
                    self._restore_vector_db_from_backup(backup_path)
                    logger.error("Di trú bảng vectors thất bại, đã khôi phục từ bản sao lưu: %s", str(backup_path))
                except Exception as restore_exc:
                    logger.exception("Di trú bảng vectors thất bại và khôi phục bản sao lưu cũng thất bại: %s", restore_exc)
                raise

        with self._get_conn() as conn:
            cursor = conn.cursor()
            self._ensure_schema_meta(cursor)
            self._ensure_tables(cursor)
            conn.commit()

    def _table_exists(self, cursor, table_name: str) -> bool:
        cursor.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
            (table_name,),
        )
        return cursor.fetchone() is not None

    def _table_columns(self, cursor, table_name: str) -> set[str]:
        cursor.execute(f"PRAGMA table_info({table_name})")
        return {row[1] for row in cursor.fetchall()}

    def _inspect_vectors_schema(self) -> tuple[bool, set[str]]:
        with self._get_conn() as conn:
            cursor = conn.cursor()
            if not self._table_exists(cursor, "vectors"):
                return False, set()
            cols = self._table_columns(cursor, "vectors")
            required_cols = set(VECTOR_REQUIRED_COLUMNS)
            return (not required_cols.issubset(cols), cols)

    def _backup_vector_db(self, reason: str) -> Path:
        db_path = Path(self.config.vector_db)
        if not db_path.exists():
            raise FileNotFoundError(f"vectors.db không tồn tại: {db_path}")
        backup_dir = self.config.webnovel_dir / "backups"
        backup_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = backup_dir / f"vectors.db.{reason}.v{RAG_SCHEMA_VERSION}.{timestamp}.bak"
        shutil.copy2(db_path, backup_path)
        return backup_path

    def _restore_vector_db_from_backup(self, backup_path: Path) -> None:
        db_path = Path(self.config.vector_db)
        shutil.copy2(backup_path, db_path)

    def _rebuild_vectors_table(self, cursor, existing_cols: set[str]) -> None:
        if not self._table_exists(cursor, "vectors"):
            return

        cursor.execute("DROP TABLE IF EXISTS vectors_migrating")
        cursor.execute("""
            CREATE TABLE vectors_migrating (
                chunk_id TEXT PRIMARY KEY,
                chapter INTEGER,
                scene_index INTEGER,
                content TEXT,
                embedding BLOB,
                parent_chunk_id TEXT,
                chunk_type TEXT DEFAULT 'scene',
                source_file TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        copy_columns = [
            col
            for col in VECTOR_REQUIRED_COLUMNS
            if col in existing_cols
        ]
        if copy_columns:
            cols_sql = ", ".join(copy_columns)
            cursor.execute(
                f"INSERT OR REPLACE INTO vectors_migrating ({cols_sql}) SELECT {cols_sql} FROM vectors"
            )

        cursor.execute("DROP TABLE vectors")
        cursor.execute("ALTER TABLE vectors_migrating RENAME TO vectors")

    def _ensure_schema_meta(self, cursor) -> None:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rag_schema_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute(
            """
            INSERT INTO rag_schema_meta (key, value, updated_at)
            VALUES ('schema_version', ?, CURRENT_TIMESTAMP)
            ON CONFLICT(key) DO UPDATE SET
                value = excluded.value,
                updated_at = CURRENT_TIMESTAMP
            """,
            (RAG_SCHEMA_VERSION,),
        )

    def _ensure_tables(self, cursor) -> None:
        # Bảng lưu vector
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vectors (
                chunk_id TEXT PRIMARY KEY,
                chapter INTEGER,
                scene_index INTEGER,
                content TEXT,
                embedding BLOB,
                parent_chunk_id TEXT,
                chunk_type TEXT DEFAULT 'scene',
                source_file TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Bảng chỉ mục đảo BM25
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS bm25_index (
                term TEXT,
                chunk_id TEXT,
                tf REAL,
                PRIMARY KEY (term, chunk_id)
            )
        """)

        # Bảng thống kê tài liệu
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS doc_stats (
                chunk_id TEXT PRIMARY KEY,
                doc_length INTEGER
            )
        """)

        # Tạo chỉ mục
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_vectors_chapter ON vectors(chapter)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_vectors_parent ON vectors(parent_chunk_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_vectors_type ON vectors(chunk_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_bm25_term ON bm25_index(term)")

    @contextmanager
    def _get_conn(self):
        """Lấy kết nối cơ sở dữ liệu (bảo đảm đóng lại, tránh rò handle tệp trên Windows)"""
        conn = sqlite3.connect(str(self.config.vector_db))
        try:
            yield conn
        finally:
            conn.close()

    def _get_vectors_count(self) -> int:
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM vectors")
            row = cursor.fetchone()
            return int(row[0] or 0) if row else 0

    def _get_recent_chunk_ids(
        self,
        limit: int,
        chunk_type: str | None = None,
        chapter: int | None = None,
    ) -> List[str]:
        if limit <= 0:
            return []
        with self._get_conn() as conn:
            cursor = conn.cursor()
            if chunk_type and chapter is not None:
                cursor.execute(
                    """
                    SELECT chunk_id
                    FROM vectors
                    WHERE chunk_type = ? AND chapter <= ?
                    ORDER BY chapter DESC, scene_index DESC
                    LIMIT ?
                """,
                    (chunk_type, int(chapter), int(limit)),
                )
            elif chunk_type:
                cursor.execute(
                    """
                    SELECT chunk_id
                    FROM vectors
                    WHERE chunk_type = ?
                    ORDER BY chapter DESC, scene_index DESC
                    LIMIT ?
                """,
                    (chunk_type, int(limit)),
                )
            elif chapter is not None:
                cursor.execute(
                    """
                    SELECT chunk_id
                    FROM vectors
                    WHERE chapter <= ?
                    ORDER BY chapter DESC, scene_index DESC
                    LIMIT ?
                """,
                    (int(chapter), int(limit)),
                )
            else:
                cursor.execute(
                    "SELECT chunk_id FROM vectors ORDER BY chapter DESC, scene_index DESC LIMIT ?",
                    (int(limit),),
                )
            return [str(r[0]) for r in cursor.fetchall() if r and r[0]]

    def _fetch_vectors_by_chunk_ids(self, chunk_ids: List[str]) -> List[Tuple]:
        if not chunk_ids:
            return []

        # SQLite giới hạn số tham số (mặc định 999), nên truy vấn theo từng mảnh
        def _chunks(xs: List[str], size: int = 500):
            it = iter(xs)
            while True:
                batch = list(itertools.islice(it, size))
                if not batch:
                    break
                yield batch

        rows: List[Tuple] = []
        with self._get_conn() as conn:
            cursor = conn.cursor()
            for batch in _chunks(chunk_ids):
                placeholders = ",".join(["?"] * len(batch))
                cursor.execute(
                    f"SELECT chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file FROM vectors WHERE chunk_id IN ({placeholders})",
                    tuple(batch),
                )
                rows.extend(cursor.fetchall())
        return rows

    def _vector_search_rows(
        self,
        query_embedding: List[float],
        rows: List[Tuple],
        *,
        top_k: int,
    ) -> List[SearchResult]:
        results: List[SearchResult] = []
        for row in rows:
            (
                chunk_id,
                chapter,
                scene_index,
                content,
                embedding_bytes,
                parent_chunk_id,
                chunk_type,
                source_file,
            ) = row
            if not embedding_bytes:
                continue
            embedding = self._deserialize_embedding(embedding_bytes)
            score = self._cosine_similarity(query_embedding, embedding)
            results.append(
                SearchResult(
                    chunk_id=chunk_id,
                    chapter=chapter,
                    scene_index=scene_index,
                    content=content,
                    score=score,
                    source="vector",
                    parent_chunk_id=parent_chunk_id,
                    chunk_type=chunk_type,
                    source_file=source_file,
                )
            )

        results.sort(key=lambda x: x.score, reverse=True)
        return results[:top_k]

    # ==================== Lưu trữ vector ====================

    async def store_chunks(self, chunks: List[Dict]) -> int:
        """
        Lưu vector của các lát cắt cảnh

        Định dạng chunks:
        [
            {
                "chapter": 100,
                "scene_index": 1,
                "content": "Nội dung cảnh...",
                "chunk_type": "scene",
                "parent_chunk_id": "ch0100_summary",
                "source_file": "Chính-văn/Chương-0100.md#scene_1"
            }
        ]

        Trả về số lượng đã lưu
        """
        if not chunks:
            return 0

        # Tách nội dung để nhúng
        contents = [c.get("content", "") for c in chunks]

        # Gọi API lấy vector nhúng (có thể có None, nghĩa là thất bại)
        embeddings = await self.api_client.embed_batch(contents)

        if not embeddings:
            return 0

        # Lưu vào cơ sở dữ liệu (bỏ qua chunk nhúng thất bại)
        stored = 0
        skipped = 0
        errors = []
        with self._get_conn() as conn:
            cursor = conn.cursor()

            for chunk, embedding in zip(chunks, embeddings):
                chunk_type = chunk.get("chunk_type") or "scene"
                chunk_id = chunk.get("chunk_id")
                if not chunk_id:
                    if chunk_type == "summary":
                        chunk_id = f"ch{int(chunk['chapter']):04d}_summary"
                    else:
                        chunk_id = f"ch{int(chunk['chapter']):04d}_s{int(chunk['scene_index'])}"

                if embedding is None:
                    # Nhúng thất bại: vẫn ghi vào vectors (embedding rỗng) và chỉ mục BM25, để dùng cho tìm kiếm BM25 và dựng lại
                    skipped += 1
                    embedding_bytes = b""
                else:
                    embedding_bytes = self._serialize_embedding(embedding)

                cursor.execute("""
                    INSERT OR REPLACE INTO vectors
                    (chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    chunk_id,
                    chunk["chapter"],
                    chunk.get("scene_index", 0) if chunk_type == "scene" else 0,
                    chunk.get("content", ""),
                    embedding_bytes,
                    chunk.get("parent_chunk_id"),
                    chunk_type,
                    chunk.get("source_file"),
                ))

                # Đồng thời cập nhật chỉ mục BM25
                try:
                    self._update_bm25_index(cursor, chunk_id, chunk.get("content", ""))
                except Exception as e:
                    errors.append(f"BM25 index failed for {chunk_id}: {e}")

                if embedding is not None:
                    stored += 1

            try:
                conn.commit()
            except Exception as e:
                logger.error("SQLite commit failed: %s", e)
                errors.append(f"SQLite commit failed: {e}")

        # In nhật ký cảnh báo
        if skipped > 0:
            logger.warning(
                "Vector embedding: %s stored, %s skipped (embedding failed)",
                stored,
                skipped,
            )
        if errors:

            for err in errors[:5]:  # Hiển thị tối đa 5 mục
                logger.warning("%s", err)

        return stored

    def _serialize_embedding(self, embedding: List[float]) -> bytes:
        """Tuần tự hóa vector"""
        import struct
        return struct.pack(f"{len(embedding)}f", *embedding)

    def _deserialize_embedding(self, data: bytes) -> List[float]:
        """Giải tuần tự vector"""
        import struct
        count = len(data) // 4
        return list(struct.unpack(f"{count}f", data))

    def _log_query(
        self,
        query: str,
        query_type: str,
        results: List[SearchResult],
        latency_ms: int,
        chapter: int | None = None,
    ) -> None:
        try:
            hit_sources = Counter([r.chunk_type or "unknown" for r in results])
            self.index_manager.log_rag_query(
                query=query,
                query_type=query_type,
                results_count=len(results),
                hit_sources=json.dumps(hit_sources, ensure_ascii=False),
                latency_ms=latency_ms,
                chapter=chapter,
            )
        except Exception as exc:
            logger.warning("failed to log rag query: %s", exc)

    # ==================== Chỉ mục BM25 ====================

    def _tokenize(self, text: str) -> List[str]:
        """Phân tách từ cho BM25 (CJK theo ký tự, tiếng Việt/Latin giữ nguyên từ có dấu)."""
        return tokenize_for_bm25(text)

    def rebuild_bm25_index(self) -> Dict[str, int]:
        """Xây dựng lại toàn bộ chỉ mục BM25 và doc_stats từ bảng vectors.

        Nếu bảng vectors trống (dự án lập chỉ mục bằng bản cũ khi chưa có embedding) thì không
        có nội dung gốc để dựng lại, nên giữ nguyên chỉ mục hiện có.
        """
        with self._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT chunk_id, content FROM vectors")
            rows = cursor.fetchall()
            if not rows:
                cursor.execute("SELECT COUNT(DISTINCT term) FROM bm25_index")
                return {"rebuilt_chunks": 0, "distinct_terms": int(cursor.fetchone()[0] or 0)}

            cursor.execute("DELETE FROM bm25_index")
            cursor.execute("DELETE FROM doc_stats")

            rebuilt_chunks = 0
            for chunk_id, content in rows:
                if not chunk_id:
                    continue
                self._update_bm25_index(cursor, str(chunk_id), str(content or ""))
                rebuilt_chunks += 1

            cursor.execute("SELECT COUNT(DISTINCT term) FROM bm25_index")
            distinct_row = cursor.fetchone()
            distinct_terms = int(distinct_row[0] or 0) if distinct_row else 0
            conn.commit()

        return {
            "rebuilt_chunks": rebuilt_chunks,
            "distinct_terms": distinct_terms,
        }

    def _update_bm25_index(self, cursor, chunk_id: str, content: str):
        """Cập nhật chỉ mục BM25"""
        # Xóa chỉ mục cũ
        cursor.execute("DELETE FROM bm25_index WHERE chunk_id = ?", (chunk_id,))
        cursor.execute("DELETE FROM doc_stats WHERE chunk_id = ?", (chunk_id,))

        # Tách từ
        tokens = self._tokenize(content)
        doc_length = len(tokens)

        # Tính tần suất từ
        tf_counter = Counter(tokens)

        # Chèn chỉ mục đảo
        for term, count in tf_counter.items():
            tf = count / doc_length if doc_length > 0 else 0
            cursor.execute("""
                INSERT INTO bm25_index (term, chunk_id, tf)
                VALUES (?, ?, ?)
            """, (term, chunk_id, tf))

        # Cập nhật thống kê tài liệu
        cursor.execute("""
            INSERT INTO doc_stats (chunk_id, doc_length)
            VALUES (?, ?)
        """, (chunk_id, doc_length))

    # ==================== Tìm kiếm vector ====================

    async def vector_search(
        self,
        query: str,
        top_k: int = None,
        chunk_type: str | None = None,
        log_query: bool = True,
        chapter: int | None = None,
    ) -> List[SearchResult]:
        """Tìm kiếm theo độ tương đồng vector"""
        top_k = top_k or self.config.vector_top_k
        start_time = time.perf_counter()

        # Lấy vector của truy vấn
        query_embeddings = await self.api_client.embed([query])
        if not query_embeddings:
            self._update_degraded_mode()
            return []

        self._degraded_mode_reason = None

        query_embedding = query_embeddings[0]

        # Đọc mọi vector từ cơ sở dữ liệu và tính độ tương đồng
        with self._get_conn() as conn:
            cursor = conn.cursor()
            if chunk_type and chapter is not None:
                cursor.execute(
                    """
                    SELECT chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file
                    FROM vectors
                    WHERE chunk_type = ? AND chapter <= ?
                """,
                    (chunk_type, int(chapter)),
                )
            elif chunk_type:
                cursor.execute(
                    "SELECT chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file FROM vectors WHERE chunk_type = ?",
                    (chunk_type,),
                )
            elif chapter is not None:
                cursor.execute(
                    """
                    SELECT chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file
                    FROM vectors
                    WHERE chapter <= ?
                """,
                    (int(chapter),),
                )
            else:
                cursor.execute(
                    "SELECT chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file FROM vectors"
                )

            results = []
            for row in cursor.fetchall():
                (
                    chunk_id,
                    chapter,
                    scene_index,
                    content,
                    embedding_bytes,
                    parent_chunk_id,
                    chunk_type_value,
                    source_file,
                ) = row
                if not embedding_bytes:
                    continue
                embedding = self._deserialize_embedding(embedding_bytes)

                # Tính độ tương đồng cosine
                score = self._cosine_similarity(query_embedding, embedding)

                results.append(SearchResult(
                    chunk_id=chunk_id,
                    chapter=chapter,
                    scene_index=scene_index,
                    content=content,
                    score=score,
                    source="vector",
                    parent_chunk_id=parent_chunk_id,
                    chunk_type=chunk_type_value,
                    source_file=source_file,
                ))

        # Sắp xếp và trả về top_k
        results.sort(key=lambda x: x.score, reverse=True)
        results = results[:top_k]
        if log_query:
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            self._log_query(query, "vector", results, latency_ms, chapter=chapter)
        return results

    def _cosine_similarity(self, a: List[float], b: List[float]) -> float:
        """Tính độ tương đồng cosine"""
        dot_product = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(x * x for x in b))
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return dot_product / (norm_a * norm_b)

    # ==================== Tìm kiếm BM25 ====================

    def bm25_search(
        self,
        query: str,
        top_k: int = None,
        k1: float = 1.5,
        b: float = 0.75,
        chunk_type: str | None = None,
        log_query: bool = True,
        chapter: int | None = None,
    ) -> List[SearchResult]:
        """Tìm kiếm từ khóa BM25"""
        top_k = top_k or self.config.bm25_top_k
        start_time = time.perf_counter()

        query_terms = self._tokenize(query)
        if not query_terms:
            return []

        with self._get_conn() as conn:
            cursor = conn.cursor()

            # Lấy tổng số tài liệu và độ dài trung bình
            cursor.execute("SELECT COUNT(*), AVG(doc_length) FROM doc_stats")
            row = cursor.fetchone()
            total_docs = row[0] or 1
            avg_doc_length = row[1] or 1

            # Tính điểm BM25 của từng tài liệu
            doc_scores = {}

            for term in set(query_terms):
                # Lấy các tài liệu chứa từ này
                cursor.execute("""
                    SELECT b.chunk_id, b.tf, d.doc_length
                    FROM bm25_index b
                    JOIN doc_stats d ON b.chunk_id = d.chunk_id
                    WHERE b.term = ?
                """, (term,))

                docs_with_term = cursor.fetchall()
                df = len(docs_with_term)

                if df == 0:
                    continue

                # IDF
                idf = math.log((total_docs - df + 0.5) / (df + 0.5) + 1)

                for chunk_id, tf, doc_length in docs_with_term:
                    # Công thức BM25
                    score = idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * doc_length / avg_doc_length))

                    if chunk_id not in doc_scores:
                        doc_scores[chunk_id] = 0
                    doc_scores[chunk_id] += score

            # Lấy nội dung tài liệu
            results = []
            for chunk_id, score in doc_scores.items():
                if chunk_type and chapter is not None:
                    cursor.execute(
                        """
                        SELECT chapter, scene_index, content, parent_chunk_id, chunk_type, source_file
                        FROM vectors
                        WHERE chunk_id = ? AND chunk_type = ? AND chapter <= ?
                    """,
                        (chunk_id, chunk_type, int(chapter)),
                    )
                elif chunk_type:
                    cursor.execute(
                        """
                        SELECT chapter, scene_index, content, parent_chunk_id, chunk_type, source_file
                        FROM vectors
                        WHERE chunk_id = ? AND chunk_type = ?
                    """,
                        (chunk_id, chunk_type),
                    )
                elif chapter is not None:
                    cursor.execute(
                        """
                        SELECT chapter, scene_index, content, parent_chunk_id, chunk_type, source_file
                        FROM vectors
                        WHERE chunk_id = ? AND chapter <= ?
                    """,
                        (chunk_id, int(chapter)),
                    )
                else:
                    cursor.execute(
                        """
                        SELECT chapter, scene_index, content, parent_chunk_id, chunk_type, source_file
                        FROM vectors
                        WHERE chunk_id = ?
                    """,
                        (chunk_id,),
                    )
                row = cursor.fetchone()
                if row:
                    results.append(SearchResult(
                        chunk_id=chunk_id,
                        chapter=row[0],
                        scene_index=row[1],
                        content=row[2],
                        score=score,
                        source="bm25",
                        parent_chunk_id=row[3],
                        chunk_type=row[4],
                        source_file=row[5],
                    ))

        results.sort(key=lambda x: x.score, reverse=True)
        results = results[:top_k]
        if log_query:
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            self._log_query(query, "bm25", results, latency_ms, chapter=chapter)
        return results

    def _extract_query_seed_entities(self, query: str) -> List[str]:
        """Trích xuất thực thể hạt giống từ truy vấn (qua bí danh, ID và khớp văn bản)."""
        max_entities = int(self.config.graph_rag_max_expanded_entities)
        if max_entities <= 0:
            return []

        tokens = extract_query_ngrams(query)
        entity_ids: List[str] = []
        for token in tokens:
            if len(entity_ids) >= max_entities:
                break

            # 1) Khớp theo bí danh
            alias_hits = self.index_manager.get_entities_by_alias(token)
            for hit in alias_hits:
                entity_id = str(hit.get("id") or "").strip()
                if entity_id and entity_id not in entity_ids:
                    entity_ids.append(entity_id)

            if len(entity_ids) >= max_entities:
                break

            # 2) Khớp trực tiếp theo ID thực thể
            entity = self.index_manager.get_entity(token)
            if entity:
                entity_id = str(entity.get("id") or "").strip()
                if entity_id and entity_id not in entity_ids:
                    entity_ids.append(entity_id)

        if len(entity_ids) < max_entities and hasattr(self.index_manager, "find_entities_in_text"):
            remaining = max_entities - len(entity_ids)
            for hit in self.index_manager.find_entities_in_text(query, limit=remaining):
                entity_id = str(hit.get("id") or "").strip()
                if entity_id and entity_id not in entity_ids:
                    entity_ids.append(entity_id)
                if len(entity_ids) >= max_entities:
                    break

        return entity_ids[:max_entities]

    def _normalize_entity_ids(self, candidates: List[str]) -> List[str]:
        """Chuẩn hóa ứng viên thực thể đầu vào (tên/biệt danh/ID) thành danh sách ID thực thể."""
        ids: List[str] = []
        for token in candidates:
            candidate = str(token or "").strip()
            if not candidate:
                continue
            direct = self.index_manager.get_entity(candidate)
            if direct and direct.get("id"):
                entity_id = str(direct.get("id"))
                if entity_id not in ids:
                    ids.append(entity_id)
                continue

            for hit in self.index_manager.get_entities_by_alias(candidate):
                entity_id = str(hit.get("id") or "").strip()
                if entity_id and entity_id not in ids:
                    ids.append(entity_id)
        return ids[: int(self.config.graph_rag_max_expanded_entities)]

    def _expand_related_entities(self, seed_entities: List[str], hops: int | None = None) -> List[str]:
        """Mở rộng thực thể liên quan dựa trên đồ thị quan hệ."""
        max_entities = int(self.config.graph_rag_max_expanded_entities)
        hops = max(1, int(hops or self.config.graph_rag_expand_hops))
        expanded: List[str] = []
        for seed in seed_entities:
            if seed not in expanded:
                expanded.append(seed)
            if len(expanded) >= max_entities:
                break
            graph = self.index_manager.build_relationship_subgraph(
                center_entity=seed,
                depth=hops,
                top_edges=max(20, int(self.config.graph_rag_candidate_limit)),
            )
            for node in graph.get("nodes", []):
                entity_id = str(node.get("id") or "").strip()
                if entity_id and entity_id not in expanded:
                    expanded.append(entity_id)
                if len(expanded) >= max_entities:
                    break
            if len(expanded) >= max_entities:
                break
        return expanded[:max_entities]

    def _collect_graph_candidate_chunk_ids(
        self,
        entity_ids: List[str],
        *,
        chapter: int | None = None,
        limit: int | None = None,
    ) -> List[str]:
        """Lọc chunk ứng viên trong kho vector theo tên/biệt danh thực thể."""
        if not entity_ids:
            return []

        limit = int(limit or self.config.graph_rag_candidate_limit)
        entity_terms: Dict[str, set[str]] = {}
        for entity_id in entity_ids:
            terms: set[str] = set()
            entity = self.index_manager.get_entity(entity_id)
            if entity:
                canonical_name = str(entity.get("canonical_name") or "").strip()
                if canonical_name:
                    terms.add(canonical_name)
            for alias in self.index_manager.get_entity_aliases(entity_id):
                alias_text = str(alias or "").strip()
                if alias_text:
                    terms.add(alias_text)
            if terms:
                entity_terms[entity_id] = terms

        if not entity_terms:
            return []

        with self._get_conn() as conn:
            cursor = conn.cursor()
            if chapter is None:
                cursor.execute(
                    "SELECT chunk_id, chapter, content FROM vectors ORDER BY chapter DESC, scene_index DESC"
                )
            else:
                cursor.execute(
                    """
                    SELECT chunk_id, chapter, content
                    FROM vectors
                    WHERE chapter <= ?
                    ORDER BY chapter DESC, scene_index DESC
                """,
                    (int(chapter),),
                )
            rows = cursor.fetchall()

        scored: List[Tuple[str, int, int]] = []
        for chunk_id, chapter_no, content in rows:
            text = str(content or "")
            if not text:
                continue
            text_cf = normalize_nfc(text).casefold()
            hit_score = 0
            for terms in entity_terms.values():
                hit_score += sum(
                    1
                    for term in terms
                    if term and normalize_nfc(term).casefold() in text_cf
                )
            if hit_score > 0:
                scored.append((str(chunk_id), int(chapter_no or 0), hit_score))

        scored.sort(key=lambda x: (x[2], x[1]), reverse=True)
        return [chunk_id for chunk_id, _chapter, _score in scored[:limit]]

    async def _vector_search_by_chunk_ids(
        self,
        query: str,
        chunk_ids: List[str],
        *,
        top_k: int,
        chunk_type: str | None = None,
    ) -> List[SearchResult]:
        """Tìm kiếm vector trong phạm vi chunk ứng viên chỉ định."""
        if not chunk_ids:
            return []

        query_embeddings = await self.api_client.embed([query])
        if not query_embeddings:
            self._update_degraded_mode()
            return []
        self._degraded_mode_reason = None

        query_embedding = query_embeddings[0]
        rows = await asyncio.to_thread(self._fetch_vectors_by_chunk_ids, chunk_ids)
        if chunk_type:
            rows = [r for r in rows if len(r) > 6 and r[6] == chunk_type]
        return await asyncio.to_thread(
            self._vector_search_rows,
            query_embedding,
            rows,
            top_k=top_k,
        )

    def _apply_graph_priors(
        self,
        result: SearchResult,
        *,
        seed_terms: set[str],
        related_terms: set[str],
        max_chapter: int,
    ) -> float:
        """Cộng điểm tiên nghiệm cho ứng viên từ đồ thị."""
        score = float(result.score)
        content = str(result.content or "")
        content_cf = normalize_nfc(content).casefold()

        if any(term and normalize_nfc(term).casefold() in content_cf for term in seed_terms):
            score += float(self.config.graph_rag_boost_same_entity)
        elif any(term and normalize_nfc(term).casefold() in content_cf for term in related_terms):
            score += float(self.config.graph_rag_boost_related_entity)

        if max_chapter > 0 and result.chapter is not None:
            gap = max(0, max_chapter - int(result.chapter))
            recency = max(0.0, 1.0 - min(gap, 100) / 100.0)
            score += recency * float(self.config.graph_rag_boost_recency)

        return score

    async def graph_hybrid_search(
        self,
        query: str,
        top_k: int = 5,
        *,
        chunk_type: str | None = None,
        chapter: int | None = None,
        center_entities: Optional[List[str]] = None,
        log_query: bool = True,
    ) -> List[SearchResult]:
        """
        Tìm kiếm lai có đồ thị tăng cường:
        1) Chạy hybrid sẵn có làm lượt truy hồi cơ sở;
        2) Mở rộng ứng viên dựa trên đồ thị quan hệ thực thể;
        3) Tính lại vector + hòa trộn điểm tiên nghiệm từ đồ thị;
        4) Rerank ra kết quả cuối cùng.
        """
        start_time = time.perf_counter()

        base_results = await self.hybrid_search(
            query=query,
            vector_top_k=max(top_k * 3, int(self.config.vector_top_k)),
            bm25_top_k=max(top_k * 3, int(self.config.bm25_top_k)),
            rerank_top_n=max(top_k * 2, int(self.config.rerank_top_n)),
            chunk_type=chunk_type,
            chapter=chapter,
            log_query=False,
        )
        if not bool(self.config.graph_rag_enabled):
            final = list(base_results)[:top_k]
            if log_query:
                latency_ms = int((time.perf_counter() - start_time) * 1000)
                self._log_query(query, "graph_hybrid_fallback", final, latency_ms, chapter=chapter)
            return final

        seeds = self._normalize_entity_ids([s for s in (center_entities or []) if str(s).strip()])
        if not seeds:
            seeds = self._extract_query_seed_entities(query)

        if not seeds:
            final = list(base_results)[:top_k]
            if log_query:
                latency_ms = int((time.perf_counter() - start_time) * 1000)
                self._log_query(query, "graph_hybrid_no_seed", final, latency_ms, chapter=chapter)
            return final

        expanded_entities = self._expand_related_entities(seeds)
        candidate_chunk_ids = self._collect_graph_candidate_chunk_ids(
            expanded_entities,
            chapter=chapter,
            limit=max(top_k * 8, int(self.config.graph_rag_candidate_limit)),
        )

        graph_vector_results = await self._vector_search_by_chunk_ids(
            query,
            candidate_chunk_ids,
            top_k=max(top_k * 4, int(self.config.rerank_top_n) * 2),
            chunk_type=chunk_type,
        )

        # Dựng tập thuật ngữ thực thể để tính điểm tiên nghiệm
        seed_terms: set[str] = set()
        related_terms: set[str] = set()
        for idx, entity_id in enumerate(expanded_entities):
            entity = self.index_manager.get_entity(entity_id)
            canonical_name = str((entity or {}).get("canonical_name") or "").strip()
            aliases = [str(a).strip() for a in self.index_manager.get_entity_aliases(entity_id)]
            terms = {t for t in [canonical_name, *aliases] if t}
            if idx < len(seeds):
                seed_terms.update(terms)
            else:
                related_terms.update(terms)

        max_chapter = 0
        try:
            max_chapter = int(self.get_stats().get("max_chapter") or 0)
        except Exception:
            max_chapter = 0
        if chapter is not None:
            try:
                max_chapter = int(chapter)
            except (TypeError, ValueError):
                pass

        merged: Dict[str, SearchResult] = {}
        for result in base_results:
            result.source = "graph_hybrid"
            merged[result.chunk_id] = result

        for result in graph_vector_results:
            adjusted = self._apply_graph_priors(
                result,
                seed_terms=seed_terms,
                related_terms=related_terms,
                max_chapter=max_chapter,
            )
            result.score = adjusted
            result.source = "graph_hybrid"
            existing = merged.get(result.chunk_id)
            if existing is None or result.score > existing.score:
                merged[result.chunk_id] = result

        sorted_candidates = sorted(merged.values(), key=lambda r: r.score, reverse=True)
        candidates = sorted_candidates[: max(top_k * 3, int(self.config.rerank_top_n) * 2)]
        if not candidates:
            if log_query:
                latency_ms = int((time.perf_counter() - start_time) * 1000)
                self._log_query(query, "graph_hybrid", [], latency_ms, chapter=chapter)
            return []

        rerank_top_n = max(top_k, int(self.config.rerank_top_n))
        rerank_input = [c.content for c in candidates]
        rerank_results = await self.api_client.rerank(query, rerank_input, top_n=rerank_top_n)

        final_results: List[SearchResult] = []
        if rerank_results:
            for item in rerank_results:
                idx = int(item.get("index", 0))
                if idx < 0 or idx >= len(candidates):
                    continue
                picked = candidates[idx]
                picked.score = float(item.get("relevance_score", picked.score))
                picked.source = "graph_hybrid"
                final_results.append(picked)
        else:
            final_results = candidates[:rerank_top_n]

        final_results = final_results[:top_k]
        if log_query:
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            self._log_query(query, "graph_hybrid", final_results, latency_ms, chapter=chapter)
        return final_results

    async def search(
        self,
        query: str,
        top_k: int = 5,
        *,
        strategy: str = "auto",
        chunk_type: str | None = None,
        chapter: int | None = None,
        center_entities: Optional[List[str]] = None,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """Cửa vào tìm kiếm thống nhất."""
        strategy = str(strategy or "auto").lower()
        if filters and chapter is None:
            try:
                chapter = int((filters or {}).get("to_chapter") or 0) or None
            except (TypeError, ValueError):
                chapter = None

        if strategy == "auto":
            intent_payload = self.query_router.route_intent(query)
            if bool(self.config.graph_rag_enabled) and bool(intent_payload.get("needs_graph")):
                strategy = "graph_hybrid"
                if not center_entities:
                    center_entities = list(intent_payload.get("entities") or [])
            else:
                strategy = "hybrid"

        if strategy not in {"vector", "bm25", "backtrack", "graph_hybrid", "hybrid"}:
            # Chiến lược không rõ thì hạ về hybrid, tránh đứt quãng vì nơi gọi truyền sai tham số.
            strategy = "hybrid"

        if strategy == "vector":
            return await self.vector_search(query, top_k=top_k, chunk_type=chunk_type, chapter=chapter)
        if strategy == "bm25":
            return self.bm25_search(query, top_k=top_k, chunk_type=chunk_type, chapter=chapter)
        if strategy == "backtrack":
            return await self.search_with_backtrack(query, top_k=top_k)
        if strategy == "graph_hybrid":
            return await self.graph_hybrid_search(
                query=query,
                top_k=top_k,
                chunk_type=chunk_type,
                chapter=chapter,
                center_entities=center_entities,
            )
        return await self.hybrid_search(
            query=query,
            vector_top_k=top_k,
            bm25_top_k=top_k,
            rerank_top_n=top_k,
            chunk_type=chunk_type,
            chapter=chapter,
        )

    # ==================== Tìm kiếm lai ====================

    async def hybrid_search(
        self,
        query: str,
        vector_top_k: int = None,
        bm25_top_k: int = None,
        rerank_top_n: int = None,
        chunk_type: str | None = None,
        chapter: int | None = None,
        log_query: bool = True,
    ) -> List[SearchResult]:
        """
        Tìm kiếm lai: vector + BM25 + hòa trộn RRF + Rerank

        Các bước:
        1. Tìm kiếm vector lấy top_k
        2. Tìm kiếm BM25 lấy top_k
        3. Hòa trộn RRF
        4. Rerank xếp hạng tinh
        """
        vector_top_k = vector_top_k or self.config.vector_top_k
        bm25_top_k = bm25_top_k or self.config.bm25_top_k
        rerank_top_n = rerank_top_n or self.config.rerank_top_n
        start_time = time.perf_counter()

        # Quy mô nhỏ: quét vector toàn bảng (truy hồi ổn định hơn); quy mô lớn: lọc trước để tránh quét O(n) làm chậm
        vectors_count = await asyncio.to_thread(self._get_vectors_count)
        use_full_scan = vectors_count <= int(self.config.vector_full_scan_max_vectors)

        if use_full_scan:
            # Chạy song song tìm kiếm vector và BM25
            vector_results, bm25_results = await asyncio.gather(
                self.vector_search(query, vector_top_k, chunk_type=chunk_type, log_query=False, chapter=chapter),
                asyncio.to_thread(self.bm25_search, query, bm25_top_k, 1.5, 0.75, chunk_type, False, chapter),
            )
        else:
            bm25_candidates = max(
                int(self.config.vector_prefilter_bm25_candidates),
                int(bm25_top_k),
                int(vector_top_k) * 5,
                int(rerank_top_n) * 10,
            )
            recent_candidates = max(
                int(self.config.vector_prefilter_recent_candidates),
                int(vector_top_k) * 5,
                int(rerank_top_n) * 10,
            )

            bm25_task = asyncio.to_thread(
                self.bm25_search,
                query,
                bm25_candidates,
                1.5,
                0.75,
                chunk_type,
                False,
                chapter,
            )
            recent_task = asyncio.to_thread(self._get_recent_chunk_ids, recent_candidates, chunk_type, chapter)
            embed_task = self.api_client.embed([query])

            bm25_candidates_results, recent_ids, query_embeddings = await asyncio.gather(
                bm25_task,
                recent_task,
                embed_task,
            )

            if not query_embeddings:
                self._update_degraded_mode()
                return []
            self._degraded_mode_reason = None
            query_embedding = query_embeddings[0]

            candidate_ids = {r.chunk_id for r in bm25_candidates_results}
            candidate_ids.update(recent_ids)

            rows = await asyncio.to_thread(self._fetch_vectors_by_chunk_ids, list(candidate_ids))
            if chunk_type:
                rows = [r for r in rows if len(r) > 6 and r[6] == chunk_type]
            if chapter is not None:
                rows = [r for r in rows if len(r) > 1 and int(r[1] or 0) <= int(chapter)]
            vector_results = await asyncio.to_thread(
                self._vector_search_rows,
                query_embedding,
                rows,
                top_k=int(vector_top_k),
            )

            # Khi hòa trộn chỉ lấy top_k của kết quả BM25
            bm25_results = list(bm25_candidates_results)[: int(bm25_top_k)]

        # Hòa trộn RRF
        rrf_scores = {}
        k = self.config.rrf_k

        for rank, result in enumerate(vector_results):
            if result.chunk_id not in rrf_scores:
                rrf_scores[result.chunk_id] = {"result": result, "score": 0}
            rrf_scores[result.chunk_id]["score"] += 1 / (k + rank + 1)

        for rank, result in enumerate(bm25_results):
            if result.chunk_id not in rrf_scores:
                rrf_scores[result.chunk_id] = {"result": result, "score": 0}
            rrf_scores[result.chunk_id]["score"] += 1 / (k + rank + 1)

        # Sắp theo điểm RRF
        sorted_results = sorted(
            rrf_scores.values(),
            key=lambda x: x["score"],
            reverse=True
        )

        # Lấy các ứng viên đầu để rerank
        candidates = [item["result"] for item in sorted_results[:rerank_top_n * 2]]

        if not candidates:
            final_results: List[SearchResult] = []
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            if log_query:
                self._log_query(query, "hybrid", final_results, latency_ms, chapter=chapter)
            return final_results

        # Gọi Rerank API
        documents = [c.content for c in candidates]
        rerank_results = await self.api_client.rerank(query, documents, top_n=rerank_top_n)

        if not rerank_results:
            # Rerank thất bại, trả về kết quả RRF
            final_results = [item["result"] for item in sorted_results[:rerank_top_n]]
            latency_ms = int((time.perf_counter() - start_time) * 1000)
            if log_query:
                self._log_query(query, "hybrid", final_results, latency_ms, chapter=chapter)
            return final_results

        # Ghép kết quả cuối cùng
        final_results = []
        for r in rerank_results:
            idx = r.get("index", 0)
            if idx < len(candidates):
                result = candidates[idx]
                result.score = r.get("relevance_score", 0)
                result.source = "hybrid"
                final_results.append(result)

        latency_ms = int((time.perf_counter() - start_time) * 1000)
        if log_query:
            self._log_query(query, "hybrid", final_results, latency_ms, chapter=chapter)
        return final_results

    def _get_chunks_by_ids(self, chunk_ids: List[str]) -> List[SearchResult]:
        rows = self._fetch_vectors_by_chunk_ids(chunk_ids)
        results: List[SearchResult] = []
        for row in rows:
            (
                chunk_id,
                chapter,
                scene_index,
                content,
                _embedding_bytes,
                parent_chunk_id,
                chunk_type,
                source_file,
            ) = row
            results.append(
                SearchResult(
                    chunk_id=chunk_id,
                    chapter=chapter,
                    scene_index=scene_index,
                    content=content,
                    score=0.0,
                    source="parent",
                    parent_chunk_id=parent_chunk_id,
                    chunk_type=chunk_type,
                    source_file=source_file,
                )
            )
        return results

    def _merge_results(
        self,
        parents: List[SearchResult],
        children: List[SearchResult],
    ) -> List[SearchResult]:
        parent_map = {p.chunk_id: p for p in parents}
        merged: List[SearchResult] = []
        seen = set()
        for child in children:
            parent_id = child.parent_chunk_id
            if parent_id and parent_id in parent_map and parent_id not in seen:
                merged.append(parent_map[parent_id])
                seen.add(parent_id)
            merged.append(child)
        return merged

    async def search_with_backtrack(self, query: str, top_k: int = 5) -> List[SearchResult]:
        start_time = time.perf_counter()
        child_results = await self.hybrid_search(
            query,
            vector_top_k=top_k * 2,
            bm25_top_k=top_k * 2,
            rerank_top_n=top_k,
            chunk_type="scene",
            log_query=False,
        )
        parent_ids = sorted({r.parent_chunk_id for r in child_results if r.parent_chunk_id})
        parents = self._get_chunks_by_ids(parent_ids) if parent_ids else []
        merged = self._merge_results(parents, child_results[:top_k])
        latency_ms = int((time.perf_counter() - start_time) * 1000)
        self._log_query(query, "backtrack", merged, latency_ms)
        return merged

    # ==================== Thống kê ====================

    def get_stats(self) -> Dict[str, int]:
        """Lấy thống kê RAG"""
        with self._get_conn() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM vectors")
            vectors = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(DISTINCT term) FROM bm25_index")
            terms = cursor.fetchone()[0]

            cursor.execute("SELECT MAX(chapter) FROM vectors")
            max_chapter = cursor.fetchone()[0] or 0

            return {
                "vectors": vectors,
                "terms": terms,
                "max_chapter": max_chapter
            }


# ==================== Giao diện CLI ====================

def main():
    import argparse
    import sys
    from .cli_output import print_success, print_error
    from .cli_args import normalize_global_project_root, load_json_arg

    parser = argparse.ArgumentParser(description="RAG Adapter CLI")
    parser.add_argument("--project-root", type=str, help="Thư mục gốc dự án")

    subparsers = parser.add_subparsers(dest="command")

    # Lấy thống kê
    subparsers.add_parser("stats")

    # Xây dựng lại chỉ mục BM25
    subparsers.add_parser("rebuild-bm25")

    # Ghi chỉ mục
    index_parser = subparsers.add_parser("index-chapter")
    index_parser.add_argument("--chapter", type=int, required=True)
    index_parser.add_argument("--scenes", required=True, help="Danh sách cảnh định dạng JSON")
    index_parser.add_argument("--summary", required=False, help="Văn bản tóm tắt chương")

    # Tìm kiếm
    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("--query", required=True)
    search_parser.add_argument(
        "--mode",
        choices=["auto", "vector", "bm25", "hybrid", "graph_hybrid", "backtrack"],
        default="hybrid",
    )
    search_parser.add_argument("--top-k", type=int, default=5)
    search_parser.add_argument("--chunk-type", choices=["scene", "summary"], default=None)
    search_parser.add_argument(
        "--center-entities",
        required=False,
        help="Danh sách thực thể trung tâm (mảng JSON hoặc phân tách bằng dấu phẩy)",
    )

    argv = normalize_global_project_root(sys.argv[1:])
    args = parser.parse_args(argv)
    command_started_at = time.perf_counter()

    # Khởi tạo
    config = None
    if args.project_root:
        # Cho phép truyền "thư mục gốc không gian làm việc", quy về đúng project_root của truyện (phải chứa .webnovel/state.json)
        from project_locator import resolve_project_root
        from .config import DataModulesConfig

        resolved_root = resolve_project_root(args.project_root)
        config = DataModulesConfig.from_project_root(resolved_root)

    adapter = RAGAdapter(config)
    tool_name = f"rag_adapter:{args.command or 'unknown'}"

    def _append_timing(success: bool, *, error_code: str | None = None, error_message: str | None = None, chapter: int | None = None):
        elapsed_ms = int((time.perf_counter() - command_started_at) * 1000)
        safe_append_perf_timing(
            adapter.config.project_root,
            tool_name=tool_name,
            success=success,
            elapsed_ms=elapsed_ms,
            chapter=chapter,
            error_code=error_code,
            error_message=error_message,
        )

    def emit_success(data=None, message: str = "ok", chapter: int | None = None):
        print_success(data, message=message)
        safe_log_tool_call(adapter.index_manager, tool_name=tool_name, success=True)
        _append_timing(True, chapter=chapter)

    def emit_error(code: str, message: str, suggestion: str | None = None, chapter: int | None = None):
        print_error(code, message, suggestion=suggestion)
        safe_log_tool_call(
            adapter.index_manager,
            tool_name=tool_name,
            success=False,
            error_code=code,
            error_message=message,
        )
        _append_timing(False, error_code=code, error_message=message, chapter=chapter)

    if args.command == "stats":
        stats = adapter.get_stats()
        emit_success(stats, message="stats")

    elif args.command == "rebuild-bm25":
        stats = adapter.rebuild_bm25_index()
        if stats["rebuilt_chunks"]:
            emit_success(stats, message="bm25_rebuilt")
        else:
            emit_error(
                "BM25_SOURCE_EMPTY",
                "Không có nội dung gốc để dựng lại chỉ mục; chỉ mục hiện có được giữ nguyên",
                suggestion="Chạy `webnovel.py projections replay --from-chapter 1 --to-chapter N` để lập lại chỉ mục từ commit",
            )

    elif args.command == "index-chapter":
        scenes = load_json_arg(args.scenes, base_dir=config.project_root)
        chunks = []

        # summary chunk
        summary_text = args.summary
        if not summary_text and config:
            summary_path = config.webnovel_dir / "summaries" / f"ch{args.chapter:04d}.md"
            if summary_path.exists():
                summary_text = summary_path.read_text(encoding="utf-8")

        parent_chunk_id = None
        if summary_text:
            parent_chunk_id = f"ch{args.chapter:04d}_summary"
            chunks.append(
                {
                    "chapter": args.chapter,
                    "scene_index": 0,
                    "content": summary_text,
                    "chunk_type": "summary",
                    "chunk_id": parent_chunk_id,
                    "source_file": f"summaries/ch{args.chapter:04d}.md",
                }
            )

        for s in scenes:
            scene_index = s.get("index", 0)
            chunk_id = f"ch{args.chapter:04d}_s{int(scene_index)}"
            chunks.append(
                {
                    "chapter": args.chapter,
                    "scene_index": scene_index,
                    "content": s.get("content", ""),
                    "chunk_type": "scene",
                    "parent_chunk_id": parent_chunk_id,
                    "chunk_id": chunk_id,
                    "source_file": f"Chính-văn/Chương-{args.chapter:04d}.md#scene_{int(scene_index)}",
                }
            )

        stored = asyncio.run(adapter.store_chunks(chunks))
        skipped = len(chunks) - stored
        result = {"stored": stored, "skipped": skipped, "total": len(chunks)}
        if skipped > 0:
            emit_success(result, message="indexed_with_warnings", chapter=args.chapter)
        else:
            emit_success(result, message="indexed", chapter=args.chapter)

    elif args.command == "search":
        center_entities: List[str] | None = None
        if getattr(args, "center_entities", None):
            raw = str(args.center_entities).strip()
            if raw:
                try:
                    parsed = json.loads(raw)
                    if isinstance(parsed, list):
                        center_entities = [str(x).strip() for x in parsed if str(x).strip()]
                except Exception:
                    center_entities = [x.strip() for x in re.split(r"[，,;；\s]+", raw) if x.strip()]

        if args.mode == "vector":
            results = asyncio.run(adapter.vector_search(args.query, args.top_k, chunk_type=args.chunk_type))
        elif args.mode == "bm25":
            results = adapter.bm25_search(args.query, args.top_k, chunk_type=args.chunk_type)
        elif args.mode == "backtrack":
            results = asyncio.run(adapter.search_with_backtrack(args.query, args.top_k))
        elif args.mode == "graph_hybrid":
            results = asyncio.run(
                adapter.graph_hybrid_search(
                    args.query,
                    args.top_k,
                    chunk_type=args.chunk_type,
                    center_entities=center_entities,
                )
            )
        elif args.mode == "auto":
            results = asyncio.run(
                adapter.search(
                    args.query,
                    args.top_k,
                    strategy="auto",
                    chunk_type=args.chunk_type,
                    center_entities=center_entities,
                )
            )
        else:
            results = asyncio.run(adapter.hybrid_search(args.query, args.top_k, args.top_k, args.top_k, chunk_type=args.chunk_type))

        payload = [r.__dict__ for r in results]
        degraded_reason = adapter.degraded_mode_reason
        if degraded_reason:
            warnings = [{"code": "DEGRADED_MODE", "reason": degraded_reason}]
            print_success(payload, message="search_results", warnings=warnings)
            safe_log_tool_call(adapter.index_manager, tool_name=tool_name, success=True)
            _append_timing(True)
        else:
            emit_success(payload, message="search_results")

    else:
        emit_error("UNKNOWN_COMMAND", "Chưa chỉ định lệnh hợp lệ", suggestion="Hãy xem --help")


if __name__ == "__main__":
    import sys
    if sys.platform == "win32":
        enable_windows_utf8_stdio()
    main()
