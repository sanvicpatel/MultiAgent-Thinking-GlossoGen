# SaveVeyru results

Each seed cell shows successful stabilizations out of 15 rounds. Link budgets
are shared by both agents each round. A dash indicates an unreported value.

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
| Sanvi | `pregame_reflect` | 2,048 | 42 | 0/15 | 80.9 | [0aced1bf](results/metric_exports/default/20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf) |
| Sanvi | `pregame_reflect` | 2,048 | 43 | 0/15 | 149.0 | [0aced1bf](results/metric_exports/default/20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf) |
| Sanvi | `pregame_reflect` | 2,048 | 44 | 0/15 | 116.8 | [0aced1bf](results/metric_exports/default/20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf) |
| Sanvi | `pregame_reflect` | 2,048 | 45 | 0/15 | 146.9 | [0aced1bf](results/metric_exports/default/20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf) |
| Sanvi | `pregame_reflect` | 2,048 | **Total** | **0/60** | 123.4 | — |
| Siddhi | `pregame_reflect` | 256 | 42 | 1/15 | 145.4 | [fd98fe1a](results/private_thinking/20261128T203551Z-siddhi-tight_off-pregame_reflect-t256-r15-fd98fe1a) |
| Siddhi | `pregame_reflect` | 256 | 43 | 1/15 | 154.0 | [76eed862](results/private_thinking/20261128T215449Z-siddhi-tight_off-pregame_reflect-t256-r15-76eed862) |
| Siddhi | `pregame_reflect` | 256 | 44 | 0/15 | 146.7 | [b19b6c60](results/private_thinking/20261128T231227Z-siddhi-tight_off-pregame_reflect-t256-r15-b19b6c60) |
| Siddhi | `pregame_reflect` | 256 | 45 | 0/15 | 55.9 | [b19b6c60](results/private_thinking/20261128T231227Z-siddhi-tight_off-pregame_reflect-t256-r15-b19b6c60) |
| Siddhi | `pregame_reflect` | 256 | **Total** | **2/60** | 125.5 | — |
| Siyani | `pregame` | 2,048 | 42 | 1/15 | 135.6 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) |
| Siyani | `pregame` | 2,048 | 43 | 0/15 | 148.3 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) |
| Siyani | `pregame` | 2,048 | 44 | 0/15 | 137.9 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) |
| Siyani | `pregame` | 2,048 | 45 | 3/15 | 145.1 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) |
| Siyani | `pregame` | 2,048 | **Total** | **4/60** | 141.8 | — |
| Vedika | `pregame` | 256 | 42 | 3/15 | 138.4 | [a9411d6c](results/pregame_only/20261127T234746Z-vedika-tight_off-pregame-t256-r15-a9411d6c) |
| Vedika | `pregame` | 256 | 43 | 0/15 | 145.0 | [468183fb](results/pregame_only/20261128T030046Z-vedika-tight_off-pregame-t256-r15-468183fb) |
| Vedika | `pregame` | 256 | 44 | 0/15 | 155.4 | [468183fb](results/pregame_only/20261128T030046Z-vedika-tight_off-pregame-t256-r15-468183fb) |
| Vedika | `pregame` | 256 | 45 | 2/15 | 139.7 | [468183fb](results/pregame_only/20261128T030046Z-vedika-tight_off-pregame-t256-r15-468183fb) |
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

### Default metric suite (Siddhi, `pregame_reflect` 256)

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

Exports: [fd98fe1a](results/metric_exports/default/20261128T203551Z-siddhi-tight_off-pregame_reflect-t256-r15-fd98fe1a), [76eed862](results/metric_exports/default/20261128T215449Z-siddhi-tight_off-pregame_reflect-t256-r15-76eed862), [b19b6c60](results/metric_exports/default/20261128T231227Z-siddhi-tight_off-pregame_reflect-t256-r15-b19b6c60).

## Protocol agreement

Each run is judged three times by the same judge at `thinking: medium`. A trial
is one complete judge call on that run's transcript, independent of the others:
nothing about the run changes between trials, so the differences below are the
judge disagreeing with itself. The score counts conventions the judge found
every agent had adopted. `Scores` lists each completed trial, slash separated,
in collection order, and a dash means no trial has returned yet. `Range` and
`Spread` describe the judge's disagreement on that one transcript; neither is a
confidence interval.

65 of the 75 planned judge calls have returned. Judging is still in progress, so
every number here is current rather than final.

| Owner | Condition | Thinking cap | Seed | Trials | Scores | Median | Range | Spread |
| --- | --- | ---: | ---: | ---: | :---: | ---: | :---: | ---: |
| Sanvi | `generous_on` baseline | — | 42 | 2 | 5 / 5 | 5 | 5–5 | 0 |
| Sanvi | `generous_on` baseline | — | 43 | 3 | 7 / 3 / 5 | 5 | 3–7 | 4 |
| Sanvi | `generous_on` baseline | — | 44 | 3 | 8 / 4 / 6 | 6 | 4–8 | 4 |
| Sanvi | `generous_on` baseline | — | 45 | 0 | — | — | — | — |
| Siyani | `tight_on` baseline | — | 42 | 3 | 15 / 15 / 9 | 15 | 9–15 | 6 |
| Siyani | `tight_on` baseline | — | 43 | 3 | 8 / 8 / 8 | 8 | 8–8 | 0 |
| Siyani | `tight_on` baseline | — | 44 | 3 | 11 / 14 / 5 | 11 | 5–14 | 9 |
| Siyani | `tight_on` baseline | — | 45 | 3 | 15 / 11 / 14 | 14 | 11–15 | 4 |
| Vedika | `tight_off` baseline | — | 42 | 3 | 5 / 2 / 2 | 2 | 2–5 | 3 |
| Vedika | `tight_off` baseline | — | 43 | 3 | 10 / 13 / 6 | 10 | 6–13 | 7 |
| Vedika | `tight_off` baseline | — | 44 | 2 | 13 / 3 | 8 | 3–13 | 10 |
| Vedika | `tight_off` baseline | — | 45 | 2 | 6 / 2 | 4 | 2–6 | 4 |
| Vedika | `pregame` | 256 | 42 | 3 | 4 / 2 / 7 | 4 | 2–7 | 5 |
| Vedika | `pregame` | 256 | 43 | 3 | 4 / 4 / 3 | 4 | 3–4 | 1 |
| Vedika | `pregame` | 256 | 44 | 3 | 11 / 9 / 19 | 11 | 9–19 | 10 |
| Vedika | `pregame` | 256 | 45 | 3 | 2 / 1 / 1 | 1 | 1–2 | 1 |
| Siyani | `pregame` | 2,048 | 42 | 3 | 11 / 9 / 8 | 9 | 8–11 | 3 |
| Siyani | `pregame` | 2,048 | 43 | 3 | 10 / 6 / 5 | 6 | 5–10 | 5 |
| Siyani | `pregame` | 2,048 | 44 | 2 | 2 / 1 | 1.5 | 1–2 | 1 |
| Siyani | `pregame` | 2,048 | 45 | 3 | 10 / 3 / 10 | 10 | 3–10 | 7 |
| Siddhi | `pregame_reflect` | 256 | 42 | 3 | 7 / 6 / 5 | 6 | 5–7 | 2 |
| Siddhi | `pregame_reflect` | 256 | 43 | 3 | 5 / 8 / 6 | 6 | 5–8 | 3 |
| Siddhi | `pregame_reflect` | 256 | 44 | 3 | 9 / 8 / 10 | 9 | 8–10 | 2 |
| Siddhi | `pregame_reflect` | 256 | 45 | 3 | 6 / 6 / 5 | 6 | 5–6 | 1 |
| Sanvi | `pregame_reflect` | 2,048 | 42 | 0 | — | — | — | — |
| Sanvi | `pregame_reflect` | 2,048 | 43 | 0 | — | — | — | — |
| Sanvi | `pregame_reflect` | 2,048 | 44 | 0 | — | — | — | — |
| Sanvi | `pregame_reflect` | 2,048 | 45 | 0 | — | — | — | — |

Pooled over each arm's four seeds. `Trials` is how many of the twelve calls for
that arm have landed, so the arms are not yet backed by equal evidence and the
means are not comparable on their face:

| Owner | Condition | Thinking cap | Trials | Mean | Median | Range |
| --- | --- | ---: | ---: | ---: | ---: | :---: |
| Sanvi | `generous_on` baseline | — | 8 | 5.4 | 5 | 3–8 |
| Siyani | `tight_on` baseline | — | 12 | 11.1 | 11 | 5–15 |
| Vedika | `tight_off` baseline | — | 10 | 6.2 | 5.5 | 2–13 |
| Vedika | `pregame` | 256 | 12 | 5.6 | 4 | 1–19 |
| Siyani | `pregame` | 2,048 | 11 | 6.8 | 8 | 1–11 |
| Siddhi | `pregame_reflect` | 256 | 12 | 6.8 | 6 | 5–10 |
| Sanvi | `pregame_reflect` | 2,048 | 0 | — | — | — |

Two gaps remain. `generous_on` seed 45 has returned nothing: its transcript is
5.3 MB, roughly three times any other, and every attempt has timed out rather
than failed, so it is judged last and alone with a long request timeout. If it
still does not return, it is reported as unjudgeable with that reason, which is
a limit of the metric rather than a missing measurement. Sanvi's
`pregame_reflect` 2,048 arm was added to the queue only after its results were
pushed; seed 42 is judging now and seeds 43 to 45 follow.

The `Owner` column names who owns the condition, as in the tables above. The
`generous_on` seed 45 row is judged from Siyani's re-run, not Sanvi's original,
following the exclusion recorded in the judging target list.

Repeated trials on an unchanged transcript disagree sharply. `pregame` 256
seed 44 returned 11, 9 and 19; `tight_off` seed 43 returned 10, 13 and 6;
`tight_on` seed 42 returned 15, 15 and 9. Of the runs with all three trials in,
only one came back identical each time, and the median spread is about 3.5
points. That within-run spread is comparable to the differences between arms,
so no arm ordering here should be read as a finding yet. Three trials is enough
to show the noise exists; it is not enough to average it away.

The spread is not uniform, which is the more useful lead. Siddhi's
`pregame_reflect` 256 arm is consistently tight, with spreads of 2, 3, 2 and 1,
while `pregame` 256 ranges from 1 to 10 across its seeds. The judge is
reproducible on some transcripts and erratic on others, so the next question is
what distinguishes them.

### Batch costs

| Owner | Mode | Thinking cap per call | Batch ID | Modal cost | Sail cost |
| --- | --- | ---: | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | [0aced1bf](results/metric_exports/default/20261128T194522Z-sanvi-tight_off-pregame_reflect-t2048-r15-0aced1bf) | — | — |
| Siddhi | `pregame_reflect` | 256 | [fd98fe1a](results/private_thinking/20261128T203551Z-siddhi-tight_off-pregame_reflect-t256-r15-fd98fe1a) (seed42) | — | — |
| Siddhi | `pregame_reflect` | 256 | [76eed862](results/private_thinking/20261128T215449Z-siddhi-tight_off-pregame_reflect-t256-r15-76eed862) (seed43) | — | — |
| Siddhi | `pregame_reflect` | 256 | [b19b6c60](results/private_thinking/20261128T231227Z-siddhi-tight_off-pregame_reflect-t256-r15-b19b6c60) (seeds44-45) | — | — |
| Siyani | `pregame` | 2,048 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) | — | — |
| Vedika | `pregame` | 256 | [a9411d6c](results/pregame_only/20261127T234746Z-vedika-tight_off-pregame-t256-r15-a9411d6c) | — | — |
| Vedika | `pregame` | 256 | [468183fb](results/pregame_only/20261128T030046Z-vedika-tight_off-pregame-t256-r15-468183fb) | — | — |
