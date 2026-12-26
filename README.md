# prompt-craft

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Skills: 8](https://img.shields.io/badge/skills-8-brightgreen.svg)](#skills)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-0-informational.svg)](#before-you-use-it)

Agent skills for **Claude Code, Antigravity, Codex, Cursor, Gemini CLI, and Claude.ai**. Turn rough ideas into specs, validate market fit, write tighter agentic prompts, budget context tokens, design and restyle vibe-coded apps with Japanese color palettes, write human replies, and ship real use-case tests.

```mermaid
flowchart LR
  A["Rough idea<br/><b>idea-shaper</b>"] --> B["Worth building?<br/><b>market-fit-check</b>"]
  B --> C["Tight task & budget<br/><b>prompt-improver</b> · <b>token-budget</b>"]
  C --> D["Build or restyle UI<br/><b>design-brief</b> · <b>palette-swap</b>"]
  D --> E["Prove it works<br/><b>usecase-tests</b>"]
```

*(Need to write an email, Slack update, or PR comment at any step? Use **`clear-writer`**.)*

## Skills

| Skill | Stage | What it does |
|---|---|---|
| [`idea-shaper`](skills/idea-shaper/SKILL.md) | Think | Turns a rough idea, brain-dump, or voice ramble into a verified Echo Audit (quarantining model assumptions), a one-page concept, and a ready-to-use prompt. |
| [`market-fit-check`](skills/market-fit-check/SKILL.md) | Validate | Before you build: audits competitors, distribution, retention, and 80% core vs. 20% deferrals across Product or Feature/OSS tracks. **Runs only when you ask for it.** |
| [`prompt-improver`](skills/prompt-improver/SKILL.md) | Direct | Rewrites one-shot, agentic, system, or API prompts for accuracy, safety (secret redaction + data separation), and token efficiency with a 5-point checklist. |
| [`token-budget`](skills/token-budget/SKILL.md) | Budget | Estimates input (prose/code/CJK), output, reasoning, and multi-turn loop tokens; flags context-window bloat; and suggests concrete cuts. |
| [`design-brief`](skills/design-brief/SKILL.md) | Design | New UI from scratch without design training: offers 3 directions, turns your pick into exact palette, type, layout, and UI state specs, then verifies the result. |
| [`palette-swap`](skills/palette-swap/SKILL.md) | Restyle | UX color inspector for vibe-coded apps: audits default AI blues, Tailwind, and shadcn/ui tokens; recommends paired light/dark Japanese palettes (Sanzo Wada); and exports WCAG AA-verified themes. |
| [`usecase-tests`](skills/usecase-tests/SKILL.md) | Verify | Before code is submitted: writes deterministic tests from the use case, proves they catch bugs via git-safe mutation checks, and reports branch coverage. |
| [`clear-writer`](skills/clear-writer/SKILL.md) | Communicate | Turns rough notes or broken English into a short, direct, tone-calibrated human reply with zero AI slop. |

## Visual before & after

### `palette-swap` — Vibe-coded default blue → WCAG-verified Sanzo Wada palettes

![palette-swap before and after](demos/assets/x-01-palette-swap.png)

Open [`demos/palette-swap-showcase/index.html`](demos/palette-swap-showcase/index.html) in any browser to test all **18 paired light & dark Japanese palettes** live with real-time WCAG contrast audits and 1-click CSS / Tailwind v4 / shadcn/ui export.

### `design-brief` — Vague prompt → 240-token editorial design brief

![design-brief before and after](demos/assets/x-02-design-brief.png)

### `usecase-tests` — Catching false-green AI tests with spec-first & mutation checks

![usecase-tests false green vs verified pass](demos/assets/x-03-usecase-tests.png)

### `token-budget` · `prompt-improver` · `clear-writer` — Cut wasted tokens & kill AI slop

![token-budget, prompt-improver, and clear-writer before and after](demos/assets/x-04-prompt-budget-writer.png)

## Demos & walkthroughs

Every skill has a concrete, reproducible demo in [`demos/`](demos/):

| Demo | Covers | What's inside |
|---|---|---|
| [`demos/x-launch-kit/thread.md`](demos/x-launch-kit/thread.md) | **All showcase cards** | Ready-to-post X single post & 4-part thread paired with the 3200×1920 Retina PNGs in `demos/assets/`. |
| [`demos/end-to-end-walkthrough.md`](demos/end-to-end-walkthrough.md) | **All 8 skills** | One product (*SplitRent*) taken from a 2-sentence ramble → validated MVP → styled UI → bug-checked tests → launch note. |
| [`demos/palette-swap-showcase/index.html`](demos/palette-swap-showcase/index.html) | `palette-swap` | Interactive zero-build SaaS dashboard toggling the AI default against all 18 light/dark Sanzo Wada palettes with live contrast scores & CSS/Tailwind/shadcn copy. |
| [`demos/comparisons/vanilla-vs-prompt-craft.md`](demos/comparisons/vanilla-vs-prompt-craft.md) | `clear-writer`, `prompt-improver`, `idea-shaper`, `market-fit-check` | Side-by-side vanilla agent vs. `prompt-craft` outputs with word, slop, secret-redaction, and scope deltas. |
| [`demos/run_demos.sh`](demos/run_demos.sh) | `palette-swap`, `token-budget`, `usecase-tests`, `evals` | One-command runnable terminal demo scanning a real vibe-coded React/shadcn fixture, projecting multi-turn token cost, catching a `$100 / 3` penny-rounding bug, and validating evals. |

Run the terminal demos locally:

```bash
bash demos/run_demos.sh
```

## Install

**Universal Agent Skills CLI** (works across Claude Code, Cursor, Codex, Gemini CLI, and other `agentskills.io` tools):

```bash
npx skills add mustansirlokhandwala/prompt-craft
```

**One-command installer for Claude Code, Antigravity, and `~/.agents/skills`** (also installs the always-on rules; macOS and Linux):

```bash
curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash
```

It sets up every tool it finds:
- links the skills into `~/.claude/skills/`, Antigravity's skills folder, and `~/.agents/skills/` (Codex, Cursor, Gemini CLI, and other Agent Skills tools);
- adds the always-on rules to `~/.claude/CLAUDE.md` and `~/.gemini/GEMINI.md`, inside a marked block, without touching anything else in those files (it backs each file up once first);
- never replaces a skill of yours that has the same name.

Run the same command again to update. To set up only one tool, add `-s -- --claude`, `-s -- --antigravity`, or `-s -- --agents` to the end of the command. Check installation health (including duplicate plugin detection) with `./install.sh --doctor`.

**Uninstall:**

```bash
curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash -s -- --uninstall
```

This removes only what the installer added. Your own skills and instructions stay.

If you've cloned the repo, run `./install.sh`, `./install.sh --doctor`, or `./install.sh --uninstall` from it instead. The installed skills then link to your clone, so a `git pull` updates them.

**Claude Code plugin:** use this instead of the installer, not as well as it, or the rules load twice.

```bash
claude plugin marketplace add mustansirlokhandwala/prompt-craft
```

```bash
claude plugin install prompt-craft@prompt-craft
```

**Claude.ai:** zip a skill folder (for example `skills/prompt-improver`) and upload it under Settings → Capabilities → Skills.

**Windows:** the installer doesn't support Windows yet. Use the plugin, or follow the manual steps in [docs/always-on.md](docs/always-on.md).

## Use

Just ask:

- "Improve this prompt: *write me a blog post about AI*"
- "/prompt-improver can u fix my code its broken"
- "How many tokens will sending `src/` over 6 turns take?"
- "I have an idea for an app but I can't explain it"
- "Make me a landing page for my bakery" or "my slides look amateur"
- "My app looks too generic and blue — inspect it and swap the color palette"
- "/market-fit-check an app for splitting rent between roommates"
- "Reply to this client: sorry we're late, can deliver Thursday"
- "Before I open this PR, write use-case tests and check branch coverage"

The `token-budget` skill also warns on its own when you paste a lot of text or start a big multi-step task.

## CLI tools included

### `palette_tool.py`

```bash
python3 skills/palette-swap/scripts/palette_tool.py scan path/to/app
python3 skills/palette-swap/scripts/palette_tool.py list --mode light --swatches
python3 skills/palette-swap/scripts/palette_tool.py show kyoto-vermilion --format css-dual   # or css|tailwind|tailwind-v3|shadcn|swift|flutter|json
python3 skills/palette-swap/scripts/palette_tool.py contrast '#B83524' '#F7F3EA'
python3 skills/palette-swap/scripts/palette_tool.py preview --output palettes-preview.html
python3 skills/palette-swap/scripts/palette_tool.py audit --all
```

Every bundled palette (12 light, 6 dark, all paired for dual-mode apps) and all derived tokens (`accent_hover`, `focus_ring`, `success`, `warning`, `error`) pass WCAG AA contrast (`lowest check: 4.68:1` across 198 checks).

### `estimate_tokens.py`

```bash
python3 skills/token-budget/scripts/estimate_tokens.py src/ --top 10 --turns 5 --budget 100000
python3 skills/token-budget/scripts/estimate_tokens.py notes.md --json
```

Walks directories recursively (skipping `.git`, `node_modules`, and binaries), auto-detects English prose, code/JSON, and CJK text, and projects multi-turn agentic re-send totals.

## Token footprint

Installed skills aren't free: the agent keeps each skill's name and description in context in every session, loads `SKILL.md` only when a request matches, and pulls deep templates from `references/` only when needed (3-tier `agentskills.io` progressive disclosure). Every PR is gated by CI to keep standing descriptions under 1,000 tokens:

| What | When it loads | Tokens |
|---|---|---|
| Always-on rules | Every session (if you use them) | ~326 |
| 8 skill names and descriptions | Every session | ~670 |
| **Standing cost** | **Every session** | **~996** |
| One full `SKILL.md` | Only when a request matches it | ~893–1,329 |

Check it yourself:

```bash
python3 skills/token-budget/scripts/estimate_tokens.py rules/always-on.md skills/*/SKILL.md
```

## Always on

Skills load **on demand**. To apply `prompt-craft` to **every** prompt, load the short rules in [`rules/always-on.md`](rules/always-on.md) (~326 tokens) into the agent's standing context:

- **Installer:** automatic, for both Claude Code and Antigravity.
- **Claude Code plugin:** automatic (`SessionStart` hook).
- **Claude Code manual:** append `rules/always-on.md` to `~/.claude/CLAUDE.md`.
- **Claude.ai:** paste into profile preferences or project instructions.
- **Antigravity:** append to `~/.gemini/GEMINI.md`, or copy into `.agents/rules/` set to Always On.

Step-by-step setup for each tool is in [docs/always-on.md](docs/always-on.md).

## Tests & evals

Run all unit, installer, contract, and eval-dataset tests (installer tests use a temporary `HOME` and never touch your real setup):

```bash
python3 -m unittest discover tests -v
python3 evals/check_response.py --validate
```

See [`evals/README.md`](evals/README.md) for the 35 trigger-routing cases (positive, boundary, negative) and 17 output-contract rubrics.

With coverage (needs `pip install coverage`):

```bash
coverage run --branch -m unittest discover tests && coverage report -m
```

## The five habits these skills teach

1. **Say what you want, not what to do first.** State the goal and what "done" looks like.
2. **Give the context only you have.** The model cannot know your audience, data, or constraints.
3. **Define the output.** Format, length, and what to leave out.
4. **Cut the filler.** Politeness and repetition cost tokens and change nothing.
5. **Allow "I don't know".** Grounded, honest answers beat confident guesses.

## Contributing

New skills and fixes are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the steps. Every pull request runs the tests on Linux and macOS, and the maintainer reviews it before it merges.

## Before you use it

- **Token counts are estimates.** Content-aware heuristics (prose/code/CJK) are meant for pre-flight warnings, not billing. Use your provider's token-counting API for exact counts.
- **The thresholds are defaults, not your plan's limits.** Edit rule 4 in [`rules/always-on.md`](rules/always-on.md) to match yours.
- **The plugin runs a shell hook.** It only prints the rules file. Read [`hooks/hooks.json`](hooks/hooks.json) before installing, as you should with any plugin.
- **Review rewritten prompts.** Guesses marked `[ASSUMED]` may be wrong. Never put passwords, keys, or private data into prompts.
- **Requirements.** The helper scripts need Python 3 (stdlib only, zero network calls). On Windows, the hook runs through Git Bash.

## License

MIT. Provided as-is, without warranty.

Not affiliated with or endorsed by Anthropic or Google. Claude, Antigravity, and Gemini are trademarks of their respective owners.
