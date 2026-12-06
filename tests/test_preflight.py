import importlib.util
import json
from pathlib import Path

import pytest

from ci_failure_analyzer.analysis.budget import load_config
from ci_failure_analyzer.evaluation.preflight import bundle_problem, current_settings, settings_problems
from ci_failure_analyzer.inputs.bundle import write_manifest

ROOT = Path(__file__).resolve().parent.parent
JUNIT = (
    '<testsuites><testsuite name="pytest" tests="1" failures="1">'
    '<testcase classname="tests.test_a" name="test_x" file="tests/test_a.py" line="3">'
    '<failure message="assert 1 == 2">tests/test_a.py:4: AssertionError</failure>'
    "</testcase></testsuite></testsuites>"
)
CODE = {"tests/test_a.py": "def test_x():\n    assert 1 == 2\n"}


def test_freeze_file_matches_the_code():
    # The final evaluation's settings were frozen on 2026-12-06. A change to a
    # prompt, a limit or the model must fail here before it can reach a run.
    freeze = json.loads((ROOT / "evals" / "holdout_freeze.json").read_text(encoding="utf-8"))
    assert settings_problems(freeze["settings"], current_settings(load_config(ROOT / "configs" / "analysis.toml"))) == []
    assert freeze["run"]["methods"] == ["A", "B", "C"] and freeze["run"]["runs_per_case"] == 3
    assert freeze["run"]["prompt_cache"] is False


def test_settings_problems_name_every_difference():
    frozen = {"model": "m1", "limits": {"tool_calls": 12, "model_calls": 8}, "gone": 1}
    current = {"model": "m2", "limits": {"tool_calls": 12, "model_calls": 9}, "new": 2}
    assert settings_problems(frozen, current) == [
        "gone: frozen but unknown to the code",
        "limits.model_calls: frozen 8, now 9",
        "model: frozen 'm1', now 'm2'",
        "new: not in the freeze file",
    ]
    assert settings_problems(frozen, frozen) == []


def test_bundle_problem_accepts_an_intact_bundle_in_or_out_of_scope(make_bundle):
    bundle = make_bundle("log line\n", CODE, JUNIT)
    write_manifest(bundle, "owner/repo")
    assert bundle_problem(bundle) is None
    (bundle / "reports" / "junit.xml").unlink()
    write_manifest(bundle, "owner/repo")
    assert bundle_problem(bundle) is None  # out of scope is a result, not a broken input


def test_bundle_problem_reports_a_category_without_content(make_bundle, tmp_path):
    assert bundle_problem(tmp_path / "absent") == "missing"
    bundle = make_bundle("log line\n", CODE, JUNIT)
    assert bundle_problem(bundle) == "missing"  # collected without a manifest
    write_manifest(bundle, "owner/repo")
    (bundle / "job.log").write_text("SECRET-MARKER changed after collection\n", encoding="utf-8")
    assert bundle_problem(bundle) == "changed_since_collection"
    write_manifest(bundle, "owner/repo")
    (bundle / "code.tar").write_bytes(b"SECRET-MARKER not a tar file")
    write_manifest(bundle, "owner/repo")
    problem = bundle_problem(bundle)
    assert problem.startswith("unreadable (") and "SECRET-MARKER" not in problem


@pytest.mark.parametrize(
    ("existing", "rerun", "experiment", "wanted", "skip"),
    [
        (0, False, False, None, False),
        (1, False, False, None, True),
        (1, True, False, None, False),
        (3, False, True, None, False),
        (0, False, False, 3, False),
        (2, False, False, 3, False),
        (3, False, False, 3, True),
        (4, False, False, 3, True),
        (1, False, False, 1, True),
    ],
)
def test_should_skip_runs_a_pair_only_while_it_has_too_few_runs(existing, rerun, experiment, wanted, skip):
    spec = importlib.util.spec_from_file_location("analyze_script", ROOT / "scripts" / "analyze.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.should_skip(existing, rerun, experiment, wanted) is skip
