from copy import deepcopy

import pytest

from careerforge.desk_continuation import renew_if_stale
from careerforge.errors import DomainError
from careerforge.models import Conversation
from careerforge.services import ordinary_checker


def stale(env, monkeypatch):
    identity = ordinary_checker.ordinary_checker_identity()
    with monkeypatch.context() as patch:
        patch.setattr(
            ordinary_checker,
            "ordinary_checker_identity",
            lambda: {**identity, "implementation_hash": "old-test-implementation"},
        )
        return env["app"].conversations.create(env["actor"])


def test_current_conversation_unchanged(env):
    app, actor = env["app"], env["actor"]
    cid = app.conversations.create(actor)
    assert renew_if_stale(app, actor, cid) == cid


def test_successor_preserves_old_receipts_and_is_idempotent(env, monkeypatch):
    app, actor = env["app"], env["actor"]
    cid = stale(env, monkeypatch)
    before = deepcopy(app.conversations.detail(actor, cid))
    successor = renew_if_stale(app, actor, cid)
    assert successor != cid
    assert renew_if_stale(app, actor, cid) == successor
    assert app.conversations.detail(actor, cid) == before
    detail = app.conversations.detail(actor, successor)
    assert detail["preferences"]["predecessor_conversation_id"] == cid
    from careerforge.desk_continuation import learning_history_ids

    with app.db.read() as db:
        assert learning_history_ids(db, actor, db.get(Conversation, successor)) == [successor, cid]
    assert detail["preferences"]["renewal_notice"]
    assert not detail["focus"].get("active_plan_id")


def test_busy_and_inaccessible_source_do_not_create_successor(env, monkeypatch):
    app, actor = env["app"], env["actor"]
    cid = stale(env, monkeypatch)
    with pytest.raises(DomainError, match="尚未结束"):
        renew_if_stale(app, actor, cid, busy=True)
    with app.db.transaction() as db:
        db.get(Conversation, cid).focus = {"project_source_ids": ["missing-source"]}
    with pytest.raises(DomainError):
        renew_if_stale(app, actor, cid)


@pytest.mark.asyncio
@pytest.mark.parametrize("focus_missing", [False, True])
async def test_successor_carries_only_accessible_project(env, monkeypatch, focus_missing):
    from conftest import publish_fixture

    app, actor = env["app"], env["actor"]
    source, _, _ = await publish_fixture(env, repository="example/repo")
    cid = stale(env, monkeypatch)
    with app.db.transaction() as db:
        conv = db.get(Conversation, cid)
        app.workflows.create_in(
            db, conv, target={"target": "https://github.com/example/repo", "source_ids": [source]}
        )
        conv.focus = {
            **conv.focus,
            "project_source_ids": [] if focus_missing else [source],
            "evidence_answer_state": {"unsafe": True},
        }
    new = renew_if_stale(app, actor, cid)
    detail = app.conversations.detail(actor, new)
    assert detail["focus"]["project_source_ids"] == [source]
    assert "evidence_answer_state" not in detail["focus"]


@pytest.mark.asyncio
async def test_progress_and_recall_stay_in_original_conversation_after_upgrade(env, monkeypatch):
    from test_local_web import desk

    async with desk(env) as client:
        old = await client.post(
            "/desk/messages", json={"question": "我想学习 回调取消", "request_id": "original-topic"}
        )
        cid = old.json()["conversation_id"]
        original = ordinary_checker.ordinary_checker_identity()
        monkeypatch.setattr(
            "careerforge.desk_continuation.ordinary_checker_identity",
            lambda: {**original, "implementation_hash": "upgraded"},
        )
        for key, question in [
            ("history", "我刚才问的是什么问题？"),
            ("status", "查询学习进度"),
            ("exercise-recap", "请总结我的练习记录：哪些边界已经说明"),
        ]:
            response = await client.post(
                "/desk/messages",
                json={"conversation_id": cid, "question": question, "request_id": key},
            )
            assert response.status_code == 202
            assert response.json()["conversation_id"] == cid
            assert "回调取消" in response.json()["reply"]
