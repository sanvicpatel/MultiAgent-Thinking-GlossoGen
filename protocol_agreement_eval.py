"""Evaluate protocol agreement with the upstream commit that introduced it."""

import modal

from modal_app import judge_auth, results, runner_base
from study_settings import SETTINGS

AGREEMENT_COMMIT = "15617282b14aef87647ce6fafa6ed38c4b1ade46"

# The judge's structured answer is small: short names, one-sentence meanings,
# one or two sentence explanations, and references like "R3.12", one to four per
# step. The verbatim message text in the sidecar is filled in locally from the
# event log rather than written by the judge. So the answer itself never
# approaches a cap this size; only reasoning tokens do, and max_tokens counts
# those too. This number is the upstream remedy for a truncated structured
# answer, and the upstream default is no cap at all.
AGREEMENT_MAX_TOKENS = 65_536

# Reasoning is bounded instead of the output. Left unbounded this judge spends
# well over ten minutes on even a trivial prompt, so the binding constraint is
# the clock, not the token cap. "low" is still real reasoning, and with the
# output cap far above anything the answer needs, the truncation behind the
# earlier token errors cannot recur.
AGREEMENT_THINKING = "low"

AGREEMENT_REQUEST_TIMEOUT = 900
AGREEMENT_JOB_TIMEOUT = 3_600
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
             thinking: str = AGREEMENT_THINKING):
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
        # `instructions` is not a chat-completions parameter, and Sail drops
        # unknown body fields without complaining, so the text sent that way
        # never reached the judge. `thinking` is the supported judge setting and
        # pydantic-ai translates it for the provider.
        judge_settings = {"timeout": request_timeout, "max_tokens": AGREEMENT_MAX_TOKENS}
        if thinking != "provider-default":
            judge_settings["thinking"] = thinking
        try:
            subprocess.run([
                "glossogen", "evaluate", "veyru", "--run-dir", str(run),
                "--metrics", "protocol_agreement", "--model", SETTINGS["judge_model"],
                "--provider", "openai",
                "--judge-settings", json.dumps(judge_settings),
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
         thinking: str = AGREEMENT_THINKING):
    if not 1 <= request_timeout <= AGREEMENT_REQUEST_TIMEOUT:
        raise ValueError(f"--request-timeout must be between 1 and {AGREEMENT_REQUEST_TIMEOUT} seconds")
    if thinking not in {"minimal", "low", "medium", "high", "provider-default"}:
        raise ValueError("--thinking must be minimal, low, medium, high, or provider-default")
    # Whichever level is chosen has to be the same for every run that gets
    # compared, the way the judge model itself is held fixed. A judged score
    # produced at two different reasoning levels is not one measurement.
    print(evaluate.remote(target, save, request_timeout, thinking))
