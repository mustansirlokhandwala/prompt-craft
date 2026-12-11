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
| [`idea-shaper`](skills/idea-shaper/SKILL.md) | Think | Turns a rough idea you can't quite explain into a one-page concept and a ready-to-use prompt, one easy question at a time. |
| [`market-fit-check`](skills/market-fit-check/SKILL.md) | Validate | Before you build: finds what already exists and how to stand out, sizes who would use it, and checks 80% core vs. 20% edge cases. **Runs only when you ask for it.** |
| [`prompt-improver`](skills/prompt-improver/SKILL.md) | Direct | Finds the real intent, fills missing pieces (including agentic scope & verification checks), rewrites the prompt for accuracy and efficiency, and explains why. |
| [`token-budget`](skills/token-budget/SKILL.md) | Budget | Estimates tokens in and out, warns before a prompt or agent loop blows past budget, and suggests concrete context-saving cuts. |
| [`design-brief`](skills/design-brief/SKILL.md) | Design | New UI without design skills: offers 3 directions, turns your pick into exact colors, fonts and layout, then checks the result. |
| [`palette-swap`](skills/palette-swap/SKILL.md) | Restyle | UX color inspector for vibe-coded apps and websites: audits muted or default AI blues/grays, recommends curated Japanese color-book palettes (inspired by Sanzo Wada), and swaps the theme cleanly with WCAG contrast checks. |
| [`usecase-tests`](skills/usecase-tests/SKILL.md) | Verify | Before code is submitted: writes tests from what the code should do (not what it does), breaks the code on purpose to prove the tests catch bugs, and reports coverage. |
| [`clear-writer`](skills/clear-writer/SKILL.md) | Communicate | Turns rough notes or broken English into a short, direct reply that sounds human, not like AI. |

## Install

**One command for Claude Code, Antigravity, and `~/.agents/skills`** (macOS and Linux):

```bash
curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash
```

It sets up every tool it finds:
- links the skills into `~/.claude/skills/`, Antigravity's skills folder, and `~/.agents/skills/` (Codex, Cursor, Gemini CLI, and other Agent Skills tools);
- adds the always-on rules to `~/.claude/CLAUDE.md` and `~/.gemini/GEMINI.md`, inside a marked block, without touching anything else in those files (it backs each file up once first);
- never replaces a skill of yours that has the same name.

Run the same command again to update. To set up only one tool, add `-s -- --claude`, `-s -- --antigravity`, or `-s -- --agents` to the end of the command.

**Uninstall:**

```bash
curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash -s -- --uninstall
```

This removes only what the installer added. Your own skills and instructions stay.

If you've cloned the repo, run `./install.sh` or `./install.sh --uninstall` from it instead. The installed skills then link to your clone, so a `git pull` updates them.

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
- "How many tokens will this take?" (with files attached)
- "I have an idea for an app but I can't explain it"
- "Make me a landing page for my bakery" or "my slides look amateur"
- "My app looks too generic and blue — inspect it and swap the color palette"
- "/market-fit-check an app for splitting rent between roommates"
- "Reply to this client: sorry we're late, can deliver Thursday"

The token-budget skill also warns on its own when you paste a lot of text or start a big multi-step task.

## Before and after

Three real runs, each following the skill's own steps. Token counts come from `skills/token-budget/scripts/estimate_tokens.py` (characters ÷ 4, so they're estimates). In two of the three, the "after" is longer. That's the point: the extra tokens are the details the model would otherwise guess, and a wrong guess costs a whole retry.

### prompt-improver

Before (~7 tokens):

```
write me a blog post about AI
```

After (~157 tokens):

```
Write a blog post for small-business owners about using AI tools day to day. [ASSUMED: audience and angle]

Readers: owners with no technical background. [ASSUMED]
Cover: 3 tasks AI does well today (drafting emails, summarizing documents, answering common customer questions) and 1 it does badly (exact facts nobody checks).
Facts: don't invent statistics or quotes. Write [SOURCE NEEDED] where a number would help.

Format:
- A specific headline, not "The Future of AI"
- 600-800 words, 3-4 subheadings, short paragraphs
- End with one step the reader can try this week
- Plain words, no hype ("revolutionary", "game-changer")
```

| | Before | After |
|---|---|---|
| Prompt | ~7 tokens | ~157 tokens |
| Answer length | not set, the model picks | 600–800 words |

The prompt costs ~150 more tokens. In return the answer has a set length, a reader and a topic, and you can fix the `[ASSUMED]` lines before you run it instead of after you've read a draft aimed at the wrong reader.

### clear-writer

Before, the user's notes (~42 tokens):

```
reply to sam from marketing. cant do the slides for monday, im on the audit till wed. can do thursday or maybe priya can help, she did the last deck. dont want sound rude
```

After, the reply (~42 tokens):

```
Hi Sam, I can't get the slides done for Monday. I'm on the audit until Wednesday.

I could do them Thursday. If you need them Monday, try Priya. She made the last deck.
```

Same size in and out: ~42 tokens each, 33 words in the reply. The skill doesn't make the message shorter here. It puts the "no" first, offers both fixes, and keeps it polite without "I hope this finds you well" padding.

### design-brief

Before (~14 tokens):

```
make me a landing page for my bakery, make it look good
```

After the user picks direction C ("Warm and human") from the three the skill offers, the brief (~244 tokens):

```
Create a one-page website for {{bakery name}}, a neighborhood bakery, for locals within walking distance. Goal: they visit this week or order ahead.

Direction: Warm and human. Friendly, handmade, unhurried.
Palette: background #FBF6EE, text #2B2118, accent #B5562B (buttons and links only), neutrals #E9DFD0, #6F6253.
Type: headings Fraunces 600, body Inter 17px; scale 14 / 17 / 22 / 30 / 44 / 60.
Layout: 12-column grid, 8px spacing unit, generous whitespace; focal point is the hero photo with the headline and an "Order ahead" button.
Imagery: real photos of your own bread and counter in natural light. No stock photos.
Content: headline "Bread baked this morning, two streets from you."; {{3-5 best sellers with prices}}; {{address, hours, phone}}.
Avoid: purple-blue gradients, everything in identical cards, centered text everywhere, emoji as bullets, stock-photo clichés, more than 2 fonts.
Must work on: phones first. [ASSUMED: most visitors find you on Google Maps]
```

The brief is ~230 tokens longer than the request. What it replaces is the back-and-forth of "make it less generic", where each round regenerates the whole page. Every text color passes the 4.5:1 contrast check against the background (lowest: the accent at 4.5:1), and the `{{...}}` slots are facts only the owner has, so the model can't make them up.

### palette-swap

Before: a vibe-coded React/Tailwind app using default `bg-blue-500`, `text-slate-500`, and `from-indigo-500` gradients.

Step 1 (`palette_tool.py scan .`) flags the generic defaults automatically, and Step 2 offers 3 Sanzo Wada–inspired palettes (`Kyoto Vermilion`, `Matcha & Washi`, `Sumi & Yamabuki Gold`). After the user picks **A (`kyoto-vermilion`)**, Step 3 exports and wires semantic tokens:

```css
/* Kyoto Vermilion (light) — Washi cream, sumi ink, shrine vermilion, pine shadow */
:root {
  --color-bg: #F7F3EA;
  --color-surface: #EFE9DC;
  --color-text: #1F1D1A;
  --color-muted: #5E584F;
  --color-accent: #B83524;
  --color-accent-text: #FFFDF9;
  --color-secondary: #2C4A3E;
  --color-border: #D8D0C0;
}
```

Every bundled palette (12 light, 6 dark) is mathematically verified by `palette_tool.py audit --all` to pass WCAG AA contrast (lowest check across all 18 palettes: `4.68:1`), and supports exporting to CSS, Tailwind v4 `@theme`, SwiftUI, Flutter, or JSON.

## Token footprint

Installed skills aren't free: the agent keeps each skill's name and description in context in every session, and reads the full skill only when a request matches it. Here's what prompt-craft costs, measured with the same estimator:

| What | When it loads | Tokens |
|---|---|---|
| Always-on rules | Every session (if you use them) | ~319 |
| 8 skill names and descriptions | Every session | ~947 |
| **Standing cost** | **Every session** | **~1,266** |
| One full skill | Only when a request matches it | ~830–1,720 (`palette-swap` ~1,156) |

To check it yourself:

```bash
python3 skills/token-budget/scripts/estimate_tokens.py rules/always-on.md skills/*/SKILL.md
```

## Always on

Skills load only when a request matches them. To apply prompt-craft to **every** prompt, load the short rules in [`rules/always-on.md`](rules/always-on.md) (~300 tokens) into the agent's standing context:

- **Installer:** automatic, for both Claude Code and Antigravity.
- **Claude Code plugin:** automatic. A `SessionStart` hook loads the rules in every session.
- **Claude Code manual:** append the rules to `~/.claude/CLAUDE.md`.
- **Claude.ai:** paste the rules into your profile preferences or a project's instructions.
- **Antigravity:** append the rules to `~/.gemini/GEMINI.md`, or copy them into `.agents/rules/` and set the rule to Always On.

Step-by-step setup for each tool is in [docs/always-on.md](docs/always-on.md).

Measure files from the command line:

```bash
python3 skills/token-budget/scripts/estimate_tokens.py notes.md src/*.py --budget 20000
```

## The five habits these skills teach

1. **Say what you want, not what to do first.** State the goal and what "done" looks like.
2. **Give the context only you have.** The model cannot know your audience, data or constraints.
3. **Define the output.** Format, length and what to leave out.
4. **Cut the filler.** Politeness and repetition cost tokens and change nothing.
5. **Allow "I don't know".** Grounded, honest answers beat confident guesses.

## Contributing

New skills and fixes are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) for the steps. Every pull request runs the tests on Linux and macOS, and the maintainer reviews it before it merges.

Run the tests (the installer tests use a temporary home folder and never touch your real setup):

```bash
python3 -m unittest discover tests
```

With coverage (needs `pip install coverage`):

```bash
coverage run --branch -m unittest discover tests && coverage report -m
```

## Before you use it

- **Token counts are estimates.** Characters ÷ 4 is within about 20% for English text and code. Other languages can use 2–4× more tokens, especially Chinese, Japanese and Korean. Don't use these numbers for billing.
- **The thresholds are defaults, not your plan's limits.** Prices and limits differ by model and plan. Edit rule 4 in [`rules/always-on.md`](rules/always-on.md) to match yours.
- **The plugin runs a shell hook.** It only prints the rules file. Read [`hooks/hooks.json`](hooks/hooks.json) before installing, as you should with any plugin.
- **Always-on costs about 300 tokens per session.** That's the price of the rules staying in context.
- **Review rewritten prompts.** Guesses marked `[ASSUMED]` may be wrong. Never put passwords, keys or private data into prompts.
- **Requirements.** The estimator needs Python 3. It only reads files locally and sends nothing anywhere. On Windows, the hook runs through Git Bash, which Claude Code uses there. Antigravity folder paths vary between versions.

## License

MIT. Provided as-is, without warranty.

Not affiliated with or endorsed by Anthropic or Google. Claude, Antigravity and Gemini are trademarks of their respective owners.
