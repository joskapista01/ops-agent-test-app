#!/usr/bin/env bash
# Pushes the image under the tag in the manifests, unless that tag exists. Runs in CI on main only.
set -euo pipefail
image=$(kubectl kustomize apps/shop | sed -n 's/^ *image: //p')

if found=$(docker manifest inspect "$image" 2>&1); then
  echo "$image is already published"
  exit 0
fi
# "denied" is the answer for a package that does not exist yet. If it means missing access, the push fails too.
if ! grep -qiE 'manifest unknown|name unknown|not found|denied' <<<"$found"; then
  echo "cannot tell whether $image exists: $found" >&2
  exit 1
fi
docker build --label "org.opencontainers.image.revision=$GITHUB_SHA" --tag "$image" .
docker push "$image"
