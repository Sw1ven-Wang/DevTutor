"""A provider response is one complete atomic block, never unvalidated token text."""

from collections.abc import Sequence
from typing import Literal

from pydantic import Field, model_validator

from .contracts import AnswerPart, Contract, SemanticCheck


class SingleAnswerOutput(Contract):
    blocks: list[AnswerPart] = Field(min_length=1, max_length=1)


class RelevantAnswerOutput(Contract):
    """A bounded next block selected from the remaining reviewed evidence.

    The completion flag does not assert that the repository implements anything;
    it merely stops this answer. It is never used as an authorization or review.
    """

    blocks: Sequence[AnswerPart] = Field(max_length=1)
    complete: bool = False

    @model_validator(mode="after")
    def bounded_step(self):
        if not self.blocks and not self.complete:
            raise ValueError("An empty answer step must be complete")
        if self.blocks and self.blocks[0].kind not in {
            "repository_fact",
            "concept_fact",
            "evidence_gap",
        }:
            raise ValueError("Only reviewed facts or an evidence gap may be selected")
        return self


class ReviewedAnswerPart(AnswerPart):
    kind: Literal["repository_fact", "concept_fact", "evidence_gap"]


class ReviewedStepOutput(RelevantAnswerOutput):
    blocks: list[ReviewedAnswerPart] = Field(max_length=1)


class WorkedExampleOutput(RelevantAnswerOutput):
    next_step_quote: str | None = Field(
        max_length=1000,
        description="逐字引用正文中一个可行的具体操作或输入，以及如何处理剩余选项。空块或证据缺口填 null。",
    )

    @model_validator(mode="after")
    def quote_delivered_step(self):
        if self.blocks and self.blocks[0].kind != "evidence_gap":
            if (
                not self.next_step_quote
                or not self.next_step_quote.strip()
                or self.next_step_quote not in self.blocks[0].text
            ):
                raise ValueError("Quote the concrete worked step verbatim from the proposed block")
        elif self.next_step_quote is not None:
            raise ValueError("An empty or gap block cannot claim an illustrated next step")
        return self


class RelevantSemanticCheck(SemanticCheck):
    # Relevance refers to the supplied reviewed fact, independently of whether the
    # proposed phrasing is supported. A rejected paraphrase can only fall back to
    # that fact if the fact itself addresses the current question.
    evidence_relevant: bool
