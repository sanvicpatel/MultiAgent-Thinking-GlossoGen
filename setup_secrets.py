"""Create project Modal Secrets without putting credentials in shell arguments."""

import argparse
import getpass
import json
import os
import secrets
import subprocess
import sys
import tempfile


def create(name, values):
    descriptor, path = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(descriptor, "w") as stream:
            json.dump(values, stream)
        # Modal refuses existing names: never rotate a running endpoint accidentally.
        subprocess.run(
            [sys.executable, "-m", "modal", "secret", "create", name, "--from-json", path],
            check=True,
        )
    finally:
        os.unlink(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("which", choices=["endpoint", "judge"])
    args = parser.parse_args()
    if args.which == "endpoint":
        create("glossogen-baseline-auth", {"VLLM_API_KEY": secrets.token_hex(32)})
    else:
        key = os.environ.get("SAIL_API_KEY") or getpass.getpass("Sail API key for judge (hidden): ").strip()
        if not key:
            raise SystemExit("No key supplied; nothing created.")
        create("glossogen-judge", {"OPENAI_API_KEY": key})
