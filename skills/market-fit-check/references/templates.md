# Market Fit Check — Reference Tables & Templates

Load this reference when filling Part A, Part B, and Step 3 of `market-fit-check`.

## A1. Alternative Search Matrix

| Kind | Examples | Where to look |
|---|---|---|
| Direct | Products or libraries built for this job | Product Hunt, G2, Capterra, app stores, GitHub, npm/PyPI |
| Indirect | Spreadsheets, Notion templates, agencies, scripts, "do nothing" | Reddit, Hacker News, forums, YouTube tutorials |
| Platform risk | A native feature a big vendor could ship tomorrow | Major platforms' docs, changelogs, roadmaps |

## A2. Alternatives Comparison Table

| Name | What it does | For whom | Price / License | Strength | Top complaint | Status & Source |
|---|---|---|---|---|---|---|

## A4. Positioning Statement

> For **<specific user>** who **<need or pain>**, **<product>** is a **<category>** that **<key benefit>**. Unlike **<main alternative>**, it **<the one difference that matters>**.

## B1. User Groups & Sizing Math

| Group | Description | Size (estimate + method) | Pain (1–5) | Can pay / adopt? | Where they gather |
|---|---|---|---|---|---|

- **Top-down (Product track):** cited total market × share matching your user.
- **Bottom-up (Product track):** reachable target users × realistic adoption × usage frequency.
- **Discrepancy rule:** if top-down and bottom-up disagree by >10×, state the gap and explain which number you trust.

## B4. 80% Core vs. 20% Edge Cases

| Use case | Share of target users who need it | Evidence |
|---|---|---|

## B5. Cheap Falsification Tests by Track

- **Product / Business:** 5–10 target interviews, concierge/manual prototype, or landing page + `$50` targeted test passing at ≥5% email sign-ups.
- **Feature / OSS Component:** clickable prototype, RFC, or GitHub issue poll passing at ≥10 concrete user migration commitments.

## Step 3 Report Template

```markdown
## Verdict: <Build it / Build it with a twist / Rethink it / Don't build it> — confidence: <high/medium/low>
<2–3 sentences: why, and the twist or pivot if any>

**Position:** <positioning statement>
**Distribution & retention:** <1–2 lines on channel reach, switching cost, and repeat usage>
**Core (the 80%):** <v1 use cases>
**Leave out for now (the 20%):** <deferred use cases>
**Riskiest assumption → test:** <assumption> → <test + pass mark>
**What would flip this verdict:** <specific evidence that changes the call>

<A2 alternatives table, B1 user groups table, B4 use cases table>

**Sources:** <numbered list of links with publish/access dates>
```
