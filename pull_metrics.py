"""Place a finished metric pass into the local layout under Vedika's names.

download_results.py mirrors a whole Modal batch into one output directory,
which no longer matches the repository: results/ is now keyed by arm and seed,
and the seed-level report is called metrics-default.json rather than
veyru_report.json. This pulls only the files a metric pass produces and writes
them where the layout expects, resolving each target through sources.json.
"""
import json
import sys
from pathlib import Path

import modal

from results_layout import local_seed_dir

REPORT = "veyru_report.json"            # becomes metrics-<label>.json at seed level
SIDECARS = ("communication_open_coding.json", "language_repetition_messages.jsonl",
            "protocol_probe_responses.jsonl", "protocol_probe_usage.json",
            "protocol_probe_cutoff_trajectory.json",
            "protocol_probe_replica_self_similarity.json")

label = sys.argv[1]                      # "default" or "probes"
targets = [t.split("#", 1)[0].strip() for t in Path(sys.argv[2]).read_text().splitlines()]
targets = [t for t in targets if t]

vol = modal.Volume.from_name("glossogen-baseline-results")
for target in targets:
    seed_dir = local_seed_dir(Path("results"), target)
    if seed_dir is None:
        print(f"SKIP  no local seed dir for {target}")
        continue
    wrote = []
    # The seed-level report is the pass's summary.
    out = seed_dir / f"metrics-{label}.json"
    out.write_bytes(b"".join(vol.read_file(f"{target}/{REPORT}")))
    n = len(json.loads(out.read_text())["measurements"])
    wrote.append(f"{out.name} ({n} measurements)")
    # Sidecars live beside the events, under the run directory the pass used.
    for entry in vol.listdir(f"{target}/runs", recursive=True):
        name = Path(entry.path).name
        if getattr(entry, "type", None) != 1 or name not in SIDECARS:
            continue
        dest = seed_dir / Path(entry.path).relative_to(target)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(b"".join(vol.read_file(entry.path)))
        wrote.append(name)
    print(f"{seed_dir}  <-  {', '.join(wrote)}")
