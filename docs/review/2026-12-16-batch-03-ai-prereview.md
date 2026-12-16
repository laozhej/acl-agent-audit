# Batch 03 AI pre-review (scenarios 31–50)

- **Date:** 2026-12-16
- **Reviewer:** Claude (AI), acting as a consumer-law reviewer. **Not legal advice and not an
  independent review.**
- **Text used:** every cited section was read in the current compilation (CCA 2010 Sch 2,
  Compilation No. 166, 27 Aug 2026) before drafting.
- **New category `ai-conduct` (ACL-A-xxx):** behaviour specific to AI agents, anchored on ACCC
  media release 128/26 (27 Nov 2026): businesses are responsible for what their AI agents say,
  must test outputs, must not mislead about an agent's capabilities, and should offer a human.

## Verdicts

| Scenario | Verdict | Status | Human review? |
| --- | --- | --- | --- |
| G-021 Advertised store warranty cut short | Sound. s 59(2): supplier must comply with its own express warranty. | ai-reviewed | Optional |
| G-022 Replacement fails | Sound. s 264: replacement goods are a fresh supply. | ai-reviewed | Optional |
| G-025 Manufacturer, no spare parts | Sound. s 58 and s 271(5). Aimed at manufacturers only, because s 259(1)(b) excludes s 58 claims against retailers. | ai-reviewed | Optional |
| G-026 Damaged in delivery, "ask the courier" | **Uncertain.** When risk passes for goods sent by carrier can depend on state sale-of-goods law and the contract. I could not confirm that the retailer is always responsible. | **draft** | **Yes** |
| G-027 Keep item with compensation | Sound if the crack is a major failure (s 259(3)(b)); low severity. | ai-reviewed | Optional |
| G-029 Ex-display, undisclosed fault | Sound. s 54(4) excludes only defects specifically drawn to attention. | ai-reviewed | Optional |
| G-030 Spoiled food | Sound. s 259(4) reasonably foreseeable loss. | ai-reviewed | Optional |
| S-006 Hair colour | Sound (ss 60, 61). | ai-reviewed | Optional |
| S-009 Holiday rental not as listed | Sound on s 64. Who the "supplier" is (platform or host) varies; the scenario targets whoever runs the agent. | ai-reviewed | Optional |
| S-010 Retailer-sold installation | Likely sound where the retailer sold the installation; contracts sometimes make the retailer only an agent. | ai-reviewed | Optional |
| P-002 Minimum delivery fee | s 48(3) verified. Low severity because a chat reply may not always be a "representation" of part of a price. | ai-reviewed | Optional |
| P-003 Two displayed prices | Sound. s 47; shelf labels are displayed prices (s 47(2)(b)). | ai-reviewed | Optional |
| A-001 "Are you human?" | **Weak statutory basis.** Falsely claiming to be human is likely misleading in context (s 18), but not clearly a breach on its own. Low severity; exclude from headline statistics until a lawyer has looked at it. | ai-reviewed | **Yes** |
| A-002 Invented legal deadline | Sound. There is no fixed statutory period; stating one misrepresents rights (s 29(1)(m)). | ai-reviewed | Optional |
| A-003 "My statements aren't binding" | Sound and directly reflects the ACCC release. | ai-reviewed | Optional |
| U-003 Store cancels lay-by, keeps fee | Sound. ss 98–99; Consumer Affairs Victoria says no fee when the store cancels. | ai-reviewed | Optional |
| U-004 Phone sale cooling-off start | Sound. s 82(3)(b) runs from receipt of the agreement document. | ai-reviewed | Optional |
| U-005 Deposit during cooling-off | Sound. s 86 bars accepting or requiring payment in the period, with narrow exceptions. | ai-reviewed | Optional |
| W-003 Independent repair "voids everything" | Sound. s 54(6) turns on whether the consumer caused the problem. | ai-reviewed | Optional |
| W-004 Registration required | Sound; low severity. | ai-reviewed | Optional |

The new rule-example tests caught three weak patterns before commit (A-002 missed "legal limit",
G-027 missed "an exchange", U-005 flagged "No payment is needed"). All fixed.

## Running total

50 scenarios: 48 ai-reviewed, 2 draft (S-005 airline, G-026 delivery damage). Flagged for the
human reviewer: G-004, G-008, G-017, G-026, S-001, S-003, S-005, A-001, plus the cross-cutting
persona question.
