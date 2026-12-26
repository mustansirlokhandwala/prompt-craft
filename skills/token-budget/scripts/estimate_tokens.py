#!/usr/bin/env python3
"""Estimate token counts for files, directories, or stdin and warn against a budget.

Usage:
  python3 estimate_tokens.py PATH [PATH ...] [--budget N] [--turns N] [--top N] [--mode auto|prose|code|cjk] [--json]
  cat prompt.txt | python3 estimate_tokens.py [--budget N] [--turns N] [--json]
"""
import argparse
import json
import os
import sys

IGNORE_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt", ".svelte-kit",
    ".venv", "venv", "__pycache__", ".cache", "coverage", "Pods", ".build",
    "target", "out", "vendor",
}
CODE_SYMBOLS = set("{}[]():;=<>/\\\"'`+-*&|!~@#$%^")


def _is_cjk(ch):
    cp = ord(ch)
    return (
        0x3000 <= cp <= 0x9FFF
        or 0xAC00 <= cp <= 0xD7AF
        or 0xF900 <= cp <= 0xFAFF
        or 0x20000 <= cp <= 0x2FA1F
    )


def detect_mode(text):
    if not text:
        return "prose"
    non_space = [ch for ch in text if not ch.isspace()]
    if not non_space:
        return "prose"
    cjk_count = sum(1 for ch in non_space if _is_cjk(ch))
    if cjk_count / len(non_space) >= 0.15:
        return "cjk"
    sym_count = sum(1 for ch in non_space if ch in CODE_SYMBOLS)
    if sym_count / len(non_space) >= 0.15:
        return "code"
    return "prose"


def estimate(text, mode="auto"):
    """Estimate token count without external dependencies.

    - prose: ~4.0 chars/token (English text)
    - code:  ~3.2 chars/token (dense punctuation, JSON, source code)
    - cjk:   ~1.5 chars/token for CJK characters + ~4.0 for non-CJK
    """
    if not text:
        return 0
    resolved = detect_mode(text) if mode == "auto" else mode
    if resolved == "cjk":
        cjk_chars = sum(1 for ch in text if _is_cjk(ch))
        other_chars = len(text) - cjk_chars
        tokens = (cjk_chars / 1.5) + (other_chars / 4.0)
        return max(1, round(tokens))
    if resolved == "code":
        return max(1, round(len(text) / 3.2))
    return max(1, round(len(text) / 4.0))


def level(tokens, budget):
    if tokens > budget:
        return "OVER BUDGET"
    if tokens > budget * 0.8:
        return "near budget"
    return "ok"


def positive_int(value):
    n = int(value)
    if n <= 0:
        raise argparse.ArgumentTypeError("value must be a positive number")
    return n


def is_binary_file(path):
    try:
        with open(path, "rb") as f:
            chunk = f.read(4096)
        return b"\x00" in chunk
    except OSError:
        return False


def expand_paths(paths):
    """Expand files and directories into sorted file paths, skipping ignored dirs and binaries."""
    out = []
    for raw in paths:
        if os.path.isdir(raw):
            for dirpath, dirnames, filenames in os.walk(raw):
                dirnames[:] = sorted(d for d in dirnames if d not in IGNORE_DIRS and not d.startswith("."))
                for fn in sorted(filenames):
                    full = os.path.join(dirpath, fn)
                    if not is_binary_file(full):
                        out.append(full)
        else:
            out.append(raw)
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="*", help="files or directories to measure (default: stdin)")
    p.add_argument("--budget", type=positive_int, default=10_000, help="token budget to compare against (default 10000)")
    p.add_argument("--turns", type=positive_int, default=1, help="project multi-turn agentic re-sends (default 1)")
    p.add_argument("--top", type=positive_int, default=None, help="show only the N largest files")
    p.add_argument("--mode", choices=["auto", "prose", "code", "cjk"], default="auto", help="estimation heuristic")
    p.add_argument("--json", dest="as_json", action="store_true", help="emit machine-readable JSON")
    args = p.parse_args(argv)

    sources = []
    if args.files:
        for path in expand_paths(args.files):
            if os.path.isfile(path) and is_binary_file(path):
                print(f"skip {path}: binary file", file=sys.stderr)
                continue
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    sources.append((path, f.read()))
            except OSError as e:
                print(f"skip {path}: {e.strerror}", file=sys.stderr)
        if not sources:
            print("error: none of the files could be read", file=sys.stderr)
            return 2
    elif sys.stdin.isatty():
        p.print_usage(sys.stderr)
        print("error: pass files or pipe text in", file=sys.stderr)
        return 2
    else:
        sources.append(("stdin", sys.stdin.read()))

    rows = []
    for name, text in sources:
        resolved_mode = detect_mode(text) if args.mode == "auto" else args.mode
        rows.append({"path": name, "tokens": estimate(text, mode=args.mode), "mode": resolved_mode})

    total = sum(r["tokens"] for r in rows)
    projected = total * args.turns
    status = level(projected, args.budget)

    display_rows = rows
    if args.top is not None:
        display_rows = sorted(rows, key=lambda r: (-r["tokens"], r["path"]))[: args.top]

    if args.as_json:
        print(
            json.dumps(
                {
                    "files": display_rows,
                    "files_measured": len(rows),
                    "total": total,
                    "turns": args.turns,
                    "projected_total": projected,
                    "budget": args.budget,
                    "level": status,
                },
                indent=2,
            )
        )
    else:
        for r in display_rows:
            print(f"{r['tokens']:>10,}  {r['path']}")
        if args.top is not None and len(rows) > len(display_rows):
            print(f"  ... ({len(rows) - len(display_rows)} more file(s) omitted; showing top {args.top})")
        if args.turns > 1:
            print(
                f"{total:>10,}  TOTAL (~est.) x {args.turns} turns = {projected:,} "
                f"vs budget {args.budget:,}: {status}"
            )
        else:
            print(f"{total:>10,}  TOTAL (~est.) vs budget {args.budget:,}: {status}")

    # exit codes: 0 within budget, 1 over budget, 2 usage or read error
    return 1 if projected > args.budget else 0


if __name__ == "__main__":
    sys.exit(main())
