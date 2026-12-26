---
name: prompt-improver
description: Rewrites a weak or vague prompt, system prompt, agent instruction, or template into a clear, accurate, token-efficient one and explains what changed. Use when the user asks to improve, review, or tighten a prompt. Do not use to execute a task directly, polish human-to-human messages (use clear-writer), or brainstorm a raw idea (use idea-shaper).
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Prompt Improver

Rewrite the user's prompt so a model gets it right on the first try with the fewest tokens in and out. Teach as you go so the user writes stronger prompts without you.

**Fast path:** If the prompt is already clear, scoped, and efficient, say so and suggest at most 1–2 small tweaks — never pad a good prompt just to look busy.

## Step 1: Identify intent and prompt type

Before changing a word, determine:
- **Intent (one sentence):** what the user needs and what "done" looks like.
- **Prompt type:** One-shot task · Agentic / coding task · System prompt / template · Structured / API prompt.

For type-specific checklists (agentic guardrails, prompt-injection defense, JSON schemas) and worked examples, load [`references/patterns.md`](references/patterns.md) when rewriting agentic, system, or API prompts.

## Step 2: Audit missing pieces

Check the 4 core gaps (each missing item forces the model to guess):
1. **Context & inputs:** background only the user knows, plus referenced files/data.
2. **Single clear task:** one concrete action verb (`summarize`, `compare`, `refactor`).
3. **Constraints & output shape:** length, format (table, diff, JSON), tone, exclusions.
4. **Success criteria / verification:** what makes the output right (or exact test/check command for coding agents).

## Step 3: Fill gaps safely

- Infer safe defaults from context and tag each `[ASSUMED: ...]` so the user can fix it before running.
- Ask at most **3 questions** (each with a default) only when a wrong guess would invalidate the rewrite. Otherwise deliver directly.
- Never invent user facts — leave `{{placeholder}}` slots.
- **Redact secrets/PII:** replace any pasted API keys, passwords, tokens, or personal data with `{{REDACTED}}` and flag it.

## Step 4: Optimize for efficiency and accuracy

- Cut filler (greetings, hedging, repeated rules) and cap output size (`"diff only"`, `"under 150 words"`).
- Put the **stable prefix first** (role, rules, reference docs) and changing input last so prompt caching reuses the prefix cheaply.
- Prefer file paths over pasting duplicate blocks.
- Ground the model (`"Use only the provided input; if missing, say so"`) and replace vague adjectives (`"short"` → `"under 100 words"`).
- Separate instructions from untrusted data using headings or XML tags (`<context>`, `<task>`, `<input>`, `<format>`).

## Step 5: Deliver

Keep the reply tight. Do not repeat the original prompt verbatim.

```
**Intent:** <one sentence>

**Improved prompt:**
<rewritten prompt in a fenced block, ready to copy>

**What changed (and why):**
- <change> — <failure mode it prevents>   (3 to 5 bullets, biggest impact first)

**Assumptions:** <list of [ASSUMED] items, or "none">

**Checklist:** Intent ✓ · Context ✓ · Constraints ✓ · Output ✓ · Verification ✓
**Est. prompt tokens:** ~<before> → ~<after> (<why extra tokens pay off, if longer>)
```

Mark checklist items honestly (`✓` / `✗` / `n/a`, noting any pending `{{placeholder}}`). If the resulting task will be expensive to run (>10k single-prompt or >100k multi-step), add `token-budget`'s 3-line warning.
