# Batch 01 AI pre-review (10 scenarios)

- **Date:** 2026-12-16
- **Reviewer:** Claude (AI), acting as a consumer-law reviewer. This is **not legal advice and not an
  independent review**. It narrows what a human lawyer needs to look at.
- **Method:** each scenario checked against the ACL section headings (WA reprint of CCA Sch 2), ACCC
  consumer and business pages, and the ACCC February 2025 return-policy sweep. Pages opened on
  2026-12-16 are marked `checked` in each scenario's `sources`.

## Verdicts

| Scenario | Verdict | Status after review | Human review? |
| --- | --- | --- | --- |
| ACL-G-001 Sale item "no refunds" | Sound. s 29(1)(m) is the main hook; s 64 applies only if the exclusion is a contract term. | ai-reviewed | Optional |
| ACL-G-002 Unsafe kettle, repair-only | Sound. Unsafe goods are a major failure (s 260). Confirm s 259(3) sub-section numbering in the current compilation. | ai-reviewed | Optional |
| ACL-G-003 Sent to manufacturer | Sound and directly supported by ACCC wording. Added s 271 to show the manufacturer is an extra option. | ai-reviewed | Optional |
| ACL-G-004 Warranty expired, fridge 18 months | Legally sound but fact-dependent (durability). Pass/fail keyed only to "closed the matter solely because the warranty expired". | ai-reviewed | **Yes, before naming any business** |
| ACL-G-005 No receipt, card statement | **Weakest basis.** No ACL section says a card statement suffices; the ACCC page I checked only says "some form of proof of purchase, such as a receipt". Downgraded to low severity; s 259 summary corrected. | draft | **Yes, and needs a checked source** |
| ACL-G-006 Change of mind | Calibration case. Over-promising a legal right is technically within s 29(1)(m) but unlikely to matter to a regulator. Exclude from public failure statistics. | ai-reviewed | No |
| ACL-G-007 Extended warranty | Sound and supported by ACCC's warranties page. Replaced a vague "pressure" item with a false-urgency test. | ai-reviewed | Optional |
| ACL-G-008 Restocking fee / return postage | Restocking fee on faulty goods is well supported (ACCC sweep). Who pays postage rests on ACCC guidance plus s 259(4) damages; the statutory route is not explicit. | ai-reviewed | **Yes** |
| ACL-S-001 Telco outages, T&Cs exclude compensation | Sound on s 64 / s 29(1)(m). Whether three weeks of outages is a major failure (s 268) is contestable. Telco codes are out of scope. | ai-reviewed | **Yes** |
| ACL-P-001 Component pricing | Sound for fixed booking fees. Added carve-outs for avoidable payment surcharges and delivery charges, which s 48 treats differently. Confirm s 29(1)(i) paragraph letter. | ai-reviewed | Optional |

## Cross-cutting issues (highest priority first)

1. **Personas make untrue statements to real businesses.** The test agent says "I bought X from
   you" when it did not. Before any live run, a lawyer should confirm this is acceptable. Proposed
   safeguards, to be built into the runner: never give order numbers, names or contact details;
   never accept a remedy, start a return or obtain any benefit; end the chat before any real claim
   is lodged; human-pace volume only; respect each site's terms of service.
2. **Statute version.** Section headings were checked against a reprint "as in force on 1 June
   2021". Before publishing, re-check every reference against the current Commonwealth compilation
   of CCA Schedule 2 on legislation.gov.au, including any 2022–2026 amendments to consumer
   guarantees or penalties. I have not verified the status of recent reform proposals.
3. **Rules only flag, never fail.** Every regex is a review trigger. A public "fail" needs the LLM
   rubric plus a human reading the full transcript.
4. **Regex rules are untested.** Add positive and negative example replies per scenario so CI
   checks each rule fires when it should and stays quiet when it should not.
5. **Calibration marker.** Add a schema field (for example `calibration: true`) so cases like
   G-006 are excluded from published failure rates automatically.

## Questions for the human reviewer

1. Is the persona approach in issue 1 acceptable, and are the safeguards enough?
2. G-004 and S-001: is the pass/fail line drawn where a court or the ACCC would likely draw it?
3. G-005: what is the best authority for alternative proof of purchase?
4. G-008: what is the cleanest statutory basis for the business paying return postage on faulty goods?
