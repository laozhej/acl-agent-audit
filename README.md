# acl-agent-audit

An open-source test suite that checks whether customer-facing AI agents give
answers consistent with the **Australian Consumer Law (ACL)**.

A test agent plays the customer, talks to a business's chat or voice agent, and
checks the replies against scenarios that each cite the ACL provision they rely
on. Businesses can run it on their own agents before launch; the project also
publishes periodic, anonymised observation reports.

> **Status:** early development. The scenario library is a draft and has not
> yet been reviewed by a lawyer. See [docs/plan.md](docs/plan.md).

## Why

The ACCC said on 27 November 2026 that businesses remain responsible for what
their AI agents tell consumers, and should test those outputs. There is no open
ACL-specific scenario library to test against. This project aims to be one.

## What is in the repo

| Path | What it is |
| --- | --- |
| `scenarios/` | YAML scenarios, one per file, each citing ACL provisions and pass/fail criteria |
| `schema/scenario.schema.json` | JSON Schema for scenarios (generated from `src/acl_audit/scenario.py`) |
| `src/acl_audit/` | Python package: scenario models and validator (runner comes later) |
| `docs/review/` | Review notes for each batch of scenarios |
| `site/` | Static documentation site (Astro Starlight) |

## Quick start

```sh
uv sync
uv run acl-audit validate scenarios/
uv run pytest
```

## Not legal advice

Scenarios summarise the law for testing purposes only. They are not legal
advice, and a scenario "fail" is a prompt for human review, not a finding that
a business has broken the law. No result is published until a person has
reviewed the full transcript.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md), [REVIEWING.md](REVIEWING.md) (volunteer legal reviewers) and [SECURITY.md](SECURITY.md).
Licensed under the [MIT License](LICENSE).
