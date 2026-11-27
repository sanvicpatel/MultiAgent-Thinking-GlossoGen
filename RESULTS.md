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
| Siddhi | `pregame_reflect` | 256 | — | — | — | — |
| Siyani | `pregame` | 2,048 | — | — | — | — |
| Vedika | `pregame` | 256 | — | — | — | — |

### Convention and thinking measures

| Owner | Mode | Thinking cap per call | Seed | Pregame agreement | Round-1 use | Later reuse | Actual thinking tokens | Note tokens |
| --- | --- | ---: | ---: | --- | --- | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | — | — | — | — | — | — |
| Siddhi | `pregame_reflect` | 256 | — | — | — | — | — | — |
| Siyani | `pregame` | 2,048 | — | — | — | — | — | — |
| Vedika | `pregame` | 256 | — | — | — | — | — | — |

### Batch costs

| Owner | Mode | Thinking cap per call | Batch ID | Modal cost | Sail cost |
| --- | --- | ---: | --- | ---: | ---: |
| Sanvi | `pregame_reflect` | 2,048 | — | — | — |
| Siddhi | `pregame_reflect` | 256 | — | — | — |
| Siyani | `pregame` | 2,048 | — | — | — |
| Vedika | `pregame` | 256 | — | — | — |
