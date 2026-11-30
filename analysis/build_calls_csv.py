"""Build the protocol-agreement call table from the saved replica scores.

One row per judge call, which is the unit the judge actually produced. Arm,
seed and replica are kept as separate columns so variance can be attributed to
each level rather than only to the arm. Transcript size and event count are
joined on from the repository, since "what distinguishes a transcript the judge
is reproducible on" is the open question and needs a covariate to answer.
"""
import csv, json, sys
from pathlib import Path

S = Path(sys.argv[1])
REPO = Path(".")

OWNER = {("generous_on", None): "Sanvi", ("tight_on", None): "Siyani",
         ("tight_off", None): "Vedika", ("pregame", 256): "Vedika",
         ("pregame", 2048): "Siyani", ("pregame_reflect", 256): "Siddhi",
         ("pregame_reflect", 2048): "Sanvi"}


def arm(batch: str):
    """Condition and thinking cap from a batch directory name."""
    if "pregame_reflect" in batch:
        return "pregame_reflect", 2048 if "t2048" in batch else 256
    if "pregame" in batch:
        return "pregame", 2048 if "t2048" in batch else 256
    for cond in ("generous_on", "tight_on", "tight_off"):
        if cond in batch:
            return cond, None
    raise ValueError(batch)


def transcript(batch: str, seed: str):
    """Bytes and event count for a run, or (None, None) if not in the repo.

    A batch can appear under several export groups; only the copy carrying the
    event log counts, and any copy of it is byte identical to the volume's.
    """
    for p in REPO.glob(f"results/*/{batch}/*/{seed}") or []:
        hits = list(p.rglob("veyru.jsonl"))
        if hits:
            return hits[0].stat().st_size, sum(1 for _ in hits[0].open())
    for p in REPO.glob(f"results/*/*/{batch}/*/{seed}"):
        hits = list(p.rglob("veyru.jsonl"))
        if hits:
            return hits[0].stat().st_size, sum(1 for _ in hits[0].open())
    return None, None


rows = []
seen = set()
for name in ("det_main.json", "det_b.json", "det_d.json"):
    for run in json.load((S / name).open()):
        target = run["target"]
        if target in seen:
            continue
        seen.add(target)
        batch, _, seed = target.split("/")
        cond, cap = arm(batch)
        size, events = transcript(batch, seed)
        for rep in run["replicas"]:
            rows.append({
                "owner": OWNER[(cond, cap)], "condition": cond,
                "thinking_cap": cap if cap else "", "seed": int(seed[4:]),
                "replica": rep["replica"], "score": rep["score"],
                "seconds": rep["seconds"],
                "transport_retries": rep["transport_retries"],
                "dropped_citations": rep["dropped_citations"],
                "transcript_bytes": size, "transcript_events": events,
                "batch": batch,
            })

rows.sort(key=lambda r: (r["condition"], str(r["thinking_cap"]), r["seed"], r["replica"]))
out = Path("analysis/protocol_agreement_calls.csv")
out.parent.mkdir(exist_ok=True)
with out.open("w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f"wrote {out}  rows={len(rows)}  runs={len(seen)}")
missing = {(r["batch"], r["seed"]) for r in rows if r["transcript_bytes"] is None}
print("runs missing transcript covariate:", len(missing))
for m in sorted(missing):
    print("   ", m)
