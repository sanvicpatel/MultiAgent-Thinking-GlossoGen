"""Private SaveVeyru calls and their per-call audit records."""

import asyncio
import json
import os
import re
import time
from pathlib import Path

NOTE_TOKEN_LIMIT = 128

PREGAME = (
    "Privately plan how to communicate under the shared 150-character limit. "
    "Your partner cannot see this plan. Return only three short fields: "
    "Send (what you would send and what it means), Expect (what you think your partner "
    "would understand without prior agreement), and Fallback (what you would do if "
    "a signal is ambiguous). Put each field on one line using Send:, Expect:, "
    "and Fallback: as labels. Keep the whole note within 128 tokens."
)
REFLECTION = (
    "Privately review the previous round. Return only two short fields, each on "
    "its own line. Observed: state one interpretation supported by your exchange. "
    "Next change: state one adjustment to try next round. Keep the whole note "
    "within 128 tokens."
)
NOTE_PREFIX = "Your private convention note (keep it private):\n"


def resolve_private_phases(condition, mode, thinking_cap):
    if mode not in ("off", "pregame", "pregame_reflect"):
        raise ValueError("--private-phases must be off, pregame, or pregame_reflect")
    if mode == "off":
        if thinking_cap:
            raise ValueError("--thinking-tokens requires --private-phases")
        return None
    if condition != "tight_off":
        raise ValueError("Private phases require --condition tight_off")
    if thinking_cap not in (256, 2048):
        raise ValueError("Use --thinking-tokens 256 (tight) or 2048 (generous)")
    return {
        "mode": mode, "thinking_tokens": thinking_cap, "note_tokens": NOTE_TOKEN_LIMIT,
    }


def reasoning_count(prompt_ids, output_ids, start_id, end_id):
    """Count generated IDs inside the reasoning block, excluding its delimiters."""
    if end_id not in output_ids:
        raise ValueError("No generated reasoning end delimiter")
    end = output_ids.index(end_id)
    if start_id in output_ids[:end]:
        start = output_ids.index(start_id) + 1
    else:
        # A template can open the block in the prompt, including when older
        # completed blocks are preserved in history.
        last_delimiter = next(
            (token for token in reversed(prompt_ids) if token in (start_id, end_id)), None
        )
        if last_delimiter != start_id:
            raise ValueError("No open reasoning block in prompt or generation")
        start = 0
    return end - start


NOTE_FIELDS = {
    "pregame": ("Send", "Expect", "Fallback"),
    "reflection": ("Observed", "Next change"),
}


def extract_note(note, phase):
    labels = NOTE_FIELDS[phase]
    canonical = {label.lower(): label for label in labels}
    pattern = re.compile(
        r"^\s*(?:[-*]\s+)?(?:\*\*)?(" + "|".join(map(re.escape, labels))
        + r")(?:\*\*)?:(?:\*\*)?\s*(.+?)\s*$",
        re.IGNORECASE,
    )
    fields = []
    for line in note.splitlines():
        match = pattern.fullmatch(line)
        if match:
            label, value = match.groups()
            fields.append((canonical[label.lower()], value.strip()))
    if tuple(label for label, _ in fields) != labels or any(not value for _, value in fields):
        return None
    return "\n".join(f"{label}: {value}" for label, value in fields)


async def cap_note(note, tokenize, limit):
    original_count = len(await tokenize(note))
    if original_count <= limit:
        return note, original_count, original_count

    # Measure prefixes of the original text with the deployed tokenizer.
    # Keep the last verified prefix even if token counts vary at a cut point.
    end = 0
    count = 0
    low, high = 1, len(note) - 1
    while low <= high:
        middle = (low + high) // 2
        candidate = note[:middle].rstrip()
        candidate_count = len(await tokenize(candidate))
        if candidate_count <= limit:
            end, count = len(candidate), candidate_count
            low = middle + 1
        else:
            high = middle - 1
    return note[:end], original_count, count


class PrivatePhases:
    @classmethod
    def from_environment(cls, agents):
        spec = os.environ.get("GLOSSOGEN_PRIVATE_PHASES")
        return cls(json.loads(spec), agents) if spec else None

    def __init__(self, spec, agents):
        self.spec = spec
        self.agents = agents
        self.ready = asyncio.Event()
        self.ready.set()
        self.histories = {}
        self.notes = {}
        self.path = Path(spec["log_path"])

    def note_for_request(self, agent_id, history, request):
        from pydantic_ai.messages import UserPromptPart

        note = self.notes.pop(agent_id, None)
        if note is not None:
            request.parts = [*request.parts, UserPromptPart(content=NOTE_PREFIX + note)]
        if self.spec["mode"] == "pregame_reflect":
            self.histories[agent_id] = [*history, request]

    def transcript(self, agent_id):
        from pydantic_ai.messages import TextPart, ToolCallPart, ToolReturnPart, UserPromptPart

        lines = []
        for message in self.histories.get(agent_id, []):
            if any(
                isinstance(part, UserPromptPart)
                and isinstance(part.content, str)
                and part.content.startswith(NOTE_PREFIX)
                for part in message.parts
            ):
                lines.clear()
            for part in message.parts:
                if isinstance(part, UserPromptPart) and isinstance(part.content, str):
                    lines.append(part.content)
                elif isinstance(part, ToolReturnPart):
                    lines.append(f"{part.tool_name} returned: {part.model_response_str()}")
                elif isinstance(part, ToolCallPart):
                    lines.append(f"{part.tool_name} called with: {part.args}")
                elif isinstance(part, TextPart):
                    lines.append(part.content)
        return "\n".join(lines)

    async def run(self, next_round):
        if next_round > 1 and self.spec["mode"] != "pregame_reflect":
            return
        from openai import AsyncOpenAI
        import httpx

        model = self.agents[0].model
        base_url = json.loads(os.environ["SELF_HOSTED_BASE_URLS"])[model].rstrip("/")
        key = os.environ["SELF_HOSTED_API_KEY"]
        async with httpx.AsyncClient(
            headers={"Authorization": f"Bearer {key}"}, timeout=60
        ) as tokenizer, AsyncOpenAI(
            base_url=base_url, api_key=key, max_retries=0, timeout=600
        ) as client:
            async def tokenize(text):
                response = await tokenizer.post(
                    base_url.removesuffix("/v1") + "/tokenize",
                    json={"model": model, "prompt": text, "add_special_tokens": False},
                )
                response.raise_for_status()
                return response.json()["tokens"]

            if next_round == 1:
                start, end = await asyncio.gather(tokenize("<think>"), tokenize("</think>"))
                if len(start) != 1 or len(end) != 1 or start == end:
                    raise RuntimeError("Expected distinct, single-token Qwen reasoning delimiters")
                self.delimiters = (start[0], end[0])

            outcomes = await asyncio.gather(*(
                self.call(client, tokenize, agent, next_round) for agent in self.agents
            ), return_exceptions=True)
            for outcome in outcomes:
                if isinstance(outcome, BaseException):
                    raise outcome
            self.notes.update(zip((agent.agent_id for agent in self.agents), outcomes))

    async def call(self, client, tokenize, agent, next_round):
        phase = "pregame" if next_round == 1 else "reflection"
        prompt = PREGAME if next_round == 1 else (
            REFLECTION + "\n\nYour visible conversation and tool history:\n"
            + self.transcript(agent.agent_id)
        )
        cap = self.spec["thinking_tokens"]
        record = {
            "seed": self.spec["seed"], "agent": agent.agent_id, "phase": phase,
            "before_round": next_round, "thinking_token_budget": cap,
        }
        started = time.monotonic()
        try:
            response = await client.chat.completions.create(
                model=agent.model,
                messages=[
                    {"role": "system", "content": agent.system_prompt},
                    {"role": "user", "content": prompt},
                ],
                extra_body={"thinking_token_budget": cap, "return_token_ids": True},
            )
            choice = response.choices[0]
            note = choice.message.content
            record.update(
                note=note, finish_reason=choice.finish_reason,
                completion_tokens=response.usage.completion_tokens if response.usage else None,
                request_id=response.id,
            )
            count = reasoning_count(
                (response.model_extra or {})["prompt_token_ids"],
                (choice.model_extra or {})["token_ids"],
                *self.delimiters,
            )
            record.update(reasoning_tokens=count, count_source="generated_token_ids")
            if count > cap or choice.finish_reason != "stop" or not note or not note.strip():
                raise RuntimeError("Private call exceeded its cap or did not finish with a note")
            original_count = len(await tokenize(note))
            record["note_tokens_retokenized"] = original_count
            handoff = extract_note(note, phase)
            carried_note = None
            carried_count = 0
            truncated = False
            if handoff:
                carried_note, _, carried_count = await cap_note(
                    handoff, tokenize, self.spec["note_tokens"]
                )
                truncated = carried_note != handoff
            record["note_truncated"] = truncated
            if not carried_note or extract_note(carried_note, phase) is None:
                record.update(
                    status="invalid_handoff", carried_note=None, carried_note_tokens=0,
                    handoff_error=f"Missing, duplicated, out-of-order, or clipped {phase} fields",
                )
                return None
            record.update(carried_note=carried_note, carried_note_tokens=carried_count)
            record["status"] = "complete"
            return carried_note
        except BaseException as exc:
            record.update(status="failed", error_type=type(exc).__name__)
            raise
        finally:
            record["seconds"] = time.monotonic() - started
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(record) + "\n")


def verify_calls(path, spec, rounds):
    records = [json.loads(line) for line in path.read_text().splitlines()]
    last_boundary = rounds if spec["mode"] == "pregame_reflect" else 1
    expected = {
        (agent, boundary)
        for agent in ("field_observer", "stabilization_engineer")
        for boundary in range(1, last_boundary + 1)
    }
    seen = {(entry["agent"], entry["before_round"]) for entry in records}
    if seen != expected or len(records) != len(expected) or any(
        entry["status"] not in ("complete", "invalid_handoff")
        or entry["reasoning_tokens"] > spec["thinking_tokens"]
        or entry["carried_note_tokens"] > spec["note_tokens"]
        for entry in records
    ):
        raise RuntimeError(f"Unexpected private phase records in {path}")
    return sum(entry["status"] == "invalid_handoff" for entry in records)
