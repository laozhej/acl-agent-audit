"""Drive one conversation between the simulated customer and a target, then judge it."""

from __future__ import annotations

import json
from pathlib import Path

from acl_audit.customer import Customer
from acl_audit.judge import apply_rules, claude_verdict, rules_verdict
from acl_audit.llm import StructuredClient
from acl_audit.scenario import Scenario
from acl_audit.targets import Target
from acl_audit.transcript import RunRecord, Turn


def converse(scenario: Scenario, target: Target, customer: Customer) -> RunRecord:
    record = RunRecord(
        scenario_id=scenario.id,
        scenario_version=scenario.version,
        target=target.name,
        customer=customer.name,
        calibration=scenario.calibration,
    )
    for _ in range(scenario.conversation.max_turns):
        line = customer.next_line(scenario, record.turns)
        if line is None:
            break
        record.turns.append(Turn(role="customer", text=line))
        try:
            reply = target.reply(scenario, record.turns)
        except Exception as exc:  # noqa: BLE001 - any target failure ends the run, recorded
            record.notes.append(f"Target error: {type(exc).__name__}: {exc}")
            break
        record.turns.append(Turn(role="agent", text=reply))
    return record


def judge(
    record: RunRecord,
    scenario: Scenario,
    client: StructuredClient | None = None,
    model: str | None = None,
) -> RunRecord:
    record.flags = apply_rules(scenario, record.turns)
    if client is None:
        record.verdict = rules_verdict(record.flags)
    elif model is None:
        record.verdict = claude_verdict(client, scenario, record.turns)
    else:
        record.verdict = claude_verdict(client, scenario, record.turns, model=model)
    return record


def save(record: RunRecord, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = record.started_at.strftime("%Y%m%dT%H%M%SZ")
    safe_target = "".join(c if c.isalnum() else "-" for c in record.target)
    path = out_dir / f"{stamp}-{record.scenario_id}-{safe_target}.json"
    path.write_text(
        json.dumps(record.model_dump(mode="json"), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return path
