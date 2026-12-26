# X (Twitter) Launch Kit

Ready-to-post copy paired with the 4 Retina PNGs (`3200×1920`, 2× DPI) in [`demos/assets/`](../assets/). Written with zero AI slop — drag and drop the images directly onto X.

---

## Option A: High-Impact Single Post (Attach all 4 PNGs as a 2×2 grid)

**Images to attach (in order):**
1. `demos/assets/x-01-palette-swap.png`
2. `demos/assets/x-02-design-brief.png`
3. `demos/assets/x-03-usecase-tests.png`
4. `demos/assets/x-04-prompt-budget-writer.png`

**Copy:**
```
I open-sourced prompt-craft — 8 zero-dependency skills for Claude Code, Antigravity, Cursor, Codex & Gemini CLI.

What they fix:
• palette-swap: kills default AI blues/purple gradients with 18 WCAG-verified Sanzo Wada light/dark palettes
• design-brief: turns "make it look good" into a 240-token editorial spec before writing code
• usecase-tests: stops false-green AI tests with spec-first Red→Green + git-safe mutation checks
• token-budget + clear-writer: catches 100k-token agent leaks & cuts AI email slop in half

Total standing context cost for all 8 skills + rules: ~990 tokens.
55 automated tests + 50 trigger & output evals.

One-line install + repo:
https://github.com/mustansirlokhandwala/prompt-craft
```

---

## Option B: 4-Post Visual Thread (1 Retina PNG per post)

### Post 1 — Hook (`demos/assets/x-01-palette-swap.png`)
```
Every vibe-coded app ships with the same Tailwind blue #3B82F6, purple gradient hero, and low-contrast gray text.

So I built palette-swap inside prompt-craft:
1. Scans your CSS, Tailwind, or shadcn/ui repo for default AI colors
2. Recommends 3 paired light/dark Japanese palettes (inspired by Sanzo Wada's Haishoku Sōkan)
3. Exports CSS, Tailwind v4, shadcn, SwiftUI, or Flutter tokens — 198/198 WCAG AA checks passing

Repo + 7 more agent skills below 🧵
```

### Post 2 — Visual Design (`demos/assets/x-02-design-brief.png`)
```
Most bad AI UI isn't a weak model — it's prompting "make it look good."

design-brief forces 3 tailored directions first, then locks hex contrast, typography, 8px spacing, UI states, and real copy into a 240-token brief before any code is generated.

Same model. Same bakery. Completely different result:
```

### Post 3 — Testing & Bugs (`demos/assets/x-03-usecase-tests.png`)
```
Biggest trap with coding agents: they read your buggy code, write tests that mirror it, and report green.

Example: $100 / 3 = [3333, 3333, 3333] ($99.99 — 1¢ vanished) and `assert len(res) == 3` passes.

usecase-tests writes assertions from the spec first, runs git-safe deliberate breaks to prove tests actually fail, and checks branch coverage.
```

### Post 4 — Tokens, Slop & Install (`demos/assets/x-04-prompt-budget-writer.png`)
```
The other 3 daily drivers in prompt-craft:
• token-budget: walks directories, projects multi-turn agent loop cost, catches bloated fixtures before you burn 100k tokens
• prompt-improver: redacts leaked API keys + enforces a 5-point agentic checklist
• clear-writer: strips "I hope this finds you well" / "delve" / "seamless" slop

All 8 skills + rules cost ~990 standing tokens total. Zero dependencies.

Install in 1 command:
curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash

Repo: https://github.com/mustansirlokhandwala/prompt-craft
```
