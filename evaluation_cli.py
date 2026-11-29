"""Project-specific adapters for GlossoGen's post-run evaluation CLI."""

import json
import os
from pathlib import Path

WIKITEXT_REVISION = "b08601e04326c79dfdd32d625aee71d232d685c3"


def load_wikitext_training_split(dataset, config, *, split):
    from huggingface_hub import hf_hub_download
    from pyarrow.parquet import read_table

    if (dataset, config, split) != ("wikitext", "wikitext-2-raw-v1", "train"):
        raise ValueError(f"Unexpected reference corpus: {dataset}/{config}/{split}")
    path = hf_hub_download(
        repo_id="Salesforce/wikitext", repo_type="dataset", revision=WIKITEXT_REVISION,
        filename="wikitext-2-raw-v1/train-00000-of-00001.parquet",
    )
    return {"text": read_table(path, columns=["text"])["text"].to_pylist()}


def restore_private_notes(history, events, records, agent_id, cutoff_round):
    from glossogen.models.event import LLMResponseReceived
    from pydantic_ai.messages import ModelRequest, ModelResponse, UserPromptPart

    notes = {
        record["before_round"]: record["carried_note"]
        for record in records
        if record["agent"] == agent_id and record["status"] == "complete"
        and (cutoff_round is None or record["before_round"] < cutoff_round)
    }
    if not notes:
        return history
    rounds_by_timestamp = {
        event.timestamp: event.round_number for event in events
        if isinstance(event, LLMResponseReceived) and event.agent_id == agent_id
    }
    request_index = None
    for index, message in enumerate(history):
        if isinstance(message, ModelRequest):
            request_index = index
        elif isinstance(message, ModelResponse):
            round_number = rounds_by_timestamp.get(message.timestamp)
            if request_index is not None and round_number in notes:
                request = history[request_index]
                note = notes.pop(round_number)
                request.parts = [
                    *request.parts,
                    UserPromptPart(content="Your private convention note (keep it private):\n" + note),
                ]
            request_index = None
    if notes:
        raise ValueError(f"Cannot place private notes for {agent_id} in rounds {sorted(notes)}")
    return history


def configure_probe(path, questions_per_role):
    from glossogen.evaluation.metrics.protocol_probe import protocol_probe_metric

    records = (
        [json.loads(line) for line in Path(path).read_text().splitlines()] if path else []
    )
    build_history = protocol_probe_metric.build_message_history

    def build_with_notes(**kwargs):
        return restore_private_notes(
            build_history(**kwargs), kwargs["events"], records,
            kwargs["agent_id"], kwargs["cutoff_round"],
        )

    protocol_probe_metric.build_message_history = build_with_notes
    if questions_per_role:
        load_questions = protocol_probe_metric.load_probe_questions

        def load_subset(**kwargs):
            counts = {}
            selected = []
            for question in load_questions(**kwargs):
                role = question.agent_role_filter
                if counts.get(role, 0) < questions_per_role:
                    selected.append(question)
                    counts[role] = counts.get(role, 0) + 1
            return selected

        protocol_probe_metric.load_probe_questions = load_subset


if __name__ == "__main__":
    from glossogen.cli.cli_entry import main
    from glossogen.evaluation.metrics.english_ngram import backoff_ngram_model, english_ngram_model

    for module in (english_ngram_model, backoff_ngram_model):
        module.load_hf_dataset_loader = lambda: load_wikitext_training_split
    notes_path = os.environ.get("GLOSSOGEN_PROBE_NOTES_PATH")
    questions_per_role = int(os.environ.get("GLOSSOGEN_PROBE_QUESTIONS_PER_ROLE", "0"))
    if notes_path or questions_per_role:
        configure_probe(notes_path, questions_per_role)
    main()
