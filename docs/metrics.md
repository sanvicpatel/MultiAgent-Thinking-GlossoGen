# Metrics

## Team handoff

Pull the evaluation changes before running these steps. Score the finished
15-round runs for seeds 42–45. The four ablation assignments are listed in
[RESULTS.md](../RESULTS.md). For the main comparison, also score the four
matched `tight_off` baseline runs with the expanded suite. Check
`RESULTS.md` for each seed's actual batch ID, especially for conditions
split across batches.

1. Run the [default suite](#how-to-run-them). It already includes
   `communication_open_coding`. Download the default reports before running
   a different metric pass on those seeds.
2. Run [protocol agreement](#protocol-metrics) for each seed with
   `--reasoning-effort provider-default --save`. Check that both agreement
   JSONs were saved for every seed.
3. Deploy Qwen if needed and run the [probe passes](#protocol-metrics) in
   order. Use two replicas and the full question bank. Start with
   `--probe-round 2` (history through round 1), then omit the cutoff
   (history through round 15). Check for 56 unique responses per seed per
   cutoff. Save the final protocol export separately from the default export.
4. Share the default and protocol exports, keeping the batch ID, condition,
   and seed in the folder path. For ontology consolidation, the coordinator
   needs the source seed directories with `veyru.jsonl` and
   `communication_open_coding.json` together in each run directory.
5. Once all 20 source runs are ready (16 ablation runs plus four matched
   baseline runs), one person consolidates `study-v1.json` and shares that
   exact file. Everyone then runs only `communication_feature_presence`
   with `--ontology-path veyru/_ontology/study-v1.json` and saves it as a
   third export.

Sanvi's four high-thinking reflection seeds already have the default and
probe outputs. Re-score agreement for all four seeds (42–45) because their
saved reports used `none`, then re-download the protocol export.
Postmortem timeout is N/A for `tight_off`, and probe agent-pair similarity
is N/A for the one-observer, one-engineer setup.



They are GlossoGen's own metrics. They read a finished run's event log, so they
need no new games and no GPU.

## Results

Twelve baseline runs: three conditions x seeds 42-45, 15 rounds each. Every
cell is the mean over the four seeds.

| Metric | `generous_on` | `tight_on` | `tight_off` |
| --- | ---: | ---: | ---: |
| Link budget / postmortem | 2,000 / on | 150 / on | 150 / off |
| `round_success` | 0.73 | 0.40 | 0.13 |
| `round_ended_idle` | 3.00 | 7.00 | 9.50 |
| `round_ended_timeout` | 0.00 | 0.25 | 1.00 |
| `mean_chars_per_round` | 844.3 | 124.4 | 142.3 |
| `mean_chars_per_message` | 114.9 | 21.2 | 32.3 |
| `message_entropy` | 4.33 | 3.18 | 3.55 |
| `gzip_compression_ratio` | 0.86 | 1.23 | 1.19 |
| `perplexity` | 5.72 | 6.78 | 6.43 |
| `shorthand_codes` | 13.75 | 13.75 | 10.50 |
| `dialog_count` | 0.62 | 0.34 | 1.08 |
| `retransmission_request_count` | 0.00 | 0.00 | 0.01 |
| `content_filter_refusal` | 0.00 | 0.00 | 0.00 |

`tight_on` and `tight_off` share a budget and differ only in whether the
postmortem channel is enabled, so comparing those two columns isolates the
postmortem's effect. `generous_on` is the easy condition and mainly shows what
unconstrained behaviour looks like.

## What each metric is, what it showed, and why it is here

### `round_success`
Fraction of rounds the scenario judged successful.

0.73 / 0.40 / 0.13. Removing the postmortem at a fixed budget cuts success to
roughly a third.

Included as a cross-check: it must agree with the success count our own
`summary.json` computes, which confirms both are reading the event log the same
way. It agrees in all twelve runs.

### `round_ended_idle` and `round_ended_timeout`
Rounds per 15 that ended because every agent stopped acting, or because the
clock ran out.

Idle rounds rise 3.0 -> 7.0 -> 9.5 as conditions get harder, and track failure
more closely than any other measure here.

Included because these separate two failures that a success rate merges. A
round lost to spending the character budget is a communication failure, which
is what the study manipulates. A round lost because the agents ran out of ideas
and went quiet is a reasoning failure, which no budget or shorthand can fix.
Seed 45 is mostly the second kind in every condition, and pooling the two hides
that.

### `mean_chars_per_round` and `mean_chars_per_message`
Characters sent on the comm link, averaged over rounds and over messages.

Both tight conditions spend nearly all of their 150 characters, so per-round
totals barely separate them (124 vs 142). Per-message length separates them
clearly: **21.2 with the postmortem against 32.3 without**, and shorter in all
four matched seeds.

Included because they are the compression numbers, they are directly comparable
to the figures the GlossoGen paper reports, and the two together distinguish
*fewer messages* from *shorter messages*, which are different strategies. Here
the difference is message length, not message count.

### `message_entropy`
Shannon entropy of a message's characters, in bits per character. Lower means
more repetitive.

4.33 / 3.18 / 3.55. The postmortem group is **3.18 against 3.55** at the same
budget, and lower or equal in all four matched seeds.

Included because a negotiated code should show up as text that reuses the same
symbols, independently of any model's opinion. Lower entropy alongside shorter
messages is the signature of a systematic scheme rather than ad-hoc
abbreviation.

### `gzip_compression_ratio`
Per-message DEFLATE ratio. Lower means more compressible.

0.86 / 1.23 / 1.19. Both tight conditions read above 1.0 because their messages
are too short for compression to pay for its own framing overhead.

Included as a check on `message_entropy`, but at a 150-character budget it is
measuring message length more than structure, so it carried little signal here.

### `perplexity`
Mean per-token surprisal under GPT-2, in nats. Lower means more like ordinary
English.

5.72 / 6.78 / 6.43. Both tight conditions drift away from ordinary English;
they do not separate from each other.

Included because it is the predictability measure the paper reports, so it is
the comparability hook to published numbers.

### `shorthand_codes`
A model reads each round's transcript and reports whether it contains
abbreviation systems or symbol-to-meaning mappings. The score is the number of
rounds containing them, out of 15.

13.75 / 13.75 / 10.50, ranging 5-15 across runs. It separates the two tight
conditions, but it is **identical between `generous_on` and `tight_on`**, so it
cannot by itself support a claim that compression appeared because of budget
pressure: agents with a 2,000-character budget invented codes just as often.

Included because it is the closest available answer to "did a convention
form", and without it that claim would rest on reading logs by hand. Use it as
supporting evidence rather than a headline.

### `dialog_count` and `retransmission_request_count`
From `dialog_retransmission`: clarification and coordination messages per
round, and explicit "please resend" requests per round.

`dialog_count` is **0.34 with the postmortem against 1.08 without** at the same
budget, higher without it in three of four matched seeds. This is the clearest
single result in the set. `retransmission_request_count` is approximately zero
in all twelve runs and carries no signal in this scenario.

Included because compression only helps if the receiver understands it. Two
agents can both abbreviate heavily and still fail, each using a private scheme
the other cannot decode; the cost of that shows up here as questions. Heavy
compression together with high dialog counts means compression without
agreement, which is a different finding from compression that works.

Both come from a model and are averaged over three replicas, so they are not
bit-reproducible.

### `content_filter_refusal`
Provider content-filter refusals. Zero in all twelve runs, as expected.

Included because a refusal would otherwise look like an agent choosing not to
act, and so would be miscounted as an idle round.

## What the twelve runs say

At a fixed 150-character budget, the postmortem channel produces shorter
messages (21.2 vs 32.3), lower character entropy (3.18 vs 3.55) and a third of
the clarification traffic (0.34 vs 1.08), and nearly triples success (0.40 vs
0.13). Three independent measures agree, each holds across matched seeds, and
together they describe a mechanism rather than only an outcome: the postmortem
group built a code their partner could read, and the group without it
abbreviated into mutual confusion.

One limit worth stating. Nothing here proves the two agents held the *same*
convention. Low entropy with few clarifications is strong circumstantial
evidence, but it is circumstantial.

## How to run them

Run from the repo root in WSL with `uv` and an authenticated Modal workspace.
The examples use the Modal environment `main`. The evaluation app attaches
`glossogen-judge` (Sail key in `OPENAI_API_KEY`) and
`glossogen-baseline-auth` (vLLM key in `VLLM_API_KEY`). Keep the configured
Sail judge, `DeepSeek-V4.1-Flash-1017`, fixed across all conditions. The
evaluation CLI constructs a judge even for deterministic metrics.

The evaluation functions launch from the current checkout with `modal run`.
Only protocol probes need the deployed Qwen endpoint in that workspace.
Other metric passes use CPU containers and the saved logs.
If the endpoint was stopped or has not been deployed, start it before the
first probe pass:

```sh
uv run --no-project --with-requirements requirements.txt \
  modal deploy --env main modal_app.py
```

Targets are comma-separated seed directories on the
`glossogen-baseline-results` volume, in `<batch>/<condition>/seed<N>` form.
Use the seed's actual batch ID if it differs from the other seeds. For example,
all four of Sanvi's reflection seeds are in one batch:

```sh
batch=20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf
targets="$batch/tight_off/seed42,$batch/tight_off/seed43,$batch/tight_off/seed44,$batch/tight_off/seed45"

uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets"
```

This runs the original default metrics, both English n-gram metrics, slang,
neologisms, language repetition, open coding, and postmortem timeout when
applicable. Run this pass once per seed. It produces the open-coding sidecars
needed for the shared ontology, so a separate open-coding pass is only needed
for seeds whose sidecar is missing. Protocol agreement and probes have their
own commands below. Hold feature presence until the team shares the ontology.

Each seed gets its own evaluator. Wait for the printed outcomes and check
`exit=0` and the report's actual measurement names. An exit code alone does
not verify that an optional metric applied or that every probe call succeeded.
The two-round postmortem-off default smoke returned 18 measurements.

Results already on your own workspace's volume are ready to evaluate. For
seeds that arrived only through git or another workspace, upload each full
seed folder to its original batch-relative path before evaluation. The folder
must include `runs/veyru/<timestamp>/veyru.jsonl` and, for private-thinking
runs, `private_phases.jsonl` next to `summary.json`.

```sh
uv run --no-project --with-requirements requirements.txt modal volume put --env main \
  glossogen-baseline-results "$local_seed_dir" "/$target"
```

Each pass writes `veyru_report.json` in the run directory and next to
`summary.json`. A later `--metrics` pass replaces that report. Download each
report you want to keep before starting a different pass on the same seeds.
Use a separate output folder per pass to avoid replacing a local copy:

```sh
MODAL_ENVIRONMENT=main uv run --no-project --with-requirements requirements.txt \
  python download_results.py "$batch" --output results/metric_exports/default
```

The download includes metric sidecars, private notes, and run logs. Probe and
ontology outputs have their own filenames. The protocol-agreement command saves
separate report and evidence files and leaves `veyru_report.json` alone.

## Additional metrics

The default evaluation also runs `slang_emergence`, `neologism`,
`language_repetition`, `communication_open_coding`, and
`postmortem_ended_timeout`. The baseline table above predates these additions.
The first three use extra judge calls. Postmortem timeout is absent from the
report for postmortem-off runs and should be reported as N/A.

Feature presence requires a shared ontology. Run the following from the repo
root in WSL. Set `targets` to the comma-separated batch-relative seed folders
on the Modal results volume.

```sh
# Generate open-coding sidecars. Skip this step if all targets already have them.
uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets" --metrics communication_open_coding

# Wait for open coding to finish, then consolidate the selected runs once.
uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets" --consolidate-ontology study-v1

# Score feature presence with the shared ontology after the other passes.
uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets" --metrics communication_feature_presence \
  --ontology-path veyru/_ontology/study-v1.json
```

The last command scores only feature presence. Download it to a separate
`results/metric_exports/feature_presence` folder using the usual download
command. Consolidation and feature-presence scoring use the same configured
Sail judge as open coding.

For team comparisons, consolidate once using the team-agreed set of source
runs. For the main thinking comparison use 16 ablation seeds plus four matched
`tight_off` baseline seeds, including failed gameplay runs. Include
`tight_on` and `generous_on` before consolidation only if they will also be
compared using feature presence. The consolidating workspace must have all
source seed folders and their `communication_open_coding.json` sidecars, which
live next to `veyru.jsonl`. The generated file is
`veyru/_ontology/study-v1.json` on the
`glossogen-baseline-results` volume. Everyone passes that exact relative path
to `--ontology-path`. If teammates use different Modal workspaces, share the
generated JSON and upload the identical file to each workspace's results
volume at `/veyru/_ontology/study-v1.json`. Use a new version name if the
categories change.

```sh
# Run once in the workspace where the team consolidated the ontology.
uv run --no-project --with-requirements requirements.txt modal volume get --env main \
  glossogen-baseline-results /veyru/_ontology/study-v1.json ./study-v1.json

# Run in each other workspace after receiving that same file.
uv run --no-project --with-requirements requirements.txt modal volume put --env main \
  glossogen-baseline-results ./study-v1.json /veyru/_ontology/study-v1.json
```

The two English n-gram metrics are included in the defaults. Both use the
WikiText-2 raw training Parquet file pinned in `evaluation_cli.py` and the
original GlossoGen scoring functions.

## Protocol metrics

Run protocol agreement on one saved seed directory with the separate evaluator
pinned to upstream commit `15617282b14a`:

```sh
uv run --no-project --with-requirements requirements.txt modal run --env main \
  protocol_agreement_eval.py --target "$target" --reasoning-effort provider-default --save
```

This saves `protocol_agreement_report.json` and `protocol_agreement.json` next
to the seed summary. The gameplay image uses the original pin. For all seeds
in `targets`, run from WSL:

```sh
IFS=, read -r -a seeds_to_score <<< "$targets"
for target in "${seeds_to_score[@]}"; do
  uv run --no-project --with-requirements requirements.txt modal run --env main \
    protocol_agreement_eval.py --target "$target" --reasoning-effort provider-default --save || break
done
```

Protocol agreement sends the whole saved transcript to Sail in one structured
judge request. The one-round smoke passed, but a 15-round request hit the old
120-second timeout. Longer retries returned HTTP 200 but raised
`OutputTokenLimitExceeded` at both 8,192 and 24,576 tokens, without a
structured result. The team configuration requests brief evidence
explanations, caps output at 12,288 tokens, and allows 600 seconds per
Sail request. The explicit `--reasoning-effort provider-default` flag
omits the reasoning field so Sail chooses its default for the model.
Include the flag because the script's own default is `none`.
These settings apply only to protocol agreement.

The provider-default test passed on Sanvi's full 15-round seed 42.
It was a comparison test, so the saved `none` report was preserved.
Re-score any agreement reports produced at another effort before
including them in the team comparison. For experiments with effort
settings, omit `--save` to preserve existing reports.

The loop stops at the first failure. Resume at that seed after recovery.
Check for the printed `score` and both saved JSON files. A timeout or an
output-limit error leaves the score missing. Sail pricing lookup warnings are
separate from these errors and can appear even when scoring succeeds.

For probes, keep the deployed Qwen endpoint available in the same Modal
environment and use the evaluation CLI:

```sh
uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets" \
  --metrics protocol_probe,protocol_probe_replica_self_similarity \
  --probe-replicas 2 --probe-round 2
```

The cutoff is exclusive, so `--probe-round 2` probes after round 1. Omit it to
use the full run. The evaluator restores valid carried notes from
`private_phases.jsonl` to their owner's history and skips invalid handoffs.
Transfer that file alongside the game logs when uploading a private-thinking
run from another workspace. Use the same cutoffs and replicas across conditions.
The evaluator checks Qwen readiness before probing. To smoke-test with fewer
calls, use `--probe-questions-per-role 1` on a separate copy of a saved run.
Agent-pair similarity needs two agents answering the same role-specific
question and is N/A for the standard one-observer, one-engineer runs.
For `protocol_probe_cutoff_trajectory`, collect responses at two or more
distinct cutoffs before scoring. Upstream appends probe rows, so avoid probing
the same cutoff twice in the same run directory.

For example, once the round-1 cutoff pass above finishes, this adds the
full-history cutoff and scores trajectory and self-similarity:

```sh
uv run --no-project --with-requirements requirements.txt modal run --detach --env main \
  modal_app.py --evaluate "$targets" \
  --metrics protocol_probe,protocol_probe_replica_self_similarity,protocol_probe_cutoff_trajectory \
  --probe-replicas 2
```

Coordinate the cutoffs and replica count with the team before collecting
production probes. With the full SaveVeyru question bank and two replicas,
expect 56 response rows per seed per cutoff. Check the reported count and
`protocol_probe_responses.jsonl` for missing responses rather than relying
on the process exit code. The smoke limit of one question per role expects
four rows, and both roles returned their rows after the readiness check.

After both probe passes finish, download the agreement and probe outputs:

```sh
MODAL_ENVIRONMENT=main uv run --no-project --with-requirements requirements.txt \
  python download_results.py "$batch" --output results/metric_exports/protocol
```

If your seeds span multiple batches, repeat the download for each batch ID
for both the default and protocol exports.

## Excluded, and why

| Metric | Reason |
| --- | --- |
| `round_success_after_resume`, `protocol_learned_after_swap` | Require runs configured with an agent swap. We do not run swaps. |

## A caution about the round judge

GlossoGen documents a fixed bug in which agents passed rounds by pasting their
shorthand into the stabilization action, and the judge decoded it against the
ground-truth procedure and accepted it. Their write-up reports 5,484
previously-accepted pairs flipping to rejected once fixed, and that any Veyru
baseline whose agents leaned on shorthand had been over-credited.

Our runs use the fixed judge. Its explanations invoke the "naive-reader" test,
which only the corrected prompt does, so the success rates above are not
inflated.

The fix has a consequence for reading results. The corrected judge requires the
action text to carry every parameter in plain English, so shorthand pasted into
the action is rejected even when the agents understood each other perfectly.
Shorthand belongs on the comm link; the action must be written out. An
intervention that improves the agents' code can therefore look like a failure if
the agents also start writing that code into their actions. When comparing
conditions, separate rejections caused by a wrong procedure from rejections
caused by a correct procedure written in code.
