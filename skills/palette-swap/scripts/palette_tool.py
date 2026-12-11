#!/usr/bin/env python3
"""UX color inspector and Sanzo Wada-inspired palette helper for palette-swap.

Usage:
  python3 palette_tool.py scan [DIR]
  python3 palette_tool.py list [--mode light|dark] [--mood TAG] [--for DOMAIN]
  python3 palette_tool.py show PALETTE_ID [--format summary|css|tailwind|json|swift|flutter]
  python3 palette_tool.py contrast FG_HEX BG_HEX
  python3 palette_tool.py audit [PALETTE_ID | --all]
"""
import argparse
import collections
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
    ".xml", ".json", ".py", ".md",
}
IGNORE_FILES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "palettes.json"}

HEX_RE = re.compile(r"(?<![A-Za-z0-9_])#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})\b")
CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]*(?:color|bg|background|surface|text|fg|accent|primary|secondary|border|muted|theme)[a-zA-Z0-9_-]*)\s*:")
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


def load_palettes(path=PALETTES_PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)["palettes"]


def normalize_hex(value):
    s = value.strip()
    if s.startswith("#"):
        s = s[1:]
    if len(s) == 3 and all(c in "0123456789abcdefABCDEF" for c in s):
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or not all(c in "0123456789abcdefABCDEF" for c in s):
        raise ValueError(f"invalid hex color: {value!r}")
    return f"#{s.upper()}"


def hex_to_rgb(hex_color):
    h = normalize_hex(hex_color)[1:]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(hex_color):
    def channel(c):
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = hex_to_rgb(hex_color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg, bg):
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return (lighter + 0.05) / (darker + 0.05)


def audit_palette(palette):
    t = palette["tokens"]
    checks = [
        ("text on bg", t["text"], t["bg"], 4.5),
        ("text on surface", t["text"], t["surface"], 4.5),
        ("muted on bg", t["muted"], t["bg"], 4.5),
        ("muted on surface", t["muted"], t["surface"], 4.5),
        ("accent_text on accent", t["accent_text"], t["accent"], 4.5),
        ("accent on bg (UI)", t["accent"], t["bg"], 3.0),
        ("secondary on bg (UI)", t["secondary"], t["bg"], 3.0),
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


def iter_project_files(root):
    if os.path.isfile(root):
        yield root
        return
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
        for fn in sorted(filenames):
            if fn in IGNORE_FILES:
                continue
            ext = os.path.splitext(fn)[1].lower()
            if ext in SCAN_EXTS:
                yield os.path.join(dirpath, fn)


def scan_project(root):
    stacks = set()
    hex_counts = collections.Counter()
    tw_families = collections.Counter()
    tw_classes = collections.Counter()
    css_vars = set()
    files_scanned = 0
    files_with_colors = 0

    for path in iter_project_files(root):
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

        for m in CSS_VAR_RE.finditer(text):
            css_vars.add(m.group(1))
            stacks.add("CSS custom properties")

        for m in TW_COLOR_RE.finditer(text):
            family, shade = m.group(1), m.group(2)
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
        top_tw = ", ".join(f"{k} ({tw_families[k]})" for k in ("blue", "indigo", "violet", "purple") if k in tw_families)
        flags.append(f"Default Tailwind blue/indigo/purple classes: {top_tw}")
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
        "top_tailwind_families": tw_families.most_common(8),
        "css_vars_count": len(css_vars),
        "css_vars_sample": sorted(css_vars)[:10],
        "flags": flags,
    }


def format_palette(palette, fmt):
    t = palette["tokens"]
    if fmt == "json":
        return json.dumps(palette, indent=2)
    if fmt == "css":
        lines = [
            f"/* {palette['name']} ({palette['mode']}) — {palette['pigments']} */",
            ":root {",
            f"  --color-bg: {t['bg']};",
            f"  --color-surface: {t['surface']};",
            f"  --color-text: {t['text']};",
            f"  --color-muted: {t['muted']};",
            f"  --color-accent: {t['accent']};",
            f"  --color-accent-text: {t['accent_text']};",
            f"  --color-secondary: {t['secondary']};",
            f"  --color-border: {t['border']};",
            "}",
        ]
        return "\n".join(lines)
    if fmt == "tailwind":
        lines = [
            f"/* {palette['name']} ({palette['mode']}) — Tailwind v4 @theme */",
            "@theme {",
            f"  --color-bg: {t['bg']};",
            f"  --color-surface: {t['surface']};",
            f"  --color-ink: {t['text']};",
            f"  --color-muted: {t['muted']};",
            f"  --color-accent: {t['accent']};",
            f"  --color-accent-ink: {t['accent_text']};",
            f"  --color-secondary: {t['secondary']};",
            f"  --color-border: {t['border']};",
            "}",
        ]
        return "\n".join(lines)
    if fmt == "swift":
        lines = [f"// {palette['name']} ({palette['mode']}) — {palette['pigments']}", "enum AppPalette {"]
        for k, v in t.items():
            r, g, b = hex_to_rgb(v)
            camel = re.sub(r"_([a-z])", lambda m: m.group(1).upper(), k)
            lines.append(f"    static let {camel} = Color(red: {r/255:.4f}, green: {g/255:.4f}, blue: {b/255:.4f}) // {v}")
        lines.append("}")
        return "\n".join(lines)
    if fmt == "flutter":
        lines = [f"// {palette['name']} ({palette['mode']}) — {palette['pigments']}", "class AppPalette {"]
        for k, v in t.items():
            camel = re.sub(r"_([a-z])", lambda m: m.group(1).upper(), k)
            lines.append(f"  static const {camel} = Color(0xFF{v[1:]});")
        lines.append("}")
        return "\n".join(lines)

    # default: summary
    lines = [
        f"{palette['name']} [{palette['id']}] ({palette['mode']})",
        f"Pigments: {palette['pigments']}",
        f"Mood: {', '.join(palette['mood'])} | Best for: {', '.join(palette['best_for'])}",
        "Tokens:",
    ]
    for k, v in t.items():
        lines.append(f"  {k:<12} {v}")
    return "\n".join(lines)


def cmd_scan(args):
    if not os.path.exists(args.path):
        print(f"error: path not found: {args.path}", file=sys.stderr)
        return 2
    report = scan_project(args.path)
    print(f"Scanned {report['files_scanned']} files ({report['files_with_colors']} with colors)")
    print(f"Stacks: {', '.join(report['stacks']) if report['stacks'] else 'none detected'}")
    print(f"Unique hex colors: {report['unique_hex_count']} | CSS color vars: {report['css_vars_count']}")
    if report["top_hex"]:
        top = ", ".join(f"{h} ({c})" for h, c in report["top_hex"])
        print(f"Top hex: {top}")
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
        print(
            f"{p['id']:<22} [{p['mode']:<5}] {p['name']:<24} "
            f"bg:{t['bg']} text:{t['text']} accent:{t['accent']} sec:{t['secondary']}"
        )
    return 0


def cmd_show(args):
    palettes = {p["id"]: p for p in load_palettes()}
    if args.palette_id not in palettes:
        print(f"error: unknown palette '{args.palette_id}'", file=sys.stderr)
        return 2
    p = palettes[args.palette_id]
    print(format_palette(p, args.format))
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


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s_scan = sub.add_parser("scan", help="Inspect a project's current colors and styling stack")
    s_scan.add_argument("path", nargs="?", default=".", help="project directory or file (default: .)")
    s_scan.set_defaults(func=cmd_scan)

    s_list = sub.add_parser("list", help="List available Japanese color-book palettes")
    s_list.add_argument("--mode", choices=["light", "dark"], help="filter by light or dark mode")
    s_list.add_argument("--mood", help="filter by mood tag (e.g. warm, calm, editorial, bold)")
    s_list.add_argument("--for", dest="domain", help="filter by app type (e.g. saas, portfolio, food)")
    s_list.set_defaults(func=cmd_list)

    s_show = sub.add_parser("show", help="Print a palette's tokens in a target format")
    s_show.add_argument("palette_id", help="palette id from 'list'")
    s_show.add_argument("--format", default="summary", choices=["summary", "css", "tailwind", "json", "swift", "flutter"])
    s_show.set_defaults(func=cmd_show)

    s_con = sub.add_parser("contrast", help="Check WCAG contrast ratio between two hex colors")
    s_con.add_argument("fg", help="foreground hex color")
    s_con.add_argument("bg", help="background hex color")
    s_con.set_defaults(func=cmd_contrast)

    s_aud = sub.add_parser("audit", help="Audit palette contrast against WCAG AA")
    s_aud.add_argument("palette_id", nargs="?", help="palette id to audit")
    s_aud.add_argument("--all", action="store_true", help="audit every palette in palettes.json")
    s_aud.set_defaults(func=cmd_audit)

    args = p.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
