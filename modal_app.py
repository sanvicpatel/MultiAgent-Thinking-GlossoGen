"""Qwen inference and persistent GlossoGen baseline jobs on Modal."""

import json

import modal

from baselines import CONDITIONS, ROOT, SETTINGS

app = modal.App("glossogen-baselines")
auth = modal.Secret.from_name("glossogen-baseline-auth")
judge_auth = modal.Secret.from_name("glossogen-judge")
weights = modal.Volume.from_name("glossogen-hf-cache", create_if_missing=True)
compilation = modal.Volume.from_name("glossogen-vllm-cache", create_if_missing=True)
results = modal.Volume.from_name("glossogen-baseline-results", create_if_missing=True)

inference_image = (
    modal.Image.from_registry("nvidia/cuda:13.0.2-devel-ubuntu22.04", add_python="3.12")
    .entrypoint([])
    .pip_install(f"vllm=={SETTINGS['vllm_version']}")
    .add_local_python_source("baselines", "study_settings")
)
runner_base = (
    modal.Image.debian_slim(python_version="3.14")
    .apt_install("git", "libpango-1.0-0", "libpangoft2-1.0-0", "libpangocairo-1.0-0")
    .pip_install_from_requirements(ROOT / "runner-requirements.txt")
    .pip_install(
        "glossogen @ git+https://github.com/agencyenterprise/GlossoGen.git@"
        + SETTINGS["glossogen_commit"], extra_options="--no-deps"
    )
)
runner_image = (
    runner_base
    .add_local_file(
        ROOT / "glossogen_private_phases.patch", "/opt/glossogen_private_phases.patch", copy=True
    )
    .run_commands(
        "cd \"$(python -c 'import sysconfig; print(sysconfig.get_path(\"purelib\"))')\" "
        "&& git apply --no-index /opt/glossogen_private_phases.patch"
    )
    .add_local_file(ROOT / "private_phases.py", "/study/private_phases.py")
    .add_local_file(ROOT / "study_settings.py", "/study/study_settings.py")
    .add_local_file(ROOT / "baselines.py", "/study/baselines.py")
    .add_local_file(ROOT / "pyproject.toml", "/study/pyproject.toml")
    .add_local_python_source("baselines", "study_settings")
)


# Evaluation only. perplexity needs torch+minicons and the n-gram metrics need
# a corpus loader; the CPU-only torch wheel keeps this off the gameplay image.
metrics_image = (
    runner_base
    .pip_install("torch", extra_options="--index-url https://download.pytorch.org/whl/cpu")
    .pip_install("minicons", "pyarrow")
    .run_commands(
        "python -c \"from urllib.request import urlretrieve; "
        "urlretrieve('https://raw.githubusercontent.com/agencyenterprise/GlossoGen/"
        + SETTINGS["glossogen_commit"]
        + "/scripts/consolidate_communication_ontology.py', '/opt/consolidate_communication_ontology.py')\""
    )
    .add_local_python_source("baselines", "study_settings", "evaluation_cli")
)


def server_command(api_key: str) -> list[str]:
    import json

    return [
        "vllm", "serve", SETTINGS["model"],
        "--revision", SETTINGS["model_revision"],
        "--served-model-name", SETTINGS["model"],
        "--host", "0.0.0.0", "--port", "8000",
        "--api-key", api_key,
        "--tensor-parallel-size", "2", "--dtype", "bfloat16",
        "--max-model-len", str(SETTINGS["context_length"]),
        "--gpu-memory-utilization", "0.92",
        "--reasoning-parser", "qwen3",
        "--default-chat-template-kwargs", json.dumps({
            "preserve_thinking": SETTINGS["preserve_thinking"],
        }),
        "--enable-auto-tool-choice", "--tool-call-parser", "qwen3_coder",
        "--speculative-config", json.dumps({"method": "mtp", "num_speculative_tokens": 3}),
    ]


@app.function(
    image=inference_image, gpu=SETTINGS["gpu"], secrets=[auth],
    volumes={"/root/.cache/huggingface": weights, "/root/.cache/vllm": compilation},
    min_containers=0, max_containers=1, scaledown_window=120, timeout=3600,
)
@modal.concurrent(max_inputs=16)
@modal.web_server(port=8000, startup_timeout=1800)
def serve():
    import os
    import subprocess

    # Argument list avoids shell expansion and never prints the bearer token.
    subprocess.Popen(server_command(os.environ["VLLM_API_KEY"]))


def check_endpoint(base_url: str):
    """Validate model identity and actual structured tool use before games."""
    import os
    import time
    import httpx
    from openai import OpenAI

    base_url = base_url.rstrip("/")
    headers = {"Authorization": "Bearer " + os.environ["VLLM_API_KEY"]}
    deadline = time.monotonic() + 1900
    while True:
        try:
            response = httpx.get(base_url + "/models", headers=headers, timeout=120)
            response.raise_for_status()
            break
        except (httpx.TransportError, httpx.HTTPStatusError):
            if time.monotonic() >= deadline:
                raise RuntimeError("Model endpoint did not become ready within startup allowance") from None
            time.sleep(5)
    if SETTINGS["model"] not in {m["id"] for m in response.json()["data"]}:
        raise RuntimeError("Endpoint is not serving the expected model")
    client = OpenAI(base_url=base_url, api_key=os.environ["VLLM_API_KEY"], timeout=600)
    response = client.chat.completions.create(
        model=SETTINGS["model"],
        messages=[{"role": "user", "content": "Call report with value ready."}],
        tools=[{"type": "function", "function": {
            "name": "report", "description": "Report readiness",
            "parameters": {"type": "object", "properties": {"value": {"type": "string"}},
                           "required": ["value"]},
        }}],
        tool_choice={"type": "function", "function": {"name": "report"}},
        max_tokens=SETTINGS["max_output_tokens"],
    )
    import json

    calls = response.choices[0].message.tool_calls or []
    if not calls or calls[0].function.name != "report":
        raise RuntimeError("Tool-call smoke test failed")
    if json.loads(calls[0].function.arguments).get("value") != "ready":
        raise RuntimeError("Tool-call argument smoke test failed")
    print("Authenticated model identity and structured tool-call checks passed.")


@app.function(image=runner_image, secrets=[auth], timeout=2400)
def smoke(base_url: str):
    check_endpoint(base_url)


@app.function(image=runner_image, secrets=[judge_auth], timeout=3600)
def judge_check(samples: int = 40, candidate_model: str = ""):
    """Check the replacement judge against upstream's fixed, balanced gold subset."""
    import asyncio
    import csv
    import json
    import os
    import random
    from pathlib import Path
    import glossogen.scenarios.veyru as veyru
    from glossogen.llm.pydantic_ai_judge_provider import create_judge_provider
    from glossogen.models.agent_model_settings import JudgeModelSettings
    from glossogen.scenarios.veyru.stabilization_judge import judge_stabilization

    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    model = candidate_model or SETTINGS["judge_model"]
    dataset = Path(veyru.__file__).parent / "evals" / "veyru_judge_golden_labels.tsv"
    with dataset.open() as stream:
        rows = list(csv.DictReader(stream, delimiter="\t"))
    rng = random.Random(20261125)
    if samples < 2 or samples % 2:
        raise ValueError("Judge sample count must be a positive even number")
    selected = []
    for label in ("TRUE", "FALSE"):
        selected.extend(rng.sample([r for r in rows if r["expected_match"].strip().upper() == label], samples // 2))

    async def evaluate():
        import time
        provider = create_judge_provider("openai", model, None,
                                        JudgeModelSettings(max_tokens=8192, timeout=120))
        semaphore = asyncio.Semaphore(4)

        async def check(index, row):
            async with semaphore:
                started = time.monotonic()
                expected = row["expected_match"].strip().upper() == "TRUE"
                record = {"expected": expected, "expected_procedure": row["expected_input"],
                          "observer_action": row["input"]}
                try:
                    verdict = await asyncio.wait_for(
                        judge_stabilization(provider, row["expected_input"], row["input"]), timeout=120
                    )
                    record.update(predicted=verdict.match, correct=verdict.match == expected,
                                  explanation=verdict.explanation)
                except Exception as exc:
                    record.update(predicted=None, correct=False, error=type(exc).__name__)
                record["seconds"] = time.monotonic() - started
                print(f"Judge check {index}/{len(selected)}: correct={record['correct']}, "
                      f"seconds={record['seconds']:.1f}", flush=True)
                return record

        return await asyncio.gather(*(check(index, row) for index, row in enumerate(selected, 1)))

    records = asyncio.run(evaluate())
    accuracy = sum(r["correct"] for r in records) / len(records)
    report = {"model": model, "base_url": SETTINGS["judge_base_url"],
              "sample_seed": 20261125, "n": len(records), "accuracy": accuracy,
              "passed": accuracy >= 0.90, "records": records}
    print(json.dumps(report, indent=2))
    return report


# Every metric computable from a finished run log without a GPU, a swap, or a
# probe bank. Deterministic ones are free; the last two spend judge tokens.
# Keep the judge identical to the gameplay judge so conditions stay comparable.
# See docs/metrics.md for what each one measured and why it is included.
#
# protocol_agreement is deliberately absent: it does not exist at the pinned
# commit (1eac4fa5) and only appears in later GlossoGen releases. Whether two
# agents share a convention is answered instead by the protocol_probe family,
# which needs the agents' own model served.
METRICS = ",".join([
    "round_success", "round_ended_idle", "round_ended_timeout",
    "content_filter_refusal",
    "mean_chars_per_round", "mean_chars_per_message",
    "message_entropy", "gzip_compression_ratio", "perplexity",
    "shorthand_codes", "dialog_retransmission",
    "slang_emergence", "neologism", "language_repetition",
    "communication_open_coding", "postmortem_ended_timeout",
    "english_ngram_surprisal", "english_ngram_backoff_surprisal",
])


@app.function(
    image=metrics_image, secrets=[judge_auth, auth], volumes={"/results": results},
    cpu=4, memory=16384, timeout=43200, max_containers=6,
)
def evaluate_runs(targets: list[str], metrics: str = METRICS,
                  judge_model: str = "", list_only: bool = False,
                  ontology_path: str = "", consolidate_ontology: str = "",
                  probe_replicas: int = 0, probe_round: int = 0, probe_url: str = "",
                  probe_questions_per_role: int = 0):
    """Score finished runs with GlossoGen's own metrics.

    targets are batch-relative seed directories, e.g.
    "20261126T172013Z-siyani-tight_on-r15-a0c12253/tight_on/seed42".
    Reports land beside each run as veyru_report.json on the results volume.
    """
    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("glossogen-judge must contain the Sail key as OPENAI_API_KEY")
    # The judge is constructed on every invocation, even for deterministic
    # metrics, so the provider must be reachable regardless of the metric set.
    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    model = judge_model or SETTINGS["judge_model"]

    if list_only:
        subprocess.run(["glossogen", "evaluate", "--help"], check=False)
        try:
            from glossogen.evaluation import registry

            print("REGISTRY:", sorted(getattr(registry, "METRICS", registry.__dict__.keys())))
        except Exception as exc:  # noqa: BLE001 - discovery probe only
            print("registry import failed:", type(exc).__name__, exc)
        return {}

    results_root = Path("/results")
    run_dirs = {
        target: sorted((results_root / target / "runs").rglob("veyru.jsonl"))
        for target in targets
    }
    if consolidate_ontology:
        from glossogen.evaluation.metrics.communication.label_models import ontology_dir_for_scenario

        output = (
            ontology_dir_for_scenario(runs_dir=results_root, scenario_name="veyru")
            / f"{consolidate_ontology}.json"
        )
        if output.exists():
            raise FileExistsError(f"Ontology already exists: {output}")
        command = [
            "python", "/opt/consolidate_communication_ontology.py",
            "--scenario-name", "veyru", "--runs-dir", str(results_root),
            "--version", consolidate_ontology, "--model", model, "--provider", "openai",
        ]
        for target, candidates in run_dirs.items():
            if not candidates:
                raise FileNotFoundError(f"No veyru.jsonl found for {target}")
            command.extend(["--run-id", str(candidates[0].parent.relative_to(results_root))])
        subprocess.run(command, check=True)
        results.commit()
        return {"ontology": str(output.relative_to(results_root))}

    ontology_args = []
    if ontology_path:
        ontology = results_root / ontology_path
        if not ontology.is_file():
            raise FileNotFoundError(f"Ontology not found on results volume: {ontology}")
        ontology_args = ["--ontology-path", str(ontology)]
    probe_args = []
    if probe_url:
        check_endpoint(probe_url)
        os.environ["SELF_HOSTED_BASE_URLS"] = json.dumps({SETTINGS["model"]: probe_url})
        os.environ["SELF_HOSTED_API_KEY"] = os.environ["VLLM_API_KEY"]
        probe_args = ["--probe-replicas", str(probe_replicas)]
        if probe_round:
            probe_args.extend(["--probe-round", str(probe_round)])
    outcomes: dict[str, str] = {}
    for target in targets:
        seed_dir = results_root / target
        candidates = run_dirs[target]
        if not candidates:
            outcomes[target] = "no veyru.jsonl found"
            continue
        run_dir = candidates[0].parent
        env = os.environ.copy()
        if probe_url:
            env["GLOSSOGEN_PROBE_QUESTIONS_PER_ROLE"] = str(probe_questions_per_role)
            notes = seed_dir / "private_phases.jsonl"
            manifest = seed_dir.parent.parent / "manifest.json"
            if notes.is_file():
                env["GLOSSOGEN_PROBE_NOTES_PATH"] = str(notes)
            elif manifest.is_file() and json.loads(manifest.read_text()).get("private_phases"):
                raise FileNotFoundError(f"Private-phase probe requires {notes}")
        print(f"\n=== {target} -> {run_dir}", flush=True)
        process = subprocess.run(
            [sys.executable, "-m", "evaluation_cli", "evaluate", "veyru", "--run-dir", str(run_dir),
             "--metrics", metrics, "--model", model, "--provider", "openai",
             *ontology_args, *probe_args],
            capture_output=True, text=True, env=env,
        )
        print(process.stdout[-4000:], flush=True)
        if process.returncode or probe_url:
            # Metric failures surface only in the subprocess traceback, so keep
            # probe diagnostics even when upstream returns a partial success.
            print("STDERR:", process.stderr[-30000:], flush=True)
        report = run_dir / "veyru_report.json"
        if report.exists():
            # Copy next to summary.json so the report travels with the results.
            (seed_dir / "veyru_report.json").write_text(report.read_text())
            names = [m.get("metric_name") for m in
                     json.loads(report.read_text()).get("measurements", [])]
            outcomes[target] = f"exit={process.returncode} metrics={len(names)}"
        else:
            outcomes[target] = f"exit={process.returncode} no report written"
        results.commit()
    print("\n=== OUTCOMES ===")
    for key, value in outcomes.items():
        print(f"  {key}: {value}")
    return outcomes


def summarize(runs_dir) -> tuple[dict, dict, bool]:
    """Per-round outcomes plus the cost/compression figures the study reports on.

    reasoning_tokens is always 0 from vLLM here, so thinking is measured by
    counting the logged thinking text instead.
    """
    import json
    from pathlib import Path

    by_round: dict[int, dict] = {}
    totals = {"input_tokens": 0, "output_tokens": 0, "thinking_chars": 0,
              "max_call_thinking_chars": 0, "link_chars": 0,
              "postmortem_chars": 0, "llm_calls": 0}
    ended = False
    for path in sorted(Path(runs_dir).rglob("veyru.jsonl")):
        for line in path.read_text().splitlines():
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                continue
            kind = event.get("event_type")
            number = event.get("round_number")
            if kind == "round_result_recorded":
                by_round.setdefault(number, {}).update(
                    success=event.get("success"), reason=event.get("reason"))
            elif kind == "round_ended":
                by_round.setdefault(number, {})["trigger"] = event.get("trigger")
            elif kind == "message_sent":
                message = event.get("message") or {}
                length = len(message.get("text") or "")
                if message.get("channel_id") == "link":
                    totals["link_chars"] += length
                    entry = by_round.setdefault(number, {})
                    entry["link_chars"] = entry.get("link_chars", 0) + length
                else:
                    totals["postmortem_chars"] += length
            elif kind == "llm_response_received":
                usage = event.get("usage") or {}
                totals["llm_calls"] += 1
                # usage is populated once per agent at run end, carrying that
                # agent's cumulative totals -- never a single prompt's size, so
                # it says nothing about how close a call came to the context limit.
                totals["input_tokens"] += usage.get("input_tokens") or 0
                totals["output_tokens"] += usage.get("output_tokens") or 0
                thinking = event.get("thinking")
                if isinstance(thinking, str):
                    totals["thinking_chars"] += len(thinking)
                    totals["max_call_thinking_chars"] = max(
                        totals["max_call_thinking_chars"], len(thinking))
                    entry = by_round.setdefault(number, {})
                    entry["thinking_chars"] = entry.get("thinking_chars", 0) + len(thinking)
            elif kind == "simulation_ended":
                ended = True
    return by_round, totals, ended


@app.function(
    image=runner_image, secrets=[auth, judge_auth],
    volumes={"/results": results}, cpu=2, memory=4096,
    timeout=43200, max_containers=1,
)
def run_baselines(base_url: str, condition: str, seeds: list[int], rounds: int,
                  owner: str, code_version: str, private_spec: dict | None = None):
    import json
    import os
    import re
    import subprocess
    import sys
    import uuid
    from datetime import datetime, timezone
    from pathlib import Path

    sys.path.insert(0, "/study")
    from baselines import config, command

    selected = list(CONDITIONS) if condition == "all" else [condition]
    for name in selected:
        for seed in seeds:
            config(name, seed, rounds)
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("glossogen-judge must contain the Sail key as OPENAI_API_KEY")
    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    os.environ["SELF_HOSTED_BASE_URLS"] = json.dumps({SETTINGS["model"]: base_url})
    os.environ["SELF_HOSTED_API_KEY"] = os.environ["VLLM_API_KEY"]
    os.environ["LANGFUSE_PUBLIC_KEY"] = ""
    os.environ["LANGFUSE_SECRET_KEY"] = ""
    os.environ.pop("DATABASE_URL", None)
    check_endpoint(base_url)
    slug = re.sub(r"[^A-Za-z0-9]+", "", owner).lower() or "unknown"
    batch = "-".join([
        datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        slug, condition,
        *([private_spec["mode"], f"t{private_spec['thinking_tokens']}"] if private_spec else []),
        f"r{rounds}", uuid.uuid4().hex[:8],
    ])
    batch_dir = Path("/results") / batch
    batch_dir.mkdir()
    (batch_dir / "manifest.json").write_text(json.dumps({
        "settings": SETTINGS, "owner": owner, "code_version": code_version,
        "conditions": selected, "seeds": seeds, "rounds": rounds,
        "private_phases": private_spec,
        "base_url": base_url, "started_utc": datetime.now(timezone.utc).isoformat(),
    }, indent=2))
    results.commit()
    print(f"Results batch: {batch}", flush=True)
    for name in selected:
        for seed in seeds:
            label = f"{name}/seed{seed}"
            directory = batch_dir / name / f"seed{seed}"
            directory.mkdir(parents=True)
            config_path = directory / "config.json"
            config_path.write_text(json.dumps(config(name, seed, rounds), indent=2))
            status = {"state": "running", "condition": name, "seed": seed}
            status_path = directory / "status.json"
            status_path.write_text(json.dumps(status))
            results.commit()
            try:
                env = dict(os.environ)
                env.pop("GLOSSOGEN_PRIVATE_PHASES", None)
                private_log = directory / "private_phases.jsonl"
                if private_spec:
                    env["GLOSSOGEN_PRIVATE_PHASES"] = json.dumps({
                        **private_spec, "seed": seed, "log_path": str(private_log),
                    })
                with (directory / "stdout.log").open("w") as log:
                    process = subprocess.Popen(
                        command(config_path, directory / "runs"), cwd="/study",
                        stdout=log, stderr=subprocess.STDOUT, env=env,
                    )
                    # Commit partial event logs while the simulation runs, not just at completion.
                    while True:
                        try:
                            returncode = process.wait(timeout=30)
                            break
                        except subprocess.TimeoutExpired:
                            results.commit()
                by_round, totals, ended = summarize(directory / "runs")
                if returncode or not ended or set(by_round) != set(range(1, rounds + 1)):
                    raise RuntimeError(f"{label} did not finish cleanly; inspect {batch}/{label}/stdout.log")
                private_summary = {}
                if private_spec:
                    from private_phases import verify_calls

                    invalid = verify_calls(private_log, private_spec, rounds)
                    private_summary["invalid_private_handoffs"] = invalid
                    if invalid:
                        print(f"{label}: {invalid} invalid private handoff(s); see {private_log}", flush=True)
                (directory / "summary.json").write_text(json.dumps({
                    "condition": name, "seed": seed, "rounds": rounds,
                    "successes": sum(1 for r in by_round.values() if r.get("success")),
                    "by_round": {str(k): by_round[k] for k in sorted(by_round)},
                    "totals": totals,
                    **private_summary,
                }, indent=2))
                status["state"] = "complete"
            except BaseException:
                status["state"] = "failed"
                raise
            finally:
                status_path.write_text(json.dumps(status, indent=2))
                results.commit()
            print(f"Completed {label}; logs in {batch}/{label}", flush=True)
    return batch


def code_version() -> str:
    """Record which commit produced a batch, since three people run separately."""
    import subprocess

    try:
        revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT,
                                  capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.strip()
        return revision + ("-dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


@app.local_entrypoint()
def main(
    condition: str = "all",
    seeds: str = "42,43",
    rounds: int = 15,
    owner: str = "",
    smoke_only: bool = False,
    judge_only: bool = False,
    judge_samples: int = 40,
    judge_model: str = "",
    evaluate: str = "",
    metrics: str = "",
    ontology_path: str = "",
    consolidate_ontology: str = "",
    probe_replicas: int = 0,
    probe_round: int = 0,
    probe_questions_per_role: int = 0,
    list_metrics: bool = False,
    private_phases: str = "off",
    thinking_tokens: int = 0,
    background: bool = False,
):
    """Run with modal run --detach modal_app.py --condition tight_on --seeds 42,43 --owner siyani."""
    from baselines import config
    from private_phases import resolve_private_phases
    import re

    if (ontology_path or consolidate_ontology) and not evaluate:
        raise ValueError("Ontology options require --evaluate with seed directories")
    if consolidate_ontology and (
        not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", consolidate_ontology)
        or metrics or ontology_path
    ):
        raise ValueError("Use a version stem for --consolidate-ontology, without --metrics or --ontology-path")
    if ontology_path and (
        ontology_path.startswith("/") or ".." in ontology_path.split("/")
    ):
        raise ValueError("--ontology-path must be relative to the results volume")

    if background and (judge_only or smoke_only or evaluate or list_metrics):
        raise ValueError("--background is for experiment batches")
    private_spec = resolve_private_phases(condition, private_phases, thinking_tokens)
    if private_spec and (judge_only or smoke_only or evaluate or list_metrics):
        raise ValueError("Use --rounds 1 for a private-phase smoke run")
    if list_metrics:
        evaluate_runs.remote([], "", judge_model, True)
        return
    if evaluate:
        targets = [t.strip() for t in evaluate.split(",") if t.strip()]
        if not targets:
            raise ValueError("--evaluate requires at least one seed directory")
        if consolidate_ontology:
            print(json.dumps(evaluate_runs.remote(
                targets, judge_model=judge_model, consolidate_ontology=consolidate_ontology,
            ), indent=2))
            return
        chosen_metrics = metrics or (
            METRICS + ",communication_feature_presence" if ontology_path else METRICS
        )
        if "communication_feature_presence" in chosen_metrics.split(",") and not ontology_path:
            raise ValueError("communication_feature_presence requires --ontology-path")
        probe_url = ""
        if "protocol_probe" in chosen_metrics.split(","):
            if probe_replicas < 1 or probe_round < 0 or probe_questions_per_role < 0:
                raise ValueError("Use positive probe replicas and nonnegative cutoff and question limits")
            url = modal.Function.from_name("glossogen-baselines", "serve").get_web_url()
            if not url:
                raise RuntimeError("Deploy the Qwen endpoint before running protocol probes")
            probe_url = url.rstrip("/") + "/v1"
        elif probe_replicas or probe_round or probe_questions_per_role:
            raise ValueError("Probe options require --metrics including protocol_probe")
        # One container per run: the judged metrics send a whole transcript per
        # call, so scoring sequentially is far slower than it needs to be.
        merged: dict[str, str] = {}
        for outcome in evaluate_runs.map(
            [[t] for t in targets],
            kwargs={"metrics": chosen_metrics, "judge_model": judge_model,
                    "ontology_path": ontology_path, "probe_url": probe_url,
                    "probe_replicas": probe_replicas, "probe_round": probe_round,
                    "probe_questions_per_role": probe_questions_per_role},
        ):
            merged.update(outcome)
        print(json.dumps(merged, indent=2))
        return
    chosen = [int(value) for value in seeds.split(",") if value.strip()]
    if not judge_only and not smoke_only:
        if not chosen:
            raise ValueError("Pass at least one seed")
        if not owner:
            raise RuntimeError("Pass --owner <name> so pooled batches stay attributable")
        if len(set(chosen)) != len(chosen):
            raise RuntimeError("Seeds must be distinct; repeating one re-runs the same cases")
    for name in CONDITIONS if condition == "all" else [condition]:
        for seed in chosen:
            config(name, seed, rounds)
    if judge_only:
        report = judge_check.remote(judge_samples, judge_model)
        from datetime import datetime, timezone

        name = report["model"].replace("/", "--")
        # Timestamped so a later probe never overwrites an earlier report.
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        output = ROOT / "results" / f"judge-validation-{name}-{judge_samples}-{stamp}.json"
        output.parent.mkdir(exist_ok=True)
        output.write_text(json.dumps(report, indent=2))
        print(f"Saved judge validation: {output}")
        if not report["passed"]:
            raise RuntimeError("Replacement judge below provisional 90% pilot gate; review saved disagreements")
        return
    # modal run creates an ephemeral app; target the separately deployed endpoint.
    url = modal.Function.from_name("glossogen-baselines", "serve").get_web_url()
    if not url:
        raise RuntimeError("Deploy first: modal deploy modal_app.py")
    base_url = url.rstrip("/") + "/v1"
    if smoke_only:
        smoke.remote(base_url)
        return

    args = (base_url, condition, chosen, rounds, owner, code_version(), private_spec)
    if background:
        runner = modal.Function.from_name("glossogen-baselines", "run_baselines")
        call = runner.spawn(*args)
        print(f"Submitted Modal function call: {call.object_id}", flush=True)
    else:
        print("Saved batch:", run_baselines.remote(*args))
