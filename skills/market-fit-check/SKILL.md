---
name: market-fit-check
description: "Checks with evidence whether a product, app, feature, or component is worth building before coding: competitors, gaps, user sizing, demand, distribution, and 80% core vs 20% cut. Run ONLY when the user explicitly asks (/market-fit-check, market-fit check, or market research). Never auto-trigger; it is slow and token-heavy."
disable-model-invocation: true
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Market Fit Check

Answer one question with evidence: **should this be built, and in what form?** Every claim needs a source or a clearly labeled estimate. A confident guess here costs months later.

## Step 0: Pin scope, track, date, and cost

- Write the idea in one line: `<who> can <do what> so that <benefit>`. If unclear, use `idea-shaper` first.
- Choose the right **track** (don't apply startup TAM math to an internal library):
  - **Product / Business:** market sizing, pricing, willingness to pay, and distribution channel viability.
  - **Feature / OSS Component:** existing libraries/workarounds, adoption friction, maintenance cost, and migration value (use RFC/prototype tests instead of ad-spend tests).
- Anchor all web searches to the **current year/date** and flag discontinued or acquired competitors.
- Pick a depth and state the cost before starting:
  - **Quick scan** (default): ~10 searches, top 5 alternatives, rough numbers (~30–60k tokens).
  - **Deep dive:** 25+ searches, review mining, group sizing (~150k+ tokens). Ask before starting; delegate search sweeps to parallel subagents if available so raw pages stay out of the main thread.
- If web search is unavailable, say so upfront: work only from user-provided facts and mark everything else `[UNVERIFIED]`.

## Research & Analysis Steps

Read [`references/templates.md`](references/templates.md) for the exact comparison tables, sizing formulas, and final report template.

### Part A: Market & alternative research
1. **Map all 3 alternative kinds:** direct products/libraries, indirect workarounds (spreadsheets, scripts, "do nothing"), and platform risk (a big vendor shipping this natively).
2. **Compare alternatives:** pull "Top complaint" from 1–3★ reviews, Reddit threads, or GitHub issues — never marketing copy.
3. **Spot repeatable gaps:** underserved group, missing workflow step, price/friction gap, experience gap, or platform gap.
4. **Pick one positioning wedge:** fill the positioning template in `references/templates.md`. "Better, cheaper, and easier" is not a position.

### Part B: Data & viability
1. **Size 2–4 user groups:** for Product track, show both top-down and bottom-up math; if they disagree by >10×, state which you trust and why.
2. **Collect demand signals:** label each **strong**, **weak**, or **none found** (search trends, unsolicited complaints, competitor traction, money/time spent on workarounds).
3. **Assess distribution, retention & impact:** impact per user × frequency, one-off utility vs recurring habit, switching cost, and realistic reach without prohibitive CAC.
4. **Separate 80% core from 20% deferrals:** build the smallest set of use cases covering ~80% of target users in v1; defer <20% edge cases unless that 20% is your deliberate high-pain, paying niche.
5. **Define the riskiest assumption & cheapest falsification test:** set a concrete pass mark in advance.

## Step 3: Deliver the Verdict Report

Use the structured verdict layout in [`references/templates.md`](references/templates.md), leading with:
- `## Verdict: <Build it / Build it with a twist / Rethink it / Don't build it> — confidence: <high/medium/low>`
- **Position**, **Distribution & retention**, **Core (the 80%)**, **Leave out for now (the 20%)**, **Riskiest assumption → test**, and **What would flip this verdict**.

## Rules

- **Never invent a number, competitor, or quote.** Every figure has a source link or `[ESTIMATE: <method>]`.
- Separate **facts** (cited) from **inferences** (explicitly marked).
- Prefer sources from the last 2 years; flag older sources.
- A "don't build it" verdict is a win — say it plainly and name the nearest gap worth building instead.
- After the verdict, offer the next step: a scoped v1 prompt (`prompt-improver`) or feeding the 80% core directly into `usecase-tests` acceptance criteria.
