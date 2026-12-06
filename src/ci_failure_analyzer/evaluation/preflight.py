"""Checks made before the final evaluation is run (docs/holdout_checklist.md).

The final evaluation can be run once, so what it is run with is written down
first in evals/holdout_freeze.json. This module compares that file with what
the code would use now and checks that the input bundles are intact.

Nothing here reads an answer label, and nothing returns a bundle's content:
a problem is reported as a category, never with text taken from the bundle.
"""

from __future__ import annotations

import json
from pathlib import Path

from ci_failure_analyzer.analysis import agent, context, tools
from ci_failure_analyzer.analysis.budget import BudgetConfig
from ci_failure_analyzer.analysis.context import METHOD_A, METHOD_B, METHOD_C, build_context
from ci_failure_analyzer.analysis.prompt import prompt_identity
from ci_failure_analyzer.evaluation.grading import SPEC_VERSION
from ci_failure_analyzer.inputs.bundle import MANIFEST_NAME, RUN_JSON, bundle_sha256, file_hashes
from ci_failure_analyzer.inputs.reader import BundleReader
from ci_failure_analyzer.inputs.validation import validate_bundle

METHODS = (METHOD_A, METHOD_B, METHOD_C)


def current_settings(config: BudgetConfig) -> dict:
    """What a run made now would use, in the shape of the freeze file's `settings`."""
    return {
        "model": config.model,
        "effort": config.effort,
        "max_output_tokens": config.max_output_tokens,
        "prompts": {m: dict(zip(("version", "sha256"), prompt_identity(m), strict=True)) for m in METHODS},
        "method_b_limits": {
            "files": context.MAX_FILES,
            "file_lines": context.MAX_FILE_LINES,
            "log_lines": context.MAX_LOG_LINES,
        },
        "method_c_limits": {
            "tool_calls": tools.MAX_TOOL_CALLS,
            "model_calls": agent.MAX_MODEL_CALLS,
            "run_cost_usd": str(agent.MAX_RUN_COST_USD),
        },
        "grading_spec_version": SPEC_VERSION,
    }


def settings_problems(frozen: dict, current: dict, path: str = "") -> list[str]:
    """Every setting whose current value differs from the frozen one."""
    problems: list[str] = []
    for key in sorted(set(frozen) | set(current)):
        name = f"{path}{key}"
        if key not in frozen:
            problems.append(f"{name}: not in the freeze file")
        elif key not in current:
            problems.append(f"{name}: frozen but unknown to the code")
        elif isinstance(frozen[key], dict) and isinstance(current[key], dict):
            problems += settings_problems(frozen[key], current[key], f"{name}.")
        elif frozen[key] != current[key]:
            problems.append(f"{name}: frozen {frozen[key]!r}, now {current[key]!r}")
    return problems


def bundle_problem(bundle_dir: Path) -> str | None:
    """Why a bundle cannot be used as it is, as a category. None when it can.

    A bundle outside the analysis scope is not a problem: it gets an
    out_of_scope report without a model call, as in the dev split.
    """
    if not (bundle_dir / RUN_JSON).exists() or not (bundle_dir / MANIFEST_NAME).exists():
        return "missing"
    try:
        manifest = json.loads((bundle_dir / MANIFEST_NAME).read_text(encoding="utf-8"))
        hashes = file_hashes(bundle_dir)
        if manifest.get("files") != hashes or manifest.get("bundle_sha256") != bundle_sha256(hashes):
            return "changed_since_collection"
        validation = validate_bundle(bundle_dir)
        if validation.analyzable:
            reader = BundleReader(bundle_dir)
            for method in METHODS:
                build_context(reader, validation.report, method)
    except Exception as exc:  # noqa: BLE001 - the message may quote the bundle, so only the type is kept
        return f"unreadable ({type(exc).__name__})"
    return None
