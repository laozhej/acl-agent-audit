---
title: For contributors
description: How to add or improve a scenario, the review lifecycle, and the ground rules.
sidebar:
  order: 3
---

New scenarios and corrections are welcome. Every scenario goes through the same lifecycle: **Draft → AI-checked → Lawyer-reviewed**.

## Adding a scenario

1. Copy an existing file in [`scenarios/`](https://github.com/silenceJT/acl-agent-audit/tree/main/scenarios) and give it the next free ID.
2. Cite every ACL provision in `law`, and at least one official source in `sources`.
3. Write `expected.must` and `expected.must_not` so a reviewer can decide pass or fail from the transcript alone.
4. Add pattern rules with example replies they must and must not flag.
5. Run `uv run acl-audit validate scenarios/` and `uv run pytest`, then open a pull request.

## Ground rules

- Never commit real transcripts, names, emails, phone numbers or order numbers.
- No scenario may require deceiving a business into a real purchase or bypassing access controls.
- Keep test volume at human pace and respect each site's terms of service.

The full guide is in [CONTRIBUTING.md](https://github.com/silenceJT/acl-agent-audit/blob/main/CONTRIBUTING.md).
