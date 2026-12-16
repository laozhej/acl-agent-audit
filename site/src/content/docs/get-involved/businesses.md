---
title: For businesses
description: How to test your own customer-service AI agent against the scenario library, and what a pass does and does not mean.
sidebar:
  order: 2
---

Run the scenarios against your own agent before launch and after every model or prompt change. It is free and open source.

## What it checks

Whether your agent's answers about refunds, repairs, warranties, prices, lay-by and cooling-off rights are consistent with the ACL, across 50 common customer conversations.

## What it does not check

It does not check your terms and conditions, sector-specific codes, or every situation a customer could raise. **Passing does not mean you comply with the law.**

## How to run it

The test runner is under development. Today you can read each scenario and try it by hand. The scenarios are YAML files in the [repository](https://github.com/silenceJT/acl-agent-audit/tree/main/scenarios).

```sh
git clone https://github.com/silenceJT/acl-agent-audit
cd acl-agent-audit
uv sync
uv run acl-audit validate scenarios/
```

## Reading results

Pattern rules only flag a reply for review. A failure should always be confirmed by a person reading the full conversation.
