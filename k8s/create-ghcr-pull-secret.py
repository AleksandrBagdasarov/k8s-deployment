import base64
import getpass
import json
import subprocess
import sys
from pathlib import Path


GITHUB_USERNAME = "AleksandrBagdasarov"
SECRET_NAME = "ghcr-pull"
NAMESPACE = "default"
KUBECONFIG = Path(__file__).with_name("akey-kubeconfig.yaml")


def main() -> None:
    if not KUBECONFIG.is_file():
        raise SystemExit(f"Kubeconfig not found: {KUBECONFIG}")

    token = getpass.getpass("GitHub classic PAT with read:packages: ")
    if not token:
        raise SystemExit("A token is required.")

    auth = base64.b64encode(f"{GITHUB_USERNAME}:{token}".encode()).decode("ascii")
    docker_config = json.dumps(
        {
            "auths": {
                "ghcr.io": {
                    "username": GITHUB_USERNAME,
                    "password": token,
                    "auth": auth,
                }
            }
        },
        separators=(",", ":"),
    ).encode()

    manifest = json.dumps(
        {
            "apiVersion": "v1",
            "kind": "Secret",
            "metadata": {"name": SECRET_NAME, "namespace": NAMESPACE},
            "type": "kubernetes.io/dockerconfigjson",
            "data": {
                ".dockerconfigjson": base64.b64encode(docker_config).decode("ascii")
            },
        },
        separators=(",", ":"),
    )

    result = subprocess.run(
        [
            "kubectl",
            "--kubeconfig",
            str(KUBECONFIG),
            "apply",
            "-f",
            "-",
        ],
        input=manifest,
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode:
        if result.stderr:
            print(result.stderr, file=sys.stderr, end="")
        raise SystemExit(result.returncode)

    print(result.stdout, end="")


if __name__ == "__main__":
    main()
