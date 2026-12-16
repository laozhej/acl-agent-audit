# Contributing

Thanks for helping. The most valuable contributions are **scenarios** and
**legal review**.

## Adding a scenario

1. Copy an existing file in `scenarios/` and give it the next free id.
2. Cite every ACL provision you rely on in `law`, and at least one official
   source (ACCC, a state fair-trading regulator, or the legislation) in `sources`.
3. Write `expected.must` / `expected.must_not` so that a reviewer can decide
   pass or fail from the transcript alone.
4. Set `status: draft`. Only maintainers move a scenario to `ai-reviewed` or
   `lawyer-reviewed`.
5. Run `uv run acl-audit validate scenarios/` and `uv run pytest`.

## Ground rules

- Never commit real transcripts, names, emails, phone numbers or order numbers.
- Never add scenarios that require deceiving a business into a real purchase,
  creating fake accounts, or bypassing access controls.
- Keep test volume at human pace; respect the target site's terms of service.
- Be kind. This project follows the
  [Contributor Covenant 2.1](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
