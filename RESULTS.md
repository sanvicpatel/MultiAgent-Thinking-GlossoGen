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
| Sanvi | `pregame_reflect` | 2,048 | — | — | — | — |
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
| Sanvi | `pregame_reflect` | 2,048 | — | — | — | — | — | — |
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

### Batch costs

| Owner | Mode | Thinking cap per call | Batch ID | Modal cost | Sail cost |
| --- | --- | ---: | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | — | — | — |
| Siddhi | `pregame_reflect` | 256 | [fd98fe1a](results/private_thinking/20261128T203551Z-siddhi-tight_off-pregame_reflect-t256-r15-fd98fe1a) (seed42) | — | — |
| Siddhi | `pregame_reflect` | 256 | [76eed862](results/private_thinking/20261128T215449Z-siddhi-tight_off-pregame_reflect-t256-r15-76eed862) (seed43) | — | — |
| Siddhi | `pregame_reflect` | 256 | [b19b6c60](results/private_thinking/20261128T231227Z-siddhi-tight_off-pregame_reflect-t256-r15-b19b6c60) (seeds44-45) | — | — |
| Siyani | `pregame` | 2,048 | [6f931c44](results/pregame_only/20261127T234957Z-siyani-tight_off-pregame-t2048-r15-6f931c44) | — | — |
| Vedika | `pregame` | 256 | [a9411d6c](results/pregame_only/20261127T234746Z-vedika-tight_off-pregame-t256-r15-a9411d6c) | — | — |
| Vedika | `pregame` | 256 | [468183fb](results/pregame_only/20261128T030046Z-vedika-tight_off-pregame-t256-r15-468183fb) | — | — |
