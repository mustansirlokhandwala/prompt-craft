---
name: token-budget
description: Estimates input, output, reasoning, and multi-turn tokens for a prompt, files, or agentic loop; warns before exceeding budget; and suggests concrete cuts. Use when asked about tokens, cost, or context size, or before heavy files/multi-step tasks. Do not use to rewrite prompt wording (use prompt-improver).
license: MIT
compatibility: "Requires Python 3 (standard library only, offline)."
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Token Budget

Help the user spend tokens on purpose. Warn **before** expensive work starts, not after.

> **Script path:** Resolve `estimate_tokens.py` relative to **this skill's directory** (`<skill-dir>/scripts/estimate_tokens.py`, e.g. `${CLAUDE_SKILL_DIR}/scripts/estimate_tokens.py` or the folder where you read this `SKILL.md`), not the user's project CWD.

## Step 1: Measure

Estimate **input tokens**:
- For conversation text: ~4 chars/token (English prose), ~3.2 chars/token (code/JSON), ~1.5 chars/token (CJK).
- For files or directories, run:
  ```bash
  python3 <skill-dir>/scripts/estimate_tokens.py <paths...> --budget <N> [--turns <T>] [--top 10] [--json]
  ```
  The script walks directories recursively (skipping `.git`, `node_modules`, and binaries), auto-detects prose/code/CJK, and projects multi-turn re-send cost with `--turns`.
- For exact billing counts, use the provider's token-counting API; estimates are for pre-flight warnings.

Estimate **output + reasoning + loop multiplier**:

| Workload | Rough output / multiplier |
|---|---|
| Short answer, yes/no, single value | 10–50 out |
| Paragraph, review, or short list | 100–300 out |
| Email, function, summary page | 300–1,000 out |
| Full doc or multi-file implementation | 1,000–5,000+ out |
| Reasoning / thinking models | Hidden thinking tokens often add **2–5×** visible output tokens (billed as output) |
| Agentic loop (tool calls & retries) | Every turn re-sends the growing thread: `~input × turns` (prompt caching cuts repeat prefix cost only if the top stays static) |

## Step 2: Compare with budget & context health

Use the user's stated budget if given; otherwise use these defaults:

| Level | Single prompt (in + out) | Multi-step task (total) |
|---|---|---|
| Normal | under 10k | under 100k |
| **Warn** | 10k–50k | 100k–500k |
| **Stop and ask** | over 50k | over 500k |

Also warn if a single thread is approaching **>60–70% of the model's active context window** — recall degrades and retry loops accelerate long before hitting 100%.

- At **Warn:** show the 3-line estimate, then continue.
- At **Stop and ask:** show the estimate and top savings, then wait for confirmation before doing the heavy work.

```
⚠️ Token estimate: ~<in>k in + ~<out>k out (incl. thinking/turns) ≈ <total>k (<level>).
Biggest cost: <what drives it>.
Cheaper option: <one concrete cut> → ~<new total>k.
```

## Step 3: Suggest savings (biggest first)

Pick only what applies:

1. **Trim input context.** Pass exact line ranges, `grep` matches, or `--top` offenders instead of whole files or raw build logs.
2. **Cap output & thinking.** Ask for diffs only, top 5 items, or word caps; use standard (non-deep-thinking) mode for routine edits.
3. **Isolate noisy work in subagents.** Delegate wide codebase scans, log triage, or multi-site web sweeps so only a short summary enters the main thread.
4. **Compact or reset between tasks.** Start fresh or compact when switching tasks so dead tool output isn't re-sent every turn.
5. **Batch tool calls & questions.** Parallel reads and batched checks save whole conversation round-trips.
6. **Protect the prompt-cache prefix.** Keep static rules/docs at the top and changing input at the bottom; mutating the top busts cache for every later turn.
7. **Right-size the model.** Extraction, formatting, and simple lookups don't need the largest frontier reasoning model.

## Rules

- Never cut context required for correctness — one failed retry costs more than sending the right lines once.
- Give concrete numbers (`~42k tokens`), not vague adjectives (`"pretty large"`).
- Keep the warning to three lines. Don't burn tokens lecturing about tokens.
