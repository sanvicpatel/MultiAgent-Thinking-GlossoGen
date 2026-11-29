"""Evaluate protocol agreement with the upstream commit that introduced it."""

import modal

from modal_app import judge_auth, results, runner_base
from study_settings import SETTINGS

AGREEMENT_COMMIT = "15617282b14aef87647ce6fafa6ed38c4b1ade46"
AGREEMENT_MAX_TOKENS = 12_288
AGREEMENT_REQUEST_TIMEOUT = 600
AGREEMENT_JOB_TIMEOUT = 2_100
AGREEMENT_INSTRUCTIONS = (
    "Return the requested structured result directly. Keep the summary brief. "
    "Use one short sentence per explanation and only the strongest references "
    "needed to support each step. Apply the protocol agreement criteria as written."
)
app = modal.App("glossogen-protocol-agreement")
image = runner_base.pip_install(
    f"glossogen @ git+https://github.com/agencyenterprise/GlossoGen.git@{AGREEMENT_COMMIT}",
    extra_options="--no-deps",
).add_local_python_source("modal_app", "baselines", "study_settings")


@app.function(
    image=image, secrets=[judge_auth], volumes={"/results": results},
    timeout=AGREEMENT_JOB_TIMEOUT,
)
def evaluate(target: str, save: bool, request_timeout: int = AGREEMENT_REQUEST_TIMEOUT,
             reasoning_effort: str = "none"):
    import json
    import os
    import shutil
    import subprocess
    from pathlib import Path
    from tempfile import TemporaryDirectory

    root = Path("/results").resolve()
    seed = (root / target).resolve()
    if not seed.is_relative_to(root):
        raise ValueError("Pass a seed directory on the results volume")
    events, = (seed / "runs").rglob("veyru.jsonl")
    os.environ["OPENAI_BASE_URL"] = SETTINGS["judge_base_url"]
    with TemporaryDirectory() as tmp:
        run = Path(tmp) / events.parent.name
        run.mkdir()
        for filename in ("veyru.jsonl", "config.json"):
            source = events.parent / filename
            if source.is_file():
                shutil.copyfile(source, run / filename)
        evaluation_timeout = 3 * request_timeout + 30
        extra_body = {"instructions": AGREEMENT_INSTRUCTIONS}
        if reasoning_effort != "provider-default":
            extra_body["reasoning"] = {"effort": reasoning_effort}
        try:
            subprocess.run([
                "glossogen", "evaluate", "veyru", "--run-dir", str(run),
                "--metrics", "protocol_agreement", "--model", SETTINGS["judge_model"],
                "--provider", "openai",
                "--judge-settings", json.dumps({
                    "timeout": request_timeout, "max_tokens": AGREEMENT_MAX_TOKENS,
                    "extra_body": extra_body,
                }),
            ], check=True, timeout=evaluation_timeout)
        except subprocess.TimeoutExpired:
            raise TimeoutError(
                f"Protocol agreement for {target} did not finish within "
                f"{evaluation_timeout}s. No new score was saved."
            ) from None
        report = run / "veyru_report.json"
        measurements = json.loads(report.read_text())["measurements"]
        measurement, = [m for m in measurements if m["metric_name"] == "protocol_agreement"]
        sidecar = run / "protocol_agreement.json"
        json.loads(sidecar.read_text())
        if save:
            shutil.copyfile(report, seed / "protocol_agreement_report.json")
            shutil.copyfile(sidecar, seed / sidecar.name)
            results.commit()
        return {"score": measurement["score"], "summary": measurement["summary"]}


@app.local_entrypoint()
def main(target: str, save: bool = False, request_timeout: int = AGREEMENT_REQUEST_TIMEOUT,
         reasoning_effort: str = "none"):
    if not 1 <= request_timeout <= AGREEMENT_REQUEST_TIMEOUT:
        raise ValueError(f"--request-timeout must be between 1 and {AGREEMENT_REQUEST_TIMEOUT} seconds")
    if reasoning_effort not in {"none", "low", "provider-default"}:
        raise ValueError("--reasoning-effort must be none, low, or provider-default")
    print(evaluate.remote(target, save, request_timeout, reasoning_effort))
