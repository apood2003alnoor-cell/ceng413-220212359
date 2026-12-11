
import pytest

from app.status import (
    calculate_test_status,
    calculate_requirement_status,
    calculate_progress,
)


@pytest.mark.parametrize("steps, expected", [
    ([], "waiting"),
    (["passed"], "passed"),
    (["passed", "passed"], "passed"),
    (["failed"], "failed"),
    (["passed", "failed"], "failed"),
    (["failed", "not_run"], "failed"),
    (["passed", "not_run"], "waiting"),
    (["not_run", "not_run"], "waiting"),
])
def test_calculate_test_status(steps, expected):
    assert calculate_test_status(steps) == expected


@pytest.mark.parametrize("statuses, expected", [
    ([], "waiting"),
    (["passed"], "verified"),
    (["passed", "passed"], "verified"),
    (["failed"], "failed"),
    (["passed", "failed"], "failed"),
    (["failed", "waiting"], "failed"),
    (["passed", "waiting"], "waiting"),
    (["waiting", "waiting"], "waiting"),
])
def test_calculate_requirement_status(statuses, expected):
    assert calculate_requirement_status(statuses) == expected


@pytest.mark.parametrize("statuses, expected", [
    ([], 0),
    (["passed"], 100),
    (["passed", "passed"], 100),
    (["failed", "failed"], 0),
    (["passed", "failed"], 50),
    (["passed", "passed", "failed"], 66.67),
    (["passed", "waiting"], 50),
])
def test_calculate_progress(statuses, expected):
    assert calculate_progress(statuses) == expected
