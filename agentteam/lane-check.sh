#!/usr/bin/env bash
# Guards parallel Coder lanes against collisions.
#   lane-check.sh validate <LANES.md>
#       Fail (exit 1) if two lanes own the same path or one lane's path sits inside another's.
#   lane-check.sh files <LANES.md> <lane> <worktree> <base-rev>
#       Fail (exit 1) if the lane's worktree changed any file (committed, staged, unstaged,
#       or untracked) that the lane does not own.
# Manifest lines:  <lane>: <path> <path> ...   (a path ending in / owns that whole folder)
# Lines starting with # and blank lines are ignored. Exit 2 = usage or manifest error.
set -u
cmd="${1:-}"; manifest="${2:-}"
[ -f "$manifest" ] || { echo "lane-check: manifest not found: $manifest" >&2; exit 2; }

# Emit "lane<TAB>path" pairs.
pairs() {
  while IFS= read -r line; do
    case "$line" in ''|'#'*) continue ;; esac
    lane="${line%%:*}"; [ "$lane" = "$line" ] && { echo "lane-check: bad line: $line" >&2; exit 2; }
    lane="$(echo "$lane" | xargs)"
    for p in ${line#*:}; do printf '%s\t%s\n' "$lane" "${p#./}"; done
  done < "$manifest"
}
# covers A B: path A owns path B (equal, or A is a folder containing B).
covers() { [ "$1" = "$2" ] || { case "$1" in */) case "$2" in "$1"*) return 0 ;; esac ;; esac; return 1; }; }

case "$cmd" in
  validate)
    p=$(pairs) || exit 2
    [ -n "$p" ] || { echo "lane-check: no lanes in manifest" >&2; exit 2; }
    bad=0
    while IFS=$'\t' read -r l1 a; do
      while IFS=$'\t' read -r l2 b; do
        [ "$l1" = "$l2" ] && continue
        if covers "$a" "$b" || covers "$b" "$a"; then
          echo "OVERLAP: $l1 owns '$a' and $l2 owns '$b'"; bad=1
        fi
      done <<< "$p"
    done <<< "$p"
    [ "$bad" -eq 0 ] && echo "OK: no overlapping ownership"
    exit "$bad" ;;
  files)
    lane="${3:-}"; wt="${4:-}"; base="${5:-}"
    [ -n "$lane" ] && [ -d "$wt" ] && [ -n "$base" ] || { echo "usage: lane-check.sh files <LANES.md> <lane> <worktree> <base-rev>" >&2; exit 2; }
    owned=$(pairs | awk -F'\t' -v l="$lane" '$1==l{print $2}') || exit 2
    [ -n "$owned" ] || { echo "lane-check: lane '$lane' not in manifest" >&2; exit 2; }
    # --no-renames: a move must list the old path too, or taking another lane's file goes unseen.
    changed=$( { git -C "$wt" -c core.quotepath=off diff --no-renames --name-only "$base" --
                 git -C "$wt" -c core.quotepath=off ls-files --others --exclude-standard; } | sort -u)
    git -C "$wt" rev-parse --verify -q "$base^{commit}" >/dev/null || { echo "lane-check: bad base rev: $base" >&2; exit 2; }
    bad=0
    while IFS= read -r f; do
      [ -n "$f" ] || continue
      ok=0
      while IFS= read -r o; do covers "$o" "$f" && { ok=1; break; }; done <<< "$owned"
      [ "$ok" -eq 1 ] || { echo "OUTSIDE LANE: $lane changed '$f'"; bad=1; }
    done <<< "$changed"
    [ "$bad" -eq 0 ] && echo "OK: $lane stayed inside its files"
    exit "$bad" ;;
  *) echo "usage: lane-check.sh validate|files ..." >&2; exit 2 ;;
esac
