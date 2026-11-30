# SaveVeyru results

Each seed cell shows successful stabilizations out of 15 rounds. Link budgets
are shared by both agents each round. A dash indicates an unreported value.

Production artifacts live under `results/<setting>/seed<N>/`. Each setting's
`sources.json` maps paths to the original owner and Modal target. Original batch
manifests live under `batches/<short-id>/`. Alternate runs stay under
`attempts/`, including [Siyani’s generous seed 45 rerun](results/generous-on/attempts/seed45-siyani-4e1052ba)
and [Siddhi’s interrupted seed 44](results/pregame-reflect-t256/attempts/seed44-siddhi-76eed862).
The primary generous seed 45 still supplies the gameplay and probe outcomes.
Smoke runs live under [results/smokes](results/smokes).

## Baselines

| Condition | Owner | Link budget | Postmortem | Seed 42 | Seed 43 | Seed 44 | Seed 45 | Total | Modal cost | Sail cost |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `generous_on` | Sanvi | 2,000 | On | 15/15 | 15/15 | 13/15 | 1/15 | **44/60** | — | — |
| `tight_on` | Siyani | 150 | On | 4/15 | 13/15 | 2/15 | 5/15 | **24/60** | $20 | — |
| `tight_off` | Vedika | 150 | Off | 2/15 | 1/15 | 1/15 | 4/15 | **8/60** | $27 | $0.13 |

### Reported link usage

| Condition | Seed | Average link characters per round |
| --- | ---: | ---: |
| `generous_on` | 42 | 717 |
| `generous_on` | 43 | 761 |

## Private thinking experiments

[Experiment plan and run commands](PRIVATE_THINKING_PLAN.md)

### Run outcomes

| Owner | Mode | Thinking cap per call | Seed | Successes / rounds | Avg. link characters | Batch ID |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Sanvi | `pregame_reflect` | 2,048 | 42 | 0/15 | 80.9 | [0aced1bf](results/pregame-reflect-t2048/seed42) |
| Sanvi | `pregame_reflect` | 2,048 | 43 | 0/15 | 149.0 | [0aced1bf](results/pregame-reflect-t2048/seed43) |
| Sanvi | `pregame_reflect` | 2,048 | 44 | 0/15 | 116.8 | [0aced1bf](results/pregame-reflect-t2048/seed44) |
| Sanvi | `pregame_reflect` | 2,048 | 45 | 0/15 | 146.9 | [0aced1bf](results/pregame-reflect-t2048/seed45) |
| Sanvi | `pregame_reflect` | 2,048 | **Total** | **0/60** | 123.4 | — |
| Siddhi | `pregame_reflect` | 256 | 42 | 1/15 | 145.4 | [fd98fe1a](results/pregame-reflect-t256/seed42) |
| Siddhi | `pregame_reflect` | 256 | 43 | 1/15 | 154.0 | [76eed862](results/pregame-reflect-t256/seed43) |
| Siddhi | `pregame_reflect` | 256 | 44 | 0/15 | 146.7 | [b19b6c60](results/pregame-reflect-t256/seed44) |
| Siddhi | `pregame_reflect` | 256 | 45 | 0/15 | 55.9 | [b19b6c60](results/pregame-reflect-t256/seed45) |
| Siddhi | `pregame_reflect` | 256 | **Total** | **2/60** | 125.5 | — |
| Siyani | `pregame` | 2,048 | 42 | 1/15 | 135.6 | [6f931c44](results/pregame-t2048/seed42) |
| Siyani | `pregame` | 2,048 | 43 | 0/15 | 148.3 | [6f931c44](results/pregame-t2048/seed43) |
| Siyani | `pregame` | 2,048 | 44 | 0/15 | 137.9 | [6f931c44](results/pregame-t2048/seed44) |
| Siyani | `pregame` | 2,048 | 45 | 3/15 | 145.1 | [6f931c44](results/pregame-t2048/seed45) |
| Siyani | `pregame` | 2,048 | **Total** | **4/60** | 141.8 | — |
| Vedika | `pregame` | 256 | 42 | 3/15 | 138.4 | [a9411d6c](results/pregame-t256/seed42) |
| Vedika | `pregame` | 256 | 43 | 0/15 | 145.0 | [468183fb](results/pregame-t256/seed43) |
| Vedika | `pregame` | 256 | 44 | 0/15 | 155.4 | [468183fb](results/pregame-t256/seed44) |
| Vedika | `pregame` | 256 | 45 | 2/15 | 139.7 | [468183fb](results/pregame-t256/seed45) |
| Vedika | `pregame` | 256 | **Total** | **5/60** | 144.6 | — |

### Convention and thinking measures

Token pairs are shown in observer / engineer order. Note tokens count text
carried into gameplay. Vedika had one invalid handoff in eight calls (seed 44,
observer). Siyani had none in eight. The 256 cap bound on every call; the 2,048
cap bound on two of eight, so the two arms differ in thinking used, not only in
thinking offered.

Siddhi's `pregame_reflect` run makes 30 private calls per seed (1 pregame +
14 rounds of reflection, per agent), far more than the pregame-only runs'
2 calls per seed, so its invalid-handoff counts are not directly comparable
to the "X in eight" framing above. Invalid handoffs totaled 3, 6, 3, and 1 out
of 30 calls across seeds 42, 43, 44, and 45 respectively — the pregame-round
thinking tokens below are from the first (round-1) call only, same as the
other rows.

| Owner | Mode | Thinking cap per call | Seed | Pregame agreement | Round-1 use | Later reuse | Actual thinking tokens | Note tokens |
| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | 42 | — | — | — | 411 / 1,772 | 32 / 71 |
| Sanvi | `pregame_reflect` | 2,048 | 43 | — | — | — | 1,469 / 980 | 57 / 64 |
| Sanvi | `pregame_reflect` | 2,048 | 44 | — | — | — | 1,340 / 1,065 | 59 / 78 |
| Sanvi | `pregame_reflect` | 2,048 | 45 | — | — | — | 1,248 / 1,557 | 33 / 37 |
| Siddhi | `pregame_reflect` | 256 | 42 | — | — | — | 255 / 255 | 62 / 0 |
| Siddhi | `pregame_reflect` | 256 | 43 | — | — | — | 255 / 255 | 56 / 51 |
| Siddhi | `pregame_reflect` | 256 | 44 | — | — | — | 255 / 255 | 73 / 0 |
| Siddhi | `pregame_reflect` | 256 | 45 | — | — | — | 255 / 255 | 57 / 45 |
| Siyani | `pregame` | 2,048 | 42 | — | — | — | 411 / 1,196 | 32 / 73 |
| Siyani | `pregame` | 2,048 | 43 | — | — | — | 390 / 2,047 | 36 / 109 |
| Siyani | `pregame` | 2,048 | 44 | — | — | — | 1,305 / 587 | 59 / 27 |
| Siyani | `pregame` | 2,048 | 45 | — | — | — | 402 / 2,047 | 54 / 86 |
| Vedika | `pregame` | 256 | 42 | — | — | — | 255 / 255 | 65 / 80 |
| Vedika | `pregame` | 256 | 43 | — | — | — | 255 / 255 | 34 / 72 |
| Vedika | `pregame` | 256 | 44 | Unavailable (invalid handoff) | — | — | 255 / 255 | 0 / 70 |
| Vedika | `pregame` | 256 | 45 | — | — | — | 255 / 255 | 64 / 46 |

## Metric coverage

Each setting has four primary seeds, 42–45. The first category groups the
original baseline fields and the later additions to the default suite.
Protocol probes and centrally judged protocol agreement are separate categories.

| Setting | Owner | Default suite | Protocol probes | Protocol agreement |
| --- | --- | --- | --- | --- |
| [generous-on](results/generous-on) | Sanvi | 3/4 complete. Seed 45 has the add-on report only | 4/4 | 9/12 calls. Seed 45 rerun unjudgeable |
| [tight-off](results/tight-off) | Vedika | 4/4 | 4/4 | 12/12 calls |
| [tight-on](results/tight-on) | Siyani | Original reports for all four. Expanded metrics missing | 0/4 | 12/12 calls |
| [pregame-t256](results/pregame-t256) | Vedika | 4/4 | 4/4 | 12/12 calls |
| [pregame-t2048](results/pregame-t2048) | Siyani | 4/4 | 0/4 | 12/12 calls |
| [pregame-reflect-t256](results/pregame-reflect-t256) | Siddhi | 4/4 | 0/4 | 12/12 calls |
| [pregame-reflect-t2048](results/pregame-reflect-t2048) | Sanvi | 4/4 | 4/4 | 12/12 calls |

Default completion requires 18 measurements for postmortem-off runs and 19
for postmortem-on runs. Probe completion requires 56 unique nonempty responses
at each of two cutoffs. Feature presence awaits the shared ontology. Agent-pair
probe similarity and swap metrics are N/A for this study.

### Default suite

Values are seed means over the available reports. Where coverage is partial,
`(n)` gives the number of seeds contributing. A dash indicates no applicable
or available value. See the [metric definitions](docs/metrics.md) for units.

| Metric | Suite | generous-on | tight-off | tight-on | pregame-t256 | pregame-t2048 | pregame-reflect-t256 | pregame-reflect-t2048 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `round_success` | Original | 0.956 (n=3) | 0.133 | 0.4 | 0.0833 | 0.0667 | 0.0333 | 0 |
| `round_ended_idle` | Original | 0 (n=3) | 9.5 | 7 | 9 | 11 | 5.75 | 6 |
| `round_ended_timeout` | Original | 0 (n=3) | 1 | 0.25 | 1.25 | 0.25 | 3.75 | 5.25 |
| `content_filter_refusal` | Original | 0 (n=3) | 0 | 0 | 0 | 0 | 0 | 0 |
| `mean_chars_per_round` | Original | 766 (n=3) | 142 | 124 | 145 | 142 | 126 | 123 |
| `mean_chars_per_message` | Original | 125 (n=3) | 32.3 | 21.2 | 33.3 | 33.7 | 32 | 31.4 |
| `message_entropy` | Original | 4.33 (n=3) | 3.55 | 3.18 | 3.53 | 3.58 | 3.73 | 3.36 |
| `gzip_compression_ratio` | Original | 0.834 (n=3) | 1.19 | 1.23 | 1.12 | 1.12 | 1.08 | 1.21 |
| `perplexity` | Original | 5.62 (n=3) | 6.43 | 6.78 | 6.75 | 6.6 | 6.61 | 6.61 |
| `shorthand_codes` | Original | 13.3 (n=3) | 10.2 | 13.8 | 9.25 | 10.5 | 6.25 | 7 |
| `dialog_count` | Original | 0.207 (n=3) | 1.1 | 0.339 | 1.21 | 1.04 | 1.45 | 1.03 |
| `retransmission_request_count` | Original | 0 (n=3) | 0.00556 | 0 | 0.05 | 0.194 | 0.05 | 0.00926 |
| `english_ngram_surprisal` | Extended | 2.91 | 3.66 | — | 3.3 | 3.5 | 3.33 | 3.47 |
| `english_ngram_backoff_surprisal` | Extended | 2.91 | 3.05 | — | 3.06 | 3.08 | 3.12 | 3.1 |
| `slang_emergence` | Extended | 4.25 | 1.5 | — | 0 | 3 | 3.25 | 1.25 |
| `neologism` | Extended | 0.75 | 0 | — | 0 | 0 | 0 | 0 |
| `language_repetition` | Extended | 1.05 | 1.02 | — | 1.02 | 1.01 | 1.01 | 1.01 |
| `communication_open_coding` | Extended | 18.5 | 16.5 | — | 14 | 17.8 | 17 | 16.5 |
| `postmortem_ended_timeout` | Extended | 0 | — | — | — | — | — | — |

### Seed detail for `pregame-reflect-t256`

Scored with the expanded default suite (18 measurements), separate from
protocol agreement below. `postmortem_ended_timeout` is absent/N/A for all
four seeds, as expected for `tight_off`.

| Metric | Seed 42 | Seed 43 | Seed 44 | Seed 45 |
| --- | ---: | ---: | ---: | ---: |
| `round_success` | 1/15 | 1/15 | 0/15 | 0/15 |
| `round_ended_idle` | 9/15 | 4/15 | 9/15 | 1/15 |
| `round_ended_timeout` | 1/15 | 0/15 | 2/15 | 12/15 |
| `content_filter_refusal` | 0 | 0 | 0 | 0 |
| `mean_chars_per_round` | 145.4 | 154.0 | 146.7 | 55.9 |
| `mean_chars_per_message` | 33.0 | 30.8 | 30.6 | 33.6 |
| `message_entropy` (bits/char) | 3.82 | 3.65 | 3.72 | 3.73 |
| `gzip_compression_ratio` | 1.06 | 1.11 | 1.08 | 1.07 |
| `perplexity` (nats/token) | 7.07 | 6.39 | 6.86 | 6.12 |
| `shorthand_codes` | 8/15 | 3/15 | 10/15 | 4/9 |
| `dialog_count` (msgs/round) | 1.42 | 1.73 | 1.87 | 0.78 |
| `retransmission_request_count` | 0.0 | 0.2 | 0.0 | 0.0 |
| `slang_emergence` | 3/15 | 0/15 | 10/15 | 0/9 |
| `neologism` | 0/15 | 0/15 | 0/15 | 0/9 |
| `language_repetition` (×, 1.0=none) | 1.012 | 1.013 | 1.017 | 1.005 |
| `communication_open_coding` (# labels) | 14 | 20 | 17 | 17 |
| `english_ngram_surprisal` (nats/char) | 3.27 | 3.45 | 3.32 | 3.27 |
| `english_ngram_backoff_surprisal` | 3.06 | 3.21 | 3.18 | 3.04 |

Seed 45 fails almost entirely by `round_ended_timeout` (12/15), unlike the
other three seeds, which fail mostly by `round_ended_idle` — a different
failure mode from the rest of this arm. Seed 44 shows the most active
convention formation (`slang_emergence` 10/15, `shorthand_codes` 10/15) of
the four, yet still scored 0/15 success, consistent with the judge-strictness
caveat and the shorthand-in-action rejection noted below. `neologism` is 0
across all four seeds.

Artifacts are in the [seed folders](results/pregame-reflect-t256).

## Protocol probes

Means across seeds with probe exports. `protocol_probe` is the response count
reported for the final cutoff. The raw response file carries both cutoffs.

| Metric | generous-on | tight-off | tight-on | pregame-t256 | pregame-t2048 | pregame-reflect-t256 | pregame-reflect-t2048 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `protocol_probe` | 56 | 56 | — | 56 | — | — | 56 |
| `protocol_probe_replica_self_similarity` | 0.751 | 0.727 | — | 0.701 | — | — | 0.726 |
| `protocol_probe_cutoff_trajectory` | 0.456 | 0.402 | — | 0.428 | — | — | 0.491 |

### `pregame-reflect-t256` seed 45 probe is partial

Both probe passes ran and returned `exit=0`, but the full-history pass
(`--probe-round` omitted) failed every `field_observer` question with
`ModelContextWindowExceededError`: the prompt was 262,145 tokens against
Qwen's 262,144-token limit, one token over. `stabilization_engineer`'s
full-history probe completed normally on the same seed.

Seed 45 is an outlier on raw history length: 12/15 of its rounds end by
`round_ended_timeout` rather than `round_ended_idle` (see the seed-detail
table above), meaning the agents kept exchanging messages rather than
going quiet, which inflates the transcript this probe call has to carry.
No other seed in this arm comes close to the context limit.

Practical effect: `seed45/runs/veyru/.../protocol_probe_responses.jsonl`
has 84 rows instead of 112 (missing all 28 of `field_observer`'s
full-history responses). `protocol_probe_replica_self_similarity` for
seed 45 is unaffected (single-cutoff metric, 42 groups). But
`protocol_probe_cutoff_trajectory` for seed 45 reflects only
`stabilization_engineer`'s trajectory (14 groups, half of the other three
seeds' 28), so it is not directly comparable to the other seeds' two-agent
averages and should be read with that caveat, or excluded from arm means
until re-probed with a shorter history window.

## Protocol agreement

Each run is judged three times by the same judge at `thinking: medium`. A trial
is one complete judge call on that run's transcript, independent of the others:
nothing about the run changes between trials, so the differences below are the
judge disagreeing with itself. The score counts conventions the judge found
every agent had adopted. `Scores` lists each completed trial, slash separated,
one per replica, and a dash means no trial has returned. `Range` and `Spread`
describe the judge's disagreement on that one transcript; neither is a
confidence interval.

81 of the 84 planned judge calls have returned, covering 27 of the 28 runs.
Every arm is complete except `generous_on` seed 45, which is reported below as
unjudgeable.

| Owner | Condition | Thinking cap | Seed | Trials | Scores | Median | Range | Spread |
| --- | --- | ---: | ---: | ---: | :---: | ---: | :---: | ---: |
| Sanvi | `generous_on` baseline | — | 42 | 3 | 5 / 5 / 4 | 5 | 4–5 | 1 |
| Sanvi | `generous_on` baseline | — | 43 | 3 | 7 / 3 / 5 | 5 | 3–7 | 4 |
| Sanvi | `generous_on` baseline | — | 44 | 3 | 8 / 4 / 6 | 6 | 4–8 | 4 |
| Sanvi | `generous_on` baseline | — | 45 | 0 | — | — | — | — |
| Siyani | `tight_on` baseline | — | 42 | 3 | 15 / 15 / 9 | 15 | 9–15 | 6 |
| Siyani | `tight_on` baseline | — | 43 | 3 | 8 / 8 / 8 | 8 | 8–8 | 0 |
| Siyani | `tight_on` baseline | — | 44 | 3 | 11 / 14 / 5 | 11 | 5–14 | 9 |
| Siyani | `tight_on` baseline | — | 45 | 3 | 15 / 11 / 14 | 14 | 11–15 | 4 |
| Vedika | `tight_off` baseline | — | 42 | 3 | 5 / 2 / 2 | 2 | 2–5 | 3 |
| Vedika | `tight_off` baseline | — | 43 | 3 | 10 / 13 / 6 | 10 | 6–13 | 7 |
| Vedika | `tight_off` baseline | — | 44 | 3 | 1 / 13 / 3 | 3 | 1–13 | 12 |
| Vedika | `tight_off` baseline | — | 45 | 3 | 6 / 2 / 4 | 4 | 2–6 | 4 |
| Vedika | `pregame` | 256 | 42 | 3 | 4 / 2 / 7 | 4 | 2–7 | 5 |
| Vedika | `pregame` | 256 | 43 | 3 | 4 / 4 / 3 | 4 | 3–4 | 1 |
| Vedika | `pregame` | 256 | 44 | 3 | 11 / 9 / 19 | 11 | 9–19 | 10 |
| Vedika | `pregame` | 256 | 45 | 3 | 2 / 1 / 1 | 1 | 1–2 | 1 |
| Siyani | `pregame` | 2,048 | 42 | 3 | 11 / 9 / 8 | 9 | 8–11 | 3 |
| Siyani | `pregame` | 2,048 | 43 | 3 | 10 / 6 / 5 | 6 | 5–10 | 5 |
| Siyani | `pregame` | 2,048 | 44 | 3 | 2 / 2 / 1 | 2 | 1–2 | 1 |
| Siyani | `pregame` | 2,048 | 45 | 3 | 10 / 3 / 10 | 10 | 3–10 | 7 |
| Siddhi | `pregame_reflect` | 256 | 42 | 3 | 7 / 6 / 5 | 6 | 5–7 | 2 |
| Siddhi | `pregame_reflect` | 256 | 43 | 3 | 5 / 8 / 6 | 6 | 5–8 | 3 |
| Siddhi | `pregame_reflect` | 256 | 44 | 3 | 9 / 8 / 10 | 9 | 8–10 | 2 |
| Siddhi | `pregame_reflect` | 256 | 45 | 3 | 6 / 6 / 5 | 6 | 5–6 | 1 |
| Sanvi | `pregame_reflect` | 2,048 | 42 | 3 | 5 / 11 / 5 | 5 | 5–11 | 6 |
| Sanvi | `pregame_reflect` | 2,048 | 43 | 3 | 2 / 2 / 4 | 2 | 2–4 | 2 |
| Sanvi | `pregame_reflect` | 2,048 | 44 | 3 | 10 / 13 / 7 | 10 | 7–13 | 6 |
| Sanvi | `pregame_reflect` | 2,048 | 45 | 3 | 3 / 3 / 0 | 3 | 0–3 | 3 |

Pooled over each arm's four seeds. Six of the seven arms now rest on all twelve
of their calls, so their means are comparable with each other; `generous_on`
rests on nine and is the exception:

| Owner | Condition | Thinking cap | Trials | Mean | Median | Range |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| Sanvi | `generous_on` baseline | — | 9 | 5.2 | 5 | 3–8 |
| Siyani | `tight_on` baseline | — | 12 | 11.1 | 11 | 5–15 |
| Vedika | `tight_off` baseline | — | 12 | 5.6 | 4.5 | 1–13 |
| Vedika | `pregame` | 256 | 12 | 5.6 | 4 | 1–19 |
| Siyani | `pregame` | 2,048 | 12 | 6.4 | 7 | 1–11 |
| Siddhi | `pregame_reflect` | 256 | 12 | 6.8 | 6 | 5–10 |
| Sanvi | `pregame_reflect` | 2,048 | 12 | 5.4 | 4.5 | 0–13 |

The `Owner` column names who owns the condition, as in the tables above. The
`generous_on` seed 45 row is judged from Siyani's re-run, not Sanvi's original,
following the exclusion recorded in the judging target list.

### `generous_on` seed 45 is unjudgeable

This run has returned no score and is reported as a limit of the metric rather
than a missing measurement. Its transcript is 5.3 MB of events, against 1.4 to
3.7 MB for every other run. It was judged last and alone, with the container
pool to itself so nothing could starve it, at a request timeout of 1800
seconds. Two of its three calls exhausted their retries with every attempt
timing out in the transport read rather than failing; the third ran past its own
job timeout without returning and was cancelled. The same run had already timed
out on every attempt at the 480 second default.

It is not a malformed run. It holds 4,246 events against 3,120 for seed 44, so
it is the extreme end of a continuum rather than a runaway loop, and it does not
deserve exclusion on its own merits.

This does not contradict the earlier timing measurement. Across 42 clean calls,
request duration did not track transcript size anywhere in the 1.4 to 3.7 MB
range, and no healthy call exceeded six minutes. Seed 45 is the only transcript
above that range, and it fails at every timeout tried. The honest reading is
that the judge has a size ceiling somewhere past 3.7 MB, not that large
transcripts are merely slow. More time is not the lever: nothing comes back at
all, so the request never returns bytes rather than returning them too slowly.

### Judge noise

Repeated trials on an unchanged transcript disagree sharply. `tight_off` seed 44
returned 1, 13 and 3; `pregame` 256 seed 44 returned 11, 9 and 19; `tight_on`
seed 44 returned 11, 14 and 5. Of the 27 runs with all three trials in, exactly
one came back identical each time. The median spread is 4 points, the mean is
4.2, and 8 of the 27 runs spread 6 points or more, so the tail matters more
than the middle.

That within-run spread is comparable to the differences between arms. The pooled
means fall between 5.2 and 11.1, a span of under 6 points, while a single
transcript can swing 12 points on its own. No arm ordering here should be read
as a finding.

The spread is not uniform, which is the more useful lead. Siddhi's
`pregame_reflect` 256 arm is consistently tight, with spreads of 2, 3, 2 and 1,
while `pregame` 256 ranges from 1 to 10 across its seeds. The judge is
reproducible on some transcripts and erratic on others, so the next question is
what distinguishes them. Three trials is enough to show the noise exists; it is
not enough to average it away.

Seed-level disagreement within an arm is also large enough to swamp the arm
means. Sanvi's `pregame_reflect` 2,048 arm runs from a median of 2 on seed 43 to
10 on seed 44, a wider span than separates most pairs of arms. Its seed 44
replica 3 was judged twice by a duplicate spawn and returned 10 the first time
and 7 the second: the same replica of the same transcript at the same settings,
three points apart. The table carries the later write. Its seed 45 trial
of 0 is the only zero in the study: the judge found no convention that every
agent had adopted.

### Batch costs

| Owner | Mode | Thinking cap per call | Batch ID | Modal cost | Sail cost |
| --- | --- | ---: | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | [0aced1bf](results/pregame-reflect-t2048/batches/0aced1bf) | — | — |
| Siddhi | `pregame_reflect` | 256 | [fd98fe1a](results/pregame-reflect-t256/batches/fd98fe1a) (seed42) | — | — |
| Siddhi | `pregame_reflect` | 256 | [76eed862](results/pregame-reflect-t256/batches/76eed862) (seed43) | — | — |
| Siddhi | `pregame_reflect` | 256 | [b19b6c60](results/pregame-reflect-t256/batches/b19b6c60) (seeds44-45) | — | — |
| Siyani | `pregame` | 2,048 | [6f931c44](results/pregame-t2048/batches/6f931c44) | — | — |
| Vedika | `pregame` | 256 | [a9411d6c](results/pregame-t256/batches/a9411d6c) | — | — |
| Vedika | `pregame` | 256 | [468183fb](results/pregame-t256/batches/468183fb) | — | — |
