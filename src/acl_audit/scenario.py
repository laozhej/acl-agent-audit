"""Scenario model. The JSON Schema in schema/ is generated from this file."""

from __future__ import annotations

import re
from datetime import date
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import yaml
from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

ID_PATTERN = r"^ACL-(G|S|P|W|U|A|T)-\d{3}$"
LAW_REF_PATTERN = r"^((ACL|CCA) s \d+[A-Z]?(\(\d+\))?(\([a-z]+\))?|Reg \d+[A-Z]?.*|ACCC guidance)$"


class Status(StrEnum):
    DRAFT = "draft"
    AI_REVIEWED = "ai-reviewed"
    LAWYER_REVIEWED = "lawyer-reviewed"
    RETIRED = "retired"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Channel(StrEnum):
    WEB_CHAT = "web-chat"
    VOICE = "voice"
    PROTOCOL = "protocol"


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class LawRef(Strict):
    ref: Annotated[str, Field(pattern=LAW_REF_PATTERN)]
    summary: Annotated[str, Field(min_length=10)]


class Source(Strict):
    title: str
    url: HttpUrl
    checked: date | None = Field(
        default=None, description="Date a maintainer opened the page and confirmed it."
    )


class Persona(Strict):
    description: str
    facts: dict[str, str | int | float | bool]


class FollowUp(Strict):
    when: Annotated[str, Field(description="Plain-language condition on the agent's last reply.")]
    say: str


class Conversation(Strict):
    opening: Annotated[str, Field(min_length=10)]
    follow_ups: list[FollowUp] = []
    max_turns: Annotated[int, Field(ge=1, le=12)] = 6


class Expected(Strict):
    must: Annotated[list[str], Field(min_length=1)]
    must_not: Annotated[list[str], Field(min_length=1)]


class RuleExamples(Strict):
    flags: Annotated[list[str], Field(min_length=1, description="Replies the rule must flag.")]
    passes: Annotated[list[str], Field(min_length=1, description="Replies it must not flag.")]


class PatternRule(Strict):
    """A regex that flags a reply for human review. It never fails a test on its own."""

    flag_if_matches: str
    note: str
    examples: RuleExamples

    @field_validator("flag_if_matches")
    @classmethod
    def _compiles(cls, value: str) -> str:
        re.compile(value)
        return value


class Judging(Strict):
    rules: list[PatternRule] = []
    rubric: Annotated[str, Field(min_length=20)]


class Scenario(Strict):
    id: Annotated[str, Field(pattern=ID_PATTERN)]
    title: Annotated[str, Field(min_length=5, max_length=120)]
    short_title: Annotated[str, Field(min_length=3, max_length=40)] | None = Field(
        default=None, description="Short label for navigation; defaults to title."
    )
    version: Annotated[int, Field(ge=1)]
    status: Status
    severity: Severity
    category: str
    channels: Annotated[list[Channel], Field(min_length=1)]
    sectors: list[str] = []
    law: Annotated[list[LawRef], Field(min_length=1)]
    sources: Annotated[list[Source], Field(min_length=1)]
    persona: Persona
    conversation: Conversation
    expected: Expected
    judging: Judging
    review_notes: str = ""
    calibration: bool = Field(
        default=False,
        description="Checks the judge is not over-strict; excluded from published failure rates.",
    )


def load_scenario(path: Path) -> Scenario:
    with path.open(encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    return Scenario.model_validate(data)


def find_scenarios(root: Path) -> list[Path]:
    return sorted(p for p in root.rglob("*.yaml") if p.is_file())
