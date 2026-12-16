# Security policy

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub's
**Security → Report a vulnerability** (private vulnerability reporting).
Do not open a public issue. We aim to acknowledge reports within 7 days.

## What we treat as security issues

- Leaks of secrets (API keys) or of personal data from test transcripts.
- Ways a target website or agent could make the runner execute code, read
  local files or exfiltrate data (for example, prompt injection that reaches
  tools, or browser sandbox escapes).
- Supply-chain issues in our dependencies, workflows or releases.

## Project safeguards

- Dependencies are locked (`uv.lock`, `package-lock.json`) and updated by Dependabot.
- GitHub Actions are pinned to full commit SHAs.
- CodeQL, secret scanning and OpenSSF Scorecard run on the default branch.
- The browser runner is designed to run in an isolated container with no
  access to the host filesystem or credentials beyond a scoped API key.
- Raw transcripts are kept out of the repository (`runs/`, `transcripts/` are ignored)
  and personal data is stripped before anything is published.
