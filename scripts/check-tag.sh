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
  # GitHub shows a line in this format on the pull request itself.
  echo "::error file=$file,title=Raise the image tag::This pull request changes the image, so raise newTag above $old here. Published tags are never overwritten."
  exit 1
fi
echo "image changes, tag ${old:-none} -> $new"
