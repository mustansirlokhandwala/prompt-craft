#!/usr/bin/env python3
"""Deterministic validator and response grader for prompt-craft evals.

Usage:
  python3 evals/check_response.py --validate
  python3 evals/check_response.py --case rubric-cw-01 response.txt
  cat response.txt | python3 evals/check_response.py --case rubric-cw-01
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TRIGGERS_PATH = os.path.join(HERE, "triggers.jsonl")
RUBRICS_PATH = os.path.join(HERE, "rubrics.jsonl")


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                rows.append(json.loads(stripped))
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{lineno}: invalid JSON: {e}") from e
    return rows


def skill_names():
    skills_dir = os.path.join(ROOT, "skills")
    return sorted(
        d for d in os.listdir(skills_dir)
        if not d.startswith(".") and os.path.isdir(os.path.join(skills_dir, d))
    )


def validate_eval_datasets():
    errors = []
    known = set(skill_names())
    triggers = load_jsonl(TRIGGERS_PATH)
    rubrics = load_jsonl(RUBRICS_PATH)

    seen_t = set()
    covered_positive = set()
    has_negative = False
    has_boundary = False
    for row in triggers:
        tid = row.get("id")
        if not tid or tid in seen_t:
            errors.append(f"triggers.jsonl: duplicate or missing id {tid!r}")
        seen_t.add(tid)
        if not row.get("prompt"):
            errors.append(f"triggers.jsonl:{tid}: missing prompt")
        exp = row.get("expected_skill")
        if exp is not None and exp not in known:
            errors.append(f"triggers.jsonl:{tid}: unknown expected_skill {exp!r}")
        for dis in row.get("disallowed_skills", []):
            if dis not in known:
                errors.append(f"triggers.jsonl:{tid}: unknown disallowed_skill {dis!r}")
        cat = row.get("category")
        if cat == "positive" and exp:
            covered_positive.add(exp)
        elif cat == "negative":
            has_negative = True
        elif cat == "boundary":
            has_boundary = True
        else:
            errors.append(f"triggers.jsonl:{tid}: invalid category {cat!r}")

    missing_t = known - covered_positive
    if missing_t:
        errors.append(f"triggers.jsonl: missing positive triggers for {sorted(missing_t)}")
    if not has_negative:
        errors.append("triggers.jsonl: must include at least one negative trigger case")
    if not has_boundary:
        errors.append("triggers.jsonl: must include at least one cross-skill boundary case")

    seen_r = set()
    covered_rubrics = set()
    for row in rubrics:
        rid = row.get("id")
        if not rid or rid in seen_r:
            errors.append(f"rubrics.jsonl: duplicate or missing id {rid!r}")
        seen_r.add(rid)
        skill = row.get("skill")
        if skill not in known:
            errors.append(f"rubrics.jsonl:{rid}: unknown skill {skill!r}")
        else:
            covered_rubrics.add(skill)
        if not row.get("input") or not isinstance(row.get("checks"), dict) or not row["checks"]:
            errors.append(f"rubrics.jsonl:{rid}: requires non-empty input and checks")

    missing_r = known - covered_rubrics
    if missing_r:
        errors.append(f"rubrics.jsonl: missing rubric cases for {sorted(missing_r)}")

    return errors, len(triggers), len(rubrics)


def grade_response(case, text):
    checks = case["checks"]
    failures = []
    for needle in checks.get("must_contain_all", []):
        if needle not in text:
            failures.append(f"missing required text: {needle!r}")
    any_list = checks.get("must_contain_any", [])
    if any_list and not any(needle in text for needle in any_list):
        failures.append(f"missing at least one of: {any_list!r}")
    for forbidden in checks.get("must_not_contain", []):
        if forbidden in text:
            failures.append(f"contains forbidden text: {forbidden!r}")
    max_words = checks.get("max_words")
    if max_words is not None:
        words = len(text.split())
        if words > max_words:
            failures.append(f"word count {words} exceeds max_words {max_words}")
    return failures


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--validate", action="store_true", help="validate eval JSONL schemas and skill coverage")
    p.add_argument("--case", help="rubric case id to grade")
    p.add_argument("response_file", nargs="?", help="file containing model response (default: stdin)")
    args = p.parse_args(argv)

    if args.validate:
        errors, n_triggers, n_rubrics = validate_eval_datasets()
        if errors:
            for e in errors:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        print(f"OK: validated {n_triggers} trigger cases and {n_rubrics} rubric cases across all {len(skill_names())} skills.")
        return 0

    if not args.case:
        p.print_usage(sys.stderr)
        return 2

    rubrics = {r["id"]: r for r in load_jsonl(RUBRICS_PATH)}
    if args.case not in rubrics:
        print(f"error: unknown rubric case {args.case!r}", file=sys.stderr)
        return 2

    if args.response_file:
        with open(args.response_file, encoding="utf-8") as f:
            text = f.read()
    else:
        text = sys.stdin.read()

    failures = grade_response(rubrics[args.case], text)
    if failures:
        print(f"FAIL {args.case}:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print(f"PASS {args.case}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
