#!/usr/bin/env bash
# Re-install the third-party Claude skills listed in .claude/THIRD_PARTY_SKILLS.md
# from their newest GitHub versions. Run from the repository root, then commit.
set -euo pipefail
ROOT=$(git rev-parse --show-toplevel)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
git clone -q --depth 1 https://github.com/AgriciDaniel/claude-ads.git "$TMP/claude-ads"
GIT_LFS_SKIP_SMUDGE=1 git clone -q --depth 1 --filter=blob:limit=2m https://github.com/heygen-com/hyperframes.git "$TMP/hyperframes"
# Install into a scratch .claude, then put HyperFrames where Claude Code loads
# it and Claude Ads in archive/claude-ads/, where it is NOT loaded (see
# .claude/THIRD_PARTY_SKILLS.md).
OUT="$TMP/out/.claude"
mkdir -p "$OUT"
bash "$ROOT/tools/install-claude-skills.sh" "$TMP" "$OUT"
mkdir -p "$ROOT/archive/claude-ads/skills" "$ROOT/archive/claude-ads/agents"
for d in "$OUT"/skills/*/; do
  n=$(basename "$d")
  case "$n" in
    ads|ads-*) dest="$ROOT/archive/claude-ads/skills/$n" ;;
    *)         dest="$ROOT/.claude/skills/$n" ;;
  esac
  rm -rf "$dest"
  cp -a "$d" "$dest"
done
if [ -d "$OUT/agents" ]; then
  rm -f "$ROOT"/archive/claude-ads/agents/*.md
  cp -a "$OUT"/agents/*.md "$ROOT/archive/claude-ads/agents/"
fi
echo "claude-ads  $(git -C "$TMP/claude-ads" rev-parse --short HEAD)"
echo "hyperframes $(git -C "$TMP/hyperframes" rev-parse --short HEAD)"
echo "Update the commit column in .claude/THIRD_PARTY_SKILLS.md, then commit."
