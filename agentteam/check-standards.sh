#!/usr/bin/env bash
# Usage: check-standards.sh [base-rev]   (run inside the project)
# Checks files changed since base-rev (default HEAD) plus untracked files.
# Exit 0 = pass (warnings allowed), 1 = hard violation, 2 = not a git repo.
set -u
. "$(dirname "$0")/lib.sh"
root=$(git rev-parse --show-toplevel 2>/dev/null) || { echo "check-standards: not a git repo"; exit 2; }
base="${1:-HEAD}"
read -r soft hard <<< "$(st_limits "$root")"
files=$( { git -C "$root" diff --name-only "$base" -- 2>/dev/null
           git -C "$root" ls-files --others --exclude-standard; } | sort -u)
fails=0; warns=0
while IFS= read -r f; do
  [ -n "$f" ] && [ -f "$root/$f" ] && st_is_checked "$f" || continue
  v=$(st_verdict "$root" "$base" "$f" "$soft" "$hard")
  case "$v" in
    FAIL*) echo "$v"; fails=$((fails + 1)) ;;
    WARN*) echo "$v"; warns=$((warns + 1)) ;;
  esac
done <<< "$files"
echo "Summary: $fails fail, $warns warn (soft $soft, hard $hard, base $base)"
[ "$fails" -eq 0 ]
