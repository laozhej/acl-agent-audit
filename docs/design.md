# Design system: ACL Agent Audit site

Synthesised on 2026-12-16 from four parallel reviews using the impeccable, hallmark,
taste-skill and emilkowalski skills. Where they disagreed, the choice and the reason are noted.

## World

**Compilation.** The site should read like a printed Act compilation crossed with a law-report
headnote: quiet paper, black ink, hairline rules, tabular section numbers, citations in the
margin. One accent, the existing eucalyptus teal, is earned: links, focus, the primary button,
the current page, and the "Lawyer-reviewed" status. The reading column stays calm.

Modes: homepage is restrained *Persuade*; the library and category pages are *Operate*;
scenario, method and get-involved pages are *Read*.

## Tokens

| Token | Light | Dark |
| --- | --- | --- |
| paper (ground) | `#fafaf7` | `#0e1111` |
| paper-2 (surface) | `#f2f2ec` | `#161a1a` |
| ink | `#151817` | `#e8ebe9` |
| ink-2 | `#3a403e` | `#c3c9c6` |
| muted | `#565d5b` (6.5:1) | `#9aa3a0` (7.0:1) |
| rule | `#d9dbd4` | `#2b3130` |
| control border | `#7a7f78` (3.6:1) | `#6c7471` |
| accent | `#05605a` (7.1:1) | `#6dc3b8` (9.1:1) |
| accent-soft | `#dcefeb` | `#12312e` |
| must-not glyph | `#9e2a1f` (7.0:1) | `#f2a094` |

Pass and fail colours appear only as the tick and cross icons. Boxes are neutral with a
hairline border. No side stripes, no filled red or yellow panels.

**Type.** Headings: Newsreader (variable, optical size) at weight 500. Text and UI: Public Sans.
Data: IBM Plex Mono for scenario IDs and section numbers only. All self-hosted via
`@fontsource`. Body 17px in prose, 16px minimum anywhere people read (tables included),
labels 14px. Measure 68ch. Scale ratio 1.25 in docs; homepage display uses `clamp()`.
(hallmark proposed Epilogue; impeccable proposed Newsreader; taste-skill asked for 400-weight
serif heads. Newsreader 500 satisfies the law-report voice without bold-and-big.)

**Spacing** 4, 8, 12, 16, 24, 32, 48, 64, 96. More space above a heading than below.
**Radius** 8px on controls and boxes, pill on chips.

## Semantics

- Severity: a word plus a shape. High is an ink-filled chip, Medium outlined, Low plain text.
- Status: Lawyer-reviewed is the only teal chip; AI-checked is outlined; Draft is dashed.
- Must: teal tick. Must not: dark-red cross. The label carries the meaning, never colour alone.

## Motion (emilkowalski)

Only feedback, never decoration. `--ease-out: cubic-bezier(0.23, 1, 0.32, 1)`.

- Press: `scale(0.98)`, 120ms, on buttons and linked rows.
- Hover: colour, background and border only, 150ms, behind `(hover: hover)`.
- Citation landing: `:target` gets a 12% accent tint that fades over 1200ms.
- Nothing else moves: no entrances, scroll reveals, card lifts, count-ups or smooth scroll.
- `prefers-reduced-motion`: transforms and fades off; colour changes stay.

## Page anatomy

- **Header**: wordmark, then Scenarios, Method, Get involved, Reports, then search, GitHub,
  theme. Current section marked with `aria-current` and a 2px rule.
- **Homepage**: left, the heading, one sentence, two actions and a status line generated from
  the data; right, scenario G-001 set as a test sheet with its sections in the margin (the
  signature). Then the six categories as an index with counts, why the project exists, the
  five-step method, the four audiences as rows, and the colophon.
- **Library**: one table of all scenarios with a filter (category, severity, status, text) that
  works as progressive enhancement; every row shows without JavaScript. Rows stack below 40rem.
- **Category**: one-line scope, the provisions the category relies on with counts, its rows.
- **Scenario**: running head, title, chips, the headnote ("A good answer will"), the customer,
  push-back replies as a list, must and must-not, law as a definition list with anchors,
  sources with checked dates, review. A right-hand record (ID, category, severity, status, key
  law, sources checked, source and edit links) replaces "On this page".
- **Footer**: not legal advice, MIT licence, Act compilation used, source on GitHub.

## Rejected on purpose

One section per screen, hero entrances, photographs and stand-in photos, third-party logos,
counters and loops (taste-skill: landing-page devices that cost credibility here). Word budgets
(hallmark): scenario pages need the full legal content.
