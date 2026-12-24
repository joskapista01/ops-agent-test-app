#!/usr/bin/env bash
# Published tags are never overwritten, so a change to the image needs a higher tag in the same pull request.
# Usage: scripts/check-tag.sh <base commit>
set -euo pipefail
file=apps/shop/kustomization.yaml

tag() { sed -n 's/^ *newTag: "\([0-9]*\.[0-9]*\.[0-9]*\)".*/\1/p'; }

new=$(tag <"$file")
if [ -z "$new" ]; then
  echo "$file needs a newTag of the form \"1.2.3\"" >&2
  exit 1
fi
if git diff --quiet "$1" HEAD -- src Dockerfile .dockerignore; then
  echo "image unchanged, tag $new"
  exit 0
fi
old=$(git show "$1:$file" 2>/dev/null | tag || true)
if [ "$old" = "$new" ] || [ "$(printf '%s\n' "$old" "$new" | sort -V | tail -1)" != "$new" ]; then
  echo "the image changes, so raise newTag in $file above $old" >&2
  exit 1
fi
echo "image changes, tag ${old:-none} -> $new"
