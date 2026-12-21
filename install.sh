#!/usr/bin/env bash
# Installs AgentTeam into ~/.claude (agents, command, support files, post-write hook).
set -euo pipefail
SRC="$(cd "$(dirname "$0")" && pwd)"
DEST="$HOME/.claude"
mkdir -p "$DEST/agents" "$DEST/commands" "$DEST/agentteam"
cp "$SRC"/agents/team-*.md "$DEST/agents/"
cp "$SRC"/commands/AgentTeam.md "$DEST/commands/"
cp -R "$SRC"/agentteam/. "$DEST/agentteam/"
chmod +x "$DEST"/agentteam/*.sh
echo "Installed. Restart Claude Code, then run /AgentTeam."
echo "Optional: register the post-write hook (see README)."
