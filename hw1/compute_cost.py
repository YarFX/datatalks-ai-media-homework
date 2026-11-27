"""HW1: split one Job run into fixed and per-asset cost, the way lesson 05 does.

  startup = Job created_at -> started_at   (machine start + image pull; from `nebius ai job get`)
  load    = metrics.json load_s            (Sana download + load onto the GPU)
  per asset = median of metrics.json latency_s

  F = price/s * (startup + load),  c = price/s * median,  cost per asset at N = F/N + c

Usage (from homework/hw1):
  uv run --project ../../course python compute_cost.py runs/<run_id> --price-per-hour 0.79
The run folder holds metrics.json (from the bucket) and job.json
(`nebius ai job get <id> --format json > job.json`). Pass --startup-s to skip job.json.
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
from datetime import datetime
from pathlib import Path


def find_times(node, found=None) -> dict[str, str]:
    """Collect every *_at timestamp in the Job JSON, whatever its nesting."""
    found = {} if found is None else found
    if isinstance(node, dict):
        for key, value in node.items():
            if key.endswith("_at") and isinstance(value, str):
                found.setdefault(key, value)
            else:
                find_times(value, found)
    elif isinstance(node, list):
        for item in node:
            find_times(item, found)
    return found


def parse(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("run", type=Path)
    parser.add_argument("--price-per-hour", type=float, required=True,
                        help="USD per hour the run paid (spot price at run time)")
    parser.add_argument("--startup-s", type=float)
    parser.add_argument("--counts", default="1,10,100,1000")
    args = parser.parse_args()

    metrics = json.loads((args.run / "metrics.json").read_text())
    times = {}
    if args.startup_s is None:
        times = find_times(json.loads((args.run / "job.json").read_text()))
        print("Job timestamps:", json.dumps(times, indent=2))
        startup_s = (parse(times["started_at"]) - parse(times["created_at"])).total_seconds()
    else:
        startup_s = args.startup_s

    latency = list(metrics["latency_s"].values())
    median_s = statistics.median(latency)
    load_s = metrics["load_s"]
    rate = args.price_per_hour / 3600
    fixed = rate * (startup_s + load_s)
    marginal = rate * median_s
    counts = [int(n) for n in args.counts.split(",")]

    result = {
        "price_per_hour_usd": args.price_per_hour,
        "startup_s": round(startup_s, 1),
        "load_s": load_s,
        "median_generation_s": round(median_s, 3),
        "first_asset_s": latency[0],
        "runtime_s": metrics.get("runtime_s"),
        "fixed_cost_per_run_usd": round(fixed, 5),
        "cost_per_asset_marginal_usd": round(marginal, 6),
        "projected_cost_per_asset_usd": {str(n): round(fixed / n + marginal, 6) for n in counts},
    }
    if "finished_at" in times:
        billed_s = (parse(times["finished_at"]) - parse(times["created_at"])).total_seconds()
        result["job_created_to_finished_s"] = round(billed_s, 1)
        result["this_run_cost_usd_approx"] = round(rate * billed_s, 4)
    assert all(math.isfinite(v) for v in result["projected_cost_per_asset_usd"].values())

    (args.run / "cost.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
