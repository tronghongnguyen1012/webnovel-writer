#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử xử lý tiếng Việt có dấu (tokenizer, BM25, entity/RAG, QueryRouter, reference_search, đếm từ)."""

from __future__ import annotations

import json
import sys
import unicodedata

import pytest

import data_modules.rag_adapter as rag_module
import reference_search
from data_modules.config import DataModulesConfig
from data_modules.context_ranker import ContextRanker
from data_modules.index_manager import EntityMeta, IndexManager, RelationshipMeta
from data_modules.index_projection_writer import IndexProjectionWriter
from data_modules.query_router import QueryRouter
from data_modules.rag_adapter import RAGAdapter
from data_modules.state_projection_writer import StateProjectionWriter
from data_modules.style_sampler import SceneType, StyleSampler
from data_modules.text_utils import (
    contains_keyword,
    count_chapter_words,
    extract_query_ngrams,
    normalize_nfc,
    strip_accents,
    tokenize_for_bm25,
)
from extract_chapter_context import _build_rag_query
from status_reporter import StatusReporter


class _StubClient:
    async def embed(self, texts):
        return [[1.0, 0.0] for _ in texts]

    async def embed_batch(self, texts, skip_failures=True):
        return [[1.0, 0.0] for _ in texts]

    async def rerank(self, query, documents, top_n=None):
        top_n = top_n or len(documents)
        return [{"index": i, "relevance_score": 1.0 / (i + 1)} for i in range(min(top_n, len(documents)))]


class _FailingEmbedClient:
    async def embed(self, texts):
        return None

    async def embed_batch(self, texts, skip_failures=True):
        return [None for _ in texts]

    async def rerank(self, query, documents, top_n=None):
        return []


class TestTextUtils:
    def test_normalize_nfc_and_strip_accents(self):
        nfd = unicodedata.normalize("NFD", "Trần Minh Duy - Đắk Lắk - những mảng tường")
        assert normalize_nfc(nfd) == "Trần Minh Duy - Đắk Lắk - những mảng tường"
        assert normalize_nfc("") == ""
        assert strip_accents("Trần Minh Duy Đắk Lắk đê điều") == "Tran Minh Duy Dak Lak de dieu"
        assert strip_accents("") == ""

    def test_tokenize_for_bm25_vietnamese_and_cjk(self):
        assert tokenize_for_bm25("Tiêu Viêm hello thế giới") == ["tiêu", "viêm", "hello", "thế", "giới"]
        # Ký tự CJK (viết bằng mã Unicode) vẫn được tách riêng để không làm hỏng chỉ mục.
        assert tokenize_for_bm25("\u4e16\u754cworld") == ["\u4e16", "\u754c", "world"]
        assert tokenize_for_bm25("những") == ["những"]
        assert tokenize_for_bm25("Lâm") == ["lâm"]
        assert tokenize_for_bm25("Trần Minh Duy") == ["trần", "minh", "duy"]
        nfd = unicodedata.normalize("NFD", "những mảng tường")
        assert tokenize_for_bm25(nfd) == ["những", "mảng", "tường"]
        assert tokenize_for_bm25("") == []

    def test_extract_query_ngrams(self):
        ngrams_name = extract_query_ngrams("Trần Minh Duy")
        assert "Trần Minh Duy" in ngrams_name
        assert "Trần Minh" in ngrams_name
        assert "Minh Duy" in ngrams_name

        ngrams_place = extract_query_ngrams("Chung cư Lam Giang ở Vĩnh Khê")
        assert "Chung cư Lam Giang" in ngrams_place
        assert "Vĩnh Khê" in ngrams_place

        assert "minh_duy" in extract_query_ngrams("minh_duy")
        assert "Tiêu Viêm và Dược Lão" in extract_query_ngrams("Tiêu Viêm và Dược Lão")
        assert extract_query_ngrams("   ") == []

    def test_count_chapter_words_strips_markdown(self):
        sample = (
            "# Chương 1: Tiếng Gõ Đầu Tiên\n\n"
            "---\n\n"
            "<!-- ghi chú ẩn không đếm -->\n"
            "Trần Minh Duy bước vào hành lang tối.\n"
            "```python\n"
            "ignored_code_word = 123\n"
            "```\n"
            "---\n"
            "Tiêu Viêm nhìn thẳng về phía trước.\n"
        )
        # Vietnamese/Latin: Trần(1) Minh(2) Duy(3) bước(4) vào(5) hành(6) lang(7) tối(8)
        # + Tiêu(9) Viêm(10) nhìn(11) thẳng(12) về(13) phía(14) trước(15)
        assert count_chapter_words(sample) == 15
        assert count_chapter_words("") == 0


class TestIndexEntityMixinVietnamese:
    def test_alias_lookup_fallbacks_and_find_entities_in_text(self, tmp_path):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        idx = IndexManager(cfg)

        idx.upsert_entity(
            EntityMeta(
                id="minh_duy",
                type="nhân vật",
                canonical_name="Trần Minh Duy",
                tier="cốt lõi",
                current={},
                first_appearance=1,
                last_appearance=2,
                is_protagonist=True,
            )
        )
        idx.upsert_entity(
            EntityMeta(
                id="cu_ba_tang_3",
                type="nhân vật",
                canonical_name="Bà cụ tầng ba (vô danh)",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )
        idx.upsert_entity(
            EntityMeta(
                id="chung_cu_lam_giang",
                type="địa điểm",
                canonical_name="Chung cư Lam Giang",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )
        idx.upsert_entity(
            EntityMeta(
                id="manh_giay_quy_dinh",
                type="vật phẩm",
                canonical_name="Mẩu giấy quy định cư dân Lam Giang",
                tier="thứ yếu",
                current={},
                first_appearance=2,
                last_appearance=2,
            )
        )
        idx.upsert_entity(
            EntityMeta(
                id="xiaoyan",
                type="nhân vật",
                canonical_name="Tiêu Viêm",
                tier="cốt lõi",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )
        idx.register_alias("Duy", "minh_duy", "nhân vật")
        idx.register_alias("Đ", "minh_duy", "nhân vật")

        assert idx.get_entities_by_alias("") == []
        assert idx.get_entities_by_alias("Trần Minh Duy")[0]["id"] == "minh_duy"
        assert idx.get_entities_by_alias("trần minh duy")[0]["id"] == "minh_duy"
        assert idx.get_entities_by_alias(unicodedata.normalize("NFD", "Trần Minh Duy"))[0]["id"] == "minh_duy"
        assert idx.get_entities_by_alias("tran minh duy")[0]["id"] == "minh_duy"
        # Bảo vệ tối thiểu 2 ký tự cho nhánh bỏ dấu: không khớp "Đ" -> "d" khi truy vấn khác
        assert idx.get_entities_by_alias("D") == []

        # Khớp alias có ngoặc và nhiều từ dài
        found = idx.find_entities_in_text(
            "Cuộc gặp giữa Bà cụ tầng ba (vô danh) và Mẩu giấy quy định cư dân Lam Giang tại Chung cư Lam Giang",
            limit=5,
        )
        found_ids = [item["id"] for item in found]
        assert "cu_ba_tang_3" in found_ids
        assert "manh_giay_quy_dinh" in found_ids
        assert "chung_cu_lam_giang" in found_ids
        # Alias dài hơn được ưu tiên xếp trước
        assert found_ids.index("manh_giay_quy_dinh") < found_ids.index("chung_cu_lam_giang")

        # Biên từ ngăn "Duy" khớp nhầm vào "duyệt"
        assert idx.find_entities_in_text("Tôi đã duyệt bài viết này") == []

        # Fallback không dấu khi bước có dấu không ra kết quả
        found_ascii = idx.find_entities_in_text("chung cu lam giang va ba cu tang ba (vo danh)", limit=5)
        ascii_ids = [item["id"] for item in found_ascii]
        assert "cu_ba_tang_3" in ascii_ids
        assert "chung_cu_lam_giang" in ascii_ids

        # Tìm đúng thực thể khác trong câu
        found_other = idx.find_entities_in_text("Tiêu Viêm tu luyện ở Thiên Vân Tông", limit=5)
        assert [item["id"] for item in found_other] == ["xiaoyan"]
        assert idx.find_entities_in_text("", limit=5) == []


class TestRAGAdapterVietnamese:
    @pytest.mark.asyncio
    async def test_bm25_only_when_embedding_fails_and_rebuild(self, tmp_path, monkeypatch):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        monkeypatch.setattr(rag_module, "get_client", lambda config: _FailingEmbedClient())

        adapter = RAGAdapter(cfg)
        chunks = [
            {
                "chapter": 1,
                "scene_index": 1,
                "content": "Trần Minh Duy đứng trước Chung cư Lam Giang lúc nửa đêm.",
                "chunk_type": "scene",
            },
            {
                "chapter": 2,
                "scene_index": 1,
                "content": "Những mảng tường bê tông ẩm mốc bong tróc dần hiện ra.",
                "chunk_type": "scene",
            },
        ]
        stored = await adapter.store_chunks(chunks)
        assert stored == 0

        # Chế độ vector bỏ qua bản ghi không có embedding, nhưng BM25 vẫn tìm ra đúng chương
        assert await adapter.vector_search("những mảng tường", top_k=2) == []
        bm25_hits = adapter.bm25_search("những mảng tường", top_k=2)
        assert bm25_hits
        assert bm25_hits[0].chapter == 2

        duy_hits = adapter.bm25_search("Trần Minh Duy", top_k=2)
        assert duy_hits
        assert duy_hits[0].chapter == 1

        # Giả lập mảnh vỡ cũ trong bm25_index rồi rebuild lại toàn bộ
        with adapter._get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM bm25_index")
            cursor.execute(
                "INSERT INTO bm25_index (term, chunk_id, tf) VALUES (?, ?, ?)",
                ("nh", "ch0002_s1", 0.5),
            )
            conn.commit()

        stats = adapter.rebuild_bm25_index()
        assert stats["rebuilt_chunks"] == 2
        assert stats["distinct_terms"] > 0

        with adapter._get_conn() as conn:
            terms = {row[0] for row in conn.execute("SELECT DISTINCT term FROM bm25_index").fetchall()}
        assert "những" in terms
        assert "tường" in terms
        assert "trần" in terms
        assert "nh" not in terms

    def test_rebuild_bm25_keeps_index_when_vectors_empty(self, tmp_path, monkeypatch, capsys):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        cfg.state_file.write_text("{}", encoding="utf-8")
        monkeypatch.setattr(rag_module, "get_client", lambda config: _StubClient())
        adapter = RAGAdapter(cfg)
        with adapter._get_conn() as conn:
            conn.execute("INSERT INTO bm25_index (term, chunk_id, tf) VALUES (?, ?, ?)", ("duy", "ch0001_s1", 0.5))
            conn.commit()

        assert adapter.rebuild_bm25_index() == {"rebuilt_chunks": 0, "distinct_terms": 1}
        with adapter._get_conn() as conn:
            assert conn.execute("SELECT COUNT(*) FROM bm25_index").fetchone()[0] == 1

        monkeypatch.setattr(sys, "argv", ["rag_adapter", "--project-root", str(cfg.project_root), "rebuild-bm25"])
        rag_module.main()
        payload = json.loads(capsys.readouterr().out)
        assert payload["status"] == "error"
        assert payload["error"]["code"] == "BM25_SOURCE_EMPTY"

    def test_rebuild_bm25_cli_and_seed_extraction(self, tmp_path, monkeypatch, capsys):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        cfg.state_file.write_text("{}", encoding="utf-8")
        monkeypatch.setattr(rag_module, "get_client", lambda config: _StubClient())

        adapter = RAGAdapter(cfg)
        adapter.index_manager.upsert_entity(
            EntityMeta(
                id="minh_duy",
                type="nhân vật",
                canonical_name="Trần Minh Duy",
                tier="cốt lõi",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )
        adapter.index_manager.upsert_entity(
            EntityMeta(
                id="cu_ba_tang_3",
                type="nhân vật",
                canonical_name="Bà cụ tầng ba (vô danh)",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=1,
            )
        )
        adapter.index_manager.upsert_entity(
            EntityMeta(
                id="chung_cu_lam_giang",
                type="địa điểm",
                canonical_name="Chung cư Lam Giang",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )

        seeds = adapter._extract_query_seed_entities(
            "Quan hệ giữa Trần Minh Duy và Bà cụ tầng ba (vô danh) ở Chung cư Lam Giang"
        )
        assert "minh_duy" in seeds
        assert "cu_ba_tang_3" in seeds
        assert "chung_cu_lam_giang" in seeds

        with adapter._get_conn() as conn:
            conn.execute(
                "INSERT INTO vectors (chunk_id, chapter, scene_index, content, embedding, parent_chunk_id, chunk_type, source_file) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ("ch0001_s1", 1, 1, "Trần Minh Duy tại Chung cư Lam Giang", b"", None, "scene", "Chính-văn/ch1.md"),
            )
            conn.commit()

        monkeypatch.setattr(
            sys,
            "argv",
            ["rag_adapter", "--project-root", str(cfg.project_root), "rebuild-bm25"],
        )
        rag_module.main()
        captured = capsys.readouterr()
        payload = json.loads(captured.out.strip().splitlines()[-1])
        assert payload["status"] == "success"
        assert payload["message"] == "bm25_rebuilt"
        assert payload["data"]["rebuilt_chunks"] == 1
        assert payload["data"]["distinct_terms"] >= 6

    @pytest.mark.asyncio
    async def test_graph_hybrid_search_vietnamese_auto_seeds(self, tmp_path, monkeypatch):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        cfg.graph_rag_enabled = True
        monkeypatch.setattr(rag_module, "get_client", lambda config: _StubClient())

        adapter = RAGAdapter(cfg)
        adapter.index_manager.upsert_entity(
            EntityMeta(
                id="minh_duy",
                type="nhân vật",
                canonical_name="Trần Minh Duy",
                tier="cốt lõi",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )
        adapter.index_manager.upsert_entity(
            EntityMeta(
                id="vinh_khe",
                type="địa điểm",
                canonical_name="Vĩnh Khê",
                tier="quan trọng",
                current={},
                first_appearance=1,
                last_appearance=2,
            )
        )
        adapter.index_manager.upsert_relationship(
            RelationshipMeta(
                from_entity="minh_duy",
                to_entity="vinh_khe",
                type="đến từ",
                description="quê quán",
                chapter=1,
            )
        )
        await adapter.store_chunks(
            [
                {"chapter": 1, "scene_index": 1, "content": "Trần Minh Duy rời Vĩnh Khê lên thành phố."},
                {"chapter": 2, "scene_index": 1, "content": "Hành lang tầng ba tối om."},
            ]
        )

        results = await adapter.graph_hybrid_search("Quan hệ giữa Trần Minh Duy và Vĩnh Khê", top_k=2)
        assert results
        assert all(r.source == "graph_hybrid" for r in results)
        assert any("Trần Minh Duy" in r.content for r in results)


class TestQueryRouterVietnamese:
    def test_vietnamese_intents_and_graph_trigger(self):
        router = QueryRouter()
        rel = router.route_intent("Quan hệ giữa Trần Minh Duy và Vĩnh Khê")
        assert rel["intent"] == "relationship"
        assert rel["needs_graph"] is True
        assert "Trần Minh Duy" in rel["entities"]
        assert "Vĩnh Khê" in rel["entities"]

        ent = router.route_intent("Nhân vật Trần Minh Duy là ai?")
        assert ent["intent"] == "entity"
        assert ent["needs_graph"] is False

        scn = router.route_intent("Địa điểm Chung cư Lam Giang ở đâu?")
        assert scn["intent"] == "scene"
        assert "Chung cư Lam Giang" in scn["entities"]

        stg = router.route_intent("Quy định cư dân có quy tắc gì?")
        assert stg["intent"] == "setting"

        plt = router.route_intent("Cốt truyện chương 2 xảy ra sự kiện gì?")
        assert plt["intent"] == "plot"
        assert plt["time_scope"] == {"from_chapter": 2, "to_chapter": 2}

    def test_time_scope_and_entity_extraction(self):
        router = QueryRouter()
        assert router._extract_time_scope("Từ chương 1 đến chương 3") == {"from_chapter": 1, "to_chapter": 3}
        assert router._extract_time_scope("Chương 5 - 2 có gì") == {"from_chapter": 2, "to_chapter": 5}
        assert router._extract_time_scope("chuong 4 toi 6") == {"from_chapter": 4, "to_chapter": 6}
        assert router._extract_time_scope("Chương 3-5") == {"from_chapter": 3, "to_chapter": 5}
        assert router._extract_time_scope("Chương 8") == {"from_chapter": 8, "to_chapter": 8}

        entities = router._extract_entities(
            "Quan hệ giữa Trần Minh Duy, Chung cư Lam Giang và Vĩnh Khê tại Duy"
        )
        assert entities == ["Trần Minh Duy", "Chung cư Lam Giang", "Vĩnh Khê", "Duy"]
        assert "Quan" not in entities


class TestReferenceSearchAndWordCountIntegration:
    def test_reference_search_tokenize_nfc_and_lowercase(self, tmp_path):
        nfd = unicodedata.normalize("NFD", "Đặt Tên Nhân Vật")
        assert set(["đặt", "tên", "nhân", "vật"]) <= set(reference_search._tokenize(nfd))

        csv_dir = tmp_path / "csv"
        csv_dir.mkdir(parents=True, exist_ok=True)
        (csv_dir / "quy_tac_vn.csv").write_text(
            "Mã số,Skill áp dụng,Phân loại,Tầng,Từ khóa,Ý định và từ đồng nghĩa,Thể loại áp dụng,Chỉ dẫn cho LLM,Tóm tắt cốt lõi,Triển khai chi tiết\n"
            "VN-001,write,Quy tắc,L1,đặt tên nhân vật,tên tiếng Việt,Tất cả,Giữ tên thuần Việt,Hướng dẫn đặt tên tiếng Việt,Chi tiết\n",
            encoding="utf-8-sig",
        )
        res = reference_search.search(
            csv_dir=csv_dir,
            skill="write",
            table="quy_tac_vn",
            query=unicodedata.normalize("NFD", "ĐẶT TÊN NHÂN VẬT"),
        )
        assert res["status"] == "success"
        assert res["data"]["total"] == 1
        assert res["data"]["results"][0]["Mã số"] == "VN-001"

    def test_projection_writers_and_status_reporter_use_word_count(self, tmp_path):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        (cfg.webnovel_dir / "state.json").write_text(
            json.dumps({"progress": {"current_chapter": 1, "total_words": 0}}, ensure_ascii=False),
            encoding="utf-8",
        )
        chapters_dir = tmp_path / "Chính-văn"
        chapters_dir.mkdir(parents=True, exist_ok=True)
        chapter_text = (
            "# Chương 1: Tiếng Gõ Đầu Tiên\n"
            "---\n"
            "<!-- comment -->\n"
            "Trần Minh Duy bước vào Chung cư Lam Giang.\n"
        )
        (chapters_dir / "Chương-0001-Tiếng Gõ Đầu Tiên.md").write_text(chapter_text, encoding="utf-8")

        expected_words = count_chapter_words(chapter_text)
        assert expected_words == 9

        idx_writer = IndexProjectionWriter(tmp_path)
        state_writer = StateProjectionWriter(tmp_path)
        assert idx_writer._chapter_word_count(1) == expected_words
        assert state_writer._count_chapter_words(chapter_text) == expected_words

        reporter = StatusReporter(str(tmp_path))
        assert reporter.load_state() is True
        reporter.scan_chapters()
        assert len(reporter.chapters_data) == 1
        assert reporter.chapters_data[0]["word_count"] == expected_words


class TestVietnameseKeywordHeuristics:
    def test_contains_keyword_matching_rules(self):
        assert contains_keyword("Phục Bút chiếc đồng hồ", ["phục bút"])
        assert contains_keyword(unicodedata.normalize("NFD", "manh mối mới"), ["manh mối"])
        # Từ khóa Việt khớp trọn từ, từ khóa ASCII khớp chuỗi con.
        assert not contains_keyword("đối đầuu", ["đối đầu"])
        assert contains_keyword("dòng thời gian đứt gãy", ["đứt gãy"])
        assert contains_keyword("timeline_break", ["break"])
        assert not contains_keyword("", ["phục bút"])
        assert not contains_keyword("bình thường", ["", "phục bút"])

    @pytest.mark.parametrize(
        ("outline", "topic"),
        [
            ("Quan hệ giữa Duy và Cú Đêm rạn nứt", "quan hệ nhân vật và động cơ"),
            ("Duy quay lại địa điểm vụ án đầu tiên", "địa điểm, thế lực và ràng buộc cảnh"),
            ("Phục bút chiếc đồng hồ được thu hồi", "phục bút và manh mối"),
            ("Duy lần ra danh tính kẻ gửi thư", "manh mối then chốt của cốt truyện"),
        ],
    )
    def test_rag_query_from_vietnamese_outline(self, outline, topic):
        query = _build_rag_query(
            f"### Chương 7: Hộp Thư\n- Mục tiêu: {outline}\n- Góc nhìn/Nhân vật chính: Trần Minh Duy",
            chapter_num=7,
            min_chars=10,
            max_chars=200,
        )
        assert query == f"Chương 7 {topic}: Hộp Thư {outline} Trần Minh Duy"

    def test_rag_query_skips_plain_outline(self):
        assert _build_rag_query("Duy ăn sáng rồi đi làm như mọi ngày", 2, 10, 200) == ""
        assert (
            _build_rag_query("quan hệ giữa nhân vật chính và sư phụ tan vỡ", 12, 5, 200)
            == "Chương 12 quan hệ nhân vật và động cơ: quan hệ giữa nhân vật chính và sư phụ tan vỡ"
        )

    def test_context_ranker_recognizes_vietnamese(self, tmp_path):
        ranker = ContextRanker(DataModulesConfig.from_project_root(tmp_path))
        assert ranker._has_hook_hint("Chương kết bằng một cú lật bất ngờ")
        assert not ranker._has_hook_hint("Duy về nhà ngủ.")
        alerts = ["Ghi chú thường", "Vi phạm thiết lập nhân vật"]
        assert ranker.rank_alerts(alerts, current_chapter=5)[0] == "Vi phạm thiết lập nhân vật"

    @pytest.mark.parametrize(
        ("rel_type", "expected"),
        [("đồng minh", 1), ("Thầy trò", 1), ("kẻ thù", -1), ("phản bội", -1), ("hàng xóm", 0), ("yêu cầu", 0)],
    )
    def test_relationship_polarity(self, tmp_path, rel_type, expected):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        assert IndexManager(cfg)._infer_relationship_polarity(rel_type) == expected

    def test_style_sampler_vietnamese_scenes(self, tmp_path):
        cfg = DataModulesConfig.from_project_root(tmp_path)
        cfg.ensure_dirs()
        sampler = StyleSampler(cfg)

        def classify(text):
            return sampler._classify_scene_type({"summary": "", "content": text})

        assert classify("Hai người giao đấu trên mái nhà") == SceneType.BATTLE.value
        assert classify("Không khí căng thẳng tột độ") == SceneType.TENSION.value
        assert classify("Bà lão trả lời rất khẽ") == SceneType.DIALOGUE.value
        assert classify("Nước mắt cô rơi") == SceneType.EMOTION.value
        assert classify("Anh đánh giá căn phòng, tìm kiếm công tắc") == SceneType.DESCRIPTION.value
        assert sampler._infer_scene_types("Duy trò chuyện, bộc lộ nội tâm") == [
            SceneType.DIALOGUE.value,
            SceneType.EMOTION.value,
        ]
        assert sampler._extract_tags("Tu luyện xong thì bị tấn công") == ["chiến đấu", "tu luyện"]
