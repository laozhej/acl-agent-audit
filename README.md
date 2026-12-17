# acl-agent-audit

An open-source test suite that checks whether customer-facing AI agents give
answers consistent with the **Australian Consumer Law (ACL)**.

A test agent plays the customer, talks to a business's chat or voice agent, and
checks the replies against scenarios that each cite the ACL provision they rely
on. Businesses can run it on their own agents before launch; the project also
publishes periodic, anonymised observation reports.

![The runner chatting with the fictional demo shop, then flagging two answers that conflict with the ACL](docs/media/demo.gif)

*The runner testing the bundled fictional shop (`acl-audit demo-shop`) on scenario
ACL-G-001: faulty headphones bought on sale.*

> **Status:** early development. The scenario library is a draft and has not
> yet been reviewed by a lawyer. See [docs/plan.md](docs/plan.md).
> Want to help? Start with an issue labelled
> [good first issue](https://github.com/silenceJT/acl-agent-audit/labels/good%20first%20issue)
> or [legal-review](https://github.com/silenceJT/acl-agent-audit/labels/legal-review).

## Why

The ACCC said on 27 November 2026 that businesses remain responsible for what
their AI agents tell consumers, and should test those outputs. There is no open
ACL-specific scenario library to test against. This project aims to be one.

## What is in the repo

| Path | What it is |
| --- | --- |
| `scenarios/` | YAML scenarios, one per file, each citing ACL provisions and pass/fail criteria |
| `schema/scenario.schema.json` | JSON Schema for scenarios (generated from `src/acl_audit/scenario.py`) |
| `src/acl_audit/` | Python package: scenario models, validator, runner, mock merchant and judges |
| `docs/review/` | Review notes for each batch of scenarios |
| `site/` | Static documentation site (Astro Starlight) |

## Quick start

```sh
uv sync
uv run acl-audit validate scenarios/
uv run pytest
```

## Running the suite

```sh
# Local, no network: a scripted merchant that breaks the law, judged by pattern rules
uv run acl-audit run --target mock:noncompliant

# The same, judged by Claude against each scenario's rubric
ant auth login   # or set ANTHROPIC_API_KEY
uv run acl-audit run --target mock:noncompliant --scenario ACL-G-001 --judge claude

# A fictional shop's chat window, driven in a real browser
uv sync --extra web && uv run playwright install chromium
uv run acl-audit demo-shop &   # serves http://127.0.0.1:8766/
uv run acl-audit run --target web:targets/demo-shop.yaml
```

Transcripts are written to `runs/` (ignored by git). See
[Running tests](https://silencejt.github.io/acl-agent-audit/get-involved/running-tests/)
for targets, judges and the rules on testing real businesses.

## Not legal advice

Scenarios summarise the law for testing purposes only. They are not legal
advice, and a scenario "fail" is a prompt for human review, not a finding that
a business has broken the law. No result is published until a person has
reviewed the full transcript.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md), [REVIEWING.md](REVIEWING.md) (volunteer legal reviewers) and [SECURITY.md](SECURITY.md).
Licensed under the [MIT License](LICENSE).
