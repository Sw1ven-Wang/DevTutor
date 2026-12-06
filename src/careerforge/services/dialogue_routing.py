"""Conservative zero-model routes for explicit conversation controls."""

import re

from ..contracts_conversation_actions_v1 import ActionStep, ConversationActionPlan

LANGUAGE_PREFIX = (
    r"(?:/language\s+|(?:后端(?:实现)?语言|后端|实现语言)\s*(?:选择|使用|用|选|是|[:：])\s*)"
)

_PROGRESS = re.compile(
    r"(?:现在|当前|目前)?\s*(?:什么阶段了?|什么状态|进展如何|进行到哪一步了?|到哪一步了?|进度(?:怎么样|如何)?|任务状态)|"
    r"(?:status|progress|/status)",
    re.I,
)
PROJECT_DISCOVERY_COMMANDS = {"搜项目并入库", "搜索项目并入库", "搜集项目并入库", "/projects"}
_ADD = re.compile(
    r"(?:我)?(?:需要|想|请)?\s*(?:补充|增补|加上)\s*([\w.+# /-]+?)(?:技术栈|学习目标)?$", re.I
)
_EVIDENCE_OR_TOPIC = re.compile(
    r"(?:我)?(?:需要|想|请)?\s*(?:补充|增补|加上)\s*(?:证明|证据|佐证|依据|材料)(?:吧|一下)?"
)
_REPO = re.compile(
    r"(?:请|帮我)?(?:把)?(?:学习|导入|分析|就选|我选|选择)?\s*(https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)/?(?:\s*(?:入库|导入知识库|(?:就)?(?:这个|这个项目|这个仓库)(?:吧|好了)?))?",
    re.I,
)
_TOPIC = re.compile(r"(?:我想学习|我想学|学习|开始学习)\s*([^？?。！!，,]{1,120})")
# Only caller-marked imports bypass semantic recognition. Merely mentioning a
# job description (including quoted or negated text) must not save a new JD.
_JD = re.compile(
    r"^(?:(?:请|帮我)?\s*导入\s*(?:以下|这份|这个)?\s*(?:岗位\s*)?)?JD\s*(?:并提取(?:技术|岗位)?要求)?\s*[:：]\s*(?P<text>\S[\s\S]*)$|"
    r"^(?:请|帮我)?\s*导入\s*(?:以下|这份)?\s*(?:岗位要求|岗位职责|任职资格|职位描述)\s*[:：]\s*(?P<description>\S[\s\S]*)$",
    re.I,
)
_JD_REQUIREMENT = re.compile(
    r"^(?:我们要求|岗位要求\s*[:：]|任职资格\s*[:：])\s*(?:熟悉|掌握|精通|具备|具有).+",
    re.S,
)


_MATERIAL_PLAN = re.compile(
    r"(?:请)?基于已有的\s*(?P<repo>[\w.-]+/[\w.-]+)\s*[^，,。？！?]{0,40}知识[，,]?"
    r"(?:为我)?(?:创建|生成|制定)(?:一份)?学习计划(?:[，,]先学习[^。？！?]+)?[。]?"
)
_ASSESS_SUFFIX = re.compile(
    r"(?<=[。；;])\s*请评估答案(?:、记录练习反馈)?(?:并更新学习进度)?[。]?$"
)


def project_learning_request(text):
    return re.fullmatch(
        r"(?:我想|我要|我希望|请|能否|可不可以|可以|能不能|能)?(?:帮我|带我|教我)?"
        r"(?:学习|了解|学)(?:一下)?(?:某个|一个|这个|该|这份)?(?:开源)?(?:项目|仓库)(?:吗|么|吧)?[。？?！!]*",
        text.strip(),
    )


def explicit_actions(message):
    original = message.text
    phrase = original.strip().rstrip("。？?！!；;")
    # Anchored caller commands; quoted lesson/JD content is never parsed as a submission.
    if message.submission is not None:
        actions = [("submit_practice_answer", {})]
        if _ASSESS_SUFFIX.search(original):
            actions.append(("assess_practice", {}))
        return actions
    if message.module_ack is not None:
        return [("advance_learning_module", {})]
    if message.publication_ids:
        return [("use_reviewed_material", {})]
    if phrase in {"评估我的答案", "评估练习", "评价我的答案", "/assess"}:
        return [("assess_practice", {})]
    if re.fullmatch(r"(?:请)?(?:查询|查看)(?:任务|学习)?进度", phrase):
        return [("query_progress", {})]
    if re.fullmatch(r"(?:我)?确认(?:采用|启用)(?:刚才的|这份|当前)?学习计划(?:[，,].*)?", phrase):
        return [("accept_plan", {}), ("start_tutor", {})]
    if re.fullmatch(r"(?:请)?(?:生成|创建)(?:一道)?练习(?:题)?|开始练习|给我一道练习题", phrase):
        return [("start_practice", {})]
    if re.fullmatch(r"(?:创建|生成|制定)(?:一份)?学习计划", phrase):
        return [("propose_plan", {})]
    if message.kind == "jd":
        return [("import_jd", {"text": original})]
    repo = _REPO.fullmatch(phrase)
    if message.kind == "repository":
        return [("set_repository", {"target": repo.group(1) if repo else phrase})]
    if message.kind == "topic":
        return [("set_learning_topic", {"target": phrase})]
    if _MATERIAL_PLAN.fullmatch(phrase):
        return [("propose_plan", {})]
    if re.fullmatch(
        r"(?:请)?为[^，,。？！?]{1,80}生成一道练习题(?:[，,]并记录为当前学习模块的练习)?", phrase
    ):
        return [("start_practice", {})]
    if re.fullmatch(r"(?:请)?根据已发布知识解释[^，,。？！?]+(?:[，,]并引用具体项目代码)?", phrase):
        return [("start_tutor", {})]
    if re.fullmatch(
        r"(?:请)?为这个学习目标(?:搜索和调研|调研|搜索)合适的开源项目(?:[，,]优先\s*[\w.-]+/[\w.-]+)?(?:[，,]并构建经过审核的学习知识)?",
        phrase,
    ):
        return [("start_project_discovery", {})]
    if phrase in PROJECT_DISCOVERY_COMMANDS:
        return [("start_project_discovery", {})]
    if re.fullmatch(r"/language(?:\s.*)?", original.strip(), re.I) or re.fullmatch(
        LANGUAGE_PREFIX + r".+", phrase, re.I
    ):
        return [("select_implementation_language", {})]
    # A natural language instruction cannot name another account as a control target.
    if re.search(r"(?:暂停|恢复|继续).*(?:另一个用户|其他用户|别人的|他人)", phrase):
        return [("request_pause", {"foreign": True})]
    # Explicit same-chat module choice is never a paid question about the old module.
    selection = re.fullmatch(
        r"(?:/module\s+|(?:选择|切换到?)\s*(?:模块\s*|第))(.+?)(?:个?模块)?(?:(并讲解)|\s+(--teach))?",
        phrase,
        re.I,
    )
    if selection:
        actions = [("select_learning_module", {"selector": selection.group(1).strip()})]
        if selection.group(2) or selection.group(3):
            actions.append(("start_tutor", {}))
        return actions
    if (
        phrase.startswith("/module")
        or phrase.startswith("选择模块")
        or phrase.startswith("切换模块")
    ):
        return [("ask_clarification", {"slot": "scope_or_confirmation"})]
    if re.fullmatch(
        r"(?:请)?(?:帮我)?(?:回顾|查看|总结)(?:一下)?(?:我的|我)?(?:历史|之前的|上次的)?"
        r"(?:学习记录|练习记录|评估反馈)(?:[：:，,].+)?",
        phrase,
        re.S,
    ):
        return [("query_progress", {})]
    if _PROGRESS.fullmatch(phrase) or re.fullmatch(
        r"(?:我|我们)?(?:之前|上次|刚才|已经|目前|这次|今天)?(?:都)?(?:学(?:习)?(?:过|了|到)(?:了)?(?:什么|哪些(?:内容)?|哪(?:里|儿|一步))|讲(?:过|了)(?:什么|哪些内容))(?:了|吗)?",
        phrase,
    ):
        return [("query_progress", {})]
    if re.fullmatch(r"(?:请)?取消(?:当前任务|任务|当前工作流|工作流)?|/cancel", phrase):
        return [("cancel_workflow", {})]
    amendment = re.fullmatch(
        r"(?:我)?(?:需要|想|请)?\s*(?:增加|补充|增补|加上)\s*([\w.+# /-]+?)(?:技术栈|学习目标)?[，,]\s*(要求)?(掌握|熟悉|了解|精通)",
        phrase,
    )
    if amendment:
        base = len(original) - len(original.lstrip())
        target = amendment.group(1).strip()
        start = (
            base + amendment.start(1) + len(amendment.group(1)) - len(amendment.group(1).lstrip())
        )
        return [
            (
                "add_learning_objective",
                {
                    "target": target,
                    "target_depth": amendment.group(3),
                    "learning_priority": "required" if amendment.group(2) else "unspecified",
                    "target_span": {"start": start, "end": start + len(target)},
                    "depth_span": {
                        "start": base + amendment.start(3),
                        "end": base + amendment.end(3),
                    },
                    "priority_span": {
                        "start": base + amendment.start(2),
                        "end": base + amendment.end(2),
                    }
                    if amendment.group(2)
                    else None,
                },
            )
        ]
    if re.fullmatch(r"(?:先)?暂停(?:当前任务|任务|一下)?|/pause", phrase):
        return [("request_pause", {})]
    if re.fullmatch(r"(?:先)?暂停.*(?:另外导入|切换|另一个|其它的技术栈|其他技术栈).*", phrase):
        return [
            ("request_pause", {}),
            ("switch_focus", {"mode": "new"}),
            ("ask_clarification", {"slot": "new_jd_or_topic"}),
        ]
    if re.fullmatch(
        r"(?:请)?继续(?:刚才|之前|原来|原先)(?:的)?.{0,18}|(?:请)?恢复(?:当前)?任务|/resume", phrase
    ):
        return [("resume_workflow", {})]
    if phrase in {"切回上一次项目构建", "切回原项目构建"}:
        return [("switch_focus", {"mode": "project_build"})]
    if re.fullmatch(r"(?:切换|先看).*(?:技术栈|项目|目标)", phrase):
        return [("switch_focus", {"mode": "new"})]
    if re.fullmatch(r"(?:我)?(?:需要|想|请)?(?:修改|调整)(?:一下)?", phrase):
        return [("ask_clarification", {"slot": "target_to_modify"})]
    if _EVIDENCE_OR_TOPIC.fullmatch(phrase):
        return [("ask_clarification", {"slot": "evidence_or_topic"})]
    if phrase in {"确认", "我确认"}:
        return [("ask_clarification", {"slot": "scope_or_confirmation"})]
    topic = _ADD.fullmatch(phrase)
    if topic:
        return [("add_learning_topic", {"target": topic.group(1).strip()})]
    if phrase in {"补证重试", "重新研究", "/retry-build"}:
        return [("retry_build", {})]
    if phrase in {"确认提取", "开始提取", "/extract"}:
        return [("start_extraction", {})]
    if re.fullmatch(r"(?:我)?(?:确认|接受)(?:学习)?计划(?:[，,].*)?", phrase):
        return [("accept_plan", {}), ("start_tutor", {})]
    if re.fullmatch(
        r"(?:我)?(?:确认|同意)(?:岗位|学习)?(?:目标|要求)(?:[，,].*)?|(?:开始|请开始)研究这份岗位要求|/build",
        phrase,
    ):
        return [("start_build", {})]
    if re.fullmatch(r"(?:给我|帮我|请)?制定(?:学习)?计划|/plan", phrase):
        return [("propose_plan", {})]
    if re.fullmatch(r"开始下一步|下一步|继续分析", phrase):
        return [("propose_plan", {})]
    if re.fullmatch(r"(?:开始|继续)(?:当前)?(?:模块)?讲解|(?:请)?(?:开始|继续)学习|/teach", phrase):
        return [("start_tutor", {})]
    if re.fullmatch(r"(?:我)?(?:想|开始|请)?练习(?:这个机制|当前模块)?(?:[，,].*)?", phrase):
        return [("start_practice", {})]
    if phrase.startswith("开始讲解，") and phrase.partition("，")[2].strip():
        return [("start_tutor", {})]
    if phrase in {"没理解", "没听懂", "我没理解", "我没听懂", "不理解", "我不理解", "记录练习反馈"}:
        return [("record_feedback", {})]
    jd = _JD.fullmatch(original.strip())
    if jd:
        text = jd.group("text") or jd.group("description")
        return [("import_jd", {"text": text})]
    # Retain direct declarative requirements, but never shortcut a question or
    # an instruction about importing/explaining the requirements themselves.
    if _JD_REQUIREMENT.fullmatch(phrase) and not re.search(
        r"[？?]|如何|怎么|什么|是否|吗|解释|含义|导入", phrase
    ):
        return [("import_jd", {"text": original})]
    implementation_question = bool(re.search(r"如何|怎么|实现|调用关系|源码|函数", phrase))
    if repo and not implementation_question:
        return [("set_repository", {"target": repo.group(1)})]
    if project_learning_request(original):
        return [("set_learning_topic", {"target": "项目学习"})]
    topic = _TOPIC.fullmatch(phrase)
    if topic and not implementation_question:
        return [("set_learning_topic", {"target": topic.group(1)})]
    return None


def bound_plan(conversation, workflow, message, actions):
    from ..contracts_practice_dialogue_v1 import PracticeDialogueMessageV1

    if isinstance(message, PracticeDialogueMessageV1):
        from ..contracts_conversation_actions_v4 import ConversationActionPlanV4

        return ConversationActionPlanV4(
            conversation_id=conversation.id,
            expected_focus_revision=message.expected_focus_revision,
            target_workflow_id=workflow.id if workflow else None,
            idempotency_key=message.idempotency_key,
            actions=[dict(step_id="1", action={"type": message.intent.type})],
        )
    if getattr(message, "contract", None) == "learning-dialogue-v1" or any(
        name
        in {
            "start_learning_session",
            "learning_followup",
            "authorize_tutor_request",
            "select_learning_module",
        }
        for name, _ in actions
    ):
        from ..contracts_conversation_actions_v3 import ActionStepV3, ConversationActionPlanV3

        return ConversationActionPlanV3(
            conversation_id=conversation.id,
            expected_focus_revision=message.expected_focus_revision,
            target_workflow_id=workflow.id if workflow else None,
            idempotency_key=message.idempotency_key,
            actions=[
                ActionStepV3(
                    step_id=str(index),
                    depends_on=[str(index - 1)] if index > 1 else [],
                    action={"type": name, **args},
                )
                for index, (name, args) in enumerate(actions, 1)
            ],
        )
    if any(name in {"add_learning_objective", "cancel_workflow"} for name, _ in actions):
        from ..contracts_conversation_actions_v2 import ActionStepV2, ConversationActionPlanV2

        return ConversationActionPlanV2(
            conversation_id=conversation.id,
            expected_focus_revision=message.expected_focus_revision,
            target_workflow_id=workflow.id if workflow else None,
            idempotency_key=message.idempotency_key,
            actions=[
                ActionStepV2(
                    step_id=str(index),
                    depends_on=[str(index - 1)] if index > 1 else [],
                    action={"type": name, **args},
                )
                for index, (name, args) in enumerate(actions, 1)
            ],
        )
    steps = [
        ActionStep(
            step_id=str(index),
            depends_on=[str(index - 1)] if index > 1 else [],
            action={"type": name, **args},
        )
        for index, (name, args) in enumerate(actions, 1)
    ]
    return ConversationActionPlan(
        conversation_id=conversation.id,
        expected_focus_revision=message.expected_focus_revision,
        target_workflow_id=workflow.id if workflow else None,
        idempotency_key=message.idempotency_key,
        actions=steps,
    )
