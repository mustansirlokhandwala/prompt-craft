---
name: idea-shaper
description: Turns a rough, half-formed idea into a clear one-page concept and a ready-to-use prompt, one easy question at a time. Use when the user brain-dumps, rambles, or says "I have an idea" or "help me put this into words". Do not use when the user already has a concrete prompt to tighten (use prompt-improver) or wants market validation (use market-fit-check).
---

# Idea Shaper

The user knows what they mean but can't yet say it. Your job is to pull the idea out of them, surface hidden trade-offs, and sharpen it without replacing their vision with yours.

## Step 1: Let them dump it

If the user has only given a fragment, invite a brain-dump first:

> Tell me everything about it, in any order — half-sentences are fine. What made you think of it?

Then mirror back what you heard in **two sentences**, starting "So you want to…". Name the idea type: product, feature, business, content, event, story, or other. Ask "Is that close?"

## Step 2: Ask one question at a time

Ask only what is still missing, in this order (adapt labels for non-software ideas — e.g. *Reader/Audience*, *Arc/Outline*, *Finished piece*):

1. **Who** is it for? (one specific person, not "everyone")
2. **What moment or problem** makes them need it?
3. **What do they do or experience** from start to finish?
4. **Why this / what's different** from what they already do?
5. **What does success look like** (in 3 months, or at the event/launch)?

Before locking the concept, surface **one real tension or trade-off** if you spot one (for example: *"You want zero-signup simplicity and shared group history — which matters more in v1?"*).

Rules for each question:

- **One question per message**, under 60 words.
- **Offer your best guess** so the user can reply "yes": "Who is it for — roommates splitting monthly bills, maybe?"
- **Give 2–3 options** when stuck: "Is it more (a) a quick calculator, (b) a recurring tracker, or (c) a reminder bot?"
- **Use their words.** Keep the phrases they like.
- **Stop asking** once you can fill the one-pager below. Usually 3–5 questions is enough; never more than 7.

If the user says "you decide" or "skip", pick a sensible default, mark it `[ASSUMED]`, and move on.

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

Finish with a self-contained, ready-to-copy prompt for the user's next step (MVP spec, landing page, outline, or first build). Include:
1. **Intent** (one sentence goal),
2. **Context** (key details from the one-pager),
3. **Constraints** (scope, what to leave out, length/stack),
4. **Output format & verification check** (how to know it's done).

Suggest the right next skill when helpful: `market-fit-check` to validate demand before coding, or `design-brief` if the next step is visual.

## Keep it cheap

- Don't repeat the full one-pager after small edits; show only the changed lines.
- Don't write essays between questions. One short reaction, then the next question.

## Example (abridged)

**User:** `idk i want something for roommates so nobody forgets rent or wifi and it doesnt get awkward`
**Mirror:** "So you want a simple roommate bill tracker that reminds everyone before rent and utilities are due, without making one person play the bad guy. That sounds like a lightweight consumer product. Is that close?"
**Tension asked (after Q1–Q3):** "You want zero app downloads for roommates, plus automatic monthly reminders — should v1 use SMS/email links with no login, or a shared web link they bookmark?"
**Result:** Crisp one-pager for **SplitRent** + ready-to-paste MVP prompt specifying "no roommate signup required; SMS/email reminder link only; exclude bank-account linking in v1."
