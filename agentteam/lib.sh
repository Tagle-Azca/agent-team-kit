#!/usr/bin/env bash
# Shared helpers for the AgentTeam standards checks. Source this file; do not run it.

# Prints "soft hard". A repo-root .agentteam-limits file overrides the defaults.
st_limits() {
  local root="$1" soft=120 hard=200 k v
  if [ -f "$root/.agentteam-limits" ]; then
    while IFS='=' read -r k v; do
      case "$k" in soft) soft="$v" ;; hard) hard="$v" ;; esac
    done < "$root/.agentteam-limits"
  fi
  echo "$soft $hard"
}

# Returns 0 when the repo-relative path is a source file the limits apply to.
st_is_checked() {
  case "$1" in
    tests/*|*/tests/*|test/*|*/test/*|*/__tests__/*|test_*|*/test_*|*_test.*|*.test.*|*.spec.*) return 1 ;;
    migrations/*|*/migrations/*|*/alembic/versions/*|fixtures/*|*/fixtures/*) return 1 ;;
    dist/*|*/dist/*|build/*|*/build/*|*/node_modules/*|*/vendor/*|.agentteam/*) return 1 ;;
    *.generated.*|*_pb2.py|*_pb2_grpc.py|*.g.dart|*.d.ts|*.min.js) return 1 ;;
  esac
  case "$1" in
    *.py|*.ts|*.tsx|*.js|*.jsx|*.mjs|*.cjs|*.go|*.rs|*.java|*.kt|*.swift|*.rb|*.php) return 0 ;;
    *.cs|*.c|*.cc|*.cpp|*.h|*.hpp|*.vue|*.svelte|*.dart|*.scala|*.sh) return 0 ;;
  esac
  return 1
}

# Usage: st_verdict <root> <base-rev> <rel-path> <soft> <hard>
# Prints "OK", "WARN <msg>", or "FAIL <msg>".
st_verdict() {
  local root="$1" base="$2" rel="$3" soft="$4" hard="$5" now before
  now=$(wc -l < "$root/$rel" | tr -d ' ')
  if [ "$now" -le "$soft" ]; then echo OK; return; fi
  before=$(git -C "$root" show "$base:$rel" 2>/dev/null | wc -l | tr -d ' ')
  if [ "$before" -gt "$hard" ]; then
    if [ "$now" -gt "$before" ]; then
      echo "FAIL $rel: grew from $before to $now lines; it was already over the hard limit ($hard), so it must not grow"
    else
      echo OK
    fi
  elif [ "$now" -gt "$hard" ]; then
    echo "FAIL $rel: $now lines (hard limit $hard)"
  else
    echo "WARN $rel: $now lines (soft limit $soft); split by responsibility if it has more than one job"
  fi
}
