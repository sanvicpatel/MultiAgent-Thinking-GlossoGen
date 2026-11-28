# Metrics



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

```sh
uv run --no-project modal run --detach modal_app.py \
  --evaluate "<batch>/<condition>/seed<N>[,<more>]"
```

Comma-separate targets to score several at once; each gets its own container.
The list defaults to `METRICS` in `modal_app.py`; override with `--metrics`.
Each report is written to `veyru_report.json` in the run directory and copied
next to `summary.json`, so it travels with the results.

Evaluation is CPU-only and does not start the Qwen GPU.

**The judge must stay fixed.** These use the same `DeepSeek-V4.1-Flash-1017` on
Sail that judges gameplay. Scores from different judges are not comparable, so
do not swap it between conditions. A judge is constructed on every invocation
even for deterministic metrics, so the Sail key must always be present.

Runs scored on this machine must have their logs on the Modal results volume.
Logs that arrived only through git need `modal volume put` first, or evaluation
reports `no veyru.jsonl found`.

## Excluded, and why

| Metric | Reason |
| --- | --- |
| `protocol_agreement` | Does not exist at our pinned commit `1eac4fa5`; added in a later release. It counts conventions *every* agent used, so it would have directly answered the question left open above. Worth revisiting by scoring with a newer GlossoGen while keeping gameplay pinned. |
| `english_ngram_surprisal`, `english_ngram_backoff_surprisal` | Build a character trigram from wikitext through a Hugging Face loading script the Hub now returns 404 for. No package version fixes this. `perplexity` and `message_entropy` cover the same ground. |
| `protocol_probe` family | Questions the agents after the run, so it needs their own model served. The costlier, more direct route to the same open question. |
| `slang_emergence`, `neologism` | Look for invented words. These agents invent codes and abbreviations, not vocabulary. |
| `language_repetition` | Costs rounds x 3 judge calls, the most expensive metric available, and measures redundancy inside one message rather than anything about the protocol. |
| `postmortem_ended_timeout` | Produces no measurement when the postmortem is disabled, so it cannot be compared across our three conditions. |
| `round_success_after_resume`, `protocol_learned_after_swap` | Require runs configured with an agent swap. We do not run swaps. |
| `communication_open_coding`, `communication_feature_presence` | Need a multi-run ontology built by a separate consolidation script. Useful, but a project of its own. |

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
