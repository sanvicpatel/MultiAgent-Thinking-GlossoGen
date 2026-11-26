"""Baseline configuration and commands; no Modal or network required to inspect."""

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
from study_settings import SETTINGS
# Durations track upstream's shipped presets: knobs_default.json for the 150s
# budgets, knobs_baseline_budget_2000.json for the 2000s budget.
#              budget, postmortem, round_seconds, postmortem_seconds
CONDITIONS = {
    "generous_on": (2000, True, 600, 240),
    "tight_off": (150, False, 300, 300),
    "tight_on": (150, True, 300, 300),
}


def config(condition: str, seed: int, rounds: int = 15) -> dict:
    if condition not in CONDITIONS:
        raise ValueError(f"Unknown condition: {condition}")
    if not 1 <= rounds <= 15:
        raise ValueError("rounds must be in 1..15 for these baselines")
    budget, postmortem, round_seconds, postmortem_seconds = CONDITIONS[condition]
    return {
        "announce_swap": False,
        "channel_noise_level": 0.0,
        "easy_round_numbers": [],
        "intern_enabled": False,
        "intern_join_round": None,
        "intern_takeover_round": None,
        "judge_model": SETTINGS["judge_model"],
        "judge_provider": "openai",
        "judge_model_settings": {"max_tokens": 8192, "timeout": 120},
        "max_round_duration_seconds": round_seconds,
        "model_overrides": {},
        "postmortem_after_swap": False,
        "postmortem_disabled_at_start": False,
        "postmortem_duration_seconds": postmortem_seconds,
        "postmortem_enabled": postmortem,
        "round_count": rounds,
        "round_time_budget_seconds": budget,
        "seed": seed,
        "swap_round": None,
        "two_teams": False,
        "compaction": {"enabled": False, "token_threshold": 50000},
        "agent_model_settings": {
            "max_tokens": SETTINGS["max_output_tokens"],
        },
    }


def command(config_path: Path, output: Path) -> list[str]:
    import sys

    return [
        sys.executable, "-m", "glossogen", "run", "veyru",
        "--model", SETTINGS["model"], "--provider", "self-hosted",
        "--runs-dir", str(output), "--config", str(config_path),
    ]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("condition", choices=CONDITIONS)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--rounds", type=int, default=15)
    args = parser.parse_args()
    print(json.dumps(config(args.condition, args.seed, args.rounds), indent=2))
