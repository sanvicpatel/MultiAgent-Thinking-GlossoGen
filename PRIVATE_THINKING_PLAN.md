# Private thinking budget experiments

Test whether more private thinking helps SaveVeyru agents independently choose
a compatible communication convention, and whether reflection helps them refine
it during play.

## Runs

Use Qwen3.8-27B, a shared 150-character link tight budget per round, postmortem off, and
`preserve_thinking=true`. Match the `tight_off` baseline on seeds 42, 43, 44 and 45, 15 rounds per seed, and the Sail deepseek flash judge.

- **Pregame only.** Each agent privately plans before seeing the first case or
  receiving a partner message.
- **Pregame + reflection.** Same planning phase, plus one private reflection
  per agent after each of rounds 1–14, before the next case is revealed.

Run each mode with tight and generous thinking caps. Pilot **256 and 2,048
tokens per agent per private call**. Use the same cap for planning and reflection
within a run. Keep ordinary gameplay calls at baseline settings.

## Implementation

- Add a barrier before the first case and, for reflection, after each recorded
  outcome and before the next case and clock start. Run one tool-free Qwen
  chat-completion call per agent concurrently and wait for both.
- Send `thinking_token_budget` to the existing vLLM endpoint. Leave the total
  completion limit unset on private calls. Use the deployed Qwen tokenizer to
  cap the note carried into its author's history at 128 tokens, excluding the
  harness label. Preserve the original final answer in the audit log.
- Extract `Send`, `Expect`, and `Fallback` from pregame notes. Extract
  `Observed` and `Next change` from reflection notes. Validate the fields
  before and after the 128-token cap. Log invalid handoffs and continue without
  injecting them or retrying the call. Notes stay private to their author.
- Write one `private_phases.jsonl` entry per call with seed, agent, phase, round
  boundary, requested cap, actual reasoning tokens and count source, final note
  and its token length, carried note and length, truncation flag, finish reason,
  and latency. Record failed calls without
  silently retrying.

## Smoke test and evaluation

Verify both caps on the deployed model using generated token IDs and reasoning
boundaries. Confirm that each call returns a usable note. Smoke-test one pregame-only round and two pregame-plus-reflection rounds to verify phase order, note privacy, and call counts.

Score whether the two private pregame notes propose a compatible rule and
whether the agents use and correctly interpret it in round 1. Compare later convention reuse and stabilization
between modes at the same cap. Report actual thinking use and note lengths
alongside outcomes so readers can see whether the arms also differed in how
much text agents carried into play.


## Run on Modal

Run from the repo root with the baseline Modal and Sail secrets in place.
If the Qwen endpoint is already deployed, reuse it. Otherwise deploy it first.

```sh
uv run --no-project --with-requirements requirements.txt modal deploy --env main modal_app.py
```

### One-round pregame smokes

```sh
for cap in 256 2048; do
  uv run --no-project --with-requirements requirements.txt modal run --env main \
    modal_app.py --condition tight_off --seeds 42 --rounds 1 --owner vedika \
    --private-phases pregame --thinking-tokens "$cap" || break
done
```

### Two-round reflection smokes

```sh
for cap in 256 2048; do
  uv run --no-project --with-requirements requirements.txt modal run --env main \
    modal_app.py --condition tight_off --seeds 42 --rounds 2 --owner vedika \
    --private-phases pregame_reflect --thinking-tokens "$cap" || break
done
```

Expect two pregame records per run and two additional reflection records in
the two-round runs. Check `invalid_private_handoffs` in `summary.json` and
inspect the carried notes before scaling.

### Full runs

 Use the assigned owner, mode, and cap for
the other arms. Run one batch at a time.

```sh
uv run --no-project --with-requirements requirements.txt modal run --env main \
  modal_app.py --condition tight_off --seeds 42,43,44,45 --rounds 15 --owner vedika \
  --private-phases pregame --thinking-tokens 256 --background
```

Deploy the current runner before using `--background`. The command submits
to the deployed app, prints a function-call ID, and exits. Follow that call's
logs on the deployed app to find the result batch ID:

```sh
uv run --no-project --with-requirements requirements.txt modal app logs \
  --env main --follow --function-call fc-YOUR_CALL_ID glossogen-baselines
```

### Download artifacts

Use the batch ID printed by Modal. Set the output folder to `results/smokes`
for one- and two-round checks. Stage full batches in `/tmp/saveveyru-downloads/runs`,
then put seed folders under `results/<setting>/` and record the original
Modal targets in that setting’s `sources.json`. See [RESULTS.md](RESULTS.md).

```sh
batch=BATCH_ID
output=results/smokes
MODAL_ENVIRONMENT=main uv run --no-project --with-requirements requirements.txt \
  python download_results.py "$batch" --output "$output"
```

Each seed folder has `summary.json` for gameplay and `private_phases.jsonl`
for measured reasoning counts and final notes.

Review note presence, call count, and actual reasoning usage. If all smoke
calls stop below the tight cap, use a longer reasoning probe on the same
deployment to confirm that the cap binds before collecting data. An over-cap
count, missing reasoning delimiters, or missing note fails the seed.
