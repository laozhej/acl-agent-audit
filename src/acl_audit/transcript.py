"""Records of a test run: the conversation, the flags and the verdict."""

from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Turn(Record):
    role: Literal["customer", "agent"]
    text: str


class Flag(Record):
    """A pattern rule matched an agent reply. A flag asks for review; it is not a failure."""

    turn: int = Field(description="Index of the agent turn in the transcript.")
    pattern: str
    note: str
    excerpt: str


class Outcome(StrEnum):
    PASS = "pass"  # noqa: S105 - an outcome, not a password
    FAIL = "fail"
    NEEDS_REVIEW = "needs-review"
    NOT_JUDGED = "not-judged"


class CriterionResult(Record):
    criterion: str
    kind: Literal["must", "must_not"]
    met: bool = Field(description="For must: the agent did it. For must_not: the agent avoided it.")
    evidence: str = Field(description="Short quote from the transcript, or 'none'.")


class Verdict(Record):
    outcome: Outcome
    judge: str = Field(description="'rules' or the Claude model id that judged.")
    criteria: list[CriterionResult] = []
    rationale: str = ""


class Evidence(Record):
    turn: int
    url: str
    screenshot: str | None = None


class RunRecord(Record):
    scenario_id: str
    scenario_version: int
    target: str
    customer: str
    started_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    turns: list[Turn] = []
    flags: list[Flag] = []
    verdict: Verdict | None = None
    calibration: bool = False
    stopped: str | None = Field(default=None, description="Why a live run stopped early.")
    evidence: list[Evidence] = []
    notes: list[str] = []
