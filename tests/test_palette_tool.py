import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "skills", "palette-swap", "scripts"))

import palette_tool  # noqa: E402


class PaletteLibraryTest(unittest.TestCase):
    """Every bundled Japanese color-book palette must be complete, paired, and WCAG AA accessible."""

    def test_all_palettes_have_unique_ids_pairs_and_required_tokens(self):
        palettes = palette_tool.load_palettes()
        self.assertGreaterEqual(len(palettes), 18)
        by_id = {p["id"]: p for p in palettes}
        self.assertEqual(len(by_id), len(palettes), "palette IDs must be unique")
        required = {"bg", "surface", "text", "muted", "accent", "accent_text", "secondary", "border"}
        for p in palettes:
            with self.subTest(palette=p["id"]):
                self.assertIn(p["mode"], ("light", "dark"))
                self.assertTrue(p["mood"])
                self.assertTrue(p["best_for"])
                self.assertIn(p.get("pair_id"), by_id, f"{p['id']} must reference a valid pair_id")
                pair = by_id[p["pair_id"]]
                self.assertNotEqual(pair["mode"], p["mode"], f"{p['id']} must pair with opposite mode")
                self.assertEqual(set(p["tokens"].keys()), required)
                for role, hex_val in p["tokens"].items():
                    self.assertRegex(hex_val, r"^#[0-9A-F]{6}$", f"{p['id']}.{role}")

    def test_all_palettes_and_derived_tokens_pass_wcag_aa_contrast(self):
        for p in palette_tool.load_palettes():
            with self.subTest(palette=p["id"]):
                derived = palette_tool.derive_tokens(p)
                self.assertEqual(set(derived.keys()), {"accent_hover", "focus_ring", "success", "warning", "error"})
                self.assertNotEqual(derived["accent_hover"], p["tokens"]["accent"])
                for check in palette_tool.audit_palette(p):
                    self.assertTrue(
                        check["ok"],
                        f"{p['id']} failed {check['label']}: {check['ratio']}:1 < {check['min']}:1",
                    )


class ContrastMathTest(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self):
        self.assertAlmostEqual(palette_tool.contrast_ratio("#000000", "#FFFFFF"), 21.0, places=2)

    def test_shorthand_alpha_hex_and_identical_colors(self):
        self.assertAlmostEqual(palette_tool.contrast_ratio("#fff", "#FFFFFF"), 1.0, places=2)
        self.assertEqual(palette_tool.normalize_hex("abc"), "#AABBCC")
        self.assertEqual(palette_tool.normalize_hex("#1F1D1ACC"), "#1F1D1A")

    def test_hex_to_hsl_triplet(self):
        self.assertEqual(palette_tool.hex_to_hsl_triplet("#FFFFFF"), "0 0% 100%")
        self.assertEqual(palette_tool.hex_to_hsl_triplet("#000000"), "0 0% 0%")

    def test_invalid_hex_raises(self):
        for bad in ("#12", "#GGGGGG", "blue", ""):
            with self.subTest(value=bad):
                with self.assertRaises(ValueError):
                    palette_tool.normalize_hex(bad)


class ScannerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)

    def write(self, rel, content):
        path = os.path.join(self.tmp, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_scans_tailwind_and_flags_ai_defaults(self):
        self.write(
            "src/App.tsx",
            '<div className="bg-blue-500 text-slate-600 from-indigo-500" style={{color: "#3b82f6"}} />',
        )
        # Ignored directory and default-excluded docs/python must not pollute counts
        self.write("node_modules/pkg/index.css", "body { color: #123456; }")
        self.write("README.md", "Example: bg-blue-500 #3B82F6")
        self.write("scripts/tool.py", "BLUE = '#3B82F6'")

        report = palette_tool.scan_project(self.tmp)
        self.assertEqual(report["files_scanned"], 1)
        self.assertIn("Tailwind CSS", report["stacks"])
        self.assertEqual(report["top_hex"], [("#3B82F6", 1)])
        self.assertTrue(any("blue/indigo/purple" in f for f in report["flags"]))
        self.assertTrue(any("#3B82F6" in f for f in report["flags"]))

    def test_include_ext_allows_scanning_python_when_requested(self):
        self.write("app.py", "ACCENT = '#3B82F6'")
        self.assertEqual(palette_tool.scan_project(self.tmp)["files_scanned"], 0)
        report = palette_tool.scan_project(self.tmp, extra_exts=[".py"])
        self.assertEqual(report["files_scanned"], 1)
        self.assertEqual(report["top_hex"], [("#3B82F6", 1)])

    def test_detects_modern_css_functions_and_shadcn_defaults(self):
        self.write(
            "globals.css",
            ":root {\n"
            "  --background: 0 0% 100%;\n"
            "  --primary: 222.2 47.4% 11.2%;\n"
            "  --ring: oklch(0.62 0.21 255);\n"
            "  color: rgba(59, 130, 246, 0.9);\n"
            "}\n",
        )
        report = palette_tool.scan_project(self.tmp)
        self.assertIn("shadcn/ui", report["stacks"])
        self.assertEqual(report["css_color_funcs"].get("oklch"), 1)
        self.assertEqual(report["css_color_funcs"].get("rgba"), 1)
        self.assertTrue(any("shadcn/ui" in f for f in report["flags"]))

    def test_detects_css_vars_swiftui_and_flutter(self):
        self.write("styles.css", ":root { --color-bg: #F7F3EA; --color-text: #1F1D1A; }")
        self.write("Theme.swift", "import SwiftUI\nlet c = Color(red: 1, green: 0, blue: 0)")
        self.write("theme.dart", "final t = ThemeData(colorScheme: ColorScheme.light());")

        report = palette_tool.scan_project(self.tmp)
        self.assertIn("CSS custom properties", report["stacks"])
        self.assertIn("SwiftUI", report["stacks"])
        self.assertIn("Flutter", report["stacks"])
        self.assertEqual(report["css_vars_count"], 2)


class CliTest(unittest.TestCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = palette_tool.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def test_list_filters_by_mode_mood_and_swatches(self):
        code, out, _ = self.run_cli("list", "--mode", "dark", "--mood", "luxury", "--swatches")
        self.assertEqual(code, 0)
        self.assertIn("sumi-gold", out)
        self.assertIn("\033[48;2;", out)
        self.assertNotIn("kyoto-vermilion", out)

    def test_show_supports_all_export_formats_with_consistent_token_names(self):
        for fmt, needles in (
            ("summary", ("Contrast audit:", "accent_hover", "Pair:")),
            ("css", (":root {", "--color-text:", "--color-accent-text:", "--color-accent-hover:", "--color-error:")),
            ("css-dual", (":root {", "prefers-color-scheme: dark", "[data-theme='dark']")),
            ("tailwind", ("@theme {", "--color-text:", "--color-accent-text:")),
            ("tailwind-v3", ("module.exports", "'accent-hover':")),
            ("shadcn", (":root {", ".dark {", "--primary:", "--destructive:")),
            ("swift", ("enum AppPalette {", "static let accentHover")),
            ("flutter", ("class AppPalette {", "static const accentHover")),
        ):
            with self.subTest(fmt=fmt):
                code, out, _ = self.run_cli("show", "kyoto-vermilion", "--format", fmt)
                self.assertEqual(code, 0)
                for needle in needles:
                    self.assertIn(needle, out)

        code, out, _ = self.run_cli("show", "kyoto-vermilion", "--format", "json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["id"], "kyoto-vermilion")
        self.assertIn("accent_hover", data["derived"])

    def test_preview_writes_standalone_html(self):
        with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as f:
            out_path = f.name
        self.addCleanup(os.remove, out_path)
        code, out, _ = self.run_cli("preview", "kyoto-vermilion", "--output", out_path)
        self.assertEqual(code, 0)
        self.assertIn("Wrote preview", out)
        with open(out_path, encoding="utf-8") as f:
            html_doc = f.read()
        self.assertIn("<!doctype html>", html_doc)
        self.assertIn("Kyoto Vermilion", html_doc)

    def test_contrast_command_pass_and_fail_exit_codes(self):
        code_pass, out_pass, _ = self.run_cli("contrast", "#1F1D1A", "#F7F3EA")
        self.assertEqual(code_pass, 0)
        self.assertIn("AA text (4.5): PASS", out_pass)

        code_fail, out_fail, _ = self.run_cli("contrast", "#CCCCCC", "#FFFFFF")
        self.assertEqual(code_fail, 1)
        self.assertIn("AA text (4.5): FAIL", out_fail)

    def test_audit_all_passes(self):
        code, out, _ = self.run_cli("audit", "--all")
        self.assertEqual(code, 0)
        self.assertIn("PASS kyoto-vermilion", out)

    def test_errors_return_code_2(self):
        for argv in (
            ("scan", "/no/such/project/dir"),
            ("show", "does-not-exist"),
            ("contrast", "not-a-hex", "#FFFFFF"),
            ("audit", "does-not-exist"),
            ("preview", "does-not-exist"),
        ):
            with self.subTest(argv=argv):
                code, _, err = self.run_cli(*argv)
                self.assertEqual(code, 2)
                self.assertTrue(err.strip())


if __name__ == "__main__":
    unittest.main()
