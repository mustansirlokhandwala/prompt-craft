#!/usr/bin/env bash
# Install, inspect, or uninstall prompt-craft for Claude Code, Antigravity, and ~/.agents/skills (macOS and Linux).
#
#   curl -fsSL https://raw.githubusercontent.com/mustansirlokhandwala/prompt-craft/main/install.sh | bash
#   ./install.sh [--claude] [--antigravity] [--agents] [--uninstall | --doctor]
#
# With no tool flags it sets up every tool it finds. Skills are symlinked, so
# re-running the installer (or `git pull` in the source folder) updates them.
set -euo pipefail

REPO_URL="https://github.com/mustansirlokhandwala/prompt-craft.git"
START="<!-- prompt-craft:start -->"
END="<!-- prompt-craft:end -->"

want_claude=0 want_ag=0 want_agents=0 uninstall=0 doctor=0
for arg in "$@"; do
  case "$arg" in
    --claude) want_claude=1 ;;
    --antigravity) want_ag=1 ;;
    --agents) want_agents=1 ;;
    --uninstall) uninstall=1 ;;
    --doctor|--status) doctor=1 ;;
    -h|--help) sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "unknown option: $arg (try --help)" >&2; exit 2 ;;
  esac
done
if [ "$uninstall" -eq 1 ] && [ "$doctor" -eq 1 ]; then
  echo "error: --uninstall and --doctor cannot be combined" >&2
  exit 2
fi
explicit=$((want_claude + want_ag + want_agents))

# Source folder: this clone if the script lives in one, otherwise a managed clone.
here="$(cd "$(dirname "${BASH_SOURCE[0]:-.}")" 2>/dev/null && pwd || echo .)"
if [ -d "$here/skills" ] && [ -f "$here/rules/always-on.md" ]; then
  SRC="$here"
else
  SRC="${PROMPT_CRAFT_HOME:-$HOME/.prompt-craft}"
  if [ "$uninstall" -eq 0 ] && [ "$doctor" -eq 0 ]; then
    command -v git >/dev/null || { echo "error: git is required" >&2; exit 1; }
    if [ -d "$SRC/.git" ]; then git -C "$SRC" pull -q --ff-only
    else git clone -q --depth 1 "$REPO_URL" "$SRC"; fi
  fi
fi

# Remove our marked block and any trailing blank lines it left behind.
strip_block() {
  [ -f "$1" ] || return 0
  awk -v s="$START" -v e="$END" '
    $0 == s { skip = 1; next }
    $0 == e { skip = 0; next }
    !skip { lines[++n] = $0 }
    END {
      while (n > 0 && lines[n] == "") n--
      for (i = 1; i <= n; i++) print lines[i]
    }
  ' "$1" > "$1.tmp" && mv "$1.tmp" "$1"
}

# Replace our block in a file with new content; backs the file up once.
write_block() {
  local file="$1" body="$2"
  mkdir -p "$(dirname "$file")"
  [ -f "$file" ] && [ ! -f "$file.prompt-craft.bak" ] && cp "$file" "$file.prompt-craft.bak"
  strip_block "$file"
  { [ -s "$file" ] && echo; echo "$START"; printf '%s\n' "$body"; echo "$END"; } >> "$file"
}

link_skills() {
  local dir="$1" name target
  mkdir -p "$dir"
  for s in "$SRC"/skills/*/; do
    name="$(basename "$s")"; target="$dir/$name"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
      echo "  skip $name: $target already exists and isn't ours" >&2; continue
    fi
    ln -sfn "${s%/}" "$target"
  done
}

unlink_skills() {
  local dir="$1" link
  [ -d "$dir" ] || return 0
  for link in "$dir"/*; do
    [ -L "$link" ] || continue
    case "$(readlink "$link")" in "$SRC"/skills/*) rm "$link" ;; esac
  done
}

ag_skills_dir() {
  if [ -n "${ANTIGRAVITY_SKILLS_DIR:-}" ]; then echo "$ANTIGRAVITY_SKILLS_DIR"
  elif [ -d "$HOME/.gemini/antigravity" ] && [ ! -d "$HOME/.gemini/config" ]; then echo "$HOME/.gemini/antigravity/skills"
  else echo "$HOME/.gemini/config/skills"; fi
}

claude_plugin_installed() {
  local f
  for f in "$HOME/.claude/plugins/installed_plugins.json" "$HOME/.claude/settings.json"; do
    if [ -f "$f" ] && grep -q "prompt-craft" "$f" 2>/dev/null; then
      return 0
    fi
  done
  return 1
}

check_tool_status() {
  local label="$1" dir="$2" rules_file="${3:-}"
  local linked=0 broken=0 link
  if [ -d "$dir" ]; then
    for link in "$dir"/*; do
      [ -L "$link" ] || continue
      case "$(readlink "$link")" in
        */prompt-craft/skills/*|"$SRC"/skills/*)
          if [ -f "$link/SKILL.md" ]; then linked=$((linked + 1))
          else broken=$((broken + 1)); fi
          ;;
      esac
    done
  fi
  local rules_state="n/a"
  if [ -n "$rules_file" ]; then
    if [ -f "$rules_file" ] && grep -Fq "$START" "$rules_file"; then
      rules_state="installed"
    else
      rules_state="not installed"
    fi
  fi
  printf "%-14s skills: %d linked (%d broken) | rules: %s\n" "$label" "$linked" "$broken" "$rules_state"
  [ "$broken" -eq 0 ]
}

if [ "$doctor" -eq 1 ]; then
  rc=0
  echo "prompt-craft doctor (source: $SRC)"
  if command -v python3 >/dev/null 2>&1; then
    echo "python3:       $(python3 --version 2>&1)"
  else
    echo "python3:       MISSING (needed for palette_tool.py and estimate_tokens.py)" >&2
    rc=1
  fi
  check_tool_status "Claude Code:" "$HOME/.claude/skills" "$HOME/.claude/CLAUDE.md" || rc=1
  check_tool_status "Antigravity:" "$(ag_skills_dir)" "$HOME/.gemini/GEMINI.md" || rc=1
  check_tool_status "Agents:" "$HOME/.agents/skills" "" || rc=1
  if claude_plugin_installed && [ -f "$HOME/.claude/CLAUDE.md" ] && grep -Fq "$START" "$HOME/.claude/CLAUDE.md"; then
    echo "WARNING: Both the Claude Code plugin AND installer rules in ~/.claude/CLAUDE.md are active (rules load twice). Run: ./install.sh --claude --uninstall" >&2
    rc=1
  fi
  exit "$rc"
fi

did=0
if [ "$want_claude" -eq 1 ] || { [ "$explicit" -eq 0 ] && [ -d "$HOME/.claude" ]; }; then
  did=1
  if [ "$uninstall" -eq 1 ]; then
    unlink_skills "$HOME/.claude/skills"; strip_block "$HOME/.claude/CLAUDE.md"
    echo "Claude Code: removed"
  else
    link_skills "$HOME/.claude/skills"
    write_block "$HOME/.claude/CLAUDE.md" "@$SRC/rules/always-on.md"
    echo "Claude Code: skills in ~/.claude/skills, rules loaded from ~/.claude/CLAUDE.md"
    if claude_plugin_installed; then
      echo "  note: prompt-craft also looks installed as a Claude Code plugin; disable one to avoid duplicate rules." >&2
    fi
  fi
fi

if [ "$want_ag" -eq 1 ] || { [ "$explicit" -eq 0 ] && [ -d "$HOME/.gemini" ]; }; then
  did=1; agdir="$(ag_skills_dir)"
  if [ "$uninstall" -eq 1 ]; then
    unlink_skills "$agdir"; strip_block "$HOME/.gemini/GEMINI.md"
    echo "Antigravity: removed"
  else
    link_skills "$agdir"
    # Antigravity has no import syntax we can rely on, so the rules are copied in.
    write_block "$HOME/.gemini/GEMINI.md" "$(cat "$SRC/rules/always-on.md")"
    echo "Antigravity: skills in ${agdir/#$HOME/~}, rules in ~/.gemini/GEMINI.md"
  fi
fi

if [ "$want_agents" -eq 1 ] || { [ "$explicit" -eq 0 ] && [ -d "$HOME/.agents" ]; }; then
  did=1
  if [ "$uninstall" -eq 1 ]; then
    unlink_skills "$HOME/.agents/skills"
    echo "Agents (~/.agents/skills): removed"
  else
    link_skills "$HOME/.agents/skills"
    echo "Agents: skills in ~/.agents/skills (works with Codex, Cursor, Gemini CLI, and other Agent Skills tools)"
  fi
fi

if [ "$did" -eq 0 ]; then
  echo "No Claude Code (~/.claude), Antigravity (~/.gemini), or ~/.agents found. Use --claude, --antigravity, or --agents to set one up anyway." >&2
  exit 1
fi
if [ "$uninstall" -eq 1 ] && [ "$SRC" = "${PROMPT_CRAFT_HOME:-$HOME/.prompt-craft}" ] && [ -d "$SRC" ]; then
  echo "The downloaded copy is still in $SRC. Delete it with: rm -rf \"$SRC\""
fi
echo "Done. Start a new session to load the changes."
