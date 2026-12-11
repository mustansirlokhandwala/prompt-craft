---
name: token-budget
description: Estimates how many tokens a prompt or task will use, warns before it exceeds the expected budget, and suggests cheaper ways to get the same result. Use when the user asks about tokens, cost, usage, context size or "how expensive is this", when they paste or attach a large amount of text or many files, before a long multi-step or agentic task, or when the prompt-improver skill flags an expensive task.
---

# Token Budget

Help the user spend tokens on purpose. Warn **before** the expensive work starts, not after.

## Step 1: Measure

Estimate input tokens:

- For text in the conversation: characters ÷ 4 (English prose and code; roughly 0.75 words per token).
- For files: run `python3 scripts/estimate_tokens.py <files...>` from this skill's folder. Add `--budget N` to compare against a limit.
- For exact counts, use your model provider's token-counting API; the estimate is enough for warnings.

Estimate output tokens from what the prompt asks for:

| Requested output | Rough output tokens |
|---|---|
| One-line answer, yes/no, a value | 10–50 |
| A paragraph or short list | 100–300 |
| An email, a function, a summary page | 300–1,000 |
| A full document, a multi-file change | 1,000–5,000+ |
| Agentic task (reads files, runs tools, iterates) | every step re-sends the whole conversation: multiply input by the number of steps |

## Step 2: Compare with the budget

Use the user's stated budget if they gave one. Otherwise use these defaults:

| Level | Single prompt (in + out) | Multi-step task (total) |
|---|---|---|
| Normal | under 10k | under 100k |
| **Warn** | 10k–50k | 100k–500k |
| **Stop and ask** | over 50k | over 500k |

At **Warn**: tell the user the estimate in one line, then continue.
At **Stop and ask**: give the estimate and the top savings, then ask whether to proceed before doing the work.

Output the warning like this:

```
⚠️ Token estimate: ~<in>k in + ~<out>k out ≈ <total>k (<level>).
Biggest cost: <what drives it>.
Cheaper option: <one concrete change> → ~<new total>k.
```

## Step 3: Suggest savings (biggest first)

Pick only the ones that apply:

1. **Send less context.** Pass only the relevant function, line range, or `grep` matches — not whole files or full build logs.
2. **Ask for less output.** "Return only the diff", "top 5", "under 200 words", "code only".
3. **Isolate noisy work in subagents.** Delegate broad codebase searches, log triage, or multi-site research to a subagent so only the short summary enters your main thread.
4. **Compact or reset between tasks.** Long agentic threads re-send every past turn and tool output on every step. Compact or start a fresh session when switching tasks.
5. **Batch questions and tool calls.** One message with three questions (or parallel reads) costs far less than three sequential round-trips.
6. **Keep the stable prefix first.** Put fixed instructions and reference docs at the top so prompt caching reuses them cheaply.
7. **Right-size the model.** Simple extraction, formatting, or search rarely needs the largest reasoning model.

## Rules

- Never cut context the task needs to be correct. A cheap wrong answer that needs a retry costs more than the right one.
- Give numbers, not adjectives: "~42k tokens", not "quite large".
- Keep the warning to three lines. The point is to save tokens, including your own.
