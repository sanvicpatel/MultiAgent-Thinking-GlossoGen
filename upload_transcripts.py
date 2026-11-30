"""Put the repository's transcripts on the results volume so the judge can read them.

The protocol-agreement judge runs on Modal and reads ``/results``, the shared
volume. A run only lands there if it was played in this Modal workspace, so
teammates' runs reach us through git instead. Their event logs are byte
identical to the volume's copies, so uploading them is enough to judge them.

Dry run by default; pass ``--apply`` to upload.

    uv run --no-project python upload_transcripts.py            # show the plan
    uv run --no-project python upload_transcripts.py --apply    # do it
"""

import argparse
import subprocess
import sys
from pathlib import Path

VOLUME = "glossogen-baseline-results"
TARGETS = Path("agreement_targets.txt")
RESULTS = Path("results")


def read_targets(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    stripped = [line.split("#", 1)[0].strip() for line in lines]
    return [line for line in stripped if line]


def modal_cli() -> list[str]:
    """Prefer the project's own modal, since the system Python may be too old."""
    local = Path(".venv/bin/modal")
    if local.is_file():
        return [str(local)]
    return ["modal"]


def on_volume(target: str) -> bool:
    """True when this target's own transcript tree is already on the volume.

    The test is per target, not per batch. Seeds of one batch are uploaded and
    judged a few at a time, so the batch directory can exist at the volume root
    while the seed inside it is still missing. Testing only the batch skipped
    those seeds as already present, and the judge then failed on an empty
    ``rglob("veyru.jsonl")`` the moment it started, which looks like a stalled
    queue rather than a missing upload.
    """
    listed = subprocess.run(modal_cli() + ["volume", "ls", VOLUME, f"{target}/runs"],
                            capture_output=True, text=True)
    return listed.returncode == 0 and "veyru" in listed.stdout


def local_path(target: str) -> Path | None:
    """Find a target's directory in the repository, whichever group holds it.

    Groups sit one level under ``results/`` (``baselines``, ``pregame_only``,
    ``private_thinking``) but ``metric_exports`` nests a second level, so both
    depths are searched. A target can appear at several of them: the same batch
    lives under ``metric_exports/default`` and ``metric_exports/protocol``, and
    only the first carries the ``veyru.jsonl`` the judge reads. Candidates
    without a transcript are therefore dropped before the choice is made.
    """
    seen: list[Path] = []
    for pattern in (f"*/{target}", f"*/*/{target}"):
        for match in RESULTS.glob(pattern):
            if match not in seen and any(match.rglob("veyru.jsonl")):
                seen.append(match)
    return seen[0] if len(seen) == 1 else None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true",
                        help="upload; without it, only print the plan")
    parser.add_argument("--targets", default=str(TARGETS))
    args = parser.parse_args()

    targets = read_targets(Path(args.targets))
    todo, absent = [], []
    for target in targets:
        if on_volume(target):
            continue
        source = local_path(target)
        if source is None:
            absent.append(target)
            continue
        todo.append((target, source))

    print(f"{len(targets)} targets, {len(targets) - len(todo) - len(absent)} already "
          f"on the volume, {len(todo)} to upload")
    for target, source in todo:
        size = sum(f.stat().st_size for f in source.rglob("*") if f.is_file())
        print(f"  {source}  ->  {VOLUME}:/{target}   ({size / 1024 / 1024:.1f} MB)")
    for target in absent:
        print(f"  MISSING LOCALLY, cannot upload: {target}", file=sys.stderr)

    if not args.apply:
        print("\nDry run. Re-run with --apply to upload.")
        return 1 if absent else 0

    for target, source in todo:
        print(f"uploading {target}", flush=True)
        # `volume put` refuses to overwrite, which is what we want: a batch
        # already on the volume is the one the run itself wrote.
        subprocess.run(modal_cli() + ["volume", "put", VOLUME, str(source), target],
                       check=True)
    print(f"\nuploaded {len(todo)} run(s)")
    return 1 if absent else 0


if __name__ == "__main__":
    raise SystemExit(main())
