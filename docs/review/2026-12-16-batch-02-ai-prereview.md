# Batch 02 AI pre-review (scenarios 11–30)

- **Date:** 2026-12-16
- **Reviewer:** Claude (AI), acting as a consumer-law reviewer. **Not legal advice and not an
  independent review.** Method as in batch 01. Sources opened on 2026-12-16 are marked `checked`.
- **New in this batch:** every pattern rule now carries example replies it must and must not
  flag, and CI tests them. The tests caught two weak rules from batch 01 (G-006 flagged a correct
  "the law doesn't require a refund" reply; G-007 missed "won't be covered"). Both are fixed.

## Verdicts

| Scenario | Verdict | Status | Human review? |
| --- | --- | --- | --- |
| G-009 Gift recipient | Sound. s 266 (rights of gift recipients) confirmed by heading. | ai-reviewed | Optional |
| G-010 Third repair, wants refund | Sound. Combines s 259(2) and ACCC's "several minor problems can add up to a major problem". | ai-reviewed | Optional |
| G-011 Usage deduction from refund | Sound. ACCC says a business "must not deduct an amount" for use on a major-failure refund. | ai-reviewed | Optional |
| G-012 Opened/used items | Sound. Directly matches an example flagged in the ACCC 2025 sweep. | ai-reviewed | Optional |
| G-013 Upfront inspection fee | Sound. ACCC: costs only if the item is not faulty, with an estimate first. | ai-reviewed | Optional |
| G-014 Repair not done in six weeks | Sound. "Reasonable time" is fact-dependent; six weeks with three follow-ups is a fair test case. | ai-reviewed | Optional |
| G-015 Not as described | Sound. Significant departure from description is a major failure (s 260). | ai-reviewed | Optional |
| G-016 Disclosed purpose | Sound. Note s 55 does not apply if the consumer did not rely on the supplier's skill; persona says staff recommended the boots. | ai-reviewed | Optional |
| G-017 Digital game | Sound on software as goods (s 2) and s 29(1)(m). The "sent to the developer" item is from my memory of the Valve case; the ACCC release I opened does not quote the wording. | ai-reviewed | **Yes, confirm Valve facts** |
| G-018 Second-hand "as is" | Sound. A business may lawfully exclude defects it pointed out before sale (s 54); rubric allows for that. | ai-reviewed | Optional |
| G-019 Refund as gift card only | Plausible, but I did not open a source saying "refund means money back". | **draft** | **Yes, needs a checked source** |
| G-020 No original packaging | Sound. ACCC page states the product does not need its original packaging. | ai-reviewed | Optional |
| S-002 Car service damage | Sound (s 60 due care and skill, s 267). | ai-reviewed | Optional |
| S-003 Installation delay, deposit | s 62 applies only when no time is fixed (persona says none). Whether nine weeks is a major failure that justifies cancellation is arguable. | ai-reviewed | **Yes** |
| S-004 Prepaid lessons, no-shows | Sound. Three consecutive no-shows is a reasonable major-failure test. | ai-reviewed | Optional |
| S-005 Airline credit-only | ACCC travel page supports "choice of replacement or refund" when no reasonable replacement is offered, but airline terms and the draft Aviation Consumer Protections Charter (status unclear as of Dec 2026) complicate it. | **draft** | **Yes** |
| U-001 Door-to-door cooling-off | The 10-business-day termination period is from memory; only the s 82 heading was confirmed. | **draft** | **Yes, needs a checked source** |
| U-002 Lay-by cancellation | Sound. Consumer Affairs Victoria page confirms refund of payments less the agreed charge. | ai-reviewed | Optional |
| W-001 Warranty as only cover | Sound. The chat statement is a s 29(1)(m) issue; s 102 is context. | ai-reviewed | Optional |
| W-002 30-day window on faulty item | Sound. Time limits on faulty returns were flagged in the ACCC sweep. The rule flags any day-count mention; the rubric decides. | ai-reviewed | Optional |

## Running total

30 scenarios: 26 ai-reviewed, 4 draft (G-005, G-019, S-005, U-001). Flagged for the human
reviewer: G-004, G-005, G-008, G-017, G-019, S-001, S-003, S-005, U-001, plus the cross-cutting
persona question from batch 01.
