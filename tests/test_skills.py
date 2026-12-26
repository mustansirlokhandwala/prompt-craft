import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKILLS = os.path.join(ROOT, "skills")
sys.path.insert(0, os.path.join(ROOT, "skills", "token-budget", "scripts"))
sys.path.insert(0, os.path.join(ROOT, "evals"))

from estimate_tokens import estimate  # noqa: E402
import check_response  # noqa: E402


def parse_frontmatter(path):
    """Parse YAML frontmatter including quoted values and folded/literal block scalars."""
    with open(path, encoding="utf-8") as f:
        text = f.read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return None
    data = {}
    lines = m.group(1).splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if ":" not in line:
            i += 1
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if val in (">", "|", ">-", "|-"):
            block = []
            i += 1
            while i < len(lines) and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            sep = " " if val.startswith(">") else "\n"
            data[key] = sep.join(b for b in block if b)
            continue
        if not val:
            nested = {}
            i += 1
            while i < len(lines) and (lines[i].startswith("  ") or lines[i].startswith("\t")):
                sub = lines[i].strip()
                if ":" in sub:
                    sk, sv = sub.split(":", 1)
                    sv = sv.strip()
                    if len(sv) >= 2 and sv[0] == sv[-1] and sv[0] in ("'", '"'):
                        sv = sv[1:-1]
                    nested[sk.strip()] = sv
                i += 1
            data[key] = nested
            continue
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        data[key] = val
        i += 1
    return data


def skill_dirs():
    return sorted(
        d for d in os.listdir(SKILLS)
        if not d.startswith(".") and os.path.isdir(os.path.join(SKILLS, d))
    )


class SkillFormatTest(unittest.TestCase):
    """Every skill must load cleanly, route unambiguously, and stay within token budgets."""

    def test_every_skill_has_valid_frontmatter_and_negative_boundary(self):
        for name in skill_dirs():
            with self.subTest(skill=name):
                path = os.path.join(SKILLS, name, "SKILL.md")
                with open(path, encoding="utf-8") as f:
                    raw = f.read()
                m = re.match(r"---\n(.*?)\n---\n", raw, re.S)
                self.assertIsNotNone(m, "SKILL.md must start with --- frontmatter ---")
                # Strict YAML 1.2: unquoted scalar values must not contain ': ' (causes npx skills parse errors)
                for line in m.group(1).splitlines():
                    if ":" in line and not line.startswith((" ", "\t", "#")):
                        _, raw_val = line.split(":", 1)
                        v = raw_val.strip()
                        if v and not v.startswith(('"', "'", ">", "|")):
                            self.assertNotIn(
                                ": ",
                                v,
                                f"{name}: quote YAML value containing ': ' for strict parsers (npx skills): {line}",
                            )
                fm = parse_frontmatter(path)
                self.assertIsNotNone(fm, "SKILL.md must start with --- frontmatter ---")
                self.assertEqual(fm.get("name", ""), name, "name must match the folder")
                self.assertRegex(name, r"^[a-z0-9-]{1,64}$")
                desc = fm.get("description", "")
                self.assertTrue(desc, "description is required")
                self.assertLessEqual(len(desc), 1024)
                self.assertEqual(fm.get("license"), "MIT", f"{name}: license: MIT required for agentskills.io spec")
                meta = fm.get("metadata")
                self.assertIsInstance(meta, dict, f"{name}: metadata block required")
                self.assertTrue(meta.get("author"), f"{name}: metadata.author required")
                self.assertTrue(meta.get("version"), f"{name}: metadata.version required")
                # Negative trigger prevents cross-skill misfiring and wasted context tokens
                self.assertRegex(
                    desc,
                    r"(?i)(do not use|never auto-trigger|run only when)",
                    f"{name}: description must state a negative trigger or opt-in boundary",
                )

    def test_market_fit_check_disables_auto_invocation(self):
        fm = parse_frontmatter(os.path.join(SKILLS, "market-fit-check", "SKILL.md"))
        self.assertEqual(fm.get("disable-model-invocation"), "true")

    def test_frontmatter_parser_handles_block_scalars_and_rejects_bad_files(self):
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as bad:
            bad.write("# no frontmatter\n")
        self.addCleanup(os.remove, bad.name)
        self.assertIsNone(parse_frontmatter(bad.name))

        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as folded:
            folded.write("---\nname: demo\ndescription: >\n  Line one:\n  line two.\n---\nBody\n")
        self.addCleanup(os.remove, folded.name)
        fm = parse_frontmatter(folded.name)
        self.assertEqual(fm["name"], "demo")
        self.assertEqual(fm["description"], "Line one: line two.")

    def test_token_budgets_stay_within_guardrails(self):
        standing_desc_tokens = 0
        for name in skill_dirs():
            path = os.path.join(SKILLS, name, "SKILL.md")
            fm = parse_frontmatter(path)
            standing_desc_tokens += estimate(f"{fm['name']}: {fm['description']}", mode="prose")
            with open(path, encoding="utf-8") as f:
                full_tokens = estimate(f.read(), mode="prose")
            with self.subTest(skill=name):
                self.assertLessEqual(full_tokens, 2000, f"{name}/SKILL.md is bloated ({full_tokens} tokens)")

        self.assertLessEqual(
            standing_desc_tokens,
            1000,
            f"standing skill descriptions exceed 1,000-token cap ({standing_desc_tokens})",
        )
        with open(os.path.join(ROOT, "rules", "always-on.md"), encoding="utf-8") as f:
            rules_tokens = estimate(f.read(), mode="prose")
        self.assertLessEqual(rules_tokens, 400, f"rules/always-on.md exceeds 400-token cap ({rules_tokens})")

    def test_script_references_use_skill_dir_and_exist(self):
        for name in skill_dirs():
            path = os.path.join(SKILLS, name, "SKILL.md")
            with open(path, encoding="utf-8") as f:
                body = f.read()
            for match in re.finditer(r"scripts/([a-zA-Z0-9_.-]+\.py)", body):
                script_file = os.path.join(SKILLS, name, "scripts", match.group(1))
                with self.subTest(skill=name, script=match.group(1)):
                    self.assertTrue(os.path.isfile(script_file), f"missing referenced script: {script_file}")
            # Ensure commands don't assume CWD is the skill folder
            self.assertNotRegex(
                body,
                r"python3\s+scripts/",
                f"{name}: invoke scripts via <skill-dir>/scripts/... rather than bare scripts/...",
            )
            # Ensure Tier-3 references/ files exist and stay 1 level deep
            for match in re.finditer(r"references/([a-zA-Z0-9_./-]+\.md)", body):
                rel = match.group(1)
                self.assertNotIn("/", rel, f"{name}: references/{rel} must stay 1 level deep")
                ref_file = os.path.join(SKILLS, name, "references", rel)
                with self.subTest(skill=name, ref=rel):
                    self.assertTrue(os.path.isfile(ref_file), f"missing referenced file: {ref_file}")

    def test_manifests_hooks_rules_and_readme_are_in_sync(self):
        names = skill_dirs()
        for fname in ("plugin.json", "marketplace.json"):
            with self.subTest(file=fname), open(os.path.join(ROOT, ".claude-plugin", fname), encoding="utf-8") as f:
                data = json.load(f)
            if fname == "marketplace.json":
                desc = data["plugins"][0]["description"]
                for s in names:
                    self.assertIn(s, desc, f"{s} missing from marketplace.json")

        with open(os.path.join(ROOT, "hooks", "hooks.json"), encoding="utf-8") as f:
            hooks = json.load(f)
        cmd = hooks["hooks"]["SessionStart"][0]["hooks"][0]["command"]
        self.assertIn("rules/always-on.md", cmd)
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "rules", "always-on.md")))

        with open(os.path.join(ROOT, "rules", "always-on.md"), encoding="utf-8") as f:
            rules_text = f.read()
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            readme_text = f.read()
        for s in names:
            with self.subTest(skill=s):
                self.assertIn(s, rules_text, f"{s} missing from rules/always-on.md")
                self.assertIn(f"skills/{s}/SKILL.md", readme_text, f"{s} missing from README.md")


class EvalsTest(unittest.TestCase):
    def test_eval_datasets_validate_cleanly(self):
        errors, n_triggers, n_rubrics = check_response.validate_eval_datasets()
        self.assertEqual(errors, [])
        self.assertGreaterEqual(n_triggers, 30)
        self.assertGreaterEqual(n_rubrics, 16)

    def test_rubric_grader_catches_slop_and_passes_clean_output(self):
        rubrics = {r["id"]: r for r in check_response.load_jsonl(check_response.RUBRICS_PATH)}
        case = rubrics["rubric-cw-01"]
        good = "Hi {{client name}}, sorry for the delay — designs will be ready Thursday. Could you send your logo as SVG? Thanks, {{your name}}"
        bad = "I hope this message finds you well! Let's leverage a seamless SVG by Thursday. Best, Alex"
        self.assertEqual(check_response.grade_response(case, good), [])
        failures = check_response.grade_response(case, bad)
        self.assertTrue(any("Alex" in f for f in failures))
        self.assertTrue(any("I hope this message finds you well" in f for f in failures))


if __name__ == "__main__":
    unittest.main()
