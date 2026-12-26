# End-to-End Walkthrough: One Idea Through All 8 Skills

This walkthrough follows a single realistic side project — **SplitRent** (a lightweight roommate bill & rent reminder app) — from a messy shower thought to a tested, styled, shipped launch update using every skill in `prompt-craft`.

---

## Stage 1 — `idea-shaper` (Rough Ramble → One-Page Concept)

**User input:**
> `idk i want something for roommates so nobody forgets rent or wifi and it doesnt get awkward`

**Skill behavior:** Mirrors in 2 sentences, asks 3 targeted questions (one at a time), surfaces one real v1 trade-off (*"Zero roommate signup vs shared group history — should v1 use stateless SMS/email links with no login?"*), then outputs the concept:

- **In one line:** Household organizers can send automatic monthly rent & utility splits so roommates pay on time without awkward follow-up texts.
- **What it is not:** Not a bank-linking payment processor or receipt-OCR expense tracker.
- **Key trade-off chosen:** No roommate login in v1 — roommates click a link to mark paid.
- **Success in 3 months:** 50 active households running at least 2 consecutive monthly cycles.

---

## Stage 2 — `market-fit-check` (Explicit Opt-In Validation)

**User input:** `/market-fit-check SplitRent — roommate rent & utility reminders via zero-signup links`

**Skill behavior:** Runs Track: **Product / Business** (Quick scan ~40k tokens), audits direct apps (Splitwise, Tricount, Splittr) + real workaround (group chats + Google Sheets + Venmo requests).

- **Verdict:** **Build it with a twist** — confidence: `medium`
- **Twist:** Don't compete with Splitwise on trip/dinner expense splitting (crowded, high switching cost). Narrow strictly to **recurring household bills + zero-login roommate nudges** (Splitwise's #1 complaint in 1–3★ reviews is forced accounts + daily expense paywall).
- **Distribution & retention:** Monthly recurring habit (12×/year); organic word-of-mouth whenever a house adds 2–4 roommates.
- **Core (80%):** Recurring monthly split math (exact cents), auto-reminder 3 days before due date, 1-click "Mark Paid" link.
- **Leave out for now (20%):** Bank ACH transfers, receipt scanning, multi-currency travel mode.
- **Riskiest assumption → test:** Organizers will set up a web tool instead of sending a manual Venmo request → 10 roommate interviews + clickable prototype; pass at ≥4 households willing to run next month's rent on it.
- **What would flip this verdict:** If ≥7/10 organizers say Venmo's built-in recurring requests already solve awkwardness cleanly.

---

## Stage 3 — `prompt-improver` (Sloppy Build Request → Scoped Agentic Prompt)

**Before (~13 tokens):**
> `build the split bill function and ui for splitrent make sure it works`

**After (~128 tokens):**
```
Implement the core bill-splitting module for SplitRent in Python.

<context>
Inputs: total_cents (int >= 0) and people (int > 0).
Rule: every cent must be accounted for; distribute remainder cents (+1) to the first people deterministically.
</context>

<scope>
Touch only: src/split_bill.py and tests/test_split_bill.py.
Do not add external dependencies or UI code in this step.
</scope>

<verification>
Run `python3 -m unittest discover tests -v` and confirm 100% pass, including $100.00 / 3 = [3334, 3333, 3333].
</verification>
```

**Checklist:** Intent ✓ · Context ✓ · Constraints ✓ · Output ✓ · Verification ✓

---

## Stage 4 — `token-budget` (Catch Bloat Before an Agent Loop)

Before asking an agent to refactor across the repository over ~6 turns, `token-budget` runs:

```bash
python3 skills/token-budget/scripts/estimate_tokens.py src/ --top 5 --turns 6 --budget 100000
```

Output flags a 19k-token snapshot (`× 6 turns = 114k`, `OVER BUDGET`) driven by two generated fixture JSON files. Warning delivered in 3 lines:

```
⚠️ Token estimate: ~19k in × 6 turns + ~4k out ≈ 118k (Warn).
Biggest cost: fixtures/sample_export.json (11.2k tokens) re-sent on every turn.
Cheaper option: pass only src/split_bill.py and tests/ (~1.8k in) → ~15k total.
```

---

## Stage 5 — `design-brief` (Landing Page From Scratch)

Instead of *"make a landing page, make it look good"*, `design-brief` proposes 3 directions (**A. Calm Editorial**, **B. Bold Product**, **C. Warm & Human**), the user picks **A**, and the brief locks typography, 12-column grid, 8px spacing, focus/error/empty states, ≥44px mobile tap targets, and verified hex contrast before any HTML/CSS is generated.

See [`demos/assets/design-brief-before-after.svg`](assets/design-brief-before-after.svg).

---

## Stage 6 — `palette-swap` (Audit & Restyle Vibe-Coded Prototype)

An early React/Tailwind prototype used default `bg-blue-500`, `from-blue-500 to-indigo-500`, and low-contrast `text-slate-400`. Running:

```bash
python3 skills/palette-swap/scripts/palette_tool.py scan demos/cli-fixtures/vibe-app
python3 skills/palette-swap/scripts/palette_tool.py show kyoto-vermilion --format css-dual
```

flags the generic AI blues + default shadcn tokens, recommends 3 Sanzo Wada palettes, and exports paired light (`kyoto-vermilion`) + dark (`pine-vermilion-dark`) tokens with WCAG AA-verified `accent_hover`, `focus_ring`, `success`, `warning`, and `error` tokens.

Try all 18 palettes live in [`demos/palette-swap-showcase/index.html`](palette-swap-showcase/index.html).

---

## Stage 7 — `usecase-tests` (Catch the Penny-Rounding Bug + Mutation Proof)

A naive test written by reading `total_cents // people` only tests `$90 / 3 = [3000, 3000, 3000]` and passes while silently losing a penny on `$100 / 3`.

Following `usecase-tests`:
1. Defines use cases from the spec first (*"sum of shares must always equal total_cents; shares differ by at most 1 cent; reject 0 or negative people/totals"*).
2. Writes a failing Red test on `split_bill(10000, 3)` → fixes implementation with `divmod`.
3. Checks `git status`, makes 1 deliberate break (`i < remainder` → `i <= remainder`), confirms `test_indivisible_amount_preserves_every_cent` fails, restores cleanly, and verifies `git diff` is clean.

Run the live fixture yourself: `bash demos/run_demos.sh`.

---

## Stage 8 — `clear-writer` (Launch Note Without AI Slop)

**Rough notes:**
> `tell beta roommates splitrent v1 is live, only does monthly rent/wifi links for now, no bank connect yet, reply if anything breaks`

**Delivered reply:**
```
Hi everyone,

SplitRent v1 is live. You can set up monthly rent and utility splits and send roommates a one-click reminder link — no signup needed on their end.

Bank transfers aren't in v1 yet. If anything breaks or feels clunky, just reply here.

Thanks,
{{your name}}
```

**Change:** Cut hype and filler, led with what works today, stated the v1 boundary clearly, and left `{{your name}}` as a placeholder instead of guessing.
