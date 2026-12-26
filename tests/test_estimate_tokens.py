import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS = os.path.join(os.path.dirname(__file__), "..", "skills", "token-budget", "scripts")
sys.path.insert(0, SCRIPTS)
from estimate_tokens import detect_mode, estimate, level, main  # noqa: E402


class EstimateTokensTest(unittest.TestCase):
    def test_estimate_prose(self):
        self.assertEqual(estimate(""), 0)
        self.assertEqual(estimate("a"), 1)
        self.assertEqual(estimate("x" * 400), 100)

    def test_content_aware_estimation_for_code_and_cjk(self):
        code_sample = '{"a":[1,2,3],"b":{"c":true,"d":false}};' * 10
        self.assertEqual(detect_mode(code_sample), "code")
        self.assertGreater(estimate(code_sample), round(len(code_sample) / 4))

        cjk_sample = "日本語のテスト文字列です。" * 10
        self.assertEqual(detect_mode(cjk_sample), "cjk")
        # CJK uses significantly more tokens per character than English prose
        self.assertGreater(estimate(cjk_sample), round(len(cjk_sample) / 2))

    def test_explicit_mode_overrides_auto_detection(self):
        code_sample = '{"k":"v","n":[1,2,3]}' * 10
        self.assertEqual(estimate(code_sample, mode="prose"), round(len(code_sample) / 4))

    def test_level(self):
        self.assertEqual(level(100, 1000), "ok")
        self.assertEqual(level(900, 1000), "near budget")
        self.assertEqual(level(1001, 1000), "OVER BUDGET")

    def test_level_boundaries(self):
        # spending exactly the budget is not over it; "near" starts above 80%
        self.assertEqual(level(1000, 1000), "near budget")
        self.assertEqual(level(800, 1000), "ok")

    def test_exit_code_reflects_budget(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("x" * 4000)  # ~1000 tokens
        try:
            self.assertEqual(main([f.name, "--budget", "2000"]), 0)
            self.assertEqual(main([f.name, "--budget", "500"]), 1)
        finally:
            os.unlink(f.name)

    def test_totals_several_files(self):
        paths = []
        for chars in (400, 800):  # ~100 + ~200 tokens
            with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
                f.write("x" * chars)
            paths.append(f.name)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                main(paths + ["--budget", "1000"])
            self.assertIn("300  TOTAL", out.getvalue())
        finally:
            for p in paths:
                os.unlink(p)

    def test_recursive_directory_scan_skips_ignored_and_binaries(self):
        tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, tmp)
        os.makedirs(os.path.join(tmp, "src"), exist_ok=True)
        os.makedirs(os.path.join(tmp, "node_modules", "pkg"), exist_ok=True)
        with open(os.path.join(tmp, "src", "big.txt"), "w", encoding="utf-8") as f:
            f.write("a" * 1200)  # 300 tokens
        with open(os.path.join(tmp, "src", "small.txt"), "w", encoding="utf-8") as f:
            f.write("b" * 400)  # 100 tokens
        with open(os.path.join(tmp, "src", "blob.bin"), "wb") as f:
            f.write(b"\x00\x01\x02binary")
        with open(os.path.join(tmp, "node_modules", "pkg", "dep.txt"), "w", encoding="utf-8") as f:
            f.write("c" * 4000)

        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([tmp, "--top", "1", "--json"])
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["files_measured"], 2)
        self.assertEqual(data["total"], 400)
        self.assertEqual(len(data["files"]), 1)
        self.assertTrue(data["files"][0]["path"].endswith("big.txt"))

    def test_turns_projects_multi_step_agent_cost(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("x" * 1200)  # 300 tokens
        self.addCleanup(os.remove, f.name)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main([f.name, "--turns", "5", "--budget", "1000"])
        self.assertEqual(code, 1)  # 300 * 5 = 1500 > 1000
        self.assertIn("x 5 turns = 1,500", out.getvalue())

    def test_skips_missing_file_but_measures_the_rest(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("x" * 400)
        try:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = main([f.name, "/nonexistent/file.txt"])
            self.assertEqual(code, 0)
            self.assertIn("100  TOTAL", out.getvalue())
            self.assertIn("skip /nonexistent/file.txt", err.getvalue())
        finally:
            os.unlink(f.name)

    def test_measures_piped_text(self):
        script = os.path.join(SCRIPTS, "estimate_tokens.py")
        r = subprocess.run([sys.executable, script, "--budget", "50"], input="x" * 400,
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)  # ~100 tokens is over a 50 budget
        self.assertIn("100  TOTAL", r.stdout)

    def test_no_input_shows_usage_instead_of_waiting(self):
        class Terminal(io.StringIO):
            def isatty(self):
                return True

        err = io.StringIO()
        with mock.patch("sys.stdin", Terminal()), contextlib.redirect_stderr(err):
            self.assertEqual(main([]), 2)
        self.assertIn("usage:", err.getvalue())

    def test_unreadable_files_are_an_error(self):
        self.assertEqual(main(["/nonexistent/file.txt"]), 2)

    def test_budget_must_be_positive(self):
        with self.assertRaises(SystemExit):
            main(["--budget", "0", __file__])


if __name__ == "__main__":
    unittest.main()
