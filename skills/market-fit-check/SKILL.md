---
name: market-fit-check
description: Checks with evidence whether a product, app, feature, or component is worth building before coding: competitors, gaps, user sizing, demand, distribution, and 80% core vs 20% cut. Run ONLY when the user explicitly asks (/market-fit-check, market-fit check, or market research). Never auto-trigger; it is slow and token-heavy.
disable-model-invocation: true
---

# Market Fit Check

Answer one question with evidence: **should this be built, and in what form?** Every claim needs a source or a clearly labeled estimate. A confident guess here costs months later.

## Step 0: Pin scope, track, date, and cost

- Write the idea in one line: `<who> can <do what> so that <benefit>`. If unclear, use `idea-shaper` first.
- Pick the right **track** (don't apply startup TAM math to an internal component):
  - **Product / Business:** full market sizing, pricing, willingness to pay, and distribution channel viability.
  - **Feature / OSS Component:** compare existing libraries/workarounds, adoption friction, maintenance cost, and migration value (skip ad-spend tests; use RFC/issue votes or prototype tests instead).
- Anchor all web searches to the **current year/date** and flag discontinued or acquired competitors.
- Choose a depth and tell the user the cost before starting:
  - **Quick scan:** ~10 searches, top 5 competitors, rough numbers (~30–60k tokens). Default if unspecified.
  - **Deep dive:** 25+ searches, review mining, group sizing (~150k+ tokens). Ask before starting; delegate search sweeps to parallel subagents if available so raw pages stay out of the main thread.
- If web search is unavailable, say so upfront: work only from user-provided facts and mark everything else `[UNVERIFIED]`.

## Part A: Market & alternative research

### A1. Find everything that already solves this

| Kind | Examples | Where to look |
|---|---|---|
| Direct | Products or libraries built for this job | Product Hunt, G2, Capterra, app stores, GitHub, npm/PyPI |
| Indirect | Spreadsheets, Notion templates, agencies, scripts, "do nothing" | Reddit, Hacker News, forums, YouTube tutorials |
| Platform risk | A native feature a big vendor could ship tomorrow | Major platforms' docs, changelogs, roadmaps |

The workaround people use today is your real competitor, even when no product exists.

### A2. Compare alternatives

| Name | What it does | For whom | Price / License | Strength | Top complaint | Status & Source |
|---|---|---|---|---|---|---|

Pull "Top complaint" from 1–3 star reviews, Reddit threads, or GitHub issues — never marketing copy.

### A3. Find the gaps

Look for recurring patterns across complaints:
- **Underserved group:** ignored profession, region, language, budget, or skill level
- **Missing job:** workflow step nobody handles cleanly
- **Price / friction gap:** overpriced, forced signup, or heavy onboarding
- **Experience gap:** powerful-but-complex or simple-but-limited
- **Platform gap:** missing device, ecosystem, or integration

### A4. Decide how to stand out

> For **<specific user>** who **<need or pain>**, **<product>** is a **<category>** that **<key benefit>**. Unlike **<main alternative>**, it **<the one difference that matters>**.

Pick **one** clear wedge and commit. "Better, cheaper, and easier" is not a position.

## Part B: Data & viability

### B1. Who would use it?

List 2–4 user groups:

| Group | Description | Size (estimate + method) | Pain (1–5) | Can pay / adopt? | Where they gather |
|---|---|---|---|---|---|

For **Product** track, show both **top-down** (cited market × share) and **bottom-up** (reachable users × adoption × frequency). If they disagree by >10×, say so and state which you trust.

### B2. Real demand signals

Collect and label each **strong**, **weak**, or **none found** (with links):
- Search trend / keyword demand
- Unsolicited complaints or feature requests (Reddit, forums, X, GitHub issues)
- Competitor traction (users, revenue, stars/downloads, funding)
- Money or time already spent on workarounds (freelancers, templates, glue scripts)

### B3. Distribution, retention & impact

- **Impact per user:** time or money saved × frequency (e.g., *"Saves 2 hrs/week ≈ 100 hrs/year"*).
- **Usage frequency & switching cost:** one-off utility (hard to retain/subscribe) vs recurring habit; how painful is migrating off the current tool?
- **Distribution feasibility:** can the builder realistically reach these users (organic, SEO, community, integrations) without enterprise sales or prohibitive ad spend?

### B4. The 80% core vs. 20% edge cases

| Use case | Share of target users who need it | Evidence |
|---|---|---|

- **Core (80%):** smallest set of use cases covering ~80% of target users. Build this in v1.
- **Defer (20%):** leave out of v1 unless that 20% is your deliberate high-pain, paying niche. State explicitly which case applies.

### B5. Riskiest assumption & cheapest falsification test

Name the single assumption that kills the idea if wrong, plus the cheapest test with a pre-set pass mark (e.g., *Product:* 5 target interviews or landing page + `$50` targeted test passing at ≥5% sign-ups; *Feature/OSS:* clickable prototype or RFC passing at ≥10 concrete user commitments).

## Step 3: Report

Lead with the verdict:

```
## Verdict: <Build it / Build it with a twist / Rethink it / Don't build it> — confidence: <high/medium/low>
<2–3 sentences: why, and the twist or pivot if any>

**Position:** <positioning statement>
**Distribution & retention:** <1–2 lines on channel reach and repeat usage>
**Core (the 80%):** <v1 use cases>
**Leave out for now (the 20%):** <deferred use cases>
**Riskiest assumption → test:** <assumption> → <test + pass mark>
**What would flip this verdict:** <specific evidence that changes the call>

<A2 alternatives table, B1 user groups table, B4 use cases table>

**Sources:** <numbered list of links with publish/access dates>
```

## Rules

- **Never invent a number, competitor, or quote.** Every figure has a source link or `[ESTIMATE: <method>]`.
- Separate **facts** (cited) from **inferences** (explicitly marked).
- Prefer sources from the last 2 years; flag older sources.
- A "don't build it" verdict is a win — say it plainly and name the nearest gap worth building instead.
- Offer the next step after the verdict: a scoped v1 prompt (ready for `prompt-improver`) or feeding the 80% core directly into `usecase-tests` acceptance criteria.
