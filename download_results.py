"""Download one immutable result batch, preserving its original directory layout."""

import argparse
from pathlib import Path
import re

import modal
from modal.volume import FileEntryType


def download(batch: str, output: Path) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", batch):
        raise ValueError("Supply the printed batch ID, not a filesystem path")
    destination = (output / batch).resolve()
    volume = modal.Volume.from_name("glossogen-baseline-results")
    entries = list(volume.iterdir(batch, recursive=True))
    if not entries:
        raise ValueError(f"No saved results for {batch}")
    for entry in entries:
        if entry.type != FileEntryType.FILE:
            continue
        relative = Path(entry.path).relative_to(batch)
        target = (destination / relative).resolve()
        if not target.is_relative_to(destination):
            raise ValueError("Unexpected path in result volume")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("wb") as stream:
            for chunk in volume.read_file(entry.path):
                stream.write(chunk)
    return destination


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("batch")
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    print(download(args.batch, args.output))
