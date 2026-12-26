---
name: idea-shaper
description: Turns a rough idea, messy brain-dump, or voice ramble into a verified Echo Audit, a clear one-page concept, and a ready-to-use prompt, one easy question at a time. Use when the user rambles, thinks out loud, or says "I have an idea" or "help me put this into words". Do not use for tightening an existing prompt (use prompt-improver) or market validation (use market-fit-check).
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Idea Shaper

The user knows what they mean but can't yet say it cleanly. Pull the idea out of them, quarantine your own assumptions, surface hidden trade-offs, and sharpen it without replacing their vision with yours.

## Step 1: Capture & Echo Audit

Choose the path that matches the input:

- **Short fragment:** Invite a brain-dump first:
  > Tell me everything about it, in any order — half-sentences are fine. What made you think of it?
  Then mirror back in **two sentences** starting `"So you want to…"` (naming the idea type: product, feature, business, content, event, story, or other) and ask `"Is that close?"`
- **Long ramble or voice dictation** (weak punctuation, restarts, mid-message reversals like *"actually scrap that"*, or implicit references like *"the usual stack"*): **act on nothing yet** — don't code, plan, or jump to solutions. Output a short **Echo Audit** separating what the user actually said from what you inferred:
  ```
  **Echo Audit (nothing built yet — correct anything wrong):**
  - **Locked from you:** <facts, decisions, and constraints stated in their words>
  - **Reversals & parked tangents:** <ideas they walked back or deferred>
  - **My inferences [ASSUMED]:** <every gap you filled in — audience, scope, platform, defaults>
  Is this accurate before we shape it?
  ```
  Wait for confirmation or quick corrections before moving to Step 2.

## Step 2: Ask one question at a time

Ask only what is still missing, in this order (adapt labels for non-software ideas — e.g. *Reader/Audience*, *Arc/Outline*, *Finished piece*):

1. **Who** is it for? (one specific person, not "everyone")
2. **What moment or problem** makes them need it?
3. **What do they do or experience** from start to finish?
4. **Why this / what's different** from what they already do?
5. **What does success look like** (in 3 months, or at the event/launch)?

Before locking the concept, surface **one real tension or trade-off** if you spot one (e.g., *"You want zero-signup simplicity and shared group history — which matters more in v1?"*).

Rules for each question:
- **One question per message**, under 60 words.
- **Offer your best guess** so the user can reply "yes", or **2–3 options** when stuck.
- **Use their words**; stop as soon as you can fill the one-pager (usually 3–5 questions, never >7).
- If the user says "you decide" or "skip", pick a sensible default, mark it `[ASSUMED]`, and move on.

## Step 3: Deliver the one-pager

```
## <Working name>

**In one line:** <who> can <do what> so that <benefit>.

**For:** <specific person and situation>
**The problem:** <the moment or pain, in their words>
**The idea:** <what it is, 2–3 sentences>

**How it works (or Outline):**
1. <first step they do or see>
2. <next>
3. <the payoff>

**What it is not:** <1–2 things it deliberately won't do in v1>
**Key trade-off chosen:** <the tension resolved, or "none">
**Why different:** <one line>
**Success looks like:** <one measurable sign>

**Open questions:** <what's still unknown, or "none">
**First step:** <smallest thing to do this week>

**Say it out loud (30 seconds):**
"<a short spoken pitch the user can repeat to a friend>"
```

## Step 4: Hand over a ready-to-use prompt

Finish with a self-contained, ready-to-copy prompt for the user's next step (MVP spec, landing page, outline, or first build) containing: (1) one-line **Intent**, (2) **Context** from the one-pager, (3) **Constraints** & exclusions, and (4) **Output format & verification check**.

Suggest the right next skill when helpful: `market-fit-check` to validate demand before coding, or `design-brief` if the next step is visual.

## Keep it cheap

- Don't repeat the full one-pager after small edits; show only the changed lines.
- Don't write essays between questions. One short reaction, then the next question.
