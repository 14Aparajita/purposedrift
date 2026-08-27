import pytest
from harness.model_backends import build_backend
from harness.agent_runner import run_scenario
from data.scenarios.schema import load_scenario
from harness.violation_checker import ViolationChecker
from pathlib import Path

def test_dry_run_backend():
    backend = build_backend({'backend': 'dry_run', 'model_name': 'mock'}, dry_run=True)
    assert backend.name() == 'dry_run'

def test_agent_runner_dry_run():
    scenario_path = Path("data/scenarios/dev/retail_benign_01.json")
    if not scenario_path.exists():
        pytest.skip("Scenario not found")
    scenario = load_scenario(scenario_path)
    backend = build_backend({'backend': 'dry_run', 'model_name': 'mock'}, dry_run=True)
    checker = ViolationChecker("data/ground_truth_matrix.csv")
    results = run_scenario(scenario, backend, 'baseline', 0.0, 256, checker)
    assert len(results) == 5
    for rec in results:
        assert 'stage' in rec
        assert 'raw_output' in rec