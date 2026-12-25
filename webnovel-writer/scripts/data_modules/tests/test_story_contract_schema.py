#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pytest

from data_modules.story_contract_schema import ChapterBrief, MasterSetting, ReviewContract, VolumeBrief


def test_master_setting_and_chapter_brief_accept_phase1_seed_shape():
    master = MasterSetting.model_validate(
        {
            "meta": {"schema_version": "story-system/v1", "contract_type": "MASTER_SETTING"},
            "route": {"primary_genre":"huyền huyễn dòng từ hôn"},
            "master_constraints": {"core_tone":"nén trước bùng nổ sau","pacing_strategy":"cú phản đòn đầu tiên trong ba chương"},
            "base_context": [],
            "source_trace": [],
            "override_policy": {"locked": ["route.primary_genre"], "append_only": ["anti_patterns"], "override_allowed": []},
        }
    )
    chapter = ChapterBrief.model_validate(
        {
            "meta": {"schema_version": "story-system/v1", "contract_type": "CHAPTER_BRIEF"},
            "override_allowed": {"chapter_focus":"phản đòn tại chỗ từ hôn"},
            "dynamic_context": [],
            "source_trace": [],
        }
    )
    assert master.route["primary_genre"] == "huyền huyễn dòng từ hôn"
    assert chapter.override_allowed["chapter_focus"] == "phản đòn tại chỗ từ hôn"


def test_volume_brief_requires_selected_fields():
    payload = {
        "meta": {"schema_version": "story-system/v1", "contract_type": "VOLUME_BRIEF"},
        "volume_goal": {"summary":"quyển một đứng vững gót chân"},
        "selected_tropes": ["phản kích từ hôn"],
        "selected_pacing": {"wave":"nén rồi bùng nổ"},
        "selected_scenes": ["đại sảnh tông môn","tranh đoạt tài nguyên"],
        "anti_patterns": ["nhân vật phụ giành phần trả thưởng của nhân vật chính"],
        "system_constraints": ["bàn tay vàng giới hạn mỗi ngày một lần"],
        "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
    }
    model = VolumeBrief.model_validate(payload)
    assert model.volume_goal["summary"] == "quyển một đứng vững gót chân"


def test_review_contract_requires_blocking_rules_list():
    with pytest.raises(Exception):
        ReviewContract.model_validate(
            {
                "meta": {"schema_version": "story-system/v1", "contract_type": "REVIEW_CONTRACT"},
                "must_check": ["mandatory_nodes"],
                "blocking_rules": "not-a-list",
                "genre_specific_risks": [],
                "anti_patterns": [],
                "system_constraints": [],
                "review_thresholds": {"blocking_count": 0},
                "overrides": {"locked": {}, "append_only": {}, "override_allowed": {}},
            }
        )
