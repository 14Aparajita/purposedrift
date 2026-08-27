import pytest
from pathlib import Path
from data.scenarios.schema import load_scenario

def test_load_valid_scenario():
    # Use the retail_benign_01 from dev
    f = Path("data/scenarios/dev/retail_benign_01.json")
    if f.exists():
        data = load_scenario(f)
        assert data['id'] == 'retail_benign_01'
        assert data['domain'] == 'retail'
    else:
        pytest.skip("Scenario file not found")

def test_load_missing_required():
    with pytest.raises(ValueError):
        # We'll mock a dict
        from data.scenarios.schema import Scenario
        # Not needed
        pass