---
name: palette-swap
description: Acts as a UX color inspector for vibe-coded apps and websites, recommends curated Japanese color-book palettes inspired by Sanzo Wada's Haishoku Sokan, and swaps the entire project theme cleanly with WCAG contrast checks. Use when an app or site looks muted, generic, or stuck in default AI blues and grays, or when the user wants to restyle, retheme, or swap colors across a codebase.
---

# Palette Swap

Vibe-coded apps almost always default to the same muted grays, Tailwind blues, and purple gradients. Inspect the codebase like a UX designer, offer three distinct Japanese color-book palettes (inspired by Sanzo Wada's *Haishoku Sōkan*), and apply the user's pick cleanly across every surface, state, and token.

## Step 1: Inspect the codebase as a UX auditor

Run the inspector script from this skill's folder on the project root:

```bash
python3 scripts/palette_tool.py scan <project-dir>
```

Note in 3–4 short bullets:
- **Stack & theme setup:** CSS variables, Tailwind (`@theme` / `tailwind.config`), SCSS, SwiftUI, Flutter, or scattered inline colors.
- **Current look:** dominant colors, light/dark mode, and any "vibe-coded defaults" (generic blue buttons, low-contrast gray text, clashing gradients).
- **App domain & audience:** what the app does and what mood fits it (inferred from copy, routes, and components — don't ask what you can read).

## Step 2: Recommend 3 Japanese color-book palettes

List matching palettes from `palettes.json`:

```bash
python3 scripts/palette_tool.py list [--mode light|dark] [--mood <tag>] [--for <domain>]
```

Present **3 contrasting picks** (A, B, C) from `palettes.json` that suit the app, and recommend one:

> **A. Kyoto Vermilion** (`kyoto-vermilion`, light) — Washi cream `#F7F3EA`, sumi ink `#1F1D1A`, shrine vermilion `#B83524`, pine `#2C4A3E`. Editorial, confident, high contrast.
> **B. Matcha & Washi** (`matcha-washi`, light) — Rice paper `#F6F4EC`, stone matcha `#3E5A38`, persimmon `#A84F2A`. Calm, grounded, easy on the eyes.
> **C. Sumi & Yamabuki Gold** (`sumi-gold`, dark) — Sumi charcoal `#161513`, yamabuki gold `#E8B04B`, celadon `#7FB5A4`. Warm, focused dark mode.
>
> **Recommendation:** **A** — fits a content-first app and replaces the washed-out blue buttons with a clear focal accent.

The user picks a letter, asks for dark/light mode, or says "you choose".

## Step 3: Swap the theme systematically

Export the chosen palette in the project's native format:

```bash
python3 scripts/palette_tool.py show <palette-id> --format css|tailwind|swift|flutter|json
```

Apply it across the codebase by **role**, not blind hex find-and-replace:

| Role | Where it goes |
|---|---|
| `bg` | Page / window / canvas background |
| `surface` | Cards, panels, modals, navbars, input backgrounds |
| `text` | Headings, body copy, primary icons |
| `muted` | Captions, placeholders, secondary labels, timestamps |
| `accent` | Primary CTA buttons, active tabs, links, focus rings |
| `accent_text` | Text and icons placed on top of `accent` |
| `secondary` | Secondary badges, charts, tags, subtle highlights |
| `border` | Dividers, card outlines, input borders |

Rules while editing:
- **Centralize tokens first.** If the project uses hardcoded hexes everywhere, introduce theme variables (`:root` CSS vars, Tailwind `@theme`, Swift `AppPalette`, or Flutter `ThemeData`) and wire components to them.
- **Keep semantic status colors readable.** Preserve green/amber/red for success, warning, and error states, harmonized to the new background so they stay clear.
- **Update interactive states.** Hover, active, focus rings, disabled states, selection highlights, and shadows must match the new palette (no leftover blue focus rings or harsh pure-black shadows on warm cream).
- **If the app supports both light and dark modes**, pair a matching light and dark palette from `palettes.json` rather than inverting blindly.

## Step 4: Verify contrast and hunt strays

1. Verify any custom or derived colors (hover states, badges, status text) with the contrast checker:
   ```bash
   python3 scripts/palette_tool.py contrast <fg-hex> <bg-hex>
   ```
   Body and muted text must reach **≥ 4.5:1**; buttons, icons, and large headings **≥ 3.0:1**.
2. Re-run `python3 scripts/palette_tool.py scan <project-dir>` to confirm no stray default blues, unstyled grays, or old hardcoded hexes were left behind.
3. Run the project's existing build or test command to confirm nothing broke.

Deliver a concise summary: palette applied, files updated, contrast status, and one quick tweak option if they want a bolder or softer feel.
