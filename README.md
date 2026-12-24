# ops-agent-test-app

`shop-api`, a small Python service that warms a cache and answers on port 8080. The
[ai-stack](https://github.com/joskapista01/ai-stack) ops agent watches it, and Argo CD, set up in
[local-platform](https://github.com/joskapista01/local-platform), deploys it to a local cluster.

| Path | What |
|---|---|
| `src/`, `Dockerfile` | The service, standard library only |
| `apps/shop/` | Kustomize manifests. **`main` is what runs in the cluster**, in namespace `shop` |
| `tests/`, `scripts/` | Checks, run by CI and on your machine |

## How a change gets deployed

1. Open a pull request. CI runs the tests, validates the manifests, and starts the image with the env and memory limit
   from the manifests.
2. Merge it. The merge is the approval.
3. Argo CD pulls `main` and applies `apps/shop/`. Nothing outside the cluster holds deploy credentials.

A change to the image also needs a higher `newTag` in `apps/shop/kustomization.yaml`, in the same pull request. CI
publishes that tag to `ghcr.io/joskapista01/ops-agent-test-app` after the merge and never overwrites one. The new pod
waits until the image is there; the old one keeps running. To roll back, revert the merge.

## Run the checks

Needs Docker, kubectl, and Python 3 with PyYAML.

```
python3 -m unittest discover -s tests
docker build -t app:ci . && kubectl kustomize apps/shop | python3 scripts/smoke.py app:ci
```

## Changing tests or CI

A pull request that changes `tests/`, `scripts/` or `.github/` gets the label `⚠ touches-tests`, a comment that lists the
files, and a check that fails until the description names each file under `## Test and CI changes` and says why. The check
comes from [local-platform](https://github.com/joskapista01/local-platform#pull-requests-that-change-tests-or-ci).

## Who may do what

- **CI** runs on GitHub-hosted runners only. The repo is public, and a self-hosted runner would run code from pull
  requests on its host.
- **Pull requests** run with a read-only token and no secrets. Only the `publish` job, on `main`, can write packages.
- **`flag-test-changes`** is the exception: its token can write to pull requests. It runs the version on `main` and never
  checks out the pull request.
- A branch in this repo could still edit the workflow file and give itself more. So a token used by an agent should be
  fine-grained, with Contents and Pull requests only. Without the Workflows permission, GitHub refuses pushes that
  change `.github/workflows/`.
