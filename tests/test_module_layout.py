from careerforge.contracts.conversation_actions import (
    ConversationActionPlan,
    ConversationActionPlanV2,
    ConversationActionPlanV3,
    ConversationActionPlanV4,
)
from careerforge.implementation_identity import _LAYOUT_MOVE, carried_digest


def test_action_contracts_retain_all_four_wire_versions():
    plans = (
        ConversationActionPlan,
        ConversationActionPlanV2,
        ConversationActionPlanV3,
        ConversationActionPlanV4,
    )
    assert [plan.model_fields["contract_version"].default for plan in plans] == [
        "conversation-action-plan-v1",
        "conversation-action-plan-v2",
        "conversation-action-plan-v3",
        "conversation-action-plan-v4",
    ]


def test_compatibility_fingerprints_only_cover_exact_reviewed_digests():
    for scope, (moved, original) in _LAYOUT_MOVE.items():
        changed = ("a" if moved[0] != "a" else "b") + moved[1:]
        assert moved != original
        assert carried_digest(scope, moved) == original
        assert carried_digest(scope, changed) == changed
        assert carried_digest("unknown", moved) == moved
