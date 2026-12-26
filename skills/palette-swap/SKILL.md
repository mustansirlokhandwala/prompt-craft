---
name: palette-swap
description: "UX color inspector for vibe-coded apps and websites: audits generic AI blues/grays, recommends paired WCAG-checked Japanese color-book palettes (Sanzo Wada), and swaps theme tokens across CSS, Tailwind, shadcn/ui, SwiftUI, or Flutter. Do not use to design a brand-new layout from scratch (use design-brief)."
license: MIT
compatibility: "Requires Python 3 (standard library only, offline)."
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Palette Swap

Vibe-coded apps default to muted grays, Tailwind blues, and purple gradients. Inspect the codebase like a UX designer, offer three distinct Japanese color-book palettes (inspired by Sanzo Wada's *Haishoku Sōkan*), and swap the theme cleanly across every surface, state, and token.

> **Script path:** Resolve `palette_tool.py` relative to **this skill's directory** (`<skill-dir>/scripts/palette_tool.py`, e.g. `${CLAUDE_SKILL_DIR}/scripts/palette_tool.py` or the folder where you read this `SKILL.md`), not the user's project CWD.

## Step 1: Inspect the codebase as a UX auditor

Run the inspector on the project root (pass `--include-ext .py` only for Python UI apps like Streamlit/Dash/Tkinter):

```bash
python3 <skill-dir>/scripts/palette_tool.py scan <project-dir>
```

Summarize in 3–4 short bullets:
- **Stack & theme setup:** CSS vars, Tailwind v3/v4, shadcn/ui HSL vars, SCSS, SwiftUI, Flutter, or scattered inline colors.
- **Current look:** dominant colors, light/dark mode, and detected defaults (Tailwind blue/indigo/purple, shadcn default slate, hardcoded hexes).
- **App domain & audience:** inferred from copy, routes, and components — don't ask what you can read.

## Step 2: Recommend 3 Japanese color-book palettes

List matching palettes from `palettes.json` (add `--swatches` when printing to a color terminal):

```bash
python3 <skill-dir>/scripts/palette_tool.py list [--mode light|dark] [--mood <tag>] [--for <domain>]
```

Present **3 contrasting picks** (A, B, C) from `palettes.json` that suit the app, and recommend one:

> **A. Kyoto Vermilion** (`kyoto-vermilion`, light · dark pair: `pine-vermilion-dark`) — Washi cream `#F7F3EA`, sumi ink `#1F1D1A`, shrine vermilion `#B83524`, pine `#2C4A3E`. Editorial, confident, high contrast.
> **B. Matcha & Washi** (`matcha-washi`, light) — Rice paper `#F6F4EC`, stone matcha `#3E5A38`, persimmon `#A84F2A`. Calm, grounded, easy on the eyes.
> **C. Sumi & Yamabuki Gold** (`sumi-gold`, dark) — Sumi charcoal `#161513`, yamabuki gold `#E8B04B`, celadon `#7FB5A4`. Warm, focused dark mode.
>
> **Recommendation:** **A** — fits a content-first app and replaces washed-out blue buttons with a clear focal accent.

The user picks a letter, asks for dark/light/both, or says "you choose". To give the user a quick browser swatch sheet, run `python3 <skill-dir>/scripts/palette_tool.py preview --output <tmp-html>`.

## Step 3: Swap the theme systematically

Export the chosen palette (including WCAG-verified derived `accent_hover`, `focus_ring`, `success`, `warning`, and `error` tokens) in the project's native format:

```bash
python3 <skill-dir>/scripts/palette_tool.py show <palette-id> \
  --format css|css-dual|tailwind|tailwind-v3|shadcn|swift|flutter|json
```

Apply by **semantic role**, never blind hex find-and-replace:

| Role | Where it goes |
|---|---|
| `bg` / `surface` | Page canvas (`bg`); cards, panels, modals, navbars, inputs (`surface`) |
| `text` / `muted` | Headings & body (`text`); captions, placeholders, timestamps (`muted`) |
| `accent` / `accent_hover` / `accent_text` | Primary CTAs, active tabs, links, hover state, and foreground text on accent |
| `secondary` / `border` / `focus_ring` | Badges, tags, charts (`secondary`); dividers & inputs (`border`); `:focus-visible` outlines |
| `success` / `warning` / `error` | Semantic status banners, form validation, toast icons |

Rules while editing:
- **Centralize tokens first.** Introduce theme variables (`:root`, `@theme`, shadcn vars, `AppPalette`, `ThemeData`) and wire components to them.
- **Use paired light/dark exports** (`--format css-dual` or `--format shadcn`) when the app supports both modes — never invert hexes blindly.
- **Clean up interactive & visual states.** Replace leftover blue focus rings, Tailwind `bg-blue-*`/`from-indigo-*` classes, and harsh `#000` drop shadows on warm light surfaces.

## Step 4: Verify contrast, strays, and visual result

1. Verify any custom/derived color pairs:
   ```bash
   python3 <skill-dir>/scripts/palette_tool.py contrast <fg-hex> <bg-hex>
   ```
   Body/muted/status text must reach **≥ 4.5:1**; UI controls and large headings **≥ 3.0:1**.
2. Re-run `python3 <skill-dir>/scripts/palette_tool.py scan <project-dir>` to confirm zero stray default blues or unmigrated hardcoded hexes remain.
3. Run the project's build/test command, and if a browser or screenshot tool is available, inspect the rendered UI visually (light and dark if dual-mode) before finishing.

Deliver a concise summary: palette(s) applied, files updated, contrast/scan verification result, and one quick tweak option.
