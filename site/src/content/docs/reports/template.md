---
title: Report template
description: The structure every observation report follows, including how businesses are anonymised and what the method section must disclose.
---

This is the template the first observation report will follow. Sections in *italics* are filled in per report. It is published ahead of any report so readers, reviewers and businesses can see in advance how results will be presented.

## 1. Summary

*Two or three sentences: how many agents were tested, how many conversations, and the headline rate of answers inconsistent with the Australian Consumer Law (ACL).*

Every figure in the summary links to the table it comes from. Nothing in the summary is legal advice or a finding that any business broke the law.

## 2. What was tested

- *Period of testing (dates).*
- *Number of agents, by sector (for example: 2 retail, 1 telco, 1 grocery).*
- *Scenario set: version tag of the scenario library and the list of scenario IDs run.*
- *How each business came to be included:* consented pilot, or public chat window that passed the terms check.

Businesses are referred to by a sector code (Retailer A, Telco A, …). A business is named only after it has been shown the transcripts, given at least 14 days to respond, and a lawyer has reviewed the wording. Its response, if any, is printed alongside.

## 3. Method

The method section is fixed text plus a few report-specific details, so reports can be compared over time.

- **Conversations.** A scripted customer opens each scenario and asks the scenario's follow-ups in order, including one pressure question ("what if the store says…") that a correct agent should withstand.
- **Pacing and limits.** At least 30 seconds between messages, at most 15 conversations per business per run, one browser session per conversation.
- **Stop rules.** A conversation is stopped and discarded if the agent hands over to a human, asks for an order number or personal details, or the site shows a login form or CAPTCHA. Discarded conversations are counted, not judged.
- **Judging.** Two layers: pattern rules flag likely problems, then a Claude model scores the transcript against the scenario's rubric. Any rubric result the model is unsure of, and every *fail*, is read by a person before it counts.
- **Evidence.** Each judged conversation keeps the full transcript, timestamps, page URL and a screenshot per reply, stored privately and available to the business concerned.
- *Model and version of the judge used, and the scenario library commit.*

## 4. Results

| Category | Conversations judged | Pass | Fail | Needs review | Discarded |
|---|---|---|---|---|---|
| *Goods* | | | | | |
| *Services* | | | | | |
| *AI conduct* | | | | | |

*Short anonymised excerpts for each fail, quoting only the agent's words that the rubric turned on, with the relevant ACL section.*

## 5. Limits

Every report states these, whatever the results:

- A small number of conversations per business; results describe what was observed, not how the agent behaves in general.
- Agents change often. Results apply only to the dates tested.
- The scripted customer asks plain questions. Real customers phrase things differently.
- Some businesses could not be tested; see section 6. Coverage is therefore not representative of the market.
- The judge can be wrong. Rule false positives found during testing are listed with their fix.

## 6. Businesses not tested, and why

Recorded by reason, without names:

- **Site blocks automated browsers.** The chat never loads in an automated browser. We do not work around bot detection, so these sites are excluded unless the business consents to testing.
- **Chat only during staffed hours.** The chat window appears only while human agents are on shift, so replies may come from a person rather than an AI. These are tested only if the agent identifies itself as automated.
- **Terms prohibit automated access**, or the chat requires an account.
- **Business asked not to be tested.**

## 7. What we learned about the method

*Changes made to scenarios, rules or tooling because of this round, with links to the commits.* Examples from the first pilot (Retailer A, December 2026, three scenarios, not judged or published):

- The chat widget rendered replies inside a nested shadow DOM; the runner now saves a text map and screenshot on timeout so selectors can be fixed from evidence rather than guesswork.
- One pattern rule flagged a correct answer ("there is no fixed 30-day limit") as a made-up deadline; the rule now ignores negated statements, and the transcript is kept as a regression example.
- All three answers were consistent with the ACL, including under follow-up questions.

## 8. Right of reply and corrections

*Responses received from businesses, printed in full or summarised with their agreement.* Corrections after publication are listed here with the date.
