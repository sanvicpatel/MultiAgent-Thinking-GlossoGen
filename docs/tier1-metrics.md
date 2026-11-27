# Tier 1 metrics

GlossoGen ships its own evaluation metrics. They read a finished run's event
log and write numbers into a report, so they need no new games and no GPU. This
document covers the set we run on every baseline and every ablation, why each
one earns its place, and how to run them.

Our success rate answers *did the agents win*. On its own it cannot tell us
*whether the agents built a shared way of communicating*, which is the question
the project is really about. These metrics supply the second half.

## How to run them

```sh
uv run --no-project modal run --detach modal_app.py --evaluate "<batch>/<condition>/seed<N>[,<more>]"
```

Pass several comma-separated targets to score them in one go. The metric list
defaults to `TIER1_METRICS` in `modal_app.py`; override it with `--metrics`.
Each run's report is written to `veyru_report.json` inside the run directory
and copied next to `summary.json`, so it travels with the results.

Evaluation uses CPU only. It does not start the Qwen GPU, so it does not need
the inference endpoint deployed.

**The judge must stay fixed.** These runs use the same
`DeepSeek-V4.1-Flash-1017` on Sail that judges gameplay. Scores produced by
different judges are not comparable, so do not swap the judge between
conditions. Note that a judge is constructed on every invocation even when only
deterministic metrics are requested, so the Sail key must be present either
way.

## The metrics

### Outcome

**`round_success`** — fraction of rounds the scenario judged successful. This
duplicates the number our own `summary.json` computes, which is the point:
agreement between the two is a check that our hand-written summary is reading
the event log correctly.

### Why rounds ended

**`round_ended_idle`** — rounds that ended because every agent stopped acting.

**`round_ended_timeout`** — rounds that ended on the wall clock.

These separate two failures that otherwise look identical. A round lost because
the agents spent their character budget is a communication failure, which is
what the study manipulates. A round lost because the agents ran out of ideas
and went quiet is a reasoning failure, which no budget or shorthand can fix.
Seed 45 is mostly the second kind in every condition, and pooling the two
hides that.

### Communication cost

**`mean_chars_per_round`** — total characters sent on the comm link per round,
averaged over rounds.

**`mean_chars_per_message`** — character length averaged over messages.

These are the compression numbers. Both are directly comparable to the figures
the GlossoGen paper reports. The two together distinguish *fewer messages* from
*shorter messages*, which are different strategies.

### How the text is built

**`message_entropy`** — Shannon entropy of a message's characters, in
bits/char. Lower means more repetitive.

**`gzip_compression_ratio`** — per-message DEFLATE ratio. Lower means more
compressible. Very short messages can read above 1.0 because compression adds
framing overhead.

**`perplexity`** — mean per-token surprisal under GPT-2, in nats. Lower means
more predictable text.

These three measure the *shape* of the language without any model judging it,
so they are reproducible: the same log always gives the same number. A
negotiated code should show up as text that is more repetitive and less like
ordinary prose than the plain-English messages it replaced. Perplexity is the
measure the paper uses, so it is our comparability hook.

### Whether a shorthand exists

**`shorthand_codes`** — a model reads each round's transcript and reports
whether it contains abbreviation systems or symbol-to-meaning mappings. The
score is the number of rounds containing them.

This is the closest thing to a direct answer for "did a convention form", and
it is the reason this set is worth running at all. Without it, any claim that
agents invented a shorthand rests on somebody reading logs and forming an
impression.

### Whether the shorthand actually worked

**`dialog_retransmission`** — produces two numbers per run:

- **`dialog_count`** — clarification and coordination messages per round.
- **`retransmission_request_count`** — "please resend" requests per round.

These matter more than they look. Compression is only useful if the receiver
understands it. Two agents can both abbreviate heavily and still fail, because
each is using a private scheme the other cannot decode. When that happens, the
cost shows up here as questions and repeat requests. A condition with heavy
compression *and* high dialog counts has compression without agreement, which
is a different finding from compression that works.

Treat `retransmission_request_count` as the more reliable of the two;
GlossoGen's own notes say `dialog_count` reads somewhat high. Both come from a
model and are averaged over three replicas, so they are not bit-reproducible.

### Sanity

**`content_filter_refusal`** — provider content-filter refusals. Expected to be
zero. Worth confirming rather than assuming, since a refusal would silently
look like an agent choosing not to act.

## Deliberately excluded

**`protocol_agreement`** does not exist at our pinned GlossoGen commit
(`1eac4fa5`); it appears only in later releases. It would have been the single
best metric here, because it counts the conventions that *every* agent used.
Whether both agents hold the same convention is instead answered by the
`protocol_probe` family, which questions the agents after the run and therefore
needs their own model served. That makes it a separate, costlier exercise.

**`english_ngram_surprisal`** and **`english_ngram_backoff_surprisal`** cannot
run at this pin. They build a character trigram from wikitext using a
Hugging Face loading script that the Hub now returns 404 for, so no package
version fixes it. `perplexity`, `message_entropy` and
`gzip_compression_ratio` cover the same ground.

**`slang_emergence`** and **`neologism`** look for invented words. Our agents
invent codes and abbreviations rather than vocabulary, so these are expected to
be uninformative here.

**`language_repetition`** costs rounds × 3 judge calls, the most expensive
metric available, and measures redundancy inside a single message rather than
anything about the protocol.

**`postmortem_ended_timeout`** produces no measurement for runs with the
postmortem disabled, so it cannot be compared across our three conditions.

**`round_success_after_resume`** and **`protocol_learned_after_swap`** require
runs configured with an agent swap. We do not run swaps.

**`communication_open_coding`** and **`communication_feature_presence`** need a
multi-run ontology built by a separate consolidation script. Useful, but a
project of its own.

## A caution about the round judge

GlossoGen documents a fixed bug in which agents passed rounds by pasting their
shorthand into the stabilization action, and the judge decoded it against the
ground-truth procedure and accepted it. Their write-up states that 5,484
previously-accepted pairs flipped to rejected once fixed, and that any Veyru
baseline whose agents leaned on shorthand had been over-credited.

Our runs use the fixed judge. Its explanations invoke the "naive-reader" test,
which only the corrected prompt does, so our success rates are not inflated.

The fix has a consequence to keep in mind when reading results. The corrected
judge requires the action text to carry every parameter in plain English, so
shorthand pasted into the action is rejected even when the agents understood
each other perfectly. Shorthand belongs on the comm link; the action must be
written out. An intervention that improves the agents' code can therefore look
like a failure if the agents also start writing that code into their actions.
When comparing conditions, separate rejections caused by a wrong procedure from
rejections caused by a correct procedure written in code.
