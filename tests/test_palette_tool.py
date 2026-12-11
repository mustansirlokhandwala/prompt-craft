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
    """Every bundled Japanese color-book palette must be complete and WCAG AA accessible."""

    def test_all_palettes_have_unique_ids_and_required_tokens(self):
        palettes = palette_tool.load_palettes()
        self.assertGreaterEqual(len(palettes), 12)
        ids = [p["id"] for p in palettes]
        self.assertEqual(len(ids), len(set(ids)), "palette IDs must be unique")
        required = {"bg", "surface", "text", "muted", "accent", "accent_text", "secondary", "border"}
        for p in palettes:
            with self.subTest(palette=p["id"]):
                self.assertIn(p["mode"], ("light", "dark"))
                self.assertTrue(p["mood"])
                self.assertTrue(p["best_for"])
                self.assertEqual(set(p["tokens"].keys()), required)
                for role, hex_val in p["tokens"].items():
                    self.assertRegex(hex_val, r"^#[0-9A-F]{6}$", f"{p['id']}.{role}")

    def test_all_palettes_pass_wcag_aa_contrast(self):
        for p in palette_tool.load_palettes():
            with self.subTest(palette=p["id"]):
                for check in palette_tool.audit_palette(p):
                    self.assertTrue(
                        check["ok"],
                        f"{p['id']} failed {check['label']}: {check['ratio']}:1 < {check['min']}:1",
                    )


class ContrastMathTest(unittest.TestCase):
    def test_black_on_white_is_21_to_1(self):
        self.assertAlmostEqual(palette_tool.contrast_ratio("#000000", "#FFFFFF"), 21.0, places=2)

    def test_shorthand_hex_and_identical_colors(self):
        self.assertAlmostEqual(palette_tool.contrast_ratio("#fff", "#FFFFFF"), 1.0, places=2)
        self.assertEqual(palette_tool.normalize_hex("abc"), "#AABBCC")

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
        # Ignored directory must not pollute counts
        self.write("node_modules/pkg/index.css", "body { color: #123456; }")

        report = palette_tool.scan_project(self.tmp)
        self.assertEqual(report["files_scanned"], 1)
        self.assertIn("Tailwind CSS", report["stacks"])
        self.assertEqual(report["top_hex"], [("#3B82F6", 1)])
        self.assertTrue(any("blue/indigo/purple" in f for f in report["flags"]))
        self.assertTrue(any("#3B82F6" in f for f in report["flags"]))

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

    def test_list_filters_by_mode_and_mood(self):
        code, out, _ = self.run_cli("list", "--mode", "dark", "--mood", "luxury")
        self.assertEqual(code, 0)
        self.assertIn("sumi-gold", out)
        self.assertNotIn("kyoto-vermilion", out)

    def test_show_supports_all_export_formats(self):
        for fmt, needle in (
            ("summary", "Contrast audit:"),
            ("css", ":root {"),
            ("tailwind", "@theme {"),
            ("swift", "enum AppPalette {"),
            ("flutter", "class AppPalette {"),
        ):
            with self.subTest(fmt=fmt):
                code, out, _ = self.run_cli("show", "kyoto-vermilion", "--format", fmt)
                self.assertEqual(code, 0)
                self.assertIn(needle, out)

        code, out, _ = self.run_cli("show", "kyoto-vermilion", "--format", "json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["id"], "kyoto-vermilion")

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
        ):
            with self.subTest(argv=argv):
                code, _, err = self.run_cli(*argv)
                self.assertEqual(code, 2)
                self.assertTrue(err.strip())


if __name__ == "__main__":
    unittest.main()
