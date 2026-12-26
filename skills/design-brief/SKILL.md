---
name: design-brief
description: Turns vague visual requests into a concrete design brief (direction, colors, fonts, layout, states, imagery) and verifies the result. Use when creating a new website, landing page, app screen, slide deck, poster, or layout from scratch. Do not use to re-theme an existing app's colors only (use palette-swap).
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Design Brief

Most bad AI-made design comes from a vague request, not a weak model. Don't make the user design: offer choices they can react to, then turn their pick into exact specs.

## Step 1: Pin the basics

Fill these from context. Ask only for what you can't infer, in one message:

- **What and where:** medium, size, and theme mode (landing page, 16:9 slides, 1080×1350 social post, light/dark/both).
- **For whom:** audience, and the one thing it should make them do or feel.
- **Content:** real text, data, and images. If none exist yet, use `idea-shaper` first or write realistic draft copy — never lorem ipsum.
- **Must-haves:** existing brand colors, logo, fonts, or references the user likes.

## Step 2: Offer 3 directions and recommend one

Give 3 short, named directions that suit the audience. Each gets one line on its feel and one line on its colors and type. Recommend one:

> **A. Calm editorial** — spacious, serious, trustworthy. Off-white, ink black, one muted accent; serif heading with clean sans body.
> **B. Bold product** — confident, modern, punchy. High contrast, one saturated accent; heavy grotesque, large headings.
> **C. Warm and human** — friendly, approachable. Soft warm neutrals, earthy accent; rounded sans, generous corners.
> I'd pick **A**, because your audience is `<reason>`.

The user picks a letter, mixes them ("A with C's colors"), or says "you choose".

## Step 3: Turn the direction into specs

| Element | Spec rule |
|---|---|
| Palette | Background, surface, text, muted, 1 accent (+ accent text), border. Give exact hex values and roles. If `palette-swap` is installed, pull a WCAG-verified Japanese palette directly with `palette_tool.py list --for <domain>` or verify custom hexes via `palette_tool.py contrast <fg> <bg>` — never estimate contrast math in your head. |
| Typography | At most 2 font families (Google Fonts or system fonts). Type scale (e.g., 14 / 16 / 20 / 28 / 40 / 56). Body ≥ 16px on screen. |
| Layout & geometry | One grid (12-column web, 3×3 poster), one spacing unit (8px multiples), consistent border radius and elevation. |
| Hierarchy | One focal point per screen or slide. Obvious reading order: heading → key message → action. |
| States & a11y | Define hover, focus-visible ring, disabled, empty, loading, and error states. Mobile tap targets ≥ 44×44px; never convey meaning by color alone. |
| Imagery | One style only: photos, flat illustration, 3D, or icons. State the source. |
| Copy tone | 2–3 adjectives, plus the real headline written out. |

## Step 4: Write the brief as a prompt

Output the brief ready to paste into any coding agent or image tool:

```
Create <deliverable> for <audience>. Goal: <what they should do or feel>.

Direction: <name> — <one-line feel>.
Palette (<light/dark/both>): bg <hex>, surface <hex>, text <hex>, muted <hex>, accent <hex> (CTAs/links only), accent-text <hex>, border <hex>.
Type: headings <font> <weight>, body <font> <size>; scale <sizes>.
Layout: <grid>, <spacing unit>, radius <px>, generous whitespace; focal point is <element>.
States & a11y: visible focus ring, hover/disabled/empty/error states, ≥ 44px touch targets.
Imagery: <style and source>.
Content: <real copy, or {{placeholders}} for facts only the user has>.
Avoid: purple-blue gradients, identical card grids everywhere, centered body text, emoji as bullets, stock-photo clichés, >2 fonts.
Must work on: <mobile, desktop, print, projector>.
```

If building the deliverable yourself, follow the brief directly (and use `frontend-design` if available).

## Step 5: Check before you deliver

Fix anything that fails, then deliver:

- [ ] One clear focal point readable in 3 seconds
- [ ] At most 2 fonts and 1 accent color
- [ ] Text contrast ≥ 4.5:1 (verified, not guessed); visible focus states; ≥ 44px mobile tap targets
- [ ] Aligned to the grid and spacing unit; consistent corner radius
- [ ] Real content (no lorem ipsum); interactive, empty, and error states handled
- [ ] Works at target viewport (verify live UI in a browser or screenshot, never by guessing from code)
- [ ] At least one deliberate, distinctive choice — doesn't look like a default template

Tell the user in one line which direction you used and one quick tweak to try.

## Example

**User:** `make a landing page for my neighborhood bakery, make it look good`
**Picked direction:** **C. Warm and human**
**Brief output (abridged):**
- **Palette (light):** bg `#FBF6EE`, surface `#F2E9DB`, text `#2B2118`, muted `#66594B`, accent `#B5562B` (`4.51:1`), accent-text `#FFFDF9`, border `#DDD0BE`.
- **Type:** `Fraunces` 600 headings, `Inter` 17px body; 12-col grid, 8px unit, 10px radius.
- **Focal point:** hero photo of fresh loaves + `"Bread baked this morning, two streets from you."` + `"Order ahead"` CTA.
- **Placeholders:** `{{bakery name}}`, `{{3–5 best sellers with prices}}`, `{{address, hours, phone}}`.
