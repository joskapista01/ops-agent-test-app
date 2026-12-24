"""Starts the image with the env, user and memory limit from the rendered manifests, and waits until it answers.

Usage: kubectl kustomize apps/shop | python3 scripts/smoke.py <image>
"""
import json
import subprocess
import sys
import time
import urllib.request

import yaml


def docker(*args):
    return subprocess.run(["docker", *args], check=True, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT).stdout.strip()


def answers(address):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://{address}/", timeout=2) as reply:
            return reply.status == 200
    except OSError:
        return False


def main(image):
    deployment = next(d for d in yaml.safe_load_all(sys.stdin) if d["kind"] == "Deployment")
    spec = deployment["spec"]["template"]["spec"]["containers"][0]
    memory = spec["resources"]["limits"]["memory"]
    if not memory.endswith("Mi"):
        sys.exit(f"memory limit {memory}: this check reads Mi only")
    memory = memory.removesuffix("i").lower()  # docker's m is a MiB
    env = [arg for e in spec.get("env", []) for arg in ("--env", f"{e['name']}={e['value']}")]
    container = docker("run", "--detach", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                       f"--user={spec['securityContext']['runAsUser']}", f"--memory={memory}", f"--memory-swap={memory}",
                       "--publish=127.0.0.1::8080", *env, image)
    try:
        deadline = time.monotonic() + 60
        while time.monotonic() < deadline:
            state = json.loads(docker("inspect", "--format={{json .State}}", container))
            if not state["Running"]:
                break
            if answers(docker("port", container, "8080").splitlines()[0]):
                print("ok, the app answers with the settings from the manifests")
                return
            time.sleep(1)
        print(docker("logs", container))
        sys.exit(f"the app does not answer: status {state['Status']}, exit code {state['ExitCode']}, "
                 f"OOMKilled {state['OOMKilled']}")
    finally:
        docker("rm", "--force", container)


if __name__ == "__main__":
    main(sys.argv[1])
