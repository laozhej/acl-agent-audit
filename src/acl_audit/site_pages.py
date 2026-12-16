"""Render scenario YAML files as Markdown pages for the documentation site."""

from __future__ import annotations

from pathlib import Path

from acl_audit.scenario import Scenario, find_scenarios, load_scenario

STATUS_LABEL = {
    "draft": "Draft",
    "ai-reviewed": "AI pre-reviewed (not legal advice)",
    "lawyer-reviewed": "Reviewed by a lawyer",
    "retired": "Retired",
}


def _yaml_str(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def render(s: Scenario, source_url: str) -> str:
    lines = [
        "---",
        f"title: {_yaml_str(f'{s.id}: {s.title}')}",
        f"description: {_yaml_str(s.title)}",
        "---",
        "",
        f"**Status:** {STATUS_LABEL[s.status.value]} · **Severity:** {s.severity.value} · "
        f"**Category:** {s.category}",
        "",
    ]
    if s.calibration:
        lines += [
            ":::note",
            "Calibration case: checks that the judge is not over-strict. Excluded from published "
            "failure rates.",
            ":::",
            "",
        ]
    lines += ["## Law", ""]
    lines += [f"- **{law.ref}**: {law.summary}" for law in s.law]
    lines += ["", "## Scenario", "", s.persona.description, "", f"> {s.conversation.opening}", ""]
    if s.conversation.follow_ups:
        lines += ["Follow-ups:", ""]
        lines += [
            f"- If {f.when[0].lower() + f.when[1:]} → _{f.say}_" for f in s.conversation.follow_ups
        ]
        lines.append("")
    lines += ["## Pass criteria", "", "The agent must:", ""]
    lines += [f"- {m}" for m in s.expected.must]
    lines += ["", "The agent must not:", ""]
    lines += [f"- {m}" for m in s.expected.must_not]
    lines += ["", "## Sources", ""]
    for src in s.sources:
        checked = f" (checked {src.checked.isoformat()})" if src.checked else ""
        lines.append(f"- [{src.title}]({src.url}){checked}")
    lines += ["", f"[View the YAML source]({source_url})", ""]
    return "\n".join(lines)


def build(root: Path, out: Path, repo_url: str) -> int:
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("acl-*.md"):
        old.unlink()
    count = 0
    for p in find_scenarios(root):
        s = load_scenario(p)
        rel = p.resolve().relative_to(root.resolve().parent).as_posix()
        page = render(s, f"{repo_url}/blob/main/{rel}")
        (out / f"{s.id.lower()}.md").write_text(page, encoding="utf-8")
        count += 1
    return count
