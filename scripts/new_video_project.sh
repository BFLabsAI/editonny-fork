#!/usr/bin/env bash
# Prepare a new video project folder that uses this repo's skills.
# Usage: scripts/new_video_project.sh /path/to/new-project [--hyperframes]
set -euo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${1:?usage: new_video_project.sh /path/to/new-project [--hyperframes]}"
mkdir -p "$DEST"/{00-brutos,01-generated-assets,03-final-output} "$DEST/.claude/skills"
for s in editonny brand-setup brand-intake visual-style-direction; do
  ln -sfn "$REPO/skills/$s" "$DEST/.claude/skills/$s"
done
[ -f "$DEST/.env" ] || printf 'GROQ_API_KEY=\n' > "$DEST/.env"
chmod 600 "$DEST/.env"
if ! grep -qs '^\.env$' "$DEST/.gitignore" 2>/dev/null; then printf '.env\n01-generated-assets/\n00-brutos*/\n' >> "$DEST/.gitignore"; fi
cat > "$DEST/CLAUDE.md" <<MD
This project uses the editonny-fork repo at $REPO.
Read $REPO/FORK.md and the router at the top of $REPO/skills/editonny/SKILL.md before editing any video, and follow the process there (brand setup once per brand, settings card, stills approval before any render, preview approval before export, quality gate, publish to 03-final-output).
Folders: 00-brutos* raw footage (never modify) · 01-generated-assets everything generated · 03-final-output/<dd>:<mm>-<title>/ one folder per delivered video.
MD
cp "$DEST/CLAUDE.md" "$DEST/AGENTS.md"
echo "Project ready: $DEST"
echo "1) put your Groq key in $DEST/.env  2) drop the raw clips in $DEST/00-brutos-<client>/  3) open Claude Code in $DEST and ask to edit the video"
if [ "${2:-}" = "--hyperframes" ]; then (cd "$DEST" && npx --yes hyperframes@0.8.179 skills </dev/null); fi
