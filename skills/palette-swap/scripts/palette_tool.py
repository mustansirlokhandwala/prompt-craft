#!/usr/bin/env python3
"""UX color inspector and Sanzo Wada-inspired palette helper for palette-swap.

Usage:
  python3 palette_tool.py scan [DIR] [--include-ext .py,.md]
  python3 palette_tool.py list [--mode light|dark] [--mood TAG] [--for DOMAIN] [--swatches]
  python3 palette_tool.py show PALETTE_ID [--format summary|css|css-dual|tailwind|tailwind-v3|shadcn|json|swift|flutter] [--swatches]
  python3 palette_tool.py contrast FG_HEX BG_HEX
  python3 palette_tool.py audit [PALETTE_ID | --all]
  python3 palette_tool.py preview [PALETTE_ID] [--output FILE]
"""
import argparse
import collections
import colorsys
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PALETTES_PATH = os.path.join(HERE, "..", "palettes.json")

IGNORE_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt", ".svelte-kit",
    ".venv", "venv", "__pycache__", ".cache", "coverage", "Pods", ".build",
    "target", "out", "vendor",
}
SCAN_EXTS = {
    ".css", ".scss", ".sass", ".less", ".html", ".htm", ".js", ".jsx",
    ".ts", ".tsx", ".vue", ".svelte", ".astro", ".swift", ".dart", ".kt",
    ".xml", ".json",
}
IGNORE_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "palettes.json"}

HEX_RE = re.compile(r"(?<![A-Za-z0-9_])#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")
CSS_FUNC_RE = re.compile(r"\b(rgba?|hsla?|oklch)\(\s*([^)]+)\)", re.IGNORECASE)
CSS_VAR_RE = re.compile(
    r"(--[a-zA-Z0-9_-]*(?:color|bg|background|foreground|surface|text|fg|accent|primary|secondary|border|muted|card|popover|ring|theme)[a-zA-Z0-9_-]*)\s*:\s*([^;\n}]+)"
)
SHADCN_VAR_RE = re.compile(
    r"--(?:background|foreground|primary|secondary|muted|accent|card|border)\s*:\s*(\d+(?:\.\d+)?)\s+(\d+(?:\.\d+)?)%\s+(\d+(?:\.\d+)?)%"
)
TW_COLOR_RE = re.compile(
    r"\b(?:bg|text|border|ring|from|via|to|fill|stroke)-"
    r"(slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)"
    r"-(\d{2,3})\b"
)

# Common default "AI / vibe-coded" hexes (Tailwind blue/indigo/slate, Bootstrap blue)
AI_DEFAULT_HEXES = {
    "#3B82F6", "#2563EB", "#1D4ED8", "#6366F1", "#4F46E5", "#7C3AED",
    "#8B5CF6", "#0D6EFD", "#007BFF", "#64748B", "#94A3B8", "#9CA3AF",
}

# Default shadcn/ui slate/blue HSL triplets (hue in blue/slate band)
SHADCN_DEFAULT_HUES = {(222.2, 47.4, 11.2), (221.2, 83.2, 53.3), (217.2, 91.2, 59.8)}

# Base semantic status seeds per mode (tuned to pass WCAG AA on bg + surface)
STATUS_SEEDS = {
    "light": {"success": "#1F6342", "warning": "#8A4F00", "error": "#A8241C"},
    "dark": {"success": "#6ED4A0", "warning": "#F2BD57", "error": "#F48A82"},
}


def load_palettes(path=PALETTES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["palettes"]


def normalize_hex(value):
    s = value.strip()
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3 and all(c in "0123456789abcdefABCDEF" for c in s):
        s = "".join(c * 2 for c in s)
    elif len(s) == 8 and all(c in "0123456789abcdefABCDEF" for c in s):
        s = s[:6]
    if len(s) != 6 or not all(c in "0123456789abcdefABCDEF" for c in s):
        raise ValueError(f"invalid hex color: {value!r}")
    return f"#{s.upper()}"


def hex_to_rgb(hex_color):
    h = normalize_hex(hex_color)[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r, g, b):
    clamp = lambda x: max(0, min(255, int(round(x))))
    return f"#{clamp(r):02X}{clamp(g):02X}{clamp(b):02X}"


def hex_to_hsl_triplet(hex_color):
    r, g, b = (c / 255.0 for c in hex_to_rgb(hex_color))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return f"{round(h * 360, 1):g} {round(s * 100, 1):g}% {round(l * 100, 1):g}%"


def blend_hex(hex_a, hex_b, weight_b):
    r1, g1, b1 = hex_to_rgb(hex_a)
    r2, g2, b2 = hex_to_rgb(hex_b)
    w = max(0.0, min(1.0, weight_b))
    return rgb_to_hex(r1 + (r2 - r1) * w, g1 + (g2 - g1) * w, b1 + (b2 - b1) * w)


def relative_luminance(hex_color):
    def channel(c):
        s = c / 255.0
        # WCAG 2.1 / IEC 61966-2-1 linearization threshold
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg, bg):
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def derive_tokens(palette):
    """Derive deterministic WCAG-checked interactive and semantic status tokens."""
    t = palette["tokens"]
    mode = palette["mode"]
    target_blend = "#000000" if mode == "light" else "#FFFFFF"

    accent_hover = t["accent"]
    for step in (0.14, 0.10, 0.07, 0.20):
        candidate = blend_hex(t["accent"], target_blend, step)
        if contrast_ratio(t["accent_text"], candidate) >= 4.5 and contrast_ratio(candidate, t["bg"]) >= 3.0:
            accent_hover = candidate
            break

    derived = {
        "accent_hover": accent_hover,
        "focus_ring": t["accent"],
    }
    for name, seed in STATUS_SEEDS[mode].items():
        color = seed
        for step in (0.0, 0.08, 0.16, 0.24, 0.32):
            candidate = blend_hex(seed, target_blend, step) if step else seed
            if contrast_ratio(candidate, t["bg"]) >= 4.5 and contrast_ratio(candidate, t["surface"]) >= 4.5:
                color = candidate
                break
        derived[name] = color
    return derived


def audit_palette(palette):
    t = palette["tokens"]
    d = derive_tokens(palette)
    checks = [
        ("text on bg", t["text"], t["bg"], 4.5),
        ("text on surface", t["text"], t["surface"], 4.5),
        ("muted on bg", t["muted"], t["bg"], 4.5),
        ("muted on surface", t["muted"], t["surface"], 4.5),
        ("accent_text on accent", t["accent_text"], t["accent"], 4.5),
        ("accent_text on hover", t["accent_text"], d["accent_hover"], 4.5),
        ("accent on bg (UI)", t["accent"], t["bg"], 3.0),
        ("secondary on bg (UI)", t["secondary"], t["bg"], 3.0),
        ("success on surface", d["success"], t["surface"], 4.5),
        ("warning on surface", d["warning"], t["surface"], 4.5),
        ("error on surface", d["error"], t["surface"], 4.5),
    ]
    results = []
    for label, fg, bg, minimum in checks:
        ratio = contrast_ratio(fg, bg)
        results.append({
            "label": label,
            "fg": fg,
            "bg": bg,
            "ratio": round(ratio, 2),
            "min": minimum,
            "ok": ratio >= minimum,
        })
    return results


def ansi_swatch(hex_color):
    r, g, b = hex_to_rgb(hex_color)
    return f"\033[48;2;{r};{g};{b}m  \033[0m"


def iter_project_files(root, extra_exts=()):
    exts = set(SCAN_EXTS) | {e if e.startswith(".") else f".{e}" for e in extra_exts if e}
    if os.path.isfile(root):
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
        for fn in sorted(filenames):
            if fn in IGNORE_FILES:
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext in exts:
                yield os.path.join(dirpath, fn)


def scan_project(root, extra_exts=()):
    stacks = set()
    hex_counts = collections.Counter()
    func_counts = collections.Counter()
    tw_families = collections.Counter()
    tw_classes = collections.Counter()
    css_vars = set()
    shadcn_default_hits = 0
    files_scanned = 0
    files_with_colors = 0

    for path in iter_project_files(root, extra_exts=extra_exts):
        files_scanned += 1
        ext = os.path.splitext(path)[1].lower()
        base = os.path.basename(path)
        try:
            with open(path, encoding="utf-8", errors="replace") as f:
                text = f.read()
        except OSError:
            continue

        if base.startswith("tailwind.config") or "@theme" in text or "@tailwind" in text:
            stacks.add("Tailwind CSS")
        if ext in (".scss", ".sass"):
            stacks.add("SCSS/Sass")
        if ext == ".swift" and ("SwiftUI" in text or "Color(" in text):
            stacks.add("SwiftUI")
        if ext == ".dart" and ("ThemeData" in text or "ColorScheme" in text or "Color(0x" in text):
            stacks.add("Flutter")
        if ext in (".css", ".html") and ":root" in text:
            stacks.add("CSS custom properties")

        found_here = False
        for m in HEX_RE.finditer(text):
            try:
                norm = normalize_hex(m.group(1))
            except ValueError:
                continue
            hex_counts[norm] += 1
            found_here = True

        for m in CSS_FUNC_RE.finditer(text):
            kind = m.group(1).lower()
            func_counts[kind] += 1
            found_here = True

        for m in CSS_VAR_RE.finditer(text):
            css_vars.add(m.group(1))
            stacks.add("CSS custom properties")

        for m in SHADCN_VAR_RE.finditer(text):
            stacks.add("shadcn/ui")
            found_here = True
            triplet = (float(m.group(1)), float(m.group(2)), float(m.group(3)))
            if triplet in SHADCN_DEFAULT_HUES:
                shadcn_default_hits += 1

        for m in TW_COLOR_RE.finditer(text):
            family = m.group(1)
            tw_families[family] += 1
            tw_classes[m.group(0)] += 1
            stacks.add("Tailwind CSS")
            found_here = True

        if found_here:
            files_with_colors += 1

    flags = []
    default_hex_hits = [h for h in hex_counts if h in AI_DEFAULT_HEXES]
    if default_hex_hits:
        flags.append(f"Generic default AI/framework blues or grays found: {', '.join(default_hex_hits[:6])}")
    if any(f in tw_families for f in ("blue", "indigo", "violet", "purple")):
        top_tw = ", ".join(
            f"{k} ({tw_families[k]})" for k in ("blue", "indigo", "violet", "purple") if k in tw_families
        )
        flags.append(f"Default Tailwind blue/indigo/purple classes: {top_tw}")
    if shadcn_default_hits:
        flags.append(f"Default shadcn/ui slate/blue HSL tokens detected ({shadcn_default_hits} matches)")
    if len(hex_counts) > 12 and not css_vars:
        flags.append(f"{len(hex_counts)} hardcoded hex colors with no CSS color tokens detected")
    if not stacks and files_with_colors:
        stacks.add("Plain CSS/HTML or inline styles")

    return {
        "files_scanned": files_scanned,
        "files_with_colors": files_with_colors,
        "stacks": sorted(stacks),
        "top_hex": hex_counts.most_common(12),
        "unique_hex_count": len(hex_counts),
        "css_color_funcs": dict(func_counts),
        "top_tailwind_families": tw_families.most_common(8),
        "css_vars_count": len(css_vars),
        "css_vars_sample": sorted(css_vars)[:10],
        "flags": flags,
    }


def _css_vars_lines(palette, indent="  "):
    t = palette["tokens"]
    d = derive_tokens(palette)
    return [
        f"{indent}--color-bg: {t['bg']};",
        f"{indent}--color-surface: {t['surface']};",
        f"{indent}--color-text: {t['text']};",
        f"{indent}--color-muted: {t['muted']};",
        f"{indent}--color-accent: {t['accent']};",
        f"{indent}--color-accent-hover: {d['accent_hover']};",
        f"{indent}--color-accent-text: {t['accent_text']};",
        f"{indent}--color-secondary: {t['secondary']};",
        f"{indent}--color-border: {t['border']};",
        f"{indent}--color-focus-ring: {d['focus_ring']};",
        f"{indent}--color-success: {d['success']};",
        f"{indent}--color-warning: {d['warning']};",
        f"{indent}--color-error: {d['error']};",
    ]


def _shadcn_block(palette, selector=":root"):
    t = palette["tokens"]
    d = derive_tokens(palette)
    return "\n".join([
        f"{selector} {{ /* {palette['name']} ({palette['mode']}) */",
        f"  --background: {hex_to_hsl_triplet(t['bg'])};",
        f"  --foreground: {hex_to_hsl_triplet(t['text'])};",
        f"  --card: {hex_to_hsl_triplet(t['surface'])};",
        f"  --card-foreground: {hex_to_hsl_triplet(t['text'])};",
        f"  --popover: {hex_to_hsl_triplet(t['surface'])};",
        f"  --popover-foreground: {hex_to_hsl_triplet(t['text'])};",
        f"  --primary: {hex_to_hsl_triplet(t['accent'])};",
        f"  --primary-foreground: {hex_to_hsl_triplet(t['accent_text'])};",
        f"  --secondary: {hex_to_hsl_triplet(t['secondary'])};",
        f"  --secondary-foreground: {hex_to_hsl_triplet(t['accent_text'])};",
        f"  --muted: {hex_to_hsl_triplet(t['surface'])};",
        f"  --muted-foreground: {hex_to_hsl_triplet(t['muted'])};",
        f"  --accent: {hex_to_hsl_triplet(t['surface'])};",
        f"  --accent-foreground: {hex_to_hsl_triplet(t['text'])};",
        f"  --destructive: {hex_to_hsl_triplet(d['error'])};",
        f"  --destructive-foreground: {hex_to_hsl_triplet(t['accent_text'])};",
        f"  --border: {hex_to_hsl_triplet(t['border'])};",
        f"  --input: {hex_to_hsl_triplet(t['border'])};",
        f"  --ring: {hex_to_hsl_triplet(d['focus_ring'])};",
        "}",
    ])


def _resolve_pair(palette, palettes_by_id):
    pair = palettes_by_id.get(palette.get("pair_id")) if palettes_by_id else None
    if palette["mode"] == "light":
        return palette, pair
    return pair, palette


def format_palette(palette, fmt, palettes_by_id=None, swatches=False):
    t = palette["tokens"]
    d = derive_tokens(palette)
    all_tokens = {**t, **d}

    if fmt == "json":
        out = dict(palette)
        out["derived"] = d
        return json.dumps(out, indent=2)

    if fmt == "css":
        lines = [
            f"/* {palette['name']} ({palette['mode']}) — {palette['pigments']} */",
            ":root {",
            *_css_vars_lines(palette),
            "}",
        ]
        return "\n".join(lines)

    if fmt == "css-dual":
        light_p, dark_p = _resolve_pair(palette, palettes_by_id or {})
        blocks = []
        if light_p:
            blocks.append(
                "\n".join([
                    f"/* Light: {light_p['name']} ({light_p['id']}) */",
                    ":root {",
                    *_css_vars_lines(light_p),
                    "}",
                ])
            )
        if dark_p:
            blocks.append(
                "\n".join([
                    f"/* Dark: {dark_p['name']} ({dark_p['id']}) */",
                    "@media (prefers-color-scheme: dark) {",
                    "  :root:not([data-theme='light']) {",
                    *_css_vars_lines(dark_p, indent="    "),
                    "  }",
                    "}",
                    "[data-theme='dark'] {",
                    *_css_vars_lines(dark_p),
                    "}",
                ])
            )
        return "\n\n".join(blocks)

    if fmt == "tailwind":
        lines = [
            f"/* {palette['name']} ({palette['mode']}) — Tailwind v4 @theme */",
            "@theme {",
            *_css_vars_lines(palette),
            "}",
        ]
        return "\n".join(lines)

    if fmt == "tailwind-v3":
        entries = ",\n".join(
            f"        '{k.replace('_', '-')}': '{v}'" for k, v in all_tokens.items()
        )
        return (
            f"// {palette['name']} ({palette['mode']}) — Tailwind v3 tailwind.config.js\n"
            "module.exports = {\n"
            "  theme: {\n"
            "    extend: {\n"
            "      colors: {\n"
            f"{entries}\n"
            "      },\n"
            "    },\n"
            "  },\n"
            "};"
        )

    if fmt == "shadcn":
        light_p, dark_p = _resolve_pair(palette, palettes_by_id or {})
        blocks = []
        if light_p:
            blocks.append(_shadcn_block(light_p, ":root"))
        if dark_p:
            blocks.append(_shadcn_block(dark_p, ".dark"))
        return "\n\n".join(blocks)

    if fmt == "swift":
        lines = [f"// {palette['name']} ({palette['mode']}) — {palette['pigments']}", "enum AppPalette {"]
        for k, v in all_tokens.items():
            r, g, b = hex_to_rgb(v)
            camel = re.sub(r"_([a-z])", lambda m: m.group(1).upper(), k)
            lines.append(
                f"    static let {camel} = Color(red: {r/255:.4f}, green: {g/255:.4f}, blue: {b/255:.4f}) // {v}"
            )
        lines.append("}")
        return "\n".join(lines)

    if fmt == "flutter":
        lines = [f"// {palette['name']} ({palette['mode']}) — {palette['pigments']}", "class AppPalette {"]
        for k, v in all_tokens.items():
            camel = re.sub(r"_([a-z])", lambda m: m.group(1).upper(), k)
            lines.append(f"  static const {camel} = Color(0xFF{v[1:]});")
        lines.append("}")
        return "\n".join(lines)

    # default: summary
    pair_str = f" | Pair: {palette['pair_id']}" if palette.get("pair_id") else ""
    lines = [
        f"{palette['name']} [{palette['id']}] ({palette['mode']}){pair_str}",
        f"Pigments: {palette['pigments']}",
        f"Mood: {', '.join(palette['mood'])} | Best for: {', '.join(palette['best_for'])}",
        "Tokens:",
    ]
    for k, v in all_tokens.items():
        sw = f"{ansi_swatch(v)} " if swatches else ""
        lines.append(f"  {sw}{k:<13} {v}")
    return "\n".join(lines)


def render_preview_html(palettes):
    cards = []
    for p in palettes:
        t = p["tokens"]
        d = derive_tokens(p)
        lowest = min(r["ratio"] for r in audit_palette(p))
        swatches_html = "".join(
            f'<div class="sw" style="background:{val}" title="{role}: {val}"><span>{role}</span><code>{val}</code></div>'
            for role, val in [
                ("bg", t["bg"]),
                ("surface", t["surface"]),
                ("text", t["text"]),
                ("muted", t["muted"]),
                ("accent", t["accent"]),
                ("secondary", t["secondary"]),
            ]
        )
        cards.append(
            f'<article class="card" style="background:{t["bg"]};color:{t["text"]};border-color:{t["border"]}">'
            f'<div class="head"><strong>{html.escape(p["name"])}</strong>'
            f'<span class="badge" style="background:{t["surface"]};color:{t["muted"]};border-color:{t["border"]}">'
            f'{html.escape(p["mode"])} · min {lowest:.2f}:1</span></div>'
            f'<p style="color:{t["muted"]}">{html.escape(p["pigments"])}</p>'
            f'<div class="panel" style="background:{t["surface"]};border-color:{t["border"]}">'
            f'<button style="background:{t["accent"]};color:{t["accent_text"]}">Primary CTA</button>'
            f'<span class="tag" style="color:{t["secondary"]}">Secondary</span>'
            f'<span class="tag" style="color:{d["success"]}">OK</span>'
            f'<span class="tag" style="color:{d["error"]}">Error</span></div>'
            f'<div class="swatches">{swatches_html}</div>'
            f"</article>"
        )
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>palette-swap — Sanzo Wada Color Book Preview</title>"
        "<style>"
        "body{font-family:system-ui,-apple-system,sans-serif;margin:0;padding:24px;background:#f4f3ef;color:#1d1c1a}"
        "h1{margin:0 0 8px}p.lead{margin:0 0 24px;color:#555}"
        ".grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:18px}"
        ".card{border:1px solid;border-radius:12px;padding:16px;display:flex;flex-direction:column;gap:10px}"
        ".head{display:flex;justify-content:space-between;align-items:center;gap:8px}"
        ".badge{font-size:12px;padding:2px 8px;border-radius:999px;border:1px solid}"
        ".panel{border:1px solid;border-radius:8px;padding:10px;display:flex;align-items:center;gap:10px}"
        ".panel button{border:0;border-radius:6px;padding:6px 12px;font-weight:600;cursor:pointer}"
        ".tag{font-size:12px;font-weight:600}"
        ".swatches{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}"
        ".sw{border-radius:6px;padding:8px 6px;font-size:11px;display:flex;flex-direction:column;gap:2px;"
        "box-shadow:inset 0 0 0 1px rgba(128,128,128,.25)}"
        ".sw span,.sw code{background:rgba(255,255,255,.85);color:#111;padding:1px 4px;border-radius:3px;width:fit-content}"
        "</style></head><body>"
        "<h1>palette-swap — Japanese Color-Book Palettes</h1>"
        f"<p class='lead'>{len(palettes)} WCAG AA-verified palettes inspired by Sanzo Wada's Haishoku Sokan.</p>"
        f"<div class='grid'>{''.join(cards)}</div></body></html>"
    )


def cmd_scan(args):
    if not os.path.exists(args.path):
        print(f"error: path not found: {args.path}", file=sys.stderr)
        return 2
    extra = [e.strip() for e in args.include_ext.split(",") if e.strip()] if args.include_ext else []
    report = scan_project(args.path, extra_exts=extra)
    print(f"Scanned {report['files_scanned']} files ({report['files_with_colors']} with colors)")
    print(f"Stacks: {', '.join(report['stacks']) if report['stacks'] else 'none detected'}")
    print(f"Unique hex colors: {report['unique_hex_count']} | CSS color vars: {report['css_vars_count']}")
    if report["top_hex"]:
        top = ", ".join(f"{h} ({c})" for h, c in report["top_hex"])
        print(f"Top hex: {top}")
    if report["css_color_funcs"]:
        funcs = ", ".join(f"{k} ({v})" for k, v in sorted(report["css_color_funcs"].items()))
        print(f"CSS color functions: {funcs}")
    if report["top_tailwind_families"]:
        tw = ", ".join(f"{f} ({c})" for f, c in report["top_tailwind_families"])
        print(f"Tailwind families: {tw}")
    if report["css_vars_sample"]:
        print(f"CSS vars sample: {', '.join(report['css_vars_sample'])}")
    if report["flags"]:
        print("UX flags:")
        for flag in report["flags"]:
            print(f"  - {flag}")
    else:
        print("UX flags: none obvious")
    return 0


def cmd_list(args):
    palettes = load_palettes()
    matches = []
    for p in palettes:
        if args.mode and p["mode"] != args.mode:
            continue
        if args.mood and args.mood.lower() not in [m.lower() for m in p["mood"]]:
            continue
        if args.domain and args.domain.lower() not in [d.lower() for d in p["best_for"]]:
            continue
        matches.append(p)
    if not matches:
        print("No palettes matched those filters.", file=sys.stderr)
        return 1
    for p in matches:
        t = p["tokens"]
        sw = (
            f"{ansi_swatch(t['bg'])}{ansi_swatch(t['surface'])}"
            f"{ansi_swatch(t['accent'])}{ansi_swatch(t['secondary'])} "
            if args.swatches
            else ""
        )
        print(
            f"{sw}{p['id']:<22} [{p['mode']:<5}] {p['name']:<24} "
            f"bg:{t['bg']} text:{t['text']} accent:{t['accent']} sec:{t['secondary']}"
        )
    return 0


def cmd_show(args):
    palettes = {p["id"]: p for p in load_palettes()}
    if args.palette_id not in palettes:
        print(f"error: unknown palette '{args.palette_id}'", file=sys.stderr)
        return 2
    p = palettes[args.palette_id]
    print(format_palette(p, args.format, palettes_by_id=palettes, swatches=args.swatches))
    if args.format == "summary":
        print("Contrast audit:")
        for r in audit_palette(p):
            mark = "PASS" if r["ok"] else "FAIL"
            print(f"  [{mark}] {r['label']:<22} {r['ratio']:>5.2f}:1 (min {r['min']}:1)")
    return 0


def cmd_contrast(args):
    try:
        fg = normalize_hex(args.fg)
        bg = normalize_hex(args.bg)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    ratio = contrast_ratio(fg, bg)
    aa_text = "PASS" if ratio >= 4.5 else "FAIL"
    aa_ui = "PASS" if ratio >= 3.0 else "FAIL"
    aaa = "PASS" if ratio >= 7.0 else "FAIL"
    print(f"{fg} on {bg} -> {ratio:.2f}:1 | AA text (4.5): {aa_text} | AA UI/large (3.0): {aa_ui} | AAA (7.0): {aaa}")
    return 0 if ratio >= 4.5 else 1


def cmd_audit(args):
    palettes = load_palettes()
    if args.all:
        targets = palettes
    elif args.palette_id:
        by_id = {p["id"]: p for p in palettes}
        if args.palette_id not in by_id:
            print(f"error: unknown palette '{args.palette_id}'", file=sys.stderr)
            return 2
        targets = [by_id[args.palette_id]]
    else:
        print("error: pass a palette_id or --all", file=sys.stderr)
        return 2

    failures = 0
    for p in targets:
        results = audit_palette(p)
        bad = [r for r in results if not r["ok"]]
        if bad:
            failures += len(bad)
            print(f"FAIL {p['id']}:")
            for r in bad:
                print(f"  - {r['label']}: {r['ratio']:.2f}:1 (need {r['min']}:1)")
        else:
            lowest = min(r["ratio"] for r in results)
            print(f"PASS {p['id']:<22} (lowest check: {lowest:.2f}:1)")
    return 1 if failures else 0


def cmd_preview(args):
    palettes = load_palettes()
    if args.palette_id:
        by_id = {p["id"]: p for p in palettes}
        if args.palette_id not in by_id:
            print(f"error: unknown palette '{args.palette_id}'", file=sys.stderr)
            return 2
        targets = [by_id[args.palette_id]]
    else:
        targets = palettes

    html_doc = render_preview_html(targets)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(html_doc)
        print(f"Wrote preview ({len(targets)} palette(s)) to {args.output}")
    else:
        print(html_doc)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s_scan = sub.add_parser("scan", help="Inspect a project's current colors and styling stack")
    s_scan.add_argument("path", nargs="?", default=".", help="project directory or file (default: .)")
    s_scan.add_argument("--include-ext", default="", help="comma-separated extra extensions to scan (e.g. .py,.md)")
    s_scan.set_defaults(func=cmd_scan)

    s_list = sub.add_parser("list", help="List available Japanese color-book palettes")
    s_list.add_argument("--mode", choices=["light", "dark"], help="filter by light or dark mode")
    s_list.add_argument("--mood", help="filter by mood tag (e.g. warm, calm, editorial, bold)")
    s_list.add_argument("--for", dest="domain", help="filter by app type (e.g. saas, portfolio, food)")
    s_list.add_argument("--swatches", action="store_true", help="render ANSI truecolor swatches in terminal")
    s_list.set_defaults(func=cmd_list)

    s_show = sub.add_parser("show", help="Print a palette's tokens in a target format")
    s_show.add_argument("palette_id", help="palette id from 'list'")
    s_show.add_argument(
        "--format",
        default="summary",
        choices=["summary", "css", "css-dual", "tailwind", "tailwind-v3", "shadcn", "json", "swift", "flutter"],
    )
    s_show.add_argument("--swatches", action="store_true", help="render ANSI truecolor swatches in summary")
    s_show.set_defaults(func=cmd_show)

    s_con = sub.add_parser("contrast", help="Check WCAG contrast ratio between two hex colors")
    s_con.add_argument("fg", help="foreground hex color")
    s_con.add_argument("bg", help="background hex color")
    s_con.set_defaults(func=cmd_contrast)

    s_aud = sub.add_parser("audit", help="Audit palette contrast against WCAG AA")
    s_aud.add_argument("palette_id", nargs="?", help="palette id to audit")
    s_aud.add_argument("--all", action="store_true", help="audit every palette in palettes.json")
    s_aud.set_defaults(func=cmd_audit)

    s_pre = sub.add_parser("preview", help="Generate a standalone HTML swatch gallery")
    s_pre.add_argument("palette_id", nargs="?", help="optional single palette id")
    s_pre.add_argument("--output", help="write HTML to a file instead of stdout")
    s_pre.set_defaults(func=cmd_preview)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
