"""Evaluate protocol agreement with the upstream commit that introduced it.

The judge gives a different answer each time it reads the same transcript: six
calls on one unchanged run returned 8, 9, 10, 8, 9 and 10. A single call is
therefore not a measurement, so every run is judged ``AGREEMENT_REPLICAS``
times and reported as a median with its range.

Three entry points:

``single``    one judge call, printed. For trying things out.
``batch``     spawns every (run x replica) on the deployed app and returns at
              once. The calls live server side, so the laptop can close and the
              connection can drop without losing them. Needs a deploy first:
              ``modal deploy protocol_agreement_eval.py``.
``collect``   reads back whatever has been saved so far and prints the table.
              Safe to run repeatedly while a batch is still going.
"""

import modal

from modal_app import judge_auth, results, runner_base
from study_settings import SETTINGS

AGREEMENT_APP = "glossogen-protocol-agreement"
AGREEMENT_COMMIT = "15617282b14aef87647ce6fafa6ed38c4b1ade46"

# The judge's structured answer is small: short names, one-sentence meanings,
# one or two sentence explanations, and references like "R3.12", one to four per
# step. The verbatim message text in the sidecar is filled in locally from the
# event log rather than written by the judge. So the answer itself never
# approaches a cap this size; only reasoning tokens do, and max_tokens counts
# those too. This number is the upstream remedy for a truncated structured
# answer, and the upstream default is no cap at all.
AGREEMENT_MAX_TOKENS = 65_536

# Reasoning is bounded instead of the output, because left unbounded this judge
# spends well over ten minutes on even a trivial prompt and the clock becomes
# the binding constraint. Measured on one transcript, "low" and "medium" both
# returned the same spread of scores (8, 9, 10) and neither cited any evidence
# absent from the run, so the reasoning level is not what makes this metric
# noisy; the replicas below are. "medium" is kept because it costs about
# forty-five seconds a call over "low" and gives the judge real reasoning room.
AGREEMENT_THINKING = "medium"

# Whichever level is chosen has to be the same for every run that gets
# compared, the way the judge model itself is held fixed. A judged score
# produced at two different reasoning levels is not one measurement.
AGREEMENT_LEVELS = frozenset({"minimal", "low", "medium", "high", "provider-default"})

AGREEMENT_REPLICAS = 3

# Judge calls run one container each. Spawning the whole study at once would put
# seventy-odd simultaneous requests on the judge endpoint, and two of six
# measured calls already died at the request timeout under light load, so the
# fan-out is capped and Modal queues the rest.
AGREEMENT_CONCURRENCY = 3

# No healthy judge call has ever exceeded six minutes, across transcripts from
# 158 KB (tight_off) to 357 KB (tight_on), measured over forty clean calls. A
# call still running at eight minutes is therefore stalled rather than slow, and
# cutting it loose early buys another attempt on a fresh connection instead of
# burning fifteen minutes waiting for a request that will not return.
AGREEMENT_REQUEST_TIMEOUT = 480
# Three attempts at the longest request timeout we allow, plus backoff room.
# The two largest transcripts (2.5 MB and 5.1 MB of events, against 1.4-1.6 MB
# for the rest of generous_on) time out at 480s on every attempt, so they are
# re-judged with --request-timeout well above the default and need the headroom.
AGREEMENT_JOB_TIMEOUT = 7_200

app = modal.App(AGREEMENT_APP)
image = runner_base.pip_install(
    f"glossogen @ git+https://github.com/agencyenterprise/GlossoGen.git@{AGREEMENT_COMMIT}",
    extra_options="--no-deps",
).add_local_python_source("modal_app", "baselines", "study_settings")


def _decode(stream) -> str:
    """Return captured output as text, whatever the exception handed back."""
    if stream is None:
        return ""
    return stream if isinstance(stream, str) else stream.decode("utf-8", "replace")


def _replica_dir(seed, replica: int):
    """Where one replica's files go, so replicas never overwrite each other."""
    return seed / "agreement" / f"r{replica}"


def read_targets(path: str) -> list[str]:
    """Read a target list, ignoring blank lines and ``#`` comments."""
    from pathlib import Path

    lines = Path(path).read_text(encoding="utf-8").splitlines()
    targets = [line.split("#", 1)[0].strip() for line in lines]
    return [target for target in targets if target]


def median(values: list[float]) -> float:
    """Return the middle value, averaging the two middles for an even count."""
    ordered = sorted(values)
    middle = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[middle]
    return (ordered[middle - 1] + ordered[middle]) / 2


@app.function(
    image=image, secrets=[judge_auth], volumes={"/results": results},
    timeout=AGREEMENT_JOB_TIMEOUT, max_containers=AGREEMENT_CONCURRENCY,
)
def evaluate(target: str, replica: int = 1, save: bool = False,
             request_timeout: int = AGREEMENT_REQUEST_TIMEOUT,
             thinking: str = AGREEMENT_THINKING, dump: bool = False,
             skip_existing: bool = True):
    import json
    import os
    import shutil
    import subprocess
    import time
    from pathlib import Path
    from tempfile import TemporaryDirectory

    root = Path("/results").resolve()
    seed = (root / target).resolve()
    if not seed.is_relative_to(root):
        raise ValueError("Pass a seed directory on the results volume")

    # A replica already saved is a judge call already paid for. Re-running a
    # batch to pick up its failures must not pay for its successes again.
    if save and skip_existing:
        results.reload()
        done = _replica_dir(seed, replica) / "score.json"
        if done.is_file():
            kept = json.loads(done.read_text())
            kept["reused"] = True
            return kept

    events, = (seed / "runs").rglob("veyru.jsonl")
    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    with TemporaryDirectory() as tmp:
        run = Path(tmp) / events.parent.name
        run.mkdir()
        for filename in ("veyru.jsonl", "config.json"):
            source = events.parent / filename
            if source.is_file():
                shutil.copyfile(source, run / filename)
        # Three attempts plus room for the client's retry backoff. The margin is
        # generous on purpose: a budget that expires mid-attempt throws away a
        # retry that might have succeeded.
        evaluation_timeout = 3 * request_timeout + 300
        # `thinking` is the supported judge setting and pydantic-ai translates it
        # for the provider. Judge-side prompt text is deliberately not sent: the
        # only route for it is `extra_body["instructions"]`, and on the Responses
        # API that replaces the evaluator system prompt rather than adding to it,
        # removing its instruction to answer by calling the provided tool.
        judge_settings = {"timeout": request_timeout, "max_tokens": AGREEMENT_MAX_TOKENS}
        if thinking != "provider-default":
            judge_settings["thinking"] = thinking
        started = time.monotonic()
        try:
            completed = subprocess.run([
                "glossogen", "evaluate", "veyru", "--run-dir", str(run),
                "--metrics", "protocol_agreement", "--model", SETTINGS["judge_model"],
                "--provider", "openai",
                "--judge-settings", json.dumps(judge_settings),
            ], check=True, timeout=evaluation_timeout,
               capture_output=True, text=True)
        except subprocess.TimeoutExpired as expired:
            # Captured output is only readable here, so print it before raising;
            # otherwise the judge's own log is lost exactly when it is needed.
            print(_decode(expired.stdout) + _decode(expired.stderr))
            raise TimeoutError(
                f"Protocol agreement for {target} replica {replica} did not finish "
                f"within {evaluation_timeout}s. No new score was saved."
            ) from None
        except subprocess.CalledProcessError as failed:
            print(_decode(failed.stdout) + _decode(failed.stderr))
            raise
        elapsed = time.monotonic() - started
        logs = completed.stdout + completed.stderr
        print(logs)
        report = run / "veyru_report.json"
        measurements = json.loads(report.read_text())["measurements"]
        measurement, = [m for m in measurements if m["metric_name"] == "protocol_agreement"]
        sidecar = run / "protocol_agreement.json"
        agreement = json.loads(sidecar.read_text())

        # Conventions the judge named, so repeated calls can be compared as sets
        # rather than only as totals. `dropped_citations` counts references the
        # judge cited that are absent from the run, which GlossoGen discards with
        # this warning; it is a direct count of evidence the judge invented.
        # `transport_retries` counts requests that died and were resent, which is
        # what turns a four-minute call into a thirty-six-minute one.
        result = {
            "target": target, "replica": replica, "thinking": thinking,
            "score": measurement["score"], "summary": measurement["summary"],
            "dropped_citations": logs.count("which is not in the run"),
            "transport_retries": logs.count("Retrying request in"),
            "seconds": round(elapsed, 1),
            "conventions": [
                {"name": c["name"], "adopted_by_all": c["adopted_by_all"],
                 "first_shared_round": c["first_shared_round"],
                 "steps": len(c["steps"]), "meaning": c["meaning"]}
                for c in agreement["conventions"]
            ],
        }
        if save:
            out = _replica_dir(seed, replica)
            out.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(report, out / "veyru_report.json")
            shutil.copyfile(sidecar, out / "protocol_agreement.json")
            (out / "score.json").write_text(json.dumps(result, indent=2))
            results.commit()
        if not dump:
            result.pop("conventions")
        return result


@app.function(image=image, volumes={"/results": results}, timeout=600)
def gather(targets: list[str], replicas: int = AGREEMENT_REPLICAS):
    """Read back every replica saved so far, without calling the judge."""
    import json
    from pathlib import Path

    results.reload()
    root = Path("/results").resolve()
    rows = []
    for target in targets:
        seed = root / target
        scores, detail = [], []
        for replica in range(1, replicas + 1):
            path = _replica_dir(seed, replica) / "score.json"
            if not path.is_file():
                continue
            saved = json.loads(path.read_text())
            scores.append(saved["score"])
            detail.append({key: saved.get(key) for key in
                           ("replica", "score", "seconds", "transport_retries",
                            "dropped_citations", "thinking")})
        rows.append({
            "target": target, "done": len(scores), "of": replicas,
            "scores": scores,
            "median": median(scores) if scores else None,
            "low": min(scores) if scores else None,
            "high": max(scores) if scores else None,
            "replicas": detail,
        })
    return rows


@app.local_entrypoint()
def single(target: str, replica: int = 1, save: bool = False,
           request_timeout: int = AGREEMENT_REQUEST_TIMEOUT,
           thinking: str = AGREEMENT_THINKING, dump: bool = False):
    """One judge call, run in the foreground and printed."""
    if not 1 <= request_timeout <= AGREEMENT_REQUEST_TIMEOUT:
        raise ValueError(f"--request-timeout must be 1 to {AGREEMENT_REQUEST_TIMEOUT} seconds")
    if thinking not in AGREEMENT_LEVELS:
        raise ValueError(f"--thinking must be one of {sorted(AGREEMENT_LEVELS)}")
    print(evaluate.remote(target, replica, save, request_timeout, thinking, dump))


@app.local_entrypoint()
def batch(targets_file: str = "agreement_targets.txt",
          replicas: int = AGREEMENT_REPLICAS,
          thinking: str = AGREEMENT_THINKING,
          request_timeout: int = AGREEMENT_REQUEST_TIMEOUT,
          redo: bool = False):
    """Spawn every (run x replica) on the deployed app, then return.

    The calls keep running server side, so this does not need the connection to
    stay up. ``--redo`` re-judges replicas that already have a saved score.
    """
    if thinking not in AGREEMENT_LEVELS:
        raise ValueError(f"--thinking must be one of {sorted(AGREEMENT_LEVELS)}")
    if not 1 <= replicas <= 9:
        raise ValueError("--replicas must be between 1 and 9")
    targets = read_targets(targets_file)
    judge = modal.Function.from_name(AGREEMENT_APP, "evaluate")
    try:
        # `from_name` is lazy, so the app is only contacted here. Doing it before
        # the loop turns "not deployed" into one clear message rather than a
        # failure on the first spawn.
        judge.hydrate()
    except Exception as missing:
        raise RuntimeError(
            "Deploy first, so the calls outlive this terminal: "
            "modal deploy protocol_agreement_eval.py"
        ) from missing
    spawned = 0
    for target in targets:
        for replica in range(1, replicas + 1):
            call = judge.spawn(target, replica, True, request_timeout,
                               thinking, True, not redo)
            spawned += 1
            print(f"{call.object_id}  r{replica}  {target}", flush=True)
    print(f"\nSpawned {spawned} calls across {len(targets)} runs at thinking={thinking}.")
    print(f"At most {AGREEMENT_CONCURRENCY} run at once; Modal queues the rest.")
    print("Safe to disconnect. Read results with:")
    print(f"  modal run protocol_agreement_eval.py::collect --targets-file {targets_file}")


@app.local_entrypoint()
def collect(targets_file: str = "agreement_targets.txt",
            replicas: int = AGREEMENT_REPLICAS, out: str = ""):
    """Print every saved replica as a table. Safe to run mid-batch."""
    import json

    targets = read_targets(targets_file)
    rows = gather.remote(targets, replicas)
    width = max(len(row["target"]) for row in rows) if rows else 10
    print(f"{'run':{width}}  {'done':>5}  {'scores':>12}  {'median':>7}  {'range':>7}")
    for row in rows:
        scores = ",".join(f"{s:g}" for s in row["scores"]) or "-"
        span = f'{row["low"]:g}-{row["high"]:g}' if row["scores"] else "-"
        shown = f'{row["median"]:g}' if row["scores"] else "-"
        print(f'{row["target"]:{width}}  {row["done"]}/{row["of"]:<3}  '
              f'{scores:>12}  {shown:>7}  {span:>7}')
    finished = [row for row in rows if row["done"] == row["of"]]
    partial = [row for row in rows if 0 < row["done"] < row["of"]]
    missing = [row for row in rows if row["done"] == 0]
    print(f"\ncomplete {len(finished)}  partial {len(partial)}  "
          f"not started {len(missing)}  of {len(rows)} runs")
    slow = [d for row in rows for d in row["replicas"] if (d.get("transport_retries") or 0)]
    if slow:
        print(f"{len(slow)} replica(s) needed a transport retry "
              f"(each costs about {AGREEMENT_REQUEST_TIMEOUT}s)")
    invented = [d for row in rows for d in row["replicas"] if (d.get("dropped_citations") or 0)]
    if invented:
        print(f"{len(invented)} replica(s) cited evidence absent from the run")
    if out:
        with open(out, "w", encoding="utf-8") as handle:
            json.dump(rows, handle, indent=2)
        print(f"wrote {out}")


@app.local_entrypoint()
def failures(targets_file: str = "agreement_targets.txt",
             replicas: int = AGREEMENT_REPLICAS,
             out: str = "agreement_retry.txt"):
    """Write the runs still missing replicas as a target file to re-run.

    Feed it straight back to ``batch``: replicas that already have a score are
    skipped, so only the gaps are judged and nothing is paid for twice.
    """
    targets = read_targets(targets_file)
    rows = gather.remote(targets, replicas)
    short = [row for row in rows if row["done"] < row["of"]]
    if not short:
        print(f"No gaps: all {len(rows)} runs have {replicas} replicas.")
        return
    lines = [f"# Runs still missing replicas, written from {targets_file}.",
             "# Re-run with:",
             f"#   modal run protocol_agreement_eval.py::batch --targets-file {out}",
             ""]
    for row in short:
        lines.append(f'{row["target"]}  # {row["done"]}/{row["of"]} '
                     f'scores so far: {row["scores"] or "none"}')
    with open(out, "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines) + "\n")
    missing = sum(row["of"] - row["done"] for row in short)
    print(f"{len(short)} run(s) short, {missing} replica(s) missing. Wrote {out}")
    for row in short:
        print(f'  {row["done"]}/{row["of"]}  {row["target"]}')
