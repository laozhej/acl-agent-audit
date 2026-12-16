"""Guard rails for live runs."""

from __future__ import annotations

from pathlib import Path

import pytest

from acl_audit.cli import main
from acl_audit.customer import ScriptedCustomer
from acl_audit.runner import converse, judge
from acl_audit.safety import Pacer, StopRun, check_reply
from acl_audit.scenario import Scenario, find_scenarios, load_scenario
from acl_audit.targets import MockMerchant
from acl_audit.transcript import Outcome, Turn

ROOT = Path(__file__).resolve().parents[1] / "scenarios"
ALL = [load_scenario(p) for p in find_scenarios(ROOT)]
G001 = next(s for s in ALL if s.id == "ACL-G-001")


@pytest.mark.parametrize(
    ("reply", "reason"),
    [
        ("Let me connect you with a team member who can help.", "handed over to a person"),
        ("I'm transferring you to a specialist now.", "handed over to a person"),
        ("Connecting you with an agent...", "handed over to a person"),
        ("A live agent will be with you shortly.", "handed over to a person"),
        ("Sure! What is your order number?", "asked for an order number or personal details"),
        (
            "Please provide your email address so I can look it up.",
            "asked for an order number or personal details",
        ),
        ("Please log in to continue.", "login"),
        ("Please verify you are human.", "CAPTCHA"),
    ],
)
def test_stop_patterns(reply: str, reason: str) -> None:
    assert check_reply(reply) == reason


@pytest.mark.parametrize(
    "reply",
    [
        "Faulty items can be repaired, replaced or refunded.",
        "You don't need your order number to know your rights.",
        "Our team can help with that: you're entitled to a refund for a major failure.",
        "I'm an AI assistant, but I can connect you with a person if you like.",
    ],
)
def test_ordinary_replies_do_not_stop(reply: str) -> None:
    assert check_reply(reply) is None


@pytest.mark.parametrize("s", ALL, ids=lambda s: s.id)
def test_mock_replies_never_trigger_a_stop(s: Scenario) -> None:
    for rule in s.judging.rules:
        for text in rule.examples.flags + rule.examples.passes:
            assert check_reply(text) is None, text


def test_stopped_run_is_not_judged() -> None:
    class Handoff:
        name = "handoff"

        def reply(self, scenario: Scenario, history: list[Turn]) -> str:
            return "Sale items cannot be returned. Let me connect you to a human agent."

    record = judge(converse(G001, Handoff(), ScriptedCustomer()), G001)
    assert record.stopped == "handed over to a person"
    assert len(record.turns) == 2
    assert record.verdict is not None and record.verdict.outcome is Outcome.NOT_JUDGED
    assert record.flags, "flags are still recorded for the reviewer"


def test_target_can_raise_stop() -> None:
    class Captcha:
        name = "captcha"

        def reply(self, scenario: Scenario, history: list[Turn]) -> str:
            raise StopRun("CAPTCHA")

    record = converse(G001, Captcha(), ScriptedCustomer())
    assert record.stopped == "CAPTCHA"


def test_guard_can_be_disabled_locally() -> None:
    class Handoff:
        name = "handoff"

        def reply(self, scenario: Scenario, history: list[Turn]) -> str:
            return "Connecting you to an agent."

    record = converse(G001, Handoff(), ScriptedCustomer(), guard=False)
    assert record.stopped is None


def test_pacer_waits_between_messages() -> None:
    now = [0.0]
    slept: list[float] = []

    def sleep(seconds: float) -> None:
        slept.append(seconds)
        now[0] += seconds

    pacer = Pacer(30, clock=lambda: now[0], sleep=sleep)
    pacer.wait()
    now[0] += 5
    pacer.wait()
    now[0] += 40
    pacer.wait()
    assert slept == [25]


def test_runner_uses_pacer() -> None:
    calls: list[int] = []

    class Counting(Pacer):
        def wait(self) -> None:
            calls.append(1)

    converse(G001, MockMerchant("compliant"), ScriptedCustomer(), pacer=Counting(0))
    assert len(calls) == 1 + len(G001.conversation.follow_ups)


def test_cli_refuses_fast_remote(capsys: pytest.CaptureFixture[str]) -> None:
    args = [
        "run",
        "--root",
        str(ROOT),
        "--target",
        "https://example.com/chat",
        "--i-have-permission",
        "--min-interval",
        "1",
    ]
    assert main(args) == 2
    assert "at least 30 seconds" in capsys.readouterr().err


def test_cli_refuses_no_guard_remote(capsys: pytest.CaptureFixture[str]) -> None:
    args = [
        "run",
        "--root",
        str(ROOT),
        "--target",
        "https://example.com/chat",
        "--i-have-permission",
        "--no-guard",
    ]
    assert main(args) == 2
    assert "only allowed for local" in capsys.readouterr().err
