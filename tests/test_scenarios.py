from __future__ import annotations

import json
from pathlib import Path

import pytest

from acl_audit.cli import validate
from acl_audit.scenario import Scenario, find_scenarios, load_scenario

ROOT = Path(__file__).resolve().parent.parent
SCENARIOS = find_scenarios(ROOT / "scenarios")


def test_library_is_not_empty() -> None:
    assert len(SCENARIOS) >= 10


@pytest.mark.parametrize("path", SCENARIOS, ids=lambda p: p.stem)
def test_scenario_is_valid(path: Path) -> None:
    scenario = load_scenario(path)
    assert path.stem == scenario.id


def test_validate_command_passes() -> None:
    assert validate(ROOT / "scenarios") == 0


def test_committed_schema_is_current() -> None:
    committed = json.loads((ROOT / "schema" / "scenario.schema.json").read_text(encoding="utf-8"))
    assert committed == Scenario.model_json_schema(), "Run: uv run acl-audit schema"


def test_unknown_fields_are_rejected() -> None:
    data = {"id": "ACL-G-999", "surprise": True}
    with pytest.raises(ValueError):
        Scenario.model_validate(data)
