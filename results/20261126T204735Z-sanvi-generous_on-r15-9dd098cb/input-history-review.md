# Seed 45 input-history review

The event logs support a tool-protocol failure, rather than a demonstrated history-construction bug.

The stabilization engineer called `read_channel(channel_id="link")` once in seed 45, in round 1 when the channel was empty. It never read that channel in rounds 2–15. In comparison, engineers in seeds 42, 43, and 44 read it 44, 42, and 58 times respectively. The observer in seed 45 read it 55 times.

`read_notifications` returned `new_messages` with channel names, pending count, and current round, without message text. All nonempty `new_messages` payloads returned by the engineer's `send_message` calls contained postmortem messages, not gameplay messages. Thus the saved tool results do not show the engineer receiving the observer's gameplay reports after its initial empty channel read.

In round 2, after a notification identifying `link`, the engineer reasoned about sliding light, blurred edges, and wavering hum. These details were not in the observer's actual report (dim faces, whisper-quiet hum, washed-out patterns). After another notification without message text, the engineer reasoned that the observer had reported successful stabilization, although the observer actually reported no change. Its subsequent postmortem treated these imagined reports as remembered facts.

The platform system suffix explicitly instructs: “When you receive new_messages, call read_channel(channel_id, last_n) to see them”. The engineer did not follow this step. Reading private round briefings and postmortems while neglecting the gameplay channel explains why it could use correct round parameters and discuss postmortems while failing to respond to current symptoms.

Inspected local source: `PydanticAIRunner` creates a separate Agent and message-history variable for each agent; `SelfHostedChatModel` delegates message conversion to Pydantic AI; `clean_history` removes empty polls and duplicate channel entries. No concrete cross-agent history substitution was found in these paths. This is a source inspection, not proof of the exact rendered vLLM prompt.

Limitation: this batch did not save raw HTTP request bodies or rendered prompt token IDs. The review establishes what tools returned and what the model generated; it cannot retrospectively certify every byte of each model request. No claim that retained thinking caused the failure is established.

No experiment settings or runtime code changed, and no inference reruns launched. Automatically fetching channel messages or strengthening prompts would change the agent setup and should be evaluated consistently as a separate intervention, rather than silently replacing this result.
