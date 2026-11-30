"""Resolve a Modal batch-relative target in the local results layout."""

from __future__ import annotations

import json
from pathlib import Path


def local_seed_dir(results_root: Path, target: str) -> Path | None:
    matches = []
    for index in results_root.glob("*/sources.json"):
        for relative_path, source in json.loads(index.read_text()).items():
            if source["modal_target"] == target:
                matches.append(index.parent / relative_path)
    if len(matches) > 1:
        raise ValueError(f"Multiple local seed directories for {target}")
    return matches[0] if matches else None
