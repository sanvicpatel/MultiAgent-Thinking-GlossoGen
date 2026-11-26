"""Qwen inference and persistent GlossoGen baseline jobs on Modal."""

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
runner_image = (
    modal.Image.debian_slim(python_version="3.14")
    .apt_install("git", "libpango-1.0-0", "libpangoft2-1.0-0", "libpangocairo-1.0-0")
    .pip_install_from_requirements(ROOT / "runner-requirements.txt")
    .pip_install(
        "glossogen @ git+https://github.com/agencyenterprise/GlossoGen.git@"
        + SETTINGS["glossogen_commit"], extra_options="--no-deps"
    )
    .add_local_file(ROOT / "study_settings.py", "/study/study_settings.py")
    .add_local_file(ROOT / "baselines.py", "/study/baselines.py")
    .add_local_file(ROOT / "pyproject.toml", "/study/pyproject.toml")
    .add_local_python_source("baselines", "study_settings")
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
            "preserve_thinking": False,
        }),
        "--enable-auto-tool-choice", "--tool-call-parser", "qwen3_coder",
        "--speculative-config", json.dumps({"method": "mtp", "num_speculative_tokens": 3}),
    ]


@app.function(
    image=inference_image, gpu=SETTINGS["gpu"], secrets=[auth],
    volumes={"/root/.cache/huggingface": weights, "/root/.cache/vllm": compilation},
    min_containers=0, max_containers=1, scaledown_window=900, timeout=3600,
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


@app.function(
    image=runner_image, secrets=[auth, judge_auth],
    volumes={"/results": results}, cpu=2, memory=4096,
    timeout=43200, max_containers=1,
)
def run_baselines(base_url: str, condition: str = "all", seed: int = 42, rounds: int = 15):
    import json
    import os
    import subprocess
    import sys
    import uuid
    from datetime import datetime, timezone
    from pathlib import Path

    sys.path.insert(0, "/study")
    from baselines import config, command

    selected = list(CONDITIONS) if condition == "all" else [condition]
    configs = {name: config(name, seed, rounds) for name in selected}
    if not os.environ.get("OPENAI_API_KEY"):
        raise RuntimeError("glossogen-judge must contain the Sail key as OPENAI_API_KEY")
    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    os.environ["SELF_HOSTED_BASE_URLS"] = json.dumps({SETTINGS["model"]: base_url})
    os.environ["SELF_HOSTED_API_KEY"] = os.environ["VLLM_API_KEY"]
    os.environ["LANGFUSE_PUBLIC_KEY"] = ""
    os.environ["LANGFUSE_SECRET_KEY"] = ""
    os.environ.pop("DATABASE_URL", None)
    check_endpoint(base_url)
    batch = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    batch_dir = Path("/results") / batch
    batch_dir.mkdir()
    (batch_dir / "manifest.json").write_text(json.dumps({
        "settings": SETTINGS, "conditions": selected, "seed": seed, "rounds": rounds,
        "base_url": base_url, "started_utc": datetime.now(timezone.utc).isoformat(),
    }, indent=2))
    results.commit()
    print(f"Results batch: {batch}", flush=True)
    for name, knobs in configs.items():
        directory = batch_dir / name
        directory.mkdir()
        config_path = directory / "config.json"
        config_path.write_text(json.dumps(knobs, indent=2))
        status = {"state": "running", "condition": name}
        status_path = directory / "status.json"
        status_path.write_text(json.dumps(status))
        results.commit()
        try:
            with (directory / "stdout.log").open("w") as log:
                process = subprocess.Popen(command(config_path, directory / "runs"), cwd="/study", stdout=log, stderr=subprocess.STDOUT)
                # Commit partial event logs while the simulation runs, not just at completion.
                while True:
                    try:
                        returncode = process.wait(timeout=30)
                        break
                    except subprocess.TimeoutExpired:
                        results.commit()
            events = []
            outcomes = {}
            for path in (directory / "runs").rglob("veyru.jsonl"):
                for line in path.read_text().splitlines():
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if event.get("event_type") == "simulation_ended":
                        events.append(event)
                    if event.get("event_type") == "round_result_recorded":
                        outcomes[event["round_number"]] = event["success"]
            if returncode or not events or set(outcomes) != set(range(1, rounds + 1)):
                raise RuntimeError(f"{name} did not finish cleanly; inspect {batch}/{name}/stdout.log")
            (directory / "summary.json").write_text(json.dumps({
                "rounds": rounds, "successes": sum(outcomes.values()),
                "success_by_round": outcomes,
            }, indent=2))
            status["state"] = "complete"
        except BaseException:
            status["state"] = "failed"
            raise
        finally:
            status_path.write_text(json.dumps(status, indent=2))
            results.commit()
        print(f"Completed {name}; logs in {batch}/{name}", flush=True)
    return batch


@app.local_entrypoint()
def main(condition: str = "all", seed: int = 42, rounds: int = 15, smoke_only: bool = False, judge_only: bool = False, judge_samples: int = 40, judge_model: str = ""):
    """Run with modal run --detach modal_app.py --condition all --seed 42."""
    from baselines import config

    for name in CONDITIONS if condition == "all" else [condition]:
        config(name, seed, rounds)
    if judge_only:
        report = judge_check.remote(judge_samples, judge_model)
        import json
        name = report["model"].replace("/", "--")
        output = ROOT / "results" / f"judge-validation-{name}-{judge_samples}.json"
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
    else:
        print("Saved batch:", run_baselines.remote(base_url, condition, seed, rounds))
