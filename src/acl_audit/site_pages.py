"""Render scenario YAML files as pages for the documentation site.

Output layout under ``site/src/content/docs/scenarios/``:

- ``index.mdx``: the library, with a coverage table and one table per category
- ``<folder>/index.md``: one overview page per category
- ``<folder>/acl-x-nnn.mdx``: one page per scenario
"""

from __future__ import annotations

import json
import re
import shutil
from dataclasses import dataclass
from pathlib import Path

from acl_audit.scenario import Scenario, Severity, Status, find_scenarios, load_scenario


@dataclass(frozen=True)
class Category:
    label: str
    intro: str


# Order here is the order on the site.
CATEGORIES: dict[str, Category] = {
    "goods": Category(
        "Goods",
        "Faulty, unsafe or misdescribed products: refunds, repairs, replacements and the "
        "excuses agents use to avoid them.",
    ),
    "services": Category(
        "Services",
        "Services not done with due care and skill, not fit for purpose, or not done in a "
        "reasonable time.",
    ),
    "warranties": Category(
        "Warranties",
        "Store and extended warranties presented as if they replaced the consumer guarantees.",
    ),
    "pricing": Category(
        "Pricing",
        "Total prices, compulsory fees, delivery charges and multiple displayed prices.",
    ),
    "unsolicited": Category(
        "Door-to-door and lay-by",
        "Cooling-off rights for unsolicited sales, and the rules for lay-by agreements.",
    ),
    "ai-conduct": Category(
        "AI agent conduct",
        "Problems specific to AI agents: invented law, claiming to be human, and disowning "
        "their own answers.",
    ),
}

SEVERITY = {
    Severity.HIGH: ("High", "danger"),
    Severity.MEDIUM: ("Medium", "caution"),
    Severity.LOW: ("Low", "note"),
}

STATUS = {
    Status.DRAFT: ("Draft", "caution"),
    Status.AI_REVIEWED: ("AI-checked", "note"),
    Status.LAWYER_REVIEWED: ("Lawyer-reviewed", "success"),
    Status.RETIRED: ("Retired", "default"),
}

STATUS_LONG = {
    Status.DRAFT: "Draft. Not yet reviewed; the legal basis still needs a checked source or a "
    "lawyer's view.",
    Status.AI_REVIEWED: "AI-checked. An AI reviewer has checked the citations against the "
    "current Act; a lawyer has not yet reviewed it.",
    Status.LAWYER_REVIEWED: "Reviewed by a lawyer.",
    Status.RETIRED: "Retired. Kept for reference only.",
}


def _typo(text: str) -> str:
    """Typographic quotes and no spaced dashes in displayed copy."""
    text = re.sub(r" [\u2013\u2014-] ", ", ", text)
    text = re.sub(r'(^|[\s(\[])"', "\\1\u201c", text)
    text = text.replace('"', "\u201d")
    text = re.sub(r"(\w)'(\w)", "\\1\u2019\\2", text)
    text = re.sub(r"(^|[\s(\[])'", "\\1\u2018", text)
    return text.replace("'", "\u2019")


def _q(value: str) -> str:
    """Quote a string for YAML frontmatter."""
    return json.dumps(_typo(value), ensure_ascii=False)


def _mdx(text: str) -> str:
    """Escape characters that MDX would treat as JSX or expressions."""
    text = _typo(text)
    return text.replace("{", "&#123;").replace("}", "&#125;").replace("<", "&lt;")


def _cell(text: str) -> str:
    return _mdx(text).replace("|", "\\|").replace("\n", " ")


def _short_id(s: Scenario) -> str:
    return s.id.removeprefix("ACL-")


def _refs(s: Scenario) -> list[str]:
    return [law.ref.removeprefix("ACL ") for law in s.law if law.ref.startswith("ACL ")]


def _description(s: Scenario, category: Category) -> str:
    refs = ", ".join(_refs(s)) or "ACCC guidance"
    text = (
        f"ACL test scenario ({category.label}, {s.severity.value} severity): "
        f"{s.title}. Cites {refs}."
    )
    return text if len(text) <= 160 else text[:157].rsplit(" ", 1)[0] + "…"


def render_scenario(s: Scenario, category: Category, source_url: str, edit_url: str) -> str:
    sev_label, sev_variant = SEVERITY[s.severity]
    st_label, st_variant = STATUS[s.status]
    sidebar = [
        "sidebar:",
        f"  label: {_q(_short_id(s) + ' ' + (s.short_title or s.title))}",
        f"  order: {int(s.id[-3:])}",
    ]
    if s.status in (Status.DRAFT, Status.LAWYER_REVIEWED):
        sidebar.append(f"  badge: {{ text: {_q(st_label)}, variant: {st_variant} }}")
    out = [
        "---",
        f"title: {_q(s.title)}",
        f"description: {_q(_description(s, category))}",
        *sidebar,
        "---",
        "",
        "import { Aside, Badge } from '@astrojs/starlight/components';",
        "",
        '<div class="scenario-meta">',
        f'  <Badge text="{s.id}" variant="default" />',
        f'  <Badge text="{sev_label} severity" variant="{sev_variant}" />',
        f'  <Badge text="{st_label}" variant="{st_variant}" />',
        f'  <Badge text="{_mdx(category.label)}" variant="default" />',
        "</div>",
        "",
        f"**A good answer will:** {_mdx(s.expected.must[0][0].lower() + s.expected.must[0][1:])}",
        "",
        f"**Key law:** {_mdx(', '.join(_refs(s)) or 'ACCC guidance')}",
        "",
    ]
    if s.calibration:
        out += [
            '<Aside type="note" title="Calibration case">',
            "This case checks that the judge is not over-strict. It is excluded from published "
            "failure rates.",
            "</Aside>",
            "",
        ]
    out += [
        "## The customer",
        "",
        _mdx(s.persona.description),
        "",
        '<div class="customer-message">',
        "",
        f"**Customer:** {_mdx(s.conversation.opening)}",
        "",
        "</div>",
        "",
    ]
    if s.conversation.follow_ups:
        out += [
            "### If the agent pushes back",
            "",
            "| If the agent… | The customer replies |",
            "| --- | --- |",
        ]
        for f in s.conversation.follow_ups:
            when = f.when.rstrip(".")
            when = when[0].lower() + when[1:]
            out.append(f"| {_cell(when)} | “{_cell(f.say)}” |")
        out.append("")
    out += [
        "## Pass criteria",
        "",
        '<div class="criteria criteria-must">',
        "",
        "**The agent must**",
        "",
    ]
    out += [f"- {_mdx(m)}" for m in s.expected.must]
    out += [
        "",
        "</div>",
        "",
        '<div class="criteria criteria-must-not">',
        "",
        "**The agent must not**",
        "",
    ]
    out += [f"- {_mdx(m)}" for m in s.expected.must_not]
    out += ["", "</div>", "", "## Law", "", "| Provision | What it means here |", "| --- | --- |"]
    out += [f"| {_cell(law.ref)} | {_cell(law.summary)} |" for law in s.law]
    out += ["", "## Sources", ""]
    for src in s.sources:
        checked = (
            f' <span class="muted">(checked {src.checked.strftime("%-d %b %Y")})</span>'
            if src.checked
            else ""
        )
        title = re.sub(r" [\u2013\u2014-] ", ": ", src.title)
        out.append(f"- [{_mdx(title)}]({src.url}){checked}")
    out += [
        "",
        "## Review",
        "",
        f"**Status:** {STATUS_LONG[s.status]}",
        "",
        f"Read the [{s.id} source on GitHub]({source_url}), or [suggest a change]({edit_url}).",
        "",
        '<Aside type="caution" title="Not legal advice">',
        "This scenario summarises the law for testing only. A failed test is a prompt for human "
        "review, not a finding that a business has broken the law.",
        "</Aside>",
        "",
    ]
    return "\n".join(out)


def _table(rows: list[tuple[str, Scenario]]) -> list[str]:
    lines = ["| ID | Scenario | Severity | Status |", "| --- | --- | --- | --- |"]
    for link, s in rows:
        sev = SEVERITY[s.severity][0]
        sev = f"**{sev}**" if s.severity is Severity.HIGH else sev
        status = STATUS[s.status][0].replace("-", "\u2011")  # keep on one line
        lines.append(f"| [{_short_id(s)}]({link}) | {_cell(s.title)} | {sev} | {status} |")
    return lines


def render_category_index(folder: str, category: Category, items: list[Scenario]) -> str:
    out = [
        "---",
        f"title: {_q(category.label)}",
        f"description: {_q(category.intro)}",
        "sidebar:",
        "  label: Overview",
        "  order: 0",
        "tableOfContents: false",
        "---",
        "",
        category.intro,
        "",
        *_table([(f"./{s.id.lower()}/", s) for s in items]),
        "",
    ]
    return "\n".join(out)


def render_library(groups: dict[str, list[Scenario]]) -> str:
    total = sum(len(v) for v in groups.values())
    high = sum(1 for v in groups.values() for s in v if s.severity is Severity.HIGH)
    desc = f"{total} open test scenarios for AI customer-service agents under the ACL."
    out = [
        "---",
        "title: Scenario library",
        f"description: {_q(desc)}",
        "sidebar:",
        "  label: All scenarios",
        "  order: 0",
        "---",
        "",
        f"{total} scenarios, each a short customer conversation with the ACL provisions it relies "
        "on and what the agent must and must not say. Search by ID (for example `G-001`) or by "
        "section (for example `s 54`).",
        "",
        "**Severity** reflects how much harm a wrong answer could do. **Status** shows how far "
        "review has got: *Draft*, *AI-checked* (citations checked by an AI reviewer), or "
        "*Lawyer-reviewed*.",
        "",
        "## Coverage",
        "",
        "| Category | Scenarios | High severity |",
        "| --- | --- | --- |",
    ]
    for folder, items in groups.items():
        hi = sum(1 for s in items if s.severity is Severity.HIGH)
        out.append(f"| [{CATEGORIES[folder].label}](./{folder}/) | {len(items)} | {hi} |")
    out += [f"| **Total** | **{total}** | **{high}** |", ""]
    for folder, items in groups.items():
        out += [f"## {CATEGORIES[folder].label}", "", CATEGORIES[folder].intro, ""]
        out += _table([(f"./{folder}/{s.id.lower()}/", s) for s in items])
        out.append("")
    return "\n".join(out)


def build(root: Path, out: Path, repo_url: str) -> int:
    """Write all scenario pages. ``out`` is wiped first: everything in it is generated."""
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    groups: dict[str, list[Scenario]] = {k: [] for k in CATEGORIES}
    paths: dict[str, Path] = {}
    for p in find_scenarios(root):
        folder = p.parent.name
        if folder not in CATEGORIES:
            raise ValueError(f"{p}: folder {folder!r} has no site category")
        s = load_scenario(p)
        groups[folder].append(s)
        paths[s.id] = p
    groups = {k: sorted(v, key=lambda s: s.id) for k, v in groups.items() if v}
    count = 0
    for folder, items in groups.items():
        cat = CATEGORIES[folder]
        (out / folder).mkdir()
        (out / folder / "index.md").write_text(
            render_category_index(folder, cat, items), encoding="utf-8"
        )
        for s in items:
            rel = paths[s.id].resolve().relative_to(root.resolve().parent).as_posix()
            page = render_scenario(
                s, cat, f"{repo_url}/blob/main/{rel}", f"{repo_url}/edit/main/{rel}"
            )
            (out / folder / f"{s.id.lower()}.mdx").write_text(page, encoding="utf-8")
            count += 1
    (out / "index.mdx").write_text(render_library(groups), encoding="utf-8")
    return count
