# SaveVeyru baselines on Modal

Qwen3.8-27B plays both roles using pinned GlossoGen. Both the GPU endpoint and
CPU runner live on Modal; your laptop can disconnect after a detached submission.
No preparation, scratchpads, swaps, or Experiment 2 interventions are included.

| Condition | Shared characters / round | Postmortem |
| --- | ---: | --- |
| `generous_on` | 2,000 | on |
| `tight_off` | 150 | off |
| `tight_on` | 150 | on |

Each invocation defaults to seeds 42 and 43 and 15 rounds, running every
condition/seed pair sequentially with fresh histories and separate outputs. The
paper runs 4 seeds per condition for open-weight models; two is our scaled-down
version, so every condition must use the same pair to stay comparable. One owner
runs each condition in their own Modal workspace, so `--owner` is required and is
recorded in the batch name and manifest.

## One-time setup

Run in this directory in WSL Bash. With uv installed:

```sh
uv venv --python 3.14
source .venv/bin/activate
uv pip install --python .venv/bin/python -r requirements.txt
uv run --no-project modal setup
uv run --no-project modal token info
```

Select the workspace containing your credits. In that workspace's Modal dashboard
create these named Secrets. Never commit keys or send them in chat.

| Secret name | Required entries |
| --- | --- |
| `glossogen-baseline-auth` | `VLLM_API_KEY`: a long random bearer token |
| `glossogen-judge` | `OPENAI_API_KEY`: your **Sail** API key (compatibility field name) |

Alternatively, after activating the project environment, use the helper. It
generates the bearer token or prompts privately for the judge key; neither value
is printed or placed in shell arguments. Existing Secrets are never overwritten.

```sh
python setup_secrets.py endpoint
python setup_secrets.py judge
```

Qwen's public checkpoint needs no Hugging Face token. Optionally add `HF_TOKEN`
to `glossogen-baseline-auth` for authenticated download limits. The runner gets
the same bearer secret automatically; no local `.env` or manual endpoint wiring.

SaveVeyru needs an action judge independently of the two Qwen agents. This setup
uses **DeepSeek-V4.1-Flash-1017 on Sail** via GlossoGen's `openai` (Responses)
provider and Sail's base URL. No OpenAI or Anthropic account is required. The
Secret field is called `OPENAI_API_KEY` solely for API compatibility. Judge
tokens consume Sail credits; Qwen GPU inference consumes Modal credits.

This is a deliberate departure from upstream's Haiku judge, so validate it before
games. Keep this judge identical in every condition. Unknown-model pricing and
weight classification in GlossoGen may not reflect Sail: use Sail billing and
the manifest for actual provider/model identity.

## Deploy, check, run

```sh
uv run --no-project modal run modal_app.py --judge-only --judge-samples 6
uv run --no-project modal deploy modal_app.py
uv run --no-project modal run modal_app.py --smoke-only
```

`--judge-only` runs the real GlossoGen treatment judge on a fixed, balanced
subset of upstream's golden labels (40 by default; six for a quick diagnostic),
saves a model/sample-specific JSON report in `results/`, and rejects accuracy
below a provisional 90% pilot gate. Calls run at most four at a time with an
aggregate 120-second timeout per example. It uses CPU and Sail;
it does not launch the Qwen GPU. Review disagreements and timeout/error behavior;
this small check is not evidence that the replacement matches the paper's judge.
Validate against the full released set before making strong replication claims.

The first endpoint request downloads/loads the pinned model and can take many
minutes. Smoke checks authenticated model identity and structured tool arguments.
It does not establish task competence or validate all experimental assumptions.

Start with one round, both seeds, to confirm wiring and layout:

```sh
uv run --no-project modal run --detach modal_app.py --condition tight_on --seeds 42,43 --rounds 1 --owner siyani
```

Inspect logs and results, then run the full baseline you own:

```sh
uv run --no-project modal run --detach modal_app.py --condition tight_on --seeds 42,43 --rounds 15 --owner siyani
```

Condition owners: `generous_on` Sanvi, `tight_off` Vedika, `tight_on` Siyani.
Pass `--condition all` only to run all three in one workspace.

Always redeploy after changing source/settings, and never redeploy mid-run.
Submit one batch at a time. The CPU runner permits one active container and queues
additional batches. No automatic simulation retries are configured.

## Results and shutdown

```sh
uv run --no-project modal volume ls glossogen-baseline-results
python download_results.py <BATCH_ID>
uv run --no-project modal app stop glossogen-baselines
```

The runner prints a batch ID of the form
`<utc>-<owner>-<condition>-r<rounds>-<short-uuid>`, so pooled batches are readable
and re-runs never collide. Layout:

```
results/20261126T0020Z-siyani-tight_on-r15-a1b2c3d4/
  manifest.json              settings, pins, owner, code_version, seeds
  tight_on/seed42/           config.json status.json summary.json stdout.log runs/
  tight_on/seed43/           same, independent run
```

`manifest.json` records `code_version` (the repo commit, suffixed `-dirty` if the
tree was modified) so results stay attributable to the code that produced them.
`summary.json` holds per-round `success`, `reason`, `round_ended` `trigger`, link
characters used, and peak input tokens, plus batch totals for tokens, thinking
characters, and link/postmortem characters. Results are committed to git, so pull
before running and push afterwards. Partial files are committed every 30
seconds and again at completion/failure. Abrupt termination may lose the last
commit interval. A clean CLI exit must include `simulation_ended` to be marked
complete. Inspect all round outcomes and inference/judge errors before accepting
data: completion does not imply game success or error-free model calls.

GPU inference keeps no warm replica (`min_containers=0`), scales to zero 120
seconds after the last request (`scaledown_window`), and is limited to one
two-H100 replica. A deployed app with no running container costs nothing, so
leaving it deployed between runs is not billed; only Volume storage accrues.
Stopping is still good hygiene when finished, and Volumes survive a stop. Configure
workspace usage budgets and net spend limits in Modal Usage & Billing. Two H100s
are approximately $7.90/hour GPU-only at the researched list price; CPU/RAM,
cold starts, and CPU runner add cost. Measure pilots before a seed sweep.
A detached batch may run up to 12 hours. Preserve failed attempts separately.

## Verified integration smoke test

On November 25, 2026, `generous_on`, seed 9001, one round completed successfully
using Qwen on two H100s and the provisional Sail Flash judge. Batch:
`20261126T002010Z-e4bd9e49`. The agents stabilized the Veyru, used 202 of 2,000
gameplay characters, and completed the postmortem. There were no recorded error
events, tool error results, or output-limit finishes. Gameplay took about 21
seconds once inference was ready; the complete simulation took about 50 seconds.
The separate cold start took several minutes. The GPU deployment was stopped
after the test. Redeploy before the next run.

That run predates the seeds/owner/timeout changes, so it verifies integration
only — not judge quality, not the current settings, and not the two tight-budget
conditions. On a six-example diagnostic Flash matched 4/6 gold labels. An older
report in `results/` records 5/6 for a `DeepSeek-V4-Pro-0813` identifier, but Sail
serves no DeepSeek Pro model and that name now returns `ModelNotFoundError`, so
treat the figure as unreproducible and do not cite it. Flash is used for both
gameplay and validation: one judge everywhere is what makes conditions
comparable. A 4/6-vs-5/6 gap on six examples is noise, so validate on the full
released label set before making any claim about success rates. The paper's
Haiku 4.5 judge scored 95.7% on a balanced 500-example set but needs Anthropic
access we do not have. No full baseline experiment has been collected.
GlossoGen's zero-dollar cost display does not account for Modal or this Sail model.

## Fixed settings and pilot choices

`study_settings.py` pins GlossoGen, model revision, vLLM, BF16, H100:2, 262,144
context tokens, the judge model, and `preserve_thinking`. `baselines.py` defines
all three configurations, including each one's wall-clock limits. Linux runner
dependencies are pinned in `runner-requirements.txt`.

Reasoning effort, thinking mode, and sampling are left at upstream/model defaults.
No separate thinking-token budget is imposed. Qwen3.8's native default is thinking
enabled with effort `xhigh`; leaving it unset does not select a lower effort.
The overall output cap is GlossoGen's default 16,384 tokens, including reasoning.
Check truncations in pilots. All settings are identical across conditions.

`preserve_thinking=true` keeps older reasoning in history across user turns. The
paper does **not** specify this setting either way, and it is not inherited from
upstream's experiments — upstream's vLLM serving example happens to disable it.
We enable it so the baselines share one history policy with the planned pre-game
and per-round-reflection ablations, which depend on reasoning persisting. Do not
describe this as matching the paper. Compaction is off, so watch context growth:
one smoke-test round alone peaked at 94,387 input tokens against a 262,144 limit.

Wall-clock limits track upstream's shipped presets rather than one global value:
`generous_on` gets 600 seconds per round and 240 for postmortem (upstream's
`knobs_baseline_budget_2000.json`), while both tight conditions get 300/300
(`knobs_default.json`). A 2,000-character budget takes far longer to spend than
150, so a uniform 300-second cap would end generous rounds by wall clock instead
of by communication budget. Inspect `trigger` values and context usage in pilots. MTP speculation follows upstream's example (three draft tokens).

Print a resolved config without Modal, credentials, or inference:

```sh
python baselines.py tight_off --seed 42
```

## References

- [GlossoGen](https://github.com/agencyenterprise/GlossoGen)
- [Pinned deployment example](https://github.com/agencyenterprise/GlossoGen/blob/1eac4fa51f65eb42ac7d5d1ffb0d199d6574e803/modal/serve_qwen3_8.py)
- [Self-hosting](https://agencyenterprise.github.io/GlossoGen/latest/local-inference-vllm-mlx/)
- [vLLM reasoning](https://docs.vllm.ai/en/v0.31.0/features/reasoning_outputs/)
- [Modal setup](https://modal.com/docs/guide/getting-started)
- [Modal pricing](https://modal.com/pricing)
- [Sail model catalog](https://docs.sailresearch.com/models)
- [Sail Responses/tool support](https://docs.sailresearch.com/support)

The optional GlossoGen UI can inspect downloaded runs from a separate Python 3.14
environment with the pinned dependency. It is not required to execute baselines.
