"""Read completed Harbor trial records without changing jobs or exposing their contents."""

import argparse
from datetime import datetime
import json
from pathlib import Path
from statistics import mean


def summarize(result: dict) -> dict:
    rewards = (result.get("verifier_result") or {}).get("rewards") or {}
    execution = result.get("agent_execution") or {}
    agent = result.get("agent_result") or {}
    seconds = None
    if execution.get("finished_at") and execution.get("started_at"):
        elapsed = (datetime.fromisoformat(execution["finished_at"])
                   - datetime.fromisoformat(execution["started_at"]))
        seconds = round(elapsed.total_seconds(), 2)
    tokens_in = agent.get("n_input_tokens")
    tokens_out = agent.get("n_output_tokens")
    return {
        "task": result["task_name"],
        "reward": rewards.get("reward") if result.get("reward_valid") is True else None,
        "agent_s": seconds,
        "input": tokens_in,
        "output": tokens_out,
        "tokens": tokens_in + tokens_out if None not in (tokens_in, tokens_out) else None,
        "exception": (result.get("exception_info") or {}).get("exception_type"),
    }


def report(job: Path) -> str:
    rows = [summarize(json.loads(path.read_text(encoding="utf-8")))
            for path in sorted(job.glob("*/result.json"))]
    if not rows:
        raise ValueError(f"No completed trials in {job}. Pass a job directory under kit/jobs.")
    lines = ["\t".join(rows[0])]
    for row in rows:
        lines.append("\t".join(str(v) if v is not None else "-" for v in row.values()))
    valid = [r["reward"] for r in rows if r["reward"] is not None]
    tokens = [r["tokens"] for r in rows if r["tokens"] is not None]
    score = f"{mean(valid):.4f}" if valid else "-"
    total = str(sum(tokens)) if tokens else "-"
    lines.append(f"Mean reward {score} ({len(valid)}/{len(rows)} scored), "
                 f"recorded tokens {total} ({len(tokens)}/{len(rows)} reported)")
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("job", type=Path, help="Path to kit/jobs/<job>")
    args = parser.parse_args()
    try:
        print(report(args.job))
    except (OSError, KeyError, ValueError) as exc:
        parser.error(str(exc))
