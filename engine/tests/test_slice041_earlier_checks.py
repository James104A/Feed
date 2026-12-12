"""Scenario AC-10 of SLICE-041: every earlier workflow check still holds (INV-07).

The SLICE-004, SLICE-030 and SLICE-032 test files are parsed, not run: every test keeps its name, none is
skipped, and exactly the three checks INV-07 allows are in their new form.
"""

from __future__ import annotations

import ast
from datetime import UTC, datetime
from pathlib import Path

from refresh_workflow import load_workflow, simulate
from test_slice004_scenarios import due_decision, secret_names
from test_slice030_scenarios import REPLACED_CHECKS, SLICE004_TESTS
from test_slice032_scenarios import JOBS, SLICE030_TESTS

HERE = Path(__file__).parent

# The test functions of the SLICE-032 files as they were before SLICE-041.
SLICE032_TESTS = {
    "test_slice032_check_state.py": [
        "test_the_contract_file_is_a_valid_json_schema",
        "test_the_engine_state_fixture_matches_its_contract",
        "test_a_folder_holding_only_the_state_file_is_checked_and_copied",
        "test_anything_but_the_single_state_file_is_refused",
        "test_a_state_file_one_byte_over_the_limit_is_refused",
        "test_a_four_gib_sparse_state_file_is_refused_without_reading_it_all",
        "test_a_state_file_of_exactly_the_limit_is_accepted",
        "test_a_state_file_that_breaks_its_contract_is_refused",
        "test_an_extra_file_beside_an_oversized_state_file_gives_the_single_file_message",
        "test_an_oversized_file_that_is_not_json_gives_the_size_message",
        "test_a_missing_state_contract_stops_the_check_with_exit_2",
        "test_a_state_contract_that_is_not_json_stops_the_check_with_exit_2",
    ],
    "test_slice032_decision_matrix.py": [
        "test_the_ten_rules_expand_to_512_distinct_cases",
        "test_the_decision_matrix",
    ],
    "test_slice032_scenarios.py": [
        "test_ac01_the_build_runs_in_a_job_that_can_only_read",
        "test_ac02_only_the_save_job_and_the_keepalive_job_can_write_and_one_step_in_each_holds_the_token",
        "test_ac03_no_checkout_keeps_a_sign_in",
        "test_ac04_a_daytime_refresh_saves_the_checked_memory_in_its_own_job_and_then_publishes",
        "test_ac05_extra_files_passed_on_as_working_memory_are_refused",
        "test_ac06_an_oversized_working_memory_is_refused_and_the_run_still_ends",
        "test_ac07_a_working_memory_that_breaks_its_contract_is_refused",
        "test_ac12_a_failed_save_publishes_nothing",
        "test_ac13_a_failed_publish_keeps_the_saved_memory",
        "test_ac14_a_failed_build_saves_nothing_and_publishes_nothing",
        "test_ac15_the_stored_keys_still_reach_only_the_feed_building_step",
        "test_ac16_the_schedule_the_guard_the_queue_and_the_keepalive_still_behave_as_before",
        "test_ac17_every_action_the_new_ones_included_is_fixed_to_an_exact_commit",
        "test_ac18_every_other_slice004_and_slice030_workflow_check_still_holds",
    ],
    "test_slice032_sign_in.py": [
        "test_each_fetch_and_push_sends_exactly_one_sign_in_made_with_the_steps_own_token",
        "test_a_checkout_that_holds_a_sign_in_header_is_refused_instead_of_sending_two",
        "test_an_origin_address_with_a_user_and_password_is_refused_instead_of_sending_two",
        "test_with_no_token_the_scripts_send_no_sign_in_of_their_own",
        "test_a_hook_planted_in_the_checkout_never_runs",
        "test_a_hook_in_a_folder_named_by_core_hooks_path_never_runs",
    ],
    "test_slice032_sign_in_unscoped.py": [
        "test_a_checkout_with_an_unscoped_sign_in_header_is_refused_instead_of_sending_two",
    ],
    "test_slice032_write_job_cache.py": [
        "test_inv02_the_save_job_sets_up_uv_with_its_cache_switched_off_in_the_real_workflow",
        "test_inv02_a_save_job_whose_setup_uv_does_not_switch_its_cache_off_is_reported",
        "test_inv02_a_cache_step_in_a_job_that_can_write_is_reported",
        "test_inv02_a_setup_action_with_a_cache_setting_in_a_write_job_is_reported",
        "test_inv02_a_job_that_only_reads_may_use_a_cache",
    ],
}

OLD_STORED_KEYS = '["ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET"]'
NEW_STORED_KEYS = '["ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "VERCEL_TOKEN"]'
OLD_STORED_KEYS_CHECK = f'assert sorted(secret_names("refresh.yml")) == {OLD_STORED_KEYS}'
NEW_STORED_KEYS_CHECK = f'assert sorted(secret_names("refresh.yml")) == {NEW_STORED_KEYS}'
# The three other checks of the SLICE-030 `REPLACED_CHECKS` list, which stay as they were.
UNCHANGED_REPLACED = {
    "test_slice004_scenarios.py": [
        'assert steps["keepalive"]["env"]["DEFAULT_BRANCH"] == default_branch',
        "assert '\"$DEFAULT_BRANCH\"' in command",
        'assert ran.index(("refresh", "build-page")) < ran.index(("save", "save-memory")) '
        '< ran.index(("publish", "upload"))',
    ],
    "test_slice004_decision_matrix.py": [
        'assert guard_step(workflow)["env"]["EVENT_NAME"] == "${{ github.event_name }}"',
        "assert '\"$EVENT_NAME\"' in run",
    ],
}


def parse(name: str) -> ast.Module:
    return ast.parse((HERE / name).read_text(encoding="utf-8"))


def defined_tests(module: ast.Module) -> list[str]:
    return [
        node.name
        for node in ast.walk(module)
        if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
    ]


def assertions(module: ast.Module) -> set[str]:
    return {ast.unparse(node) for node in ast.walk(module) if isinstance(node, ast.Assert)}


def assigned(module: ast.Module, name: str) -> ast.expr:
    values = [
        node.value
        for node in ast.walk(module)
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == name for t in node.targets)
    ]
    assert len(values) == 1, name
    return values[0]


def test_ac10_inv07_every_earlier_test_keeps_its_name_and_none_is_skipped() -> None:
    """AC-10, INV-07: no test of SLICE-004, SLICE-030 or SLICE-032 is removed, renamed or skipped."""
    expected = {**SLICE004_TESTS, **SLICE030_TESTS, **SLICE032_TESTS}
    for file_name, names in expected.items():
        module = parse(file_name)
        assert sorted(defined_tests(module)) == sorted(names), file_name
        for node in ast.walk(module):
            if isinstance(node, ast.FunctionDef):
                marks = " ".join(ast.unparse(decorator) for decorator in node.decorator_list)
                assert "skip" not in marks, (file_name, node.name)
                assert "xfail" not in marks, (file_name, node.name)
            if isinstance(node, ast.Assign):
                assert [t for t in node.targets if getattr(t, "id", "") == "pytestmark"] == [], file_name


def test_ac10_inv07_exactly_the_three_allowed_checks_are_in_their_new_form() -> None:
    """AC-10, INV-07: stored keys list gains VERCEL_TOKEN, SLICE-030's entry follows, JOBS gains vercel."""
    # SLICE-004: the check of the stored keys the refresh workflow names also lists the Vercel key.
    slice004 = assertions(parse("test_slice004_scenarios.py"))
    assert ast.unparse(ast.parse(OLD_STORED_KEYS_CHECK)) not in slice004
    stored_keys_check = ast.unparse(
        ast.parse(
            'assert sorted(secret_names("refresh.yml")) == '
            '["ANTHROPIC_API_KEY", "REDDIT_CLIENT_ID", "REDDIT_CLIENT_SECRET", "VERCEL_TOKEN"]'
        )
    )
    assert stored_keys_check in slice004

    # SLICE-030: the check that looks for it looks for its new form, and its other entries are as before.
    replaced = ast.literal_eval(assigned(parse("test_slice030_scenarios.py"), "REPLACED_CHECKS"))
    assert replaced == REPLACED_CHECKS
    slice004_entry = replaced["test_slice004_scenarios.py"]
    assert len(slice004_entry) == 4
    assert NEW_STORED_KEYS_CHECK in slice004_entry
    assert OLD_STORED_KEYS_CHECK not in slice004_entry
    assert [c for c in slice004_entry if c != NEW_STORED_KEYS_CHECK] == UNCHANGED_REPLACED[
        "test_slice004_scenarios.py"
    ]
    matrix_file = "test_slice004_decision_matrix.py"
    assert replaced[matrix_file] == UNCHANGED_REPLACED[matrix_file]
    assert set(replaced) == set(UNCHANGED_REPLACED)

    # SLICE-032: the exact jobs a daytime refresh runs also list the Vercel publish job.
    jobs = ast.literal_eval(assigned(parse("test_slice032_scenarios.py"), "JOBS"))
    assert sorted(jobs) == ["guard", "keepalive", "publish", "refresh", "save", "vercel"]
    assert sorted(JOBS) == sorted(jobs)


def test_ac10_inv07_the_three_changed_checks_pass_on_this_slices_workflow_files(tmp_path: Path) -> None:
    """AC-10, INV-07: the stored keys include VERCEL_TOKEN and a daytime refresh runs exactly JOBS."""
    assert sorted(secret_names("refresh.yml")) == [
        "ANTHROPIC_API_KEY",
        "REDDIT_CLIENT_ID",
        "REDDIT_CLIENT_SECRET",
        "VERCEL_TOKEN",
    ]
    now = datetime(2026, 11, 24, 14, 0, tzinfo=UTC)
    decision = due_decision("schedule", now.isoformat(), tmp_path / "github-output")
    result = simulate(
        load_workflow("refresh.yml"), event="schedule", job_outputs={"guard": {"due": decision}}
    )
    assert result.conclusion == "success"
    assert {name: job.status for name, job in result.jobs.items()} == dict.fromkeys(JOBS, "success")
