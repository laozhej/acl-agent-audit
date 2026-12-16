---
title: Method
description: How scenarios are written, judged and reviewed.
---

1. **Scenarios** are YAML files. Each cites the ACL provisions it relies on and states what the
   agent must and must not say.
2. **A test agent** plays the customer at human pace and never gives real personal details,
   never accepts a remedy and never completes a transaction.
3. **Judging** combines pattern rules (which only flag a reply for review) with an LLM rubric.
4. **A person reads every full transcript** before anything is counted as a failure.
5. **Publication** starts with anonymised statistics. Before any business is named, it is notified.
