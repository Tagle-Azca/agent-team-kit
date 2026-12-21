#!/usr/bin/env bash
# PostToolUse hook for Write/Edit: flags files that pass the AgentTeam line limits.
# Active only inside git projects that contain a .agentteam/ folder.
. "$(dirname "$0")/lib.sh"
f=$(jq -r '.tool_input.file_path // empty')
[ -n "$f" ] && [ -f "$f" ] || exit 0
f="$(cd "$(dirname "$f")" && pwd -P)/$(basename "$f")"
root=$(git -C "$(dirname "$f")" rev-parse --show-toplevel 2>/dev/null) || exit 0
[ -d "$root/.agentteam" ] || exit 0
rel="${f#"$root"/}"
st_is_checked "$rel" || exit 0
read -r soft hard <<< "$(st_limits "$root")"
v=$(st_verdict "$root" HEAD "$rel" "$soft" "$hard")
case "$v" in
  FAIL*)
    echo "AgentTeam standards: ${v#FAIL }. Split it by responsibility (see ~/.claude/agentteam/STANDARDS.md)." >&2
    exit 2 ;;
  WARN*)
    jq -n --arg m "AgentTeam standards: ${v#WARN }" \
      '{hookSpecificOutput: {hookEventName: "PostToolUse", additionalContext: $m}}' ;;
esac
exit 0
