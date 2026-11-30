"""Pull every saved protocol-agreement replica off the results volume into git.

Only the ``agreement`` subtree is fetched, not the whole batch. The batches
already live in the repository under their own group directories, so taking the
whole thing again would duplicate 12 MB of transcripts per batch to collect
about 100 KB of judge output per seed.

The CLI's ``volume get`` cannot write a directory to a named destination in the
installed version, so this walks the tree over the Python API instead.
"""
import sys
from pathlib import Path

import modal

from results_layout import local_seed_dir

RESULTS = Path("results")
targets = [t.split("#", 1)[0].strip()
           for t in Path(sys.argv[1]).read_text().splitlines()]
targets = [t for t in targets if t]

vol = modal.Volume.from_name("glossogen-baseline-results")
files = scores = 0
absent = []
for target in targets:
    destination = local_seed_dir(RESULTS, target)
    if destination is None:
        absent.append(target)
        continue
    remote = f"{target}/agreement"
    try:
        entries = list(vol.listdir(remote, recursive=True))
    except Exception:
        absent.append(target)
        continue
    got = 0
    for entry in entries:
        if getattr(entry, "type", None) != 1:      # 1 == file
            continue
        local = destination / Path(entry.path.lstrip("/")).relative_to(target)
        local.parent.mkdir(parents=True, exist_ok=True)
        with local.open("wb") as fh:
            for chunk in vol.read_file(entry.path):
                fh.write(chunk)
        files += 1
        got += 1
        if local.name == "score.json":
            scores += 1
    print(f"{got:3d} files  {target}")

print(f"\n{files} files, {scores} scores, over {len(targets)-len(absent)} runs")
if absent:
    print("no agreement subtree (expected for the unjudgeable run):")
    for a in absent:
        print("   ", a)
