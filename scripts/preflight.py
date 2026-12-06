"""Check that the final evaluation can be run as frozen. Makes no model call.

Usage:
  uv run python scripts/preflight.py
  uv run python scripts/preflight.py --allow-existing-runs

Reads evals/holdout_freeze.json and checks, in this order: the working tree is
clean and on main, the settings in the code are the frozen ones, every bundle of the split
is intact and readable, the split has no runs or grading records yet, and the
spending ceiling fits under the project limit. Exits 1 when a check fails.

It prints pass or fail per check and per case, never a bundle's content, and
it does not open evals/labels/. --allow-existing-runs is for resuming an
interrupted evaluation: runs of the split are then counted, not refused.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from decimal import Decimal
from pathlib import Path

from ci_failure_analyzer.analysis.budget import UsageLedger, load_config
from ci_failure_analyzer.evaluation.preflight import bundle_problem, current_settings, settings_problems

ROOT = Path(__file__).resolve().parent.parent
FREEZE_PATH = ROOT / "evals" / "holdout_freeze.json"


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--inputs-root", type=Path, default=ROOT / "work" / "inputs")
    parser.add_argument("--allow-existing-runs", action="store_true", help="resuming: count existing runs of the split instead of failing")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")

    freeze = read_json(FREEZE_PATH)
    config = load_config(ROOT / "configs" / "analysis.toml")
    case_ids = read_json(ROOT / "evals" / "splits" / f"{freeze['split']}.json")["case_ids"]
    failures = 0

    def check(name: str, problems: list[str]) -> None:
        nonlocal failures
        failures += bool(problems)
        print(f"[{'FAIL' if problems else ' ok '}] {name}")
        for problem in problems:
            print(f"         {problem}")

    branch = git("branch", "--show-current")
    tree = (["uncommitted changes"] if git("status", "--porcelain") else []) + ([] if branch == "main" else [f"on {branch}, not main"])
    check(f"working tree is clean on main at {git('rev-parse', '--short', 'HEAD')}", tree)
    check("settings in the code are the frozen ones", settings_problems(freeze["settings"], current_settings(config)))

    bundle_problems = []
    for case_id in case_ids:
        # Only the bundle's id is taken from the case file; the rest of it is not read.
        input_id = read_json(ROOT / "evals" / "cases" / case_id / "metadata.json")["input_id"]
        problem = bundle_problem(args.inputs_root / input_id)
        if problem:
            bundle_problems.append(f"{case_id}: {problem}")
    check(f"{len(case_ids)} input bundles are intact and readable", bundle_problems)

    case_set = set(case_ids)
    runs = [p.parent.name for p in sorted((ROOT / "work" / "runs").glob("*/manifest.json")) if read_json(p).get("case_id") in case_set]
    gradings = [p.name for p in sorted((ROOT / "evals" / "gradings").glob("*.json")) if read_json(p).get("case_id") in case_set]
    if args.allow_existing_runs:
        print(f"[info] {len(runs)} runs of the split exist (resuming)")
    else:
        check("the split has no runs yet", [f"{len(runs)} runs exist"] if runs else [])
    check("the split has no grading records yet", [f"{len(gradings)} records exist"] if gradings else [])

    ledger = UsageLedger(ROOT / "work" / "service_data" / "api_usage.jsonl", config)
    spent, limit = ledger.total_usd(), config.total_limit_usd
    ceiling = Decimal(freeze["run"]["ceiling_total_usd"])
    hard = Decimal(freeze["run"]["hard_ceiling_total_usd"])
    due = len(case_ids) * len(freeze["run"]["methods"]) * freeze["run"]["runs_per_case"]
    print(f"[info] {due} runs due; spent so far {spent:.2f}, ceiling {ceiling}, hard ceiling {hard}, project limit {limit} (USD, totals)")
    money = []
    if not spent < ceiling <= hard <= limit:
        money.append("expected: spent < ceiling <= hard ceiling <= project limit")
    check("the spending ceilings fit under the project limit", money)

    print("preflight failed" if failures else "preflight passed")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
