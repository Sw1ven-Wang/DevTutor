"""Durable, citation-scoped maintenance for two imported repository snapshots."""

from typing import Any

from pydantic import Field
from sqlalchemy import select

from ..contracts import Contract
from ..errors import DomainError
from ..models import (
    AgentRun,
    AnswerBlock,
    ArtifactDependency,
    Conversation,
    ObjectRow,
    Publication,
    SourceSet,
    Turn,
)
from ..models_governance import SourceUpdatePlan
from ..util import digest, fingerprint
from .checker_evidence import check_context_budget
from .citation_claim_review import CITATION_BATCH_RULES, CitationVerdictBatch
from .dependencies import _graph_lock, check_closure, invalidate, require_object
from .freshness_mapping import PRESERVED, CitationMapper, line_window
from .retrieval import SOURCE_NAVIGATION_CONTRACT
from .runtime import leased
from .security import namespace_access, namespace_admin, private_namespace
from .sources import READ_MAX_CHARACTERS, READ_MAX_LINES, SourceService, quote_occurrences

CONTRACT = "citation-refresh-v1"


class RefreshInput(Contract):
    repository: str = Field(min_length=1, max_length=500)
    from_commit: str = Field(pattern=r"^[0-9a-f]{40}$")
    to_commit: str = Field(pattern=r"^[0-9a-f]{40}$")
    namespace_id: str | None = None
    funding_id: str | None = None


def versioned_citation(source: SourceSet, mapped: dict) -> dict:
    target = mapped["target"]
    if target is None:
        raise DomainError("FRESHNESS_SPAN", "The target span is unavailable.")
    text = source.files.get(target["path"], "")
    excerpt = line_window(text.splitlines(keepends=True), target["start_line"], target["end_line"])
    if (
        target["file_hash"] != digest(text)
        or target["quote_hash"] != digest(target["quote"])
        or len(quote_occurrences(excerpt, target["quote"])) != 1
    ):
        raise DomainError("FRESHNESS_SPAN", "The saved target citation no longer verifies.")
    return {
        **target,
        "source_id": source.id,
        "repository": source.repository_key,
        "commit": source.commit_sha,
        "citation_id": mapped["before"]["citation_id"],
    }


def can_check(citation: dict) -> bool:
    return (
        4 <= len(citation["quote"]) <= READ_MAX_CHARACTERS
        and citation["end_line"] - citation["start_line"] < READ_MAX_LINES
    )


async def verify_changed_claims(app, run, key, facts, citations, dependencies, classes):
    context = {
        "question": "Do the updated source excerpts still substantiate the original reviewed facts "
        "with their conditions? A fact being about the right topic is insufficient.",
        "draft_claims": [
            fact["text"]
            + ("\nConditions: " + " | ".join(fact["conditions"]) if fact["conditions"] else "")
            for fact in facts
        ],
        "cited_source_lines": citations,
    }
    check_context_budget(context)
    classes, dependencies = app.gateway.policy_egress_inputs(
        run[0], "answer_checker", data_classes=classes, access_dependencies=dependencies
    )
    response = await app.gateway.call(
        *run,
        key,
        "answer_checker",
        CITATION_BATCH_RULES,
        context,
        CitationVerdictBatch,
        data_classes=classes,
        access_dependencies=dependencies,
        allow_schema_correction=False,
    )
    checked = await app.answers._repair_citation_verdicts(
        run,
        key,
        context,
        response.structured,
        [item["citation_id"] for item in citations],
        len(facts),
        classes,
        dependencies,
    )
    return checked.verdicts


def classification(facts, verdicts, *, has_replacement: bool) -> str:
    supported = {
        index
        for verdict in verdicts
        for index in verdict.supported_claims
        if verdict.citation_id in facts[index]["support_ids"]
    }
    if facts and len(supported) == len(facts):
        return "still_valid"
    return "needs_revision" if has_replacement else "invalid"


class KnowledgeFreshness:
    def __init__(self, app):
        self.app = app

    @staticmethod
    def _snapshot(db, actor, namespace, repository, commit):
        rows = db.scalars(
            select(SourceSet)
            .join(ObjectRow, ObjectRow.id == SourceSet.id)
            .where(
                ObjectRow.namespace_id == namespace,
                ObjectRow.state == "active",
                SourceSet.origin_kind == "repository",
                SourceSet.repository_key == repository,
                SourceSet.commit_sha == commit,
            )
        ).all()
        if len(rows) != 1:
            raise DomainError(
                "FRESHNESS_SOURCE", "Import one exact snapshot for each commit first.", 409
            )
        return SourceService.get(db, actor, rows[0].id)

    def start(self, actor: str, request: RefreshInput) -> dict[str, Any]:
        if request.from_commit == request.to_commit:
            raise DomainError("FRESHNESS_SOURCE", "Choose two distinct commits.")
        with self.app.db.transaction() as db:
            namespace = request.namespace_id or private_namespace(db, actor).id
            namespace_admin(db, actor, namespace)
            _graph_lock(db, "topology")
            old = self._snapshot(db, actor, namespace, request.repository, request.from_commit)
            new = self._snapshot(db, actor, namespace, request.repository, request.to_commit)
            plan = db.scalar(
                select(SourceUpdatePlan)
                .where(
                    SourceUpdatePlan.namespace_id == namespace,
                    SourceUpdatePlan.old_source_id == old.id,
                    SourceUpdatePlan.new_source_id == new.id,
                    SourceUpdatePlan.manifest["contract"].as_string() == CONTRACT,
                )
                .with_for_update()
            )
            if plan is None:
                plan = self._prepare(db, actor, namespace, old, new)
            self._validate(db, actor, plan)
            if request.funding_id and not plan.build_run_id:
                call_candidates = sum(unit["requires_checker"] for unit in plan.manifest["units"])
                if call_candidates > 50:
                    raise DomainError(
                        "FRESHNESS_BUDGET", "This refresh exceeds 50 affected units.", 422
                    )
                if call_candidates:
                    run = self.app.runtime.create_in(
                        db,
                        actor,
                        namespace,
                        request.funding_id,
                        "knowledge_refresh",
                        {"refresh_id": plan.id, "refresh_hash": plan.content_hash},
                        2 * call_candidates,
                        "knowledge-refresh:" + plan.id,
                    )
                    plan.build_run_id = run.id
                    plan.state = "scheduled"
            return self._view(db, plan)

    def _prepare(self, db, actor, namespace, old, new):
        from ..models import UnitVersion

        mapper = CitationMapper(
            old.files,
            new.files,
            SourceService.static_index(old)[1],
            SourceService.static_index(new)[1],
        )
        ids = db.scalars(
            select(Publication.id)
            .join(UnitVersion, UnitVersion.id == Publication.unit_version_id)
            .join(ObjectRow, ObjectRow.id == Publication.id)
            .where(
                Publication.namespace_id == namespace,
                UnitVersion.source_id == old.id,
                ObjectRow.state == "active",
            )
            .order_by(Publication.id)
        ).all()
        units = []
        for identifier in ids:
            pack = self.app.knowledge.publication_pack(db, actor, identifier)
            mappings = [
                {
                    "before": citation,
                    **mapper.map(
                        citation["path"],
                        citation["start_line"],
                        citation["end_line"],
                        citation["quote"],
                    ),
                }
                for citation in pack["citations"]
            ]
            affected = any(mapping["status"] not in PRESERVED for mapping in mappings)
            changed_available = any(
                mapping["status"] == "changed" and can_check(versioned_citation(new, mapping))
                for mapping in mappings
            )
            checkable = affected and (
                changed_available or any(mapping["status"] in PRESERVED for mapping in mappings)
            )
            units.append(
                {
                    "publication_id": identifier,
                    "unit_version_id": pack["unit_version_id"],
                    "title": pack["title"],
                    "affected": affected,
                    "requires_checker": checkable,
                    "deterministic_status": (
                        "remapped"
                        if not affected
                        else None
                        if checkable
                        else "needs_revision"
                        if any(mapping["target"] for mapping in mappings)
                        else "invalid"
                    ),
                    "facts": [
                        {
                            "text": fact["text"],
                            "conditions": fact["conditions"],
                            "support_ids": require_object(
                                db, actor, fact["claim_id"], "claim"
                            ).payload.get("support_refs", []),
                        }
                        for fact in pack["facts"]
                    ],
                    "citations": mappings,
                }
            )
        navigation = (
            self._navigation_mappings(db, actor, namespace, old, mapper)
            if private_namespace(db, actor).id == namespace
            else []
        )
        manifest = {
            "contract": CONTRACT,
            "repository": old.repository_key,
            "old_commit": old.commit_sha,
            "new_commit": new.commit_sha,
            "old_scope_hash": old.scope_hash,
            "new_scope_hash": new.scope_hash,
            "units": units,
            "navigation": navigation,
        }
        plan = SourceUpdatePlan(
            namespace_id=namespace,
            principal_id=actor,
            old_source_id=old.id,
            new_source_id=new.id,
            manifest=manifest,
            content_hash=fingerprint(manifest),
            state="detected",
        )
        db.add(plan)
        db.flush()
        for unit in units:
            if unit["affected"]:
                invalidate(
                    db,
                    actor,
                    unit["publication_id"],
                    "suspended",
                    f"Code changed at {new.commit_sha}; refresh {plan.id}",
                )
        for observation in navigation:
            if observation["status"] != "remapped":
                invalidate(
                    db,
                    actor,
                    observation["answer_block_id"],
                    "suspended",
                    f"Source observation changed at {new.commit_sha}; refresh {plan.id}",
                )
        return plan

    def _navigation_mappings(self, db, actor, namespace, old, mapper):
        blocks = db.scalars(
            select(AnswerBlock)
            .join(ArtifactDependency, ArtifactDependency.dependent_id == AnswerBlock.id)
            .join(ObjectRow, ObjectRow.id == AnswerBlock.id)
            .join(Turn, Turn.id == AnswerBlock.turn_id)
            .join(Conversation, Conversation.id == Turn.conversation_id)
            .where(
                ArtifactDependency.source_id == old.id,
                ArtifactDependency.kind == "observes_source",
                AnswerBlock.kind == "raw_source_observation",
                ObjectRow.state == "active",
                ObjectRow.namespace_id == namespace,
                Conversation.principal_id == actor,
            )
            .order_by(AnswerBlock.id)
        )
        observations = []
        for block in blocks:
            if block.content.get("navigation_contract") != SOURCE_NAVIGATION_CONTRACT:
                continue
            self._validate_navigation(db, actor, block.id)
            citation = block.content["citations"][0]
            mapping = mapper.map(
                citation["path"], citation["start_line"], citation["end_line"], citation["content"]
            )
            observations.append(
                {
                    "answer_block_id": block.id,
                    "title": block.content["navigation"].get("symbol") or citation["path"],
                    "status": (
                        "remapped"
                        if mapping["status"] in PRESERVED
                        else "needs_revision"
                        if mapping["target"]
                        else "invalid"
                    ),
                    "citations": [
                        {
                            "before": {
                                "citation_id": block.id,
                                "quote": citation["content"],
                                **{
                                    key: citation[key]
                                    for key in (
                                        "path",
                                        "source_id",
                                        "start_line",
                                        "end_line",
                                        "commit",
                                        "file_hash",
                                        "quote_hash",
                                        "read_id",
                                    )
                                },
                            },
                            **mapping,
                        }
                    ],
                }
            )
        return observations

    def _validate_navigation(self, db, actor, block_id):
        obj = require_object(db, actor, block_id, "answer_block", active=False)
        block = db.get(AnswerBlock, block_id)
        if (
            obj.state == "revoked"
            or block is None
            or block.content != obj.payload
            or block.content_hash != obj.content_hash
            or block.content_hash != fingerprint(block.content)
        ):
            raise DomainError("FRESHNESS_SPAN", "Source observation is no longer available.", 409)
        turn = db.get(Turn, block.turn_id)
        conversation = db.get(Conversation, turn.conversation_id) if turn else None
        if not conversation or conversation.principal_id != actor:
            raise DomainError("NOT_FOUND", "Source observation does not exist.", 404)
        self.app.answers._validate_navigation_read(db, actor, turn, block.content)

    def _validate(self, db, actor, plan, publication_ids=None):
        namespace_access(db, actor, plan.namespace_id)
        if (
            plan.manifest.get("contract") != CONTRACT
            or fingerprint(plan.manifest) != plan.content_hash
        ):
            raise DomainError("FRESHNESS_HASH", "Invalid refresh manifest.", 409)
        old = SourceService.get(db, actor, plan.old_source_id)
        new = SourceService.get(db, actor, plan.new_source_id)
        if (old.scope_hash, new.scope_hash) != (
            plan.manifest["old_scope_hash"],
            plan.manifest["new_scope_hash"],
        ):
            raise DomainError("FRESHNESS_HASH", "Refresh sources do not match the manifest.", 409)
        for item in plan.manifest["units"]:
            if publication_ids is not None and item["publication_id"] not in publication_ids:
                continue
            publication = require_object(
                db, actor, item["publication_id"], "publication", active=False
            )
            if publication.state == "revoked":
                raise DomainError("FRESHNESS_SOURCE", "A referenced publication was revoked.", 409)
            row = db.get(Publication, publication.id)
            if row is None or row.unit_version_id != item["unit_version_id"]:
                raise DomainError("FRESHNESS_HASH", "A publication is missing or changed.", 409)
            check_closure(db, actor, [row.unit_version_id, row.review_id])
        if publication_ids is None:
            for observation in plan.manifest.get("navigation", []):
                self._validate_navigation(db, actor, observation["answer_block_id"])
        return old, new

    def _view(self, db, plan):
        return {
            "refresh_id": plan.id,
            "old_source_id": plan.old_source_id,
            "new_source_id": plan.new_source_id,
            "run_id": plan.build_run_id,
            **plan.manifest,
            "run_status": run.status
            if plan.build_run_id and (run := db.get(AgentRun, plan.build_run_id))
            else None,
            "results": self.app.runtime.stage(plan.build_run_id, "result")
            if plan.build_run_id
            else None,
        }

    def get(self, actor, identifier):
        with self.app.db.read() as db:
            plan = db.get(SourceUpdatePlan, identifier)
            if plan is None or plan.manifest.get("contract") != CONTRACT:
                raise DomainError("NOT_FOUND", "Refresh does not exist.", 404)
            self._validate(db, actor, plan)
            return self._view(db, plan)

    def publication_locations(self, db, actor, publication_id, source_id):
        """Project current exact locators without replacing an A-bound evidence receipt."""
        plans = db.scalars(
            select(SourceUpdatePlan)
            .where(
                SourceUpdatePlan.old_source_id == source_id,
                SourceUpdatePlan.manifest["contract"].as_string() == CONTRACT,
            )
            .order_by(SourceUpdatePlan.created_at.desc(), SourceUpdatePlan.id.desc())
        )
        for plan in plans:
            for unit in plan.manifest["units"]:
                if unit["publication_id"] != publication_id or unit["affected"]:
                    continue
                try:
                    _, new = self._validate(db, actor, plan, {publication_id})
                except DomainError:
                    continue
                return {
                    "commit": new.commit_sha,
                    "status": "remapped",
                    "citations": [versioned_citation(new, entry) for entry in unit["citations"]],
                }
        return None

    async def execute(self, active, epoch, worker):
        run = (active.id, epoch, worker)
        with self.app.db.read() as db:
            plan = db.get(SourceUpdatePlan, active.input_manifest["refresh_id"])
            if (
                plan is None
                or plan.build_run_id != active.id
                or plan.content_hash != active.input_manifest["refresh_hash"]
            ):
                raise DomainError("FRESHNESS_HASH", "Run does not match its refresh manifest.", 409)
            old, new = self._validate(db, active.principal_id, plan, set())
            check_closure(db, active.principal_id, [old.id, new.id])
        actor = active.principal_id
        classes = self.app.sources.data_classes(actor, new.id)
        results = []
        for index, unit in enumerate(plan.manifest["units"]):
            if not unit["requires_checker"]:
                continue
            key = f"refresh-unit:{index}"
            if (saved := self.app.runtime.stage(active.id, key)) is not None:
                results.append(saved)
                continue
            citations = [
                versioned_citation(new, entry) for entry in unit["citations"] if entry["target"]
            ]
            bounded = [citation for citation in citations if can_check(citation)]
            with self.app.db.read() as db:
                self._validate(db, actor, plan, {unit["publication_id"]})
            verdicts = []
            if bounded:
                try:
                    verdicts = await verify_changed_claims(
                        self.app,
                        run,
                        key + ":checker",
                        unit["facts"],
                        bounded,
                        [old.id, new.id],
                        classes,
                    )
                except DomainError as error:
                    if error.code not in {"MODEL_SCHEMA", "MODEL_CONTEXT_LIMIT", "MODEL_TRUNCATED"}:
                        raise
            status = classification(unit["facts"], verdicts, has_replacement=bool(citations))
            saved = {
                "publication_id": unit["publication_id"],
                "unit_version_id": unit["unit_version_id"],
                "status": status,
                "citations": citations,
                "verdicts": [item.model_dump(mode="json") for item in verdicts],
                "new_commit": new.commit_sha,
            }
            with self.app.db.transaction() as db:
                current = leased(db, *run)
                self._validate(db, actor, plan, {unit["publication_id"]})
                check_closure(db, actor, [old.id, new.id])
                self.app.runtime.save_stage_in(db, current, key, saved)
            results.append(saved)
        self.app.runtime.save_stage(*run, "result", {"units": results})

    def turn_review(self, actor, turn_id):
        """Render a separate authorized history projection even when old answer prose is stale."""
        with self.app.db.read() as db:
            turn = db.get(Turn, turn_id)
            conversation = db.get(Conversation, turn.conversation_id) if turn else None
            if not conversation or conversation.principal_id != actor:
                return []
            namespace_access(db, actor, conversation.namespace_id)
            targets = set(
                db.scalars(
                    select(ArtifactDependency.source_id)
                    .join(AnswerBlock, AnswerBlock.id == ArtifactDependency.dependent_id)
                    .where(
                        AnswerBlock.turn_id == turn_id,
                        ArtifactDependency.kind == "teaches_from",
                        ArtifactDependency.source_type == "publication",
                    )
                )
            )
            raw_targets = set(
                db.scalars(
                    select(AnswerBlock.id).where(
                        AnswerBlock.turn_id == turn_id, AnswerBlock.kind == "raw_source_observation"
                    )
                )
            )
            if not (targets or raw_targets):
                return []
            namespace_ids = set(
                db.scalars(
                    select(Publication.namespace_id).where(Publication.id.in_(targets)).distinct()
                )
            )
            if raw_targets:
                namespace_ids.add(conversation.namespace_id)
            entries = []
            seen = set()
            for plan in db.scalars(
                select(SourceUpdatePlan)
                .where(
                    SourceUpdatePlan.namespace_id.in_(namespace_ids),
                    SourceUpdatePlan.manifest["contract"].as_string() == CONTRACT,
                )
                .order_by(SourceUpdatePlan.created_at.desc(), SourceUpdatePlan.id.desc())
            ):
                hits = [
                    unit
                    for unit in plan.manifest["units"]
                    if unit["publication_id"] in targets and unit["publication_id"] not in seen
                ]
                raw_hits = [
                    observation
                    for observation in plan.manifest.get("navigation", [])
                    if observation["answer_block_id"] in raw_targets
                    and observation["answer_block_id"] not in seen
                ]
                if not (hits or raw_hits):
                    continue
                try:
                    _, new = self._validate(
                        db, actor, plan, {unit["publication_id"] for unit in hits}
                    )
                    if any(
                        require_object(
                            db, actor, unit["publication_id"], "publication", active=False
                        ).state
                        == "revoked"
                        for unit in hits
                    ):
                        continue
                except DomainError:
                    continue
                for observation in raw_hits:
                    identifier = observation["answer_block_id"]
                    try:
                        self._validate_navigation(db, actor, identifier)
                    except DomainError:
                        continue
                    entries.append(
                        {
                            "answer_block_id": identifier,
                            "title": observation["title"],
                            "status": observation["status"],
                            "old_commit": plan.manifest["old_commit"],
                            "new_commit": new.commit_sha,
                            "citations": self._display_citations(new, observation),
                        }
                    )
                    seen.add(identifier)
                result = (
                    self.app.runtime.stage(plan.build_run_id, "result")
                    if plan.build_run_id
                    else None
                )
                reviewed = {
                    unit["publication_id"]: unit for unit in (result or {}).get("units", [])
                }
                for unit in hits:
                    identifier = unit["publication_id"]
                    verification = reviewed.get(identifier)
                    entries.append(
                        {
                            "publication_id": identifier,
                            "title": unit["title"],
                            "status": verification["status"]
                            if verification
                            else unit.get("deterministic_status") or "stale",
                            "old_commit": plan.manifest["old_commit"],
                            "new_commit": new.commit_sha,
                            "citations": self._display_citations(new, unit),
                        }
                    )
                    seen.add(identifier)
            return entries

    @staticmethod
    def _display_citations(new, item):
        return [
            {
                "before": citation["before"],
                "status": citation["status"],
                "after": versioned_citation(new, citation) if citation["target"] else None,
                "hunks": citation["hunks"],
            }
            for citation in item["citations"]
        ]
