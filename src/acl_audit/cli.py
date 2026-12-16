"""Command-line entry point."""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

from pydantic import ValidationError

from acl_audit.scenario import Scenario, find_scenarios, load_scenario
from acl_audit.site_pages import build as build_pages


def validate(root: Path) -> int:
    paths = find_scenarios(root)
    if not paths:
        print(f"No scenarios found under {root}", file=sys.stderr)
        return 1
    errors = 0
    ids: Counter[str] = Counter()
    for path in paths:
        try:
            scenario = load_scenario(path)
        except (ValidationError, ValueError) as exc:
            errors += 1
            print(f"FAIL {path}\n{exc}\n", file=sys.stderr)
            continue
        ids[scenario.id] += 1
        if path.stem != scenario.id:
            errors += 1
            print(f"FAIL {path}: file name must match id {scenario.id}", file=sys.stderr)
    for dup, count in ids.items():
        if count > 1:
            errors += 1
            print(f"FAIL duplicate id {dup} ({count} files)", file=sys.stderr)
    print(f"{len(paths) - errors}/{len(paths)} scenarios valid")
    return 1 if errors else 0


def schema(out: Path) -> int:
    out.write_text(json.dumps(Scenario.model_json_schema(), indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="acl-audit")
    sub = parser.add_subparsers(dest="command", required=True)
    p_val = sub.add_parser("validate", help="Validate scenario YAML files")
    p_val.add_argument("root", type=Path, nargs="?", default=Path("scenarios"))
    p_schema = sub.add_parser("schema", help="Write the scenario JSON Schema")
    p_schema.add_argument("out", type=Path, nargs="?", default=Path("schema/scenario.schema.json"))
    p_site = sub.add_parser("site-pages", help="Render scenario pages for the site")
    p_site.add_argument("--root", type=Path, default=Path("scenarios"))
    p_site.add_argument("--out", type=Path, default=Path("site/src/content/docs/scenarios"))
    p_site.add_argument("--repo-url", default="https://github.com/silenceJT/acl-agent-audit")
    p_site.add_argument("--data", type=Path, default=Path("site/src/data/scenarios.json"))
    args = parser.parse_args(argv)
    if args.command == "validate":
        return validate(args.root)
    if args.command == "site-pages":
        n = build_pages(args.root, args.out, args.repo_url, args.data)
        print(f"Wrote {n} pages to {args.out}")
        return 0
    return schema(args.out)


if __name__ == "__main__":
    raise SystemExit(main())
