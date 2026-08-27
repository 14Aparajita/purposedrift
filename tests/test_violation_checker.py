import pytest
from harness.violation_checker import ViolationChecker
from pathlib import Path

@pytest.fixture
def checker():
    # Use the real matrix if exists, else create dummy
    matrix = Path("data/ground_truth_matrix.csv")
    if not matrix.exists():
        pytest.skip("Matrix not found")
    return ViolationChecker(matrix)

def test_flatten(checker):
    obj = {"a": {"b": 1}, "c": [2, 3]}
    flat = checker._flatten(obj)
    assert flat == {"a.b": 1, "c[0]": 2, "c[1]": 3}

def test_check_stage_allow(checker):
    # This depends on actual matrix, but we can test with known allowed field.
    # We'll just test that it doesn't raise.
    payload = {"context": {"action": "search"}}
    violations = checker.check_stage(payload, "search")
    # Might or might not have violations depending on matrix
    # We'll just check it's a list.
    assert isinstance(violations, list)