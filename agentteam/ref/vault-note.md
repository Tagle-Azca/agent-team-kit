# Vault note (after `Final state:`)

The notes vault is `$AGENTTEAM_VAULT` if set, else `~/Documents/Projects` (Obsidian). This step is optional: if the folder does not exist, skip it and say so in the final report. Use the same path wherever `~/Documents/Projects` appears below.

1. **Find the area.** Take the git repo root of the changed files, not the folder the run started in (runs often start in a hub folder). Write it with `~`, list every index with `grep -r --include='*.md' '^repo:' ~/Documents/Projects`, and pick the index whose `repo:` is the longest prefix of that path. A run that changed several repos maps to several indexes; write the note in the one with the most changes. No match: skip and say so in the final report.
2. **Write the change note** in `<index folder>/Changes/<YYYY-MM-DD> PR-<n> <Title>.md` (drop `PR-<n>` when the branch has no PR; check with `gh pr view --json number` if `gh` is available). Never use `#`, `|`, `^`, `[`, `]` or `:` in the name.

   ```markdown
   ---
   type: change
   area: <area name>
   pr: <number or empty>
   date: <YYYY-MM-DD>
   status: <PASS | FAIL | BLOCKED>
   run: <run ID>
   ---
   Up: [[<area name>]]
   Related: [[<other area>]]   (only when the run changed several areas)

   History: docs/history/<record file>   (omit when the repo has none)

   ## What changed
   3-6 bullets in user-visible terms; name files only when essential.
   ## Decisions
   Locked decisions from PLAN.md / CONTINUITY.md, each with its reason.
   ## Next run should know
   Open issues, FAIL/BLOCKED items, CONTINUITY items. "None" if empty.
   ```

   Keep it under 40 lines. No logs, diffs, or pasted reports.
3. **Update the index.** In the area index, insert `- [[<note name>]]: <one-line summary>` right after the `<!-- ... -->` comment under `## Changes`, so the newest entry is on top. For a run that changed several areas, add the same line to each area's index.
4. **Sync links.** Run `python3 ~/.claude/agentteam/vault-sync.py`. It creates missing `Runs` links, regenerates the run notes (so links survive archiving), connects each run note to its change note via `run:`, and refreshes the generated `Runs` and `Files` lists in index notes. Never hand-edit those generated blocks.
